"""Verify locked EXP-07 sources and replay P04 in its original fixture domain."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


HERE = Path(__file__).resolve().parent


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def git(*args):
    return subprocess.check_output(['git', *args])


def blob(commit, path):
    return git('show', f'{commit}:{path}')


def checked(entry, *, working_copy=False):
    raw = blob(entry['commit'], entry['path'])
    require((len(raw), sha256(raw).hexdigest()) == (entry['bytes'], entry['sha256']), entry['path'])
    if working_copy:
        require(raw == Path(entry['path']).read_bytes(), entry['path'])
    return raw


def indexed(path, key):
    return {row[key]: row for row in map(json.loads, path.read_text().splitlines())}


def check_publication(entries, commit=None):
    receipt, verification = map(lambda entry: json.loads(checked(entry)), entries)
    if commit is not None:
        require(receipt['commit'] == commit, 'unexpected publication target')
    require(receipt['branch'] == verification['branch'], 'publication branch mismatch')
    require(receipt['commit'] == verification.get('payload_commit', verification.get('payload')),
            'publication payload mismatch')
    for row in receipt['files']:
        checked(row | {'commit': receipt['commit'], 'path': f"{receipt['path']}/{row['path']}"},
                working_copy=commit is not None)
    return receipt


def check_predecessors(locked):
    result = {}
    for task, entries in locked['predecessors'].items():
        receipt, verification, manifest = [checked(row, working_copy=True) for row in entries]
        receipt, verification = json.loads(receipt), json.loads(verification)
        commit = entries[0]['commit']
        git('merge-base', '--is-ancestor', commit, 'HEAD')
        require(receipt['status'] == 'ACCEPTED_REFERENCE_PROFILE', task)
        require(verification['status'] == 'VERIFIED_FROM_INDEPENDENT_HTTPS_CHECKOUT', task)
        require(receipt['branch'] == verification['branch'], task)
        payload = verification.get('verified_payload', verification.get('verified_commit'))
        git('merge-base', '--is-ancestor', payload, commit)
        for line in manifest.decode().splitlines():
            digest, path = line.split('  ', 1)
            original = blob(commit, path)
            require(digest == sha256(original).hexdigest() and original == Path(path).read_bytes(), path)
        result[task] = {'published': commit, 'payload': payload, 'manifest_entries': len(manifest.splitlines())}
    return result


def check_g5(locked, contracts):
    root = Path(locked['g5'])
    for commit in (locked['sealed_g5'], locked['g5_publication'], locked['integration_base']):
        git('merge-base', '--is-ancestor', commit, 'HEAD')
    for entry in locked['g5_inputs']:
        checked(entry, working_copy=True)
    receipt = check_publication(locked['g5_receipts'], locked['sealed_g5'])
    manifest = json.loads((root / 'manifest.json').read_bytes())['files']
    published = {row['path']: (row['bytes'], row['sha256']) for row in receipt['files']}
    require('manifest.json' in published, 'publication must contain the sealed manifest')
    del published['manifest.json']
    require({row['path']: (row['bytes'], row['sha256']) for row in manifest} == published, 'sealed manifest')

    lock = json.loads((root / 'input_lock.json').read_bytes())
    require(lock['pins'].keys() >= {'g1r', 'g2', 'p04', 'p04x', 'p05j', 'p08', 'p09', 'p10'}, 'input lock pins')
    dag = {row['id']: row for row in json.loads((root / 'implementation_dag.json').read_bytes())['tasks']}
    require(dag['EXP-07'] == contracts['dag'], 'task content')
    require(dag['EXP-07']['requires'] == ['P11-ENGINE-01'] and
            dag['P11-ENGINE-01']['requires'] == ['P11-ENGINE-00'], 'precedence')
    for row in dag['EXP-07']['evidence']:
        if isinstance(row, dict):
            checked(row)
    uids = [row['uid'] for row in contracts['anchors']]
    require(uids == dag['EXP-07']['uids'], 'canonical anchors')
    selected = indexed(root / 'catalogue_selected.version.jsonl', 'uid')
    protected = indexed(root / 'protected_individual_baseline.jsonl', 'uid')
    authority = indexed(root / 'authority_contracts.jsonl', 'uid')
    ports = indexed(root / 'ports.jsonl', 'id')
    decisions = indexed(root / 'decisions.jsonl', 'record_id')
    require(len(protected) == contracts['protected_G5_records'] == 158, 'protected baseline')
    for row in contracts['anchors']:
        uid = row['uid']
        require(row['label'] == selected[uid]['label'] and
                row['g5_selection'] == selected[uid]['selection']['status'], uid)
        require(row['protected'] == (uid in protected) and row['authority_contract_present'] == (uid in authority) and
                row['production_owner'] == authority.get(uid, {}).get('production_owner'), uid)
        require(row['g5_port_ids'] == sorted(port['id'] for port in ports.values()
                                           if port['definition'].get('uid') == uid), uid)
    for row in contracts['inherited_scoped_decisions']:
        original = decisions[row['record_id']]
        require((row['local_id'], row['disposition'], row['application']) ==
                (original['local_id'], original['disposition'], original['g5_application']), row['record_id'])
    return {'publication_files': len(receipt['files']), 'manifest_entries': len(manifest), 'protected_records': len(protected), 'anchors': uids,
            'linked_ports': sum(len(row['g5_port_ids']) for row in contracts['anchors'])}


def replay_p04(locked, contracts, historical, output):
    pins = locked['p04_transfer']
    readback = {name: checked(entry) for name, entry in pins.items()}
    historical_receipt = json.loads(readback['receipt'])
    dtmc_pin = next(row for row in contracts['dag']['evidence'] if isinstance(row, dict) and
                    row['path'].endswith('/lumpability.json'))
    original_dtmc = checked(dtmc_pin)
    original_boundary = blob(dtmc_pin['commit'], 'audit/P04/v2/evidence/boundary_trace.json')
    require(original_boundary == blob(historical['commit'],
                                      f"{historical['path']}/evidence/historical/P04-v2-boundary_trace.json"),
            'P04 boundary source differs from the preflight publication')
    with TemporaryDirectory() as cwd:
        root = Path(cwd)
        reference = root / 'run_delta.py'
        reference.write_bytes(readback['reference'])
        runner = root / 'multi_key_fixture.py'
        runner.write_bytes(readback['runner'])
        target = root / 'multikey.json'
        subprocess.run([sys.executable, '-B', str(runner), '--historical', str(reference), '--out', str(target)],
                       check=True, capture_output=True)
        require(target.read_bytes() == readback['receipt'], 'P04 multikey replay differs')
        (root / 'evidence').mkdir()
        code = ('import runpy, sys; from pathlib import Path; '
                'reference = runpy.run_path(sys.argv[1]); '
                'reference["lump"].__globals__["ROOT"] = Path(sys.argv[2]); '
                'reference["lump"](); reference["boundary"](); '
                'assert all(row["pass_"] for row in reference["checks"])')
        subprocess.run([sys.executable, '-B', '-c', code, str(reference), str(root)], check=True)
        dtmc = (root / 'evidence/lumpability.json').read_bytes()
        require(dtmc == original_dtmc, 'P04 DTMC replay differs')
        require((root / 'evidence/boundary_trace.json').read_bytes() == original_boundary,
                'P04 single-key promotion/return replay differs')
        if output:
            with output.open('xb') as stream:
                stream.write(target.read_bytes())
    return {'scope': historical_receipt['scope'], 'multikey_checks': historical_receipt['total'],
            'multikey_passed': historical_receipt['passed'], 'multikey_reproduction': 'BYTE_IDENTICAL',
            'historical_dtmc_reproduction': 'BYTE_IDENTICAL',
            'historical_promotion_and_return_reproduction': 'BYTE_IDENTICAL'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--p04-output', type=Path, help='optional new file for the raw multikey replay')
    args = parser.parse_args()
    locked = json.loads((HERE / 'sources.json').read_bytes())
    contracts = json.loads((HERE / 'contracts.json').read_bytes())
    g5 = check_g5(locked, contracts)
    predecessors = check_predecessors(locked)
    historical = check_publication(locked['preflight_receipts'])
    gate = json.loads(blob(historical['commit'], f"{historical['path']}/gate_receipt.json"))
    require(gate['reason'] == 'BLOCKED_PRECONDITIONS' and gate['attempts'] == 0, 'historical preflight')
    adjacent = {name: json.loads(checked(entry))['status']
                for name, entry in locked['adjacent_receipts_consulted'].items()}
    replay = replay_p04(locked, contracts, historical, args.p04_output)
    print(json.dumps({'status': 'PASS', 'g5': g5, 'predecessors': predecessors, 'p04_replay': replay,
                      'preflight_publication_files': len(historical['files']),
                      'adjacent_receipts_consulted': adjacent}, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
