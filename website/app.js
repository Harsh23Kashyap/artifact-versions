(() => {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const names = {
    chain: "Linear chain",
    fork_join: "Fork and join",
    basename_collision: "Shared basename",
    overwrite: "Current overwrite",
    stale_version: "Stale version",
    identical_writers: "Identical writers",
    delayed_log: "Delayed log",
    compound: "Copy and overwrite",
  };
  const methods = {
    native: "Native deterministic",
    native_event_order: "Native · completion order",
    exact_scalar: "Exact scalar control",
    latest_path: "Latest path control",
    version_control: "Strong version control",
    inspector: "Version inspector",
  };
  const conditions = {
    paths: "Paths only",
    digests: "With digests",
    versions: "With version IDs",
  };
  const descriptions = {
    chain: "A write feeds two transformations in sequence.",
    fork_join:
      "Two branches consume the same source before their outputs join.",
    basename_collision:
      "Two directories contain the same basename; only one file is read.",
    overwrite:
      "A later write replaces the same path before the current file is read.",
    stale_version:
      "A later write replaces the path, but the consumer reads the earlier snapshot.",
    identical_writers:
      "Independent writes produce identical bytes under the same path.",
    delayed_log:
      "Execution finished in order, but the consumer log arrived before its producers.",
    compound:
      "A copied artifact and an older source version feed the final output.",
  };
  const escape = (value) =>
    String(value).replace(
      /[&<>"']/g,
      (c) =>
        ({
          "&": "&amp;",
          "<": "&lt;",
          ">": "&gt;",
          '"': "&quot;",
          "'": "&#39;",
        })[c],
    );
  let data,
    family = "stale_version",
    variation = 0,
    condition = "digests",
    method = "inspector",
    event = "event-02",
    revealed = Infinity,
    timer = null;
  const motion = window.matchMedia("(prefers-reduced-motion: reduce)");
  function stop() {
    if (timer) clearInterval(timer);
    timer = null;
    $("play").textContent = "Reveal links";
  }
  function current() {
    const item = data.cases.filter((c) => c.family === family)[variation];
    return [
      item,
      data.rows.find(
        (r) =>
          r.case === item.id &&
          r.condition === condition &&
          r.method === method,
      ),
    ];
  }
  function resetReveal() {
    stop();
    revealed = Infinity;
  }
  function selectButtons(container, values, selected, action) {
    const focused = $(container).contains(document.activeElement)
      ? document.activeElement.dataset.key
      : null;
    $(container).replaceChildren(
      ...Object.entries(values).map(([key, label]) => {
        const button = document.createElement("button");
        button.textContent = label;
        button.dataset.key = key;
        button.setAttribute("aria-pressed", String(key === selected));
        button.addEventListener("click", () => action(key));
        return button;
      }),
    );
    if (focused)
      Array.from($(container).children)
        .find((button) => button.dataset.key === focused)
        ?.focus({ preventScroll: true });
  }
  function table(headers, rows, caption) {
    return `<table><caption>${escape(caption)}</caption><thead><tr>${headers.map((h) => `<th scope="col">${escape(h)}</th>`).join("")}</tr></thead><tbody>${rows.map((row) => `<tr>${row.map((v) => `<td>${escape(v)}</td>`).join("")}</tr>`).join("")}</tbody></table>`;
  }
  function render() {
    const scale = Math.max(1, parseFloat(getComputedStyle(document.documentElement).getPropertyValue("--font-scale")) || 1);
    const [item, row] = current();
    selectButtons("families", names, family, (key) => {
      family = key;
      variation = 0;
      event = "event-00";
      resetReveal();
      render();
    });
    selectButtons("conditions", conditions, condition, (key) => {
      condition = key;
      resetReveal();
      render();
    });
    if ($("variation").dataset.family !== family) {
      $("variation").replaceChildren(
        ...data.cases
          .filter((c) => c.family === family)
          .map((c, i) => new Option(`Variation ${i + 1} · ${c.seed}`, String(i))),
      );
      $("variation").dataset.family = family;
    }
    $("variation").value = String(variation);
    $("method").value = method;
    $("case-title").textContent = names[family];
    $("case-description").textContent = descriptions[family];
    $("play").disabled = motion.matches;
    $("play-state").textContent = motion.matches
      ? "Reduced motion: select events directly"
      : revealed === Infinity
        ? "All events visible"
        : `Revealed ${revealed} of ${item.calls.length} events`;
    const ordered = [...item.calls].sort((a, b) => a.completed - b.completed);
    const position = Object.fromEntries(
      ordered.map((c, i) => [
        c.id,
        { x: 90 + i * 160, y: 110 + (i % 2) * 120 },
      ]),
    );
    const predicted = new Set(row.edges.map((e) => e.join("|"))),
      gold = new Set(item.oracle.map((e) => e.join("|")));
    const all = new Set([...predicted, ...gold]);
    const paths = [...all]
      .map((key) => {
        const [a, b] = key.split("|"),
          p = position[a],
          q = position[b];
        const index = ordered.findIndex((c) => c.id === b);
        const type = !predicted.has(key)
          ? "missed"
          : !gold.has(key)
            ? "false"
            : "";
        return `<path class="edge ${type} ${index >= revealed ? "inactive" : ""}" d="M${p.x} ${p.y} C${p.x + 70} ${p.y - 90} ${q.x - 70} ${q.y - 90} ${q.x} ${q.y}"/>`;
      })
      .join("");
    const width = Math.max(660, ordered.length * 160 + 40);
    $("timeline").innerHTML =
      `<svg class="timeline" style="min-width:${width * scale}px" viewBox="0 0 ${width * scale} ${320 * scale}" role="img" aria-label="${escape(names[family])}: ${row.metrics.tp} correct, ${row.metrics.fp} false and ${row.metrics.fn} missed links. Equivalent table below."><g style="--font-scale:1" transform="scale(${scale})"><path class="rail" d="M32 110H${width - 32}M32 230H${width - 32}"/>${paths}${ordered
        .map((call, i) => {
          const p = position[call.id];
          return `<g class="${i >= revealed ? "inactive" : ""}"><circle class="node ${event === call.id ? "chosen" : ""}" cx="${p.x}" cy="${p.y}" r="12"/><text x="${p.x - 34}" y="${p.y + 36}">${escape(call.id)}</text><text x="${p.x - 34}" y="${p.y + 58}">${escape(call.response.name)}</text></g>`;
        })
        .join("")}</g></svg>`;
    selectButtons(
      "events",
      Object.fromEntries(
        ordered.map((c) => [c.id, `${c.id} · ${c.response.name}`]),
      ),
      event,
      (key) => {
        event = key;
        render();
      },
    );
    const selected = item.calls.find((c) => c.id === event) || ordered[0];
    event = selected.id;
    $("evidence-title").textContent = selected.id;
    const decisions = row.decisions.filter((d) => d.target === event);
    let evidence = `<dl><dt>Output path</dt><dd>${escape(selected.response.path)}</dd><dt>Completed counter</dt><dd>${selected.completed}</dd><dt>Observed evidence</dt><dd>${escape(conditions[condition])}</dd></dl>`;
    if (!selected.args.inputs.length)
      evidence +=
        "<p>This write has no observed file inputs. It is a root in the read-lineage oracle.</p>";
    else if (!decisions.length)
      evidence +=
        "<p>The native routine exposes inferred links without an input-decision ledger. Inspect the edge table for its links and the observed oracle.</p>";
    for (const decision of decisions)
      evidence += `<div class="decision"><p class="status">${escape(decision.status)} · ${escape(decision.rule.replaceAll("_", " "))}</p><dl><dt>Read path</dt><dd>${escape(decision.path)}</dd><dt>Eligible candidates</dt><dd>${escape(decision.candidates.join(", ") || "None")}</dd><dt>Accepted writers</dt><dd>${escape(decision.accepted.join(", ") || "None")}</dd></dl></div>`;
    if (condition === "versions")
      evidence += `<dl><dt>Explicit output version</dt><dd>${escape(selected.response.version)}</dd></dl>`;
    if (condition !== "paths")
      evidence += `<details><summary>Output digest</summary><p style="overflow-wrap:anywhere">${escape(selected.response.digest)}</p></details>`;
    if (row.entity_collisions)
      evidence += `<p>Native graph: ${row.entity_collisions} repeated entity ${row.entity_collisions === 1 ? "identity" : "identities"}. Call-level links above are scored before merging.</p>`;
    $("evidence").innerHTML = evidence;
    const impact = row.impact.find((i) => i.source === event);
    $("impact").innerHTML =
      `<p>Changed event: <strong>${escape(event)}</strong></p><ul class="impact-list"><li>Inferred rechecks <span class="count">${impact.predicted.length}</span></li><li>Observed descendants <span class="count">${impact.oracle.length}</span></li><li>Extra rechecks <span class="count">${impact.extra.length}</span></li><li>Omitted rechecks <span class="count">${impact.omitted.length}</span></li></ul><p>Inferred: ${escape(impact.predicted.join(", ") || "None")}<br>Observed: ${escape(impact.oracle.join(", ") || "None")}</p>`;
    $("edge-table").innerHTML = table(
      ["Writer", "Consumer", "Inferred", "Observed"],
      [...all]
        .sort()
        .map((k) => [
          ...k.split("|"),
          predicted.has(k) ? "Yes" : "No",
          gold.has(k) ? "Yes" : "No",
        ]),
      `${row.metrics.tp} correct · ${row.metrics.fp} false · ${row.metrics.fn} missed direct links`,
    );
  }
  function summaries() {
    const scale = Math.max(1, parseFloat(getComputedStyle(document.documentElement).getPropertyValue("--font-scale")) || 1);
    const rows = Object.entries(conditions).map(([key, label]) => [
      label,
      data.held_out_summary[key].inspector,
    ]);
    $("summary-chart").innerHTML =
      `<svg class="result-chart" style="min-width:${1000 * scale}px" viewBox="0 0 ${1000 * scale} ${270 * scale}" role="img" aria-label="Held-out inspector: paths 48 correct and 36 missed; digests 72 correct and 12 missed; versions 84 correct and zero missed. No false links. Full table follows."><g style="--font-scale:1" transform="scale(${scale})">${[0, 21, 42, 63, 84].map((n) => `<line class="rail" x1="${230 + n * 8}" x2="${230 + n * 8}" y1="24" y2="220"/><text x="${230 + n * 8}" y="250" text-anchor="middle">${n}</text>`).join("")}${rows.map(([label, r], i) => `<text x="0" y="${65 + i * 72}">${escape(label)}</text><rect class="correct-bar" x="230" y="${40 + i * 72}" width="${r.tp * 8}" height="32"/><rect class="missed-bar" x="${230 + r.tp * 8}" y="${40 + i * 72}" width="${r.fn * 8}" height="32"/><text class="bar-note" x="${240 + r.tp * 8}" y="${62 + i * 72}">${r.fn ? r.fn + " missed" : ""}</text>`).join("")}</g></svg><p class="note">Correct links in copper; missed links in neutral. Counts are out of 84 observed held-out links. All three inspector conditions have zero false links.</p>`;
    const all = [];
    for (const [c, label] of Object.entries(conditions))
      for (const [m, r] of Object.entries(data.held_out_summary[c]))
        all.push([
          label,
          methods[m],
          r.tp,
          r.fp,
          r.fn,
          r.f1 === null ? "Undefined" : r.f1.toFixed(3),
        ]);
    $("summary-table").innerHTML = table(
      ["Evidence", "Method", "Correct", "False", "Missed", "F1"],
      all,
      "All held-out comparisons · 48 constructed workflows, 84 direct links",
    );
  }
  async function load() {
    $("retry").hidden = true;
    $("load-state").hidden = false;
    $("load-state").textContent = "Loading validated observations…";
    try {
      const response = await fetch("data.json");
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const value = await response.json();
      if (
        value.schema !== "artifact-versions-web-v1" ||
        value.cases.length !== 96 ||
        value.rows.length !== 1728
      )
        throw new Error("Unexpected data");
      data = value;
      $("method").replaceChildren(
        ...Object.entries(methods).map(
          ([key, label]) => new Option(label, key),
        ),
      );
      render();
      summaries();
      $("application").hidden = false;
      $("load-state").hidden = true;
    } catch {
      $("application").hidden = true;
      $("load-state").textContent =
        "The saved results could not be loaded. Retry to open the inspector.";
      $("retry").hidden = false;
    }
  }
  $("variation").addEventListener("change", (e) => {
    variation = Number(e.target.value);
    resetReveal();
    render();
  });
  $("method").addEventListener("change", (e) => {
    method = e.target.value;
    resetReveal();
    render();
  });
  $("play").addEventListener("click", () => {
    if (timer) {
      stop();
      $("play").textContent = "Resume reveal";
      return;
    }
    if (revealed === Infinity || revealed >= current()[0].calls.length)
      revealed = 0;
    timer = setInterval(() => {
      revealed++;
      if (revealed >= current()[0].calls.length) {
        stop();
        revealed = Infinity;
      }
      render();
      if (timer) $("play").textContent = "Pause reveal";
    }, 1100);
    render();
    $("play").textContent = "Pause reveal";
  });
  $("reset").addEventListener("click", () => {
    resetReveal();
    render();
  });
  $("retry").addEventListener("click", load);
  document.addEventListener("visibilitychange", () => {
    if (document.hidden && timer) {
      stop();
      $("play").textContent = "Resume reveal";
    }
  });
  motion.addEventListener("change", () => {
    resetReveal();
    if (data) render();
  });
  function textScale() {
    const scale = parseFloat(
      getComputedStyle(document.documentElement).getPropertyValue(
        "--font-scale",
      ),
    );
    document.body.dataset.largeType = String(scale >= 1.8);
    if (data) { render(); summaries(); }
  }
  document.addEventListener("ui-font-scale", textScale);
  textScale();
  $("theme").addEventListener("click", () => {
    const dark = document.documentElement.dataset.theme !== "dark";
    document.documentElement.dataset.theme = dark ? "dark" : "light";
    $("theme").textContent = dark ? "Light theme" : "Dark theme";
    $("theme").setAttribute(
      "aria-label",
      `Switch to ${dark ? "light" : "dark"} theme`,
    );
    try {
      localStorage.setItem("artifact-versions:theme", dark ? "dark" : "light");
    } catch {}
  });
  try {
    if (localStorage.getItem("artifact-versions:theme") === "dark")
      $("theme").click();
  } catch {}
  load();
})();
