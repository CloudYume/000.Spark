"""Validate this checked-in skill library with Python's standard library."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote


def scalar_fields(text: str, indent: str = "") -> dict[str, str]:
    """Read our single-line JSON-quoted YAML strings; this is not a general YAML parser."""
    fields = {}
    for line in text.splitlines():
        match = re.fullmatch(re.escape(indent) + r"([a-z_]+):\s*(.+)", line)
        if not match:
            continue
        key, value = match.groups()
        if value.startswith('"'):
            fields[key] = json.loads(value)
        elif key == "name" and re.fullmatch(r"[a-z0-9-]+", value):
            fields[key] = value
    return fields


def local_link_errors(path: Path) -> list[str]:
    problems = []
    for target in re.findall(r"\]\((<[^>]+>|[^)]+)\)", path.read_text(encoding="utf-8")):
        target = target.strip("<>").split("#", 1)[0]
        if not target or re.match(r"(?:[a-zA-Z][a-zA-Z0-9+.-]*:|/?[A-Za-z]:[/\\])", target):
            continue
        if not (path.parent / unquote(target)).exists():
            problems.append(f"Missing link: {path}: {target}")
    return problems


def validate(root: Path, official_validator: Path | None = None) -> dict:
    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    entries = manifest["skills"]
    errors = []
    if len(entries) < 35 or len({entry["name"] for entry in entries}) != len(entries):
        errors.append("The manifest must contain at least 35 distinct research skills with no duplicate names.")
    context = manifest.get("project_context")
    results = []
    for entry in entries + ([context] if context else []):
        name = entry["name"]
        directory = root / entry["path"]
        issues = []
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name) or len(name) >= 64:
            issues.append("Invalid skill name")
        if entry["path"] != name:
            issues.append("Skill path must be its own directory name")
        try:
            body = (directory / "SKILL.md").read_text(encoding="utf-8")
            if not body.startswith("---\n") or len(body.split("---", 2)) != 3:
                raise ValueError("Missing frontmatter")
            header = scalar_fields(body.split("---", 2)[1])
            interface = scalar_fields((directory / "agents/openai.yaml").read_text(encoding="utf-8"), "  ")
            if header.get("name") != name or not header.get("description"):
                issues.append("Invalid name or description in frontmatter")
            if not interface.get("display_name") or not 25 <= len(interface.get("short_description", "")) <= 64:
                issues.append("Missing display name or short description outside 25-64 characters")
            if "$" + name not in interface.get("default_prompt", ""):
                issues.append("Default prompt must explicitly invoke this skill")
            for file in directory.rglob("*"):
                if not file.is_file():
                    continue
                if file.suffix in {".md", ".yaml", ".py"}:
                    text = file.read_text(encoding="utf-8")
                    if re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", text):
                        issues.append(f"Control character: {file}")
                if file.suffix == ".md":
                    issues.extend(local_link_errors(file))
            if (not context or name != context["name"]) and re.search(r"[CD]:[/\\]", body):
                issues.append("Generic entrypoint contains a machine-specific absolute path")
            if official_validator:
                process = subprocess.run([sys.executable, "-X", "utf8", str(official_validator), str(directory)], capture_output=True, text=True, encoding="utf-8")
                if process.returncode:
                    issues.append("Official validator: " + process.stdout + process.stderr)
            results.append({"name": name, "kind": "context" if entry is context else "research", "entry_sha256": hashlib.sha256(body.encode()).hexdigest(), "errors": issues})
        except (OSError, ValueError, KeyError) as error:
            issues.append(f"{type(error).__name__}: {error}")
        errors.extend(f"{name}: {issue}" for issue in issues)
    for document in [root / "README.md", *sorted((root / "docs").glob("*.md")), *sorted((root / "evidence").rglob("*.md"))]:
        errors.extend(local_link_errors(document))
    return {"research_skills": len(entries), "project_contexts": 1 if context else 0, "checked": len(results), "metadata_scope": "The library's single-line JSON-quoted YAML schema; optional official validator performs its own full YAML validation.", "skills": results, "errors": errors}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--official-validator", type=Path)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    report = validate(args.root.resolve(), args.official_validator)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: report[key] for key in ["research_skills", "project_contexts", "checked", "errors"]}, ensure_ascii=False))
    return bool(report["errors"])


if __name__ == "__main__":
    sys.exit(main())
