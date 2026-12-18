import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from composition import addressed_draw, canonical, player_view, timeline


class ContractTests(unittest.TestCase):
    def test_addressing_independent_of_previous_draws(self):
        actual = addressed_draw("s", "affaire", "observation")
        addressed_draw("s", "autre-affaire", "observation")
        self.assertEqual(actual, addressed_draw("s", "affaire", "observation"))
        self.assertNotEqual(actual, addressed_draw("s", "affaire", "decision"))
        self.assertTrue(0 <= actual < 1)

    def test_non_authoritative_proposal_cannot_create_a_case(self):
        proposal = {"case": "affaire", "kind": "fact", "tick": 0, "producer": "justice", "damage": 2}
        self.assertEqual(timeline([proposal], "s", 1.0, 3)["events"], [])

    def test_missing_causal_parent_is_rejected(self):
        decision = {"case": "affaire", "kind": "decision", "tick": 0, "producer": "justice",
                    "due": 2, "end": 4}
        with self.assertRaisesRegex(ValueError, "référence"):
            timeline([decision], "s", 1.0, 3)

    def test_no_passive_write_or_private_access(self):
        events = [{"kind": "fact", "damage": 3}, {"kind": "decision", "case": "affaire"}]
        snapshot = canonical(events)
        view = player_view(events)
        self.assertEqual(view, [{"kind": "decision", "case": "affaire"}])
        view[0]["case"] = "modification_consultation"
        self.assertEqual(canonical(events), snapshot)
