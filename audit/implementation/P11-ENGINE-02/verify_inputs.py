"""Run from the repository root with PYTHONPATH=. and the historical Git objects."""
import ast
import hashlib
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from worldfit._p08_store import Store
from worldfit.world_boundary import ENGAGEMENTS
from worldfit.world_circuits import ACTIVITY, INVENTORY, SKILL
from worldfit.world_ports import CUSTODY, POSITION

G5 = Path("audit/evidence/lh-run-P11-v1-2026-12-21")
BASE = "6e7de2d4e9dc362142926db4a9a338eafb815977"
HERE = Path(__file__).parent
TASK = "P11-ENGINE-02"


def git(*args):
    return subprocess.check_output(["git", *args])


def require(ok, label):
    if not ok:
        raise ValueError(label)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def rows(name):
    with (G5 / (name + ".jsonl")).open() as stream:
        return list(map(json.loads, stream))


# P08 v2 scripts/workload.py, preserved verbatim and checked below.
def operation(path, value):
    return ["set", path, value]


def ledger_operations(root, row):
    """Derive writes from the committed business command and its assigned values."""
    out = row["after"]
    fields = [operation(root + ["now"], out["now"])]
    if row["operation"] == "transfer":
        fields.extend(operation(root + ["cells", key], out["cells"][key]) for key in sorted(row["owners"]))
        fields.append(operation(root + ["authority_transfers"], out["authority_transfers"]))
    else:
        fields.extend(operation(root + ["cells", key], out["cells"][key])
                      for key in sorted(row["proposal"]["updates"]))
        occurrence = row["proposal"]["occurrence"]
        fields.append(operation(root + ["committed", occurrence], out["committed"][occurrence]))
        if add := row["keywords"].get("add"):
            fields.append(operation(root + ["pending", add["id"]], out["pending"][add["id"]]))
        if finish := row["keywords"].get("finish"):
            fields.append(["del", root + ["pending", finish]])
    return fields


def replay(market, period):
    commands = market["commands"]
    with TemporaryDirectory() as directory:
        path = Path(directory) / "p09.sqlite"
        db = Store(path, create=True, initial=commands[0]["before"], period=period)
        refusals = []
        try:
            for row in commands:
                args = (row["id"], row["before"], row["after"], row["time"][0], row["fact"])
                ops = ledger_operations([], row) if period != 1 else None
                if row["operation"] == "transfer" and ops:
                    head = db.head()
                    try:
                        db.append(*args, operations=ops[:1])
                    except ValueError as exc:
                        require("business delta" in str(exc) and db.head() == head, "partial transfer")
                        refusals.append(str(exc))
                    else:
                        raise ValueError("partial transfer accepted")
                require(db.append(*args, operations=ops) == "committed", row["id"])
                if row["operation"] == "transfer":
                    db.close()
                    db = Store(path)
                    restored = db.restore()
                    require(restored == row["after"] and list(restored["pending"]) == ["settle:o1"],
                            "pending across transfer")
                    require([restored["cells"][k]["epoch"] for k in ("book", "transport")] == [1, 1],
                            "joint epoch")
                    require(db.append(*args, operations=ops) == "duplicate", "retry")
                    head = db.head()
                    try:
                        db.append(*args[:4], args[4] | {"changed_request": True}, operations=ops)
                    except ValueError as exc:
                        require("conflicting occurrence" in str(exc) and db.head() == head, "conflict")
                        refusals.append(str(exc))
                    else:
                        raise ValueError("conflict accepted")
            require(db.verify_archive() == len(commands), "prefix")
            require(list(db.head()) == market["durable"][int(period != 1)]["head"], "P09 head")
            final_head = db.head()
            db.compact()
            require(db.restore() == commands[-1]["after"], "compaction")
            return dict(period=period, head=final_head, refusals=refusals,
                        pending_at_cut=restored["pending"], epochs=[1, 1])
        finally:
            db.close()



def main():
    report = {"base": BASE, "predecessors": {}, "sources": {}}
    refs = {ref: sha for sha, ref in (line.split() for line in
            (HERE / "remote-refs-before.tsv").read_text().splitlines())}
    require(refs["refs/heads/audit/lh-impl-P11-ENGINE-01-v1"] == BASE, "base")
    for number in ("00", "01"):
        name = "P11-ENGINE-" + number
        root = HERE.with_name(name)
        ref = refs["refs/heads/audit/lh-impl-" + name + "-v1"]
        git("merge-base", "--is-ancestor", ref, "HEAD")
        pub = json.loads((root / "publication-verification.json").read_bytes())
        payload = pub.get("verified_payload", pub.get("verified_commit"))
        require(git("rev-parse", ref + "^").decode().strip() == payload, name)
        require(pub["status"] == "VERIFIED_FROM_INDEPENDENT_HTTPS_CHECKOUT", name)
        require(json.loads((root / "receipt.json").read_bytes())["status"] == "ACCEPTED_REFERENCE_PROFILE", name)
        git("diff", "--exit-code", ref, "--", str(root))
        entries = (root / "manifest.sha256").read_text().splitlines()
        for line in entries:
            sha, path = line.split(maxsplit=1)
            require(digest(git("show", ref + ":" + path)) == sha, path)
        report["predecessors"][name] = dict(head=ref, payload=payload, entries=len(entries))
    git("diff", "--exit-code", BASE, "--", str(G5), "audit/orchestrator-receipts")
    lock = json.loads((G5 / "input_lock.json").read_bytes())
    for item in json.loads((G5 / "manifest.json").read_bytes())["files"]:
        require(digest((G5 / item["path"]).read_bytes()) == item["sha256"], item["path"])
    dag = json.loads((G5 / "implementation_dag.json").read_bytes())
    task = next(t for t in dag["tasks"] if t["id"] == TASK)
    require(task["requires"] == ["P11-ENGINE-01"] and task["uids"] ==
            [ENGAGEMENTS, CUSTODY, POSITION, INVENTORY, ACTIVITY, SKILL], "DAG")
    report["dag"] = task
    report["sealed"] = {name: digest((G5 / name).read_bytes()) for name in (
        "manifest.json", "input_lock.json", "catalogue_selected.version.jsonl", "ports.jsonl",
        "decisions.jsonl", "implementation_dag.json", "protected_individual_baseline.jsonl")}
    report["consumers"] = [t["id"] for t in dag["tasks"] if TASK in t["requires"]]
    report["protected"] = len(rows("protected_individual_baseline"))
    require(report["protected"] == 158, "protected")
    catalog = {r["uid"]: r for r in rows("catalogue_selected.version")}
    authorities = {r["uid"]: r for r in rows("authority_contracts")}
    ports = rows("ports")
    report["contracts"] = [
        dict(uid=uid, label=catalog[uid]["label"], selection=catalog[uid]["selection"]["status"],
             authority=authorities.get(uid), selection_basis=catalog[uid]["selection"]["basis"],
             decisions=catalog[uid]["decisions_applied_in_scope"], ports=sorted(p["id"] for p in ports
             if p["definition"].get("uid") == uid)) for uid in task["uids"]]
    report["decisions"] = [r for r in rows("decisions") if r["record_id"] in
                           {"P10/v1:G4-D01", "P10/v1:G4-D02", "P10/v1:G4-D03"}]
    require(len(report["decisions"]) == 3, "G4")

    def source(pin, path):
        commit, prefix = lock["pins"][pin] if pin != "p08_source" else (
            "f03a36b607c3efd380147104cb0ae470e6391ff9", "audit/evidence/lh-run-P08-v2-2026-12-19/")
        raw = git("show", commit + ":" + prefix + path)
        if pin != "p08_source":
            publication = "audit/orchestrator-receipts/" + prefix.rstrip("/").split("lh-run-")[1]
            receipt = json.loads(git("show", commit + ":" + publication + "/publication_receipt.json"))
            entry = next(r for r in receipt["files"] if r["path"] == path)
            require(digest(raw) == entry["sha256"] and receipt["path"] + "/" == prefix, path)
        report["sources"][prefix + path] = dict(commit=commit, sha256=digest(raw))
        return raw

    workload = source("p08_source", "scripts/workload.py").decode()
    require(workload[workload.index("def operation("):workload.index("def clocked(")] in
            Path(__file__).read_text(), "P08 operations")
    source("p05j", "scripts/circuits.py")
    learning = source("p05j", "data/reference/b.py")
    profile = source("p06", "scripts/profile.py").decode().replace("    import b\n", "").replace("b.learn(", "learn(")

    def definition(code, name):
        return ast.dump(next(n for n in ast.parse(code).body if getattr(n, "name", "") == name))

    module = Path("worldfit/world_circuits.py").read_bytes()
    for name in ("learn", "Skill", "Seat", "practice"):
        require(definition(module, name) == definition(learning if name == "learn" else profile, name), name)
    report["verified_reference_definitions"] = ["B.learn", "P06.Skill", "P06.Seat", "P06.practice"]
    source("p09", "scripts/campaign.py")
    source("p09", "counterexamples.jsonl")
    market, learning, scheduler = [json.loads(source("p09", "evidence/raw/" + key + ".json"))
                                   for key in ("market", "learning", "scheduler")]
    require([r["state"].get("arrival") for r in market["direct"]] == [5, 5, 4, None], "arrival")
    report["market_replay"] = [replay(market, period) for period in (1, 16)]
    report["learning_oracle"] = {r["variant"]: [r["practice"], r["ledger"]["cells"]["score"]["value"]]
                                 for r in learning}
    require(report["learning_oracle"] == {"valid": ["completed", "2/3"], "stale": ["stale_skill", 0.5],
            "absent": ["new_enrollment_required", 0.5], "revoked": ["practice_unavailable", 0.5]}, "learning")
    pairs = [(r["state_hash"], r["trace_hash"]) for r in scheduler]
    require(len(pairs) == 12 and all(pairs[i] == pairs[i+1] == pairs[i+2] for i in range(0, 12, 4))
            and any(pairs[i][1] != pairs[i+3][1] for i in range(0, 12, 4)), "scheduler")
    report["scheduler_archived_state_trace"] = pairs
    print(json.dumps(report, indent=2, sort_keys=True, ensure_ascii=False))


if __name__ == "__main__":
    main()
