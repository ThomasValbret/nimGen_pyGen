"""Record immutable Git corpus locations and the bytes used by P08."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent
REPO = ROOT / "repo"
J = "audit/evidence/lh-run-P05-J-integration-v1-2026-12-18"
REFS = {
  "BASE": ("9307df90f0258ccb39aae0e8c9f38f76b7b0dd29", "",
           ["worldfit/game_core.py", "worldfit/social_life.py", "worldfit/runtime.py", "worldfit/game_links.py",
            "data/game/schema_game.json", "data/game/social_parameters.json", "data/game/social_household.json",
            "data/game/scenarios.json", "data/game/default_parameters.json", "data/evidence_bindings.json",
            "data/SOURCES.md", "data/catalogue/compile_summary.json", "pyproject.toml", "docs/causalite_sociale.md",
            "tests/test_game_contracts.py", "tests/test_social_contracts.py", "results/social/release/verification.json"]),
  "G2": ("94fd654febe73f0c54c094fbd17e37aec80f8662", "audit/P02/v2",
         "candidate_items.jsonl crosswalk.csv M40_port_spec.json mechanism_contracts_candidates.jsonl functional_hierarchy.json historical_schema_fields.json producer_role_rules.json historical_producer_routes.jsonl specialized_mechanism_review.jsonl dependency_edges.csv scc_plan.json gaps.csv gate_receipt.json source_manifest.json review_receipt.json".split()),
  "G2_recovery": ("5a8e38a785671aabd915be4a15ca24a38d850f3c", "audit/P02/v2/recovery/2026-12-18",
         ["gate_receipt.json", "publication_receipt.json"]),
  "G1R": ("6cffe91b1e6be3c90b781eb8dfc9b99eb4f2f8fa", "audit/P03_reconciliation/v1",
          ["G1R/KEEP.json", "G1R/invariants.json", "G1R/semantic_contracts.md", "decision_register.jsonl",
           "mechanism_scheduler_matrix.jsonl", "temporal_overlay.jsonl", "adapter_worklist.jsonl", "P04_port_diff.jsonl",
           "gate_receipt.json", "manifest.json", "handoff/P08.json",
           *["contracts/" + name + "_contract.json" for name in ("execution", "coupling", "numeric", "replay", "rng", "time")],
           "contracts/resolution_handoff.json"]),
  "P03_v2": ("e0bfb5a1f76846752f42ff6610413cce8c8ea802", "audit/P03/v2",
              ["numeric_rng_protocol.json", "interfaces/P08_runtime_interface.json", "out/benchmark_P03.csv",
               "out/raw_results.json", "test_vectors.json", "run_vectors.py", "run_campaign.py", "gate_receipt.json"]),
  "P03_b": ("080ee489282d1237e1f4dea136e9004da2dd7564", "audit/P03_b",
            ["b2_2/rng_receipt.json", "b2_2/portable_rng.py", "b2_2/portable_rng.c", "b2_3/nim_ci_receipt.json",
             "b2_3/portable_rng.nim", "b2_3/verify_nim.py", "b2_3/coupling_solver_contract.json",
             "b2_4/temporal_audit_receipt.json", "contracts/replay_contract_b.json",
             "contracts/scheduler_workloads_b.json", "tests/test_vectors_b.json", "results/scaling_b.csv"]),
  "P03_b_recovery": ("87e3a63bc6352732a55c1578af81f3ab584b8615", "audit/P03_b/b2_4",
                      ["gate_receipt.json", "publication_receipt.json", "analysis_pass1_provenance.json"]),
  "P04_v2": ("9fb1c032d4410293086d6b88a503efb9ea2cad97", "audit/P04/v2",
              ["analysis_pass1.md", "research_P04.md", "representation_contracts.jsonl", "boundary_ports.json",
               "initial_world_schema.json", "data_inventory.csv", "refine_tests.json", "benchmark_P04.csv",
               "decision_P04.md", "handoff.json", "manifest.json", "gate_receipt.json",
               "evidence/recovery_verification_2026-12-17.json", "evidence/lumpability.json"]),
  "P04_v2_archive_control": ("a22de0eb6690e049ff467db19ffaed181b50a38c", "audit/P04/v2/publication_2026-12-18",
                             ["coverage_recheck.json", "manifest.json", "publication_receipt.json"]),
  "P04x": ("a7d5b12b72bb53c68e1a1887867cbc756284ca93", "audit/P04x/reconstruction_G1R_2026-12-15",
            ["interfaces/P08_interface.json", "benchmark_P04x.csv", "evidence/replay_receipt.json"]),
  "P04x_validation": ("432b6629727075314d3c171910e23dd19ebcdd40", "audit/P04x/validation_2026-12-18",
                       ["gate_receipt.json"]),
  "P05_J_payload": ("22e45f18a523d993327b9895cabb28a87eb639f4", J,
           ["function_registry.jsonl", "function_crosswalk.csv", "composition_receipt.json", "open_ports.jsonl",
            "g2_delta_index.json", "gate_receipt.json", "manifest.json", "handoffs/P08.json", "scripts/run.py",
            "scripts/ledger.py", "scripts/circuits.py", "data/fixture_policy.json", "input_manifest.json",
            "evidence/raw/native_vectors.json", "evidence/raw/checks_raw.json"]),
  "P05_J_publication": ("45e3160ad9150a6cc13e38a496fcdda0c208414d",
                         "audit/orchestrator-receipts/P05-J-integration-v1-2026-12-18",
                         ["publication_receipt.json", "independent_verification.json"]),
  "launcher": ("5da4f35eb87cd9b96a2a8b29f97def93e92b687c", "audit/launcher/v2", ["launch_catalog.json", "README.md"]),
  "orchestrator": ("ba70ba3ffc697fbdaaebcec69f54d598b99a8665", "audit/orchestrator",
                   ["README.md", "core.py", "delivery.py", "transfer.py", "lh.py"]),
  "orchestrator_followup": ("7eca9bb3508d4dae7f8d9f1c29e47ff810cb23ab", "audit/orchestrator",
                            ["gate_receipt.json", "controle/tests.txt"])
}


def git(*args):
    return subprocess.check_output(["git", "-C", str(REPO), *args])


def record(commit, prefix, names):
    root = commit + ":" + prefix if prefix else commit + "^{tree}"
    tree = git("rev-parse", root).decode().strip()
    files = []
    for name in names:
        path = (prefix + "/" if prefix else "") + name
        raw = git("show", commit + ":" + path)
        files.append({"path": path, "git_blob_sha": git("rev-parse", commit + ":" + path).decode().strip(),
                      "sha256": sha256(raw).hexdigest(), "bytes": len(raw)})
    return {"commit": commit, "path": prefix, "git_tree_oid": tree, "files": files}


def main():
    global REPO
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    REPO = args.repo.resolve()
    report = args.report
    data = {"instructions_version": "0.0.6", "job": "P08", "version": "v1",
            "scope": "Git immutable inputs used or retained as explicit evidence. Full executable input hashes in run locks.",
            "notion": {"programme": {"url": "https://app.notion.com/p/43670f92670b81f4a216ea47dc3511c3", "edited_utc":"2026-12-18T15:18:50.014Z", "section":"11"},
                       "guide": {"url":"https://app.notion.com/p/40e70f92670b817c87fbf8eaef3d6cc1", "version":"0.0.6"}},
            "sources": {name: record(*values) for name, values in REFS.items()},
            "original_report": json.loads(report.read_bytes()) if report else {"status":"ORIGINAL_BYTES_UNAVAILABLE",
               "source": "Message de passe 1 dans le fil courant, daté du 18 décembre 2026"},
            "archives": {"P02_and_P04": "Git and verified recovery preferred",
                         "P03_b1_raw": "unavailable as recorded in recovery",
                         "P04_independent_raw": "not acquired; published receipt and P04x reconstruction sufficient for fixture scope"}}
    print(json.dumps(data, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
