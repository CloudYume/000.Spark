# -*- coding: utf-8 -*-
"""Single source of truth for paths, filenames, and workspace layout.

All scripts in ``Code/`` and tests in ``Tests/`` import path constants and
filename builders from this module instead of duplicating literal paths.

Works identically both inside the Skill repository (``000.Spark/1.Skills/creative/fantasy-writing-workflow``)
and inside any standalone book workspace initialized by ``Code/init_book.py``.
"""

from pathlib import Path
import re

# ---------------------------------------------------------------------------
# Root resolution
# ---------------------------------------------------------------------------

CODE_DIR = Path(__file__).resolve().parent
ROOT = CODE_DIR.parent


def resolve_root(root=None) -> Path:
    """Return an explicit workspace root as ``Path``, defaulting to ``ROOT``."""
    return ROOT if root is None else Path(root).resolve()


def rel_posix(path, root=ROOT) -> str:
    """Return POSIX relative path of ``path`` under ``root``."""
    return Path(path).resolve().relative_to(Path(root).resolve()).as_posix()


# ---------------------------------------------------------------------------
# Skill & shared top-level directories (Title Case, no numeric prefixes)
# ---------------------------------------------------------------------------

DIR_CODE = "Code"
DIR_RULES = "Rules"
DIR_REFERENCES = "References"
DIR_TEMPLATES = "Templates"
DIR_TESTS = "Tests"

DIR_TOLKIEN = "References"
DIR_TOLKIEN_SLICES = "References/slices"
DIR_TOLKIEN_SAMPLES = "References/samples"
DIR_TEMPLATE_FORMS = "Templates/forms"
DIR_WORKSPACE_STUBS = "Templates/workspace-stubs"

# ---------------------------------------------------------------------------
# Book workspace runtime directories (created by Code/init_book.py)
# ---------------------------------------------------------------------------

DIR_CHAPTERS = "Chapters"
DIR_CHARACTERS = "Characters"
DIR_WORLD = "World"
DIR_LEDGER = "Ledger"
DIR_DRAFTS = "Drafts"
DIR_DRAFTS_WIP = "Drafts/wip"
DIR_PACKS = "Packs"
DIR_PACKS_HANDOFF = "Packs/handoff"
DIR_PACKS_RECEIPTS = "Packs/receipts"
DIR_MEMORY = "Memory"
DIR_MEMORY_PROJECT = "Memory/project"
DIR_MEMORY_BACKUPS = "Memory/backups"
DIR_HISTORY = "History"
DIR_HISTORY_SUBMISSIONS = "History/submissions"
DIR_HISTORY_RECEIPTS = "History/receipts"
DIR_HISTORY_PREP_BACKUPS = "History/prep-backups"
DIR_OUTPUTS = "Outputs"
DIR_OUTPUTS_DIFF_REVIEW = "Outputs/diff-review"
DIR_STATE = "State"
DIR_INDEX = "Index"

WORKSPACE_DIRS = (
    DIR_CHAPTERS,
    DIR_CHARACTERS,
    DIR_WORLD,
    DIR_LEDGER,
    DIR_DRAFTS,
    DIR_DRAFTS_WIP,
    DIR_PACKS,
    DIR_PACKS_HANDOFF,
    DIR_PACKS_RECEIPTS,
    DIR_MEMORY,
    DIR_MEMORY_PROJECT,
    DIR_MEMORY_BACKUPS,
    DIR_HISTORY,
    DIR_HISTORY_SUBMISSIONS,
    DIR_HISTORY_RECEIPTS,
    DIR_HISTORY_PREP_BACKUPS,
    DIR_OUTPUTS,
    DIR_OUTPUTS_DIFF_REVIEW,
    DIR_STATE,
    DIR_INDEX,
)

# ---------------------------------------------------------------------------
# Rules (8 files under Rules/, all lowercase kebab-case)
# ---------------------------------------------------------------------------

RULE_CORE_CRAFT = "Rules/core-craft-v4.txt"
RULE_ANTI_OVERFIT = "Rules/anti-overfit-protocol-v4.txt"
RULE_LEXICON = "Rules/lexicon-v4.txt"
RULE_OVERFIT_HANDBOOK = "Rules/overfit-handbook-v2.txt"
RULE_STYLE_CARD = "Rules/style-card.md"
RULE_CHAPTER_QUICK_CARD = "Rules/chapter-quick-card-v2.txt"
RULE_OVERFIT_REDLINE_CARD = "Rules/overfit-redline-card.txt"
RULE_PREP_SCHEMA = "Rules/prep-schema.md"

# Fixed 5-piece canonical rules required by full-read-v1 task packs (order preserved)
FULL_READ_RULES = (
    RULE_CORE_CRAFT,
    RULE_ANTI_OVERFIT,
    RULE_LEXICON,
    RULE_OVERFIT_HANDBOOK,
    RULE_STYLE_CARD,
)

ALL_RULE_FILES = FULL_READ_RULES + (
    RULE_CHAPTER_QUICK_CARD,
    RULE_OVERFIT_REDLINE_CARD,
    RULE_PREP_SCHEMA,
)

# ---------------------------------------------------------------------------
# Tolkien style reference corpus (References/)
# ---------------------------------------------------------------------------

TOLKIEN_FULL_SAMPLE = "References/full-sample.txt"
TOLKIEN_STATS = "References/stats.txt"
TOLKIEN_SLICES_INDEX = "References/slices/index.md"
TOLKIEN_SAMPLES_GUIDE = "References/samples/pairing-guide.md"

TOLKIEN_SLICE_FILES = (
    "01-shadow-of-the-past-lore.txt",
    "02-old-forest-mystery.txt",
    "03-dwarf-ballad-verse.txt",
    "04-knife-in-the-dark-tension.txt",
    "05-council-of-elrond-ensemble.txt",
    "06-bridge-of-khazad-dum-combat.txt",
    "07-lothlorien-elven-scenery.txt",
    "08-shelobs-lair-horror.txt",
    "09-grey-havens-parting.txt",
)

TOLKIEN_SAMPLE_FILES = (
    "01-lore-rumor-folk.txt",
    "02-scenery-eerie.txt",
    "03-ballad-verse.txt",
    "04-tense-encounter.txt",
    "05-lore-council-ensemble.txt",
    "06-combat-terror.txt",
    "07-bright-scenery.txt",
    "08-horror-lair.txt",
    "09-parting-closure.txt",
)

# ---------------------------------------------------------------------------
# Templates (forms/ + workspace-stubs/)
# ---------------------------------------------------------------------------

FORM_CHAPTER_DISCUSSION = "Templates/forms/chapter-discussion.txt"
FORM_CHARACTER_CARD = "Templates/forms/character-card.txt"
FORM_WORLD_SETTING = "Templates/forms/world-setting.txt"

# ---------------------------------------------------------------------------
# Managed runtime files inside a book workspace
# ---------------------------------------------------------------------------

# Chapters
CHAPTERS_README = "Chapters/readme.txt"

# Ledger (narrative ledgers; old book numbers 14/15/25/26 removed)
LEDGER_FORESHADOWING = "Ledger/foreshadowing.txt"
LEDGER_ENTITY_STATUS = "Ledger/entity-status.txt"
LEDGER_REVEAL_BOUNDARIES = "Ledger/reveal-boundaries.txt"
LEDGER_CHAPTER_PLAN = "Ledger/chapter-plan.txt"

# State (replaces misnamed tmp/ and mixed JSONs previously in 检索/)
STATE_PACKS_PREPARATION = "State/packs-preparation.json"
STATE_PACKS_MANIFEST = "State/packs-manifest.json"
STATE_PACKS_REPORT = "State/packs-report.txt"
STATE_PROGRESS = "State/progress.md"
STATE_PRESENCE_OVERRIDES = "State/presence-overrides.json"
STATE_SPECIAL_CHAPTERS = "State/special-chapters.json"
STATE_OVERFIT_LEDGER = "State/overfit-ledger.json"

# Index (all generated static indexes & search outputs)
INDEX_CHAPTERS = "Index/chapters.md"
INDEX_CHARACTERS = "Index/characters.md"
INDEX_WORLD = "Index/world.md"
INDEX_TIMELINE = "Index/timeline.md"
INDEX_CHARACTER_CARDS = "Index/character-cards.md"
INDEX_BUILD_LOG = "Index/build-log.txt"
INDEX_SEARCH_DIGEST = "Index/search-digest.txt"
INDEX_SEARCH_FULL = "Index/search-full.txt"

# Packs
PACK_Z_COMMON = "Packs/z-common-rules.txt"
PACK_USAGE = "Packs/usage.txt"
PACK_MANAGED_RESIDUALS = frozenset({
    PACK_Z_COMMON,
    PACK_USAGE,
    STATE_PACKS_REPORT,
})

# Memory
MEMORY_MAIN = "Memory/project/memory.md"
MEMORY_MANIFEST = "Memory/manifest.json"

# History
HISTORY_CHANGELOG = "History/workflow-changelog.txt"
HISTORY_INDEX = "History/index.txt"

# Shared mutable files allowed to drift across historical completed archive receipts
ARCHIVE_SHARED_FILES = frozenset({
    LEDGER_CHAPTER_PLAN,
    STATE_PACKS_PREPARATION,
    STATE_PROGRESS,
    CHAPTERS_README,
    INDEX_CHAPTERS,
    INDEX_CHARACTERS,
    INDEX_WORLD,
    INDEX_TIMELINE,
    INDEX_CHARACTER_CARDS,
    STATE_PRESENCE_OVERRIDES,
    PACK_Z_COMMON,
    STATE_PACKS_MANIFEST,
    MEMORY_MANIFEST,
    HISTORY_CHANGELOG,
    HISTORY_INDEX,
})

# Stub-to-workspace mapping consumed by Code/init_book.py
WORKSPACE_STUBS = {
    "Templates/workspace-stubs/chapters-readme.txt": CHAPTERS_README,
    "Templates/workspace-stubs/foreshadowing.txt": LEDGER_FORESHADOWING,
    "Templates/workspace-stubs/entity-status.txt": LEDGER_ENTITY_STATUS,
    "Templates/workspace-stubs/reveal-boundaries.txt": LEDGER_REVEAL_BOUNDARIES,
    "Templates/workspace-stubs/chapter-plan.txt": LEDGER_CHAPTER_PLAN,
    "Templates/workspace-stubs/workflow-changelog.txt": HISTORY_CHANGELOG,
    "Templates/workspace-stubs/history-index.txt": HISTORY_INDEX,
    "Templates/workspace-stubs/progress.md": STATE_PROGRESS,
    "Templates/workspace-stubs/packs-preparation.json": STATE_PACKS_PREPARATION,
    "Templates/workspace-stubs/presence-overrides.json": STATE_PRESENCE_OVERRIDES,
    "Templates/workspace-stubs/special-chapters.json": STATE_SPECIAL_CHAPTERS,
    "Templates/workspace-stubs/overfit-ledger.json": STATE_OVERFIT_LEDGER,
    "Templates/workspace-stubs/memory.md": MEMORY_MAIN,
    "Templates/workspace-stubs/timeline-index.md": INDEX_TIMELINE,
}

# ---------------------------------------------------------------------------
# Code scripts (all centralized under Code/)
# ---------------------------------------------------------------------------

SCRIPT_PATHS = "Code/paths.py"
SCRIPT_INIT_BOOK = "Code/init_book.py"
SCRIPT_BUILD_PACKS = "Code/build_packs.py"
SCRIPT_PREP_PIPELINE = "Code/prep_pipeline.py"
SCRIPT_PROSE_METRICS = "Code/prose_metrics.py"
SCRIPT_RUN_SCAN = "Code/run_scan.py"
SCRIPT_HEALTH_CHECK = "Code/health_check.py"
SCRIPT_DRAFT_ENTRY = "Code/draft_entry.py"
SCRIPT_READING_GATE = "Code/reading_gate.py"
SCRIPT_ARCHIVE_CHAPTER = "Code/archive_chapter.py"
SCRIPT_BUILD_INDEX = "Code/build_index.py"
SCRIPT_BUILD_CHARACTER_INDEX = "Code/build_character_index.py"
SCRIPT_SEARCH_CHAPTERS = "Code/search_chapters.py"
SCRIPT_GLOSSARY = "Code/glossary.py"
SCRIPT_READ_DRAFT = "Code/read_draft.py"
SCRIPT_OVERFIT_DIFF = "Code/overfit_diff.py"
SCRIPT_OVERFIT_SUMMARY = "Code/overfit_summary.py"
SCRIPT_VERIFY_MEMORY = "Code/verify_memory.py"

ALL_CODE_SCRIPTS = (
    SCRIPT_PATHS,
    SCRIPT_INIT_BOOK,
    SCRIPT_BUILD_PACKS,
    SCRIPT_PREP_PIPELINE,
    SCRIPT_PROSE_METRICS,
    SCRIPT_RUN_SCAN,
    SCRIPT_HEALTH_CHECK,
    SCRIPT_DRAFT_ENTRY,
    SCRIPT_READING_GATE,
    SCRIPT_ARCHIVE_CHAPTER,
    SCRIPT_BUILD_INDEX,
    SCRIPT_BUILD_CHARACTER_INDEX,
    SCRIPT_SEARCH_CHAPTERS,
    SCRIPT_GLOSSARY,
    SCRIPT_READ_DRAFT,
    SCRIPT_OVERFIT_DIFF,
    SCRIPT_OVERFIT_SUMMARY,
    SCRIPT_VERIFY_MEMORY,
)

# ---------------------------------------------------------------------------
# Dynamic filename patterns & builders (all English kebab-case, zero '_')
# ---------------------------------------------------------------------------

PACK_CARD_RE = re.compile(r"^chapter-(\d{3,})-pack\.txt$")
CHAPTER_FILENAME_RE = re.compile(
    r"^(?:chapter-(\d{3,})-(.+)|第(\d{3,})章\s+(.+))\.txt$"
)
DRAFT_CHAPTER_RE = re.compile(r"^(?:chapter-(\d+)|第(\d+)章)(?:[-.\s]|$)")
DAILY_MEMORY_RE = re.compile(r"^Memory/project/\d{4}-\d{2}-\d{2}\.md$")

HANDOFF_INPUT_NAME = "input.md"
HANDOFF_MANIFEST_NAME = "manifest.json"
DIFF_STATS_NAME = "overfit-stats.txt"
DIFF_LINES_NAME = "overfit-diff.txt"
DIFF_METRICS_NAME = "overfit-metrics.json"


def pack_card_name(chapter: int) -> str:
    return f"chapter-{chapter:03d}-pack.txt"


def pack_card_rel(chapter: int) -> str:
    return f"{DIR_PACKS}/{pack_card_name(chapter)}"


def pack_receipt_rel(chapter: int, session_id: str) -> str:
    return f"{DIR_PACKS_RECEIPTS}/chapter-{chapter:03d}/{session_id}.json"


def handoff_dir_rel(chapter: int, handoff_id: str) -> str:
    return f"{DIR_PACKS_HANDOFF}/chapter-{chapter:03d}-{handoff_id}"


def chapter_rel(chapter: int, title: str) -> str:
    return f"{DIR_CHAPTERS}/chapter-{chapter:03d}-{title}.txt"


def parse_chapter_filename(filename: str):
    """Return ``(chapter_num, title)`` or ``None`` for a chapter filename."""
    m = CHAPTER_FILENAME_RE.match(filename)
    if not m:
        return None
    if m.group(1) is not None:
        return int(m.group(1)), m.group(2)
    return int(m.group(3)), m.group(4)


def draft_rel(chapter: int, title: str, model: str, date_tag: str) -> str:
    return f"{DIR_DRAFTS}/chapter-{chapter:03d}-draft-{title}-{model}-{date_tag}.txt"


def extract_draft_chapter(filename: str):
    """Return integer chapter number from a draft filename, or ``None``."""
    m = DRAFT_CHAPTER_RE.match(filename)
    if not m:
        return None
    return int(m.group(1) or m.group(2))


def submission_rel(chapter: int) -> str:
    return f"{DIR_HISTORY_SUBMISSIONS}/chapter-{chapter:03d}-submission.txt"


def archive_receipt_rel(chapter: int, stamp: str, uid: str) -> str:
    return f"{DIR_HISTORY_RECEIPTS}/chapter-{chapter:03d}-{stamp}-{uid}.json"


def archive_receipt_glob(chapter: int) -> str:
    return f"chapter-{chapter:03d}-*.json"


def scan_report_rel(chapter: int, date_tag: str, time_tag: str) -> str:
    return f"{DIR_OUTPUTS}/chapter-{chapter:03d}-scan-{date_tag}-{time_tag}.txt"


def daily_memory_rel(date_str: str) -> str:
    return f"{DIR_MEMORY_PROJECT}/{date_str}.md"
