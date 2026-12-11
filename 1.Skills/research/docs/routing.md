# Task Routing

Select by the deliverable requested now. A task can use more than one skill in sequence when it actually crosses these boundaries; no skill below must load another entrypoint first. Do not preload unused skills—load only the 1–2 skills matching the active task (plus companion `000.Spark` assets listed below when relevant).

## 6-Stage Quick Map

| Stage | Skills (37) | Companion Spark Assets |
| --- | --- | --- |
| **1. `idea`** (3) | `research-question-discovery`, `research-novelty-positioning`, `research-hypothesis-formulation` | — |
| **2. `experiment`** (8) | `research-measurement-design`, `research-experiment-design`, `research-baseline-fairness`, `research-ablation-diagnostics`, `research-generalization-robustness`, `research-failure-analysis`, `research-statistical-analysis`, `research-results-audit` | — |
| **3. `writing`** (16) | **Literature (3)**: `research-literature-mapping`, `research-paper-reading`, `research-citation-audit`<br>**Method (5)**: `research-method-analysis`, `research-method-design`, `research-math-audit`, `research-training-inference-design`, `research-method-writing`<br>**Manuscript (8)**: `paper-storyline`, `paper-abstract`, `paper-introduction`, `paper-related-work`, `paper-experiments-writing`, `paper-discussion`, `paper-conclusion`, `paper-language-revision` | `3.References/1021-paper-writing-guide.pptx`, `3.References/courses/README.md` |
| **4. `figures`** (3) | `research-framework-design`, `research-editable-figure`, `research-result-visualization` | `3.References/academic-figure-spec.md`, `1.Skills/general/bitmap-to-svg/SKILL.md` |
| **5. `submission`** (5) | `paper-adversarial-review`, `paper-cover-letter`, `paper-submission-consistency`, `paper-production-layout`, `paper-journal-submission` | `4.Kits/templates/` (Elsevier CAS / elsarticle / CVPR) |
| **6. `rebuttal`** (2) | `paper-feedback-revision`, `paper-rebuttal-response` | — |

## Adjacent-Task Distinctions

| Decision | Choose | Distinction |
| --- | --- | --- |
| Find a problem vs learn a field | `research-question-discovery` / `research-literature-mapping` | Prioritized research questions vs a technical map and reading route. |
| Test novelty vs write comparisons | `research-novelty-positioning` / `paper-related-work` | A nearest-neighbor verdict can change the contribution; Related Work turns verified comparisons into prose. |
| Define a prediction vs invent a mechanism | `research-hypothesis-formulation` / `research-method-design` | Falsifiable variables and tests vs modules, objectives and algorithms. |
| Understand vs design | `research-method-analysis` / `research-method-design` | Explain the supplied method faithfully vs propose or change its mechanism. |
| Check mathematics vs explain it | `research-math-audit` / `research-method-analysis` | Establish validity and counterexamples vs make the mechanism understandable. |
| Plan learning/deployment vs describe Methods | `research-training-inference-design` / `research-method-writing` | Close label, information and update paths vs write an already confirmed design. |
| Define measurement vs design the study | `research-measurement-design` / `research-experiment-design` | Estimand, observables and identification vs the complete claim-to-experiment protocol. |
| Fair comparison vs causal diagnosis | `research-baseline-fairness` / `research-ablation-diagnostics` | Match information and resources vs distinguish mechanism from competing explanations. |
| Transfer vs failure diagnosis | `research-generalization-robustness` / `research-failure-analysis` | Controlled change of domains/models/tools vs classify actual failures and triggers. |
| Estimate uncertainty vs trace a number | `research-statistical-analysis` / `research-results-audit` | Sample hierarchy, estimators and intervals vs logs, scoring, aggregation and version conflicts. |
| Outline vs write | `paper-storyline` / the requested chapter skill | Argument and evidence mapping vs complete chapter prose. |
| Read a source vs verify a citation | `research-paper-reading` / `research-citation-audit` | A coherent paper explanation vs support for a specific claim and bibliographic identity. |
| Design a diagram vs produce a file | `research-framework-design` / `research-editable-figure` | Semantic hierarchy and drawing specification vs editable objects and checked output. |
| Draw a method vs plot results | `research-framework-design` / `research-result-visualization` | Mechanism and information flow vs traceable numeric data and statistical encoding. |
| Review vs implement feedback | `paper-adversarial-review` / `paper-feedback-revision` | Evidence-based diagnosis of a specified version vs concrete edits responding to supplied comments. |
| Internal edits vs external rebuttal | `paper-feedback-revision` / `paper-rebuttal-response` | Implementing internal/advisor edits vs formal point-by-point Response Letter and Marked-up/Clean revision package for journal/conference reviewers. |
| Improve language vs change technical content | `paper-language-revision` / the relevant design or audit skill | Preserve meaning while improving expression; surface technical uncertainty instead of silently changing it. |
| Prepare declarations vs fix pages | `paper-submission-consistency` / `paper-production-layout` | Cross-material fields and availability claims vs rendered document layout. |
| Field consistency vs end-to-end portal submission | `paper-submission-consistency` / `paper-journal-submission` | Auditing cross-material facts and declarations vs full target-journal adaptation, 4-layer double-anonymization, flat packaging and submission portal pitfalls. |

Supply the exact source/version, desired output, available evidence and any protected files. If evidence is missing, the skill should still complete the supported part and distinguish an executable plan from an observed result. Author declarations and unavailable source facts stay unresolved until supported; missing details do not justify inventing them.

The [catalog](../README.md) links all entrypoints and concrete trials. The [independent routing trial](../evidence/2026-11-01/validation/forward/route-selection.md) records a separate context selecting among neighboring tasks.
