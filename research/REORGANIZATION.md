# V1–V3 directory reorganization — 2026-11-12

**Scope:** one physical repository-layout upgrade. No new model, V4 execution, broker order, alpha result, or scientific hypothesis was added.

## Source and immutability

- Source: 215 tracked-file snapshot from `WEATHER_PM_REVIEW_20261112-135412` (its two `_review_meta` files were review-only and are not part of the repository).
- A complete [old-path → new-path, old/new SHA256 and byte-count ledger](migration_ledger.json) accompanies this commit.
- Every original file is accounted for. Most scientific result tables, protocols, and old freeze manifests retain **exact original bytes**.
- Where imports, runtime roots, path references, or Markdown links needed updating, the ledger transparently records changed bytes. These changes do not retroactively replace the original historical freeze.
- The original V3 Study 1 SHA256 manifest still refers to the **pre-reorganization snapshot**. It remains unedited; [a separate runtime integrity ledger](v3/configs/study1_reorg_runtime_manifest.json) checks the relocated/adapted files. Original file identity can be tested using the previous Git commit/tag.

## Runtime and data

- Current V3 CLI: `python research/v3/code/cli/run_ibkr_capability_audit.py --help`.
- Current deterministic suite: `python -m pytest -q research/v3/tests`.
- Historical V1/V2 scripts still read untracked `data/` from repo root. No private dataset is moved or deleted.
- Old local `results/`, `configs/v3/local/`, `local_artifacts/`, `runtime/` and similar ignored folders are not deleted. They remain local if present; old script paths and third-party links outside the repository may require updating.
- Do not interpret a passing moved-code runtime check as re-execution of unavailable historical V1/V2 data or validation against the old freeze digests.

## Documentation updates

The migration ledger preserves the paths and hashes
from November 2026. Three Study 1 notes now have filenames describing their
contents. The verifier maps their historical paths to the current files.
The original Study 1 freeze manifest has not changed. The runtime manifest
records the current public protocol separately.

The [H2.2 specification](v2/docs/v2_h2_2_residual_assimilation_protocol.md) has a revised heading and a shorter status sentence. The [frozen file](https://github.com/Nemesis-0/weather-prediction-market/blob/29f5a7a44a184de1145a9fe35587f906568ea560/research/v2/docs/v2_h2_2_residual_assimilation_protocol.md) matches the original execution digest. The verifier checks the rest of the text byte for byte.

Section 13 of the shared research protocol, the docstring for `rule_source_hint` and a comment in `backfill_nbm.py` have wording changes. The [prior versions](https://github.com/Nemesis-0/weather-prediction-market/tree/7da95c11790e0fc02444cbd43abe9e1d76fb603b/research/shared) match the migration ledger. The [documentation manifest](public_documentation_manifest.json) records
the migration and current hashes for revised files, including the historical
summaries, the five Study 2 modules with revised wording and the verifier.
The archived estimates, numerical rules and machine decision codes are unchanged.
