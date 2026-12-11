# -*- coding: utf-8 -*-
"""按「归属」重建角色卡索引，供检索用。

读 `Characters/*.txt` 的 `- 归属：` 与 `- 身份：` 两行，按
国度 › 行省 › 城市 › 城区 分组，输出 `Index/character-cards.md`。
用法：python -B -X utf8 Code/build_character_index.py [--check]
"""
import argparse
import glob
import os
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import paths  # noqa: E402

ROOT = paths.ROOT
CARDS = ROOT / paths.DIR_CHARACTERS
OUT = ROOT / paths.INDEX_CHARACTER_CARDS

REGION_RE = re.compile(r"^-\s*归属：(.+)$")
FIELD_RE = re.compile(r"^-\s*(身份|点位|角色)：(.+)$")

DISTRICT_ORDER = []
CANON_ORDER = []  # 可选：新项目城区前缀，默认不归并。
DISTRANK = {}  # 可选：新项目城区排序权重。


def norm_district(d):
    d = (d or "").strip()
    for c in CANON_ORDER:
        if d.startswith(c):
            return c
    return d or "未分片区"


def parse_card(path):
    name = os.path.basename(path)[:-4]
    short = re.split(r"[（(]", name)[0]
    region, ident = "", ""
    with open(path, encoding="utf-8-sig") as stream:
        lines = stream.read().splitlines()
    for line in lines:
        m = REGION_RE.match(line.strip())
        if m and not region:
            region = m.group(1).strip()
            continue
        m = FIELD_RE.match(line.strip())
        if m and not ident:
            ident = m.group(2).strip()
    parts = [p.strip() for p in region.split("｜")] if region else []
    country = parts[0] if len(parts) > 0 else "（未标）"
    province = parts[1] if len(parts) > 1 else ""
    city = parts[2] if len(parts) > 2 else "（未标）"
    district = parts[3] if len(parts) > 3 else ""
    return {
        "short": short,
        "file": os.path.basename(path),
        "country": country,
        "province": province,
        "city": city,
        "district": district,
        "ident": ident,
    }


def district_key(d):
    return (DISTRANK.get(d, 99), d)


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='只读核验，不改角色索引')
    args = parser.parse_args(argv)
    card_paths = sorted(glob.glob(str(CARDS / "*.txt"))) if CARDS.is_dir() else []
    cards = [parse_card(p) for p in card_paths if not os.path.basename(p).startswith('00')]
    names = [c['short'] for c in cards]
    if len(names) != len(set(names)):
        raise ValueError('角色卡规范名重复，请先合并来源')
    cities = {}
    for c in cards:
        cities.setdefault((c["country"], c["province"], c["city"]), []).append(c)

    out = ["# 角色卡索引（自动生成，只读不改）", ""]
    out.append(f"角色卡 {len(cards)} 张；按 国度 › 行省 › 城市 › 城区 分组。卡文件在 `{paths.DIR_CHARACTERS}/`。")
    out.append("")
    out.append("用法：写某一城／某一区的戏之前，翻对应小节拿在场人的卡；数值与钉位仍以卡内为准。")
    out.append("")

    for (country, province, city) in sorted(cities, key=lambda k: (k[0], k[2])):
        group = cities[(country, province, city)]
        out.append("## %s（%s · %s）· %d 张" % (city, country, province, len(group)))
        out.append("")
        buckets = {}
        for c in group:
            buckets.setdefault(norm_district(c["district"]), []).append(c)
        for d in sorted(buckets, key=district_key):
            out.append("### %s" % d)
            out.append("")
            out.append("| 角色 | 身份 | 卡文件 |")
            out.append("|---|---|---|")
            for c in sorted(buckets[d], key=lambda x: x["short"]):
                out.append("| %s | %s | `%s` |" % (c["short"], c["ident"] or "—", c["file"]))
            out.append("")

    if not args.check:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        with OUT.open("w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(out))
    print("%s -> %s（%d 张，跳过00说明文件）" % (
        "只读核验，未写文件" if args.check else "ok", OUT, len(cards)))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
