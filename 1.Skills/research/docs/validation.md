# Validation and Scope

## What is checked

The library contains 35 general entrypoints and one separate project-context entrypoint. Each has its own `SKILL.md`, UI metadata and local references. The [manifest](../manifest.json) uses relative installation paths and supplies the catalog inventory.

`python skills/scripts/validate.py` checks names, metadata, invocation prompts, relative Markdown links, control characters and machine-specific paths in general entrypoints. It reads this library's single-line YAML schema using the standard library; it is not a general-purpose YAML parser. To additionally run the official skill validator, pass `--official-validator PATH/quick_validate.py` in an environment with that validator's dependencies installed. Structural checks do not prove scientific quality.

`python skills/scripts/install.py --dry-run` makes no installation or backup changes. The installer validates the library, inventories all selected destinations, backs up changed directories outside the discovery root, and preserves unrelated/local extra files. Python 3.10+ is required. Run `python skills/scripts/check-installation.py` for isolated checks of first install, repeated install, backup/update, preserved extras and linked destination rejection. Reports are stored with the publication checks after execution. Python may create its normal import cache unless bytecode writing is disabled.

## Evidence distinctions

The [historical report](../evidence/2026-11-01/historical-validation.md) links real per-skill deliverables. It distinguishes author self-tests, cross-author trials, independent forward tests, source inspection, arithmetic checks, actual rendering and compilation. The evidence covers 88 historical mappings, 182 source pointers and 54 registered prior threads. Shared parent text is not independent scientific evidence; historical assistant judgments are not treated as verified present facts.

Actual openable artifacts include an editable PPTX, result plots and a compiled two-page letter copy. Synthetic fixtures are labeled. Table plots only reproduce the supplied manuscript table; no error bars are invented without underlying uncertainty. The seed calculations reuse fixed test sets and do not imply thousands of independent test examples.

## Limits

No real model training or complete experimental reproduction was performed. Not every original raw log or latest literature neighbor was checked. The editable diagram was imported and rendered through the available tooling; native PowerPoint/WPS drag behavior was not tested. The letter copy was compiled locally; no journal form was submitted. Installing the library does not supply a generic training executor or the original office/TeX toolchains.

The workflows were tried on AI/ML research history. Other disciplines require their own methodological checks. Agentic AI symbols, single-peak arguments, LoRA, page numbers, colors and letter length remain versioned cases rather than universal constraints.

## Repository organization

Publication adds portable navigation, installation, checks and curated evidence to CreditAssignProcess. Manuscript, figures and submission sources outside `skills/` are preserved. The earlier report's statement that the project was read-only describes the trial phase, not the later authorized repository publication. Raw chats, obsolete umbrella copies, dependency caches, failed candidates and duplicate ZIP releases are not bundled.

Git uses LF for skill sources. Dated evidence is excluded from line-ending conversion and whitespace linting to preserve source hashes, generated SVG bytes and verbatim PDF extracts. Structural/link checks still cover its Markdown.

See the [publication checks](../evidence/2026-11-01/publication-checks.json) for the results of the current packaging and installer verification.
