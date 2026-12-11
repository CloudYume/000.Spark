# -*- coding: utf-8 -*-
"""从新稿唯一章纲构建任务卡：full-read-v1 完整源件阅读清单；legacy 切片保留历史兼容。"""
import argparse
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path, PureWindowsPath
import re
import sys
import tempfile
import zipfile

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import paths  # noqa: E402

ROOT = paths.ROOT
MANIFEST = paths.STATE_PACKS_MANIFEST
PREPARATION = paths.STATE_PACKS_PREPARATION
SCOPE = "clean-workflow-v1"
SOURCES = {
    "outline": paths.LEDGER_CHAPTER_PLAN,
}
SAMPLE_DIR = paths.DIR_TOLKIEN_SAMPLES
STYLE_CARD = paths.RULE_STYLE_CARD
FULL_READ_MODE = 'full-read-v1'
LEGACY_MODE = 'legacy'
READING_CATEGORIES = ('rules', 'roles', 'settings', 'continuity', 'samples')
FULL_READ_RULES = paths.FULL_READ_RULES
DEFAULT_SAMPLES = {}
READING_CATEGORY_TITLE = {
    'rules': '完整母规则（5件固定，不得以速查卡或摘要替代）',
    'roles': '角色卡（整卡）',
    'settings': '设定（整份）',
    'continuity': '真实归档章节（整章）',
    'samples': '文风取样',
}
READING_LIST_HEADING = '■ 完整阅读清单'
READING_NOTICE = '材料就绪不等于本次已读'
READING_MAX_PURPOSE = 120
LEGACY_SLICE_KEYS = ('role_fields', 'samples', 'sample_hashes', 'samples_confirmed',
                     'settings', 'continuity', 'continuity_confirmed', 'cast_confirmed')
READING_CONTINUITY_NOTE = '真实归档前情（只取剧情；本书正文库＝AI 产出，文体不可模仿）'
SECRET_SECTION = re.compile(r'幕后|秘密|未批准|剧透|隐藏|未来计划')
ROLE_HEADING = re.compile(
    r'^(?:(?:#{1,6}[ \t]+|[一二三四五六七八九十]+[、.．][ \t]*|【)[^\n]+'
    r'|(?:当前起点|阶段设计|幕后限制)(?:[（(：:][^\n]*)?)[ \t]*$', re.M)
OUTLINE_END = "- 状态：预设已落实；细节待备章，未出稿。"
OUTLINE_STATES = (
    OUTLINE_END,                                    # 新开书起点态
    "- 状态：细节讨论敲定已落实，进入写文阶段。",       # 细节敲定态
    "- 状态：已出稿并归档",                           # 推进／归档态（可续写日期或底本说明）
    "- 状态：**已出稿并归档",                         # 同上，粗体标记写法
)
ROLE_SECTIONS = (
    "当前起点",
    "阶段设计",
    "基础与硬事实",
    "行动逻辑与剧情功能",
    "物件与生活接口",
    "关系接口",
    "边界",
)
CHAPTER_HEAD = re.compile(r"^第([1-9]\d*)章 (?:暂定标题：(.+)|(.+)（主人定稿标题）)$")
CHAPTER_FILE = paths.PACK_CARD_RE
BODY_FILE = paths.CHAPTER_FILENAME_RE
RESIDUALS = set(paths.PACK_MANAGED_RESIDUALS)


class BuildError(Exception):
    pass


def digest(data):
    return hashlib.sha256(data).hexdigest()


def relative_path(root, rel):
    if not isinstance(rel, str) or not rel or "\\" in rel or ":" in rel:
        raise BuildError(f"路径必须是工作区内的正斜杠相对路径：{rel}")
    p = Path(rel)
    if p.is_absolute() or PureWindowsPath(rel).drive or ".." in p.parts:
        raise BuildError(f"路径越界：{rel}")
    result = Path(root) / p
    if not result.resolve().is_relative_to(Path(root).resolve()):
        raise BuildError(f"路径越界：{rel}")
    return result


class Inputs:
    def __init__(self, root):
        self.root = Path(root)
        self.snapshot = {}
        self.cache = {}
        self.byte_lengths = {}
        self.inventories = {}

    def read(self, rel, optional=False):
        if rel in self.cache:
            return self.cache[rel]
        p = relative_path(self.root, rel)
        if not p.is_file():
            if optional and not p.exists():
                self.snapshot[rel] = None
                self.cache[rel] = None
                return None
            raise BuildError(f"缺少来源：{rel}")
        raw = p.read_bytes()
        text = raw.decode("utf-8-sig").replace('\r\n', '\n').replace('\r', '\n')
        if not text.strip():
            raise BuildError(f"来源为空：{rel}")
        self.snapshot[rel] = digest(raw)
        self.byte_lengths[rel] = len(raw)
        self.cache[rel] = text
        return text

    def inventory(self, rel):
        p = relative_path(self.root, rel)
        names = tuple(sorted(q.name for q in p.glob('*.txt') if q.is_file())) if p.is_dir() else ()
        self.inventories[rel] = names
        return names

    def unchanged(self):
        for rel, expected in self.snapshot.items():
            p = relative_path(self.root, rel)
            current = digest(p.read_bytes()) if p.is_file() else None
            if current != expected:
                raise BuildError(f"构建期间来源已变化，未继续写入：{rel}")
        for rel, expected in self.inventories.items():
            p = relative_path(self.root, rel)
            current = tuple(sorted(q.name for q in p.glob('*.txt') if q.is_file())) if p.is_dir() else ()
            if current != expected:
                raise BuildError(f"构建期间来源目录已变化：{rel}")


def pointer(rel, line, end=None):
    return f"{rel}:{line}" + (f"–{end}" if end and end != line else "")


def exact_reference(inputs, spec, allowed):
    if not isinstance(spec, dict):
        raise BuildError("引用必须是含 source、quote 的对象")
    rel, quote = spec.get('source'), spec.get('quote')
    relative_path(inputs.root, rel)
    if not allowed(rel):
        raise BuildError(f"不允许读取该引用来源：{rel}")
    if not isinstance(quote, str) or not quote.strip() or len(quote) > 2400:
        raise BuildError(f"引用必须提供非空、至多2400字的精确 quote：{rel}")
    text = inputs.read(rel)
    at = text.find(quote)
    if at < 0 or text.find(quote, at + 1) >= 0:
        raise BuildError(f"精确引文已过期或不唯一，请重新补读：{rel} / {quote[:35]}")
    a = text.count('\n', 0, at) + 1
    return pointer(rel, a, a + quote.count('\n')), quote, at


def references(value, label, maximum=12):
    if not isinstance(value, list) or len(value) > maximum or any(not isinstance(v, dict) for v in value):
        raise BuildError(f"{label} 须为至多{maximum}条引用对象")
    pairs = [(r.get('source'), r.get('quote')) for r in value]
    if any(pair in pairs[:i] for i, pair in enumerate(pairs)):
        raise BuildError(f"{label} 包含重复quote引用")
    return value


def parse_outline(text):
    lines = text.splitlines()
    starts = [(i, CHAPTER_HEAD.fullmatch(line)) for i, line in enumerate(lines)
              if CHAPTER_HEAD.fullmatch(line)]
    numbers = [int(m[1]) for _, m in starts]
    if not numbers or numbers != list(range(1, len(numbers) + 1)):
        raise BuildError("章纲须自第1章连续编号且无重复（计划章数不限）；拒用残缺章纲")
    rows = {}
    for index, (a, match) in enumerate(starts):
        b = starts[index + 1][0] if index + 1 < len(starts) else len(lines)
        ends = [i for i in range(a + 1, b) if lines[i].startswith('- 状态：')]
        valid_state = (len(ends) == 1 and (lines[ends[0]] in OUTLINE_STATES[:2]
                       or lines[ends[0]].startswith(OUTLINE_STATES[2:])))
        if not valid_state:
            shown = lines[ends[0]] if ends else '缺失'
            raise BuildError(
                f"第{match[1]}章须有且仅有一个合法状态行"
                f"（起点态／细节敲定态／已归档态），当前＝{shown}；不能将宏观批准当细节就绪")
        end = ends[0]
        cast = [(i + 1, lines[i][len('- 登场：'):]) for i in range(a, end) if lines[i].startswith('- 登场：')]
        if len(cast) != 1:
            raise BuildError(f"第{match[1]}章缺少或重复“- 登场：”")
        rows[int(match[1])] = {'title': match[2] or match[3], 'line': a + 1, 'end': end + 1,
                               'text': '\n'.join(lines[a:end + 1]), 'cast': cast[0]}
    return rows


def archived_bodies(inputs):
    bodies = {}
    for name in inputs.inventory(paths.DIR_CHAPTERS):
        parsed = paths.parse_chapter_filename(name)
        if not parsed:
            continue
        n, title = parsed
        if n < 1 or not title.strip() or title != title.strip():
            raise BuildError(f"正文归档文件名不规范：{name}")
        if n in bodies:
            raise BuildError(f"同一章存在多个正文归档：第{n}章")
        rel = paths.DIR_CHAPTERS + '/' + name
        inputs.read(rel)
        bodies[n] = rel
    return bodies


def input_mode(cfg):
    mode = cfg.get('input_mode', LEGACY_MODE)
    if mode not in (LEGACY_MODE, FULL_READ_MODE):
        raise BuildError(f"input_mode只允许 {LEGACY_MODE} 或 {FULL_READ_MODE}，当前＝{mode!r}")
    return mode


def load_config(inputs):
    raw = inputs.read(PREPARATION)
    config = json.loads(raw)
    if not isinstance(config, dict) or config.get('version') != 2 or config.get('scope') != SCOPE:
        raise BuildError("拒用旧准备缓存：必须为 version=2 且 scope=clean-workflow-v1")
    if 'role_fields' in config or 'samples' in config:
        raise BuildError("禁止全局共享角色阶段／取样缓存；只能按 chapters.<N> 配置")
    chapters = config.get('chapters')
    if not isinstance(chapters, dict):
        raise BuildError("准备清单chapters须为对象")
    for key, cfg in chapters.items():
        if not isinstance(key, str) or not re.fullmatch(r'[1-9]\d*', key) or not isinstance(cfg, dict):
            raise BuildError(f"非法准备章号或配置：{key}")
        mode = input_mode(cfg)
        if mode == FULL_READ_MODE:
            mixed = [name for name in LEGACY_SLICE_KEYS if name in cfg]
            if mixed:
                raise BuildError(f"第{key}章完整阅读模式不得同时保留切片配置：{'、'.join(mixed)}；两套口径不得混用")
            if 'reading_sources' not in cfg:
                raise BuildError(f"第{key}章完整阅读模式缺少 reading_sources；不得空清单充数")
        elif 'reading_sources' in cfg:
            raise BuildError(f"第{key}章 legacy 模式不得带 reading_sources；须显式改写 input_mode")
        for flag in ('details_approved', 'details_draft_confirmed', 'cast_confirmed', 'samples_confirmed',
                     'continuity_confirmed', 'settings_required', 'reading_confirmed'):
            if flag in cfg and type(cfg[flag]) is not bool:
                raise BuildError(f"第{key}章 {flag} 须为布尔值")
    return config


def role_catalog(inputs):
    catalog = {}
    for filename in inputs.inventory(paths.DIR_CHARACTERS):
        if filename.startswith('00'):
            continue
        name = re.split(r'[（(]', filename[:-4])[0]
        if name in catalog:
            raise BuildError(f"角色卡规范名重复：{name}")
        catalog[name] = paths.DIR_CHARACTERS + '/' + filename
    return catalog


def samples_for(inputs, cfg, issues):
    names = cfg.get('samples', [])
    if not isinstance(names, list) or any(not isinstance(n, str) for n in names):
        raise BuildError("samples须为文件名列表")
    if len(names) != 2 or len(set(names)) != 2:
        if names:
            raise BuildError("须先核验两片不同样本，不能注入不完整或重复样本")
        issues.append("未配置两片不同的文风取样；先选片核验，不自动套用配对建议")
        return '尚未准备样本。'
    hashes = cfg.get('sample_hashes', {})
    if not isinstance(hashes, dict):
        raise BuildError("sample_hashes须为样本文件名到SHA256的对象")
    out = []
    for name in names:
        if Path(name).name != name or '/' in name or '\\' in name or not name.endswith('.txt') or name.startswith('00'):
            raise BuildError(f"非法取样文件名：{name}")
        rel = SAMPLE_DIR + '/' + name
        text = inputs.read(rel)
        if name in hashes and hashes[name] != inputs.snapshot[rel]:
            raise BuildError(f"文风样本核验已过期：{rel}")
        if hashes.get(name) != inputs.snapshot[rel]:
            issues.append(f"样本未登记人工核验哈希：{name}")
        out.append(f"[{rel}:1–{len(text.splitlines())}]\n{text}")
    if cfg.get('samples_confirmed') is not True:
        issues.append("两片文风样本尚未人工确认（samples_confirmed 非 true）")
    return '\n\n'.join(out)


def role_slice(inputs, field, rel):
    loc, quote, at = exact_reference(inputs, field, lambda p: p == rel)
    text = inputs.cache[rel]
    headings = list(ROLE_HEADING.finditer(text))
    owner = next((m for i, m in enumerate(headings)
                  if m.end() <= at and at + len(quote) <= (headings[i + 1].start() if i + 1 < len(headings) else len(text))), None)
    title = re.sub(r'^(?:#{1,6}[ \t]+|[一二三四五六七八九十]+[、.．][ \t]*|【)', '', owner[0]).strip() if owner else ''
    section_name = re.split(r'[】（(：:]', title)[0].strip()
    if section_name not in ROLE_SECTIONS:
        raise BuildError(f"角色引文不在可用的公开段（{'／'.join(ROLE_SECTIONS)}），或触及幕后限制：{loc}")
    if field.get('section') != section_name:
        raise BuildError(f"角色切片须显式标注正确section：{loc}")
    return f"[{loc}] {quote}"


def effective_role_slices(inputs, fields, name, rel, issues):
    selected = references(fields, f'{name} role_fields', 6)
    effective = []
    for field in selected:
        rendered = role_slice(inputs, field, rel)
        kind = field.get('kind')
        if kind is not None and kind not in ('fact', 'appearance', 'mixed'):
            raise BuildError(f'角色{name} kind须为fact/appearance/mixed人工分类')
        include = field.get('include_appearance', False)
        if type(include) is not bool:
            raise BuildError(f'角色{name} include_appearance须为布尔值')
        if include and (not isinstance(field.get('purpose'), str) or not field['purpose'].strip()):
            raise BuildError(f'角色{name}显式选用外貌须填写非空purpose')
        if kind is None:
            issues.append(f'角色{name}切片尚未人工分类kind（fact/appearance/mixed）')
            continue
        if kind == 'fact' or include:
            effective.append(rendered)
    if not 1 <= len(effective) <= 6:
        issues.append(f'角色{name}过滤后须有1–6条有效阶段切片（未整卡注入）')
    return effective


def required_cast(row, catalog, cfg):
    evidence = {}
    line, declared = row['cast']
    for part in re.split(r'[；;。]', declared):
        if re.search(r'不登场|未登场|暂不|禁止|不出现', part):
            continue
        for name in catalog:
            aliases = [name]
            if any(alias in part for alias in aliases):
                evidence[name] = pointer(SOURCES['outline'], line)
    additions = cfg.get('cast', [])
    if not isinstance(additions, list) or any(not isinstance(name, str) for name in additions):
        raise BuildError("cast须为本章补充人物规范名列表")
    if len(set(additions)) != len(additions):
        raise BuildError("cast人物重复")
    for name in additions:
        if name not in catalog:
            raise BuildError(f"本章配置人物无角色卡：{name}")
        evidence[name] = f"{PREPARATION} / chapters.cast（本章显式补充）"
    return evidence


def cast_for(row, catalog, inputs, cfg, issues):
    evidence = required_cast(row, catalog, cfg)
    fields = cfg.get('role_fields', {})
    if not isinstance(fields, dict) or set(fields) - set(evidence):
        raise BuildError("role_fields只能包含本章登场行或cast配置涉及的具体人物")
    if not evidence:
        issues.append("尚未定位本章具体人物，须核对登场行并补本章cast")
    if cfg.get('cast_confirmed') is not True:
        issues.append("本章人物名单与阶段切片尚未确认（cast_confirmed 非 true）")
    out = ['登场／提及／背景区别以本章登场行及细节批准为准；以下不自动认定均在场。',
           '只注入逐章审核的公开切片，不共享成人阶段、不读入幕后限制或整卡秘密。']
    for name, evidence_pointer in evidence.items():
        rel = catalog[name]
        out.append(f'\n{name}｜涉及依据：{evidence_pointer}｜原卡：{rel}')
        out.extend(effective_role_slices(inputs, fields.get(name, []), name, rel, issues))
    return '\n'.join(out)


def role_card_secret_sections(text):
    headings = list(ROLE_HEADING.finditer(text))
    out = []
    for index, match in enumerate(headings):
        title = re.sub(r'^(?:#{1,6}[ \t]+|[一二三四五六七八九十]+[、.．][ \t]*|【)', '', match.group(0)).strip()
        name = re.split(r'[】（(：:]', title)[0].strip()
        if name in ROLE_SECTIONS or not SECRET_SECTION.search(name):
            continue
        start = text.count('\n', 0, match.start()) + 1
        stop = headings[index + 1].start() if index + 1 < len(headings) else len(text)
        out.append((name, start, text.count('\n', 0, stop) + 1))
    return out


def reading_declared(n, root, catalog, bodies, cfg):
    raw = cfg.get('reading_sources')
    if not isinstance(raw, list) or not raw:
        raise BuildError('完整阅读模式必须提供非空 reading_sources 列表；不得用切片缓存冒充完整清单')
    seen, out = set(), []
    for item in raw:
        if not isinstance(item, dict):
            raise BuildError('reading_sources 每项须为对象')
        category, source = item.get('category'), item.get('source')
        if category not in READING_CATEGORIES:
            raise BuildError(f'reading_sources 分类非法：{category!r}；只允许 {"／".join(READING_CATEGORIES)}')
        if not isinstance(source, str) or not source:
            raise BuildError('reading_sources 每项须提供工作区相对路径 source')
        relative_path(root, source)
        if source in seen:
            raise BuildError(f'reading_sources 重复来源：{source}')
        seen.add(source)
        purpose = item.get('purpose')
        if not isinstance(purpose, str) or not purpose.strip():
            raise BuildError(f'reading_sources 每项须填写非空 purpose：{source}')
        if len(purpose.strip()) > READING_MAX_PURPOSE:
            raise BuildError(f'reading_sources purpose 超过{READING_MAX_PURPOSE}字：{source}')
        sha = item.get('sha256')
        if not isinstance(sha, str) or not re.fullmatch(r'[0-9a-f]{64}', sha):
            raise BuildError(f'reading_sources 每项须绑定64位小写sha256：{source}')
        entry = {'category': category, 'source': source, 'sha256': sha, 'purpose': purpose.strip()}
        if category == 'rules':
            if source not in FULL_READ_RULES:
                raise BuildError(f'完整母规则只接受固定5件，不得以速查卡、摘要或替代件充数：{source}')
            if 'name' in item or 'chapter' in item:
                raise BuildError(f'规则条目不得带 name/chapter：{source}')
        elif category == 'roles':
            name = item.get('name')
            if not isinstance(name, str) or name not in catalog:
                raise BuildError(f'角色来源须给角色卡规范名且与角色卡目录一致：{source}')
            if catalog[name] != source:
                raise BuildError(f'角色来源与规范名不符：{name} 应为 {catalog[name]}')
            entry['name'] = name
        elif category == 'settings':
            if not setting_allowed(source):
                raise BuildError(f'设定来源只允许 {paths.DIR_WORLD}/ 目录下的 .md/.txt：{source}')
        elif category == 'continuity':
            k = item.get('chapter')
            if type(k) is not int or not 1 <= k < n or k not in bodies:
                raise BuildError(f'前情来源须是本章以前真实归档的章节：{k}')
            if bodies[k] != source:
                raise BuildError(f'前情来源与真实归档正文不符：第{k}章 应为 {bodies[k]}')
            entry['chapter'] = k
        else:
            name = source[len(SAMPLE_DIR) + 1:] if source.startswith(SAMPLE_DIR + '/') else ''
            if not name or Path(name).name != name or not name.endswith('.txt') or name.startswith('00'):
                raise BuildError(f'文风样本须为 {SAMPLE_DIR}/ 下的合法取样 txt：{source}')
        if 'lines' in item:
            span = item['lines']
            if category not in ('roles', 'settings'):
                raise BuildError(f'lines 只允许角色卡与设定用于排除未到揭示时点的段落：{source}')
            pairs = [span] if (isinstance(span, list) and len(span) == 2
                               and all(type(x) is int for x in span)) else span
            if (not isinstance(pairs, list) or not pairs
                    or any(not isinstance(p, list) or len(p) != 2
                           or any(type(x) is not int for x in p) or not 1 <= p[0] <= p[1]
                           for p in pairs)):
                raise BuildError(f'lines 须为[起,止]或[[起,止],…]正整数区间：{source}')
            boundary = item.get('boundary')
            if not isinstance(boundary, str) or not boundary.strip():
                raise BuildError(f'声明读取范围时须填写非空 boundary，说明其余段落为何不读：{source}')
            if len(boundary.strip()) > READING_MAX_PURPOSE:
                raise BuildError(f'boundary 超过{READING_MAX_PURPOSE}字：{source}')
            entry['ranges'] = [list(p) for p in pairs]
            entry['boundary'] = boundary.strip()
        elif 'boundary' in item:
            raise BuildError(f'未声明读取范围时不得填写 boundary：{source}')
        out.append(entry)
    return out


def full_read_plan(n, row, bodies, catalog, inputs, cfg, issues):
    declared = reading_declared(n, inputs.root, catalog, bodies, cfg)
    groups = {c: [x for x in declared if x['category'] == c] for c in READING_CATEGORIES}
    listed_rules = [x['source'] for x in groups['rules']]
    missing_rules = [r for r in FULL_READ_RULES if r not in listed_rules]
    if missing_rules:
        issues.append('完整母规则缺件：' + '、'.join(missing_rules))
    for item in groups['roles']:
        secret = role_card_secret_sections(inputs.read(item['source']))
        if secret and 'ranges' not in item:
            issues.append('角色卡含未登记段（%s），整卡阅读会越界：%s；须人工核定读取范围'
                          % ('、'.join(s[0] for s in secret), item['source']))
    cast = required_cast(row, catalog, cfg)
    if not cast:
        issues.append('尚未定位本章具体人物，须核对登场行并补本章cast')
    listed_roles = [x['name'] for x in groups['roles']]
    extra_roles = [name for name in listed_roles if name not in cast]
    if extra_roles:
        raise BuildError('完整阅读清单含本章人物清单以外的角色卡：' + '、'.join(extra_roles))
    missing_roles = [name for name in cast if name not in listed_roles]
    if missing_roles:
        issues.append('本章人物缺完整角色卡：' + '、'.join(missing_roles))
    if not groups['settings'] and cfg.get('settings_required') is not False:
        issues.append('完整阅读清单缺设定来源；若本章确实不需要须显式设 settings_required=false')
    if n > 1 and (n - 1) not in [x['chapter'] for x in groups['continuity']]:
        issues.append(f'完整阅读清单缺前一章第{n - 1}章的归档正文')
    if len(groups['samples']) != 2:
        issues.append('文风样本须恰好两片不同样本（当前%d片）' % len(groups['samples']))
    if cfg.get('reading_confirmed') is not True:
        issues.append('完整阅读清单与用途尚未人工核定（reading_confirmed 非 true）')
    cast_order = {name: i for i, name in enumerate(cast)}
    declared_order = {x['source']: i for i, x in enumerate(declared)}

    def sort_key(x):
        if x['category'] == 'rules':
            return (0, FULL_READ_RULES.index(x['source']))
        if x['category'] == 'roles':
            return (1, cast_order.get(x.get('name'), 99))
        if x['category'] == 'continuity':
            return (3, x['chapter'])
        return (2 if x['category'] == 'settings' else 4, declared_order[x['source']])

    plan = []
    for item in sorted(declared, key=sort_key):
        text = inputs.read(item['source'])
        total = len(text.splitlines())
        if 'ranges' in item:
            spans = sorted(item['ranges'])
            for index, (a, z) in enumerate(spans):
                if z > total:
                    raise BuildError(f'reading_sources 读取范围超过文件真实行数（{total}）：{item["source"]}')
                if index and a <= spans[index - 1][1]:
                    raise BuildError(f'reading_sources 读取范围重叠或未按升序给出：{item["source"]}')
            if item['category'] == 'roles':
                for name, start, end in role_card_secret_sections(text):
                    if any(not (end < a or start > z) for a, z in spans):
                        raise BuildError(f'读取范围仍覆盖未登记段「{name}」（第{start}–{end}行）：{item["source"]}')
            first, last = spans[0][0], spans[-1][1]
        else:
            spans, first, last = [[1, total]], 1, total
        entry = {'category': item['category'], 'source': item['source'],
                 'sha256': inputs.snapshot[item['source']], 'purpose': item['purpose'],
                 'first': first, 'lines': last, 'bytes': inputs.byte_lengths[item['source']],
                 'ranges': spans, 'bounded': 'ranges' in item}
        if 'boundary' in item:
            entry['boundary'] = item['boundary']
        if entry['sha256'] != item['sha256']:
            issues.append(f'完整阅读来源核验已过期，须回源重核并重绑哈希：{item["source"]}')
        if 'name' in item:
            entry['name'] = item['name']
        if 'chapter' in item:
            entry['chapter'] = item['chapter']
        plan.append(entry)
    return plan


def reading_span(item):
    if not item.get('bounded'):
        return f'全文件 1–{item["lines"]}行'
    spans = '、'.join(f'第{a}–{z}行' for a, z in item.get('ranges') or [[1, item['lines']]])
    return f'已核准范围 {spans}（其余不读：{item.get("boundary", "未登记段")}）'


def render_reading_plan(plan):
    lines, current = [], None
    for item in plan:
        if item['category'] != current:
            current = item['category']
            lines.append(f'\n【{READING_CATEGORY_TITLE[current]}】')
        label = item.get('name') or (f"第{item['chapter']:03d}章" if item.get('chapter') else '')
        lines.append(f"- {label + '｜' if label else ''}`{item['source']}`｜{reading_span(item)}"
                     f"／{item['bytes']}字节／sha256 {item['sha256'][:16]}…｜用途：{item['purpose']}")
    return '\n'.join(lines)


def render_chapter_full(n, row, bodies, catalog, inputs, config, stamp):
    cfg = config['chapters'].get(str(n), {})
    issues = []
    status_lines = [line for line in row['text'].splitlines() if line.startswith('- 状态：')]
    if status_lines != [OUTLINE_STATES[1]]:
        issues.append('章纲本章尚非精确细节敲定态；缓存批准不能代替章纲状态')
    if cfg.get('details_approved') is not True:
        issues.append('本章细节尚未批准（details_approved 非 true）；预设落实不等于出稿就绪')
    details = cfg.get('details', '')
    if not isinstance(details, str):
        raise BuildError('details须为本章经讨论的细节记录文本')
    if not details.strip():
        issues.append('缺少本章批准原文 details 全文')
    details_draft = draft_details_for(cfg, issues)
    inputs.read(SOURCES['outline'])
    if cfg.get('outline_sha256') != inputs.snapshot[SOURCES['outline']]:
        issues.append('本章准备尚未绑定当前新章纲SHA256；源件变化后须重新核验')
    plan = full_read_plan(n, row, bodies, catalog, inputs, cfg, issues)
    state = '待准备（仅讨论用，禁止出稿）' if issues else '出稿就绪（主人已令落地任务包＝已授权开写）'
    out = [f'【西幻 · 第{n:03d}章 任务卡】构建时间：{stamp}', f'暂定标题：{row["title"]}',
           f'状态：{state}',
           '投喂模式：full-read-v1（完整源件阅读清单）；本卡不代替源件，未读完清单不得动笔。',
           f'投喂：本卡＋本轮 {paths.PACK_Z_COMMON}＋本卡■ 完整阅读清单列出的全部真实源件（须实际完整读取）。',
           '讨论阶段只核对缺项，不写正文；主人令落地任务包即授权开新对话出稿，出稿会话不再索要授权。',
           '\n■ 准备门禁', *(f'- {s}' for s in issues)]
    if not issues:
        out.append('已核验细节批准、当前章纲、完整阅读清单来源与哈希、前一章覆盖；不代替正文审稿。')
    out += [f'\n■ 本章预设（仅来自 {SOURCES["outline"]}，不当已发生事实）',
            f'[{pointer(SOURCES["outline"], row["line"], row["end"])}]\n{row["text"]}',
            '\n■ 本章细节记录（批准原文·全文存档；出稿以出稿版为准）',
            f'来源：{PREPARATION} / chapters.{n}.details',
            details if details.strip() else '（缺少批准原文；禁止出稿。）',
            '\n■ 本章细节记录（出稿版）',
            f'来源：{PREPARATION} / chapters.{n}.details_draft',
            details_draft if details_draft.strip() else '出稿版细节尚待备料；不回退批准原文。',
            '\n' + READING_LIST_HEADING,
            f'{READING_NOTICE}：清单只说明该读什么、为什么读；是否真读过由出稿会话用原生read完成后'
            f'按 {paths.SCRIPT_READING_GATE} 记录回执——脚本不代读，回执也不证明理解。',
            '按下列路径逐件完整读取：未标注范围的件读整份文件，标注「已核准范围」的件只读该范围，'
            '不得只读首尾、不得以检索摘要或本卡代替源件。',
            render_reading_plan(plan),
            '\n■ 揭示边界',
            f'{READING_CONTINUITY_NOTE}：清单中的归档章节只作剧情与承接依据。',
            '本章透露边界＝Z包■ 固定揭示边界＋本章批准原文；不得把读到的未来计划、身份秘密或未批准设定写进正文。',
            '角色卡与设定是源件，但未在本章批准范围内的内容不得提前落地；不得跨章套人物阶段。',
            '清单含只提及或背景人物（如已亡故者）的卡时，不因此认定其在场、说话或复活；在场以本章登场行为准。',
            '\n■ 读取与出稿纪律',
            '先读后写：清单全部源件读完并留下本会话回执后，才按本卡与Z包动笔；不追加检索补料、不读库、不归档。',
            '文风与数值口径只依清单中的 `' + STYLE_CARD + '` 与完整母规则；批准细节若仍写“卡末内联文风卡”，'
            '以本清单为准，不改批准原文。',
            '交付严格执行Z包■ 出稿四步；贴全文／落盘前允许一次机械校对（禁词、台词内句号、超长段），不改剧情。']
    return '\n'.join(out) + '\n', issues, plan


def list_sections(root, rel):
    path = relative_path(root, rel)
    text = path.read_text(encoding='utf-8-sig').replace('\r\n', '\n').replace('\r', '\n')
    lines = text.split('\n')
    heads = []
    for i, ln in enumerate(lines, 1):
        s = ln.strip()
        if not s:
            continue
        m = re.match(r'^(#{1,6})\s+(.*)$', s)
        if m:
            heads.append((i, len(m.group(1)), m.group(2)))
            continue
        m = re.match(r'^([一二三四五六七八九十百]+)[、.．]\s*(\S.*)$', s)
        if m:
            heads.append((i, 97, m.group(2)))
            continue
        m = re.match(r'^【([^】]+)】\s*$', s)
        if m:
            heads.append((i, 96, m.group(1)))
            continue
        if re.match(r'^(?:当前起点|阶段设计|幕后限制)(?:[（(：:].*)?$', s):
            heads.append((i, 97, s))
            continue
        if re.match(r'^[^ \-–—|]{1,12}[：:]\s*$', s):
            heads.append((i, 99, s.rstrip('：:')))
            continue
        if re.match(r'^第\s*\d+\s*章', s):
            heads.append((i, 98, s[:40]))
    out = [f'=== {rel}　共 {len(lines)} 行 / {len(text)} 字符 ===']
    for idx, (ln, lvl, title) in enumerate(heads):
        end = heads[idx + 1][0] - 1 if idx + 1 < len(heads) else len(lines)
        chars = len('\n'.join(lines[ln - 1:end]))
        kind = {99: '标签', 98: '章条', 97: '段名', 96: '括题'}.get(lvl, 'H%d' % lvl)
        out.append(f'  {ln:>5}-{end:<5} {kind:4s} {chars:>6}字  {title[:46]}')
    if not heads:
        out.append('  （无标题结构，精确引文请自行定位）')
    return '\n'.join(out)


def setting_allowed(rel):
    return rel.startswith(paths.DIR_WORLD + '/') and rel.endswith(('.md', '.txt'))


def settings_for(inputs, cfg, issues):
    refs = references(cfg.get('settings', []), 'settings', 8)
    required = cfg.get('settings_required')
    if required is not None and type(required) is not bool:
        raise BuildError('settings_required 须为布尔值')
    out = ['只注入本章直接相关的设定切片（精确引文，非整份注入）；设定为权威层，切片须经备料核验且唯一可定位。']
    if not refs:
        if required is False:
            out.append('\n（本章显式声明不需要设定切片：settings_required=false。）')
            return '\n'.join(out)
        issues.append('本章尚未配置设定切片；若本章确实不需设定，须显式设 settings_required=false 豁免')
        out.append('\n（本章未配置设定切片。）')
        return '\n'.join(out)
    for ref in refs:
        if not isinstance(ref.get('name') or ref.get('source'), str):
            raise BuildError('settings项须含 name/source 字符串')
        loc, quote, _ = exact_reference(inputs, ref, setting_allowed)
        name = ref.get('name') or ref.get('source')
        out.append(f'\n{name}｜来源：{loc}\n{quote}')
    if required is not True:
        issues.append('设定切片尚未人工确认（settings_required 非 true）')
    return '\n'.join(out)


def continuity_for(n, bodies, inputs, cfg, issues):
    refs = references(cfg.get('continuity', []), 'continuity', 8)
    if n == 1:
        if refs:
            raise BuildError('第1章不接受第0章或旧稿前情缓存')
        return '新稿第1章，无第0章前情；不得从旧索引、废案或计划补造已发生事件。'
    out = [f'仅接受 {paths.DIR_CHAPTERS}/ 真实归档的前章短摘录；章纲／索引／台账不作为已发生前情。']
    if n - 1 in bodies:
        out.append(f'前一章精确定位：{bodies[n - 1]}')
    else:
        issues.append(f'前一章第{n - 1}章尚无真实归档正文，不能拿计划当前情')
    covered, total = set(), 0
    for ref in refs:
        k = ref.get('chapter')
        if type(k) is not int or not 1 <= k < n or k not in bodies:
            raise BuildError(f'前情引用须属于本章以前且真实归档的章节：{k}')
        loc, quote, _ = exact_reference(inputs, ref, lambda p: p == bodies[k])
        covered.add(k)
        total += len(quote)
        out.append(f'\n已核验来源摘录（第{k}章）[{loc}]\n{quote}')
    if total > 6500:
        raise BuildError('前情摘录超过6500字，请收窄至承接所需片段')
    if n - 1 not in covered:
        issues.append(f'缺少前一章第{n - 1}章的可靠承接摘录')
    if cfg.get('continuity_confirmed') is not True:
        issues.append('前情承接尚未确认（continuity_confirmed 非 true）')
    return '\n'.join(out)


def draft_details_for(cfg, issues):
    details = cfg.get('details', '')
    if not isinstance(details, str):
        raise BuildError('details须为本章经讨论的细节记录文本')
    if not details.strip():
        issues.append('缺少本章具体场景、人物阶段及透露边界的细节记录')
    draft = cfg.get('details_draft', '')
    if not isinstance(draft, str):
        raise BuildError('details_draft须为非空出稿版细节文本，不回退details原文')
    if not draft.strip():
        issues.append('缺少非空details_draft出稿版细节；不回退details原文')
    confirmed = cfg.get('details_draft_confirmed', False)
    if type(confirmed) is not bool:
        raise BuildError('details_draft_confirmed须为布尔值')
    if confirmed is not True:
        issues.append('出稿版细节尚未人工确认（details_draft_confirmed 非 true）')
    for key, value in (('details_draft_source_sha256', details), ('details_draft_sha256', draft)):
        if cfg.get(key) != digest(value.encode('utf-8')):
            issues.append(f'{key}缺失或确认已过期；原文/出稿版变更后须重新对照人工确认')
    return draft


DRAFT_STEPS = (
    '1. 只吃就绪任务卡＋Z包；任务卡声明 full-read-v1 时，还必须按■ 完整阅读清单用原生read完整读取列出的全部源件'
    '——材料就绪不等于本次已读。写法只依任务卡指定的唯一文风基准；贴全文／落盘前允许一次机械校对，'
    '仅限禁词、台词内句号、超长段，不改剧情、不另跑工具预检；然后在对话贴出最终正文全文。',
    f'2. 使用原生 write 落盘底稿一次至 {paths.DIR_DRAFTS}/；禁止 pwsh／重定向代写底稿。',
    f'3. 运行 {paths.SCRIPT_RUN_SCAN} 自查一次，使用新报告路径，只读前20行；失败如实报告，不伪造读数。',
    '4. 贴底稿路径与自查汇总即停，不据自查结果修文；不读库、不检索、不归档。'
    '逐行diff按需手动，不是出稿关卡。',
)
REVEAL_BOUNDARY = (
    f'排期唯一来源是 {SOURCES["outline"]}；旧正文、旧索引、旧台账和未来计划不冒充已发生前情。',
    '不得跨章套人物阶段；未选字段、幕后限制、身份秘密不得整卡注入；透露边界以本章批准为准。',
)


def render_z(inputs, config, stamp):
    refs = references(config.get('global_rules', []), 'global_rules', 8)
    if not refs:
        raise BuildError('global_rules全局禁则引文列表不可为空；须回源备料')
    out = [f'【西幻 · 通用规则包 Z】构建时间：{stamp}', '\n■ 全局禁则（章纲精确引文）']
    for ref in refs:
        loc, quote, _ = exact_reference(inputs, ref, lambda p: p == SOURCES['outline'])
        out.append(f'必要全局禁则 [{loc}]\n{quote}')
    out.extend(['\n■ 固定揭示边界', *REVEAL_BOUNDARY, '\n■ 出稿四步', *DRAFT_STEPS])
    return '\n'.join(out) + '\n'


def render_chapter(n, row, bodies, catalog, inputs, config, stamp):
    cfg = config['chapters'].get(str(n), {})
    issues = []
    status_lines = [line for line in row['text'].splitlines() if line.startswith('- 状态：')]
    if status_lines != [OUTLINE_STATES[1]]:
        issues.append('章纲本章尚非精确细节敲定态；缓存批准不能代替章纲状态')
    samples = samples_for(inputs, cfg, issues)
    style_card = inputs.read(STYLE_CARD)
    if cfg.get('details_approved') is not True:
        issues.append('本章细节尚未批准（details_approved 非 true）；预设落实不等于出稿就绪')
    details_draft = draft_details_for(cfg, issues)
    if cfg.get('outline_sha256') != inputs.snapshot[SOURCES['outline']]:
        issues.append('本章准备尚未绑定当前新章纲SHA256；源件变化后须重新核验')
    settings = settings_for(inputs, cfg, issues)
    cast = cast_for(row, catalog, inputs, cfg, issues)
    continuity = continuity_for(n, bodies, inputs, cfg, issues)
    state = '待准备（仅讨论用，禁止出稿）' if issues else '出稿就绪（主人已令落地任务包＝已授权开写）'
    out = [f'【西幻 · 第{n:03d}章 任务卡】构建时间：{stamp}', f'暂定标题：{row["title"]}',
           f'状态：{state}', f'投喂：本卡＋本轮 {paths.PACK_Z_COMMON}。讨论阶段只核对缺项，不写正文。',
           '主人令落地任务包即授权开新对话出稿，出稿会话不再索要授权；严格按Z包获批四步，缺输入则退回准备。',
           '\n■ 准备门禁', *(f'- {s}' for s in issues)]
    if not issues:
        out.append('已核验细节批准、当前章纲、逐章角色切片、两片样本和必要前情；不代替正文审稿。')
    out += [f'\n■ 本章预设（仅来自 {SOURCES["outline"]}，不当已发生事实）',
            f'[{pointer(SOURCES["outline"], row["line"], row["end"])}]\n{row["text"]}',
            '\n■ 本章细节记录（出稿版）', f'来源：{PREPARATION} / chapters.{n}.details_draft',
            details_draft if details_draft.strip() else '出稿版细节尚待备料；不回退批准原文。',
            '\n■ 相关设定切片', settings,
            '\n■ 本章人物阶段切片', cast,
            '\n■ ' + READING_CONTINUITY_NOTE,
            continuity,
            '\n■ 已定位的两片文风取样（仅取笔法，不移植剧情或人物状态）', samples,
            '\n■ 文风基准（唯一文体来源·必读）', style_card.rstrip()]
    return '\n'.join(out) + '\n', issues


def managed_path(rel):
    prefix = paths.DIR_PACKS + '/'
    return isinstance(rel, str) and (rel in RESIDUALS or
           (rel.startswith(prefix) and bool(CHAPTER_FILE.fullmatch(rel[len(prefix):]))))


def load_manifest(root):
    p = relative_path(root, MANIFEST)
    if not p.exists():
        return None, None
    raw = p.read_bytes()
    data = json.loads(raw)
    if not isinstance(data, dict) or data.get('version') not in (1, 2) or not isinstance(data.get('files'), dict):
        raise BuildError('manifest格式不符；不得重置来绕过手改保护')
    if data['version'] == 2 and data.get('scope') != SCOPE:
        raise BuildError('manifest新稿作用域不符')
    for rel, sha in data['files'].items():
        relative_path(root, rel)
        if not managed_path(rel) or not isinstance(sha, str) or not re.fullmatch(r'[0-9a-f]{64}', sha):
            raise BuildError(f'manifest条目非法：{rel}')
    return data, digest(raw)


def guard_outputs(root, manifest, products):
    tracked = manifest['files'] if manifest else {}
    for rel, sha in tracked.items():
        p = relative_path(root, rel)
        if not p.is_file() or digest(p.read_bytes()) != sha:
            raise BuildError(f'检测到手动修改或移除，停止全部写入：{rel}；须回源人工合并，不自动接纳新哈希')
    for rel in products:
        if not managed_path(rel):
            raise BuildError(f'拒绝写入非构建产物：{rel}')
        p = relative_path(root, rel)
        if p.exists() and rel not in tracked:
            raise BuildError(f'存在未纳管同名文件，停止：{rel}')


def atomic_replace(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp = tempfile.mkstemp(prefix='.packs-', suffix='.tmp', dir=path.parent)
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


def json_bytes(data):
    return (json.dumps(data, ensure_ascii=False, indent=2) + '\n').encode('utf-8')


def initialize_manifest(root, check=False):
    root = Path(root)
    manifest, _ = load_manifest(root)
    if manifest is not None:
        raise BuildError('manifest已存在，不允许重新初始化覆盖保护基线')
    packs_dir = root / paths.DIR_PACKS
    existing = list(packs_dir.glob('*.txt')) if packs_dir.is_dir() else []
    if (any(managed_path(p.relative_to(root).as_posix()) for p in existing)
            or (root / paths.STATE_PACKS_REPORT).exists()):
        raise BuildError('首次初始化仅限无产物的新目录；旧产物须显式合法迁移，不能重置保护')
    if not check:
        atomic_replace(relative_path(root, MANIFEST), json_bytes({'version': 2, 'scope': SCOPE, 'files': {}}))
    print('检查通过；未写文件。' if check else '已建立空的新稿manifest保护基线。')
    return 0


def main_drafts(root, chapter):
    root = Path(root)
    drafts_dir = root / paths.DIR_DRAFTS
    if not drafts_dir.is_dir():
        return []
    out = []
    for path in drafts_dir.glob('*.txt'):
        if paths.extract_draft_chapter(path.name) == chapter:
            out.append(path.name)
    return sorted(out)


def inspect_ready(root, chapter):
    root = Path(root)
    manifest, _ = load_manifest(root)
    if manifest is None or manifest['version'] != 2:
        raise BuildError('缺少现行 manifest；先回任务包会话构建')
    guard_outputs(root, manifest, {})
    inputs = Inputs(root)
    docs = {key: inputs.read(rel) for key, rel in SOURCES.items()}
    config = load_config(inputs)
    rows = parse_outline(docs['outline'])
    bodies = archived_bodies(inputs)
    if chapter in bodies:
        raise BuildError(f'第{chapter}章已真实归档，历史就绪卡不得再次出稿')
    drafts = main_drafts(root, chapter)
    if drafts:
        raise BuildError(f"本章已有主底稿（{'、'.join(drafts)}）；需主人点名重出并先把旧稿移入 {paths.DIR_DRAFTS_WIP}/，不自动覆盖")
    if chapter not in rows:
        raise BuildError(f'章纲无第{chapter}章；超出当前构建施工范围')
    catalog = role_catalog(inputs)
    cfg = config['chapters'].get(str(chapter), {})
    mode = input_mode(cfg)
    if mode == FULL_READ_MODE:
        text, issues, plan = render_chapter_full(chapter, rows[chapter], bodies, catalog, inputs,
                                                 config, manifest.get('built_at', ''))
    else:
        text, issues = render_chapter(chapter, rows[chapter], bodies, catalog, inputs,
                                      config, manifest.get('built_at', ''))
        plan = []
    if issues:
        raise BuildError('出稿准备未通过：' + '；'.join(issues))
    z_text = render_z(inputs, config, manifest.get('built_at', ''))
    z_rel = paths.PACK_Z_COMMON
    if z_rel not in manifest['files'] or relative_path(root, z_rel).read_bytes() != z_text.encode('utf-8'):
        raise BuildError('Z包不等于当前源件渲染；不得沿用旧包或手改包')
    for source, expected in inputs.snapshot.items():
        if manifest.get('sources', {}).get(source) != expected:
            raise BuildError(f'任务包来源已变化或未绑定：{source}；回任务包会话重建')
    rel = paths.pack_card_rel(chapter)
    if rel not in manifest['files'] or relative_path(root, rel).read_bytes() != text.encode('utf-8'):
        raise BuildError('任务卡不等于当前源件渲染；不得沿用旧卡或手改卡')
    inputs.unchanged()
    return {'chapter': chapter, 'ready': True, 'sources': inputs.snapshot,
            'input_mode': mode, 'reading_plan': plan}


def build(root, chapters=None, check=False, require_ready=False):
    root = Path(root)
    manifest, original_manifest_hash = load_manifest(root)
    if manifest is not None and manifest['version'] != 2:
        raise BuildError('旧版manifest不受支持；请在独立空白项目初始化，不覆盖旧保护基线')
    inputs = Inputs(root)
    docs = {key: inputs.read(rel) for key, rel in SOURCES.items()}
    config = load_config(inputs)
    rows = parse_outline(docs['outline'])
    bodies = archived_bodies(inputs)
    selected = sorted(set(chapters)) if chapters else sorted(set(rows) - set(bodies))
    if not selected:
        raise BuildError('没有待准备的现行章节')
    for n in selected:
        if n not in rows:
            raise BuildError(f'唯一新章纲无第{n}章，不能猜测章次')
        if n in bodies:
            raise BuildError(f'第{n}章已真实归档，历史卡不重建')
    catalog = role_catalog(inputs)
    stamp = datetime.now().astimezone().isoformat(timespec='seconds')
    products, statuses, modes = {}, {}, {}
    for n in selected:
        cfg = config['chapters'].get(str(n), {})
        modes[n] = input_mode(cfg)
        if modes[n] == FULL_READ_MODE:
            text, issues, _ = render_chapter_full(n, rows[n], bodies, catalog, inputs, config, stamp)
        else:
            text, issues = render_chapter(n, rows[n], bodies, catalog, inputs, config, stamp)
        products[paths.pack_card_rel(n)] = text.encode('utf-8')
        statuses[n] = issues
    products[paths.PACK_Z_COMMON] = render_z(inputs, config, stamp).encode('utf-8')
    report = [f'构建时间：{stamp}', f'唯一排期：{SOURCES["outline"]}',
              '本轮产物（未列出旧卡不受本轮状态背书）：']
    for n, issues in statuses.items():
        report.append(f'第{n:03d}章：' + ('待准备／仅讨论用' if issues else '出稿就绪')
                      + f'［{modes[n]}］')
        report.extend(f'  - {s}' for s in issues)
    report.append(f'真实归档：{len(bodies)}章；' + ('、'.join(map(str, sorted(bodies))) or '空库，0章'))
    report.append('本轮未构建现行章：' + ('、'.join(map(str, sorted(set(rows) - set(bodies) - set(selected)))) or '无'))
    usage = [f'【{paths.DIR_PACKS} · 说明与用法】', *report,
             '\n默认全量生成新纲未归档章的待准备卡；第1章允许无第0章前情，后章必须有真实n-1正文及精确摘录。',
             f'只读核验：python -B -X utf8 {paths.SCRIPT_BUILD_PACKS} --check',
             f'生成所有规划章：python -B -X utf8 {paths.SCRIPT_BUILD_PACKS}',
             f'单章核验：python -B -X utf8 {paths.SCRIPT_BUILD_PACKS} --chapter 1 --check',
             '出稿准备验收：同上加 --require-ready；有任一缺项退出码2且不写任何产物。',
             f'准备清单：{PREPARATION}；version=2，scope={SCOPE}，只准逐章配置。',
             f'材料就绪不等于本次已读：出稿会话须先按清单用原生read完整读取，再由 {paths.SCRIPT_READING_GATE} 记本会话回执。',
             f'文风基准：唯一文体来源＝`{STYLE_CARD}`；legacy 章内联于卡末，full-read-v1 章列在完整母规则5件内。',
             'manifest保留源hash、输出hash；手改或缺失即停止，没有force/reset；--check/--dry-run从不写入。']
    products[paths.PACK_USAGE] = ('\n'.join(usage) + '\n').encode('utf-8')
    products[paths.STATE_PACKS_REPORT] = ('\n'.join(report) + '\n').encode('utf-8')
    guard_outputs(root, manifest, products)
    inputs.unchanged()
    print('\n'.join(report))
    if require_ready and any(statuses.values()):
        raise BuildError('出稿门禁未通过；未写入任何产物')
    if check:
        print(f'只读检查结束，拟更新{len(products)}个产物；未写入文件。')
        return 0
    if manifest is None:
        raise BuildError('缺少manifest，未写入；空产物目录才可 --init-manifest，旧稿须合法迁移')
    inputs.unchanged()
    _, latest_hash = load_manifest(root)
    if latest_hash != original_manifest_hash:
        raise BuildError('manifest在构建期间已变化，停止写入')
    guard_outputs(root, manifest, products)
    for rel, content in products.items():
        inputs.unchanged()
        p = relative_path(root, rel)
        if rel in manifest['files'] and (not p.is_file() or digest(p.read_bytes()) != manifest['files'][rel]):
            raise BuildError(f'写入前发现手动修改，停止：{rel}')
        if rel not in manifest['files'] and p.exists():
            raise BuildError(f'写入前出现同名未纳管文件，停止：{rel}')
        atomic_replace(p, content)
    inputs.unchanged()
    if load_manifest(root)[1] != original_manifest_hash:
        raise BuildError('写入期间manifest发生并发变化，停止提交；须人工核对已替换产物')
    manifest['files'].update({rel: digest(content) for rel, content in products.items()})
    manifest['built_at'] = stamp
    manifest['sources'] = inputs.snapshot
    manifest['chapters'] = {str(n): {'ready': not issues, 'pending': issues, 'input_mode': modes[n]}
                            for n, issues in statuses.items()}
    atomic_replace(relative_path(root, MANIFEST), json_bytes(manifest))
    print(f'已更新{len(products)}个产物及manifest；未修改创作源、正文或废案。')
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--chapter', type=int, action='append', help='只构建指定现行章，可重复指定')
    parser.add_argument('--check', '--dry-run', dest='check', action='store_true', help='只检查，不写文件')
    parser.add_argument('--require-ready', action='store_true', help='任一出稿准备项未满足即失败且不写')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--init-manifest', action='store_true', help='只为无产物的新目录建立空保护基线')
    parser.add_argument('--sections', metavar='路径', help='只列该源件的可切段落目录（填精确引文前先跑这个，省得整读上万字文件）')
    args = parser.parse_args(argv)
    try:
        if args.sections:
            print(list_sections(ROOT, args.sections))
            return 0
        if args.init_manifest:
            if args.chapter or args.require_ready:
                raise BuildError('初始化／迁移须单独使用，可配合--check')
            return initialize_manifest(ROOT, args.check)
        return build(ROOT, args.chapter, args.check, args.require_ready)
    except (BuildError, OSError, UnicodeError, ValueError, TypeError, KeyError, zipfile.BadZipFile) as exc:
        print(f'构建停止：{exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass
    raise SystemExit(main())
