# Research Skills

37 independently callable research skills hosted in `D:\Repository\000.Spark\1.Skills\research\`. Physical directories remain flat (`<skill-name>/`) for zero-breakage cross-project linking and installer compatibility, while logical navigation is organized into **6 lifecycle stages**: **`idea` → `experiment` → `writing` → `figures` → `submission` → `rebuttal`**.

## Invocation Policy & Validation

- **Policy (`on-task-auto-load`)**: Do **not** preload all skills on startup and do **not** bulk-sync into global `~/.codex/skills/`. When the user explicitly invokes a skill/stage—or when the task clearly matches a skill—automatically load the 1–2 best-matching `SKILL.md` files (plus companion `000.Spark` references/templates when helpful) without extra confirmation.
- **Offline validation** (from `D:\Repository\000.Spark\`, Python 3.10+):

```bash
python -B -X utf8 1.Skills/research/scripts/validate.py
```

Direct invocation examples:

```text
$research-question-discovery Identify viable questions from these observations and this budget.
$research-experiment-design Build a falsifiable On-Policy-first experiment matrix.
$paper-related-work Write the section using these verified sources and this contribution.
$research-editable-figure Produce an editable diagram from this specification and inspect its rendering.
```

See [adjacent-task routing](docs/routing.md), [validation and limits](docs/validation.md), and the [portable manifest](manifest.json). Every row below links to its independent entrypoint and trial/case evidence.

---

## 1. Idea — 选题与假设（3 项）

| Skill | Deliverable | Trial |
| --- | --- | --- |
| [`research-question-discovery`](research-question-discovery/SKILL.md) | Failure-First candidate problems, 4-question kill gate, priority and minimum validation | [Output](evidence/2026-11-01/validation/methods/research-question-discovery.md) |
| [`research-novelty-positioning`](research-novelty-positioning/SKILL.md) | Nearest-neighbor gap table and defensible contribution | [Output](evidence/2026-11-01/validation/methods/research-novelty-positioning.md) |
| [`research-hypothesis-formulation`](research-hypothesis-formulation/SKILL.md) | Variables, Steelman counter-mechanisms, backup-path checks and falsifiable predictions | [Output](evidence/2026-11-01/validation/methods/research-hypothesis-formulation.md) |

---

## 2. Experiment — 实验、诊断与统计（8 项）

| Skill | Deliverable | Trial |
| --- | --- | --- |
| [`research-measurement-design`](research-measurement-design/SKILL.md) | Estimand, observables, intervention, denominator and identification | [Output](evidence/2026-11-01/validation/experiments/research-measurement-design.md) |
| [`research-experiment-design`](research-experiment-design/SKILL.md) | On-Policy-first claim-to-experiment matrix, baseline learning gate and execution protocol | [Output](evidence/2026-11-01/validation/experiments/research-experiment-design.md) |
| [`research-baseline-fairness`](research-baseline-fairness/SKILL.md) | Strong baselines and information/resource comparison ledger | [Output](evidence/2026-11-01/validation/experiments/research-baseline-fairness.md) |
| [`research-ablation-diagnostics`](research-ablation-diagnostics/SKILL.md) | Ablations, two-sided negative controls, entangled-state audit and competing-explanation tests | [Output](evidence/2026-11-01/validation/experiments/research-ablation-diagnostics.md) |
| [`research-generalization-robustness`](research-generalization-robustness/SKILL.md) | Transfer matrix, perturbations and adaptation policy | [Output](evidence/2026-11-01/validation/experiments/research-generalization-robustness.md) |
| [`research-failure-analysis`](research-failure-analysis/SKILL.md) | Failure taxonomy, too-good-to-be-true artifact audit, triggers and next diagnosis | [Output](evidence/2026-11-01/validation/experiments/research-failure-analysis.md) |
| [`research-statistical-analysis`](research-statistical-analysis/SKILL.md) | Sample hierarchy, pairing, power/floor-ceiling check, intervals and effect estimates | [Output](evidence/2026-11-01/validation/experiments/research-statistical-analysis.md) |
| [`research-results-audit`](research-results-audit/SKILL.md) | Traceability from tables and figures to scoring and logs | [Output](evidence/2026-11-01/validation/experiments/research-results-audit.md) |

---

## 3. Writing — 文献、方法与论文写作（16 项）

> **Companion Spark Assets**: [`3.References/1021-paper-writing-guide.pptx`](../../3.References/1021-paper-writing-guide.pptx) · [`3.References/courses/README.md`](../../3.References/courses/README.md)

### 3A. 文献调研与引用核验（3 项）

| Skill | Deliverable | Trial |
| --- | --- | --- |
| [`research-literature-mapping`](research-literature-mapping/SKILL.md) | Field map, search/screening and progressive reading route | [Output](evidence/2026-11-01/validation/writing/research-literature-mapping.md) |
| [`research-paper-reading`](research-paper-reading/SKILL.md) | Independent full-paper explanation or course-material notes | [Output](evidence/2026-11-01/validation/writing/research-paper-reading.md) |
| [`research-citation-audit`](research-citation-audit/SKILL.md) | Claim support, versions, metadata and corrected BibTeX | [Output](evidence/2026-11-01/validation/writing/research-citation-audit.md) |

### 3B. 方法理解、设计与数学审查（5 项）

| Skill | Deliverable | Trial |
| --- | --- | --- |
| [`research-method-analysis`](research-method-analysis/SKILL.md) | Mechanism explanation, symbols and worked execution | [Output](evidence/2026-11-01/validation/methods/research-method-analysis.md) |
| [`research-method-design`](research-method-design/SKILL.md) | Implementable modules, interfaces, objectives and alternatives | [Output](evidence/2026-11-01/validation/methods/research-method-design.md) |
| [`research-math-audit`](research-math-audit/SKILL.md) | Assumption checks, counterexamples and corrected claims | [Output](evidence/2026-11-01/validation/methods/research-math-audit.md) |
| [`research-training-inference-design`](research-training-inference-design/SKILL.md) | Stage-by-stage information, labels, gradients and updates | [Output](evidence/2026-11-01/validation/methods/research-training-inference-design.md) |
| [`research-method-writing`](research-method-writing/SKILL.md) | Methods prose, formulas and algorithm | [Output](evidence/2026-11-01/validation/methods/research-method-writing.md) |

### 3C. 论文提纲、分章写作与语言精修（8 项）

| Skill | Deliverable | Trial |
| --- | --- | --- |
| [`paper-storyline`](paper-storyline/SKILL.md) | Argument outline and problem-method-evidence mapping | [Output](evidence/2026-11-01/validation/writing/paper-storyline.md) |
| [`paper-abstract`](paper-abstract/SKILL.md) | Requested title, abstract or keywords from confirmed evidence | [Output](evidence/2026-11-01/validation/writing/paper-abstract.md) |
| [`paper-introduction`](paper-introduction/SKILL.md) | Introduction from context to gap, approach and contribution | [Output](evidence/2026-11-01/validation/writing/paper-introduction.md) |
| [`paper-related-work`](paper-related-work/SKILL.md) | Structured, source-grounded comparison and positioning | [Output](evidence/2026-11-01/validation/writing/paper-related-work.md) |
| [`paper-experiments-writing`](paper-experiments-writing/SKILL.md) | Experimental settings, results and analysis prose | [Output](evidence/2026-11-01/validation/writing/paper-experiments-writing.md) |
| [`paper-discussion`](paper-discussion/SKILL.md) | Interpretation, mechanisms, tradeoffs and scope | [Output](evidence/2026-11-01/validation/writing/paper-discussion.md) |
| [`paper-conclusion`](paper-conclusion/SKILL.md) | Established findings and specific next questions | [Output](evidence/2026-11-01/validation/writing/paper-conclusion.md) |
| [`paper-language-revision`](paper-language-revision/SKILL.md) | Clearer logic and language with technical meaning preserved | [Output](evidence/2026-11-01/validation/writing/paper-language-revision.md) |

---

## 4. Figures — 科研作图与可视化（3 项）

> **Companion Spark Assets**: [`3.References/academic-figure-spec.md`](../../3.References/academic-figure-spec.md) · [`1.Skills/general/bitmap-to-svg/SKILL.md`](../general/bitmap-to-svg/SKILL.md)

| Skill | Deliverable | Trial |
| --- | --- | --- |
| [`research-framework-design`](research-framework-design/SKILL.md) | Semantic dependencies, composition and drawing specification | [Output](evidence/2026-11-01/validation/delivery/research-framework-design.md) |
| [`research-editable-figure`](research-editable-figure/SKILL.md) | Editable figure file, protected objects and rendered verification | [Output](evidence/2026-11-01/validation/delivery/research-editable-figure.md) |
| [`research-result-visualization`](research-result-visualization/SKILL.md) | Rebuildable result plots, captions and statistical encoding | [Output](evidence/2026-11-01/validation/delivery/research-result-visualization.md) |

---

## 5. Submission — 内审、排版与投稿（5 项）

> **Companion Spark Assets**: [`4.Kits/templates/README.md`](../../4.Kits/templates/README.md)（Elsevier CAS / elsarticle / CVPR）

| Skill | Deliverable | Trial |
| --- | --- | --- |
| [`paper-adversarial-review`](paper-adversarial-review/SKILL.md) | Located, evidence-based technical review and priorities | [Output](evidence/2026-11-01/validation/delivery/paper-adversarial-review.md) |
| [`paper-cover-letter`](paper-cover-letter/SKILL.md) | Journal-specific letter grounded in evidence and requirements | [Output](evidence/2026-11-01/validation/delivery/paper-cover-letter.md) |
| [`paper-submission-consistency`](paper-submission-consistency/SKILL.md) | Cross-material author, contribution, declaration and availability check | [Output](evidence/2026-11-01/validation/delivery/paper-submission-consistency.md) |
| [`paper-production-layout`](paper-production-layout/SKILL.md) | Actual layout fixes and checked final document output | [Output](evidence/2026-11-01/validation/delivery/paper-production-layout.md) |
| [`paper-journal-submission`](paper-journal-submission/SKILL.md) | Scope-aligned flat submission package, 4-layer anonymization audit and portal pitfall checklist | [Cases](paper-journal-submission/references/worked-cases.md) |

---

## 6. Rebuttal — 反馈修订与外审返修（2 项）

| Skill | Deliverable | Trial |
| --- | --- | --- |
| [`paper-feedback-revision`](paper-feedback-revision/SKILL.md) | Implemented feedback, response and unresolved conflicts | [Output](evidence/2026-11-01/validation/delivery/paper-feedback-revision.md) |
| [`paper-rebuttal-response`](paper-rebuttal-response/SKILL.md) | Point-by-point Response Letter, revision mapping and marked-up/clean alignment | [Cases](paper-rebuttal-response/references/worked-cases.md) |

---

## Project context and evidence

Paper-specific project context skills (such as `agentic-ai-project` for `CreditAssign`) remain local to their respective paper workspaces rather than inside this shared 37-skill hub.

The [dated evidence collection](evidence/2026-11-01/README.md) records historical coverage, author/cross-author trials, independent forward checks, rendered figures and a compiled letter copy. Raw chat exports, obsolete umbrella backups, failed build candidates, runtime dependencies and duplicate release archives remain outside the repository package. Historical source locators are provenance, not portable runtime dependencies.
