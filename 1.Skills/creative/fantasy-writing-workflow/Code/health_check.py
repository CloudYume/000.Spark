# -*- coding: utf-8 -*-
"""西幻任务包只读体检：当前源件、manifest、批准态与实际切片联合验收。

用法：python -B -X utf8 Code/health_check.py --chapter 1
--card 只接受本章固定受管路径，不借文件名检查另一文件。
退出码：0 全过；1 ERROR 阻断；2 只有 WARN。体量仅报告，不设阈值。
"""
import argparse
import hashlib
import importlib.util
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import paths  # noqa: E402

ROOT = paths.ROOT
PACKS = ROOT / paths.DIR_PACKS
BIG_FILE_CHARS = 8000
SLICE_LIMITS = {'settings': 8, 'per_role': 6, 'continuity': 8}
_BUILDER = None


def builder_module():
    global _BUILDER
    if _BUILDER is None:
        spec = importlib.util.spec_from_file_location('xihuan_pack_builder', ROOT / paths.SCRIPT_BUILD_PACKS)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        _BUILDER = module
    return _BUILDER


def read(path):
    return Path(path).read_bytes().decode('utf-8-sig').replace('\r\n', '\n').replace('\r', '\n')


def section(text, heading):
    match = re.search(r'^■ ' + re.escape(heading) + r'[^\n]*\n(.*?)(?=^■ |\Z)', text, re.M | re.S)
    return match.group(1) if match else ''


def check_full_read(b, chapter, cfg, card_t, z_t, inputs, rows, catalog, errs):
    """完整阅读模式体检：清单覆盖、规则5件、防内联、前情覆盖与Z包当前渲染。"""
    ready_info = None
    try:
        ready_info = b.inspect_ready(ROOT, chapter)
    except b.BuildError as exc:
        errs.append(str(exc))
    plan = (ready_info or {}).get('reading_plan', [])
    if not plan:
        errs.append('完整阅读模式没有必读源件清单')
    if len(re.findall(r'^■ 完整阅读清单[^\n]*$', card_t, re.M)) != 1:
        errs.append('任务卡须唯一含■ 完整阅读清单')
    if '材料就绪不等于本次已读' not in card_t:
        errs.append('任务卡缺少材料就绪与本次阅读的区分')
    if b.READING_CONTINUITY_NOTE not in card_t:
        errs.append('任务卡缺少归档前情只取剧情、文体不可模仿声明')
    if plan:
        block = b.render_reading_plan(plan)
        if block not in card_t:
            errs.append('任务卡完整阅读清单与当前来源渲染不一致')
        for item in plan:
            path = ROOT / item['source']
            if not path.is_file():
                errs.append('完整阅读来源缺失：' + item['source'])
                continue
            if hashlib.sha256(path.read_bytes()).hexdigest() != item['sha256']:
                errs.append('完整阅读来源哈希与当前文件不符：' + item['source'])
            if item['category'] in ('roles', 'settings', 'continuity', 'rules'):
                text = read(path)
                if len(text) >= BIG_FILE_CHARS and text.strip() in card_t:
                    errs.append('完整阅读模式内联源件正文：' + item['source'])
    groups = {}
    for item in plan:
        groups.setdefault(item['category'], []).append(item)
    rules = [x['source'] for x in groups.get('rules', [])]
    missing_rules = [name for name in b.FULL_READ_RULES if name not in rules]
    if missing_rules:
        errs.append('完整母规则缺件：' + '、'.join(missing_rules))
    if len(rules) != len(b.FULL_READ_RULES) or len(set(rules)) != len(rules):
        errs.append('完整母规则须恰好5件且不重复；不得以速查卡替代')
    if b.STYLE_CARD not in rules:
        errs.append('完整母规则缺少唯一文风基准 ' + b.STYLE_CARD)
    required = b.required_cast(rows[chapter], catalog, cfg)
    listed = [x.get('name') for x in groups.get('roles', [])]
    if sorted(listed) != sorted(required):
        errs.append('完整阅读清单角色卡与本章人物不一致：缺 %s／多 %s'
                    % ('、'.join(sorted(set(required) - set(listed))) or '无',
                       '、'.join(sorted(set(listed) - set(required))) or '无'))
    chapters = [x.get('chapter') for x in groups.get('continuity', [])]
    if chapter > 1 and (chapter - 1) not in chapters:
        errs.append(f'完整阅读清单缺少前一章第{chapter - 1}章的归档正文')
    if len(set(chapters)) != len(chapters):
        errs.append('完整阅读清单前情章节重复')
    if len(groups.get('samples', [])) != 2:
        errs.append('完整阅读清单须含两片不同文风取样')
    manifest, _ = b.load_manifest(ROOT)
    expected_z = b.render_z(inputs, b.load_config(inputs),
                            manifest.get('built_at', '') if manifest else '')
    if z_t != expected_z:
        errs.append('Z包与当前完整渲染不一致')
    stats = {'card': len(card_t), 'z': len(z_t), 'input_mode': b.FULL_READ_MODE,
             'reading_plan': plan, 'reading_files': len(plan),
             'reading_bytes': sum(item['bytes'] for item in plan),
             'total_bytes': len(card_t.encode('utf-8')) + len(z_t.encode('utf-8')),
             'style_card': 1 if b.STYLE_CARD in rules else 0,
             '规则件': len(rules), '角色卡': len(groups.get('roles', [])),
             '设定件': len(groups.get('settings', [])),
             '归档章节': len(groups.get('continuity', [])),
             '文风取样': len(groups.get('samples', [])),
             '设定切片': 0, '人物切片': 0, '前情切片': 0}
    return list(dict.fromkeys(errs)), stats


def check_pack(chapter):
    errs, warns = [], []
    card = ROOT / paths.pack_card_rel(chapter)
    zpack = ROOT / paths.PACK_Z_COMMON
    if not card.is_file():
        return [f'任务卡不存在：{card.name}；回任务包会话构建'], warns, {}
    if not zpack.is_file():
        return [f'Z-通用规则包缺失：{zpack.name}'], warns, {}
    try:
        card_t, z_t = read(card), read(zpack)
        b = builder_module()
        inputs = b.Inputs(ROOT)
        config = b.load_config(inputs)
        rows = b.parse_outline(inputs.read(b.SOURCES['outline']))
        catalog = b.role_catalog(inputs)
        cfg = config['chapters'].get(str(chapter), {})
        if cfg.get('input_mode') == b.FULL_READ_MODE:
            errs, stats = check_full_read(b, chapter, cfg, card_t, z_t, inputs, rows, catalog, errs)
            return list(dict.fromkeys(errs)), warns, stats
        try:
            b.inspect_ready(ROOT, chapter)
        except b.BuildError as exc:
            errs.append(str(exc))
        role_t = section(card_t, '本章人物阶段切片')
        setting_t = section(card_t, '相关设定切片')
        continuity_t = section(card_t, '真实归档前情')
        role_n = len(re.findall(r'^\[' + re.escape(paths.DIR_CHARACTERS) + r'/[^\n]+?:\d+(?:[–—-]\d+)?\]', role_t, re.M))
        sec_n = len(re.findall(r'｜来源：', setting_t))
        cont_n = len(re.findall(r'^已核验来源摘录（第\d+章）', continuity_t, re.M))
        stats = {'card': len(card_t), 'z': len(z_t),
                 'total_bytes': len(card_t.encode('utf-8')) + len(z_t.encode('utf-8')),
                 'slices': role_n + sec_n + cont_n,
                 '设定切片': sec_n, '人物切片': role_n, '前情切片': cont_n}
        for count, limit, label in ((sec_n, 8, '设定'), (cont_n, 8, '前情')):
            if count > limit:
                errs.append(f'{label}切片 {count} 条超过上限 {limit}')
        role_issues = []
        required = b.cast_for(rows[chapter], catalog, inputs, cfg, role_issues)
        errs.extend(role_issues)
        if required.strip() != role_t.strip():
            errs.append('本章人物阶段切片不完整或与当前批准切片不一致')
        for key, block in (('settings', setting_t), ('continuity', continuity_t)):
            for ref in cfg.get(key, []):
                quote = ref.get('quote', '')
                if not quote or quote not in block:
                    errs.append(f'{key}实际引文缺失或已变化：{ref.get("source")}')
        for rel in inputs.snapshot:
            if rel.startswith((paths.DIR_CHARACTERS + '/', paths.DIR_WORLD + '/')):
                full = inputs.read(rel)
                if len(full) >= BIG_FILE_CHARS and full.strip() in card_t:
                    errs.append(f'整读大文件：{rel} 全文进卡，须改精确切片')
        if '严格按Z包获批四步' not in card_t:
            errs.append('任务卡缺少现行四步出稿纪律引用')
        manifest, _ = b.load_manifest(ROOT)
        expected_z = b.render_z(inputs, config, manifest.get('built_at', '') if manifest else '')
        headings = re.findall(r'^■ .+$', z_t, re.M)
        if headings != ['■ 全局禁则（章纲精确引文）', '■ 固定揭示边界', '■ 出稿四步']:
            errs.append('Z包结构须仅含全局禁则、固定揭示边界和出稿四步')
        if z_t != expected_z:
            errs.append('Z包与当前完整渲染不一致（不能以关键词代替内容）')
        style_heading = '■ 文风基准（唯一文体来源·必读）'
        style = inputs.read(b.STYLE_CARD).rstrip()
        if (card_t.count(style_heading) != 1 or card_t.count(style) != 1
                or not card_t.endswith(style_heading + '\n' + style + '\n')):
            errs.append('任务卡末尾须唯一、完整内联现行文风卡')
        else:
            stats['style_card'] = 1
        if b.READING_CONTINUITY_NOTE not in card_t:
            errs.append('真实归档前情缺少只取剧情、文体不可模仿声明')
        return list(dict.fromkeys(errs)), warns, stats
    except Exception as exc:
        return errs + [f'体检无法完成：{exc}'], warns, {}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    group = ap.add_mutually_exclusive_group(required=True)
    group.add_argument('--chapter', type=int)
    group.add_argument('--card')
    args = ap.parse_args()
    chapter = args.chapter
    if args.card:
        card = Path(args.card).resolve()
        match = paths.PACK_CARD_RE.fullmatch(card.name)
        if not match or card != (PACKS / card.name).resolve():
            ap.error(f'--card 只接受 {paths.DIR_PACKS}/ 内规范受管任务卡')
        chapter = int(match.group(1))
    if chapter <= 0:
        ap.error('章号必须为正整数')
    errs, warns, stats = check_pack(chapter)
    print(f'=== 西幻出稿体检：第{chapter}章（只读） ===')
    if stats:
        print('  任务卡=%d字符 Z包=%d字符' % (stats['card'], stats['z']))
        print('  投喂合计=%d字节 (%.1f KB)' % (stats['total_bytes'], stats['total_bytes']/1024))
        if stats.get('input_mode') == 'full-read-v1':
            print('  完整必读源件=%d件 / %d字节 (%.1f KB)，无条数或体量截断' % (
                stats['reading_files'], stats['reading_bytes'], stats['reading_bytes']/1024))
            print('  分类=母规则%d / 角色卡%d / 设定%d / 归档章节%d / 取样%d' % (
                stats['规则件'], stats['角色卡'], stats['设定件'], stats['归档章节'], stats['文风取样']))
            print(f'  材料就绪不等于本次已读；须用原生read读完清单全文并按 {paths.SCRIPT_READING_GATE} 记录回执。')
        else:
            print('  切片=设定%d / 人物%d / 前情%d' % (stats['设定切片'], stats['人物切片'], stats['前情切片']))
            print('  文风卡=' + ('有' if stats.get('style_card') else '缺（阻断）'))
    for warning in warns:
        print('[WARN] ' + warning)
    for error in errs:
        print('[ERROR] ' + error)
    print('结论：' + (f'{len(errs)}项ERROR，阻断出稿。' if errs else f'{len(warns)}项WARN。' if warns else '全过。'))
    return 1 if errs else 2 if warns else 0


if __name__ == '__main__':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
    raise SystemExit(main())
