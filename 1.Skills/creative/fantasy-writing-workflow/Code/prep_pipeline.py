# -*- coding: utf-8 -*-
"""西幻备料一次式模板（version=2 真实 schema）。

只用于任务包会话，不自动宣称人工已读。调用 verify_and_inject(N, cfg)
前须已回读章纲、角色、设定、前情和两片样本，并明确确认相关布尔字段。
details保留批准原文；details_draft须非空，人工对照后显式确认details_draft_confirmed，
并分别填写details_draft_source_sha256（原文UTF-8）和details_draft_sha256（出稿版UTF-8）；
不自动生成出稿版、计算确认哈希或替人确认。role_fields每条kind人工分类fact/appearance/mixed，
外貌/混合仅include_appearance=true且purpose非空才注入；过滤前仍验证全部引用。
默认 check_only=True：内存预检不改缓存、不写任务包。
显式 check_only=False：预检全部通过才原子写缓存，正式构建一次、体检一次。
不重置manifest、不自动重试、不替主人批准细节、不覆盖已有底稿。
"""
import contextlib
import copy
import hashlib
import importlib.util
import io
import json
import sys
from datetime import datetime
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import paths  # noqa: E402

WORKSPACE = paths.ROOT


def module_from(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def validate_preparation(chapter, prep_data, root=WORKSPACE):
    """纯预检；返回候选完整配置、原缓存哈希；失败不污染现行缓存。"""
    if type(chapter) is not int or chapter < 1 or not isinstance(prep_data, dict):
        raise ValueError('章号须为正整数，prep_data须为对象')
    root = Path(root)
    b = module_from(root / paths.SCRIPT_BUILD_PACKS, 'xihuan_prep_builder')
    inputs = b.Inputs(root)
    docs = {key: inputs.read(rel) for key, rel in b.SOURCES.items()}
    config = b.load_config(inputs)
    original_hash = inputs.snapshot[b.PREPARATION]
    config = copy.deepcopy(config)
    config['chapters'][str(chapter)] = copy.deepcopy(prep_data)

    class Candidate:
        def read(self, rel):
            return json.dumps(config, ensure_ascii=False)

    b.load_config(Candidate())
    rows = b.parse_outline(docs['outline'])
    bodies = b.archived_bodies(inputs)
    if chapter in bodies:
        raise ValueError('已归档章禁止重新备料')
    drafts_dir = root / paths.DIR_DRAFTS
    if drafts_dir.is_dir():
        for draft in drafts_dir.glob('*.txt'):
            if paths.extract_draft_chapter(draft.name) == chapter:
                raise ValueError('本章已有主底稿，仅报告差异，不自动重建或重出')
    catalog = b.role_catalog(inputs)
    mode = b.input_mode(config['chapters'].get(str(chapter), {}))
    if mode == b.FULL_READ_MODE:
        _, issues, _ = b.render_chapter_full(chapter, rows[chapter], bodies, catalog, inputs,
                                             config, datetime.now().astimezone().isoformat(timespec='seconds'))
    else:
        _, issues = b.render_chapter(chapter, rows[chapter], bodies, catalog, inputs,
                                     config, datetime.now().astimezone().isoformat(timespec='seconds'))
    if issues:
        raise ValueError('备料预检未通过：' + '；'.join(issues))
    b.render_z(inputs, config, '')
    manifest, _ = b.load_manifest(root)
    if manifest is None or manifest['version'] != 2:
        raise ValueError('缺少现行manifest；不能由模板自动初始化、迁移或重置')
    products = {rel: b'' for rel in b.RESIDUALS}
    products[paths.pack_card_rel(chapter)] = b''
    b.guard_outputs(root, manifest, products)

    original_load = b.load_config

    def candidate_load(candidate_inputs):
        original_load(candidate_inputs)
        return copy.deepcopy(config)

    b.load_config = candidate_load
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            b.build(root, [chapter], check=True, require_ready=True)
    finally:
        b.load_config = original_load
    inputs.unchanged()
    return b, config, original_hash


def verify_and_inject(chapter, prep_data, *, check_only=True, root=WORKSPACE):
    b, config, original_hash = validate_preparation(chapter, prep_data, root)
    root = Path(root)
    if check_only:
        print(f'[只读预检] 第{chapter}章候选配置通过；未改缓存、未写任务包；不代替人工阅读确认。')
        return 0
    cache = root / b.PREPARATION
    if hashlib.sha256(cache.read_bytes()).hexdigest() != original_hash:
        raise ValueError('预检期间准备缓存已变，停止写入')
    folder = root / paths.DIR_HISTORY_PREP_BACKUPS
    folder.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    backup = folder / f'{stamp}-chapter-{chapter:03d}.json'
    with backup.open('xb') as stream:
        stream.write(cache.read_bytes())
    b.atomic_replace(cache, b.json_bytes(config))
    b.build(root, [chapter], require_ready=True)
    health = module_from(root / paths.SCRIPT_HEALTH_CHECK, 'xihuan_prep_health')
    errs, warns, _ = health.check_pack(chapter)
    for warning in warns:
        print('[WARN] ' + warning)
    if errs:
        raise ValueError('体检阻断：' + '；'.join(errs) + '；保留合法缓存与产物，报告后人工核对，不自动重试')
    print(f'[完成] 第{chapter}章构建和体检通过；缓存改前备份={backup.relative_to(root).as_posix()}')
    return 0


if __name__ == '__main__':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
    print('这是供任务包会话调用的模板；直接运行不改文件。默认verify_and_inject为只读预检。')
