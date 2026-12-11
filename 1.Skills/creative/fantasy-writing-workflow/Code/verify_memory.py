# -*- coding: utf-8 -*-
"""记忆完整性清单：项目便携版。

项目权威记忆＝`Memory/project/`（随工作区文件夹移动，不依赖用户级平台目录）。
刷清单：python -B -X utf8 Code/verify_memory.py [--refresh]
只读核对：python -B -X utf8 Code/verify_memory.py --check
--check 发现增/删/改或清单缺失时返回非 0；默认刷新前会把旧清单备份到 Memory/backups/。
"""
import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import paths  # noqa: E402

ROOT = paths.ROOT
MEM = ROOT / paths.DIR_MEMORY_PROJECT
MANIFEST = ROOT / paths.MEMORY_MANIFEST
BACKUP = ROOT / paths.DIR_MEMORY_BACKUPS


def check_path(path, root=ROOT):
    """拒绝越出工作区、链接和硬链接，避免意外写入其他位置。"""
    root = Path(root).resolve()
    path = Path(path)
    try:
        rel = path.relative_to(root)
    except ValueError as exc:
        raise ValueError("路径超出工作区：%s" % path) from exc
    current = root
    for part in rel.parts:
        current = current / part
        if current.is_symlink() or current.is_junction():
            raise ValueError("不允许链接或 junction：%s" % current)
        if current.is_file() and current.stat().st_nlink != 1:
            raise ValueError("不允许文件硬链接：%s" % current)


def sha256(path, root=ROOT):
    check_path(path, root)
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def list_files(directory, root=ROOT):
    check_path(directory, root)
    if not directory.is_dir():
        raise ValueError("记忆目录不存在或不是目录：%s" % directory)
    result = {}

    def visit(parent):
        for path in sorted(parent.iterdir()):
            check_path(path, root)
            if path.is_dir():
                visit(path)
            elif path.is_file():
                result[path.relative_to(directory).as_posix()] = sha256(path, root)
            else:
                raise ValueError("不支持的文件类型：%s" % path)

    visit(directory)
    return result


def read_manifest(root=ROOT):
    manifest_path = Path(root).resolve() / paths.MEMORY_MANIFEST
    check_path(manifest_path, root)
    if not manifest_path.is_file():
        raise ValueError("清单不存在：%s" % manifest_path)
    with manifest_path.open("r", encoding="utf-8") as stream:
        data = json.load(stream)
    if not isinstance(data, dict) or data.get("version") != 1:
        raise ValueError("清单格式不受支持")
    files = data.get("files")
    if not isinstance(files, dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in files.items()):
        raise ValueError("清单 files 字段格式错误")
    if data.get("authority") != paths.DIR_MEMORY_PROJECT:
        raise ValueError("清单 authority 声明不是当前权威目录")
    return files


def diff(files, expected):
    added = sorted(set(files) - set(expected))
    removed = sorted(set(expected) - set(files))
    changed = sorted(name for name in set(files) & set(expected) if files[name] != expected[name])
    return added, removed, changed


def refresh(root=ROOT):
    root = Path(root).resolve()
    mem = root / paths.DIR_MEMORY_PROJECT
    manifest_path = root / paths.MEMORY_MANIFEST
    backup = root / paths.DIR_MEMORY_BACKUPS
    files = list_files(mem, root)
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    check_path(backup, root)
    if manifest_path.exists():
        if not manifest_path.is_file():
            raise ValueError("清单路径不是文件：%s" % manifest_path)
        stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S-%fZ")
        target = backup / stamp / "manifest.json"
        check_path(target, root)
        target.parent.mkdir(parents=True, exist_ok=True)
        old_digest = sha256(manifest_path, root)
        with manifest_path.open("rb") as reader, target.open("xb") as writer:
            writer.write(reader.read())
        if sha256(target, root) != old_digest:
            raise ValueError("旧清单备份 hash 核验失败")
    manifest = {
        "version": 1,
        "authority": paths.DIR_MEMORY_PROJECT,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "scope": "project-memory-only",
        "files": files,
        "note": f"会话不自动注入记忆；接入时按 AGENTS.md / {paths.STATE_PROGRESS} 读取本目录。清单只覆盖当前项目记忆，不携带其他项目历史。",
    }
    check_path(manifest_path, root)
    with manifest_path.open("w", encoding="utf-8", newline="\n") as stream:
        json.dump(manifest, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    print("记忆清单已刷新：%d 份；%s" % (len(files), manifest_path))


def check(root=ROOT):
    root = Path(root).resolve()
    mem = root / paths.DIR_MEMORY_PROJECT
    current = list_files(mem, root)
    expected = read_manifest(root)
    added, removed, changed = diff(current, expected)
    if not (added or removed or changed):
        print("记忆清单核对通过：%d 份，无增/删/改。" % len(current))
        return 0
    print("记忆清单不一致：新增 %d／删除 %d／变更 %d" % (len(added), len(removed), len(changed)))
    for label, names in (("新增", added), ("删除", removed), ("变更", changed)):
        for name in names:
            print("  %s：%s" % (label, name))
    print(f"请人工确认后运行 `python -B -X utf8 {paths.SCRIPT_VERIFY_MEMORY} --refresh` 刷新清单。")
    return 1


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--check", action="store_true", help="只读核对，不写清单")
    group.add_argument("--refresh", action="store_true", help="刷新记忆清单（默认行为）")
    args = parser.parse_args(argv)
    try:
        if args.check:
            return check()
        refresh()
        return 0
    except (OSError, ValueError) as exc:
        print("记忆核对失败：%s" % exc, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
