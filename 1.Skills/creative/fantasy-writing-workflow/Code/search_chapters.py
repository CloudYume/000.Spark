# -*- coding: utf-8 -*-
"""正文检索：在 `Chapters/` 正文库里查关键词，输出受控摘要（token 友好版）。

用法（在工作区根目录或 Code/ 目录下均可）：
    python -B -X utf8 Code/search_chapters.py 关键词甲 关键词乙
    python -B -X utf8 Code/search_chapters.py 关键词 -r 1-3 -c 1
    python -B -X utf8 Code/search_chapters.py 关键词 -a -s

默认口径：
     只搜最近 30 章；每词最多显示若干条（词多自动收紧，4-20 条）
     窗口内 0 命中的词：自动补打该词最早 1 条 + 最近 1 条（设定源头通常在早期章），标「(旧)」
     自动展开人物别名（按 Code/glossary.py 配置），自动过滤单字词噪音
     跨词同一行只印一次；每行最多 120 字；不加前后文（-c 1 可加）
输出：
     stdout 与 Index/search-digest.txt 都是这份摘要；
     全部命中另存 Index/search-full.txt（只作底账，禁止整读）。
"""
import glob
import os
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import paths  # noqa: E402
from glossary import canon_terms, term_in_line, compress_ranges  # noqa: E402

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = paths.ROOT
LIB = ROOT / paths.DIR_CHAPTERS
DIGEST = ROOT / paths.INDEX_SEARCH_DIGEST
FULL = ROOT / paths.INDEX_SEARCH_FULL


def load_chapters():
    chaps = []
    if not LIB.is_dir():
        return chaps
    for p in sorted(glob.glob(str(LIB / "*.txt"))):
        parsed = paths.parse_chapter_filename(os.path.basename(p))
        if not parsed:
            continue
        num, title = parsed
        with open(p, encoding="utf-8-sig") as f:
            lines = f.read().split("\n")
        chaps.append({"num": num, "title": title, "lines": lines})
    chaps.sort(key=lambda c: c["num"])
    return chaps


def parse_args(argv):
    opts = {"words": [], "rng": None, "n": 30, "m": 0, "ctx": 0,
            "all": False, "max_bytes": 16000, "alias": True,
            "summary": False, "help": False}
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ("-h", "--help"):
            opts["help"] = True
            i += 1
        elif a in ("-a", "--all"):
            opts["all"] = True
            i += 1
        elif a in ("-s", "--summary"):
            opts["summary"] = True
            i += 1
        elif a == "--no-alias":
            opts["alias"] = False
            i += 1
        elif a in ("-n", "-m", "-c", "--max-bytes") and i + 1 < len(argv):
            key = {"-n": "n", "-m": "m", "-c": "ctx", "--max-bytes": "max_bytes"}[a]
            try:
                opts[key] = int(argv[i + 1])
            except ValueError:
                pass
            i += 2
        elif a == "-r" and i + 1 < len(argv):
            mm = re.match(r"(\d+)\D+(\d+)", argv[i + 1])
            if mm:
                opts["rng"] = (int(mm.group(1)), int(mm.group(2)))
            i += 2
        else:
            opts["words"].append(a)
            i += 1
    return opts


def search(chaps, word, use_alias):
    canon, terms = canon_terms(word) if use_alias else (word, [word])
    hits = []
    for c in chaps:
        for idx, line in enumerate(c["lines"]):
            for t in terms:
                if term_in_line(line, t):
                    hits.append({"num": c["num"], "line": idx, "text": line.strip()})
                    break
    return canon, terms, hits


def clip(s, n=120):
    s = s.strip()
    return s if len(s) <= n else s[:n - 1] + "…"


def choose_hits(win_hits, m):
    """窗口内每章先取最后一条，保证近期各章都露脸；名额还有剩再补同章更早的。"""
    if not win_hits:
        return []
    by_chap = {}
    for h in win_hits:
        by_chap.setdefault(h["num"], []).append(h)
    chaps_desc = sorted(by_chap, reverse=True)
    chosen = [by_chap[num][-1] for num in chaps_desc[:m]]
    if len(chosen) < m:
        for num in chaps_desc:
            for h in reversed(by_chap[num][:-1]):
                if len(chosen) >= m:
                    break
                chosen.append(h)
            if len(chosen) >= m:
                break
    return chosen


def main():
    opts = parse_args(sys.argv[1:])
    if opts["help"] or not opts["words"]:
        sys.stdout.write(__doc__ + "\n")
        return

    chaps = load_chapters()
    if not chaps:
        print("正文库为空：第 0 章，暂无检索内容")
        return
    nums = [c["num"] for c in chaps]
    lo_all, hi_all = nums[0], nums[-1]
    if opts["all"]:
        win = (lo_all, hi_all)
        win_label = "全库%d-%d" % (lo_all, hi_all)
    elif opts["rng"]:
        win = opts["rng"]
        win_label = "指定%d-%d" % win
    else:
        n = opts["n"] if opts["n"] > 0 else (hi_all - lo_all + 1)
        win = (max(lo_all, hi_all - n + 1), hi_all)
        win_label = "近%d章%d-%d" % (n, win[0], win[1])

    nwords = len(opts["words"])
    m = opts["m"] if opts["m"] > 0 else max(4, min(20, 120 // max(1, nwords)))
    chaps_by_num = {c["num"]: c for c in chaps}

    summaries = []
    records = {}
    full_lines = []
    total_raw = 0
    for word in opts["words"]:
        canon, terms, hits = search(chaps, word, opts["alias"])
        total_raw += len(hits)
        chap_hits = sorted(set(h["num"] for h in hits))
        win_hits = [h for h in hits if win[0] <= h["num"] <= win[1]]
        old_flag = (not win_hits) and bool(hits)
        if win_hits:
            chosen = choose_hits(win_hits, m)
        elif hits:
            chosen = [hits[0]]
            if len(hits) > 1:
                chosen.append(hits[-1])
        else:
            chosen = []
        alias_txt = ""
        if opts["alias"] and len(terms) > 1:
            alias_txt = "[+%s]" % "/".join(t for t in terms if t != canon)
        summaries.append("%s：全库%d章%d行 | 窗内%d章[%s] | %s | 显示%d条%s" % (
            canon, len(chap_hits), len(hits), len(set(h["num"] for h in win_hits)),
            compress_ranges(h["num"] for h in win_hits),
            ("最近第%d章" % hits[-1]["num"]) if hits else "无命中",
            len(chosen), alias_txt))
        for h in chosen:
            key = (h["num"], h["line"])
            rec = records.setdefault(key, {"h": h, "words": [], "old": False})
            if canon not in rec["words"]:
                rec["words"].append(canon)
            if old_flag:
                rec["old"] = True
        full_lines.append("")
        full_lines.append("===== %s（全库%d章%d行）=====" % (canon, len(chap_hits), len(hits)))
        for h in hits:
            full_lines.append("[%03d|%d] %s" % (h["num"], h["line"] + 1, clip(h["text"])))

    miss = [s.split("：", 1)[0] for s in summaries if "全库0章0行" in s or "全库无命中" in s]
    hit = [s.split("：", 1)[0] for s in summaries if s.split("：", 1)[0] not in miss]
    receipt = "【检索回执】\n共%d词：有命中%d（%s） | 未收录%d%s" % (
        nwords, len(hit),
        "、".join(hit) if hit else "无",
        len(miss),
        ("： " + "、".join(miss)) if miss else "： 0")
    detail = []
    seen = set()
    for key in sorted(records, key=lambda k: (-k[0], k[1])):
        rec = records[key]
        h = rec["h"]
        tag = "/".join(rec["words"])
        if rec["old"]:
            tag += "(旧)"
        detail.append("[%03d|%d] %s：%s" % (h["num"], h["line"] + 1, tag, clip(h["text"])))
        seen.add((h["num"], h["line"]))
        if opts["ctx"] > 0:
            c = chaps_by_num[h["num"]]
            for j in range(max(0, h["line"] - opts["ctx"]), h["line"]):
                if (c["num"], j) in seen:
                    continue
                seen.add((c["num"], j))
                detail.append("[%03d|%d]   %s" % (c["num"], j + 1, clip(c["lines"][j])))
            for j in range(h["line"] + 1, min(len(c["lines"]), h["line"] + 1 + opts["ctx"])):
                if (c["num"], j) in seen:
                    continue
                seen.add((c["num"], j))
                detail.append("[%03d|%d]   %s" % (c["num"], j + 1, clip(c["lines"][j])))

    header = "检索：%d词 | 正文库%d章 | 窗口%s | 原始命中%d行 | 明细%d行%s" % (
        nwords, len(chaps), win_label, total_raw, len(detail),
        "" if opts["alias"] else " | 已关别名")
    out = [header]
    out.extend(summaries)
    out.append("")
    out.append(receipt)
    if not opts["summary"]:
        out.append("")
        out.append(f"== 命中明细（新旧；行首[章|行]；每行120字；完整底账 {paths.INDEX_SEARCH_FULL}）==")
        out.append("（旧＝该词窗口内无命中、此行取自窗口外；窗口外多是早期设定源头，属背景，不是最新状态）")
        used = sum(len(x.encode("utf-8")) + 1 for x in out)
        shown = 0
        for line in detail:
            b = len(line.encode("utf-8")) + 1
            if used + b > opts["max_bytes"]:
                continue
            used += b
            out.append(line)
            shown += 1
        if shown < len(detail):
            out.append(f"[已截断{len(detail) - shown}条；完整命中见 {paths.INDEX_SEARCH_FULL}]")
    text = "\n".join(out) + "\n"

    DIGEST.parent.mkdir(parents=True, exist_ok=True)
    with DIGEST.open("w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    with FULL.open("w", encoding="utf-8", newline="\n") as f:
        f.write("检索全文：%d词 | 窗口%s\n" % (nwords, win_label))
        f.write("\n".join(full_lines).strip() + "\n")
    sys.stdout.write(text)


if __name__ == '__main__':
    main()
