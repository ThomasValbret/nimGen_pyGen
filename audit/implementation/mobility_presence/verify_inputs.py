"""Re-read EXP-04's locked inputs and compare the historical E balances."""

from hashlib import sha256
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from worldfit.mobility_presence import mobility_balance
from worldfit.world_boundary import Authority, Interval
from worldfit.world_ports import Port, WorldPorts


def git(*args):
    return subprocess.check_output(["git", *args])


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def verified_blob(entry):
    raw = git("show", f'{entry["commit"]}:{entry["path"]}')
    require((len(raw), sha256(raw).hexdigest()) == (entry["bytes"], entry["sha256"]), entry["path"])
    return raw


def verify_publication(entry):
    receipt = json.loads(verified_blob(entry))
    for file in receipt["files"]:
        verified_blob(file | {"commit": receipt["commit"], "path": f'{receipt["path"]}/{file["path"]}'})
    return receipt, len(receipt["files"])


def read_lines(path):
    return [json.loads(line) for line in path.read_bytes().splitlines()]


def historical_balances(raw):
    """Read the P09 landed and settled E states without executing an establishment."""
    proof = json.loads(raw)
    results = {}
    owners = (Authority("E", "E", "P09:archive", Interval(0, 100)),)
    with TemporaryDirectory() as directory:
        for phase in ("landed", "settled"):
            port = Port("E", "E", "P09:readback", None, {
                "population": proof[phase], "transport_keys": {}, "applied": {}, "active_departures": {},
            })
            with WorldPorts.create(Path(directory) / f"{phase}.sqlite", world_uid="P09:readback",
                                   authorities=owners, ports=(port,)) as world:
                results[phase] = mobility_balance(world, "E")
    landed, settled = results["landed"], results["settled"]
    require(landed["present"] == settled["present"] == {"N": ["r2"], "S": ["r1"]}, "historical presence")
    require(landed["residences"]["N"]["people"] == ["r1", "r2"]
            and settled["residences"]["N"]["people"] == ["r2"]
            and settled["residences"]["S"]["people"] == ["r1"], "historical residence")
    require({site: {key: settled["residences"][site][key] for key in expected}
             for site, expected in proof["residence"].items()} == proof["residence"], "historical ledgers")
    require(all(row["physical_residual"] == 0 and row["world"] == 2 for row in results.values()),
            "historical population")
    return results


def main():
    directory = Path(__file__).parent
    contract = json.loads((directory / "contracts.json").read_bytes())
    g5 = contract["g5"]
    root = Path(g5["path"])
    git("merge-base", "--is-ancestor", g5["seal"], g5["publication"])
    git("merge-base", "--is-ancestor", g5["publication"], "HEAD")
    git("merge-base", "--is-ancestor", contract["predecessors"]["P11-ENGINE-00"]["head"],
        contract["integration_base"])

    for entry in g5["files"]:
        require(Path(entry["path"]).read_bytes() == verified_blob(entry), entry["path"])
    sealed_receipt, sealed_count = verify_publication(g5["receipt"])
    require(sealed_receipt["commit"] == g5["seal"], "sealed G5 receipt revision")
    for predecessor in contract["predecessors"].values():
        git("merge-base", "--is-ancestor", predecessor["head"], "HEAD")
        for entry in (predecessor["receipt"], predecessor["publication"]):
            require(Path(entry["path"]).read_bytes() == verified_blob(entry), entry["path"])
        acceptance = json.loads(verified_blob(predecessor["receipt"]))
        publication = json.loads(verified_blob(predecessor["publication"]))
        require(acceptance["status"] == "ACCEPTED_REFERENCE_PROFILE", predecessor["head"])
        require(publication["status"] == "VERIFIED_FROM_INDEPENDENT_HTTPS_CHECKOUT"
                and publication["branch"] == predecessor["branch"], predecessor["head"])
        payload = publication.get("verified_payload") or publication["verified_commit"]
        git("merge-base", "--is-ancestor", payload, predecessor["head"])
        if "tree" in publication:
            require(git("rev-parse", f"{payload}^{{tree}}").decode().strip() == publication["tree"], payload)
        subprocess.run(["sha256sum", "--quiet", "-c",
                        str(Path(predecessor["receipt"]["path"]).with_name("manifest.sha256"))], check=True)

    source_data = {name: verified_blob(entry) for name, entry in contract["reference_sources"].items()}
    for name in ("ENGINE-00_store", "ENGINE-01_ports", "ENGINE-01_E", "ENGINE-01_G", "ENGINE-01_H"):
        require(Path(contract["reference_sources"][name]["path"]).read_bytes() == source_data[name], name)
    publications = {key: verify_publication(entry)
                    for key, entry in contract["historical_publications"].items()}
    preflight, preflight_count = publications["P05-EH-EXP-04"]
    readback = json.loads(source_data["preflight_verification"])
    gate = json.loads(source_data["preflight_gate"])
    require(readback["payload"] == preflight["commit"]
            and readback["verified_manifest_entries"] == preflight["verified"] == preflight_count - 1
            and any(row["path"] == "manifest.json" for row in preflight["files"]),
            "historical EXP-04 publication")
    require(gate["scientific_execution"] == "NOT_STARTED" and gate["g4_class"] == "BLOCKS_ACTIVATION",
            "historical EXP-04 execution scope")
    require(gate["blocking_prerequisites"] == [row["id"] for row in contract["instance_boundaries"]],
            "P1–P4 premises")
    require(json.loads(source_data["G_dependencies"])["authority_instance"] == "OPEN", "G instance authority")

    tasks = json.loads((root / "implementation_dag.json").read_bytes())["tasks"]
    task = next(item for item in tasks if item["id"] == "EXP-04")
    require(task == contract["dag"], "EXP-04 task")
    require(contract["consumers"] == [item["id"] for item in tasks if task["id"] in item["requires"]],
            "DAG consumers")
    input_lock = json.loads((root / "input_lock.json").read_bytes())["files"]
    dated_proofs = [entry for entry in task["evidence"] if isinstance(entry, dict)]
    for entry in dated_proofs:
        require(any(all(locked[key] == value for key, value in entry.items()) for locked in input_lock),
                "input_lock: " + entry["path"])
    historical_population, _ = map(verified_blob, dated_proofs)

    selected = {row["uid"]: row for row in read_lines(root / "catalogue_selected.version.jsonl")}
    authorities = {row["uid"]: row for row in read_lines(root / "authority_contracts.jsonl")}
    protected = {row["uid"] for row in read_lines(root / "protected_individual_baseline.jsonl")}
    ports = read_lines(root / "ports.jsonl")
    decisions = {row["record_id"]: row for row in read_lines(root / "decisions.jsonl")}
    require(len(protected) == contract["protected_count"] == 158, "protected records")
    require(task["uids"] == [row["uid"] for row in contract["uid_contracts"]], "canonical UIDs")
    for row in contract["uid_contracts"]:
        uid = row["uid"]
        auth = authorities.get(uid, {})
        require(row["label"] == selected[uid]["label"]
                and row["selection"] == selected[uid]["selection"]["status"]
                and row["protected"] == (uid in protected)
                and row["production_owner"] is auth.get("production_owner") is None
                and row["bounded_ports"] == auth.get("instance_bindings", [])
                and row["g5_ports"] == sorted(port["id"] for port in ports if port["definition"].get("uid") == uid),
                uid)
    for row in contract["scoped_decisions"]:
        require(all(decisions[row["record_id"]].get(key) == value for key, value in row.items()),
                row["record_id"])
    print(json.dumps({
        "status": "PASS",
        "sealed_publication_files": sealed_count,
        "historical_publication_files": {name: count for name, (_, count) in publications.items()},
        "source_pins": len(source_data),
        "protected_records": len(protected),
        "dag_uids": len(task["uids"]),
        "historic_P09_E_readback": historical_balances(historical_population),
    }, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
