"""Draft 2020-12 schema validation; optional test dependency jsonschema>=4."""
import json
from pathlib import Path
from jsonschema import Draft202012Validator
root = Path(__file__).resolve().parent
load = lambda f: json.loads((root / f).read_text(encoding="utf-8"))
schemas = {"identity": load("identity_and_authority.schema.json"), "transition": load("transition_contract.schema.json")}
for schema in schemas.values():
    Draft202012Validator.check_schema(schema)
cases = load("schema_examples.json")
results = []
for case in cases:
    valid = Draft202012Validator(schemas[case["schema"]]).is_valid(case["data"])
    results.append({"id": case["id"], "expected": case["expected"], "actual": valid, "match": valid == case["expected"]})
print(json.dumps(results, indent=2))
raise SystemExit(0 if all(r["match"] for r in results) else 1)
