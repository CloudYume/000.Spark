# -*- coding: utf-8 -*-
"""西幻自查脚本 v4
数值源＝Rules/anti-overfit-protocol-v4.txt 附录 C（本脚本读表，改数只改附 C）。
用法：python -B -X utf8 Code/run_scan.py "<待查稿>" "<新输出路径>" "<标签>"
只读输出前 20 行汇总段；明细在分隔线后。
"""
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import paths  # noqa: E402
import prose_metrics as _metrics  # noqa: E402

EM = "\u2014\u2014"
LP = "\uff08"
RP = "\uff09"
LQ = "\u201c"
SKIP_BRACKET = ("（首段待过目）", "（此处主人补梗）")

ROOT = paths.ROOT
PROTO = ROOT / paths.RULE_ANTI_OVERFIT

RE_VIEW = r"看向|看去|看着|望着|望向|望了|盯着|盯住|瞥|瞥见|视线|目光|眼神|回头|转头|低头|抬头|转身|转过身|扫过|收回视线"
RE_SIM = _metrics.RE_SIM
RE_SIM_CAND = r"像[^，。；！？\n]{1,30}|如[^，。；！？\n]{1,20}?般"
RE_MICRO = r"嘴角.{0,3}(勾|扬|翘|抽)|眉头.{0,3}(皱|锁|挑)|眼神.{0,3}(一暗|一冷|一沉)|眼中.{0,3}(闪过|掠过)"
RE_EYE_CAND = r"眼皮|眼帘"
RE_LIT = r"仿佛|似乎|不禁"
RE_NOTBUT = r"不是[^，。；！？\n]{0,15}?而是"
RE_VAGUE = r"(横在|斜在|悬在|立在|架在|搁在|搭在|横着|斜着)"
RE_TIMER = r"半拍|一拍|一瞬|半晌|顷刻|须臾|半秒"
RE_TRANS = r"被认为是|被认为|对于[^，。；！？\n]{0,8}来说|作为[^，。；！？\n]{0,8}的存在|由于[^，。；！？\n]{0,8}的缘故|的缘故"
RE_HEADCONN = r"(?m)^(然而|因此|于是|不过)"
RE_BAN = (r"恰似|喟叹|眸[光色]|纤长|骨节分明|指尖微凉|指节泛白|掌心沁汗|肩窝|颈窝|耳廓|半开半合|"
          r"揽了揽|带了带|轻轻扫过|缓缓向上|缓慢移动|喉咙里溢出|呼吸一滞|心脏漏跳|接话|幽幽|"
          r"攥|掖|(?<!合不)拢|拢(?!拳)|阖|棂|空气仿佛凝固|"
          r"在嘴里[^，。；！？\n]{0,10}滚|舌尖上[^，。；！？\n]{0,10}滚|在舌尖上打转|咀嚼[^，。；！？\n]{0,8}(音节|名字|字)|"
          r"抬起眼皮|掀起眼皮|耷拉着眼皮|撩起眼皮|连眼皮都没抬|抬了抬眼皮|眼皮底下|"
          r"落入眼帘|映入眼帘|"
          r"指腹|嘴唇翕动|喉底溢出")
# 须与 Code/overfit_diff.py 的 YACI_CAP / YACI_BAN 保持一致
YACI_CAP = ["逼仄", "逼狭", "局促", "斑驳", "粗粝", "枯槁", "惨白", "苍凉", "破败", "滞涩",
            "浑浊", "单薄", "瘦削", "干枯", "空旷", "泛着", "透着", "掠过", "冰凉", "温热",
            "滚烫", "滚热", "冷硬", "灰败", "灰白", "暗沉", "昏黄", "铁青", "锈蚀", "泥泞", "粗糙"]
YACI_BAN = ["粗砺", "阴冷", "颓败", "蜡黄", "嶙峋", "龟裂", "萧索", "萧瑟", "凄清",
            "微不可察", "微不可闻", "微不可见", "几不可察", "几不可闻", "几不可见",
            "不易察觉", "几乎不可见", "细不可察", "轻不可闻", "悄不可闻", "不可察地"]
YACI_WORDS = YACI_CAP + YACI_BAN
RE_YACI = "(" + "|".join(YACI_CAP) + ")"
RE_YACI_BAN = "(" + "|".join(YACI_BAN) + ")"


def load_caps():
    caps = {}
    try:
        with open(PROTO, encoding="utf-8-sig") as f:
            for ln in f:
                if re.match(r"^\|\s*C-\d+[a-z]?\s*\|", ln):
                    c = [x.strip() for x in ln.strip().strip("|").split("|")]
                    if len(c) >= 5:
                        caps[c[0]] = c
    except OSError:
        pass
    return caps


CAPS = load_caps()


def capnum(cid, default=None):
    text = captxt(cid)
    m = re.search(r"(\d+(?:\.\d+)?)", text)
    if not m:
        raise ValueError('附 %s 缺少有效数值，停止自查' % cid)
    return float(m.group(1))


def captxt(cid, default=""):
    try:
        return CAPS[cid][4]
    except Exception:
        return default


def hard_segment_limit():
    m = re.search(r"硬上限\s*(\d+(?:\.\d+)?)", captxt("C-2"))
    if not m:
        raise ValueError('附 C-2 缺少明确硬上限，不用历史样本最大值或旧默认值兜底')
    return float(m.group(1))


def band(cid):
    m = re.search(r"(\d+(?:\.\d+)?)\s*%?\s*[–—-]\s*(\d+(?:\.\d+)?)", captxt(cid))
    if not m:
        raise ValueError('附 %s 缺少明确区间' % cid)
    return float(m.group(1)), float(m.group(2))


def scan_text(raw, tag):
    """纯计算接口，回归测试无需落盘；词表读数不代表语义审稿。"""
    raw = raw.replace("\r\n", "\n").replace("\r", "\n")
    lines = raw.split("\n")
    paras, title = [], None
    for ln in lines:
        s = ln.strip()
        if not s:
            continue
        if title is None:
            title = s
            continue
        if re.match(r"^第\d+章", s) and not paras:
            title = s
            continue
        paras.append(s)
    body = "\n".join(paras)
    chars = len(re.sub(r"\s", "", body)) or 1
    n = max(1, len(paras))
    plen = [len(re.sub(r"\s", "", p)) for p in paras]

    def d(pat):
        return len(re.findall(pat, body))

    if not paras:
        raise ValueError('待查稿没有正文段落')
    em = d(re.escape(EM))
    br = max(0, d(LP + r"[^" + RP + r"]{1,30}" + RP) - sum(body.count(s) for s in SKIP_BRACKET))
    seg_limit = hard_segment_limit()
    if any(cid not in CAPS for cid in ('C-1', 'C-2', 'C-3', 'C-4', 'C-6', 'C-17', 'C-18a')):
        raise ValueError('数值源缺少必需项目，停止自查，不生成假成功报告')

    measures = _metrics.measure(paras)
    recorded = [
        ("视线动词密度/千字", d(RE_VIEW) * 1000.0 / chars, capnum("C-4")),
        ("过拟合雅词(整类,附C-18)", d(RE_YACI), capnum("C-18")),
    ]
    hard = [
        ("破折号", em, capnum("C-6", 1.0)),
        ("明喻", d(RE_SIM), capnum("C-8", 2.0)),
        ("微表情", d(RE_MICRO), capnum("C-14", 3.0)),
        ("文艺词", d(RE_LIT), capnum("C-9", 5.0)),
        ("不是而是", d(RE_NOTBUT), capnum("C-15", 2.0)),
        ("括号吐槽(未入附C)", br, 1.0),
        ("禁词(词表1.1/1.2/1.2a)", d(RE_BAN), 0.0),
        ("禁用雅词(0容忍,附C-18a)", d(RE_YACI_BAN), capnum("C-18a", 0.0)),
    ]
    cand = [
        ("虚写姿态(候选,人判落点)", d(RE_VAGUE)),
        ("计时量词(候选)", d(RE_TIMER)),
        ("眼部使用(候选,人判落点/无增量,无阈值)", d(RE_EYE_CAND)),
    ]
    report = [
        ("翻译腔虚词", d(RE_TRANS)),
        ("句首连接词", len(re.findall(RE_HEADCONN, body))),
        ("语气-感叹号", body.count("！")),
        ("语气-插入语", d(r"他妈的|他娘的|妈的|天杀的|该死|见鬼|老天|诸神在上|说真的|老实说|要我说|好家伙|谢天谢地|啧|唉|哼")),
        ("语气-粗话", d(r"他妈的|他娘的|妈的|天杀的|该死的|见鬼|我操|混账|畜生|呸")),
    ]
    kong = 0
    prev = None
    for s in lines:
        if not s.strip():
            if prev is not None and prev.strip() and not re.match(r"^第\d+章", prev.strip()):
                kong += 1
        prev = s
    avg = chars / n
    frag = 100.0 * sum(1 for x in plen if x <= 10) / n
    maxl = max(plen) if plen else 0
    over = [x for x in plen if x > seg_limit]
    run = maxrun = 0
    for p in paras:
        x = len(re.sub(r"\s", "", p))
        if x <= 10 and LQ not in p:
            run += 1
            maxrun = max(maxrun, run)
        else:
            run = 0
    lo, hi = band('C-3')
    avg_lo, avg_hi = band('C-1')
    hi_list = ["%s=%.2f(上限%.2f)" % (nm, v, cap) for nm, v, cap in hard if v > cap]
    yaci_over = ["%s×%d" % (w, d(w)) for w in YACI_CAP if d(w) > 1]
    ban_hit = ["%s×%d" % (w, d(w)) for w in YACI_BAN if d(w) > 0]
    if ban_hit:
        hi_list.append("禁用雅词出现(0容忍:" + "、".join(ban_hit) + ")")
    thin = ""
    min_chars, max_chars = band('C-17')
    if chars < min_chars:
        thin = "；章字数=%d(下限%g,偏瘦→退章纲,D-4)" % (chars, min_chars)
    elif chars > max_chars:
        thin = "；章字数=%d(超过上限%g，报告主人，不自动删稿)" % (chars, max_chars)
    out = []
    out.append("【自查】标签=%s 字数(去空白)=%d 段数=%d 平均段长=%.1f 碎段率=%.1f%% 最长段=%d" % (tag, chars, n, avg, frag, maxl))
    out.append("【协议上限】%s%s" % ("；".join(hi_list) if hi_list else "无", thin))
    out.append("【形态体检】场景空行=%d 最长段=%d%s 超%g字段=%d%s 碎段率%s 连续非台词碎段串=%d%s" % (
        kong, maxl, "(OK)" if maxl <= seg_limit else "(该切段)", seg_limit, len(over),
        "(OK)" if not over else "(该切段)", "(OK)" if lo <= frag <= hi else "(出带)", maxrun,
        "(OK)" if maxrun < 4 else "(报候选,不硬判)"))
    out.append("【语气参考（非声部判定）】%s" % "  ".join("%s=%d" % (k, v) for k, v in report))
    out.append("【候选参考（人判，不硬判）】%s" % "  ".join("%s=%d" % (k, v) for k, v in cand))
    out.append("【明细】%s" % "  ".join("%s=%s" % (nm, ("%.2f" % v if isinstance(v, float) else v)) for nm, v, cap in hard))
    sim_candidates = list(re.finditer(RE_SIM_CAND, body))
    out.append("【形态补核】平均段长带=%g–%g %s；正文长度带=%s；禁词命中=%s" % (
        avg_lo, avg_hi, 'OK' if avg_lo <= avg <= avg_hi else '出带',
        captxt('C-17'), '、'.join(sorted({match.group() for match in re.finditer(RE_BAN, body)})) or '无'))
    out.append("【未覆盖／人判】明喻宽候选=%d（含像是及窄口径已计的如/像…般，不可相加；不能自动硬判）；眼皮/眼帘正常有落点允许、过量无增量垫步由人判，不见裸词即删；微表情、知情、因果、重复、声部及混合段分类须人工核验；未命中≠语义合格。" % len(sim_candidates))
    out.append("【门槛】先过事件层四条（焚诀0.14／防拟合5.3）；不过关不回语言层。数值源=防拟合v4附C；OK只指对应机械项目。")
    out.append("【仅记录·旧阈值对照】%s；限量雅词逐词重复=%s；不为旧阈值压词，禁用词规则不变。" % (
        '；'.join('%s=%.2f(旧参照%g)' % row for row in recorded), '、'.join(yaci_over) or '无'))
    out.append("【句段检查】叙述段多句率=%.2f%%(%d/%d) 台词内句号=%d 混合段=%d 混合段多句候选=%d 引号不平衡=%d；新稿单句成段/台词内句号规则仅报告，不自动改文。" % (
        measures['narrative_multi_rate'], measures['narrative_multi_paragraphs'], measures['narrative_paragraphs'],
        measures['dialogue_internal_periods'], measures['mixed_paragraphs'], len(measures['mixed_multi_lines']), measures['quote_errors']))
    out.append("【强度参考·仅记录】强度词=%d/%.2f每千字 冷热词=%d/%.2f每千字 感叹号密度=%.2f/千；固定窄词表，非完整语义统计。" % (
        measures['intensity_count'], measures['intensity_per_1000'], measures['thermal_count'], measures['thermal_per_1000'], measures['exclamations_per_1000']))
    hits = []
    for index in measures['narrative_multi_lines']:
        hits.append('[叙述段多句·正文段%d] %s' % (index, paras[index - 1]))
    for index in measures['mixed_multi_lines']:
        hits.append('[混合段多句·人判·正文段%d] %s' % (index, paras[index - 1]))
    for position in measures['dialogue_period_offsets']:
        hits.append('[台词内句号] ...%s...' % body[max(0, position - 15):position + 16].replace('\n', ''))
    pats = [
        ("视线", RE_VIEW), ("破折号", re.escape(EM)), ("明喻", RE_SIM), ("微表情", RE_MICRO),
        ("文艺词", RE_LIT), ("不是而是", RE_NOTBUT), ("括号吐槽", LP + r"[^" + RP + r"]{1,30}" + RP),
        ("虚写姿态", RE_VAGUE), ("计时", RE_TIMER), ("翻译腔", RE_TRANS), ("句首连接词", RE_HEADCONN),
        ("禁词", RE_BAN), ("眼部使用候选·人判", RE_EYE_CAND),
        ("过拟合雅词", RE_YACI), ("禁用雅词", RE_YACI_BAN),
    ]
    for nm, pat in pats:
        for m in re.finditer(pat, body):
            s0 = max(0, m.start() - 12)
            e0 = min(len(body), m.end() + 12)
            hits.append("[%s] ...%s..." % (nm, body[s0:e0].replace("\n", "")))
    for i, x in enumerate(plen):
        if x > seg_limit:
            hits.append("[超%g字=%d] %s" % (seg_limit, x, paras[i][:80]))
    if kong > 1:
        hits.append("[场景空行候选=%d] 人工区分场景切换与普通段间滥空行，不自动硬判" % kong)
    for match in sim_candidates:
        hits.append('[明喻宽候选·人判] ' + match.group())
    return out, hits


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    if len(sys.argv) != 4:
        print(f"用法：python -B -X utf8 {paths.SCRIPT_RUN_SCAN} <待查稿> <新输出路径> <标签>", file=sys.stderr)
        return 2
    src, out_path, tag = sys.argv[1:]
    try:
        with open(src, encoding="utf-8-sig") as f:
            raw = f.read()
        out, hits = scan_text(raw, tag)
        Path(out_path).parent.mkdir(parents=True, exist_ok=True)
        with open(out_path, "x", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(out) + "\n" + "-" * 30 + "\n" + "\n".join(hits[:80]) + "\n")
        print("\n".join(out))
        print("报告已生成（不代表审稿通过） ->", out_path)
        return 0
    except (OSError, ValueError) as exc:
        print('自查失败：%s' % exc, file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
