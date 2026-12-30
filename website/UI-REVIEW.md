# Artifact Versions interface review

**Audited:** 30 December 2026
**Baseline:** `website/UI-SPEC.md`
**Screenshots:** Local page captures at 1440px and 390px, including full-page and dark-theme views

## Pillar scores

| Pillar | Score | Finding |
|---|---:|---|
| Copywriting | 4/4 | The study question and recheck application now describe the file behavior in direct language. |
| Visuals | 4/4 | The warm workbench, version rail and evidence ledger give the page a clear focal point. |
| Color | 3/4 | Declared palette pairs pass, while automated contrast checks still report incomplete SVG and editor nodes. |
| Typography | 4/4 | Palatino headings and Trebuchet interface text stay within the declared scale. |
| Spacing | 4/4 | The desktop and phone layouts remain inside their viewport widths. |
| Experience design | 3/4 | Core selection, reveal, theme and reduced-motion behavior passed. A spoken-reader review remains outstanding. |

**Overall:** 22/24

## Priority follow-ups

1. Review the remaining SVG and editor contrast nodes by hand. The automated report cannot resolve them.
2. Test the page with VoiceOver or another spoken reader. The accessibility tree check does not certify spoken output.
3. Check the editor menus, clipboard and source export with a human reviewer.

## Detailed findings

### Copywriting

The hero now says which file was overwritten and asks which write a dependency should point to. The recheck section compares predicted downstream steps with recorded file reads. The results section says the inspector matches the version-aware control and keeps the ambiguous-writer limit visible. Research terminology remains where it names a method or a measured condition.

### Visuals

The page keeps its warm paper-and-ink palette, asymmetric hero and custom version diagram. The workbench pairs a selectable timeline with an evidence ledger. The held-out results use one chart with counts and a table disclosure, rather than a repeated panel grid.

### Color

The prior declared-pair check passed all 36 solid text and line pairs. The prior axe scans recorded 21 incomplete contrast nodes in each main theme, 100 on the enlarged phone, and 22 in the editor. The chart labels and overlapping editor states still need direct manual review.

### Typography

The page uses local Palatino display headings and Trebuchet interface text. The scale control updates graph labels along with surrounding copy. The study text stays within the declared 72ch measure.

### Spacing

A fresh local browser pass found no horizontal overflow at 390px, 768px or 1440px. Long graph content stays in labelled horizontal scrollers.

### Experience design

A local browser run loaded the saved study, selected a family and variation, changed evidence condition and method, selected an event, and checked the downstream replay. Reveal started, paused and reset. The theme toggle and reduced-motion setting worked, and the browser reported no runtime errors. The prior review covered all eight families and twelve variations. Spoken-reader behavior, physical devices, OS-level motion preference, every editor menu, clipboard and source export remain outside verified coverage.

## Files audited

- `website/template.html`
- `website/style.css`
- `website/app.js`
- `README.md`
- `FINDINGS.md`
- `QUALITY.md`
