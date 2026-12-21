"""Verify the sealed EXP-03 inputs and the composition of its integration base."""

import ast
import hashlib
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).parent
G5 = Path("audit/evidence/lh-run-P11-v1-2026-12-21")
SEALED = "218da050bf0c65ccf1afaca51d7c3493fe75d5c0"
PUBLICATION = "d001dfc5dcea3b9fc9e65d136f21263cba75c64e"
BASE = "6061a485a1e9dc7f772d4b6c46414b5edef25680"
PREFLIGHT = "cb0e03b7703cc15c1a7c723e0446414577206ab7"
PREFLIGHT_PATH = "audit/evidence/lh-run-P05-G-EXP-03-v1-2026-12-21"
PREDECESSORS = (
    ("P11-ENGINE-01", "6e7de2d4e9dc362142926db4a9a338eafb815977", "P11-ENGINE-01", "receipt.json"),
    ("P11-ENGINE-02", "56495500d10a96e55eb1a3aec86676d25e330a04", "P11-ENGINE-02", "replay_receipt.json"),
    ("META-01", "00c9fabb3fb8f773d9603af86c5ab45123f4faa3", "civil_sequence", "acceptance_receipt.json"),
    ("META-02", "df89772fefa153514335cd018df6933a45f020b6", "civil_jurisdiction", "acceptance_receipt.json"),
)
PORT_NAMES = {"G.process", "G.right", "G.notify", "C.receive", "Xp.report", "D.activity"}


def git(*args):
    return subprocess.check_output(["git", *args])


def show(revision, path):
    return git("show", f"{revision}:{path}")


def require(condition, label):
    if not condition:
        raise ValueError(label)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def verify_blob(raw, entry):
    require(len(raw) == entry["bytes"] and sha(raw) == entry["sha256"], entry["path"])


def verify_predecessors():
    result = []
    for name, head, directory, receipt_name in PREDECESSORS:
        root = f"audit/implementation/{directory}"
        acceptance_raw = show(head, f"{root}/{receipt_name}")
        publication_raw = show(head, f"{root}/publication-verification.json")
        acceptance = json.loads(acceptance_raw)
        publication = json.loads(publication_raw)
        require(acceptance["task"] == publication["task"] == name, name)
        require(acceptance["status"] == "ACCEPTED_REFERENCE_PROFILE", name)
        require(publication["status"] == "VERIFIED_FROM_INDEPENDENT_HTTPS_CHECKOUT", name)
        payload = publication.get("verified_payload") or publication["verified_commit"]
        git("merge-base", "--is-ancestor", payload, head)
        git("merge-base", "--is-ancestor", head, BASE)
        manifest = show(head, f"{root}/manifest.sha256").decode().splitlines()
        for line in manifest:
            expected, path = line.split(maxsplit=1)
            raw = show(head, path)
            require(sha(raw) == expected, path)
            # ENGINE-02 delivered a subsequent version of the shared owner API.
            if path == "worldfit/world_ports.py" and name == "P11-ENGINE-01":
                continue
            require(raw == show(BASE, path) == Path(path).read_bytes(), path)
        result.append({"task": name, "branch": publication["branch"], "head": head, "payload": payload,
                       "receipt": f"{root}/{receipt_name}", "receipt_sha256": sha(acceptance_raw),
                       "publication": f"{root}/publication-verification.json",
                       "publication_sha256": sha(publication_raw), "manifest_entries": len(manifest)})
    return result


def verify_reference_functions(commit, root, locked):
    new = ast.parse(Path("worldfit/_p05j_civil_return.py").read_text())
    output = {}
    for name, symbols in (("c.py", {"Receipt", "evidence_accept"}), ("xp.py", {"permission"})):
        path = f"{root}/data/reference/{name}"
        raw = show(commit, path)
        verify_blob(raw, locked[(commit, path)])
        old = ast.parse(raw.decode())
        for symbol in sorted(symbols):
            old_node = next(n for n in old.body if getattr(n, "name", None) == symbol)
            new_node = next(n for n in new.body if getattr(n, "name", None) == symbol)
            require(ast.dump(old_node) == ast.dump(new_node), symbol)
        output[path] = {"symbols": sorted(symbols), "sha256": sha(raw)}
    return output


def archive_tick(stamp):
    tick, remainder = divmod(stamp[0], 1_000_000)
    require(remainder == 0, "source tick conversion")
    return tick


def main():
    receipt_raw = show(PUBLICATION, "audit/orchestrator-receipts/P11-v1-2026-12-21/publication_receipt.json")
    receipt = json.loads(receipt_raw)
    require(receipt["commit"] == SEALED and receipt["path"] == G5.as_posix(), "G5 receipt")
    manifest = json.loads((G5 / "manifest.json").read_text())["files"]
    require(len(manifest) == receipt["verified"] and
            {entry["path"] for entry in receipt["files"]} == {"manifest.json", *(e["path"] for e in manifest)},
            "G5 receipt coverage")
    for entry in receipt["files"]:
        path = G5 / entry["path"]
        verify_blob(path.read_bytes(), entry)
        require(path.read_bytes() == show(SEALED, path), str(path))

    lock = json.loads((G5 / "input_lock.json").read_text())
    locked = {(r["commit"], r["path"]): r for r in lock["files"]}
    dag = json.loads((G5 / "implementation_dag.json").read_text())
    task = next(t for t in dag["tasks"] if t["id"] == "EXP-03")
    consumers = [edge["to"] for edge in dag["hard_precedence"] if edge["from"] == task["id"]]
    require(set(task["requires"]) == {p[0] for p in PREDECESSORS}, "DAG prerequisites")
    require(task["git"] == "audit/lh-impl-P11-EXP-03-v1" and consumers == ["P11-ENGINE-04"], "DAG destinations")

    catalogue = {}
    for line in (G5 / "catalogue_selected.version.jsonl").open(encoding="utf-8"):
        row = json.loads(line)
        if row["uid"] in set(task["uids"]) | {"p02:08a96af393fe8de0", "p02:1ec40e040c798896"}:
            catalogue[row["uid"]] = {"label": row["label"], "version": row["version"],
                                      "selection": row["selection"]}
    require(set(task["uids"]) <= catalogue.keys(), "DAG UIDs in catalogue")
    port_rows = {}
    for line in (G5 / "ports.jsonl").open(encoding="utf-8"):
        row = json.loads(line)
        if row["definition"].get("node") in PORT_NAMES:
            port_rows[row["definition"]["node"]] = row
    require(port_rows.keys() == PORT_NAMES, "G5 civil port coverage")

    records = [json.loads(line) for line in (G5 / "decisions.jsonl").open(encoding="utf-8")]
    decision = next(r for r in records if r.get("local_id") == "P09-v1-R01")
    require(decision["disposition"] == "MAINTAIN_CANDIDATE" and
            decision["g5_application"] == "PRESERVE_SOURCE", "P09 civil decision")
    require(all(row["instance_binding"] == "OPEN_PRODUCTION" and row["production_commit"] is None
                for row in port_rows.values()), "G5 production bindings")

    open_ports, prior = [entry for entry in task["evidence"] if isinstance(entry, dict)]
    for entry in (open_ports, prior):
        require(entry == locked[(entry["commit"], entry["path"])], "locked DAG evidence")
        verify_blob(show(entry["commit"], entry["path"]), entry)
    p05_root = str(Path(open_ports["path"]).parent)
    mandates = [json.loads(line) for line in show(open_ports["commit"], open_ports["path"]).splitlines()
                if b"OPEN" in line and any(uid.encode() in line for uid in task["uids"])]
    require(mandates, "open bindings")
    refs = verify_reference_functions(open_ports["commit"], p05_root, locked)

    prior_civil = json.loads(show(prior["commit"], prior["path"]))
    known = prior_civil["p07_allowed"]
    source_uid = f"{prior['commit']}:{prior['path']}#/p07_allowed"
    source = {"source_uid": source_uid, "case_uid": "case", "decision": known["decision"],
              "effect": known["effect"], "recipient_uid": known["receipt"]["receiver"],
              "decision_uid": next(iter(known["decision"]["committed"])),
              "effect_uid": known["receipt"]["origin"], "due_tick": known["receipt"]["due_tick"],
              "decision_tick": archive_tick(known["decision"]["now"]),
              "effect_tick": archive_tick(known["effect"]["now"])}
    require(json.loads((HERE / "source-prefix.json").read_text()) == source, "archived civil prefix")
    receipt_preflight = json.loads(show(PREFLIGHT, "audit/orchestrator-receipts/EXP-03-v1/publication_receipt.json"))
    require(receipt_preflight["path"] == PREFLIGHT_PATH, "previous publication path")
    for entry in receipt_preflight["files"]:
        verify_blob(show(receipt_preflight["commit"], f"{PREFLIGHT_PATH}/{entry['path']}"), entry)
    gate = json.loads(show(PREFLIGHT, f"{PREFLIGHT_PATH}/gate_receipt.json"))
    require(gate["execution"] == "NOT_RUN" and gate["arms_run"] == 0, "previous EXP-03 result")

    return {"task": task, "consumers": consumers, "integration_base": BASE,
            "sealed_G5": SEALED, "G5_publication": PUBLICATION, "G5_files_checked": len(receipt["files"]),
            "G5_receipt_sha256": sha(receipt_raw), "predecessors": verify_predecessors(),
            "catalogue": catalogue, "port_rows": port_rows,
            "civil_decision": decision, "matching_open_port_count": len(mandates),
            "reference_predicates": refs, "prior_exp03": {"head": PREFLIGHT, "gate": gate}}


if __name__ == "__main__":
    print(json.dumps(main(), indent=2, ensure_ascii=False, sort_keys=True))
