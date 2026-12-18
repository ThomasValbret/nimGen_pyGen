"""Compare the P05-B delivery with preserved and newly recovered Git inputs."""

import csv
import hashlib
import io
import json
import subprocess
import sys
import zipfile
from collections import Counter
from pathlib import Path


PINS = {
    "base": "9307df90f0258ccb39aae0e8c9f38f76b7b0dd29",
    "g2": "94fd654febe73f0c54c094fbd17e37aec80f8662",
    "g2_recovery": "5a8e38a785671aabd915be4a15ca24a38d850f3c",
    "g1r": "6cffe91b1e6be3c90b781eb8dfc9b99eb4f2f8fa",
    "p04_v1": "2e7a104349191e543ad5aaa5e89c81e4b0774319",
    "p04_v2": "9fb1c032d4410293086d6b88a503efb9ea2cad97",
    "p04_fixture": "11a878030fc014c88da94111d4274db0ded78acf",
    "p04_archive": "c3f43cfdfd2dd89fd1ec4604e12b6f1a4b9fcd7e",
    "p04_head": "a22de0eb6690e049ff467db19ffaed181b50a38c",
    "p04x_historical": "d3c89f733f34b146bc9c8cc07e311892833206f0",
    "p04x_reconstruction": "a7d5b12b72bb53c68e1a1887867cbc756284ca93",
    "p04x_provenance": "0a90a12ec2083bba9d99c5d3d6756f91e465c884",
    "p04x_head": "3a95a0c40a4ebfabbe739b82440328883f2684c7",
    "p05b": "dce7aadc10dc89043c592c9ca29936463a0a53eb",
    "p05b_previous_verification": "9108a4600f69e70c9ef063b9740ee59401cf01d8",
    "p05i": "2d58d0b1540af62e84a890b9c5c291075ad7f096",
    "launcher": "5da4f35eb87cd9b96a2a8b29f97def93e92b687c",
    "orchestrator_tested": "ba70ba3ffc697fbdaaebcec69f54d598b99a8665",
    "orchestrator_used": "7eca9bb3508d4dae7f8d9f1c29e47ff810cb23ab",
}
P05B = "audit/P05/P05-B/v1/"
G1R = "audit/P03_reconciliation/v1/"
P04X = "audit/P04x/reconstruction_G1R_2026-12-15/"
P04 = "audit/P04/v2/"


def check(ok, message):
    if not ok:
        raise ValueError(message)


def main(repo, output):
    def git(*args):
        return subprocess.check_output(["git", "-C", str(repo), *args])

    for commit in PINS.values():
        check(git("rev-parse", "--verify", commit + "^{commit}").decode().strip() == commit, commit)

    sources = {}
    def blob(pin, path):
        ref = f"{PINS[pin]}:{path}"
        data = git("show", ref)
        sources[ref] = {
            "commit": PINS[pin],
            "path": path,
            "git_blob": git("rev-parse", ref).decode().strip(),
            "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
        }
        return data

    def rows(pin, path):
        return [json.loads(line) for line in blob(pin, path).splitlines() if line]

    def names(old, new, prefix):
        return git("diff", "--name-only", PINS[old], PINS[new], "--", prefix).decode().splitlines()

    changes = {
        "g2": names("g2", "g2_recovery", "audit/P02/v2/"),
        "p04_fixture": names("p04_v2", "p04_fixture", P04),
        "p04_archive": names("p04_fixture", "p04_head", P04),
        "p04x_after_reconstruction": names("p04x_reconstruction", "p04x_head", "audit/P04x/"),
    }
    check(all(p.startswith("audit/P02/v2/recovery/") for p in changes["g2"]), "G2 effective data changed")
    check(all(p.startswith(P04 + "completion_2026-12-17/") for p in changes["p04_fixture"]), "P04 base changed")
    check(all(p.startswith(P04 + "publication_2026-12-18/") for p in changes["p04_archive"]), "P04 archive change")
    check(not any(p.startswith(P04X) for p in changes["p04x_after_reconstruction"]), "reconstruction changed")
    for relative in (
        "candidate_items.jsonl", "crosswalk.csv", "M40_port_spec.json",
        "mechanism_contracts_candidates.jsonl", "historical_schema_fields.json",
        "historical_producer_routes.jsonl", "dependency_edges.csv", "scc_plan.json",
    ):
        path = "audit/P02/v2/" + relative
        check(blob("g2", path) == blob("g2_recovery", path), path)

    scope = list(csv.DictReader(io.StringIO(blob("p05b", P05B + "scope_items.csv").decode())))
    owned = set(json.loads(blob("p05b", P05B + "scope.json"))["owned_uid"])
    check(len(owned) == 32, "P05-B scope")
    check(len({row["uid"] for row in scope}) == 3632, "G2 coverage")
    check(blob("p05b", P05B + "g2_delta.jsonl") == b"", "unexpected G2 delta")
    candidate = {r["uid"]: r for r in rows("g2", "audit/P02/v2/candidate_items.jsonl")}
    owner_contracts = {r["uid"]: r for r in rows("p05b", P05B + "evidence/owned_item_contracts.jsonl")}
    representation = {r["uid"]: r for r in rows("p04x_head", P04X + "representation_contracts.jsonl")}
    check(owned <= candidate.keys() and owned <= representation.keys(), "missing scope UID")
    scope_evidence = []
    for uid in sorted(owned):
        source, reconstructed = candidate[uid], representation[uid]
        fields = ["source_id", "kind", "layer"]
        equal = all(source[field] == reconstructed[field] for field in fields)
        check(equal, f"representation field mismatch for {uid}")
        domain_equal = owner_contracts[uid]["domain"] == reconstructed["domain"]
        scope_evidence.append({
            "uid": uid,
            "same_fields": fields,
            "same_domain": domain_equal,
            "p04x_status": reconstructed["status"],
            "projection": reconstructed["projection_lift_status"],
        })

    ports = rows("p05b", P05B + "port_bindings.jsonl")
    p04_mechanisms = json.loads(blob("p04_head", P04 + "boundary_ports.json"))["mechanisms"]
    p04_by_id = {m["id"]: m for m in p04_mechanisms if m["id"]}
    x_mechanisms = json.loads(blob("p04x_head", P04X + "boundary_ports.json"))["mechanisms"]
    x_by_id = {m["source_id"].split(":")[-1]: m for m in x_mechanisms
               if m["source_id"].startswith("35a:interactions:")}
    role_keys = {"read_schema_ids": "reads", "write_schema_ids": "writes", "projection_schema_ids": "projections"}
    comparisons = []
    for port in ports:
        mechanism, uid = port["mechanism"], port["uid"]
        role = role_keys[port["role"]]
        p04_port = p04_by_id[mechanism]["ports"][role]
        identical = uid in {row["uid"] for row in p04_port}
        x_match = None if role == "projections" else uid in x_by_id[mechanism][role]
        item = {
            "mechanism": mechanism, "uid": uid, "role": role,
            "p04_v2_present": identical,
            "p04x_present": x_match,
            "p04_v2_authority": p04_by_id[mechanism]["authority_instance"],
            "p04x_binding": x_by_id[mechanism]["port_resolution"],
        }
        comparisons.append(item)
    check(len(comparisons) == 97, "unexpected scoped port count")

    temporal = rows("g1r", G1R + "temporal_overlay.jsonl")
    open_inputs = [r for r in temporal if r["to_uid"] in owned
                   and r["temporal_role"] == "TRANSITION_ADAPTER_INPUT"]
    check(len(open_inputs) == 72, "G1R adapter count")
    check(all(not r["runtime_validated"] and not r["causal_validated"] for r in open_inputs), "G1R qualifier changed")
    archives = {
        "p04_pass2": ("p04_head", P04 + "publication_2026-12-18/archives/LH_P04_pass2_2026-12-16.zip",
                      "07b012ab6c33f35370c45d112c14ff2cc9d1048a504fd8596f506b88807a0498"),
        "p04_inputs": ("p04_head", P04 + "publication_2026-12-18/archives/LH_P04_inputs_2026-12-16.zip",
                       "3202a2afd465f50184c57ed2280fd14e698ac674633d47e77f2bebc47f0c23ca"),
        "p04x_reconstruction": ("p04x_head", "audit/P04x/archives/Lost_Humanity_P04x_G1R_reconstruction_2026-12-15.zip",
                               "6690eb4e81c3b85cfbb9e4fb3de36df2068aa488e2b069fe95cac897462d60f6"),
    }
    archive_checks = {}
    for name, (pin, path, sha) in archives.items():
        data = blob(pin, path)
        check(hashlib.sha256(data).hexdigest() == sha, name)
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            check(archive.testzip() is None, name)
            archive_checks[name] = {"members": sum(not i.is_dir() for i in archive.infolist()), "sha256": sha}
    blob("g2_recovery", "audit/P02/v2/recovery/2026-12-18/gate_receipt.json")
    blob("p04x_head", "audit/P04x/verification_2026-12-18/gate_receipt.json")
    blob("p05i", "audit/P05/P05-I/v1/gate_receipt.json")

    output.mkdir(exist_ok=True)
    records = {
        "scope": scope_evidence,
        "occurrences": comparisons,
        "g1r_open": open_inputs,
        "changes": changes,
        "archives": archive_checks,
        "summary": {
            "owned": len(owned),
            "exact_domain": sum(r["same_domain"] for r in scope_evidence),
            "p04_v2_roles_checked": len(comparisons),
            "p04_v2_exact_role_and_uid": sum(r["p04_v2_present"] for r in comparisons),
            "p04x_reads_writes_checked": sum(r["p04x_present"] is not None for r in comparisons),
            "p04x_exact_reads_writes": sum(r["p04x_present"] is True for r in comparisons),
            "g1r_open": len(open_inputs),
            "roles": dict(Counter(r["role"] for r in comparisons)),
        },
        "qualification": "Structural scope only; instance authority, adaptation, R2 and D3 still open",
    }
    for name, payload in (
        ("upstream_checks.json", records),
        ("input_git.json", {"pins": PINS, "checked_blobs": list(sources.values())}),
    ):
        with (output / name).open("x", encoding="utf-8") as handle:
            json.dump(payload, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
    print(json.dumps(records["summary"]))


if __name__ == "__main__":
    main(*(Path(value) for value in sys.argv[1:]))
