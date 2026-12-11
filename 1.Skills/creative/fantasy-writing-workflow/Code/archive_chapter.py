# -*- coding: utf-8 -*-
"""西幻单章归档统一入口。

用法：
  python -B -X utf8 Code/archive_chapter.py --chapter N --final "<提交稿>" --title "<标题>" \
      --user-record "<主人提交原话/出处>" --confirm-final \
      [--draft "<AI底稿>" | --no-draft] [--model gemini] [--date YYYYMMDD] [--dry-run]
  python -B -X utf8 Code/archive_chapter.py --complete "<收据.json>"
  python -B -X utf8 Code/archive_chapter.py --verify "<收据.json>"  # 永远只读；历史共享件变化单独报告

一次运行完成：校验、正文入库、保存提交原文与底稿、重建三索引、跑自查、
刷新记忆清单、检查下一章、生成归档收据。语义同步项填收据后用 --complete 核验。
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import uuid
from datetime import datetime
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import paths  # noqa: E402

ROOT = paths.ROOT
LIB = ROOT / paths.DIR_CHAPTERS
SUBMIT_DIR = ROOT / paths.DIR_HISTORY_SUBMISSIONS
DRAFT_DIR = ROOT / paths.DIR_DRAFTS
RECEIPT_DIR = ROOT / paths.DIR_HISTORY_RECEIPTS
OUTPUT_DIR = ROOT / paths.DIR_OUTPUTS
PY = sys.executable
TODAY = datetime.now().strftime("%Y-%m-%d")
DATETAG = datetime.now().strftime("%Y%m%d")
ILLEGAL_TITLE = re.compile(r'[\\/:*?"<>|\r\n]')
OUTLINE_REL = paths.LEDGER_CHAPTER_PLAN
PREPARATION_REL = paths.STATE_PACKS_PREPARATION
COMPLETED = "归档同步已核验"
MECHANICAL_DONE = "机械归档完成，语义同步待核对"
SHA256_RE = re.compile(r"[0-9a-f]{64}")
SHARED_FILES = paths.ARCHIVE_SHARED_FILES


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def rel(path):
    return Path(path).resolve().relative_to(ROOT.resolve()).as_posix()


def strip_ws(s):
    return re.sub(r"\s", "", s)


def atomic_write(path, text):
    path = workspace_path(path, "原子写入目标")
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp-" + uuid.uuid4().hex[:8])
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    os.replace(tmp, path)


def run(cmd):
    return subprocess.run(cmd, cwd=str(ROOT), capture_output=True, text=True,
                          encoding="utf-8", errors="replace")


def workspace_path(value, label="路径"):
    """收据及写入路径必须在 ROOT 内；阻止 ..、junction/symlink 逃逸与硬链接写穿。"""
    if not isinstance(value, (str, Path)) or not str(value).strip():
        raise ValueError("%s为空或格式错误" % label)
    raw = Path(value)
    if ".." in raw.parts:
        raise ValueError("%s不允许父目录跳转：%s" % (label, value))
    path = (raw if raw.is_absolute() else ROOT / raw).resolve()
    root = ROOT.resolve()
    if not path.is_relative_to(root) or path == root:
        raise ValueError("%s必须在本工作区内：%s" % (label, value))
    if path.is_file() and path.stat().st_nlink != 1:
        raise ValueError("%s不允许文件硬链接：%s" % (label, value))
    return path


def receipt_relative(value, label="收据路径"):
    if not isinstance(value, str) or "\\" in value or ":" in value or Path(value).is_absolute():
        raise ValueError("%s须为工作区内正斜杠相对路径：%s" % (label, value))
    path = workspace_path(value, label)
    if path.relative_to(ROOT.resolve()).as_posix() != value:
        raise ValueError("%s不是规范相对路径：%s" % (label, value))
    return path


def check_current_pack_manifest():
    """共享 Z/manifest 历史漂移时，只读核当前受管产物；不重建、不放过手改卡。"""
    manifest = receipt_relative(paths.STATE_PACKS_MANIFEST, "当前受管清单")
    data = json.loads(manifest.read_text(encoding="utf-8-sig"))
    files = data.get("files") if isinstance(data, dict) else None
    if (not isinstance(data, dict) or data.get("version") != 2
            or data.get("scope") != "clean-workflow-v1"
            or not isinstance(files, dict) or not files
            or paths.PACK_Z_COMMON not in files):
        raise ValueError("当前受管清单格式错误或缺少Z包")
    for relp, digest in files.items():
        path = receipt_relative(relp, "当前受管产物")
        if not isinstance(digest, str) or not SHA256_RE.fullmatch(digest):
            raise ValueError("当前受管产物SHA256非法：%s" % relp)
        if not path.is_file() or sha(path) != digest:
            raise ValueError("当前受管产物缺失或哈希不符：%s" % relp)
    return len(files)


def historical_shared(relp):
    """白名单共享层；历史归档件、自查、正文及底稿永远不在此列。"""
    if relp in SHARED_FILES:
        return True
    p = Path(relp)
    return ((p.parts and p.parts[0] in (paths.DIR_CHARACTERS, paths.DIR_WORLD, paths.DIR_LEDGER)
             and p.suffix in (".txt", ".md", ".json"))
            or (p.parts[:2] == ("Memory", "project") and len(p.parts) == 3 and p.suffix == ".md"))


def guard_previous_receipts(chapter):
    """有未完成的上一章主收据就阻断；旧无收据存量兼容，备份不当作活收据。"""
    if chapter <= 1 or not RECEIPT_DIR.exists():
        return
    previous = chapter - 1
    blockers = []
    for path in sorted(RECEIPT_DIR.glob(paths.archive_receipt_glob(previous))):
        if ".before-" in path.name:
            continue
        safe = workspace_path(path, "上一章收据")
        try:
            rec = json.loads(safe.read_text(encoding="utf-8-sig"))
        except (OSError, UnicodeError, ValueError) as exc:
            blockers.append("%s（无法核对：%s）" % (path.name, exc))
            continue
        if not isinstance(rec, dict) or rec.get("chapter") != previous or rec.get("status") != COMPLETED or not rec.get("completed_at"):
            blockers.append("%s（%s）" % (path.name, rec.get("status") if isinstance(rec, dict) else "格式错误"))
            continue
        try:
            validate_receipt(safe)
        except (OSError, UnicodeError, ValueError, RuntimeError) as exc:
            blockers.append("%s（完成声明未通过只读复核：%s）" % (path.name, exc))
    if blockers:
        raise ValueError("上一章有未完成/中断收据，禁止跨章入库：" + "；".join(blockers)
                         + "。保留所有稿件，先按原收据核对实际落盘并完成同步；不得重跑入库或只改状态文字。")


def current_max_chapter():
    nums = []
    if LIB.is_dir():
        for p in LIB.glob("*.txt"):
            parsed = paths.parse_chapter_filename(p.name)
            if parsed:
                nums.append(parsed[0])
    return max(nums) if nums else 0


def sanitize_title(title):
    title = (title or "").strip()
    if not title:
        raise ValueError("标题为空")
    if ILLEGAL_TITLE.search(title):
        raise ValueError("标题含文件名非法字符")
    return title


def normalize_final(raw_bytes, chapter, title):
    text = raw_bytes.decode("utf-8-sig")
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = text.split("\n")
    while lines and not lines[-1].strip():
        lines.pop()
    while lines and not lines[0].strip():
        lines.pop(0)
    if not lines:
        raise ValueError("提交稿为空")
    first = lines[0].strip()
    m = re.match(r"^第\s*(\d+)\s*章\s*(.*)$", first)
    if m:
        n = int(m.group(1))
        t = m.group(2).strip()
        if n != chapter:
            raise ValueError("提交稿首行章号与 --chapter 冲突：%s" % first)
        if t and strip_ws(t) != strip_ws(title):
            raise ValueError("提交稿首行标题与 --title 冲突：%s" % first)
        body_src = lines[1:]
    else:
        body_src = lines
    out = []
    blank_pending = False
    para_count = 0
    body_chars = 0
    for ln in body_src:
        s = ln.strip()
        if not s:
            blank_pending = True
            continue
        if out and blank_pending:
            out.append("")
        out.append("　　" + s)
        blank_pending = False
        para_count += 1
        body_chars += len(strip_ws(s))
    while out and out[-1] == "":
        out.pop()
    if para_count == 0:
        raise ValueError("提交稿只有标题，没有正文")
    final_text = "第%d章 %s\n\n" % (chapter, title) + "\n".join(out) + "\n"
    return final_text, para_count, body_chars


def validate_draft(path, chapter):
    p = workspace_path(path, "底稿")
    if not p.is_file():
        raise ValueError("底稿不存在：%s" % p)
    text = p.read_text(encoding="utf-8-sig", errors="replace")
    first = next((s.strip() for s in text.splitlines() if s.strip()), "")
    m = re.match(r"^第\s*(\d+)\s*章", first)
    fn_num = paths.extract_draft_chapter(p.name)
    if m and int(m.group(1)) != chapter:
        raise ValueError("底稿首行章号不匹配：%s" % first)
    if fn_num is not None and fn_num != chapter:
        raise ValueError("底稿文件名章号不匹配：%s" % p.name)
    if not m and fn_num is None:
        raise ValueError("底稿文件名和首行都没有可识别的章号：%s" % p.name)
    return p, p.read_bytes()


def guard_unique_draft(chapter, selected=None):
    """只认根层主底稿；过程稿不参与，不自动选稿或搬移。"""
    selected = Path(selected).resolve() if selected is not None else None
    candidates = []
    if DRAFT_DIR.is_dir():
        for path in sorted(DRAFT_DIR.glob("*.txt")):
            if path.is_file() and paths.extract_draft_chapter(path.name) == chapter:
                candidates.append(path.resolve())
    names = "；".join(path.name for path in candidates)
    if len(candidates) > 1:
        raise ValueError(f"同章主底稿不唯一：{names}；请主人确认主底稿，其余移入 {paths.DIR_DRAFTS_WIP}/，不得自动选稿")
    if candidates and selected != candidates[0]:
        raise ValueError(f"本章已有主底稿：{names}；必须 --draft 指向该文件，禁止另复制或使用 --no-draft")
    if selected is not None and selected.parent == DRAFT_DIR.resolve() and candidates != [selected]:
        raise ValueError("根层主底稿须使用可识别的章号文件名：chapter-NNN-... 或 第NNN章-...；请主人确认后规范命名")


def sync_spec(chapter, title, final_rel, submitted_rel, draft_rel, scan_rel, daily_rel):
    return {
        "正文入库": {"required": [final_rel], "optional": False},
        "提交原文": {"required": [submitted_rel], "optional": False},
        "底稿": {"required": [draft_rel] if draft_rel else [], "optional": draft_rel is None},
        "三索引": {"required": [paths.INDEX_CHAPTERS, paths.INDEX_CHARACTERS, paths.INDEX_WORLD], "optional": False},
        "自查": {"required": [scan_rel] if scan_rel else [], "optional": scan_rel is None},
        "时间线": {"required": [paths.INDEX_TIMELINE], "optional": False},
        "章纲": {"required": [paths.LEDGER_CHAPTER_PLAN], "optional": False},
        "台账": {"required": [], "optional": True},
        "角色卡与设定": {"required": [], "optional": True},
        "进度件": {"required": [paths.STATE_PROGRESS, paths.CHAPTERS_README], "optional": False},
        "项目记忆": {"required": [paths.MEMORY_MAIN, daily_rel], "optional": False},
        "更新历史": {"required": [paths.HISTORY_CHANGELOG, paths.HISTORY_INDEX], "optional": False},
        "下一章": {"required": [], "optional": True},
    }


def empty_sync(spec, final_sha):
    out = {}
    for name, meta in spec.items():
        out[name] = {
            "status": "待核对",
            "basis_final_sha256": final_sha,
            "note": "",
            "files": {},
            "final_evidence": [],
            "required": meta["required"],
            "optional": meta["optional"],
        }
    return out


def file_hashes(path_list):
    out = {}
    for p in path_list:
        pp = Path(p)
        if not pp.is_absolute():
            pp = ROOT / pp
        pp = pp.resolve()
        if pp.is_file():
            out[rel(pp)] = sha(pp)
    return out


def first_body_sentence(final_text):
    for ln in final_text.split("\n")[1:]:
        s = ln.strip()
        if s and not s.startswith("第") and len(s) > 4:
            return s
    return final_text.split("\n")[0].strip()


def fill_mechanical(rec, final_path, submitted_path, draft_path, scan_path, index_stdout, scan_stdout, memory_stdout):
    final_sha = rec["final_sha256"]
    evidence = first_body_sentence(final_path.read_text(encoding="utf-8-sig"))
    rec["sync"]["正文入库"] = {
        "status": "已更新", "basis_final_sha256": final_sha,
        "note": "脚本入库：标题行＋段首全角缩进；正文用字未改；段数%s，正文字数%s。" % (rec["body_paragraphs"], rec["body_chars"]),
        "files": file_hashes([final_path]), "final_evidence": [evidence],
        "required": rec["sync_spec"]["正文入库"]["required"], "optional": False,
    }
    rec["sync"]["提交原文"] = {
        "status": "已更新", "basis_final_sha256": final_sha,
        "note": "主人提交件按原始字节保留。",
        "files": file_hashes([submitted_path]), "final_evidence": [evidence],
        "required": rec["sync_spec"]["提交原文"]["required"], "optional": False,
    }
    if draft_path:
        draft_first = next((s.strip() for s in draft_path.read_text(encoding="utf-8-sig", errors="replace").splitlines() if s.strip()), "")
        rec["sync"]["底稿"] = {
            "status": "已更新", "basis_final_sha256": final_sha,
            "note": "AI底稿按原始字节落盘；配对来源＝显式指定，未做语义同源认证。",
            "files": file_hashes([draft_path]), "final_evidence": [draft_first or evidence],
            "required": rec["sync_spec"]["底稿"]["required"], "optional": False,
        }
    else:
        rec["sync"]["底稿"] = {
            "status": "核对无变化", "basis_final_sha256": final_sha,
            "note": "主人直接定稿/无底稿；未配底稿。",
            "files": {}, "final_evidence": [evidence], "required": [], "optional": True,
        }
    rec["sync"]["三索引"] = {
        "status": "已更新", "basis_final_sha256": final_sha,
        "note": "脚本重建三索引：" + (index_stdout.strip().splitlines()[-1] if index_stdout.strip() else "ok"),
        "files": file_hashes([paths.INDEX_CHAPTERS, paths.INDEX_CHARACTERS, paths.INDEX_WORLD]),
        "final_evidence": [evidence], "required": rec["sync_spec"]["三索引"]["required"], "optional": False,
    }
    if scan_path and Path(scan_path).is_file():
        head = "\n".join(scan_stdout.strip().splitlines()[:3]) if scan_stdout.strip() else "自查已生成"
        rec["sync"]["自查"] = {
            "status": "已更新", "basis_final_sha256": final_sha,
            "note": "run_scan 已生成：" + head.replace("\n", " / "),
            "files": file_hashes([scan_path]), "final_evidence": [evidence],
            "required": rec["sync_spec"]["自查"]["required"], "optional": False,
        }
    else:
        rec["sync"]["自查"] = {
            "status": "待核对", "basis_final_sha256": final_sha,
            "note": "run_scan 未成功生成，需人工补跑后填写。",
            "files": {}, "final_evidence": [evidence], "required": [], "optional": True,
        }
    return rec


def outline_blocks(text):
    heads = list(re.finditer(r"^第([1-9]\d*)章[ \t]+[^\n]+$", text, re.M))
    blocks = {}
    for i, head in enumerate(heads):
        number = int(head[1])
        if number in blocks:
            raise ValueError("章纲章号重复：第%d章" % number)
        end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
        blocks[number] = text[head.start():end]
    if not blocks:
        raise ValueError("章纲没有可识别的章节段")
    return blocks


def archive_structure(chapter):
    """当前章退役状态真核验；不读取已用预设内容，不限制规划章数。"""
    outline = receipt_relative(OUTLINE_REL, "章纲")
    blocks = outline_blocks(outline.read_text(encoding="utf-8-sig"))
    notes = []
    if chapter in blocks:
        block = blocks[chapter]
        states = re.findall(r"^- 状态：([^\n]+)", block, re.M)
        if len(states) != 1 or not states[0].lstrip("*").startswith("已出稿并归档"):
            raise ValueError("章纲本章未唯一标记已归档：第%d章" % chapter)
        archive_rows = re.findall(r"^- 档案：([^\n]+)", block, re.M)
        pointers = [p for row in archive_rows for p in re.findall(r"`([^`]+)`", row)]
        if not pointers:
            raise ValueError("章纲本章缺少已用预设档案指针：第%d章" % chapter)
        for ptr in pointers:
            path = receipt_relative(ptr, "已用预设档案指针")
            if not ptr.startswith(paths.DIR_HISTORY + "/") or not path.is_file():
                raise ValueError(f"已用预设档案指针不在 {paths.DIR_HISTORY}/ 目录或文件不存在：{ptr}")
    elif chapter > max(blocks):
        notes.append("本章第%d章超出章纲当前施工范围（至第%d章）；未伪造已归档占位，须按主人后续章纲入口核对。" % (chapter, max(blocks)))
    else:
        raise ValueError("章纲施工范围内缺少本章段：第%d章" % chapter)
    prep = json.loads(receipt_relative(PREPARATION_REL, "准备清单").read_text(encoding="utf-8-sig"))
    if (not isinstance(prep, dict) or prep.get("version") != 2
            or prep.get("scope") != "clean-workflow-v1" or not isinstance(prep.get("chapters"), dict)):
        raise ValueError("现行准备清单结构错误（须version=2、当前scope及chapters对象）")
    for key, value in prep["chapters"].items():
        if not isinstance(key, str) or not re.fullmatch(r"[1-9]\d*", key) or not isinstance(value, dict):
            raise ValueError("现行准备清单章号/结构错误：%s" % key)
    if str(chapter) in prep["chapters"]:
        raise ValueError("已归档本章仍留在现行准备缓存：第%d章；须保留历史后停用，不能删除稿件。" % chapter)
    return notes


def next_chapter_check(chapter):
    """只读构建检查：待准备合法，结构错误显式报告；范围外不冒充缺章。"""
    next_chapter = chapter + 1
    result = {"chapter": next_chapter, "state": "STRUCTURE_ERROR", "returncode": None,
              "stdout": "", "stderr": "", "note": ""}
    try:
        blocks = outline_blocks(receipt_relative(OUTLINE_REL).read_text(encoding="utf-8-sig"))
        if next_chapter not in blocks:
            if next_chapter > max(blocks):
                result.update(state="OUT_OF_SCOPE", note="下一章第%d章超出章纲/构建器当前施工范围（至第%d章）；本章归档不因此失败，后续按主人章纲接点继续。" % (next_chapter, max(blocks)))
            else:
                result["stderr"] = "章纲施工范围内缺少下一章段：第%d章" % next_chapter
            return result
        if LIB.is_dir() and any((paths.parse_chapter_filename(p.name) or (None,))[0] == next_chapter for p in LIB.glob("*.txt")):
            result.update(state="ARCHIVED", note="下一章已有真实归档正文；历史核验不重建受管包。")
            return result
        check = run([PY, "-X", "utf8", "-B", str(ROOT / paths.SCRIPT_BUILD_PACKS),
                     "--chapter", str(next_chapter), "--check"])
        result.update(returncode=check.returncode, stdout=check.stdout, stderr=check.stderr,
                      state="CHECKED" if check.returncode == 0 else "STRUCTURE_ERROR")
        if check.returncode:
            result["note"] = "下一章结构/引用检查失败，须任务包会话定向处理；不宣称READY，不倒推本章归档失败。"
        else:
            result["note"] = "只读构建检查通过；允许待准备，本结果不是出稿READY背书。"
    except (OSError, ValueError, UnicodeError) as exc:
        result["stderr"] = str(exc)
        result["note"] = "下一章检查无法执行；保留完整诊断，不宣称READY。"
    return result


def canonical_receipt_spec(rec):
    chapter = rec.get("chapter")
    if type(chapter) is not int or chapter < 1:
        raise ValueError("收据chapter须为正整数")
    title = sanitize_title(rec.get("title"))
    final_rel = paths.chapter_rel(chapter, title)
    if rec.get("final_path") != final_rel:
        raise ValueError("收据正文路径与章号/标题不一致")
    submitted_rel = paths.submission_rel(chapter)
    draft_rel, scan_rel, daily_rel = rec.get("draft_path"), rec.get("scan_path"), rec.get("daily_path")
    for value, prefix, label in ((final_rel, paths.DIR_CHAPTERS + "/", "正文"),
                                 (submitted_rel, paths.DIR_HISTORY_SUBMISSIONS + "/", "提交原文"),
                                 (draft_rel, paths.DIR_DRAFTS + "/", "底稿"),
                                 (scan_rel, paths.DIR_OUTPUTS + "/", "自查"),
                                 (daily_rel, paths.DIR_MEMORY_PROJECT + "/", "当日日志")):
        if value is None and label == "底稿":
            continue
        receipt_relative(value, label)
        if not value.startswith(prefix):
            raise ValueError("%s路径不在规范目录：%s" % (label, value))
    if draft_rel and (Path(draft_rel).parent.as_posix() != paths.DIR_DRAFTS
                      or paths.extract_draft_chapter(Path(draft_rel).name) != chapter):
        raise ValueError(f"收据主底稿须在 {paths.DIR_DRAFTS}/ 根层且章号匹配，不得指向过程稿/别章")
    if not Path(scan_rel).name.startswith(f"chapter-{chapter:03d}-scan-"):
        raise ValueError("收据自查产物章号与本章不一致")
    if not paths.DAILY_MEMORY_RE.fullmatch(daily_rel):
        raise ValueError("收据当日日志路径格式错误")
    for label in ("final_sha256", "submitted_sha256"):
        if not isinstance(rec.get(label), str) or not SHA256_RE.fullmatch(rec[label]):
            raise ValueError("收据%s格式错误" % label)
    if draft_rel and (not isinstance(rec.get("draft_sha256"), str) or not SHA256_RE.fullmatch(rec["draft_sha256"])):
        raise ValueError("收据draft_sha256格式错误")
    for key in ("submitted_path", "draft_source"):
        if rec.get(key):
            workspace_path(rec[key], key)
    return sync_spec(chapter, title, final_rel, submitted_rel, draft_rel, scan_rel, daily_rel)


def check_spec_item(actual, expected, label, errors):
    if not isinstance(actual, dict):
        errors.append("%s：结构不是对象" % label)
        return
    required = actual.get("required")
    if (not isinstance(required, list) or any(not isinstance(p, str) for p in required)
            or len(required) != len(set(required)) or set(required) != set(expected["required"])):
        errors.append("%s：required与代码canonical规范不一致" % label)
    if type(actual.get("optional")) is not bool or actual["optional"] != expected["optional"]:
        errors.append("%s：optional与代码canonical规范不一致" % label)


def validate_manual_recovery(rec, errors):
    interrupted = bool(rec.get("error") or rec.get("actual") or rec.get("interrupted_at"))
    if not interrupted:
        return False
    recovery = rec.get("manual_recovery")
    if not isinstance(recovery, dict):
        errors.append("收据仍带中断证据；须保全稿件并记录manual_recovery，不能只改status/sync完成")
        return False
    original = {"error": rec.get("error"), "actual": rec.get("actual"), "interrupted_at": rec.get("interrupted_at")}
    expected_hash = hashlib.sha256(json.dumps(original, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
    if recovery.get("interruption_sha256") != expected_hash:
        errors.append("manual_recovery未绑定原始中断证据SHA256")
    if not isinstance(recovery.get("user_record"), str) or not recovery["user_record"].strip():
        errors.append("manual_recovery缺少主人恢复授权原话/出处")
    if recovery.get("basis_final_sha256") != rec.get("final_sha256"):
        errors.append("manual_recovery未绑定本章原始定稿SHA256")
    recovered_files = recovery.get("files")
    if not isinstance(recovered_files, dict):
        errors.append("manual_recovery.files须列出实际恢复产物SHA256")
        recovered_files = {}
    must_have = [rec.get("final_path"), paths.submission_rel(rec["chapter"]), rec.get("scan_path")]
    if rec.get("draft_path"):
        must_have.append(rec["draft_path"])
    if not set(must_have).issubset(recovered_files):
        errors.append("manual_recovery缺少正文/提交/底稿/实际自查恢复产物")
    for relp, digest in recovered_files.items():
        try:
            path = receipt_relative(relp, "恢复产物路径")
            if not path.is_file() or sha(path) != digest:
                errors.append("manual_recovery产物缺失或哈希不符：%s" % relp)
        except ValueError as exc:
            errors.append(str(exc))
    mechanical = rec.get("mechanical") or {}
    if not isinstance(mechanical, dict) or any(type(mechanical.get(k)) is not int or mechanical[k] != 0
                                               for k in ("index_returncode", "scan_returncode", "memory_returncode")):
        errors.append("manual_recovery须补齐成功机械复核记录（索引/自查/记忆returncode=0），当前产物还会再次只读核验")
    return True


def validate_receipt(receipt):
    path = workspace_path(receipt, "归档收据")
    expected_dir = RECEIPT_DIR.resolve()
    if expected_dir not in path.parents or path.suffix != ".json" or ".before-" in path.name:
        raise ValueError("只接受本工作区归档收据目录中的主收据，不接受before备份")
    raw_receipt = path.read_bytes()
    receipt_sha = hashlib.sha256(raw_receipt).hexdigest()
    rec = json.loads(raw_receipt.decode("utf-8-sig"))
    if not isinstance(rec, dict):
        raise ValueError("收据须为对象")
    errors, notes, drift, strict = [], [], {}, set()
    completed = rec.get("status") == COMPLETED
    if completed:
        try:
            datetime.fromisoformat(rec["completed_at"])
        except (KeyError, TypeError, ValueError):
            errors.append("完成收据缺少合法completed_at；不能只改status伪造完成")
    canonical = canonical_receipt_spec(rec)
    recovered = validate_manual_recovery(rec, errors)
    if not completed and rec.get("status") != MECHANICAL_DONE:
        if not (recovered and isinstance(rec.get("status"), str) and rec["status"].startswith("中断：")):
            errors.append("收据尚未达到机械归档完成态；中断须按实际落盘恢复，不能仅填写sync或改status完成")
    if recovered:
        notes.append("中断证据及原状态保留；本次核验显式manual_recovery及实际机械产物，不自动重跑入库或回滚。")
    editable = rec.get("sync_spec")
    sync = rec.get("sync")
    if not isinstance(editable, dict) or set(editable) != set(canonical):
        errors.append("sync_spec项目集合与代码canonical规范不一致（不得删除/增加关卡）")
        editable = editable if isinstance(editable, dict) else {}
    if not isinstance(sync, dict) or set(sync) != set(canonical):
        errors.append("sync项目集合与代码canonical规范不一致")
        sync = sync if isinstance(sync, dict) else {}
    final_path = receipt_relative(rec["final_path"], "正文")
    if not final_path.is_file() or sha(final_path) != rec["final_sha256"]:
        raise ValueError("正文入库件缺失或已变动；只读核验失败，不改历史收据")
    flat_final = strip_ws(final_path.read_text(encoding="utf-8-sig"))
    for name, spec in canonical.items():
        check_spec_item(editable.get(name), spec, "sync_spec." + name, errors)
        item = sync.get(name, {})
        check_spec_item(item, spec, "sync." + name, errors)
        if not isinstance(item, dict):
            continue
        if item.get("status") not in ("已更新", "核对无变化"):
            errors.append("%s：状态仍为%s" % (name, item.get("status")))
        if item.get("basis_final_sha256") != rec["final_sha256"]:
            errors.append("%s：核对依据不是本次定稿哈希" % name)
        if not isinstance(item.get("note"), str) or not item["note"].strip():
            errors.append("%s：缺少核对说明note" % name)
        files = item.get("files")
        if not isinstance(files, dict):
            errors.append("%s：files不是对象" % name)
            files = {}
        for required in spec["required"]:
            if required not in files:
                errors.append("%s：缺少应同步文件%s" % (name, required))
        if not spec["optional"] and not files:
            errors.append("%s：未填写files" % name)
        for relp, digest in files.items():
            try:
                file_path = receipt_relative(relp, "收据files路径")
            except ValueError as exc:
                errors.append(str(exc))
                continue
            if not isinstance(digest, str) or not SHA256_RE.fullmatch(digest):
                errors.append("%s：非法SHA256 %s" % (name, relp))
            elif not file_path.is_file():
                errors.append("%s：文件缺失%s（共享件也不得无解释消失）" % (name, relp))
            elif sha(file_path) != digest:
                if completed and historical_shared(relp):
                    drift[relp] = {"historical_sha256": digest, "current_sha256": sha(file_path)}
                else:
                    errors.append("%s：不可变件或未完成同步件哈希已变%s" % (name, relp))
            else:
                strict.add(relp)
        evidence = item.get("final_evidence")
        if not isinstance(evidence, list) or not evidence:
            errors.append("%s：缺少定稿原句final_evidence" % name)
        else:
            for ev in evidence:
                if not isinstance(ev, str) or not ev.strip() or strip_ws(ev) not in flat_final:
                    errors.append("%s：定稿原句为空或未命中" % name)
    for name, relp, expected_sha in (("提交原文", canonical["提交原文"]["required"][0], rec["submitted_sha256"]),
                                     ("底稿", rec.get("draft_path"), rec.get("draft_sha256"))):
        if relp and (not receipt_relative(relp).is_file() or sha(receipt_relative(relp)) != expected_sha):
            errors.append("%s与顶层原始SHA256不符" % name)
    try:
        guard_unique_draft(rec["chapter"], receipt_relative(rec["draft_path"]) if rec.get("draft_path") else None)
    except ValueError as exc:
        errors.append(str(exc))
    mechanical = rec.get("mechanical")
    if not isinstance(mechanical, dict) or type(mechanical.get("scan_returncode")) is not int or mechanical["scan_returncode"] != 0:
        errors.append("机械自查未成功；不能只改sync状态完成，须保留实际自查及成功机械记录")
    elif any(k in mechanical and (type(mechanical[k]) is not int or mechanical[k] != 0)
             for k in ("index_returncode", "memory_returncode")):
        errors.append("机械索引/记忆记录失败；须保留原诊断并定向补齐，不能以完成字样豁免")
    scan_path = receipt_relative(rec["scan_path"], "自查")
    if scan_path.is_file() and not scan_path.read_text(encoding="utf-8-sig").startswith("【自查】"):
        errors.append("自查产物不是run_scan汇总，须核对实际机械产物")
    try:
        notes.extend(archive_structure(rec["chapter"]))
    except (OSError, UnicodeError, ValueError) as exc:
        errors.append("本章归档结构：" + str(exc))
    checks = {}
    for label, command in (("三索引", [PY, "-X", "utf8", "-B", str(ROOT / paths.SCRIPT_BUILD_INDEX), "--check"]),
                           ("记忆清单", [PY, "-X", "utf8", "-B", str(ROOT / paths.SCRIPT_VERIFY_MEMORY), "--check"])):
        checked = run(command)
        checks[label] = {"returncode": checked.returncode, "stdout": checked.stdout, "stderr": checked.stderr}
        if checked.returncode:
            errors.append("当前%s只读核验失败：%s" % (label, (checked.stdout + checked.stderr).strip()))
    if completed and {paths.PACK_Z_COMMON, paths.STATE_PACKS_MANIFEST}.intersection(drift):
        try:
            checks["受管产物"] = {"returncode": 0, "file_count": check_current_pack_manifest()}
        except (OSError, UnicodeError, ValueError) as exc:
            errors.append("当前受管产物只读核验失败：" + str(exc))
    next_check = next_chapter_check(rec["chapter"])
    if errors:
        raise ValueError("归档只读核验未通过（不更改收据/稿件）：\n" + "\n".join(errors))
    if sha(path) != receipt_sha:
        raise ValueError("收据在核验期间已变化；停止，不写入任何完成状态")
    report = {"chapter": rec["chapter"], "receipt_sha256": receipt_sha, "already_completed": completed, "historical_shared_drift": drift,
              "strict_match_count": len(strict), "checks": checks, "next_chapter_check": next_check, "notes": notes}
    return path, rec, report


def print_verification(path, report):
    print("[只读核验] 第%03d章：不可变件/收据结构、本章停用、当前三索引与记忆清单通过。" % report["chapter"])
    print("历史共享件漂移：%d件（正常后续更新与历史快照分开，不重写历史收据）" % len(report["historical_shared_drift"]))
    for relp in sorted(report["historical_shared_drift"]):
        print("  [历史共享件更新] " + relp)
    for note in report["notes"]:
        print("  [范围说明] " + note)
    next_check = report["next_chapter_check"]
    print("下一章检查：%s；returncode=%s；%s" % (next_check["state"], next_check["returncode"], next_check["note"]))
    if next_check["state"] == "STRUCTURE_ERROR":
        print("[WARN] 下一章完整诊断（不背书READY）：")
        print(next_check["stdout"].rstrip())
        print(next_check["stderr"].rstrip())
    print("收据未修改：", path)


def verify(receipt):
    path, rec, report = validate_receipt(receipt)
    print_verification(path, report)
    return report


def complete(receipt):
    path, rec, report = validate_receipt(receipt)
    if report["already_completed"]:
        print_verification(path, report)
        return report
    if sha(path) != report["receipt_sha256"]:
        raise ValueError("收据在完成提交前变化；停止，不覆盖并发编辑")
    backup = workspace_path(path.with_name(path.stem + ".before-complete-" + uuid.uuid4().hex[:8] + ".json"), "收据备份")
    shutil.copy2(path, backup)
    if rec.get("manual_recovery"):
        rec["recovered_from_status"] = rec["status"]
    rec["status"] = COMPLETED
    rec["completed_at"] = datetime.now().isoformat(timespec="seconds")
    rec["completion_verification"] = report
    atomic_write(path, json.dumps(rec, ensure_ascii=False, indent=2) + "\n")
    print("归档完成：第%03d章《%s》；收据＝%s" % (rec["chapter"], rec["title"], path))
    next_check = report["next_chapter_check"]
    print("下一章：%s（不要求就绪）；%s" % (next_check["state"], next_check["note"]))
    if next_check["state"] == "STRUCTURE_ERROR":
        print("[WARN] 下一章结构/引用错误已完整记入completion_verification，不宣称READY。")
        print(next_check["stdout"] + next_check["stderr"])
    return report


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--chapter", type=int)
    p.add_argument("--final")
    p.add_argument("--title")
    p.add_argument("--confirm-final", action="store_true")
    p.add_argument("--user-record")
    group = p.add_mutually_exclusive_group()
    group.add_argument("--draft")
    group.add_argument("--no-draft", action="store_true")
    p.add_argument("--model", default="gemini")
    p.add_argument("--date", default=DATETAG)
    p.add_argument("--dry-run", action="store_true")
    validation = p.add_mutually_exclusive_group()
    validation.add_argument("--complete", help="首次完成核验；已完成收据仅只读复核")
    validation.add_argument("--verify", help="永远只读核验当前/历史收据，不更新完成状态或日期")
    a = p.parse_args(argv)
    if a.complete or a.verify:
        if any((a.chapter, a.final, a.title, a.confirm_final, a.user_record, a.draft, a.no_draft, a.dry_run)):
            p.error("--complete/--verify 不能与入库选项混用")
        return verify(a.verify) if a.verify else complete(a.complete)
    a.user_record = (a.user_record or "").strip()
    if not all((a.chapter, a.final, a.title, a.confirm_final, a.user_record)):
        p.error("必须指定 --chapter --final --title --user-record --confirm-final；不自动找稿")
    if not (a.draft or a.no_draft):
        p.error("必须显式 --draft <底稿> 或 --no-draft；不自动配对")
    chapter = a.chapter
    title = sanitize_title(a.title)
    max_ch = current_max_chapter()
    if chapter != max_ch + 1:
        raise ValueError("只接受下一章新增：当前至第%d章，本章应为第%d章" % (max_ch, max_ch + 1))
    guard_previous_receipts(chapter)
    src = workspace_path(a.final, "主人提交稿")
    if not src.is_file():
        raise ValueError("提交稿不存在：%s" % src)
    raw = src.read_bytes()
    final_text, para_count, body_chars = normalize_final(raw, chapter, title)
    final_bytes = ("\ufeff" + final_text).encode("utf-8")
    final_sha = hashlib.sha256(final_bytes).hexdigest()
    submitted_sha = hashlib.sha256(raw).hexdigest()
    final_rel = paths.chapter_rel(chapter, title)
    final_path = workspace_path(final_rel, "正文目标")
    if final_path.exists():
        raise ValueError("正文目标已存在，拒绝覆盖：%s" % final_rel)
    submitted_rel = paths.submission_rel(chapter)
    submitted_path = workspace_path(submitted_rel, "提交原文目标")
    if submitted_path.exists():
        raise ValueError("主人提交原文目标已存在，拒绝覆盖：%s" % submitted_rel)
    draft_path = None
    draft_rel = None
    draft_in_place = False
    if a.draft:
        dsrc, draw = validate_draft(a.draft, chapter)
        if dsrc == src:
            raise ValueError("底稿与提交稿不能为同一路径")
        guard_unique_draft(chapter, dsrc)
        if dsrc.parent == DRAFT_DIR.resolve():
            draft_in_place = True
            draft_rel = paths.DIR_DRAFTS + "/" + dsrc.name
            draft_path = dsrc
        else:
            draft_rel = paths.draft_rel(chapter, title, a.model, a.date)
            draft_path = workspace_path(draft_rel, "底稿目标")
            if draft_path.exists():
                raise ValueError(f"底稿目标已存在，拒绝覆盖：{draft_rel}（已在 {paths.DIR_DRAFTS}/ 的请直接 --draft 指向该文件）")
    if not a.draft:
        guard_unique_draft(chapter)
    daily_rel = paths.daily_memory_rel(TODAY)
    daily_path = workspace_path(daily_rel, "当日日志目标")
    scan_rel = paths.scan_report_rel(chapter, DATETAG, datetime.now().strftime("%H%M%S"))
    scan_path = workspace_path(scan_rel, "自查目标")
    spec = sync_spec(chapter, title, final_rel, submitted_rel, draft_rel, scan_rel, daily_rel)
    rec = {
        "chapter": chapter,
        "title": title,
        "status": "预检通过，尚未入库",
        "user_record": a.user_record,
        "submitted_path": str(src),
        "final_path": final_rel,
        "final_sha256": final_sha,
        "submitted_sha256": submitted_sha,
        "body_paragraphs": para_count,
        "body_chars": body_chars,
        "draft_path": draft_rel,
        "draft_source": str(dsrc) if a.draft else None,
        "draft_sha256": sha(dsrc) if a.draft else None,
        "scan_path": scan_rel,
        "daily_path": daily_rel,
        "sync_spec": spec,
        "sync": empty_sync(spec, final_sha),
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }
    if a.dry_run:
        print(json.dumps(rec, ensure_ascii=False, indent=2))
        return
    LIB.mkdir(parents=True, exist_ok=True)
    SUBMIT_DIR.mkdir(parents=True, exist_ok=True)
    DRAFT_DIR.mkdir(parents=True, exist_ok=True)
    RECEIPT_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    receipt = ROOT / paths.archive_receipt_rel(chapter, datetime.now().strftime("%Y%m%d-%H%M%S"), uuid.uuid4().hex[:8])
    atomic_write(receipt, json.dumps(rec, ensure_ascii=False, indent=2) + "\n")
    try:
        with open(submitted_path, "xb") as f:
            f.write(raw)
        with open(final_path, "xb") as f:
            f.write(final_bytes)
        if draft_path and not draft_in_place:
            with open(draft_path, "xb") as f:
                f.write(draw)
        if not daily_path.exists():
            daily_path.parent.mkdir(parents=True, exist_ok=True)
            daily_path.write_text("# %s\n" % TODAY, encoding="utf-8", newline="\n")
        idx = run([PY, "-X", "utf8", "-B", str(ROOT / paths.SCRIPT_BUILD_INDEX)])
        if idx.returncode:
            raise RuntimeError("建索引失败：" + (idx.stdout + idx.stderr))
        scan = run([PY, "-X", "utf8", "-B", str(ROOT / paths.SCRIPT_RUN_SCAN),
                    str(final_path), str(scan_path), "第%03d章归档自查" % chapter])
        memory = run([PY, "-X", "utf8", "-B", str(ROOT / paths.SCRIPT_VERIFY_MEMORY), "--refresh"])
        rec["mechanical"] = {
            "index_returncode": idx.returncode, "index_stdout": idx.stdout, "index_stderr": idx.stderr,
            "scan_returncode": scan.returncode, "scan_stdout": scan.stdout, "scan_stderr": scan.stderr,
            "memory_returncode": memory.returncode, "memory_stdout": memory.stdout, "memory_stderr": memory.stderr,
        }
        if scan.returncode or memory.returncode:
            raise RuntimeError("机械自查/记忆刷新未成功；保全已入库稿件，按收据定向恢复。"
                               + "\n自查：" + scan.stdout + scan.stderr + "\n记忆：" + memory.stdout + memory.stderr)
        next_check = next_chapter_check(chapter)
        rec = fill_mechanical(rec, final_path, submitted_path, draft_path, scan_path if scan.returncode == 0 else None, idx.stdout, scan.stdout, memory.stdout)
        rec["mechanical"] = {
            "index_stdout": idx.stdout.strip().splitlines()[-1] if idx.stdout.strip() else "",
            "index_returncode": idx.returncode,
            "scan_stdout_head": scan.stdout.strip().splitlines()[:3],
            "scan_returncode": scan.returncode,
            "memory_stdout": memory.stdout.strip().splitlines()[-1] if memory.stdout.strip() else "",
            "memory_returncode": memory.returncode,
            "next_chapter_check": next_check,
        }
        rec["status"] = MECHANICAL_DONE
        atomic_write(receipt, json.dumps(rec, ensure_ascii=False, indent=2) + "\n")
        print("[归档] 第%03d章《%s》机械入库完成。" % (chapter, title))
        print("正文：%s（%d 字 / %d 段）" % (final_rel, body_chars, para_count))
        print("提交原文：%s" % submitted_rel)
        print("底稿：%s" % (draft_rel or "无（--no-draft）"))
        print("收据：%s" % receipt)
        print("下一章检查：%s；returncode=%s；%s" % (next_check["state"], next_check["returncode"], next_check["note"]))
        if next_check["state"] == "STRUCTURE_ERROR":
            print("[WARN] 下一章结构/引用检查错误（完整诊断已存收据，不宣称READY）：")
            print(next_check["stdout"] + next_check["stderr"])
        print("下一步：集中同步 时间线／章纲退役指针与缓存／台账／角色卡与设定／进度／项目记忆／更新历史／下一章；")
        print("        先写好进度和记忆，再刷新记忆清单一次，最后集中填写收据同步项及实际哈希；不是只填收据文字。")
        print(f'        然后运行：python -B -X utf8 {paths.SCRIPT_ARCHIVE_CHAPTER} --complete "{receipt}"')
        print("        --complete 真验当前三索引/记忆，不重复入库；完成后不要再追加修改本轮受核文件。")
    except Exception as exc:
        rec["status"] = "中断：须核对实际落盘，不得直接重跑"
        rec["error"] = str(exc)
        rec["interrupted_at"] = datetime.now().isoformat(timespec="seconds")
        rec["recovery_instructions"] = [
            "保留正文、提交原文、底稿和本收据，禁止删除/回滚/重跑入库。",
            "先逐件对照收据原始SHA256及actual核实落盘；缺失机械产物由主人确认后定向补齐。",
            "重新只读核对三索引、实际自查及记忆清单；保留中断证据与主人恢复授权，不可只改status或sync。",
            "恢复须保留原status/error/actual/interrupted_at；填写manual_recovery：user_record=主人授权原话，basis_final_sha256=原定稿hash，interruption_sha256=本收据中断hash，files=实际正文/提交/底稿/自查hash；mechanical索引/自查/记忆returncode均0。先verify，再complete；未恢复不得跨章。",
        ]
        rec["actual"] = {
            "final_exists": final_path.exists(),
            "final_sha256": sha(final_path) if final_path.exists() else None,
            "submitted_exists": submitted_path.exists(),
            "draft_exists": draft_path.exists() if draft_path else None,
        }
        original = {"error": rec.get("error"), "actual": rec.get("actual"), "interrupted_at": rec.get("interrupted_at")}
        rec["interruption_sha256"] = hashlib.sha256(json.dumps(original, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()
        atomic_write(receipt, json.dumps(rec, ensure_ascii=False, indent=2) + "\n")
        raise RuntimeError("归档中断；保留所有文件，恢复依据：" + str(receipt)
                           + "；按recovery_instructions核实实际产物，不得重跑入库/仅改状态/跨章继续。") from exc


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError) as exc:
        print("归档失败：", exc, file=sys.stderr)
        raise SystemExit(1)
