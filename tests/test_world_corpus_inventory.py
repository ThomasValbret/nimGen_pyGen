"""Test the inventory on real temporary Git histories, not fabricated receipts."""
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('lh_inventory_under_test', ROOT / 'tools' / 'world_corpus_inventory.py')
scanner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scanner)


class CorpusInventoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.repo = Path(self.temp.name)/'repo'
        self.repo.mkdir()
        self.run_git('init', '-q', '-b', 'main')
        self.run_git('config', 'user.name', 'Local test')
        self.run_git('config', 'user.email', 'test@example.invalid')
        (self.repo/'old semantics.md').write_text('A distinction to preserve.\n')
        (self.repo/'same.txt').write_text('same bytes\n')
        self.commit('initial')
        self.first = self.run_git('rev-parse', 'HEAD').strip()
        self.run_git('branch', 'archive')
        self.run_git('rm', 'old semantics.md')
        (self.repo/'same.txt').write_text('updated\n')
        (self.repo/'unicode-é\tname.md').write_text('same bytes\n')
        self.commit('second')
        self.second = self.run_git('rev-parse', 'HEAD').strip()

    def run_git(self, *args):
        return subprocess.check_output(['git', '-C', str(self.repo), *args], stderr=subprocess.DEVNULL).decode()

    def commit(self, message):
        self.run_git('add', '-A')
        self.run_git('commit', '-qm', message)

    def test_full_history_retains_retired_document(self):
        self.run_git('branch', '-D', 'archive')
        result = scanner.inventory(self.repo)
        self.assertIn('old semantics.md', [row['path'] for row in result['sources']])
        self.assertEqual(result['coverage']['commit_count'], 2)

    def test_tips_only_is_explicitly_not_history(self):
        self.run_git('branch', '-D', 'archive')
        result = scanner.inventory(self.repo, history=False)
        self.assertNotIn('old semantics.md', [row['path'] for row in result['sources']])
        self.assertEqual(result['coverage']['history'], 'TIPS_ONLY')

    def test_variants_not_collapsed_by_path(self):
        result = scanner.inventory(self.repo)
        variants = [row for row in result['sources'] if row['path'] == 'same.txt']
        self.assertEqual(len(variants), 2)
        self.assertNotEqual(variants[0]['blob_sha'], variants[1]['blob_sha'])

    def test_same_blob_at_different_paths_is_not_semantically_merged(self):
        result = scanner.inventory(self.repo)
        old = next(row for row in result['sources'] if row['path'] == 'same.txt' and row['size'] == 11)
        other = next(row for row in result['sources'] if row['path'] == 'unicode-é\tname.md')
        self.assertEqual(old['blob_sha'], other['blob_sha'])
        self.assertNotEqual(old['source_id'], other['source_id'])

    def test_no_checkout_or_worktree_change(self):
        (self.repo/'untracked.txt').write_text('leave me alone')
        before = self.run_git('status', '--porcelain')
        scanner.inventory(self.repo)
        self.assertEqual(self.run_git('status', '--porcelain'), before)
        self.assertEqual(self.run_git('rev-parse', 'HEAD').strip(), self.second)

    def test_remote_and_notion_completeness_are_not_claimed(self):
        coverage = scanner.inventory(self.repo)['coverage']
        self.assertEqual(coverage['remote_completeness'], 'NOT_VERIFIED')
        self.assertEqual(coverage['notion_coverage'], 'NOT_INCLUDED')
        self.assertEqual(coverage['content_review'], 'NOT_PERFORMED')

    def test_all_source_records_are_unreviewed(self):
        self.assertTrue(all(row['semantic_review'] == 'NOT_REVIEWED'
                            for row in scanner.inventory(self.repo)['sources']))

    def test_commit_graph_preserves_parentage(self):
        result = scanner.inventory(self.repo)
        self.assertEqual(result['commits'][self.second]['parents'], [self.first])
        self.assertEqual(result['refs']['refs/heads/main'], self.second)

    def test_outputs_are_new_and_parseable(self):
        out = Path(self.temp.name)/'inventory'
        result = scanner.inventory(self.repo)
        scanner.write_inventory(result, out)
        self.assertEqual(json.loads((out/'coverage.json').read_text()), result['coverage'])
        self.assertEqual(len((out/'sources.jsonl').read_text().splitlines()), len(result['sources']))
        with self.assertRaises(FileExistsError):
            scanner.write_inventory(result, out)

    def test_shallow_history_fails_instead_of_claiming_completeness(self):
        clone = Path(self.temp.name)/'shallow'
        subprocess.check_call(['git', 'clone', '-q', '--depth=1', self.repo.as_uri(), str(clone)])
        with self.assertRaisesRegex(ValueError, 'shallow'):
            scanner.inventory(clone)
        self.assertTrue(scanner.inventory(clone, history=False)['coverage']['shallow_repository'])

    def test_head_alias_is_not_counted_as_an_additional_branch(self):
        self.run_git('update-ref', 'refs/remotes/origin/main', self.second)
        self.run_git('symbolic-ref', 'refs/remotes/origin/HEAD', 'refs/remotes/origin/main')
        result = scanner.inventory(self.repo)
        self.assertNotIn('refs/remotes/origin/HEAD', result['refs'])
        self.assertIn('refs/remotes/origin/main', result['refs'])


if __name__ == '__main__':
    unittest.main()
