# -*- coding: utf-8 -*-
"""纯净工作流全链路回归：仅用合成夹具，所有写入隔离在 TemporaryDirectory 内。

运行：python -X utf8 -B -m unittest discover -s Tests -v
覆盖全部 14 项原有门禁回归 + 3 项 init_book.py 一键开书端到端测试（含空格路径测试）。
"""
import contextlib
import copy
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "Code"))
import paths  # noqa: E402

CODE_SCRIPTS = list(paths.ALL_CODE_SCRIPTS)


def load(root, rel, name):
    code_dir = str(Path(root) / paths.DIR_CODE)
    # 确保被加载脚本解析到临时工作区里的 paths.py，而不是 Skill 本体的 paths.py
    old_path = list(sys.path)
    old_mods = {k: sys.modules.pop(k) for k in list(sys.modules) if k in ("paths", "glossary", "prose_metrics", "health_check")}
    try:
        sys.path.insert(0, code_dir)
        spec = importlib.util.spec_from_file_location(name, Path(root) / rel)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    finally:
        sys.path[:] = old_path
        for k in ("paths", "glossary", "prose_metrics", "health_check"):
            sys.modules.pop(k, None)
        sys.modules.update(old_mods)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class CleanWorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='clean-workflow-test-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for rel in CODE_SCRIPTS:
            dest = self.root / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / rel, dest)
        for rel in paths.WORKSPACE_DIRS:
            (self.root / rel).mkdir(parents=True, exist_ok=True)
        self.b = load(self.root, paths.SCRIPT_BUILD_PACKS, 'test_builder')
        self.quote = '全局禁则：未批准的设定与未来计划不得写成已发生事实。'
        self.outline = self.quote + '\n\n第1章 暂定标题：合成测试\n- 登场：测试甲\n' + self.b.OUTLINE_STATES[1] + '\n'
        self.put(self.b.SOURCES['outline'], self.outline)
        self.put(f'{paths.DIR_CHARACTERS}/测试甲.txt', '# 测试甲\n## 基础与硬事实\n测试甲保管测试物件。\n')
        self.put(f'{paths.DIR_WORLD}/synthetic.txt', '测试物件是仅在临时目录存在的合成数据。\n')
        # 直接复制本 Skill 实际交付的 5 件母规则（兼容 Stage 2 并发阶段若尚未落盘则报错提示）
        for rel in self.b.FULL_READ_RULES:
            dest = self.root / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / rel, dest)
        for name in ('sample-alpha.txt', 'sample-beta.txt'):
            self.put(self.b.SAMPLE_DIR + '/' + name, '仅为测试的笔法样本。\n')
        details = '合成批准记录。'
        entries = []

        def entry(cat, rel, **extra):
            entries.append(dict(category=cat, source=rel, sha256=sha(self.root / rel), purpose='合成测试用途', **extra))

        for rel in self.b.FULL_READ_RULES:
            entry('rules', rel)
        entry('roles', f'{paths.DIR_CHARACTERS}/测试甲.txt', name='测试甲')
        entry('settings', f'{paths.DIR_WORLD}/synthetic.txt')
        for name in ('sample-alpha.txt', 'sample-beta.txt'):
            entry('samples', self.b.SAMPLE_DIR + '/' + name)
        self.cfg = dict(input_mode='full-read-v1', details_approved=True, details=details,
                        details_draft=details, details_draft_confirmed=True,
                        details_draft_source_sha256=self.b.digest(details.encode()),
                        details_draft_sha256=self.b.digest(details.encode()),
                        outline_sha256=sha(self.root / self.b.SOURCES['outline']),
                        reading_confirmed=True, settings_required=True, reading_sources=entries)
        self.config = dict(version=2, scope=self.b.SCOPE, chapters={'1': self.cfg},
                           global_rules=[dict(source=self.b.SOURCES['outline'], quote=self.quote)])
        self.save()
        self.quiet(self.b.initialize_manifest, self.root)
        self.build()

    def put(self, rel, text):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8', newline='\n')
        return path

    def quiet(self, func, *args, **kwargs):
        with contextlib.redirect_stdout(io.StringIO()):
            return func(*args, **kwargs)

    def save(self):
        self.put(self.b.PREPARATION, json.dumps(self.config, ensure_ascii=False))

    def build(self):
        return self.quiet(self.b.build, self.root, [1], require_ready=True)

    def snapshot(self):
        return {p.relative_to(self.root).as_posix(): p.read_bytes() for p in self.root.rglob('*') if p.is_file()}

    def command(self, rel, *args):
        result = subprocess.run([sys.executable, '-X', 'utf8', '-B', str(self.root / rel), *args],
                                cwd=str(self.root), capture_output=True, text=True, encoding='utf-8')
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        return result

    def test_full_read_ready_health_and_entry(self):
        self.assertTrue(self.b.inspect_ready(self.root, 1)['ready'])
        self.command(paths.SCRIPT_HEALTH_CHECK, '--chapter', '1')
        self.command(paths.SCRIPT_DRAFT_ENTRY, 'inspect', '--chapter', '1')
        self.command(paths.SCRIPT_DRAFT_ENTRY, 'build', '--chapter', '1', '--handoff-id', 'synthetic')

    def test_legacy_slices_still_ready(self):
        cfg = copy.deepcopy(self.cfg)
        cfg.pop('reading_sources')
        cfg.pop('reading_confirmed')
        cfg['input_mode'] = 'legacy'
        cfg['cast_confirmed'] = True
        cfg['role_fields'] = {'测试甲': [dict(source=f'{paths.DIR_CHARACTERS}/测试甲.txt',
                                             quote='测试甲保管测试物件。', section='基础与硬事实', kind='fact')]}
        cfg['settings'] = [dict(source=f'{paths.DIR_WORLD}/synthetic.txt',
                                quote='测试物件是仅在临时目录存在的合成数据。')]
        cfg['samples'] = ['sample-alpha.txt', 'sample-beta.txt']
        cfg['sample_hashes'] = {name: sha(self.root / self.b.SAMPLE_DIR / name) for name in cfg['samples']}
        cfg['samples_confirmed'] = True
        self.config['chapters']['1'] = cfg
        self.save()
        self.build()
        self.assertTrue(self.b.inspect_ready(self.root, 1)['ready'])
        self.command(paths.SCRIPT_HEALTH_CHECK, '--chapter', '1')

    def test_variable_outline_length_and_gap_rejection(self):
        for count in (1, 3, 31):
            text = '\n'.join('第%d章 暂定标题：测试\n- 登场：无\n%s' % (n, self.b.OUTLINE_END) for n in range(1, count + 1))
            self.assertEqual(count, len(self.b.parse_outline(text)))
        with self.assertRaises(self.b.BuildError):
            self.b.parse_outline(self.outline.replace('第1章', '第2章'))

    def test_unapproved_config_blocked_without_writes(self):
        self.cfg['details_approved'] = False
        self.save()
        before = self.snapshot()
        with self.assertRaises(self.b.BuildError):
            self.build()
        self.assertEqual(before, self.snapshot())

    def test_tampered_card_blocked_without_writes(self):
        self.put(paths.pack_card_rel(1), '非受管修改')
        before = self.snapshot()
        with self.assertRaises(self.b.BuildError):
            self.build()
        self.assertEqual(before, self.snapshot())

    def test_changed_source_blocks_inspection(self):
        self.put(f'{paths.DIR_WORLD}/synthetic.txt', '来源变化。')
        with self.assertRaises(self.b.BuildError):
            self.b.inspect_ready(self.root, 1)

    def test_existing_draft_blocks_duplicate_output(self):
        self.put(f'{paths.DIR_DRAFTS}/chapter-001-draft-synthetic-test.txt', '第1章 合成测试\n合成测试段落。')
        with self.assertRaises(self.b.BuildError):
            self.b.inspect_ready(self.root, 1)

    def test_paths_cannot_escape(self):
        for rel in ('../outside.txt', 'C:/outside.txt', '/outside.txt'):
            with self.assertRaises(self.b.BuildError):
                self.b.relative_path(self.root, rel)

    def test_secret_role_section_requires_boundary(self):
        path = self.put(f'{paths.DIR_CHARACTERS}/测试甲.txt', '# 测试甲\n## 基础与硬事实\n测试数据。\n## 幕后限制\n不可注入。\n')
        self.cfg['reading_sources'][5]['sha256'] = sha(path)
        self.save()
        with self.assertRaises(self.b.BuildError):
            self.build()

    def test_reading_receipt_confirmation_and_coverage(self):
        gate = load(self.root, paths.SCRIPT_READING_GATE, 'test_gate')
        sid = os.environ.get('DSH_SESSION_ID') or 'synthetic-test'
        receipt = gate.start(self.root, 1, sid)
        self.assertTrue(gate.verify(self.root, receipt, sid))
        plan = self.b.inspect_ready(self.root, 1)['reading_plan']
        entries = [dict(source=i['source'], start_line=1, end_line=i['lines']) for i in plan]
        with self.assertRaises(ValueError):
            gate.record_batch(self.root, receipt, sid, entries)
        gate.record_batch(self.root, receipt, sid, entries, True)
        self.assertEqual([], gate.verify(self.root, receipt, sid))
        with self.assertRaises(ValueError):
            gate.verify(self.root, receipt, 'other-session')

    def test_preparation_default_is_read_only(self):
        prep = load(self.root, paths.SCRIPT_PREP_PIPELINE, 'test_prep')
        before = self.snapshot()
        self.quiet(prep.verify_and_inject, 1, self.cfg, root=self.root)
        self.assertEqual(before, self.snapshot())

    def test_scan_reports_metrics_and_never_overwrites(self):
        scan = load(self.root, paths.SCRIPT_RUN_SCAN, 'test_scan')
        out, _ = scan.scan_text('第1章 测试\n门开了。风停了。\n前——中——后\n' + '木' * 151, '合成')
        self.assertIn('破折号=2', '\n'.join(out))
        self.assertIn('超150字段=1', '\n'.join(out))
        self.assertIn('叙述段多句率=', '\n'.join(out))
        with patch.object(scan, 'CAPS', {}):
            with self.assertRaises(ValueError):
                scan.scan_text('第1章 测试\n正文。', '合成')
        src = self.put(f'{paths.DIR_OUTPUTS}/input.txt', '第1章 测试\n测试正文。')
        dest = self.put(f'{paths.DIR_OUTPUTS}/output.txt', '禁止覆盖')
        with patch.object(sys, 'argv', ['run_scan.py', str(src), str(dest), '合成']):
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(2, scan.main())
        self.assertEqual('禁止覆盖', dest.read_text(encoding='utf-8'))

    def test_memory_refresh_and_readonly_check(self):
        self.put(paths.MEMORY_MAIN, '# 合成记忆\n尚无事实。')
        self.command(paths.SCRIPT_VERIFY_MEMORY, '--refresh')
        before = self.snapshot()
        self.command(paths.SCRIPT_VERIFY_MEMORY, '--check')
        self.assertEqual(before, self.snapshot())

    def test_archive_complete_verify_roundtrip(self):
        final = self.put(f'{paths.DIR_OUTPUTS}/submission-src.txt', '第1章 合成测试\n这是仅在临时目录存在的测试正文。\n')
        self.put(paths.MEMORY_MAIN, '# 合成记忆\n')
        self.command(paths.SCRIPT_ARCHIVE_CHAPTER, '--chapter', '1', '--final', str(final), '--title', '合成测试',
                     '--user-record', '仅合成测试授权', '--confirm-final', '--no-draft')
        receipt = next((self.root / paths.DIR_HISTORY_RECEIPTS).glob('*.json'))
        rec = json.loads(receipt.read_text(encoding='utf-8'))
        self.assertEqual('机械归档完成，语义同步待核对', rec['status'])
        self.put(f'{paths.DIR_HISTORY}/test-outline-ch1.txt', self.outline)
        self.put(self.b.SOURCES['outline'],
                 self.quote + f'\n第1章 合成测试（主人定稿标题）\n- 登场：测试甲\n- 档案：`{paths.DIR_HISTORY}/test-outline-ch1.txt`\n- 状态：已出稿并归档\n')
        self.config['chapters'] = {}
        self.save()
        for item in rec['sync_spec'].values():
            for rel in item['required']:
                if not (self.root / rel).exists():
                    self.put(rel, '# 合成同步件\n')
        self.command(paths.SCRIPT_VERIFY_MEMORY, '--refresh')
        evidence = '这是仅在临时目录存在的测试正文。'
        for name, item in rec['sync'].items():
            item.update(status='已更新', note='合成测试核验', basis_final_sha256=rec['final_sha256'],
                        files={rel: sha(self.root / rel) for rel in rec['sync_spec'][name]['required']},
                        final_evidence=[evidence])
        receipt.write_text(json.dumps(rec, ensure_ascii=False), encoding='utf-8')
        self.command(paths.SCRIPT_ARCHIVE_CHAPTER, '--complete', str(receipt))
        before = self.snapshot()
        self.command(paths.SCRIPT_ARCHIVE_CHAPTER, '--verify', str(receipt))
        self.assertEqual(before, self.snapshot())
        rec = json.loads(receipt.read_text(encoding='utf-8'))
        self.assertEqual('归档同步已核验', rec['status'])


class InitBookTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='init-book-test-')
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)

    def _run(self, cwd, script_path, *args):
        return subprocess.run(
            [sys.executable, '-X', 'utf8', '-B', str(script_path), *args],
            cwd=str(cwd), capture_output=True, text=True, encoding='utf-8',
        )

    def test_init_book_creates_ready_workspace_with_spaces_and_checks_pass(self):
        target = self.base / 'My Fantasy Book'
        res = self._run(ROOT, ROOT / paths.SCRIPT_INIT_BOOK, str(target))
        self.assertEqual(0, res.returncode, res.stdout + res.stderr)
        # 验证全部运行目录与初始存根落位
        for rel in paths.WORKSPACE_DIRS:
            self.assertTrue((target / rel).is_dir(), f'缺少运行目录: {rel}')
        for dest_rel in paths.WORKSPACE_STUBS.values():
            self.assertTrue((target / dest_rel).is_file(), f'缺少初始存根: {dest_rel}')
        # 验证零 __pycache__
        caches = [p for p in target.rglob('*') if p.name == '__pycache__' or p.suffix == '.pyc']
        self.assertEqual([], caches)
        # 验证只读自检闭环全绿
        for script_rel, args in (
            (paths.SCRIPT_VERIFY_MEMORY, ('--check',)),
            (paths.SCRIPT_BUILD_INDEX, ('--check',)),
            (paths.SCRIPT_BUILD_CHARACTER_INDEX, ('--check',)),
        ):
            chk = self._run(target, target / script_rel, *args)
            self.assertEqual(0, chk.returncode, chk.stdout + chk.stderr)

    def test_init_book_refuses_nonempty_without_force_and_self_target(self):
        target = self.base / 'non-empty'
        target.mkdir()
        (target / 'keep.txt').write_text('existing', encoding='utf-8')
        res = self._run(ROOT, ROOT / paths.SCRIPT_INIT_BOOK, str(target))
        self.assertNotEqual(0, res.returncode)
        # 拒绝初始化进 Skill 本体目录内
        res_self = self._run(ROOT, ROOT / paths.SCRIPT_INIT_BOOK, str(ROOT / 'sub-inside-skill'))
        self.assertNotEqual(0, res_self.returncode)

    def test_init_book_end_to_end_chapter_build_and_health_check(self):
        target = self.base / 'New Saga Workspace'
        res = self._run(ROOT, ROOT / paths.SCRIPT_INIT_BOOK, str(target))
        self.assertEqual(0, res.returncode, res.stdout + res.stderr)
        # 写入合成第 1 章章纲、角色、设定，直接复用 init_book 复制过来的真实 5 件母规则与魔戒取样
        quote = '全局禁则：未批准的设定与未来计划不得写成已发生事实。'
        outline_text = (
            quote + '\n\n第1章 暂定标题：启程\n'
            '- 登场：主角甲\n'
            '- 状态：细节讨论敲定已落实，进入写文阶段。\n'
        )
        (target / paths.LEDGER_CHAPTER_PLAN).write_text(outline_text, encoding='utf-8', newline='\n')
        role_rel = f'{paths.DIR_CHARACTERS}/主角甲.txt'
        world_rel = f'{paths.DIR_WORLD}/realm.txt'
        (target / role_rel).write_text('# 主角甲\n## 基础与硬事实\n主角甲是一名巡林人。\n', encoding='utf-8', newline='\n')
        (target / world_rel).write_text('王国位于北境边缘。\n', encoding='utf-8', newline='\n')
        details = '开篇交代巡林人启程。'
        samples = [f'{paths.DIR_TOLKIEN_SAMPLES}/{paths.TOLKIEN_SAMPLE_FILES[0]}',
                   f'{paths.DIR_TOLKIEN_SAMPLES}/{paths.TOLKIEN_SAMPLE_FILES[1]}']
        entries = []
        for rel in paths.FULL_READ_RULES:
            entries.append(dict(category='rules', source=rel, sha256=sha(target / rel), purpose='完整母规则'))
        entries.append(dict(category='roles', source=role_rel, name='主角甲', sha256=sha(target / role_rel), purpose='登场人物'))
        entries.append(dict(category='settings', source=world_rel, sha256=sha(target / world_rel), purpose='开篇地理'))
        for rel in samples:
            entries.append(dict(category='samples', source=rel, sha256=sha(target / rel), purpose='笔法参考'))
        prep = {
            'version': 2,
            'scope': 'clean-workflow-v1',
            'global_rules': [{'source': paths.LEDGER_CHAPTER_PLAN, 'quote': quote}],
            'chapters': {
                '1': {
                    'input_mode': 'full-read-v1',
                    'details_approved': True,
                    'details': details,
                    'details_draft': details,
                    'details_draft_confirmed': True,
                    'details_draft_source_sha256': hashlib.sha256(details.encode('utf-8')).hexdigest(),
                    'details_draft_sha256': hashlib.sha256(details.encode('utf-8')).hexdigest(),
                    'outline_sha256': sha(target / paths.LEDGER_CHAPTER_PLAN),
                    'reading_confirmed': True,
                    'settings_required': True,
                    'reading_sources': entries,
                }
            },
        }
        (target / paths.STATE_PACKS_PREPARATION).write_text(
            json.dumps(prep, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n'
        )
        # 一键开书后直接构建任务包 + 体检 + 出稿入口检查全绿！
        r_build = self._run(target, target / paths.SCRIPT_BUILD_PACKS, '--chapter', '1', '--require-ready')
        self.assertEqual(0, r_build.returncode, r_build.stdout + r_build.stderr)
        r_health = self._run(target, target / paths.SCRIPT_HEALTH_CHECK, '--chapter', '1')
        self.assertEqual(0, r_health.returncode, r_health.stdout + r_health.stderr)
        r_entry = self._run(target, target / paths.SCRIPT_DRAFT_ENTRY, 'inspect', '--chapter', '1')
        self.assertEqual(0, r_entry.returncode, r_entry.stdout + r_entry.stderr)


if __name__ == '__main__':
    unittest.main()
