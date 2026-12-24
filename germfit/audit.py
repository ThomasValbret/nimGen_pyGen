"""G0 admission gate. Standard library only; never certifies human fun.

The legacy tree is checked against the pinned main snapshot. The new G0 test
file and Python bytecode caches are excluded from that *legacy* projection.
New code is pinned separately by the publication receipt. No historical
simulation campaign or performance benchmark is executed by this module.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import platform
import stat
import sys
from typing import Any

BASE_COMMIT = "9307df90f0258ccb39aae0e8c9f38f76b7b0dd29"
BASE_TREE = "bddc84fcaa8809e6c60ca6a33408b52606d9ab38"
BASE_ROOTS = {'.gitignore': '32ced561ac9485f079a71e725481562fd122b56a',
 'LICENSE': 'c27139438a8e2145f83e7e71c3781ebcad31535c',
 'README.md': 'db4eb9a4ec2554020ee5507942194dd8ac2fb8a4',
 'artifacts': '2cfe503ff16016f7a06118ff883ac60ca1c94723',
 'audit_individu.py': '49871f25d6691aa90033f9459d8508069f848538',
 'audit_social.py': '0e76b828eca1f5b86ab63f4ea48f218dca655117',
 'data': 'd95b6fe6723f8263b1f3eb7e04b9aea470463f3d',
 'docs': '37f491f20cfe2765f8ce12ea8c51a330e5353c77',
 'examples': '3c83cfa7bd214f76c67c38dcb5e7a2c48247ee9d',
 'make_game_delivery.py': '6a69cc0de4e40257f49e61e6d75147bb2352f9ca',
 'pyproject.toml': '0c236edc6d6ec7b874c2fc6937e73300752edd50',
 'recipes': 'b51fa4efde1dfd2d18481b0e466ca64fa603273a',
 'results': 'bd139ffbd874467b3aaa622ab6461d581b32ef5b',
 'tests': '013d1c2a430df1d27f5faaab7172d36cd60f45fc',
 'verify_delivery.py': 'c864940eccff6877553be32bb144122b74450a48',
 'worldfit': '9e09f3edb9da6741a3c5af088080ef434e67547c'}
ROOT = Path(__file__).resolve().parents[1]
NEW_TEST = "tests/test_germes_g0.py"
OPEN_GATES = (
    "P07_ENGINE03_WORLD_BOUNDARY_INTEGRATION_NOT_EXECUTED",
    "TOWN_166_BROWSER_SQLITE_INTEGRATION_NOT_EXECUTED",
    "GERMES_CONTRACT_PROGRAM_ROBOTS_NOT_IMPLEMENTED",
    "HUMAN_PLAYTEST_NOT_RUN",
)


def canonical(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")


def object_id(kind: str, payload: bytes) -> str:
    return hashlib.sha1(kind.encode("ascii") + b" " +
                        str(len(payload)).encode("ascii") + b"\0" + payload).hexdigest()


def tree_id(entries: list[tuple[str, str, str]]) -> str:
    ordered = sorted(entries, key=lambda e: (e[1] + ("/" if e[0] == "40000" else "")).encode("utf-8"))
    body = b"".join(mode.encode("ascii") + b" " + name.encode("utf-8") + b"\0" +
                    bytes.fromhex(sha) for mode, name, sha in ordered)
    return object_id("tree", body)


def _legacy_object(path: Path, root: Path) -> tuple[str, str, int]:
    mode = path.lstat().st_mode
    if stat.S_ISLNK(mode):
        raise ValueError(f"Symlink refused in legacy snapshot: {path.relative_to(root)}")
    if stat.S_ISDIR(mode):
        children = []
        count = 0
        for child in path.iterdir():
            rel = child.relative_to(root).as_posix()
            if child.name == "__pycache__" or rel == NEW_TEST:
                continue
            c_mode, c_sha, c_count = _legacy_object(child, root)
            children.append((c_mode, child.name, c_sha))
            count += c_count
        return "40000", tree_id(children), count
    if not stat.S_ISREG(mode):
        raise ValueError(f"Non-regular legacy file: {path.relative_to(root)}")
    return ("100755" if mode & 0o111 else "100644", object_id("blob", path.read_bytes()), 1)


def check_legacy(root: Path = ROOT) -> dict[str, Any]:
    root = Path(root).resolve()
    rows = []
    entries = []
    count = 0
    for name, expected in BASE_ROOTS.items():
        try:
            mode, actual, files = _legacy_object(root / name, root)
            entries.append((mode, name, actual))
            count += files
            rows.append({"path": name, "expected": expected, "actual": actual,
                         "status": "KEEP" if actual == expected else "CHANGED"})
        except (OSError, ValueError) as error:
            rows.append({"path": name, "expected": expected, "actual": None,
                         "status": "UNAVAILABLE", "error": str(error)})
    actual_tree = tree_id(entries) if len(entries) == len(BASE_ROOTS) else None
    passed = actual_tree == BASE_TREE and all(row["status"] == "KEEP" for row in rows)
    return {"status": "PASS" if passed else "FAIL", "reference_commit": BASE_COMMIT,
            "expected_legacy_tree": BASE_TREE, "actual_legacy_tree": actual_tree,
            "legacy_files_checked": count, "roots": rows,
            "projection_exclusions": [NEW_TEST, "__pycache__ directories"],
            "scope": "COMPLETE_PINNED_MAIN_CONTENT_NOT_GIT_HISTORY_OR_NEW_CODE"}


def check_historical_campaign(root: Path = ROOT) -> dict[str, Any]:
    root = Path(root).resolve()
    rel = "results/social/release/campaign/campaign.json"
    try:
        raw = (root / rel).read_bytes()
        report = json.loads(raw)
        references = report.get("source_files")
        if not isinstance(references, dict) or not references:
            raise ValueError("Missing historical source manifest")
        mismatches = []
        for name, expected in references.items():
            p = (root / name).resolve()
            if not p.is_relative_to(root):
                raise ValueError("Historical source path escapes repository")
            if hashlib.sha256(p.read_bytes()).hexdigest() != expected:
                mismatches.append(name)
        passed = report.get("status") == "PASS" and not mismatches
        return {"status": "KEEP" if passed else "FAIL", "execution": "REUSED_NOT_RERUN",
                "source": rel, "source_sha256": hashlib.sha256(raw).hexdigest(),
                "checks_passed_historical": report.get("checks_passed"),
                "checks_total_historical": report.get("checks_total"),
                "source_mismatches": mismatches}
    except (OSError, ValueError, TypeError) as error:
        return {"status": "FAIL", "execution": "NOT_RERUN", "error": str(error)}


def compatibility_smoke(seed: str) -> dict[str, Any]:
    """New synthetic compatibility test, not a colony or a human playtest."""
    from worldfit.social_life import SocialWorld, create_social_world
    world = create_social_world(seed=seed, config={"initial_inputs": []})
    actor = "person-0001"
    before = canonical(world.snapshot())
    world.observer_events(actor)
    if before != canonical(world.snapshot()):
        raise AssertionError("Observation mutated the snapshot")
    restored = SocialWorld.from_snapshot(json.loads(before))
    if before != canonical(restored.snapshot()):
        raise AssertionError("Checkpoint did not round-trip")
    world.step()
    restored.step()
    if canonical(world.snapshot()) != canonical(restored.snapshot()):
        raise AssertionError("Restored continuation diverged")
    if not world.assert_invariants():
        raise AssertionError("World invariants failed")
    return {"status": "PASS", "seed": seed,
            "fixture": "INHERITED_SOCIAL_HOUSEHOLD_WITHOUT_INITIAL_INPUTS",
            "scope": "SYNTHETIC_COMPATIBILITY_NOT_GERME_GAMEPLAY",
            "checks": {"read_is_passive": True, "checkpoint_roundtrip": True,
                       "continuation_equal": True, "world_invariants": True},
            "simulated_ticks": world.tick,
            "initial_state_sha256": hashlib.sha256(before).hexdigest(),
            "final_state_sha256": hashlib.sha256(canonical(world.snapshot())).hexdigest()}


def audit(*, smoke: bool = False, seed: str = "germes-g0-admission", root: Path = ROOT) -> dict[str, Any]:
    root = Path(root).resolve()
    legacy = check_legacy(root)
    historical = check_historical_campaign(root)
    result: dict[str, Any] = {
        "schema": "germes-g0-admission-1", "reference_commit": BASE_COMMIT,
        "legacy": legacy, "historical_campaign": historical,
        "environment": {"python": platform.python_version(),
                        "implementation": platform.python_implementation()},
        "new_smoke": {"status": "NOT_RUN"}, "scope": "INCOMPLETE_OTHER_LAYERS",
        "fun": "HUMAN_NOT_TESTED", "open_gates": list(OPEN_GATES),
        "qualification": "G0_PARTIAL", "instructions_version": "0.0.6",
    }
    if legacy["status"] != "PASS" or historical["status"] != "KEEP":
        result["qualification"] = "BLOCKED_SOURCE_MISMATCH"
    elif smoke:
        if root != ROOT:
            result["qualification"] = "BLOCKED_WRONG_EXECUTION_ROOT"
        else:
            try:
                result["new_smoke"] = compatibility_smoke(seed)
            except Exception as error:
                result["new_smoke"] = {"status": "FAIL", "error": str(error)}
                result["qualification"] = "BLOCKED_SMOKE_FAILURE"
            after = check_legacy(root)
            result["legacy_unchanged_after_smoke"] = after["status"] == "PASS"
            if after["status"] != "PASS":
                result["qualification"] = "BLOCKED_SOURCE_MUTATION"
    return result


def exit_code(result: dict[str, Any]) -> int:
    # No success code while required G0 gates are open.
    return 2 if result["qualification"] == "G0_PARTIAL" else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Admission G0 des Germes ; ne certifie pas un jeu livré.")
    parser.add_argument("--smoke", action="store_true", help="Exécuter le nouveau contrôle synthétique de compatibilité.")
    parser.add_argument("--seed", default="germes-g0-admission")
    parser.add_argument("--output", type=Path, help="Écrire un reçu JSON neuf ; refuse tout écrasement.")
    args = parser.parse_args(argv)
    if args.output is not None and args.output.exists():
        parser.error("Le reçu existe déjà ; choisir une nouvelle destination.")
    result = audit(smoke=args.smoke, seed=args.seed)
    text = json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    if args.output is not None:
        try:
            with args.output.open("x", encoding="utf-8") as handle:
                handle.write(text)
        except OSError as error:
            parser.error(str(error))
    print(text, end="")
    return exit_code(result)


if __name__ == "__main__":
    raise SystemExit(main())
