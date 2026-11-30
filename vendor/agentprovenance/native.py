from pathlib import Path
from typing import Any
import json
import re


MAX_LABEL_LENGTH = 96

MAX_ARRAY_ITEMS = 12

MAX_OBJECT_KEYS = 16

MAX_STRING_LENGTH = 240

MAX_SUMMARY_DEPTH = 4

OUTPUT_METADATA_KEYS = (
    "storage_entry",
    "ora_result_metadata",
    "gsea_result_metadata",
    "gsea_plot_metadata",
)

def clean_string(value: Any) -> str | None:
    if isinstance(value, bool) or not isinstance(value, (str, int, float)):
        return None
    text = str(value).strip()
    return text or None

def basename(value: str) -> str:
    clean = value.split("?", 1)[0]
    return Path(clean).name or clean

def truncate(value: str, limit: int = MAX_LABEL_LENGTH) -> str:
    return value if len(value) <= limit else f"{value[: limit - 3]}..."

def safe_id(value: str) -> str:
    return re.sub(r"[^a-zA-Z0-9._:-]+", "_", value)[:120]

def unique(values: list[str | None]) -> list[str]:
    result: list[str] = []
    for value in values:
        if value and value not in result:
            result.append(value)
    return result

def sanitize_value(value: Any, depth: int = 0) -> Any:
    if value is None or isinstance(value, (bool, int, float)):
        return value
    if isinstance(value, str):
        return truncate(value, MAX_STRING_LENGTH)
    if depth >= MAX_SUMMARY_DEPTH:
        return "[truncated]"
    if isinstance(value, list):
        items = [sanitize_value(item, depth + 1) for item in value[:MAX_ARRAY_ITEMS]]
        if len(value) > MAX_ARRAY_ITEMS:
            items.append(f"[+{len(value) - MAX_ARRAY_ITEMS} more]")
        return items
    if isinstance(value, dict):
        entries = list(value.items())
        output = {
            key: sanitize_value(item, depth + 1)
            for key, item in entries[:MAX_OBJECT_KEYS]
        }
        if len(entries) > MAX_OBJECT_KEYS:
            output["__truncated__"] = f"{len(entries) - MAX_OBJECT_KEYS} more keys"
        return output
    return str(value)

def normalize_tool_calls(tool_calls: Any) -> list[dict[str, Any]]:
    calls: list[dict[str, Any]] = []
    used_ids: set[str] = set()

    for index, tool_call in enumerate(tool_calls if isinstance(tool_calls, list) else []):
        if not isinstance(tool_call, dict) or not clean_string(tool_call.get("name")):
            continue
        raw_id = str(tool_call.get("id", index))
        call_id = str(index) if raw_id in used_ids else raw_id
        used_ids.add(call_id)
        calls.append(
            {
                "id": call_id,
                "tool": tool_call["name"],
                "args": tool_call.get("args") or {},
                "response": tool_call.get("response") or {},
                "timeIndex": index,
            }
        )

    return calls

def output_metadata(response: Any) -> dict[str, str | None] | None:
    if not isinstance(response, dict):
        return None

    for key in OUTPUT_METADATA_KEYS:
        metadata = response.get(key)
        if not isinstance(metadata, dict):
            continue
        output = {
            "id": clean_string(metadata.get("id")),
            "path": clean_string(metadata.get("path")),
            "name": clean_string(metadata.get("name")),
        }
        if output["id"] or output["path"] or output["name"]:
            return output

    output = {
        "id": clean_string(response.get("id")),
        "path": clean_string(response.get("path")),
        "name": clean_string(response.get("name")),
    }
    return output if output["id"] or output["path"] or output["name"] else None

def output_entity(call: dict[str, Any]) -> dict[str, Any] | None:
    metadata = output_metadata(call["response"])
    key = metadata and (metadata["id"] or metadata["path"] or metadata["name"])

    if not metadata or not key:
        return None

    return {
        "id": f"ent:output:{safe_id(key)}",
        "kind": "Entity",
        "entityType": "tool_output",
        "response": sanitize_value(call["response"]),
    }

def output_keys(call: dict[str, Any]) -> list[str]:
    metadata = output_metadata(call["response"])
    if not metadata:
        return []
    key = metadata["id"] or metadata["path"] or metadata["name"]
    return unique([metadata["id"], metadata["path"], metadata["name"], basename(key)] if key else [])

def referenced_refs(args: Any, known_refs: dict[str, set[str]]) -> set[str]:
    args_text = json.dumps(args, default=str)
    refs: set[str] = set()
    for key, equivalents in known_refs.items():
        if key and key in args_text:
            refs.update(equivalents)
    return refs

def summarize(calls: list[dict[str, Any]]) -> list[dict[str, Any]]:
    summaries = []
    known_refs: dict[str, set[str]] = {}

    for call in calls:
        raw_output_keys = output_keys(call)
        consumed_refs = referenced_refs(call["args"], known_refs)
        reusable_output_keys = [key for key in raw_output_keys if key not in consumed_refs]

        summaries.append(
            {
                "call": call,
                "activity": {
                    "id": f"act:{call['id']}",
                    "kind": "Activity",
                    "toolCallId": call["id"],
                    "tool": call["tool"],
                    "timeIndex": call["timeIndex"],
                    "args": sanitize_value(call["args"]),
                },
                "output": output_entity(call),
                "outputKeys": reusable_output_keys,
            }
        )

        if reusable_output_keys:
            equivalent_refs = set(raw_output_keys)
            for key in raw_output_keys:
                known_refs[key] = equivalent_refs

    return summaries

def edge_key(edge: dict[str, str]) -> str:
    return f"{edge['source']}|{edge['target']}|{edge['relation']}"

def args_use_output(next_summary: dict[str, Any], previous: dict[str, Any]) -> bool:
    output_keys = previous.get("outputKeys") or []
    if not output_keys:
        return False
    args_text = json.dumps(next_summary["call"]["args"], default=str)
    return any(key and key in args_text for key in output_keys)

def artifact_evidence(next_summary: dict[str, Any], previous: dict[str, Any]) -> list[dict[str, Any]]:
    output_keys = previous.get("outputKeys") or []
    args_text = json.dumps(next_summary["call"]["args"], default=str)
    shared = unique([basename(key) for key in output_keys if key and key in args_text])
    return [{"kind": "artifact", "shared": shared[:8]}] if shared else []

def edge_from(previous: dict[str, Any], next_summary: dict[str, Any]) -> dict[str, str]:
    output = previous.get("output")
    return {
        "source": output["id"] if output else previous["activity"]["id"],
        "target": next_summary["activity"]["id"],
        "relation": "usedBy" if output else "informedBy",
    }

def exact_artifact_edges(summaries: list[dict[str, Any]]) -> list[dict[str, str]]:
    edges = []
    for index, next_summary in enumerate(summaries):
        for previous in summaries[:index]:
            if args_use_output(next_summary, previous):
                edge = edge_from(previous, next_summary)
                edge["evidence"] = artifact_evidence(next_summary, previous)
                edges.append(edge)
    return edges

def build_graph(summaries: list[dict[str, Any]], selected: list[dict[str, Any]]) -> dict[str, Any]:
    nodes: dict[str, dict[str, Any]] = {}
    edges: dict[str, dict[str, Any]] = {}

    def add_edge(edge: dict[str, Any]) -> None:
        source = nodes.get(edge["source"])
        target = nodes.get(edge["target"])
        if source and target and source.get("kind") == target.get("kind"):
            return
        edges[edge_key(edge)] = edge

    for summary in summaries:
        nodes[summary["activity"]["id"]] = summary["activity"]
        if summary["output"]:
            nodes[summary["output"]["id"]] = summary["output"]
            add_edge(
                {
                    "source": summary["activity"]["id"],
                    "target": summary["output"]["id"],
                    "relation": "generatedBy",
                }
            )

    for edge in selected:
        add_edge(edge)

    return {"nodes": list(nodes.values()), "edges": list(edges.values())}
