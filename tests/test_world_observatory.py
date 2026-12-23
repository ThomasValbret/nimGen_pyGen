"""Independent tests: source fidelity, safe rendering and explicit author scope."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('lh_observatory_under_test', ROOT / 'worldfit' / 'observatory.py')
observatory = importlib.util.module_from_spec(spec)
spec.loader.exec_module(observatory)


class ObservatoryTests(unittest.TestCase):
    def setUp(self):
        self.state = {'version': 'example-v1', 'tick': 9223372036854775807,
                      'persons': {'p0': {'uid': 'p0', 'name': 'Une personne',
                                         'projects': [{'target': 'p1'}],
                                         'private_thought': 'unknown to other agents'}},
                      'a/b~c': {'': [True, None, 'p0']}, 'extension': {'novel': 1.25}}
        self.raw = json.dumps(self.state, ensure_ascii=False).encode()

    def test_source_hash_and_original_text_preserved(self):
        payload = observatory.make_payload(self.raw)
        self.assertEqual(payload['source_text'].encode(), self.raw)
        self.assertEqual(payload['source']['sha256'], hashlib.sha256(self.raw).hexdigest())

    def test_all_nodes_are_resolvable_and_values_unchanged(self):
        payload = observatory.make_payload(self.raw)
        for node in payload['nodes']:
            value = observatory.resolve_pointer(self.state, node['pointer'])
            if 'text' in node:
                self.assertEqual(json.loads(node['text']), value)
            else:
                self.assertEqual(node['count'], len(value))

    def test_large_integer_is_transported_as_text(self):
        payload = observatory.make_payload(self.raw)
        node = next(n for n in payload['nodes'] if n['pointer'] == '/tick')
        self.assertEqual(node['text'], '9223372036854775807')
        self.assertIsInstance(node['text'], str)

    def test_no_invented_layers_or_entities(self):
        payload = observatory.make_payload(self.raw)
        self.assertEqual([e['key'] for e in payload['entities']], ['p0'])
        self.assertNotIn('polities', self.state)
        self.assertFalse(any(n['pointer'].startswith('/polities') for n in payload['nodes']))

    def test_nested_extensions_are_not_dropped(self):
        pointers = {n['pointer'] for n in observatory.make_payload(self.raw)['nodes']}
        self.assertIn('/extension/novel', pointers)
        self.assertIn('/persons/p0/projects/0/target', pointers)

    def test_pointer_escaping(self):
        ptr = '/a~1b~0c//2'
        self.assertEqual(observatory.resolve_pointer(self.state, ptr), 'p0')
        self.assertEqual(observatory.child_pointer('', 'a/b~c'), '/a~1b~0c')

    def test_bad_pointer_escape_rejected(self):
        for ptr in ('no_slash', '/a~2b', '/bad~'):
            with self.subTest(ptr=ptr), self.assertRaises(ValueError):
                observatory.resolve_pointer(self.state, ptr)

    def test_bad_array_index_rejected(self):
        for ptr in ('/a~1b~0c//01', '/a~1b~0c//-1', '/a~1b~0c//١'):
            with self.subTest(ptr=ptr), self.assertRaises(ValueError):
                observatory.resolve_pointer(self.state, ptr)

    def test_duplicate_keys_are_not_silently_lost(self):
        with self.assertRaises(ValueError):
            observatory.read_snapshot(b'{"persons":{},"persons":{"x":{}}}')

    def test_invalid_nonfinite_and_nonobject_input_rejected(self):
        for raw in (b'[]', b'null', b'{"x":NaN}', b'{"x":Infinity}', b'{"x":1e309}'):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                observatory.make_payload(raw)

    def test_payload_cannot_close_script_or_inject_markup(self):
        raw = json.dumps({'name': '</script><img src=x onerror=alert(1)>',
                          'value': '\u2028 & < >'}).encode()
        page = observatory.render_html(raw, source_label='<img onerror=boom>')
        self.assertNotIn('<img src=x', page)
        self.assertNotIn('<img onerror=boom>', page)
        self.assertIn('\\u003c/script\\u003e', page)
        self.assertIn("default-src &#x27;none&#x27;", page)
        self.assertNotIn('innerHTML=', page)

    def test_author_view_is_not_a_player_projection(self):
        payload = observatory.make_payload(self.raw)
        self.assertEqual(payload['view'], 'AUTHOR_FULL_STATE')
        self.assertIn('pas une vue de joueur', payload['warning'])
        with self.assertRaises(SystemExit) as failure:
            observatory.main(['--snapshot', 'none', '--output', 'none', '--view', 'player'])
        self.assertEqual(failure.exception.code, 2)

    def test_no_automatic_identity_aliasing(self):
        raw = b'{"persons":{"p0":{"name":"F","identity":{"civil_name":"Habitant 01"}}}}'
        payload = observatory.make_payload(raw)
        self.assertEqual(payload['entities'][0]['label'], 'F')
        node = next(n for n in payload['nodes'] if n['pointer'].endswith('/civil_name'))
        self.assertEqual(node['string_value'], 'Habitant 01')

    def test_repeat_render_does_not_mutate_source(self):
        original = copy.deepcopy(self.state)
        one = observatory.render_html(self.raw)
        two = observatory.render_html(self.raw)
        self.assertEqual(one, two)
        self.assertEqual(original, self.state)

    def test_reference_is_explicitly_a_declaration(self):
        payload = observatory.make_payload(self.raw, declared_ref='abc')
        self.assertEqual(payload['source']['declared_ref'], 'abc')
        self.assertFalse(payload['source']['reference_verified_by_tool'])

    def test_cli_writes_new_file_but_never_overwrites(self):
        with tempfile.TemporaryDirectory() as tmp:
            source, out = Path(tmp)/'snapshot.json', Path(tmp)/'view.html'
            source.write_bytes(self.raw)
            observatory.main(['--snapshot', str(source), '--output', str(out)])
            first = out.read_bytes()
            with self.assertRaises(SystemExit) as failure:
                observatory.main(['--snapshot', str(source), '--output', str(out)])
            self.assertEqual(failure.exception.code, 2)
            self.assertEqual(out.read_bytes(), first)
            self.assertEqual(source.read_bytes(), self.raw)


if __name__ == '__main__':
    unittest.main()
