"""Read an actual SocialWorld export without changing its autonomous future.

Uses the worldfit installed in the checkout under test. Execution receipts must
identify that checkout; a pass on an archival model is not a product-suite pass.
"""
import importlib.util
import json
from pathlib import Path
import unittest
from worldfit.social_life import SocialWorld

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('observer_integration', ROOT/'worldfit'/'observatory.py')
observer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(observer)


class ActualSocialWorldObservationTests(unittest.TestCase):
    def test_existing_person_details_remain_accessible(self):
        world = SocialWorld('observatoire-reference', config={'initial_inputs': []})
        original = world.snapshot()
        payload = observer.make_payload(json.dumps(original).encode())
        found = {row['pointer'] for row in payload['nodes']}
        for uid, person in original['persons'].items():
            pointer = observer.child_pointer('/persons', uid)
            self.assertIn(pointer, found)
            for field in person:
                self.assertIn(observer.child_pointer(pointer, field), found)
        self.assertEqual(world.snapshot(), original)

    def test_observation_does_not_change_six_hour_trajectory(self):
        baseline = SocialWorld('observatoire-reference', config={'initial_inputs': []})
        observed = SocialWorld('observatoire-reference', config={'initial_inputs': []})
        for _ in range(6):
            raw = json.dumps(observed.snapshot(), sort_keys=True).encode()
            observer.render_html(raw)
            self.assertEqual(json.dumps(observed.snapshot(), sort_keys=True).encode(), raw)
            baseline.step([])
            observed.step([])
            self.assertEqual(baseline.snapshot(), observed.snapshot())

    def test_legacy_identity_fields_are_not_silently_reconciled(self):
        world = SocialWorld('observatoire-reference', config={'initial_inputs': []})
        state = world.snapshot()
        payload = observer.make_payload(json.dumps(state).encode())
        for node in payload['nodes']:
            if 'string_value' in node:
                self.assertEqual(observer.resolve_pointer(state, node['pointer']), node['string_value'])


if __name__ == '__main__':
    unittest.main()
