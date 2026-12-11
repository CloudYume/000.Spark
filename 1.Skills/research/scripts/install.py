"""Install the research skills; preserve a backup before updating an existing skill."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import stat
import sys

from validate import validate


def linked(path: Path) -> bool:
    if path.is_symlink():
        return True
    try:
        return bool(getattr(path.lstat(), "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0))
    except FileNotFoundError:
        return False


def install(root: Path, target: Path, include_context: bool, dry_run: bool) -> dict:
    validation = validate(root)
    if validation["errors"]:
        raise ValueError("Library validation failed: " + "; ".join(validation["errors"]))
    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    context = manifest.get("project_context")
    selected = manifest["skills"] + ([context] if include_context and context else [])
    if any(linked(path) for path in [target, *target.parents]):
        raise ValueError("The installation target must not pass through a symlink or junction")
    target = target.resolve()
    if target == root or target.is_relative_to(root):
        raise ValueError("Choose an installation target outside the source library")
    plans = []
    # Finish the read-only inventory before making any changes.
    for entry in selected:
        source, destination = root / entry["path"], target / entry["name"]
        if linked(destination):
            raise ValueError(f"Existing skill is a symlink or junction: {destination}")
        if destination.exists() and not destination.is_dir():
            raise ValueError(f"Destination is not a directory: {destination}")
        if destination.exists():
            for parent, directories, files in os.walk(destination, followlinks=False):
                if any(linked(Path(parent) / name) for name in directories + files):
                    raise ValueError(f"Existing skill contains a linked path: {destination}")
        changed = any(not (destination / file.relative_to(source)).is_file() or file.read_bytes() != (destination / file.relative_to(source)).read_bytes() for file in source.rglob("*") if file.is_file())
        plans.append({"name": entry["name"], "action": "unchanged" if not changed else "update" if destination.exists() else "install"})
    backup = target.parent / "skill-backups" / ("research-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ"))
    if not dry_run:
        for plan in plans:
            if plan["action"] == "unchanged":
                continue
            source, destination = root / plan["name"], target / plan["name"]
            if destination.exists():
                shutil.copytree(destination, backup / plan["name"])
            shutil.copytree(source, destination, dirs_exist_ok=True)
    return {"dry_run": dry_run, "target": str(target), "selected": len(plans), "plans": plans, "backup": str(backup) if any(plan["action"] == "update" for plan in plans) else None, "extra_destination_files": "Preserved; files outside the selected source skills are not removed."}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", type=Path, default=Path(os.environ.get("CODEX_HOME", str(Path.home() / ".codex"))) / "skills")
    parser.add_argument("--include-project-context", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    try:
        report = install(Path(__file__).resolve().parents[1], args.target, args.include_project_context, args.dry_run)
    except (OSError, ValueError) as error:
        print(f"Installation failed: {error}", file=sys.stderr)
        return 1
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
