"""Regenerate V2 overlays from immutable Git sources, without changing G2."""
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
V1 = "67754e5ec315bcc160043956ded2169b82761628"
OLD = "audit/evidence/lh-run-P06-v1-2026-12-18-production"
G2 = "94fd654febe73f0c54c094fbd17e37aec80f8662"
J = "75a0973679ec9789924a6cc7ff92864a76557953"
JPATH = "audit/evidence/lh-run-P05-J-integration-v1-verification-2026-12-19"


def git(*args):
    return subprocess.check_output(["git", "-C", sys.argv[1], *args])


def source(commit, path):
    return git("show", f"{commit}:{path}")


def records(raw):
    return [json.loads(row) for row in raw.splitlines() if row]


def csv_rows(raw, delimiter=","):
    return list(csv.DictReader(io.StringIO(raw.decode()), delimiter=delimiter))


def jsonlines(path, rows):
    path.write_text("".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in rows),
                    encoding="utf-8")


def main():
    keys = ["tech_crosswalk.csv", "technology_candidates.jsonl", "prerequisites_edges.csv",
            "research_actor_contracts.jsonl", "policy_acts.jsonl", "adoption_effects.jsonl"]
    payload = {key: source(V1, f"{OLD}/{key}") for key in keys}
    items = {x["uid"]: x for x in records(source(G2, "audit/P02/v2/candidate_items.jsonl"))}
    archived = [x for x in items.values() if x["status"] == "R_PROTECTED_BASELINE"]
    crosswalk = csv_rows(payload["tech_crosswalk.csv"])
    edge_rows = csv_rows(payload["prerequisites_edges.csv"])
    jports = records(source(J, f"{JPATH}/open_ports.jsonl"))
    juids = records(source(J, f"{JPATH}/uid_reconciliation.jsonl"))
    graph = source(G2, "audit/P02/v2/dependency_edges.csv").splitlines()
    assert len(items) == 3632 and len(archived) == 158
    assert len(crosswalk) == 113 and all(items[r["uid"]]["source_id"] == r["source_id"] for r in crosswalk)
    assert len(edge_rows) == 41 and all(b",".join(r.split(b",")[:7]) in graph
                                        for r in payload["prerequisites_edges.csv"].splitlines()[1:])
    for name in ("tech_crosswalk.csv", "research_actor_contracts.jsonl", "policy_acts.jsonl"):
        (ROOT / name).write_bytes(payload[name])
    for name in ("technology_candidates.jsonl", "adoption_effects.jsonl"):
        jsonlines(ROOT / name, [r | {"v2_qualification": "DOCUMENTARY_ONLY_PRODUCTION_OPEN"}
                                 for r in records(payload[name])])
    instructions = csv_rows((ROOT / "data/port_instruction.tsv").read_bytes(), "\t")
    open_edges = [r for r in edge_rows if r["p06_status"] == "OPEN_UNRESOLVED_PORT"]
    assert len(instructions) == len(open_edges) == 32
    assert not {r["from_uid"] for r in open_edges} & {r.get("uid") for r in jports + juids}
    open_rows = []
    for edge, instruction in zip(open_edges, instructions, strict=True):
        open_rows.append({"uid": edge["from_uid"], "technology_uid": edge["to_uid"],
                          "source": edge["source"], "relationship": edge["type"],
                          "documentary_label": items[edge["from_uid"]]["label"], **instruction,
                          "status": "OPEN", "binding": None, "authority_key": None,
                          "enforce_runtime": False})
    added_open = {"uid": "p02:4480fbe28c4f44fd", "source": "P05-J-OPEN-I-FOLLOW-ON", "status": "OPEN_PRODUCTION",
                  "owner": "P05-I/P05-B", "evidence": "bounded_v2_follow_on_witness",
                  "missing": "typed instance and competence validity rule"}
    jsonlines(ROOT / "open_ports.jsonl", [*open_rows, added_open])
    with (ROOT / "prerequisites_edges.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=[*edge_rows[0], "v2_disposition"], lineterminator="\n")
        writer.writeheader()
        for edge in edge_rows:
            writer.writerow(edge | {"v2_disposition": "OPEN_INSTANCE" if edge in open_edges else "DOCUMENTARY_ONLY"})
    (ROOT / "g2_delta.jsonl").write_bytes(b"")
    receipt = {"g2": G2, "p06_v1": V1, "p05j": J, "uids": len(items), "protected": len(archived),
               "protected_uid_sha256": sha256("\n".join(sorted(x["uid"] for x in archived)).encode()).hexdigest(),
               "crosswalk": len(crosswalk), "arcs_exact_parent_fields": len(edge_rows),
               "open_historic_ports": len(open_rows), "exact_j_port_bindings": 0, "g2_delta": "EMPTY"}
    (ROOT / "evidence/identity_review.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
