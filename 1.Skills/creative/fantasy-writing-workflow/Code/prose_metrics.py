# -*- coding: utf-8 -*-
"""出稿检查共享纯计算层；不改文本、不判文学质量、不读取 Chapters/。

叙述段＝无双引号台词的非空段；混合段另报，不把其多句率混入分母。
引号跨段保持配对；不平衡引号显式报候选。连续？！按一次句末计。
密度统一以输入正文去空白字符为分母；diff原有指标仍保留原算法。
"""
import re
import sys

sys.dont_write_bytecode = True

# 长形式先匹配；如同…般只算一处，不与后缀重复计数。
RE_SIM = r"(?:如同|宛如|恍若|如|像)[^，。；！？!?\n“”]{1,20}?般|像[^，。；！？!?\n“”]{1,12}?一样|似的|宛如|恍若|如同"
INTENSITY_WORDS = ('极其', '格外', '剧烈', '激烈', '死死', '狠狠', '猛地', '拼命', '急切', '急迫', '疯狂', '狂乱', '过载', '巨大')
THERMAL_WORDS = ('滚烫', '滚热', '冰凉', '冰冷', '严寒', '寒冷', '酷寒', '冷硬', '温热', '温暖', '热度', '热力', '体温', '死冷', '冻冷', '冷得', '热得')
RE_INTENSITY = '|'.join(map(re.escape, INTENSITY_WORDS))
RE_THERMAL = '|'.join(map(re.escape, THERMAL_WORDS))
ENDINGS = frozenset('。！？!?')
IGNORE_TAIL = frozenset('。！？!?…，,；;：:— \t\r\n”’」』')
PAIRS = {'“': '”', '‘': '’', '「': '」', '『': '』', '"': '"'}


def measure(paragraphs):
    paras = list(paragraphs)
    text = '\n'.join(paras)
    chars = len(re.sub(r'\s', '', text))
    outside = [True] * len(text)
    dialogue = [False] * len(text)
    stack, spans, errors = [], [], []
    for i, ch in enumerate(text):
        active_dialogue = any(item[2] for item in stack)
        if stack and ch == stack[-1][0]:
            closer, start, is_dialogue = stack.pop()
            outside[i] = False
            dialogue[i] = active_dialogue
            if is_dialogue:
                spans.append((start, i))
        elif ch in PAIRS:
            is_dialogue = not stack and ch in ('“', '"')
            stack.append((PAIRS[ch], i, is_dialogue))
            outside[i] = False
            dialogue[i] = active_dialogue or is_dialogue
        elif ch in ('”', '’', '」', '』'):
            outside[i] = False
            dialogue[i] = active_dialogue
            errors.append(i)
        else:
            outside[i] = not stack
            dialogue[i] = active_dialogue
    errors.extend(item[1] for item in stack)
    internal_periods = []
    for start, end in spans:
        for i in range(start + 1, end):
            if text[i] == '。' and any(c not in IGNORE_TAIL for c in text[i + 1:end]):
                internal_periods.append(i)
    narrative, multi, mixed, multi_lines, mixed_lines = 0, 0, 0, [], []
    offset = 0
    for index, para in enumerate(paras, 1):
        n = len(para)
        has_dialogue = any(dialogue[offset:offset+n])
        visible = ''.join(c if outside[offset+j] else ' ' for j, c in enumerate(para))
        ends = len(re.findall(r'[。！？!?]+', visible))
        if has_dialogue:
            if re.search(r'[^\s。！？!?，,；;：:…—]', visible):
                mixed += 1
                if ends >= 2:
                    mixed_lines.append(index)
        elif para.strip():
            narrative += 1
            if ends >= 2:
                multi += 1
                multi_lines.append(index)
        offset += n + 1
    intensity = len(re.findall(RE_INTENSITY, text))
    thermal = len(re.findall(RE_THERMAL, text))
    return {
        'chars': chars,
        'narrative_paragraphs': narrative,
        'narrative_multi_paragraphs': multi,
        'narrative_multi_rate': round(multi * 100 / narrative, 2) if narrative else 0.0,
        'narrative_multi_lines': multi_lines,
        'mixed_paragraphs': mixed,
        'mixed_multi_lines': mixed_lines,
        'dialogue_internal_periods': len(internal_periods),
        'dialogue_period_offsets': internal_periods,
        'quote_errors': len(errors),
        'intensity_count': intensity,
        'intensity_per_1000': round(intensity * 1000 / max(chars, 1), 2),
        'thermal_count': thermal,
        'thermal_per_1000': round(thermal * 1000 / max(chars, 1), 2),
        'exclamations_per_1000': round(text.count('！') * 1000 / max(chars, 1), 2),
    }
