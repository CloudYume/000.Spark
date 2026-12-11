# -*- coding: utf-8 -*-
"""项目检索词表：人物别名、噪音过滤，供 Code/search_chapters.py 与 Code/build_index.py 共用。
词条默认留空，按新项目真实角色登记。
"""
import re
import sys

sys.dont_write_bytecode = True

PERSONS = {}  # 规范名 -> 别名列表；新项目自行填写，不继承其他作品人物。

SINGLE_NOISE = {}


def term_in_line(line, term):
    """判断该行是否真的提到 term；保留单字噪音过滤接口。"""
    if len(term) == 1 and term in SINGLE_NOISE:
        return term in re.sub(SINGLE_NOISE[term], "", line)
    return term in line


def canon_terms(word):
    """把任意别名归到规范名，返回 (规范名, [全部检索词])；不认识的原样返回。"""
    for canon, aliases in PERSONS.items():
        if word == canon or word in aliases:
            terms = []
            for t in [canon] + list(aliases):
                if t not in terms:
                    terms.append(t)
            return canon, terms
    return word, [word]


def person_in_text(name, aliases, text):
    """章节里是否出现该人物（供建索引用）。"""
    terms = []
    for t in [name] + list(aliases):
        if t not in terms:
            terms.append(t)
    for line in text.split("\n"):
        for t in terms:
            if term_in_line(line, t):
                return True
    return False


def compress_ranges(nums):
    """把章号列表压成 1-5, 7, 9-12 形式。"""
    nums = sorted(set(nums))
    if not nums:
        return "未出现"
    out = []
    start = prev = nums[0]
    for n in nums[1:]:
        if n == prev + 1:
            prev = n
            continue
        out.append(str(start) if start == prev else "%d-%d" % (start, prev))
        start = prev = n
    out.append(str(start) if start == prev else "%d-%d" % (start, prev))
    return ", ".join(out)
