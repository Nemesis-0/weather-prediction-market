#!/usr/bin/env python3
"""Verify the migration ledger, documentation updates, links and V3 freeze manifest."""
from pathlib import Path
import hashlib
import json
import re
import sys
from urllib.parse import unquote

H22 = 'research/v2/docs/v2_h2_2_residual_assimilation_protocol.md'
H22_CONTENT = '154f46cb813ced4fb72b00a0de3de68611a5cc94dc4fb6302681694afeac5183'
LEDGER_SHA256 = 'f304953bb8c1b141a4aa48bed648648c563b30f5ec21239600d7dfcdf9553a23'
PROTOCOL_SHA256 = '111636930c3c97feb9c846bfb5125cba2580a86b106b28dc8616041468797fb0'
# Resolve relocated notes by the original digests in the pinned migration ledger.
PUBLICATION_MOVES = {
    'e1813fd5e0631f2e8bbc298a27d79e08c1b28213c6155b92e71b9773d50750ba':
        'research/v3/docs/study1_protocol_fixes_2026-10-06.md',
    'c2a185cdfa0ffd05898c8d6b92f6bdbeea555b140b3db7a7813be835cd51c4e4':
        'research/v3/docs/study1_input_validation_2026-10-06.md',
    'c01b0f44ebeb4a7a947ab4d73ff513240c3dd404bdaaa91e9edff5a11675fda2':
        'research/v3/docs/study1_prefreeze_requirements_2026-10-05.md',
}
PUBLICATION_ALLOWLIST = frozenset({
    'DATA_POLICY.md',
    'README.md',
    'research/README.md',
    'research/REORGANIZATION.md',
    'research/reorganization_verify.py',
    'research/shared/README.md',
    'research/shared/code/market/build_modeling_master.py',
    'research/shared/code/market/history_census.py',
    'research/shared/code/weather/backfill_nbm.py',
    'research/shared/docs/historical_documentation_guide.md',
    'research/shared/docs/historical_results_guide.md',
    'research/shared/docs/research_protocol.md',
    'research/v1/README.md',
    'research/v1/code/audit/v1_point_in_time_audit.py',
    'research/v1/docs/v1_final_corrected_closure.md',
    'research/v1/docs/v1_source_timing_correction_protocol.md',
    'research/v1/results/final/README.md',
    'research/v1/results/final/V1_FINAL_CLOSURE.md',
    'research/v1/results/final/V1_FINAL_MANIFEST.txt',
    'research/v2/README.md',
    H22,
    'research/v2/docs/v2_hypothesis_design.md',
    'research/v2/results/final/V2_FINAL_CLOSURE.md',
    'research/v3/README.md',
    'research/v3/code/cli/build_study2_support_calibration.py',
    'research/v3/code/cli/fit_study2_m0_pre_eval.py',
    'research/v3/code/study2/economic_kill.py',
    'research/v3/code/study2/m0_evaluate.py',
    'research/v3/code/study2/support_calibration.py',
    'research/v3/configs/study1_reorg_runtime_manifest.json',
    'research/v3/docs/README.md',
    'research/v3/docs/research_charter.md',
    'research/v3/docs/study1_acceptance_pass_2026-10-06.md',
    'research/v3/docs/study1_acceptance_resolution_2026-10-06.md',
    'research/v3/docs/study1_final_frozen_protocol.md',
    'research/v3/docs/study1_input_validation_2026-10-06.md',
    'research/v3/docs/study1_operational_freeze_candidate.md',
    'research/v3/docs/study1_prefreeze_requirements_2026-10-05.md',
    'research/v3/docs/study1_protocol_fixes_2026-10-06.md',
    'research/v3/docs/study1_shakedown_amendment_2026-10-05.md',
    'research/v3/docs/study1_structural_consistency_pre_freeze.md',
    'research/v3/docs/study2_closure.md',
    'research/v3/docs/study2_economic_kill_contract.md',
    'research/v3/docs/study2_historical_backfill_contract.md',
    'research/v3/docs/study2_kmdw_pre_freeze_feasibility.md',
    'research/v3/docs/study2_m0_evaluation_contract.md',
    'research/v3/docs/study2_m0_protocol.md',
    'research/v3/docs/study2_model_ready_contract.md',
    'research/v3/docs/study2_support_calibration_contract.md',
    'research/v3/docs/weather_alpha_domain_closure_20261008.md',
})


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def verify(root: Path) -> None:
    ledger = (root / 'research/migration_ledger.json').read_bytes()
    if digest(ledger) != LEDGER_SHA256:
        raise RuntimeError('Historical migration ledger changed')
    d = json.loads(ledger)
    if d['original_file_count'] != len(d['files']) or len(d['files']) != 215:
        raise RuntimeError('Invalid migration ledger inventory')

    originals = {rec['new_path']: rec for rec in d['files'].values()}
    extras = d['extra_files']
    known = set(originals) | set(extras)

    publication_path = root / 'research/public_documentation_manifest.json'
    publication = json.loads(publication_path.read_text(encoding='utf-8'))
    if publication.get('baseline_commit') != '74f672b':
        raise RuntimeError('Unexpected public-documentation baseline')
    overrides = publication.get('updated_files', {})
    if set(overrides) != PUBLICATION_ALLOWLIST:
        raise RuntimeError('Unexpected set of publication updates')
    moves = {path: PUBLICATION_MOVES[rec['new_sha256']]
             for path, rec in originals.items() if rec['new_sha256'] in PUBLICATION_MOVES}
    renamed = set(moves.values())
    if (len(moves) != len(PUBLICATION_MOVES) or len(renamed) != len(moves)
            or renamed & known or not renamed <= set(overrides)
            or not set(overrides) <= ((known - set(moves)) | renamed)):
        raise RuntimeError('Invalid mapping of published paths')
    for old in moves:
        if (root / old).exists():
            raise RuntimeError(f'Duplicate historical path: {old}')

    def check(path: str, historical_hash: str, historical_length: int):
        path = moves.get(path, path)
        data = (root / path).read_bytes()
        x = overrides.get(path)
        if x:
            if x.get('migration_sha256') != historical_hash or x.get('migration_bytes') != historical_length:
                raise RuntimeError(f'Incorrect historical-migration identity: {path}')
            expected_hash, expected_length = x['current_sha256'], x['current_bytes']
        else:
            expected_hash, expected_length = historical_hash, historical_length
        if digest(data) != expected_hash or len(data) != expected_length:
            raise RuntimeError(f'File integrity mismatch: {path}')

    # Only the status sentence and a heading differ from the archived H2.2 text.
    lines = (root / H22).read_bytes().splitlines(keepends=True)
    if (lines[7:8] != [b'result.\n']
            or lines[335:336] != [b'# Final pre-result additions\n']
            or digest(b''.join(lines[:7] + lines[8:335] + lines[336:])) != H22_CONTENT):
        raise RuntimeError('H2.2 specification differs from the archived body')
    protocol = root / 'research/v3/docs/study1_final_frozen_protocol.md'
    if digest(protocol.read_bytes()) != PROTOCOL_SHA256:
        raise RuntimeError('Unexpected public Study 1 protocol')

    unchanged = 0
    for old, rec in d['files'].items():
        check(rec['new_path'], rec['new_sha256'], rec['new_bytes'])
        if rec['byte_identical']:
            unchanged += 1
            # Compare file hashes at the time of migration.
            historical_migration_sha = rec.get('pre_public_normalization_sha256', rec['new_sha256'])
            if historical_migration_sha != rec['original_sha256']:
                raise RuntimeError(f'False historical byte-identical claim: {old}')
        prior = rec.get('pre_public_normalization_sha256')
        if prior is not None:
            if prior == rec['new_sha256'] or rec.get('public_normalization_revision') != '2026-11-20':
                raise RuntimeError(f'Invalid public normalization lineage: {old}')

    for path, rec in extras.items():
        check(path, rec['sha256'], rec['bytes'])

    if unchanged < 140:
        raise RuntimeError('Too few original files retained byte-for-byte')

    links = 0
    for p in root.rglob('*.md'):
        if 'research' not in p.parts and p.name not in ('README.md', 'DATA_POLICY.md'):
            continue
        for m in re.finditer(r'\]\(([^)]+)\)', p.read_text(encoding='utf-8')):
            link = m.group(1)
            if link.startswith(('https://', 'http://', 'mailto:', '/', 'data:')):
                continue
            path, _, fragment = link.partition('#')
            path = unquote(path.split('?')[0])
            target = p.parent / path if path else p
            if not target.exists():
                raise RuntimeError(f'BROKEN LINK: {p.relative_to(root)} -> {link}')
            if fragment and target.suffix == '.md':
                headings = re.findall(r'^#{1,6}\s+(.+)$', target.read_text(encoding='utf-8'), re.M)
                ids = {re.sub(r'[^\w -]', '', h.strip().lower()).replace(' ', '-') for h in headings}
                if unquote(fragment) not in ids:
                    raise RuntimeError(f'BROKEN ANCHOR: {p.relative_to(root)} -> {link}')
            links += 1

    sys.path.insert(0, str(root))
    from research.v3.code.study1.frozen import verify_freeze_manifest
    result = verify_freeze_manifest(root)
    if result['manifest_sha256'] != d['files']['configs/v3/study1_freeze_manifest.json']['original_sha256']:
        raise RuntimeError('V3 frozen-manifest identity changed')

    print(
        f'REPOSITORY VERIFY: PASS | original files: {len(d["files"])}'
        f' | originally unchanged bytes: {unchanged} | publication updates: {len(overrides)}'
        f' | verified links: {links} | V3 freeze adapter: PASS'
    )


if __name__ == '__main__':
    verify(Path(__file__).resolve().parents[1])
