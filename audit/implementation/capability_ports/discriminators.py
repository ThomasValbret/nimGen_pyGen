"""Reproduce the EXP-05 reference evidence against its pinned proof domains."""
from argparse import ArgumentParser
import gzip
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

DIRECTORY = Path(__file__).resolve().parent
ROOT = DIRECTORY.parents[2]
CONTRACT = json.loads((DIRECTORY / "contracts.json").read_bytes())
PINS = CONTRACT["source_pins"]


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args])


def verify_blob(pin):
    data = git("show", f'{pin["commit"]}:{pin["path"]}')
    require((len(data), sha256(data).hexdigest()) == (pin["bytes"], pin["sha256"]), pin["path"])
    return data


def pinned_json(name):
    return json.loads(verify_blob(PINS[name]))


def verify_publication(name, head):
    receipt = pinned_json(f"{name}_publication")
    verification = pinned_json(f"{name}_verification")
    commit, directory = receipt["commit"], receipt["path"]
    git("merge-base", "--is-ancestor", commit, head)
    for entry in receipt["files"]:
        verify_blob(entry | {"commit": commit, "path": f'{directory}/{entry["path"]}'})
    require(commit == verification.get("payload_commit", verification.get("commit")), name)
    require(len(receipt["files"]) == receipt["verified"] + 1, name)
    return commit, len(receipt["files"])


def verify_inputs():
    g5 = CONTRACT["g5"]
    g5_commit, g5_count = verify_publication("g5", g5["publication_head"])
    require(g5_commit == g5["commit"], "G5 seal")
    git("merge-base", "--is-ancestor", g5["publication_head"], "HEAD")
    historical = CONTRACT["historical_exp05"]
    old_commit, old_count = verify_publication("historical", historical["head"])
    historical_gate = pinned_json("historical_gate")
    require(historical_gate["execution"] == "NOT_STARTED" and historical_gate["arms_executed"] == 0,
            "historical EXP-05 contrast execution changed")
    historical_branch = pinned_json("historical_publication")["branch"]
    require(historical_branch == historical["branch"], historical_branch)

    for label, item in CONTRACT["predecessors"].items():
        git("merge-base", "--is-ancestor", item["head"], "HEAD")
        folder = Path("audit/implementation") / label
        receipt = json.loads(git("show", f'{item["head"]}:{folder}/receipt.json'))
        verification = json.loads(git("show", f'{item["head"]}:{folder}/publication-verification.json'))
        accepted = verification.get("verified_payload", verification.get("verified_commit"))
        git("merge-base", "--is-ancestor", accepted, item["head"])
        require(receipt["status"] == "ACCEPTED_REFERENCE_PROFILE", label)
        require(verification["status"] == "VERIFIED_FROM_INDEPENDENT_HTTPS_CHECKOUT", label)
        require(receipt["branch"] == verification["branch"] == item["branch"], label)
        subprocess.run(["sha256sum", "--quiet", "-c", str(folder / "manifest.sha256")], cwd=ROOT, check=True)

    sealed = {key: verify_blob(pin) for key, pin in CONTRACT["sealed_inputs"].items()}
    for key, pin in CONTRACT["sealed_inputs"].items():
        require((ROOT / pin["path"]).read_bytes() == sealed[key], key)
    manifest = {row["path"]: row for row in json.loads(sealed["manifest.json"])["files"]}
    for key in sealed.keys() - {"manifest.json"}:
        require(manifest[key]["sha256"] == CONTRACT["sealed_inputs"][key]["sha256"], key)
    lock = json.loads(sealed["input_lock.json"])
    dag = json.loads(sealed["implementation_dag.json"])
    task = next(row for row in dag["tasks"] if row["id"] == "EXP-05")
    require(task == CONTRACT["dag"], "EXP-05 DAG task")
    require([row["to"] for row in dag["hard_precedence"] if row["from"] == task["id"]]
            == CONTRACT["dag_consumers"], "DAG consumers")
    for proof in task["evidence"]:
        if isinstance(proof, dict):
            require(proof in lock["files"], proof["path"])
            verify_blob(proof)

    catalogue = {row["uid"]: row for row in map(json.loads, sealed["catalogue_selected.version.jsonl"].splitlines())}
    protected = {row["uid"] for row in map(json.loads, sealed["protected_individual_baseline.jsonl"].splitlines())}
    require(len(protected) == g5["protected_records"] and protected <= catalogue.keys(), "protected baseline")
    require(set(task["uids"]) <= catalogue.keys(), "DAG identities")
    decisions = {row["record_id"]: row for row in map(json.loads, sealed["decisions.jsonl"].splitlines())}
    for key in CONTRACT["scoped_decisions"]:
        require(decisions[key]["disposition"] == "RATIFIED_SCOPED", key)

    target = CONTRACT["selected_for_discrimination"]
    edge = next(row for row in map(json.loads, sealed["dependencies.jsonl"].splitlines())
                if row["edge_id"] == target["edge_id"])
    port = next(row for row in map(json.loads, sealed["ports.jsonl"].splitlines())
                if row["id"] == target["g5_port_id"])
    port_inventory = list(map(json.loads, verify_blob(PINS["open_ports"]).splitlines()))
    ports = [row for row in port_inventory if row["status"] == "OPEN"]
    require(len(ports) == len({row["uid"] for row in ports}) == 32, "P06 documentary UID count")
    other_ports = [row for row in port_inventory if row["status"] != "OPEN"]
    require([(row["uid"], row["status"]) for row in other_ports] ==
            [("p02:4480fbe28c4f44fd", "OPEN_PRODUCTION")], "P06 follow-on practice status")
    require(all(row["authority_key"] is None and row["binding"] is None
                and not row["enforce_runtime"] for row in ports), "P06 documentary status")
    require(port["definition"] == next(row for row in ports if row["uid"] == target["source_port_uid"]),
            "P06 → G5 port provenance")
    require((edge["from_uid"], edge["to_uid"]) == (port["definition"]["uid"], target["consumer_uid"]),
            "G5 edge endpoints")
    owner_path = ROOT / "audit/implementation/P11-ENGINE-01/instance_contracts.json"
    owner = json.loads(owner_path.read_bytes())
    registered = pinned_json("historical_preregistration")
    require(all(value is None for value in registered["required_instance_inputs"].values()),
            "check new experiment inputs against historical registration")
    return {
        "g5_file_count": g5_count, "predecessors": CONTRACT["predecessors"],
        "historical_file_count": old_count, "historical_payload": old_commit,
        "protected_records": len(protected), "open_documentary_ports": len(ports),
        "other_p06_ports": other_ports,
        "dag_uids": task["uids"], "edge": edge, "port": port,
        "owner_gate": owner_gate(port, owner),
    }


def owner_gate(port, owner):
    """Report available exact UID/port bindings without inferring them from related producers."""
    uid, port_id = port["definition"]["uid"], port["id"]
    matches = [
        row for row in owner["contracts"] if row["uid"] == uid and port_id in row["g5_port_ids"]
    ]
    open_port = port["instance_binding"] == "OPEN" and port["production_commit"] is None
    require(open_port and not matches, "owner evidence changed; re-evaluate the preregistered contrast")
    contrast = CONTRACT["owner_contrast"]
    require(contrast["instance"] is contrast["threshold"] is contrast["role"] is contrast["binding"] is None,
            "documentary route requires explicit open instance, threshold, role and binding")
    return {
        "condition": contrast["dag_condition"],
        "owner_profile": owner["profile"],
        "owner_contracts_checked": len(owner["contracts"]),
        "exact_owner_contract_matches": len(matches),
        "arms_executed": 0,
        "arms": {name: {"status": "NOT_RUN", "reason": reason} for name, reason in contrast["arms"].items()},
    }


def stage_replay_modules(directory):
    lock = pinned_json("p06_complement_lock")
    inventory = {row["path"]: row for row in lock["files"]}
    for name, pin in CONTRACT["replay_modules"].items():
        if name in {"campaign_variant.py", "run_delta.py"}:
            namespace = "work/scripts"
        elif name == "profile.py":
            namespace = "inputs/p06/scripts"
        else:
            namespace = "inputs/p05j"
        entry = inventory[f"{namespace}/{name}"]
        require((entry["bytes"], entry["sha256"]) == (pin["bytes"], pin["sha256"]), name)
        (directory / name).write_bytes(verify_blob(pin))


def replay_terminal():
    """Run only the terminal contrast from the existing P06 complement recipe."""
    prereg = pinned_json("p06_complement_spec")
    spec = pinned_json("p06_parent_spec")
    contrast = prereg["terminal"]
    frozen = CONTRACT["reference_replay"]
    require(prereg["profile"] == frozen["profile"] and contrast["horizons"] == frozen["horizons"]
            and contrast["scenarios"] == frozen["scenarios"]
            and {"off": contrast["control_factor"], "on": contrast["exposed_factor"]} == frozen["arms"],
            "P06 preregistration")
    corpus = {(row["scenario"], row["seed"]): row for row in
              map(json.loads, gzip.decompress(verify_blob(PINS["p06_parent_corpus"])).splitlines())}
    require(len(corpus) == 240, "P06 parent corpus")
    require(__debug__, "P06 replay uses assertions and requires Python without -O")
    with TemporaryDirectory(dir=ROOT.parent) as directory:
        stage_replay_modules(Path(directory))
        sys.path.insert(0, directory)
        try:
            from run_delta import terminal_trial
            from profile import canonical, crossing

            observations, trajectories, intervals, summary = terminal_trial(corpus, spec, contrast)
            witness = frozen["numeric_witness"]
            stock = {"remaining": witness["initial_remaining"], "elapsed": "0", "event_time": None}
            crossings = {arm: crossing(stock, witness["duration"], rate)
                         for arm, rate in frozen["arms"].items()}
        finally:
            sys.path.pop(0)
    require(observations == pinned_json("p06_paired"), "P06 paired result changed")
    for key, rows in (("p06_trace", intervals), ("p06_trajectories", trajectories)):
        raw = gzip.decompress(verify_blob(PINS[key]))
        require(raw == "".join(canonical(row) + "\n" for row in rows).encode("utf-8"), key)
    return {
        "profile": prereg["profile"], "scenarios": contrast["scenarios"], "seeds": spec["seeds"],
        "paired_trajectories": len(trajectories), "paired_endpoints": observations,
        "active_intervals": len(intervals), "summary": summary,
        "numeric_witness": {"input": witness, "crossings": crossings},
        "archived_products_reproduced": ["paired endpoints", "active intervals", "trajectories"],
    }


def learning_witnesses():
    """Carry P09 witnesses with their own threshold and occurrence identities."""
    return [
        {"variant": row["variant"], "practice": row["practice"], "parents": row["parents"],
         "right_at_effect": row["rights_at_effect"], "service": row["service"],
         "score": row["ledger"]["cells"]["score"], "seat": row["ledger"]["cells"]["seat"],
         "occurrences": sorted(row["ledger"]["committed"])}
        for row in pinned_json("p09_learning")
    ]


def collect():
    return {"inputs": verify_inputs(), "reference": replay_terminal(), "p09_learning": learning_witnesses()}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    path = parser.parse_args().out
    result = collect()
    with path.open("x", encoding="utf-8") as output:
        json.dump(result, output, ensure_ascii=False, indent=2, sort_keys=True)
        output.write("\n")
