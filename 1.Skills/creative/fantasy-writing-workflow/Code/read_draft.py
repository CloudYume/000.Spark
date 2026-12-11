# -*- coding: utf-8 -*-
'''Code/read_draft.py：受控读取，默认只打印前 20 段，防整本倾出。
用法：
  python -B -X utf8 Code/read_draft.py "<文件>"              前 20 段
  python -B -X utf8 Code/read_draft.py "<文件>" -n 30        前 30 段
  python -B -X utf8 Code/read_draft.py "<文件>" -p 3 6       第 3 到 6 段
  python -B -X utf8 Code/read_draft.py "<文件>" -p -3 -1     末尾 3 段
  python -B -X utf8 Code/read_draft.py "<文件>" -g 关键词 -c 2   命中段上下 2 段
  python -B -X utf8 Code/read_draft.py "<文件>" --stat       只看体量（段数/汉字数）
输出硬顶：60 段或 12000 字，超出截断并提示。'''
import re
import sys

sys.dont_write_bytecode = True


def main():
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
    a = sys.argv[1:]
    if not a:
        print(__doc__)
        return
    path = a[0]
    n = 20
    pr = None
    kw = None
    ctx = 0
    stat = False
    i = 1
    while i < len(a):
        if a[i] == '-n' and i + 1 < len(a):
            n = int(a[i + 1])
            i += 2
        elif a[i] == '-p' and i + 2 < len(a):
            pr = (int(a[i + 1]), int(a[i + 2]))
            i += 3
        elif a[i] == '-g' and i + 1 < len(a):
            kw = a[i + 1]
            i += 2
        elif a[i] == '-c' and i + 1 < len(a):
            ctx = int(a[i + 1])
            i += 2
        elif a[i] == '--stat':
            stat = True
            i += 1
        else:
            i += 1
    with open(path, encoding='utf-8-sig', errors='ignore') as f:
        txt = f.read().replace('\r\n', '\n')
    paras = [p for p in txt.split('\n') if p.strip()]
    total = len(paras)
    if stat:
        cjk = len(re.findall('[\u4e00-\u9fff]', txt))
        print('文件: %s' % path)
        print('段数: %d  汉字: %d  字符: %d' % (total, cjk, len(txt)))
        return
    if kw is not None:
        out = []
        hit = 0
        for idx, p in enumerate(paras):
            if kw in p:
                hit += 1
                lo = max(0, idx - ctx)
                hi = min(total, idx + ctx + 1)
                for j in range(lo, hi):
                    out.append('[%d] %s' % (j + 1, paras[j]))
                out.append('')
        head = '文件: %s  关键词: %s  命中 %d 段' % (path, kw, hit)
        sel = out
    elif pr is not None:
        s, e = pr
        if s < 0:
            s = total + s + 1
        if e < 0:
            e = total + e + 1
        s = max(1, s)
        e = min(total, e)
        sel = paras[s - 1:e]
        head = '文件: %s  第 %d-%d 段 / 共 %d 段' % (path, s, e, total)
    else:
        sel = paras[:n]
        head = '文件: %s  前 %d 段 / 共 %d 段' % (path, len(sel), total)
    body = '\n'.join(sel)
    if len(sel) > 60:
        sel = sel[:60]
        body = '\n'.join(sel)
        head += '  (已截到 60 段)'
    if len(body) > 12000:
        body = body[:12000]
        head += '  (已截到 12000 字)'
    print(head)
    print(body)


if __name__ == '__main__':
    main()
