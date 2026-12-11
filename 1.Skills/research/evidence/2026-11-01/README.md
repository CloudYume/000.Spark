# Research Skill Evidence: 2026-11-01

This is a curated record of the original skill-authoring exercise, not a fresh model-training run. Chinese trial prose and original source identifiers are preserved.

| Material | Meaning |
| --- | --- |
| [Historical validation](historical-validation.md) | Original completion report, distinctions between trial types, and limitations. |
| [History coverage](coverage/history-threads.md) | 54 previous threads: 17 main threads and 37 children; inherited text and sparse records are identified. |
| [Lesson mapping](coverage/history-lessons-all.json) | 88 skill-to-history mappings. |
| [Source evidence](coverage/source-evidence.json) | 182 source pointers with role, original line and excerpts; original local export paths are provenance. |
| [Additional lessons](coverage/history-supplement.json) | Recovered early research/method lessons and their attribution. |
| [Method trials](validation/methods/cross-review.md) | Eight problem/method tasks, including executable arithmetic counterexamples. |
| [Experiment trials](validation/experiments/cross-review.md) | Eight evidence tasks with actual calculations on explicitly synthetic data. |
| [Writing trials](validation/writing/REPORT.md) | Eleven writing/literature outputs; author self-tests are distinguished from independent testing. |
| [Forward review](validation/forward/review.md) | Independent routing and task execution in a separate context. |
| [Delivery review](validation/delivery-cross-review.md) | Final artifact checks and correction record. |

## Openable artifacts

- [Editable method diagram](validation/delivery/agentic-framework-v3.pptx) and [rendered preview](validation/delivery/agentic-framework.png).
- [Manuscript-table plot](validation/delivery/agentic-results.pdf), [SVG](validation/delivery/agentic-results.svg), and [transcribed values](validation/delivery/agentic-results.csv). These are manuscript values, not newly verified raw training logs.
- [Synthetic seed plot](validation/delivery/synthetic-results.pdf). Its points represent seed variation on reused fixed test sets.
- [Compiled letter copy](validation/layout/output/main.pdf) and [TeX source](validation/layout/main.tex). This is an isolated trial copy, not a submission.

## Rerun selected checks

From the repository root, with Python 3.10+:

```bash
python skills/evidence/2026-11-01/validation/experiments/analyze-runs.py
python skills/evidence/2026-11-01/validation/methods/math-check.py
```

On PowerShell, `skills/evidence/2026-11-01/validation/forward/check-artifacts.ps1` independently checks the fixture aggregates, abstract word count and minimal BibTeX correction. These commands update computed reports in this evidence directory; they do not train a model or edit the manuscript. The 180–230 word range belongs only to that abstract trial, not to the general abstract skill.

To rebuild the two result plots, install Matplotlib in your own Python environment and run `python skills/evidence/2026-11-01/validation/render-results.py --output PATH`. The script uses the frozen table transcription and synthetic fixtures, retaining their evidence distinction. Original figure/PDF toolchain reports preserve local paths; those reports are historical records, not a claim that every original toolchain is bundled or portable.

Raw chats and local obsolete skill backups are intentionally not duplicated. Use UUID/role/line/hash plus the included excerpt to identify historical sources; full exports require access to the original maintenance environment. Historical paths, claims and source hashes are retained rather than silently rewritten as current observations.
