# -*- coding: utf-8 -*-
"""Code/draft_entry.py  西幻出稿只读检查 / 出稿输入构建

用法：
    python -B -X utf8 Code/draft_entry.py inspect --chapter 1 [--json]
    python -B -X utf8 Code/draft_entry.py build   --chapter 1 [--handoff-id ID]

纪律：
     inspect 只读；build 只新增交接目录，不覆盖、不改任务卡与Z包。
     复用 Code/health_check.py 的 check_pack，不复制校验逻辑。
     固定路径按章号拼接，禁止 glob 猜测。
     投喂模式按章声明：legacy＝任务卡＋Z合并件；full-read-v1＝合并件只列清单，
     真实源件由出稿会话用原生read完整读取并留阅读回执。

状态：
    READY     当前源件/manifest/批准态通过，未归档且无主底稿（材料就绪，不等于已读）
    PREPARED  材料在但未明确声明就绪（不得出稿）
    BLOCKED   缺件、来源过期、体检 ERROR、已归档或已有主底稿

退出码：0 READY ／ 3 PREPARED ／ 2 BLOCKED
"""
import argparse
import hashlib
import importlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import paths  # noqa: E402

ROOT = paths.ROOT
PACKS = ROOT / paths.DIR_PACKS
HANDOFF = ROOT / paths.DIR_PACKS_HANDOFF
STYLE_CARD = paths.RULE_STYLE_CARD

_CORE = None


def health_module():
    global _CORE
    if _CORE is None:
        _CORE = importlib.import_module("health_check")
    return _CORE


def card_path(chapter):
    return ROOT / paths.pack_card_rel(chapter)


def zpack_path():
    return ROOT / paths.PACK_Z_COMMON


def rel(path):
    try:
        return Path(path).resolve().relative_to(ROOT.resolve()).as_posix()
    except ValueError:
        return str(path)


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_file(path):
    return sha256_bytes(Path(path).read_bytes())


def card_status(text):
    m = re.search(r"^状态[：:]\s*(.+)$", text, re.M)
    return m.group(1).strip() if m else ""


def collect(chapter):
    blockers, warns, notes = [], [], []
    files = {}
    for key, label, path in (("card", "任务卡", card_path(chapter)),
                             ("z", "Z-通用规则包", zpack_path())):
        ok = path.is_file()
        files[key] = {"path": rel(path), "exists": ok,
                      "bytes": path.stat().st_size if ok else 0,
                      "sha256": sha256_file(path) if ok else None}
        if not ok:
            blockers.append("缺少%s：%s" % (label, rel(path)))

    status = ""
    if files["card"]["exists"]:
        try:
            status = card_status(card_path(chapter).read_text(encoding="utf-8-sig"))
        except OSError as exc:
            blockers.append("任务卡无法读取：%s" % exc)
        notes.append("任务卡状态：%s" % (status or "（未声明）"))

    health_errors, health_warns, stats = [], [], {}
    if files["card"]["exists"] and files["z"]["exists"]:
        try:
            health_errors, health_warns, stats = health_module().check_pack(chapter)
        except Exception as exc:
            blockers.append("体检无法执行：%s" % exc)
    blockers += ["体检 ERROR：%s" % e for e in health_errors]
    warns += ["体检 WARN：%s" % w for w in health_warns]
    if stats:
        notes.append("投喂合计 %.1f KB" % (stats.get("total_bytes", 0) / 1024))
        if stats.get('input_mode') == 'full-read-v1':
            notes.append('完整必读源件%d件 / %.1f KB；READY只表示材料齐，按清单实际read后才能开写' % (
                stats.get('reading_files', 0), stats.get('reading_bytes', 0)/1024))
        else:
            notes.append("切片 设定%d / 人物%d" % (stats.get("设定切片", 0), stats.get("人物切片", 0)))
            notes.append("文风卡 %s" % ("有" if stats.get("style_card") else "缺"))

    drafts_dir = ROOT / paths.DIR_DRAFTS
    if drafts_dir.is_dir():
        for draft in drafts_dir.glob('*.txt'):
            if paths.extract_draft_chapter(draft.name) == chapter:
                blockers.append('本章已有主底稿：%s；需主人点名重出并先确认旧稿入过程稿，不自动覆盖' % rel(draft))
    ready = status.startswith("出稿就绪（")
    if blockers:
        state = "BLOCKED"
    elif ready:
        state = "READY"
    else:
        state = "PREPARED"

    result = {"chapter": chapter, "state": state, "files": files,
              "blockers": blockers, "warnings": warns, "notes": notes,
              "card_status": status, 'input_mode': stats.get('input_mode', 'legacy'),
              'reading_plan': stats.get('reading_plan', [])}
    return result


def print_report(result):
    print("[西幻出稿入口] inspect 第%d章（只读）" % result["chapter"])
    print("状态：%s" % result["state"])
    print("固定路径：")
    for key, label in (("card", "任务卡"), ("z", "Z-通用规则包")):
        item = result["files"][key]
        mark = "OK  " if item["exists"] else "MISS"
        size = ("  %d bytes" % item["bytes"]) if item["exists"] else ""
        print("  %s %s %s%s" % (mark, label, item["path"], size))
    for title, items in (("阻断项", result["blockers"]),
                         ("警告", result["warnings"]),
                         ("已备材料", result["notes"])):
        if items:
            print("%s：" % title)
            for it in items:
                print("   %s" % it)
    if result["state"] == "READY":
        if result.get("input_mode") == "full-read-v1":
            print("结论：任务卡声明就绪且体检无 ERROR；出稿会话须先按■ 完整阅读清单完整读取全部源件并留回执，再动笔。")
        else:
            print("结论：任务卡声明就绪且体检无 ERROR；主人令落地任务包即已授权，可直接出稿。")
    elif result["state"] == "PREPARED":
        print("结论：材料在，但任务卡未声明就绪；不要出稿，先补准备。")
    else:
        print("结论：存在阻断项；先修卡，不要让写作模型自行修复。")


def run_inspect(chapter, as_json=False):
    if chapter <= 0:
        print("章号必须为正整数", file=sys.stderr)
        return 2
    result = collect(chapter)
    if as_json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print_report(result)
    return {"READY": 0, "PREPARED": 3, "BLOCKED": 2}[result["state"]]


def compose_input(chapter, card_text, z_text, handoff_id, status, input_mode="legacy", reading_plan=None):
    """legacy＝任务卡＋Z合并件；full-read-v1＝合并件只列清单，源件由会话实际读取。"""
    if input_mode == "full-read-v1":
        return compose_full_read_input(chapter, card_text, z_text, handoff_id, status, reading_plan or [])
    L = []
    add = L.append
    add("# 西幻  第%03d章 出稿输入（自包含）" % chapter)
    add("")
    add("- 章号：%d" % chapter)
    add("- 交接 ID：`%s`" % handoff_id)
    add("- 任务卡状态：%s" % (status or "未声明"))
    add("- 项目：西幻")
    add("")
    add("> 本件＝任务卡＋Z-通用规则包合并，供跑文模型直接出稿。")
    add("> 写法只依任务卡末尾唯一文风基准；交付严格按Z包获批出稿四步，不另加文风或排版口径。")
    add("")
    add("## 一、任务卡（唯一排期与细节来源）")
    add("")
    add(card_text.rstrip())
    add("")
    add("## 二、Z-通用规则包")
    add("")
    add(z_text.rstrip())
    add("")
    add("## 三、交付要求")
    add("")
    add("1. 只输出第%d章底稿正文；纯文本，不用 Markdown 代码块包裹。" % chapter)
    add("2. 写法只依任务卡末尾唯一文风基准，不在交付区另设段形态、数值或文风覆盖。")
    add("3. 交付严格执行Z包获批出稿四步；机械校对仅在贴全文／落盘前一次，自查后不修。")
    add("4. 正文内不写解释、批注、统计或创作说明。")
    add("5. 输入缺失或冲突：停止并说明，不要自行补设定。")
    add("")
    add("===== INPUT_END handoff_id=%s =====" % handoff_id)
    return "\n".join(L) + "\n"


def compose_full_read_input(chapter, card_text, z_text, handoff_id, status, reading_plan):
    L = []
    add = L.append
    add("# 西幻  第%03d章 出稿输入（full-read-v1 · 完整源件阅读）" % chapter)
    add("")
    add("- 章号：%d" % chapter)
    add("- 交接 ID：`%s`" % handoff_id)
    add("- 任务卡状态：%s" % (status or "未声明"))
    add("- 投喂模式：full-read-v1")
    add("- 项目：西幻")
    add("")
    add("> 本件＝任务卡＋Z-通用规则包；源件不内联在这里，只在下面列清单。")
    add("> 材料就绪不等于本次已读：动笔前必须用原生read逐件完整读取清单列出的全部文件，")
    add(f"> 读完按 `{paths.SCRIPT_READING_GATE}` 记录本会话回执；未读完不得写正文。")
    add("")
    add("## 一、完整阅读清单（先读完，再动笔）")
    add("")
    if reading_plan:
        b = health_module().builder_module()
        add(b.render_reading_plan(reading_plan).lstrip("\n"))
    else:
        add("（清单缺失：不要出稿，回任务包会话重建。）")
    add("")
    add("## 二、任务卡（排期、批准细节与边界）")
    add("")
    add(card_text.rstrip())
    add("")
    add("## 三、Z-通用规则包")
    add("")
    add(z_text.rstrip())
    add("")
    add("## 四、交付要求")
    add("")
    add("1. 先完整读取清单全部源件并留回执，再写第%d章底稿正文；纯文本，不用 Markdown 代码块包裹。" % chapter)
    add("2. 写法只依清单中的 `%s`（唯一文体来源）；归档章节只取剧情，文体不可模仿。" % STYLE_CARD)
    add("3. 不得把读到的未来计划、身份秘密或未批准设定写进正文；透露边界以任务卡与Z包为准。")
    add("4. 交付严格执行Z包获批出稿四步；机械校对仅在贴全文／落盘前一次，自查后不修。")
    add("5. 正文内不写解释、批注、统计或创作说明。")
    add("6. 输入缺失或冲突：停止并说明，不要自行补设定。")
    add("")
    add("===== INPUT_END handoff_id=%s =====" % handoff_id)
    return "\n".join(L) + "\n"


def run_build(chapter, handoff_id=None):
    if chapter <= 0:
        print("章号必须为正整数", file=sys.stderr)
        return 2
    result = collect(chapter)
    if result["state"] != "READY":
        print("[build] 材料非READY，拒绝生成可投喂交接：")
        for item in result["blockers"] or ['任务卡未声明就绪']:
            print("  [!] %s" % item)
        return 2
    hid = handoff_id or datetime.now().strftime("%Y%m%d-%H%M%S")
    if not re.fullmatch(r'[A-Za-z0-9_-]+', hid):
        raise ValueError('交接ID只允许字母、数字、下划线及连字符，不允许路径')
    out_dir = ROOT / paths.handoff_dir_rel(chapter, hid)
    if out_dir.exists():
        print("[build] 交接目录已存在，拒绝覆盖：%s" % rel(out_dir))
        return 2
    try:
        card_raw = card_path(chapter).read_bytes()
        z_raw = zpack_path().read_bytes()
        if (sha256_bytes(card_raw) != result['files']['card']['sha256']
                or sha256_bytes(z_raw) != result['files']['z']['sha256']):
            raise ValueError('交接读取期间任务卡或Z包变化；停止，回任务包会话核对')
        card_text = card_raw.decode('utf-8-sig')
        z_text = z_raw.decode('utf-8-sig')
    except OSError as exc:
        print("[build] 读取失败：%s" % exc)
        return 2
    current = collect(chapter)
    if current['state'] != 'READY' or current['files'] != result['files']:
        raise ValueError('交接生成前来源/状态变化；停止，不保存伪READY交接')
    text = compose_input(chapter, card_text, z_text, hid, result["card_status"],
                         result.get("input_mode", "legacy"), result.get("reading_plan", []))
    raw = text.encode("utf-8")
    out_dir.mkdir(parents=True)
    input_path = out_dir / paths.HANDOFF_INPUT_NAME
    input_path.write_bytes(raw)
    manifest = {
        "schema_version": 1,
        "project_id": "fantasy-workflow",
        "workspace_root": str(ROOT),
        "chapter": chapter,
        "handoff_id": hid,
        "state": result["state"].lower(),
        "card_status": result["card_status"],
        "input_mode": result.get("input_mode", "legacy"),
        "reading_plan": result.get("reading_plan", []),
        "created_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "input": {"path": rel(input_path), "bytes": len(raw),
                  "sha256": sha256_bytes(raw)},
        "card": {"path": rel(card_path(chapter)),
                 "sha256": sha256_bytes(card_raw)},
        "zpack": {"path": rel(zpack_path()),
                  "sha256": sha256_bytes(z_raw)},
        "warnings": result["warnings"],
        "notice": "本交接为创作输入；写法只依任务卡指定的唯一文风基准，交付依Z包获批四步；"
                  "full-read-v1 须先完整读取清单源件并留阅读回执，自查后只报告不修文。",
    }
    manifest_path = out_dir / paths.HANDOFF_MANIFEST_NAME
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8", newline="\n")
    print("[build] 已生成西幻自包含出稿输入")
    print("  输入：%s（%.1f KB）" % (rel(input_path), len(raw) / 1024))
    print("  清单：%s" % rel(manifest_path))
    print("  chapter=%d  state=%s  handoff_id=%s" % (chapter, result["state"], hid))
    for item in result["warnings"]:
        print("  [w] %s" % item)
    if result.get("input_mode") == "full-read-v1":
        print(f"下一步：出稿会话先按「{paths.HANDOFF_INPUT_NAME}」第一节的■ 完整阅读清单用原生read完整读取全部源件，"
              f"并按 {paths.SCRIPT_READING_GATE} 记录回执，然后才写正文。")
    else:
        print(f"下一步：把「{paths.HANDOFF_INPUT_NAME}」全文读入写作会话；不要只给路径。")
    return 0


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("inspect", help="只读检查该章出稿准备状态")
    p.add_argument("--chapter", type=int, required=True)
    p.add_argument("--json", action="store_true", dest="as_json")
    b = sub.add_parser("build", help="构建自包含出稿输入（只新增交接目录）")
    b.add_argument("--chapter", type=int, required=True)
    b.add_argument("--handoff-id", default=None)
    args = ap.parse_args(argv)
    if args.cmd == "inspect":
        return run_inspect(args.chapter, args.as_json)
    if args.cmd == "build":
        return run_build(args.chapter, args.handoff_id)
    ap.error("未知命令")


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError) as exc:
        print("出稿入口失败：%s" % exc, file=sys.stderr)
        raise SystemExit(2)
