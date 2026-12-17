"""CLI Lost Humanity. Aucun enchaînement automatique."""

import argparse
import json
import subprocess
import sys
from pathlib import Path

import core
import delivery
import transfer


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)

    def add(name, *args):
        sub = commands.add_parser(name)
        for arg in args:
            sub.add_argument(
                arg,
                type=Path
                if arg in ("out", "file", "spec", "origin", "receipt")
                else str,
            )
        return sub

    add("discover")
    plan = add("plan")
    plan.add_argument("job", nargs="?", choices=core.JOBS)
    plan.add_argument("--route", choices=core.CAT["routes"])
    add("recover", "out")
    add("prepare", "spec", "out")
    add("verify-inputs", "out").add_argument("--opened", type=Path)
    add("import-report", "file", "origin", "out")
    add("run", "spec", "approval", "out")
    add("handoff", "out", "job", "status")
    add("seal", "out", "job")
    add("review", "out")
    add("publish", "out", "branch", "approval", "receipt")
    add("verify-publication", "receipt")
    a = parser.parse_args()
    action = a.action
    if action == "plan":
        return {
            k: steps
            for k in ([a.job] if a.job else core.JOBS)
            if (steps := core.plan(k, a.route))
        }
    if action == "discover":
        return core.discover()
    if action == "recover":
        return core.recover(a.out)
    if action == "prepare":
        return transfer.prepare(core.read(a.spec), a.out)
    if action == "verify-inputs":
        return transfer.verify_inputs(a.out, core.read(a.opened) if a.opened else None)
    if action == "import-report":
        return transfer.import_report(a.file, core.read(a.origin), a.out)
    if action == "run":
        return delivery.run(a.spec, a.approval, a.out)
    if action == "handoff":
        return delivery.handoff(a.out, a.job, a.status)
    if action == "seal":
        return delivery.seal(a.out, a.job)
    if action == "review":
        rows = core.inventory(a.out)
        return {"files": rows, "approval": delivery.bundle_hash(rows)}
    if action == "publish":
        core.require(
            not a.receipt.exists() and a.receipt.parent.is_dir(), "Destination du reçu"
        )
        result = delivery.publish(a.out, a.branch, a.approval)
        core.save(a.receipt, result)
        return result["url"]
    if action == "verify-publication":
        receipt = core.read(a.receipt)
        return delivery.verify_publication(
            receipt["commit"], receipt["path"], receipt["files"]
        )["verified"]


if __name__ == "__main__":
    try:
        print(json.dumps(main(), indent=2, ensure_ascii=False))
    except (
        ValueError,
        KeyError,
        OSError,
        subprocess.SubprocessError,
        TypeError,
    ) as exc:
        sys.exit(f"Erreur : {exc}")
