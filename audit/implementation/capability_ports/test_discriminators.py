"""Acceptance checks for the bounded evidence and the unbound EXP-05 port."""
from copy import deepcopy
from fractions import Fraction
import unittest

from discriminators import CONTRACT, collect, owner_gate


class CapabilityPortDiscriminators(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.evidence = collect()

    def test_locked_edge_remains_documentary_and_scoped(self):
        inputs = self.evidence["inputs"]
        target = CONTRACT["selected_for_discrimination"]
        self.assertEqual(inputs["edge"]["edge_id"], target["edge_id"])
        self.assertEqual(inputs["edge"]["causal_validated"], "false")
        self.assertEqual(inputs["edge"]["runtime_production"], "NOT_PROVEN")
        self.assertEqual(inputs["edge"]["selection_force"], "NONE_WITHOUT_SCOPED_OWNER_CONTRACT")
        self.assertEqual(inputs["protected_records"], 158)
        self.assertEqual(inputs["open_documentary_ports"], 32)
        self.assertEqual(inputs["port"]["definition"]["unit"], "fraction traçable; durée")

    def test_all_owner_arms_hold_pending_a_common_threshold(self):
        gate = self.evidence["inputs"]["owner_gate"]
        self.assertEqual(gate["condition"], "KEEP_UNPROVEN_ARC_DOCUMENTARY")
        self.assertEqual(gate["exact_owner_contract_matches"], 0)
        self.assertEqual(gate["arms_executed"], 0)
        self.assertEqual(set(gate["arms"]), {
            "T0_SOURCE_AVAILABLE", "N1_SOURCE_ABSENT", "T2_VALID_SUBSTITUTE",
            "N3_LOSS", "N3_REVOCATION",
        })
        self.assertTrue(all(arm["status"] == "NOT_RUN" for arm in gate["arms"].values()))
        self.assertIsNone(CONTRACT["owner_contrast"]["threshold"])

    def test_reject_stale_gate_if_exact_owner_mapping_appears(self):
        port = self.evidence["inputs"]["port"]
        owner = {"profile": "metadata-only", "contracts": [
            {"uid": "another-uid", "g5_port_ids": [port["id"]]},
            {"uid": port["definition"]["uid"], "g5_port_ids": ["another-port"]},
        ]}
        self.assertEqual(owner_gate(port, owner)["exact_owner_contract_matches"], 0)
        owner["contracts"][1]["g5_port_ids"] = [port["id"]]
        with self.assertRaisesRegex(ValueError, "owner evidence changed"):
            owner_gate(port, owner)
        changed = deepcopy(port)
        changed["production_commit"] = CONTRACT["integration_base"]
        with self.assertRaisesRegex(ValueError, "owner evidence changed"):
            owner_gate(changed, {"profile": "metadata-only", "contracts": []})

    def test_p06_positive_and_negative_cross_same_threshold(self):
        witness = self.evidence["reference"]["numeric_witness"]
        self.assertEqual(witness["input"], {"duration": 1, "initial_remaining": "9/8"})
        self.assertEqual(witness["crossings"]["on"], {"elapsed": "9/10", "event_time": "9/10", "remaining": "0"})
        self.assertEqual(witness["crossings"]["off"], {"elapsed": "1", "event_time": None, "remaining": "1/8"})

    def test_p06_isolated_rate_accelerates_two_exposed_pairs(self):
        reference = self.evidence["reference"]
        pairs = reference["paired_endpoints"]
        self.assertEqual(reference["paired_trajectories"], 32)
        self.assertEqual(len(pairs), 64)
        self.assertEqual(reference["summary"]["stagnation"]["200"]["service_years_delta"], {"N": 59, "S": 59})
        accelerated = [
            (row["seed"], row["off"]["first_candidate_year"], row["on"]["first_candidate_year"])
            for row in pairs if row["off"]["first_candidate_year"] != row["on"]["first_candidate_year"]
        ]
        self.assertEqual(accelerated, [(24009, 123, 100), (24015, 191, 155)])
        self.assertTrue(all(row["common_exposed_intervals"] > 0 for row in pairs
                            if row["off"]["first_candidate_year"] != row["on"]["first_candidate_year"]))

    def test_p06_unexposed_reference_is_a_negative_control(self):
        pairs = [row for row in self.evidence["reference"]["paired_endpoints"] if row["scenario"] == "reference"]
        self.assertEqual(len(pairs), 32)
        self.assertTrue(all(row["common_exposed_intervals"] == 0 and row["off"] == row["on"] for row in pairs))

    def test_g4_d02_preserves_its_own_admission_and_refusals(self):
        expected = {
            "absent": ("new_enrollment_required", "1/2", False, False),
            "stale": ("stale_skill", "1/2", False, True),
            "revoked": ("practice_unavailable", "1/2", False, True),
            "valid": ("completed", "2/3", True, True),
        }
        rows = self.evidence["p09_learning"]
        self.assertEqual({row["variant"] for row in rows}, expected.keys())
        for row in rows:
            arm = row["variant"]
            with self.subTest(arm=arm):
                practice, score, service, second_seat = expected[arm]
                self.assertEqual(row["practice"], practice)
                self.assertEqual(Fraction(row["score"]["value"]), Fraction(score))
                self.assertEqual(row["service"]["available_service"], service)
                self.assertEqual("second-seat" in row["occurrences"], second_seat)
                self.assertEqual("second-practice" in row["occurrences"], service)
                self.assertEqual(row["right_at_effect"], arm != "revoked")
                self.assertTrue({"enroll", "learn"} <= set(row["occurrences"]))


if __name__ == "__main__":
    unittest.main()
