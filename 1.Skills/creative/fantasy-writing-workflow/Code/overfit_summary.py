# -*- coding: utf-8 -*-
"""过拟合摘要（只读 State/overfit-ledger.json，输出硬顶摘要；模型禁止整读逐行diff/统计/数据台账原文）

用法：
    python -B -X utf8 Code/overfit_summary.py          # 最近 5 章
    python -B -X utf8 Code/overfit_summary.py 10       # 最近 10 章

输出（stdout，≈1.2K tok 硬顶）：
    全库概览 / 近 N 章形态表 / 病征密度趋势 / 保留率异常 / 纪律提醒
"""
import json
import re
import statistics
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import paths  # noqa: E402

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = paths.ROOT
LEDGER = ROOT / paths.STATE_OVERFIT_LEDGER
SPECIAL = ROOT / paths.STATE_SPECIAL_CHAPTERS

MAX_CHARS = 2400  # 输出硬顶（字符），防失控
DEFAULT_N = 5


def load_special():
    """返回特例章号集合 {int}；无文件返回空集"""
    if not SPECIAL.exists():
        return set()
    try:
        with SPECIAL.open(encoding="utf-8") as f:
            d = json.load(f)
        out = set()
        for item in d.get("特例", []):
            rng = str(item.get("章号", ""))
            m = re.search(r"(\d+)\s*[-–~]\s*(\d+)", rng)
            if m:
                out.update(range(int(m.group(1)), int(m.group(2)) + 1))
            else:
                m2 = re.search(r"\d+", rng)
                if m2:
                    out.add(int(m2.group()))
        return out
    except Exception:
        return set()


def f1(x):
    try:
        return f"{float(x):.1f}"
    except Exception:
        return "-"


def main():
    if not LEDGER.exists():
        print(f"✗ 找不到 {paths.STATE_OVERFIT_LEDGER} —— 现行账在归档时按 {paths.DIR_OUTPUTS_DIFF_REVIEW}/ 报告回填；新项目无记录时保持空账")
        return
    with LEDGER.open(encoding="utf-8") as f:
        d = json.load(f)
    updated = d.get("_更新", "?")
    chs = sorted(int(k) for k in d if k.isdigit())
    if not chs:
        print("✗ 台账为空")
        return
    special = load_special()
    n = DEFAULT_N
    if len(sys.argv) > 1 and sys.argv[1].isdigit():
        n = max(1, int(sys.argv[1]))
    recent = chs[-n:]
    latest = d[str(chs[-1])]

    L = []
    A = L.append
    A(f"【过拟合摘要】台账更新 {updated}｜收录 {len(chs)} 章（{chs[0]}–{chs[-1]}）｜本摘要看最近 {len(recent)} 章")

    if special:
        hit = [c for c in recent if c in special]
        if hit:
            A("※ 特例章（不计文风基准）：" + "、".join(str(c) for c in hit))

    A("")
    A("〔形态〕章｜保留率%｜新写%｜均段长(定)｜最长段(定)｜碎段率%(定)")
    for c in recent:
        ch = d[str(c)]
        tag = "◆特例" if c in special else ""
        A(f"  {c:>4}｜{f1(ch.get('保留率')):>6}｜{f1(ch.get('新写占比')):>5}｜"
          f"{f1((ch.get('均段长') or ['-','-'])[1] if len(ch.get('均段长',[]))>1 else '-'):>8}｜"
          f"{str((ch.get('最长') or ['-','-'])[1] if len(ch.get('最长',[]))>1 else '-'):>8}｜"
          f"{f1((ch.get('碎段率') or ['-','-'])[1] if len(ch.get('碎段率',[]))>1 else '-'):>8} {tag}")

    A("")
    A("〔病征·定稿密度/千字〕组｜最新｜近N中位｜状态（判定以 overfit_diff.py 为准）")
    lz = latest.get("病征") or {}
    rows = []
    for g, v in lz.items():
        try:
            cur = float(v.get("定密度", 0) or 0)
        except Exception:
            continue
        hist = []
        for c in recent[:-1]:
            vv = (d[str(c)].get("病征") or {}).get(g)
            if vv:
                try:
                    hist.append(float(vv.get("定密度", 0) or 0))
                except Exception:
                    pass
        med = statistics.median(hist) if hist else cur
        st = "↑偏高" if med > 0 and cur > med * 1.5 else ("·平稳" if cur else "0")
        rows.append((cur, med, g, st))
    rows.sort(reverse=True)
    shown = 0
    for cur, med, g, st in rows:
        if cur == 0 and st == "0" and shown >= 8:
            continue
        A(f"  {g:<10} {cur:>6.2f}  {med:>6.2f}  {st}")
        shown += 1
        if shown >= 14:
            A("  （其余为零值组，略）")
            break

    yaci = latest.get("雅词逐词")
    if yaci:
        top = [x for x in yaci if len(x) >= 3 and x[2] > 0][:5]
        if top:
            A("")
            A("〔过拟合雅词·最新章〕" + "；".join(f"{w}×{c}" for w, _, c in top) + "（整类额度≤3/章）")

    bad = [c for c in recent
           if c not in special and isinstance(d[str(c)].get("保留率"), (int, float))
           and float(d[str(c)]["保留率"]) < 80]
    if bad:
        A("")
        A("⚠ 保留率 <80% 且非特例：" + "、".join(f"{c}章({f1(d[str(c)]['保留率'])}%)" for c in bad)
          + " —— 大改章，注意是否该标特例")

    A("")
    A(f"〔纪律〕逐行diff/数据台账/统计禁止整读；验收只看本摘要；细查跑 {paths.SCRIPT_OVERFIT_DIFF} 只看其 stdout 结论。（记录仅来自本项目实际复盘）")
    A("〔升级节奏〕协议升级不设固定周期，由主人手动发起：届时读候选证据＋本摘要，出条款候选，主人拍板。")

    text = "\n".join(L)
    if len(text) > MAX_CHARS:
        text = text[:MAX_CHARS] + "\n…（超硬顶截断——这不该发生，请检查脚本）"
    print(text)


if __name__ == "__main__":
    main()
