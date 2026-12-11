# -*- coding: utf-8 -*-
"""一键初始化独立新书工作区脚手架（基于 fantasy-writing-workflow Skill 套件）。

用法：
    python -B -X utf8 Code/init_book.py "<target-dir>" [--force]

功能：
1. 将 Code/、Rules/、References/、Templates/forms/、AGENTS.md、README.md 复制至目标目录（自动排除 __pycache__ / *.pyc）。
2. 按 paths.WORKSPACE_DIRS 建齐全部 20 个新书运行目录。
3. 按 paths.WORKSPACE_STUBS 写入全部 14 份空白初始存根。
4. 在新书工作区内执行：
   - Code/build_index.py（生成初始空三索引）
   - Code/build_character_index.py（生成初始空角色卡索引）
   - Code/verify_memory.py --refresh（生成初始 Memory/manifest.json）
   - Code/build_packs.py --init-manifest（建立空 State/packs-manifest.json 保护基线）
   随后执行只读自检（build_index --check / verify_memory --check）。
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import paths  # noqa: E402

SKILL_ROOT = paths.ROOT


def _ignore_pycache(directory, names):
    return {n for n in names if n == "__pycache__" or n.endswith(".pyc")}


def _copy_tree(src: Path, dst: Path):
    shutil.copytree(src, dst, ignore=_ignore_pycache, dirs_exist_ok=True)


def _run_step(target: Path, script_rel: str, *args: str):
    cmd = [sys.executable, "-X", "utf8", "-B", str(target / script_rel), *args]
    res = subprocess.run(cmd, cwd=str(target), capture_output=True, text=True,
                         encoding="utf-8", errors="replace")
    if res.returncode != 0:
        raise RuntimeError(
            f"初始化步骤失败：{script_rel} {' '.join(args)}\n"
            f"stdout: {res.stdout}\nstderr: {res.stderr}"
        )
    return res


def init_book(target_dir, *, force: bool = False, skill_root: Path = SKILL_ROOT) -> Path:
    skill_root = Path(skill_root).resolve()
    target = Path(target_dir).resolve()
    if target == skill_root or target.is_relative_to(skill_root):
        raise ValueError(f"目标目录不能位于 Skill 本体目录内：{target}")
    if target.exists():
        if not target.is_dir():
            raise ValueError(f"目标路径已存在且不是目录：{target}")
        if any(target.iterdir()) and not force:
            raise ValueError(f"目标目录非空，拒绝覆盖（如需覆盖请显式加 --force）：{target}")
    target.mkdir(parents=True, exist_ok=True)

    # 1. 复制 Skill 代码、规则、参考与表单模板（排除 __pycache__）
    for rel_dir in (paths.DIR_CODE, paths.DIR_RULES, paths.DIR_REFERENCES, paths.DIR_TEMPLATE_FORMS):
        src_dir = skill_root / rel_dir
        if not src_dir.is_dir():
            raise FileNotFoundError(f"Skill 缺少必需目录：{src_dir}")
        _copy_tree(src_dir, target / rel_dir)

    for doc_name in ("AGENTS.md", "README.md"):
        src_doc = skill_root / doc_name
        if src_doc.is_file():
            shutil.copy2(src_doc, target / doc_name)

    # 2. 创建全部新书运行目录
    for rel_dir in paths.WORKSPACE_DIRS:
        (target / rel_dir).mkdir(parents=True, exist_ok=True)

    # 3. 写入全部空白初始存根
    for stub_src_rel, dest_rel in paths.WORKSPACE_STUBS.items():
        stub_src = skill_root / stub_src_rel
        if not stub_src.is_file():
            raise FileNotFoundError(f"Skill 缺少必需存根文件：{stub_src}")
        dest_path = target / dest_rel
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(stub_src, dest_path)

    # 4. 生成初始空索引、记忆清单、受管任务包空基线并做只读自检
    _run_step(target, paths.SCRIPT_BUILD_INDEX)
    _run_step(target, paths.SCRIPT_BUILD_CHARACTER_INDEX)
    _run_step(target, paths.SCRIPT_VERIFY_MEMORY, "--refresh")
    manifest_path = target / paths.STATE_PACKS_MANIFEST
    if not manifest_path.exists():
        _run_step(target, paths.SCRIPT_BUILD_PACKS, "--init-manifest")
    _run_step(target, paths.SCRIPT_BUILD_INDEX, "--check")
    _run_step(target, paths.SCRIPT_VERIFY_MEMORY, "--check")
    return target


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("target", help="新书工作区目标目录路径")
    parser.add_argument("--force", action="store_true", help="允许向非空目录初始化（谨慎使用）")
    args = parser.parse_args(argv)
    try:
        target = init_book(args.target, force=args.force)
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"[ERROR] 初始化失败：{exc}", file=sys.stderr)
        return 1
    print(f"[OK] 新书工作区已初始化完成：{target}")
    print(f"  - 目录骨架：{len(paths.WORKSPACE_DIRS)} 个运行目录")
    print(f"  - 初始存根：{len(paths.WORKSPACE_STUBS)} 份空白文件")
    print("  - 自检结果：三索引 / 角色卡索引 / 记忆清单 / 任务包空基线 全部就绪")
    print(f'下一步：填写 {paths.LEDGER_CHAPTER_PLAN}、{paths.DIR_CHARACTERS}/ 与 {paths.DIR_WORLD}/ 后运行 `python -B -X utf8 "{paths.SCRIPT_BUILD_PACKS}" --check`。')
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
