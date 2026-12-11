# -*- coding: utf-8 -*-
"""完整源件阅读回执。记录会话人工确认的原生read覆盖，不伪称脚本证明理解。

start创建空回执；record/record-batch只能在实际read之后；verify校验当前来源和完整区间。
独立源件分组原生read后用record-batch一次确认已读区间，禁止自动整清单确认。
回执不是正典、不属于主manifest、不跨会话复用。环境有DSH_SESSION_ID时必须一致。
"""
import argparse
import hashlib
import importlib.util
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import paths  # noqa: E402

ROOT = paths.ROOT
RECEIPTS = paths.DIR_PACKS_RECEIPTS


def builder(root):
    root = Path(root)
    spec = importlib.util.spec_from_file_location('reading_gate_builder', root / paths.SCRIPT_BUILD_PACKS)
    b = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(b)
    return b


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def stamp():
    return datetime.now().astimezone().isoformat(timespec='seconds')


def session_check(session_id):
    if not isinstance(session_id, str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,128}', session_id):
        raise ValueError('session-id只能用当前会话标识中的字母、数字、下划线、连字符')
    actual = os.environ.get('DSH_SESSION_ID')
    if actual and actual != session_id:
        raise ValueError('session-id与当前DSH_SESSION_ID不一致，禁止复用其他会话阅读记录')


def current(root, chapter):
    if type(chapter) is not int or chapter <= 0:
        raise ValueError('章号必须为正整数')
    root = Path(root)
    b = builder(root)
    info = b.inspect_ready(root, chapter)
    if info.get('input_mode') != 'full-read-v1':
        raise ValueError('仅完整阅读模式可建立本次阅读回执，旧切片卡须先重新备料')
    plan = info.get('reading_plan', [])
    if not plan:
        raise ValueError('缺少完整必读清单')
    product_paths = [paths.pack_card_rel(chapter), paths.PACK_Z_COMMON]
    return plan, {rel: sha(root / rel) for rel in product_paths}


def receipt_path(root, value):
    root = Path(root)
    p = Path(value)
    if not p.is_absolute():
        p = root / p
    p = p.resolve()
    base = (root / RECEIPTS).resolve()
    if not p.is_relative_to(base) or p.suffix != '.json':
        raise ValueError(f'回执路径必须位于 {RECEIPTS} 内，不能越界')
    return p


def start(root, chapter, session_id):
    root = Path(root)
    session_check(session_id)
    plan, products = current(root, chapter)
    path = receipt_path(root, paths.pack_receipt_rel(chapter, session_id))
    path.parent.mkdir(parents=True, exist_ok=True)
    data = {'schema': 'full-read-receipt-v1', 'chapter': chapter, 'session_id': session_id,
            'created_at': stamp(), 'products': products, 'reading_plan': plan,
            'coverage': {}, 'notice': '空记录不代表读过；只能在本会话原生read实际完成后记录。哈希/区间不能证明理解或替代read。'}
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2)
        stream.write('\n')
    return path


def declared_ranges(item):
    """清单声明的可读行段；未声明范围＝整份文件。"""
    return [list(x) for x in (item.get('ranges') or [[1, item['lines']]])]


def in_declared(item, first, last):
    return any(a <= first <= last <= z for a, z in declared_ranges(item))


def load_current(root, path, session_id):
    root = Path(root)
    session_check(session_id)
    path = receipt_path(root, path)
    raw = path.read_bytes()
    data = json.loads(raw)
    if not isinstance(data, dict) or data.get('schema') != 'full-read-receipt-v1':
        raise ValueError('阅读回执格式不符')
    if data.get('session_id') != session_id:
        raise ValueError('阅读回执不属于当前会话')
    expected_path = receipt_path(root, paths.pack_receipt_rel(data.get("chapter", 0), session_id))
    if path != expected_path:
        raise ValueError('回执文件位置与章号/会话标识不一致')
    plan, products = current(root, data.get('chapter'))
    if data.get('products') != products or data.get('reading_plan') != plan:
        raise ValueError('任务卡、Z包或来源已变化，本阅读回执过期；回准备流程核对，不改哈希冒充已读')
    coverage = data.get('coverage')
    if not isinstance(coverage, dict) or set(coverage) - {x['source'] for x in plan}:
        raise ValueError('覆盖记录包含清单以外的来源或格式错误')
    for item in plan:
        intervals = coverage.get(item['source'], [])
        if not isinstance(intervals, list):
            raise ValueError('覆盖区间须为列表')
        for span in intervals:
            if (not isinstance(span, list) or len(span) != 2 or
                any(type(x) is not int for x in span) or not in_declared(item, span[0], span[1])):
                raise ValueError('覆盖区间非法、越界或超出已核准读取范围')
    return path, raw, data


def merged(spans):
    out = []
    for a, z in sorted(spans):
        if out and a <= out[-1][1] + 1:
            out[-1][1] = max(out[-1][1], z)
        else:
            out.append([a, z])
    return out


def record_batch(root, path, session_id, entries, confirm_read=False):
    """一组原生read实际完成后集中记录；全部校验通过才原子写入一次。"""
    root = Path(root)
    if confirm_read is not True:
        raise ValueError('必须刚实际read完成后显式--confirm-read，不自动确认')
    if not isinstance(entries, list) or not entries:
        raise ValueError('批次须为非空JSON数组')
    path, raw, data = load_current(root, path, session_id)
    catalog = {x['source']: x for x in data['reading_plan']}
    for entry in entries:
        if not isinstance(entry, dict) or set(entry) != {'source', 'start_line', 'end_line'}:
            raise ValueError('批次每项只能含source、start_line、end_line')
        source, first, last = entry['source'], entry['start_line'], entry['end_line']
        item = catalog.get(source) if isinstance(source, str) else None
        if (not item or type(first) is not int or type(last) is not int
                or not in_declared(item, first, last)):
            raise ValueError('来源不在清单、区间越界或超出已核准读取范围；只能记录实际返回的完整行范围')
        data['coverage'][source] = merged(data['coverage'].get(source, []) + [[first, last]])
    data['updated_at'] = stamp()
    load_current(root, path, session_id)
    if path.read_bytes() != raw:
        raise ValueError('回执在记录期间变化，停止写入')
    b = builder(root)
    b.atomic_replace(path, b.json_bytes(data))
    return data


def record(root, path, session_id, source, first, last, confirm_read=False):
    return record_batch(root, path, session_id,
                        [{'source': source, 'start_line': first, 'end_line': last}], confirm_read)


def verify(root, path, session_id):
    _, _, data = load_current(root, path, session_id)
    missing = []
    for item in data['reading_plan']:
        recorded = merged(data['coverage'].get(item['source'], []))
        for a, z in declared_ranges(item):
            cursor = a
            for ca, cz in recorded:
                if cz < cursor or ca > z:
                    continue
                if ca > cursor:
                    missing.append(f'{item["source"]}:{cursor}–{ca-1}')
                cursor = max(cursor, cz + 1)
            if cursor <= z:
                missing.append(f'{item["source"]}:{cursor}–{z}')
    return missing


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('start')
    p.add_argument('--chapter', required=True, type=int)
    p.add_argument('--session-id', required=True)
    for cmd in ('record', 'record-batch', 'verify'):
        p = sub.add_parser(cmd)
        p.add_argument('--receipt', required=True)
        p.add_argument('--session-id', required=True)
        if cmd == 'record':
            p.add_argument('--source', required=True)
            p.add_argument('--start-line', type=int, required=True)
            p.add_argument('--end-line', type=int, required=True)
            p.add_argument('--confirm-read', action='store_true')
        elif cmd == 'record-batch':
            p.add_argument('--entries-json', required=True,
                           help='已实际read区间的JSON数组；不接受自动整清单确认')
            p.add_argument('--confirm-read', action='store_true')
    args = ap.parse_args(argv)
    try:
        if args.cmd == 'start':
            print('已建立空阅读回执：' + start(ROOT, args.chapter, args.session_id).relative_to(ROOT).as_posix())
            print('下一步用原生read逐件读完；脚本读取与算哈希不算阅读。')
        elif args.cmd == 'record':
            record(ROOT, args.receipt, args.session_id, args.source, args.start_line, args.end_line, args.confirm_read)
            print('已记录本会话人工确认的read覆盖，不证明语义理解。')
        elif args.cmd == 'record-batch':
            entries = json.loads(args.entries_json)
            record_batch(ROOT, args.receipt, args.session_id, entries, args.confirm_read)
            print(f'已集中记录{len(entries)}段本会话人工确认的read覆盖，不证明语义理解。')
        else:
            missing = verify(ROOT, args.receipt, args.session_id)
            if missing:
                print('阅读未完成，禁止开写；缺少：\n' + '\n'.join(missing))
                return 2
            print('阅读覆盖PASS：当前会话清单全部行段有人工read记录，版本未漂移；仍须核知情、揭示与规则冲突，不等于语义/质量已验收。')
        return 0
    except Exception as exc:
        print('阅读门禁停止：' + str(exc), file=sys.stderr)
        return 2


if __name__ == '__main__':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
    raise SystemExit(main())
