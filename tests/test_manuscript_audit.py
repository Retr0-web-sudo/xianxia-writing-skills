import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

import check_manuscript as audit

FIXTURE = ('Lan Xu walked toward the river while the evening light moved across the trees. '
           'At this moment the old ferryman looked up, because nobody had crossed after sunset. '
           '"Will the ferry reach the village before the rain?" Lan Xu asked.\n'
           'The ferryman nodded and considered how much the river had risen since morning.\n')


class ManuscriptAudit(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name)

    def chapter(self, name, text=FIXTURE):
        path = self.path / name
        path.write_text(text, encoding='utf-8')
        return path

    def docx(self, name='chapter1.docx'):
        path = self.path / name
        xml = ('<x:document xmlns:x="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
               '<x:body><x:p><x:r><x:t>First &amp; second</x:t><x:tab/><x:t>third</x:t><x:br/>'
               '<x:t>fourth</x:t></x:r></x:p><x:p><x:r><x:t>Another paragraph.</x:t>'
               '</x:r></x:p></x:body></x:document>')
        with ZipFile(path, 'w') as z:
            z.writestr('word/document.xml', xml)
        return path

    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(audit.ROOT / 'check_manuscript.py'), *map(str, args)],
                              capture_output=True, text=True, check=False)

    def test_docx_xml_namespaces_and_paragraphs(self):
        self.assertEqual(audit.load_text(self.docx()), 'First & second\tthird\nfourth\nAnother paragraph.')

    def test_utf8_bom(self):
        path = self.chapter('chapter.txt', '\ufeff' + FIXTURE)
        self.assertEqual(audit.load_text(path), FIXTURE)

    def test_natural_order_and_explicit_order(self):
        paths = [self.chapter(f'Ch{n}.txt') for n in [10, 2, 1]]
        self.assertEqual(audit.resolve_chapters([str(self.path)]), [paths[2], paths[1], paths[0]])
        self.assertEqual(audit.resolve_chapters(list(map(str, paths))), paths)

    def test_duplicate_paths_are_rejected(self):
        path = self.chapter('chapter.txt')
        result = self.run_cli(path, path)
        self.assertEqual(result.returncode, 2)
        self.assertIn('Duplicate chapter', result.stderr)

    def test_invalid_and_empty_input_are_not_scored(self):
        for path in [self.chapter('empty.txt', '  '), self.chapter('bad.docx', 'not an archive'),
                     self.chapter('notes.csv'), self.path / 'missing.txt']:
            with self.subTest(path=path):
                result = self.run_cli(path, '--json')
                self.assertEqual(result.returncode, 2)
                self.assertIn('Input error:', result.stderr)
                self.assertEqual(result.stdout, '')

    def test_checker_pipeline_mixed_format(self):
        a, b = self.chapter('chapter2.md'), self.docx('chapter1.docx')
        result = self.run_cli(self.path, '--arc', '--json')
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual([c['file'] for c in report['chapters']], [str(b), str(a)])
        self.assertEqual(report['arc']['status'], 'insufficient_chapters')
        for ch in report['chapters']:
            self.assertEqual(set(ch['checks']), set(audit.CHAPTER_CHECKERS))
            self.assertTrue(ch['advisory_only'])
            self.assertNotIn('error', [r['status'] for r in ch['checks'].values()])
            self.assertIn(ch['file'], ch['checks']['prose']['detail'])

    def test_arc_checks_all_execute_even_without_names(self):
        for i in range(1, 5):
            self.chapter(f'chapter{i}.txt', 'the river passed in silence. ' * 100)
        result = self.run_cli(self.path, '--arc', '--json')
        self.assertIn(result.returncode, [0, 1], result.stderr)
        doc = json.loads(result.stdout)
        self.assertEqual(doc['arc']['status'], 'scored')
        self.assertTrue(doc['arc']['advisory_only'])
        self.assertEqual(set(doc['arc']['checks']), set(audit.ARC_CHECKERS))
        self.assertNotIn('error', [r['status'] for r in doc['arc']['checks'].values()])

    def test_checker_crash_separate_from_style_deviation(self):
        fake = subprocess.CompletedProcess([], 1, stdout='', stderr='Traceback: internal failure')
        with patch.object(audit.subprocess, 'run', return_value=fake):
            result = audit.run_checker('example.py', [], [])
        self.assertEqual(result['status'], 'error')
        self.assertIn('Traceback', result['diagnostic'])

    def test_status_priority_and_advisory_only(self):
        report = {'chapters': [{'advisory_only': True, 'checks': {'a': {'status': 'needs_review'}}}],
                  'arc': {'checks': {}}}
        self.assertEqual(audit.exit_status(report), 0)
        report['chapters'][0]['advisory_only'] = False
        self.assertEqual(audit.exit_status(report), 1)
        report['chapters'][0]['checks']['b'] = {'status': 'error'}
        self.assertEqual(audit.exit_status(report), 2)

    def test_outputs_do_not_modify_input(self):
        chapter = self.chapter('draft.md')
        before = chapter.read_bytes()
        self.run_cli(chapter)
        self.assertEqual(chapter.read_bytes(), before)


if __name__ == '__main__':
    unittest.main()
