# -*- coding: utf-8 -*-
"""
过拟合对比 v2（按需手动复盘，不属于归档必跑步骤）。

用法：
    python -B -X utf8 Code/overfit_diff.py --help    # 查看手动复盘说明；无参数不会全量运行
    python -B -X utf8 Code/overfit_diff.py 3         # 仅重算、详细输出第3章，可指定多个章号
    python -B -X utf8 Code/overfit_diff.py --all     # 显式重算全部已发现章及历史台账章，缺源或歧义即阻断

输出（每次新建 Outputs/diff-review/时间戳-唯一后缀/）：
    overfit-stats.txt       选中章详细 + 自动判读 + 参考累计 + 跨章重复消失短语
    overfit-diff.txt        仅选中章 replace/delete/insert 原文（备查）
    overfit-metrics.json    仅本次实际重算章的指标
    State/overfit-ledger.json 只读；历史台账仅用于参考，不更新官方 JSON。

口径来源：Rules/anti-overfit-protocol-v4.txt 附录 C（唯一数值源，脚本读表）。
"""
import argparse
import difflib
import glob
import json
import os
import re
import statistics
import sys
import tempfile
import time
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import paths  # noqa: E402
import prose_metrics as _metrics  # noqa: E402

ROOT = paths.ROOT
DRAFTS = ROOT / paths.DIR_DRAFTS
SRC = ROOT / paths.DIR_CHAPTERS
LEDGER = ROOT / paths.STATE_OVERFIT_LEDGER
REVIEW_OUT = ROOT / paths.DIR_OUTPUTS_DIFF_REVIEW

EM = "\u2014\u2014"
WARN = "\u26a0"
OK = "\u2713"
TIMES = "\u00d7"
ARROW = "->"

# 与 Code/run_scan.py 的 YACI_CAP / YACI_BAN 保持一致
YACI_CAP = ["逼仄", "逼狭", "局促", "斑驳", "粗粝", "枯槁", "惨白", "苍凉", "破败", "滞涩",
            "浑浊", "单薄", "瘦削", "干枯", "空旷", "泛着", "透着", "掠过", "冰凉", "温热",
            "滚烫", "滚热", "冷硬", "灰败", "灰白", "暗沉", "昏黄", "铁青", "锈蚀", "泥泞", "粗糙"]
YACI_BAN = ["粗砺", "阴冷", "颓败", "蜡黄", "嶙峋", "龟裂", "萧索", "萧瑟", "凄清",
            "微不可察", "微不可闻", "微不可见", "几不可察", "几不可闻", "几不可见",
            "不易察觉", "几乎不可见", "细不可察", "轻不可闻", "悄不可闻", "不可察地"]
YACI_WORDS = YACI_CAP + YACI_BAN

GROUPS = [
    ("虚写姿态", r"(横在|斜在|垂在|悬在|立在|架在|搁在|搭在|横着|斜着|垂着|悬着|立着|搭着)"),
    ("计时量词", r"(半拍|一拍|一瞬|半晌|顷刻|须臾|半秒)"),
    ("视线动词", r"(看向|望向|盯着|扫过|瞥了|收回视线|视线|目光|眼神|看去|望了|盯住|转过身|回过头|转头|回头|低头|抬眼|垂眼)"),
    ("眼部套路硬删", r"(抬起眼皮|掀起眼皮|耷拉着眼皮|撩起眼皮|连眼皮都没抬|抬了抬眼皮|眼皮底下|落入眼帘|映入眼帘)"),
    ("解剖学微动作硬删", r"(指腹|指骨受压|嘴唇翕动|喉底溢出)"),
    ("破折号", "\u2014\u2014"),
    ("明喻", _metrics.RE_SIM),
    ("强度词(仅记录)", _metrics.RE_INTENSITY),
    ("冷热词(仅记录)", _metrics.RE_THERMAL),
    ("微表情", r"(嘴角.{0,3}(勾|扬|翘|抽)|眉头.{0,3}(皱|锁|挑)|眼神.{0,3}(一暗|一冷|一沉)|眼中.{0,3}(闪过|掠过))"),
    ("文艺词", r"(仿佛|似乎|不禁)"),
    ("过拟合雅词", "(" + "|".join(YACI_CAP) + ")"),
    ("禁用雅词", "(" + "|".join(YACI_BAN) + ")"),
    ("不是而是", r"不是[^，。；！？\n]{0,15}?而是"),
    ("翻译腔虚词", r"(被认为是|被认为|对于[^，。；！？\n]{0,8}来说|作为[^，。；！？\n]{0,8}的存在|由于[^，。；！？\n]{0,8}的缘故|的缘故)"),
    ("句首连接词", r"(?m)^(然而|因此|于是|不过)"),
    ("括号吐槽", r"（[^）]{1,30}）"),
    ("把字句", r"把[^，。；！？\n\u201d]{0,10}"),
    ("语气-感叹号", "！"),
    ("语气-插入语", r"(他妈的|他娘的|妈的|天杀的|该死|见鬼|老天|诸神在上|说真的|老实说|要我说|好家伙|谢天谢地|啧|唉|哼)"),
    ("语气-粗话", r"(他妈的|他娘的|妈的|天杀的|该死的|见鬼|我操|混账|畜生|呸)"),
]
SCENE_WORD = r"(阳光|月光|风|云|夜|灯|天色|雾|雪|雨)"
NAMES = []  # 新项目专名过滤，可按实际词表填入。
STOPCH = "的了是在和与就都也这那他她它我你我们你们"


def _load_caps():
    p = ROOT / paths.RULE_ANTI_OVERFIT
    caps = {}
    try:
        with p.open(encoding="utf-8-sig") as f:
            for ln in f:
                if re.match(r"^\|\s*C-\d+\s*\|", ln):
                    c = [x.strip() for x in ln.strip().strip("|").split("|")]
                    if len(c) >= 5:
                        caps[c[0]] = c
    except OSError:
        pass
    return caps


CAPS = _load_caps()


def _cap(cid, default):
    try:
        m = re.search(r"(\d+(?:\.\d+)?)", CAPS[cid][4])
        return float(m.group(1)) if m else default
    except Exception:
        return default


def _cap_txt(cid, default):
    try:
        return CAPS[cid][4]
    except Exception:
        return default


BANDS = {
    "视线动词密度(定/千字)": (None, None, "仅记录，旧参照附C-4：%s" % _cap_txt("C-4", "未读取")),
    "破折号处数(定)": (0.0, _cap("C-6", 1.0), "防拟合2.11（附C-6：%s）" % _cap_txt("C-6", "1")),
    "明喻处数(定)": (0.0, _cap("C-8", 2.0), "防拟合2.6（附C-8：%s）" % _cap_txt("C-8", "≤2/章")),
    "微表情处数(定)": (0.0, _cap("C-14", 3.0), "防拟合2.8（附C-14：%s）" % _cap_txt("C-14", "3")),
    "文艺词处数(定)": (0.0, _cap("C-9", 5.0), "防拟合2.10（附C-9：%s）" % _cap_txt("C-9", "≤5/章")),
    "过拟合雅词处数(定)": (None, None, "仅记录，旧参照附C-18：%s" % _cap_txt("C-18", "未读取")),
    "禁用雅词处数(定)": (0.0, 0.0, "禁用雅词（词表1.8a/1.8b，定稿0次）0容忍，出现即改"),
    "不是而是处数(定)": (0.0, _cap("C-15", 2.0), "防拟合2.2（附C-15：%s）" % _cap_txt("C-15", "2")),
    "把字句密度(定/千字)": (None, None, "仅记录，依现行词表六不设上限"),
    "括号吐槽处数(定)": (0.0, 1.0, "防拟合2.12 功能性<=1处/章（未入附C）"),
    "虚写姿态处数(定)": (None, None, "候选层：防拟合1.8「带明确落点的不算」，脚本判不了落点，只报候选"),
    "计时量词处数(定)": (None, None, "限量：防拟合2.15「可用，须换不同量词」，未入附C，不设数"),
    "平均段长(定)": (None, None, "参考：%s（附C-1）" % _cap_txt("C-1", "40–100")),
    "碎段率(定)": (None, None, "参考带：%s（附C-3），不为参考带改段" % _cap_txt("C-3", "未读取")),
}
REFS = "参考（非硬指标）：平均段长 %s | 碎段率 %s | 文体只锚魔戒；主人定稿仅作形态统计 | 视线/限量雅词暂仅记录；把字句不设限" % (
    _cap_txt("C-1", "未读取"), _cap_txt("C-3", "未读取"))


def norm(s):
    out, op, oq = [], True, True
    for ch in s:
        if ch == '"':
            out.append("\u201c" if op else "\u201d")
            op = not op
        elif ch == "'":
            out.append("\u2018" if oq else "\u2019")
            oq = not oq
        else:
            out.append(ch)
    return "".join(out).replace("...", "\u2026\u2026")


def find_chapters():
    chs = set()
    if DRAFTS.is_dir():
        for f in glob.glob(str(DRAFTS / "*.txt")):
            if os.path.isfile(f):
                num = paths.extract_draft_chapter(os.path.basename(f))
                if num and num > 0:
                    chs.add(num)
    if SRC.is_dir():
        for f in glob.glob(str(SRC / "*.txt")):
            if os.path.isfile(f):
                parsed = paths.parse_chapter_filename(os.path.basename(f))
                if parsed and parsed[0] > 0:
                    chs.add(parsed[0])
    return sorted(chs)


def pair(ch):
    if ch <= 0:
        raise ValueError("章号必须为正整数")
    draft_files = sorted(glob.glob(str(DRAFTS / "*.txt"))) if DRAFTS.is_dir() else []
    src_files = sorted(glob.glob(str(SRC / "*.txt"))) if SRC.is_dir() else []
    cands = [f for f in draft_files
             if os.path.isfile(f)
             and paths.extract_draft_chapter(os.path.basename(f)) == ch
             and any(key in os.path.basename(f).lower() for key in ("draft", "ai底本", "ai重写", "原稿"))]
    fins = [f for f in src_files
            if os.path.isfile(f)
            and (paths.parse_chapter_filename(os.path.basename(f)) or (None,))[0] == ch]
    for label, matched in (("底本", cands), ("定稿", fins)):
        if not matched:
            hint = (f"；底稿应放在 {paths.DIR_DRAFTS}（缺底稿时须人工核对真实来源，不以定稿冒充底稿）"
                    if label == "底本" else "")
            raise ValueError("第%03d章缺少%s，停止复盘（不使用任意同章文件兜底）%s" % (ch, label, hint))
        if len(matched) != 1:
            raise ValueError("第%03d章%s有多个候选，停止复盘：%s" %
                             (ch, label, "、".join(os.path.basename(p) for p in matched)))
    return cands[0], fins[0]


def parse(path):
    with open(path, encoding="utf-8-sig") as fh:
        lines = fh.read().replace("\r\n", "\n").split("\n")
    title, paras, blanks = None, [], 0
    for ln in lines:
        s = norm(ln.strip())
        if not s:
            if paras:
                blanks += 1
            continue
        if title is None:
            title = s
            continue
        paras.append(s)
    return title, paras, blanks


def struct(paras):
    lens = [len(p) for p in paras]
    n = len(lens) or 1
    bins = [0] * 6
    for l in lens:
        i = 0 if l <= 10 else 1 if l <= 20 else 2 if l <= 30 else 3 if l <= 40 else 4 if l <= 60 else 5
        bins[i] += 1
    return {"n": len(lens), "total": sum(lens),
            "avg": round(sum(lens) / n, 1),
            "sd": round(statistics.pstdev(lens), 1) if len(lens) > 1 else 0.0,
            "mx": max(lens) if lens else 0, "mn": min(lens) if lens else 0,
            "frag": round(100 * sum(1 for l in lens if l <= 10) / n, 1),
            "bins": [round(100 * b / n, 1) for b in bins]}


def density(paras, rx):
    txt = "\n".join(paras)
    return len(re.findall(rx, txt)) / max(len(txt), 1) * 1000


def count(paras, rx):
    return len(re.findall(rx, "\n".join(paras)))


def char_level(pi, pf):
    a, b = "".join(pi), "".join(pf)
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    keep = sum(i2 - i1 for tag, i1, i2, j1, j2 in sm.get_opcodes() if tag == "equal")
    add = sum(j2 - j1 for tag, i1, i2, j1, j2 in sm.get_opcodes() if tag in ("insert", "replace"))
    return keep, add, a, b


def ngram_diff(pi, pf, ns=(2, 3, 4, 5, 6)):
    def grams(paras):
        txt = "".join(paras)
        d = {}
        for n in ns:
            for i in range(len(txt) - n + 1):
                g = txt[i:i + n]
                if re.search("[，。；！？、" + "\u201c\u201d\u2018\u2019" + "\u2026\u2014" + r"\sA-Za-z0-9]", g):
                    continue
                d[g] = d.get(g, 0) + 1
        return d

    def stop(g):
        if any(g in nm for nm in NAMES):
            return True
        t = g
        for nm in NAMES:
            t = t.replace(nm, "")
        return len(t.strip(STOPCH)) <= 1

    gi, gf = grams(pi), grams(pf)
    gone = {g: c - gf.get(g, 0) for g, c in gi.items() if c - gf.get(g, 0) > 0 and not stop(g)}
    return sorted(gone.items(), key=lambda kv: (-kv[1], -len(kv[0])))[:35]


def run_head(ps):
    mx = cur = 1
    for i in range(1, len(ps)):
        cur = cur + 1 if ps[i][:2] == ps[i - 1][:2] else 1
        mx = max(mx, cur)
    return mx


def collect(ch):
    init, fin = pair(ch)
    t_i, pi, bi = parse(init)
    t_f, pf, bf = parse(fin)
    if not pi or not pf:
        raise ValueError("第%03d章底本或定稿缺少正文段落，停止复盘" % ch)
    si, sf = struct(pi), struct(pf)
    keep, add, a, b = char_level(pi, pf)
    sm = difflib.SequenceMatcher(None, pi, pf, autojunk=False)
    n_op = {"删段": 0, "增段": 0, "换段": 0}
    big = 0
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        n_op[{"delete": "删段", "insert": "增段", "replace": "换段"}[tag]] += 1
        if sum(len(p) for p in pi[i1:i2]) >= 30:
            big += 1
    groups = {}
    for name, rx in GROUPS:
        ci, cf = count(pi, rx), count(pf, rx)
        groups[name] = {"初处": ci, "定处": cf,
                        "初密度": round(density(pi, rx), 2), "定密度": round(density(pf, rx), 2)}
    yaci = []
    for w in YACI_WORDS:
        a1, a2 = count(pi, re.escape(w)), count(pf, re.escape(w))
        if a1 or a2:
            yaci.append([w, a1, a2])
    rec = {
        "章": ch, "底本": os.path.basename(init), "定稿": os.path.basename(fin),
        "标题底本": t_i, "标题定稿": t_f,
        "字": [si["total"], sf["total"]], "段": [si["n"], sf["n"]],
        "净字": sf["total"] - si["total"], "净段": sf["n"] - si["n"],
        "保留率": round(100.0 * keep / max(len(a), 1), 1),
        "新写占比": round(100.0 * add / max(len(b), 1), 1),
        "均段长": [si["avg"], sf["avg"]], "标准差": [si["sd"], sf["sd"]],
        "最长": [si["mx"], sf["mx"]], "碎段率": [si["frag"], sf["frag"]],
        "bin": [si["bins"], sf["bins"]], "场景空行": [bi, bf],
        "同头段": [run_head(pi), run_head(pf)],
        "首段保留": pi[0] == pf[0], "末段保留": pi[-1] == pf[-1],
        "diff": {"删段": n_op["删段"], "增段": n_op["增段"], "换段": n_op["换段"], "大删": big},
        "病征": groups,
        "句段与强度": {"初": _metrics.measure(pi), "定": _metrics.measure(pf)},
        "雅词逐词": sorted(yaci, key=lambda t: (-t[2], -t[1], t[0])),
        "消失短语": [[g, c] for g, c in ngram_diff(pi, pf)],
        "来源": "重算",
    }
    ctx = {"init": init, "fin": fin, "t_i": t_i, "t_f": t_f, "pi": pi, "pf": pf,
           "si": si, "sf": sf, "bi": bi, "bf": bf}
    return rec, ctx, sm


def auto_read(rec, recs):
    lines = []
    others = [r for r in recs.values() if isinstance(r, dict) and r.get("章") != rec["章"] and r.get("均段长")]
    if len(others) < 2:
        lines.append("  （可对照章不足 2，暂不出带宽判读；继续积累底本）")
        return lines

    def get(r, fn):
        try:
            return fn(r)
        except Exception:
            return None

    def line(label, fn, fmt="%.1f", band=None):
        v = get(rec, fn)
        ov = [x for x in (get(r, fn) for r in others) if x is not None]
        if v is None or not ov:
            return
        lo, hi = min(ov), max(ov)
        if v < lo - 1e-9:
            tag = WARN + " 低于其余章"
        elif v > hi + 1e-9:
            tag = WARN + " 高于其余章"
        else:
            tag = OK + " 带内"
        extra = ""
        if band and band[0] is not None and band[1] is not None:
            if v < band[0] - 1e-9 or v > band[1] + 1e-9:
                tag = WARN + " 出协议上限"
                extra = "（上限：%s）" % band[2]
        elif band and band[2]:
            extra = "（%s）" % band[2]
        lines.append("  %s %s %s%s（其余%d章 %s~%s）" % (tag, label, fmt % v, extra, len(ov), fmt % lo, fmt % hi))

    line("视线动词密度(定/千字)", lambda r: r["病征"]["视线动词"]["定密度"], "%.2f", BANDS["视线动词密度(定/千字)"])
    line("破折号处数(定)", lambda r: r["病征"]["破折号"]["定处"], "%d", BANDS["破折号处数(定)"])
    line("明喻处数(定)", lambda r: r["病征"]["明喻"]["定处"], "%d", BANDS["明喻处数(定)"])
    line("微表情处数(定)", lambda r: r["病征"]["微表情"]["定处"], "%d", BANDS["微表情处数(定)"])
    line("文艺词处数(定)", lambda r: r["病征"]["文艺词"]["定处"], "%d", BANDS["文艺词处数(定)"])
    line("过拟合雅词处数(定)", lambda r: r["病征"]["过拟合雅词"]["定处"], "%d", BANDS["过拟合雅词处数(定)"])
    line("禁用雅词处数(定)", lambda r: r["病征"]["禁用雅词"]["定处"], "%d", BANDS["禁用雅词处数(定)"])
    yw = [t for t in rec.get("雅词逐词", []) if t[0] in YACI_CAP and t[2] > 1]
    lines.append("  仅记录·限量雅词逐词重复（旧参照≤1）：%s" %
                 ("、".join("%s×%d" % (w, c) for w, _, c in yw) or "无"))
    line("不是而是处数(定)", lambda r: r["病征"]["不是而是"]["定处"], "%d", BANDS["不是而是处数(定)"])
    line("把字句密度(定/千字)", lambda r: r["病征"]["把字句"]["定密度"], "%.2f", BANDS["把字句密度(定/千字)"])
    line("括号吐槽处数(定)", lambda r: r["病征"]["括号吐槽"]["定处"], "%d", BANDS["括号吐槽处数(定)"])
    line("虚写姿态处数(定)", lambda r: r["病征"]["虚写姿态"]["定处"], "%d", BANDS["虚写姿态处数(定)"])
    line("计时量词处数(定)", lambda r: r["病征"]["计时量词"]["定处"], "%d", BANDS["计时量词处数(定)"])
    line("平均段长(定)", lambda r: r["均段长"][1], "%.1f", BANDS["平均段长(定)"])
    line("碎段率(定)", lambda r: r["碎段率"][1], "%.1f%%", BANDS["碎段率(定)"])
    g = rec["病征"]
    em0, em1 = g["语气-感叹号"]["初处"], g["语气-感叹号"]["定处"]
    in0, in1 = g["语气-插入语"]["初处"], g["语气-插入语"]["定处"]
    cu0, cu1 = g["语气-粗话"]["初处"], g["语气-粗话"]["定处"]
    lines.append("  %s 声部：防拟合3.7 只作触发检测，按焚诀1.19 人工判（脚本不测声部）。语气参考：感叹号 %d%s%d | 插入语 %d%s%d | 粗话 %d%s%d" % (OK, em0, ARROW, em1, in0, ARROW, in1, cu0, ARROW, cu1))
    lines.append("   " + REFS)
    lines.append("  %s 首段：%s；%s 末段：%s" % (OK, "沿用底本" if rec["首段保留"] else "已重写", OK, "沿用底本" if rec["末段保留"] else "已重写"))
    ddefs = [
        ("段数", lambda r: r["净段"], "%+d"),
        ("平均段长", lambda r: r["均段长"][1] - r["均段长"][0], "%+.1f"),
        ("标准差", lambda r: r["标准差"][1] - r["标准差"][0], "%+.1f"),
        ("碎段率", lambda r: r["碎段率"][1] - r["碎段率"][0], "%+.1f"),
    ]
    for label, fn, fmt in ddefs:
        d = fn(rec)
        od = [fn(r) for r in others]
        if d == 0:
            continue
        med = statistics.median(od)
        if med == 0:
            continue
        if (d > 0) != (med > 0):
            lines.append("  %s 方向反转 %s %s（其余章中位 %s）" % (WARN, label, fmt % d, fmt % med))
    for nm in ("虚写姿态", "计时量词", "破折号", "明喻", "微表情", "文艺词", "视线动词", "把字句"):
        gg = rec["病征"].get(nm)
        if not gg:
            continue
        d = gg["定处"] - gg["初处"]
        if d == 0:
            continue
        od = [r["病征"][nm]["定处"] - r["病征"][nm]["初处"] for r in others if nm in r.get("病征", {})]
        if not od:
            continue
        med = statistics.median(od)
        if med != 0 and (d > 0) != (med > 0):
            lines.append("  %s 方向反转 病征「%s」处数 %+d（其余章中位 %+d）" % (WARN, nm, d, med))
    return lines


def detail_block(ch, ctx, sm, stat, detail):
    t_i, t_f, pi, pf = ctx["t_i"], ctx["t_f"], ctx["pi"], ctx["pf"]
    si, sf = ctx["si"], ctx["sf"]
    keep, add, a, b = char_level(pi, pf)
    stat.append("")
    stat.append("=" * 74)
    stat.append("第%03d章  《%s》 %s  《%s》" % (ch, t_i, ARROW, t_f))
    stat.append("-" * 74)
    stat.append("初稿 %s（%d字/%d段）%s 定稿 %s（%d字/%d段）" %
                (os.path.basename(ctx["init"]), si["total"], si["n"], ARROW,
                 os.path.basename(ctx["fin"]), sf["total"], sf["n"]))
    stat.append("净变化 %+d 字，%+d 段" % (sf["total"] - si["total"], sf["n"] - si["n"]))
    stat.append("【字符级改写量】底本原样保留 %d 字（保留率 %.1f%%）；定稿里主人新写/改写 %d 字（占定稿 %.1f%%）"
                % (keep, 100 * keep / max(len(a), 1), add, 100 * add / max(len(b), 1)))
    stat.append("【结构框架级】")
    stat.append("  平均段长 %.1f %s %.1f   标准差 %.1f %s %.1f   最长 %d %s %d" %
                (si["avg"], ARROW, sf["avg"], si["sd"], ARROW, sf["sd"], si["mx"], ARROW, sf["mx"]))
    stat.append("  碎段率(<=10字) %.1f%% %s %.1f%%   场景空行 %d %s %d" % (si["frag"], ARROW, sf["frag"], ctx["bi"], ARROW, ctx["bf"]))
    stat.append("  段长分布(0-10/11-20/21-30/31-40/41-60/60+) %s %s %s" %
                ("/".join(str(x) for x in si["bins"]), ARROW, "/".join(str(x) for x in sf["bins"])))
    stat.append("  首段原样保留：%s    末段原样保留：%s" %
                ("是" if pi[0] == pf[0] else "否", "是" if pi[-1] == pf[-1] else "否"))
    stat.append("  初稿首段含景物词：%s %s 定稿：%s" %
                ("是" if re.search(SCENE_WORD, pi[0]) else "否", ARROW, "是" if re.search(SCENE_WORD, pf[0]) else "否"))
    stat.append("【病征密度（每千字，初稿%s定稿，Δ）】" % ARROW)
    for name, rx in GROUPS:
        if name.startswith("语气-"):
            continue
        x, y = density(pi, rx), density(pf, rx)
        ci, cf = count(pi, rx), count(pf, rx)
        if max(x, y) >= 0.05 or ci or cf:
            stat.append("  %-14s %6.2f %s%6.2f  %+6.2f   (%d%s%d处)" % (name, x, ARROW, y, y - x, ci, ARROW, cf))
    mi, mf = _metrics.measure(pi), _metrics.measure(pf)
    stat.append("【句段与强度·新增同口径】叙述段多句率 %.2f%%%s%.2f%% | 台词内句号 %d%s%d | 引号不平衡 %d%s%d | 强度词/千 %.2f%s%.2f | 冷热词/千 %.2f%s%.2f | 感叹号/千 %.2f%s%.2f" % (
        mi['narrative_multi_rate'], ARROW, mf['narrative_multi_rate'], mi['dialogue_internal_periods'], ARROW, mf['dialogue_internal_periods'],
        mi['quote_errors'], ARROW, mf['quote_errors'], mi['intensity_per_1000'], ARROW, mf['intensity_per_1000'],
        mi['thermal_per_1000'], ARROW, mf['thermal_per_1000'], mi['exclamations_per_1000'], ARROW, mf['exclamations_per_1000']))
    stat.append("  叙述段分母不含台词/混合段；强度/冷热仅固定词表记录；历史稿只观察，不据新规则追改。")
    stat.append("【过拟合雅词逐词（限量31词仅记录：旧参照逐词<=1/整类<=3＝附C-18；禁用21词仍0容忍＝附C-18a）】")
    wc = [[w, count(pi, re.escape(w)), count(pf, re.escape(w))] for w in YACI_WORDS]
    wc = [t for t in wc if t[1] or t[2]]
    ban_set, cap_set = set(YACI_BAN), set(YACI_CAP)
    if not wc:
        stat.append("  无")
    for w, ci, cf in sorted(wc, key=lambda t: (-t[2], -t[1], t[0])):
        if w in ban_set:
            tag = "  %s禁用(0容忍)" % WARN
        elif cf > 1:
            tag = "  仅记录·逐词重复（不要求为旧阈值平替）"
        else:
            tag = ""
        stat.append("  %-4s %d%s%d%s" % (w, ci, ARROW, cf, tag))
    cap_sum = [t for t in wc if t[0] in cap_set]
    stat.append("  限量组合计 %d%s%d 处（命中词 %d 个；旧参照3处/章，仅记录）" %
                (sum(t[1] for t in cap_sum), ARROW, sum(t[2] for t in cap_sum), len(cap_sum)))
    ban_sum = [t for t in wc if t[0] in ban_set]
    if ban_sum:
        stat.append("  禁用组合计 %d%s%d 处（%s出现即违规）" %
                    (sum(t[1] for t in ban_sum), ARROW, sum(t[2] for t in ban_sum), WARN))
    stat.append("【语气标记（非声部判定；声部按焚诀1.19人工判）】感叹号 %d%s%d | 插入语 %d%s%d | 粗话 %d%s%d" % (
        count(pi, "！"), ARROW, count(pf, "！"),
        count(pi, [rx for n, rx in GROUPS if n == "语气-插入语"][0]), ARROW, count(pf, [rx for n, rx in GROUPS if n == "语气-插入语"][0]),
        count(pi, [rx for n, rx in GROUPS if n == "语气-粗话"][0]), ARROW, count(pf, [rx for n, rx in GROUPS if n == "语气-粗话"][0])))
    stat.append("【段落 diff】删段 %d / 增段 %d / 换段 %d；大段删除(>=30字) %d 处" % rec_diff(ctx))
    stat.append("【初稿有、定稿消失的短语 top35（自动提取，需人工判断）】")
    for g2, c2 in ngram_diff(pi, pf):
        stat.append("  %s %s%d" % (g2, TIMES, c2))
    detail.append("")
    detail.append("#" * 74)
    detail.append("# 第%03d章  初稿《%s》 %s 定稿《%s》" % (ch, t_i, ARROW, t_f))
    detail.append("#" * 74)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        dl = sum(len(p) for p in pi[i1:i2])
        detail.append("")
        detail.append("----- %s 初稿[%d:%d] 定稿[%d:%d]（删%d字）-----" % (tag, i1, i2, j1, j2, dl))
        if tag in ("replace", "delete"):
            detail.append("--- 初稿 ---")
            detail.extend("  " + p for p in pi[i1:i2])
        if tag in ("replace", "insert"):
            detail.append("+++ 定稿 +++")
            detail.extend("  " + p for p in pf[j1:j2])


def rec_diff(ctx):
    sm = difflib.SequenceMatcher(None, ctx["pi"], ctx["pf"], autojunk=False)
    d = i = r = big = 0
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "delete":
            d += 1
        elif tag == "insert":
            i += 1
        elif tag == "replace":
            r += 1
        if tag != "equal" and sum(len(p) for p in ctx["pi"][i1:i2]) >= 30:
            big += 1
    return d, i, r, big


def cumulative_block(recs, stat):
    if not recs:
        return
    n = len(recs)
    Ti = sum(r["字"][0] for r in recs)
    Tf = sum(r["字"][1] for r in recs)
    stat.append("")
    stat.append("=" * 74)
    stat.append("【全量累计】可重算 %d 章（%s）；底本 %d 字 %s 定稿 %d 字（净 %+d）" %
                (n, "、".join(str(r["章"]) for r in recs), Ti, ARROW, Tf, Tf - Ti))
    stat.append("-" * 74)
    stat.append("  章 | 字(初%s定) | 段 | 保留率 | 均段长(定) | 碎段率(定) | 视线(定) | 破折号(定) | 明喻(定) | 微表情(定) | 文艺词(定) | 末段" % ARROW)
    for r in recs:
        stat.append("  %d | %d%s%d | %d%s%d | %.1f%% | %.1f | %.1f%% | %.2f | %d | %d | %d | %d | %s" % (
            r["章"], r["字"][0], ARROW, r["字"][1], r["段"][0], ARROW, r["段"][1],
            r["保留率"], r["均段长"][1], r["碎段率"][1],
            r["病征"]["视线动词"]["定密度"], r["病征"]["破折号"]["定处"],
            r["病征"]["明喻"]["定处"], r["病征"]["微表情"]["定处"], r["病征"]["文艺词"]["定处"],
            "改" if not r["末段保留"] else "沿"))

    def lo_(fn):
        return min(fn(r) for r in recs)

    def hi_(fn):
        return max(fn(r) for r in recs)

    stat.append("  带宽（全量 min~max）：均段长(定) %.1f~%.1f | 碎段率(定) %.1f~%.1f | 视线(定) %.2f~%.2f | 明喻(定) %d~%d | 微表情(定) %d~%d | 文艺词(定) %d~%d"
                % (lo_(lambda r: r["均段长"][1]), hi_(lambda r: r["均段长"][1]),
                   lo_(lambda r: r["碎段率"][1]), hi_(lambda r: r["碎段率"][1]),
                   lo_(lambda r: r["病征"]["视线动词"]["定密度"]), hi_(lambda r: r["病征"]["视线动词"]["定密度"]),
                   lo_(lambda r: r["病征"]["明喻"]["定处"]), hi_(lambda r: r["病征"]["明喻"]["定处"]),
                   lo_(lambda r: r["病征"]["微表情"]["定处"]), hi_(lambda r: r["病征"]["微表情"]["定处"]),
                   lo_(lambda r: r["病征"]["文艺词"]["定处"]), hi_(lambda r: r["病征"]["文艺词"]["定处"])))
    stat.append("  " + REFS)
    agg = {}
    for r in recs:
        for name, g in r["病征"].items():
            e = agg.setdefault(name, [0, 0, 0, 0])
            e[0] += g["初处"]
            e[1] += g["定处"]
            e[2] += r["字"][0]
            e[3] += r["字"][1]
    rows = []
    for name, (ci, cf, ta, tb) in agg.items():
        di = ci / max(ta, 1) * 1000
        df = cf / max(tb, 1) * 1000
        rows.append((df - di, name, di, df, ci, cf))
    rows.sort()
    stat.append("【跨章总账 病征/语气参考（全量可重算章，每千字，初%s定）】" % ARROW)
    for d, name, di, df, ci, cf in rows:
        stat.append("  %-14s 初%6.2f %s 定%6.2f  %+6.2f  (%d处%s%d处)" % (name, di, ARROW, df, d, ci, ARROW, cf))


def recurring(recs):
    pool = {}
    for r in recs:
        for g, c in r.get("消失短语", []):
            e = pool.setdefault(g, [0, set()])
            e[0] += c
            e[1].add(r["章"])
    items = [(g, v[0], sorted(v[1])) for g, v in pool.items() if len(v[1]) >= 2]
    items.sort(key=lambda x: (-len(x[0]), -len(x[2]), -x[1]))
    kept = []
    for g, c, chs in items:
        if any(g != k[0] and g in k[0] for k in kept):
            continue
        kept.append((g, c, chs))
    kept.sort(key=lambda x: (-len(x[2]), -x[1], -len(x[0])))
    return kept[:25]


def recurring_block(recs, stat):
    kept = recurring(recs)
    stat.append("")
    stat.append("=" * 74)
    stat.append("【跨章重复消失短语（>=2 章，去重叠，最多 25 条）】")
    if not kept:
        stat.append("  （暂无）")
    for g, c, chs in kept:
        stat.append("  %s %s%d（%d章：%s）" % (g, TIMES, c, len(chs), "、".join(str(x) for x in chs)))


def read_history():
    try:
        with LEDGER.open(encoding="utf-8-sig") as fh:
            led = json.load(fh)
    except FileNotFoundError:
        return {}
    except (ValueError, UnicodeError) as exc:
        raise ValueError("历史台账损坏，停止复盘；原文件保持只读：%s" % LEDGER) from exc
    if not isinstance(led, dict):
        raise ValueError("历史台账必须为 JSON 对象，停止复盘；原文件保持只读")
    recs = {}
    for key, rec in led.items():
        if not key.isdigit():
            continue
        ch = int(key)
        if (ch <= 0 or ch in recs or not isinstance(rec, dict)
                or rec.get("章") != ch or not rec.get("均段长")):
            raise ValueError("历史台账第%s章记录无效或重复，停止复盘；原文件保持只读" % key)
        recs[ch] = rec
    return recs


def atomic_write(path, content):
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n",
                                         dir=os.path.dirname(path), prefix=".diff-", suffix=".tmp",
                                         delete=False) as fh:
            tmp_path = fh.name
            fh.write(content)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp_path, path)
    finally:
        if tmp_path is not None and os.path.exists(tmp_path):
            os.unlink(tmp_path)


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass
    parser = argparse.ArgumentParser(
        description="按需手动复盘 AI 底本与定稿，不属于归档必跑步骤；不写历史台账、累计 diff 或证据。",
        epilog=f"报告写入 {paths.DIR_OUTPUTS_DIFF_REVIEW}/时间戳-唯一后缀/；无参数不运行。历史指标只读参考；缺源、多候选或损坏台账均阻断。")
    parser.add_argument("chapters", metavar="章号", type=int, nargs="*", help="仅重算指定章，可指定多个正整数章号")
    parser.add_argument("--all", action="store_true", help="显式重算所有已发现章及历史台账章；仍仅生成独立报告，不覆盖历史")
    args = parser.parse_args(argv)
    if args.all and args.chapters:
        parser.error("章号与 --all 不能同时指定")
    if not args.all and not args.chapters:
        parser.error("请指定章号；全量手动复盘请显式使用 --all（不属于归档必跑步骤）")
    if any(ch <= 0 for ch in args.chapters):
        parser.error("章号必须为正整数")

    try:
        history = read_history()
        chs = sorted(set(find_chapters()) | set(history)) if args.all else sorted(set(args.chapters))
        if not chs:
            raise ValueError("未发现可复盘章，未生成报告")
        for ch in chs:
            pair(ch)
        collected = {ch: collect(ch) for ch in chs}
        recs = {ch: got[0] for ch, got in collected.items()}
        recs_all = dict(history)
        recs_all.update(recs)
        reference_recs = [recs_all[ch] for ch in sorted(recs_all)]
        stat, detail = [], []
        stat.append("过拟合对比 v2 手动复盘报告 | 生成 %s | 本次重算章：%s | 历史仅参考章：%s" % (
            time.strftime("%Y-%m-%d %H:%M"), "、".join(str(c) for c in chs),
            "、".join(str(c) for c in sorted(set(history) - set(recs))) or "（无）"))
        stat.append(f"说明：自动判读用「其余章带宽 + 协议上限」做提示，只为省人眼；协议口径见 {paths.RULE_ANTI_OVERFIT} 附录 C。")
        stat.append("范围：逐行 diff 和本次指标仅含本次重算章；下方累计与跨章短语包含只读历史指标，仅作参考。归档无需运行本脚本。")
        detail.append("逐章 diff 原文（初稿%s定稿）。仅列本次选中章被删/被换/被增的段落。标点已归一化。" % ARROW)
        for ch, (rec, ctx, sm) in collected.items():
            stat.append("")
            stat.append("=" * 74)
            stat.append("【自动判读 第%03d章（对照其余 %d 章带宽）】" % (ch, max(len(recs_all) - 1, 0)))
            stat.append("-" * 74)
            stat.extend(auto_read(rec, recs_all))
            detail_block(ch, ctx, sm, stat, detail)
        cumulative_block(reference_recs, stat)
        recurring_block(reference_recs, stat)
        stat.append("")
        stat.append("=" * 74)
        stat.append("【本次输出】详细 %d 章；参考累计 %d 章（含只读历史指标）；未修改官方 JSON。" % (len(recs), len(reference_recs)))
        reports = {
            paths.DIFF_STATS_NAME: "\n".join(stat) + "\n",
            paths.DIFF_LINES_NAME: "\n".join(detail) + "\n",
            paths.DIFF_METRICS_NAME: json.dumps({str(ch): rec for ch, rec in recs.items()}, ensure_ascii=False, indent=1) + "\n",
        }
        REVIEW_OUT.mkdir(parents=True, exist_ok=True)
        run_dir = tempfile.mkdtemp(prefix=time.strftime("%Y%m%d-%H%M%S-"), dir=str(REVIEW_OUT))
        for name, content in reports.items():
            atomic_write(os.path.join(run_dir, name), content)
    except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
        parser.exit(1, "复盘失败（历史产物未改写）：%s\n" % exc)
    print("手动复盘完成：%d 章；独立报告：%s" % (len(recs), run_dir))
    return 0


if __name__ == "__main__":
    sys.exit(main())
