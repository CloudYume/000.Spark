# -*- coding: utf-8 -*-
"""为 Chapters/ 正文库生成三张静态索引表（纯文本，无外部依赖）。

用法：python -B -X utf8 Code/build_index.py [--check]
输出：Index/chapters.md / Index/characters.md / Index/world.md
索引仅用于定位前文证据，不代表人物或设定的最新状态；结论须回查正文。
口径：
  - 人物分「在场」与「提及」两类。
  - 在场 = 名字在叙述里带动作/言语信号，或本身就是说话人；
  - 提及 = 只被别人说到、或只当对象被提到（含引号内出现）。
  - 无引号章按叙述处理，靠言语/动作信号判。
  - 人工校正：State/presence-overrides.json（章号 -> 人物 -> 在场/提及/排除），优先级最高。
    值为「排除」＝本章该名系子串误配（例如短名只是另一个词的一部分），整条剔出索引。
"""
import argparse
import glob
import json
import os
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import paths  # noqa: E402
from glossary import PERSONS, person_in_text, compress_ranges, SINGLE_NOISE  # noqa: E402

ROOT = paths.ROOT
LIB = ROOT / paths.DIR_CHAPTERS

SETTINGS = []  # 新项目需要检索的地点、物件、设定词，按实际登记。

QUOTE_PAIRS = [("\u201c", "\u201d"), ("\u2018", "\u2019"),
               ("\u300c", "\u300d"), ("\u300e", "\u300f"), ("\u3010", "\u3011")]
SPEECH = re.compile(r"^(说道|问道|答道|喊道|叫道|笑道|哼道|骂道|叹道|嘀咕|嘟囔|喃喃|开口|回答|反问|追问|插话|接话|解释|提醒|吩咐|说|问|答|喊|叫|念|叹|哼|笑|骂|劝)")
ACTION = re.compile(r"(走|站|坐|躺|看|盯|望|瞥|回头|转头|低头|抬|捏|拿|掏|推|拉|递|接|抱|靠|扑|抓|拍|踢|打|笑|皱眉|点头|摇头|伸手|蹲|起身|坐下|进来|出去|过来|过去|停|转身|挠|挥|摆|搬|开|关|放|扔|塞|穿|脱|吃|喝|咬|亲|举|按|踩|跨|挪|退|上前|跟|牵|搂|摸|敲|拽|拎|托|扶|搭|摘|解|系|卷|甩|抖|晃|跪|趴|爬|滚|翻|转|伸|缩|呼吸|叹气|沉默|安静)")
PRESENCE = re.compile(r"(也在|都在|还在|就在|来了|到了|出现|到场|在场|进来|走过来|跟过来|跟着|跟在|在.{0,3}(边上|旁边|身边|怀里|面前|对面|屋里|房里|手里|床上|桌上))")


def strip_ws(s):
    return re.sub(r"\s", "", s)


def quote_spans(text):
    spans = []
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        hit = False
        for a, b in QUOTE_PAIRS:
            if ch == a:
                j = text.find(b, i + 1)
                if j == -1:
                    j = n - 1
                spans.append((i, j))
                i = j + 1
                hit = True
                break
        if not hit:
            i += 1
    return spans


def noise_spans(text, term):
    if len(term) == 1 and term in SINGLE_NOISE:
        return [m.span() for m in re.finditer(SINGLE_NOISE[term], text)]
    return []


def find_hits(text, terms):
    hits = []
    for t in terms:
        nz = noise_spans(text, t)
        for m in re.finditer(re.escape(t), text):
            p = m.start()
            if any(a <= p < b for a, b in nz):
                continue
            hits.append((p, t))
    hits.sort()
    return hits


def clause_after(text, pos, n=14):
    raw = text[pos:pos + n]
    return re.split(r"[，。；！？、\n\u3000]", raw)[0]


def has_presence(text, terms, spans):
    hits = find_hits(text, terms)
    if not hits:
        return False, False
    for p, t in hits:
        quoted = any(a <= p <= b for a, b in spans)
        start = p + len(t)
        after = clause_after(text, start)
        if not quoted:
            if re.match(r"^[：:]", text[start:start + 1]):
                return True, True
            if SPEECH.match(after):
                return True, True
            if ACTION.search(after):
                return True, True
            if PRESENCE.search(after):
                return True, True
    return True, False


def read_override():
    p = ROOT / paths.STATE_PRESENCE_OVERRIDES
    if not p.exists():
        return {}
    try:
        with p.open(encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError("无法读取在场校正文件 %s：%s" % (p, exc)) from exc
    if not isinstance(data, dict):
        raise ValueError(f"{paths.STATE_PRESENCE_OVERRIDES} 顶层必须是章号到人物校正的对象")
    return {str(k): v for k, v in data.items() if not str(k).startswith("_")}


def read_chapters():
    chaps = []
    if not LIB.is_dir():
        return chaps
    for p in sorted(glob.glob(str(LIB / "*.txt"))):
        name = os.path.basename(p)
        parsed = paths.parse_chapter_filename(name)
        if not parsed:
            continue
        num, title = parsed
        if num < 1 or not title.strip() or title != title.strip():
            raise ValueError("正文归档文件名不规范：%s" % name)
        if any(c["num"] == num for c in chaps):
            raise ValueError("同一章存在多个正文归档：第%d章" % num)
        with open(p, encoding="utf-8-sig") as f:
            text = f.read()
        if not text.strip():
            raise ValueError("正文归档为空：%s" % name)
        first = ""
        for line in text.split("\n")[1:]:
            s = line.strip()
            if s:
                first = s
                break
        chaps.append({"num": num, "title": title,
                      "chars": len(strip_ws(text)), "first": first[:40],
                      "text": text, "spans": quote_spans(text)})
    return sorted(chaps, key=lambda c: c["num"])


def classify(chaps, override):
    for num, changes in override.items():
        if not isinstance(changes, dict):
            raise ValueError("在场校正第 %s 章必须是人物到校正值的对象" % num)
        for name, value in changes.items():
            if name not in PERSONS:
                raise ValueError("在场校正第 %s 章人物 %r 不在词表 PERSONS 中，请先核对规范名" % (num, name))
            if value not in ("在场", "提及", "排除"):
                raise ValueError("在场校正第 %s 章人物 %r 的校正值无效：%r" % (num, name, value))
    for c in chaps:
        present, mentioned = [], []
        for name, aliases in PERSONS.items():
            terms = [name] + [a for a in aliases if a != name]
            appeared, is_present = has_presence(c["text"], terms, c["spans"])
            ov = override.get(str(c["num"]), {}).get(name)
            if ov == "排除":
                appeared = False
            elif ov == "在场":
                appeared, is_present = True, True
            elif ov == "提及":
                appeared, is_present = True, False
            if appeared:
                (present if is_present else mentioned).append(name)
        c["present"] = present
        c["mentioned"] = mentioned
    return chaps


def build_chapter_index(chaps):
    out = ["# 章节速览（自动生成）", "", "真实归档正文：%d章。%s" % (len(chaps), "正文库为空，尚未归档第1章。" if not chaps else ""), "",
           "| 章 | 标题 | 字数 | 在场人物 | 提及人物（仅提及） | 首句 |",
           "|---|---|---|---|---|---|"]
    for c in chaps:
        out.append("| %d | %s | %d | %s | %s | %s |" % (
            c["num"], c["title"], c["chars"],
            "、".join(c["present"]), "、".join(c["mentioned"]), c["first"]))
    return "\n".join(out) + "\n"


def build_person_index(chaps):
    out = ["# 人物出场表（自动生成）", "",
           "| 人物 | 首次在场 | 在场章数 | 在场章号 | 提及章号（仅提及） |",
           "|---|---|---|---|---|"]
    for name, aliases in PERSONS.items():
        pres = [c["num"] for c in chaps if name in c["present"]]
        men = [c["num"] for c in chaps if name in c["mentioned"]]
        first = str(pres[0]) if pres else (str(men[0]) if men else "-")
        out.append("| %s | %s | %d | %s | %s |" % (
            name, first, len(pres),
            compress_ranges(pres) if pres else "未到场",
            compress_ranges(men) if men else "无"))
    return "\n".join(out) + "\n"


def build_setting_index(chaps):
    out = ["# 设定词出现表（自动生成）", "",
           "| 设定词 | 首次 | 出现章数 | 出现章号 |", "|---|---|---|---|"]
    for w in SETTINGS:
        hits = [c["num"] for c in chaps if w in c["text"]]
        if hits:
            out.append("| %s | %d | %d | %s |" % (w, hits[0], len(hits), compress_ranges(hits)))
        else:
            out.append("| %s | - | 0 | 未出现 |" % w)
    return "\n".join(out) + "\n"


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='只读核验，不改索引或日志')
    args = parser.parse_args(argv)
    override = read_override()
    chaps = classify(read_chapters(), override)
    products = [(paths.INDEX_CHAPTERS, build_chapter_index(chaps)),
                (paths.INDEX_CHARACTERS, build_person_index(chaps)),
                (paths.INDEX_WORLD, build_setting_index(chaps))]
    total = sum(c["chars"] for c in chaps)
    np_ = sum(len(c["present"]) for c in chaps)
    nm = sum(len(c["mentioned"]) for c in chaps)
    if args.check:
        mismatches = []
        for rel, expected in products:
            path = ROOT / rel
            try:
                with path.open(encoding="utf-8-sig") as f:
                    actual = f.read()
            except (OSError, UnicodeError) as exc:
                mismatches.append("%s：缺失或不可读（%s）" % (rel, exc))
                continue
            if actual != expected:
                mismatches.append("%s：内容与当前正文/词表/在场校正重算结果不同" % rel)
        for message in mismatches:
            print("[ERROR] " + message)
        print("只读核验，未写文件: %d 章 / %d 字 / 在场 %d / 提及 %d；三索引%s" % (
            len(chaps), total, np_, nm, "不一致" if mismatches else "一致"))
        return 1 if mismatches else 0
    products.append((paths.INDEX_BUILD_LOG, "章节 %d 章 / %d 字（去空白）\n在场标记 %d 人次 / 提及标记 %d 人次\n" % (
        len(chaps), total, np_, nm)))
    for rel, content in products:
        out_path = ROOT / rel
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with out_path.open("w", encoding="utf-8", newline="\n") as f:
            f.write(content)
    print("ok: %d 章 / %d 字 / 在场 %d / 提及 %d" % (len(chaps), total, np_, nm))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
