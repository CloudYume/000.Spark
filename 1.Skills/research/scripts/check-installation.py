"""Exercise installation in an isolated temporary directory without touching user skills."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import tempfile
import subprocess

from install import install


def make_link(path: Path, destination: Path) -> str:
    try:
        path.symlink_to(destination, target_is_directory=True)
        return "symlink"
    except OSError:
        if os.name != "nt":
            raise
        result = subprocess.run(["cmd", "/c", "mklink", "/J", str(path), str(destination)], capture_output=True)
        if result.returncode:
            raise OSError("Cannot create symlink or junction for isolated test")
        return "junction"


def run_checks(root: Path) -> dict:
    checks = {}
    with tempfile.TemporaryDirectory(prefix="research-skill-check-") as temporary:
        target = Path(temporary) / "skills"
        preview = install(root, target, False, True)
        assert preview["selected"] == 35 and not target.exists()
        assert not (target.parent / "skill-backups").exists()
        checks["dry_run_creates_nothing"] = True
        first = install(root, target, False, False)
        assert len(list(target.iterdir())) == 35
        assert all(plan["action"] == "install" for plan in first["plans"])
        checks["first_install_35"] = True
        repeat = install(root, target, False, False)
        assert all(plan["action"] == "unchanged" for plan in repeat["plans"])
        assert repeat["backup"] is None
        checks["repeat_is_unchanged"] = True
        name = first["plans"][0]["name"]
        modified = target / name / "SKILL.md"
        local_content = modified.read_bytes() + b"\nLocal edit to preserve in backup.\n"
        modified.write_bytes(local_content)
        extra = target / name / "local-note.txt"
        extra.write_text("Preserve this addition.", encoding="utf-8")
        unrelated = target / "unrelated-skill"
        unrelated.mkdir()
        (unrelated / "keep.txt").write_text("Keep", encoding="utf-8")
        update = install(root, target, False, False)
        assert sum(plan["action"] == "update" for plan in update["plans"]) == 1
        backup = Path(update["backup"])
        assert (backup / name / "SKILL.md").read_bytes() == local_content
        assert modified.read_bytes() == (root / name / "SKILL.md").read_bytes()
        assert extra.read_text(encoding="utf-8") == "Preserve this addition."
        assert (unrelated / "keep.txt").read_text(encoding="utf-8") == "Keep"
        assert not backup.is_relative_to(target)
        checks["changed_skill_backed_up_and_restored"] = True
        checks["local_extras_and_unrelated_skills_preserved"] = True
        manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
        if manifest.get("project_context"):
            context = install(root, target, True, False)
            assert context["selected"] == 36 and (target / f"{manifest['project_context']['name']}/SKILL.md").is_file()
            checks["optional_context_36"] = True
        else:
            checks["optional_context_36"] = "skipped (standalone 35-skill hub)"
        try:
            install(root, root / "nested", False, True)
        except ValueError:
            checks["source_nested_target_rejected"] = True
        else:
            raise AssertionError("Source nesting was accepted")
        linked_target = Path(temporary) / "linked-target"
        try:
            link_type = make_link(linked_target, target)
        except OSError as error:
            checks["linked_target_rejected"] = {"status": "not tested", "reason": type(error).__name__}
        else:
            try:
                install(root, linked_target, False, True)
            except ValueError:
                checks["linked_target_rejected"] = {"status": "passed", "type": link_type}
            else:
                raise AssertionError("Linked target was accepted")
        victim = Path(temporary) / "external-skill"
        victim.mkdir()
        linked_skills = Path(temporary) / "linked-skills"
        linked_skills.mkdir()
        try:
            link_type = make_link(linked_skills / name, victim)
        except OSError as error:
            checks["linked_skill_rejected"] = {"status": "not tested", "reason": type(error).__name__}
        else:
            try:
                install(root, linked_skills, False, False)
            except ValueError:
                checks["linked_skill_rejected"] = {"status": "passed", "type": link_type}
            else:
                raise AssertionError("Linked skill was accepted")
            assert list(victim.iterdir()) == []
    return {"scope": "Isolated installer behavior; no model training or scientific validation.", "checks": checks}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    report = run_checks(Path(__file__).resolve().parents[1])
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
