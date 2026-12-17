# Lost Humanity P04 v2 — local evidence package

Original research: `analysis_pass1.md` unchanged. `research_P04.md` is the production delta. Parent snapshots stay immutable; the exact G2 input archive is required for replay (provided by Quentin, SHA-256 3202a2afd465f50184c57ed2280fd14e698ac674633d47e77f2bebc47f0c23ca). Python 3, standard library only for campaign.

```sh
python scripts/run_delta.py --inputs /path/to/LH_P04_inputs_2026-12-16.zip
```

Run on a copy: the command writes evidence files; do not overwrite delivered historical raw traces. V1 retained under `evidence/pilot_v1/`; v2 fixes finite authority interval requirement. CPU and traced memory are not deterministic replay metrics. Structural contracts are already on private GitHub at `e312fdc0e359eb16f6692b444b985f2ff686360b`, under `audit/P04/v2/`; see `handoff.json`. Their original data are not reconstructed by inference. The archive is complementary to the Git branch, not a complete clone.

Source license and rounding details: `data/README.md`. No real personal microdata. No production certification. The original P04/P04x raw archives remain absent.

Final publication verified: https://github.com/ThomasValbret/nimGen_pyGen/tree/65716604ac424deeb959f495f13fab539be19a37/audit/P04/v2. 42 files added in 7 commits, 40 payloads manifested; experiment scripts, data and traces matched remotely. Notion: https://app.notion.com/43770f92670b8174bdd2dcab7e312020. See publication_verification.json. Exact original report and full local production delta remain in this complementary archive.
