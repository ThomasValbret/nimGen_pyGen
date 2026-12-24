import json
from pathlib import Path
import unittest

from worldfit.civil_sequence import PORT_UID, SCHEMA, decode_cases, encode_cases


class CivilSequenceTests(unittest.TestCase):
    def setUp(self):
        self.cases = [
            {"id": "z-dépôt", "origin": ["fait:ζ", 9007199254740993], "receipt": None},
            {"id": "a-recours", "observation": {"attested": False, "text": "contesté"}},
        ]

    def test_roundtrip_preserves_order_ids_and_values(self):
        raw = encode_cases(self.cases)
        wire = json.loads(raw)
        self.assertEqual(set(wire), {"schema", "port_uid", "cases"})
        self.assertEqual((wire["schema"], wire["port_uid"]), (SCHEMA, PORT_UID))
        self.assertIn("dépôt".encode(), raw)
        self.assertEqual(decode_cases(raw), self.cases)
        self.assertEqual(encode_cases(decode_cases(raw)), raw)
        self.assertEqual(decode_cases(encode_cases(self.cases[::-1])), self.cases[::-1])
        self.assertNotEqual(encode_cases(self.cases[::-1]), raw)

    def test_reads_have_no_aliases_and_writes_snapshot_input(self):
        raw = encode_cases(self.cases)
        first = decode_cases(raw)
        first[0]["origin"].append("local edit")
        self.assertEqual(decode_cases(raw), self.cases)
        self.cases[0]["origin"].clear()
        self.assertEqual(decode_cases(raw)[0]["origin"], ["fait:ζ", 9007199254740993])
        self.assertEqual(decode_cases(encode_cases([])), [])

    def test_write_rejects_untyped_values_and_duplicate_identity(self):
        for value, error in (
            ({"cases": self.cases}, "ordered array"),
            ((self.cases[0],), "ordered array"),
            ([4], "case must be an object"),
            ([{"id": ""}], "nonempty string"),
            ([{"id": 3}], "nonempty string"),
            ([self.cases[0], dict(self.cases[0])], "duplicate case id"),
            ([{"id": "a", "values": (1, 2)}], "JSON values"),
            ([{"id": "a", "values": {1: "int key"}}], "keys must be strings"),
            ([{"id": "a", "values": float("inf")}], "Out of range"),
        ):
            with self.subTest(error=error), self.assertRaisesRegex(ValueError, error):
                encode_cases(value)

    def test_read_rejects_unsupported_or_lossy_wire(self):
        raw = encode_cases(self.cases)
        for payload, error in (
            (b"[]", "envelope"),
            (raw.replace(b".v1", b".v2"), "envelope"),
            (raw.replace(PORT_UID.encode(), b"p02:other"), "envelope"),
            (raw[:-1] + b',"unit":"area"}', "envelope"),
            (raw[:-1] + b',"quantity":12}', "envelope"),
            (raw.replace(b'"receipt":null', b'"receipt":null,"receipt":false'), "duplicate JSON member"),
            (raw.replace(b'"receipt":null', b'"receipt":0.1234567890123456789'), "noncanonical"),
            (raw.replace(b'"receipt":null', b'"receipt":1e9999'), "Out of range"),
            (b" " + raw, "noncanonical"),
            (b"\xff", "invalid start byte"),
        ):
            with self.subTest(error=error), self.assertRaisesRegex(ValueError, error):
                decode_cases(payload)

    def test_documented_wire_matches_public_codec(self):
        path = Path(__file__).resolve().parents[1] / "audit/implementation/civil_sequence/contracts.json"
        contract = json.loads(path.read_text(encoding="utf-8"))
        raw = encode_cases(self.cases)
        envelope = json.loads(raw)
        self.assertEqual(contract["uid"], envelope["port_uid"])
        self.assertEqual(contract["wire"]["schema"], envelope["schema"])
        self.assertEqual(set(contract["wire"]["envelope_fields"]), set(envelope))
        self.assertIsNone(contract["physical_dimension"])
        self.assertIsNone(contract["physical_unit"])


if __name__ == "__main__":
    unittest.main()
