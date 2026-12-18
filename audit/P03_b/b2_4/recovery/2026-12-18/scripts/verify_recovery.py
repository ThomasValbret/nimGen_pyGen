"""Verify/restore original bytes only. No scientific campaign is executed."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import subprocess
import zipfile

HERE = Path(__file__).resolve().parents[1]
LOT = HERE.parents[1]
REPO = Path(subprocess.check_output(['git', '-C', str(HERE), 'rev-parse', '--show-toplevel'], text=True).strip())


def sha(data):
    return hashlib.sha256(data).hexdigest()


def blob(data):
    return hashlib.sha1(f'blob {len(data)}\0'.encode() + data).hexdigest()


def git_bytes(commit, path):
    return subprocess.check_output(['git', '-C', str(REPO), 'show', commit + ':' + path])


def check(data, row):
    assert len(data) == row['bytes'], row['path']
    assert sha(data) == row['sha256'], row['path']
    if 'git_blob_sha' in row:
        assert blob(data) == row['git_blob_sha'], row['path']


def archive_check(data, expected):
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        names = z.namelist()
        assert len(names) == len(set(names)), 'Duplicate ZIP paths'
        assert z.testzip() is None, 'ZIP CRC failure'
        for name in names:
            path = Path(name)
            assert not path.is_absolute() and '..' not in path.parts, name
        for row in expected.get('members', []):
            info = z.getinfo(row['path'])
            assert info.CRC == row['crc32'], row['path']
            check(z.read(row['path']), row)
        for info in z.infolist():
            if not info.is_dir() and info.filename.lower().endswith('.zip'):
                archive_check(z.read(info.filename), {})
        return len(names)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--restore', action='store_true', help='Restore absent original files; reject conflicting existing bytes')
    args = parser.parse_args()
    lock = json.loads((LOT / 'input_lock.json').read_bytes())
    result = {'instructions_version': '0.0.6', 'mode': 'byte_verification_only', 'git_files': 0, 'archive_entries': 0, 'original_files': 0, 'restored': []}
    for source in lock['git_sources']:
        resolved = subprocess.check_output(['git', '-C', str(REPO), 'rev-parse', source['commit'] + '^{commit}'], text=True).strip()
        assert resolved == source['commit'], source['id']
        for row in source['files']:
            check(git_bytes(source['commit'], row['path']), row)
            result['git_files'] += 1
    archives = {}
    for source in lock['archives']:
        if source.get('published_path'):
            data = (LOT / source['published_path']).read_bytes()
        else:
            data = git_bytes(source['commit'], source['git_path'])
        check(data, source)
        result['archive_entries'] += archive_check(data, source)
        archives[source['id']] = data
    for row in lock['original_files']:
        if row['method'] == 'git':
            data = git_bytes(row['commit'], row['source_path'])
        else:
            with zipfile.ZipFile(io.BytesIO(archives[row['archive_id']])) as z:
                data = z.read(row['member'])
        check(data, row)
        dest = LOT / row['path']
        if not dest.exists() and args.restore:
            dest.parent.mkdir(parents=True, exist_ok=True)
            with dest.open('xb') as f:
                f.write(data)
            result['restored'].append(row['path'])
        check(dest.read_bytes(), row)
        result['original_files'] += 1
    for name in ['manifest.json']:
        hist = json.loads((LOT / name).read_bytes())
        for row in hist['files']:
            check((REPO / row['path']).read_bytes(), row)
    for row in lock['historical_manifest_inputs']:
        data = git_bytes(row['commit'], row['path'])
        assert blob(data) == row['git_blob_sha'], row['path']
        assert len(data.decode().encode('utf-16-le')) // 2 == row['length_utf16'], row['path']
    manifest_path = HERE / 'manifest.json'
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_bytes())
        for row in manifest['files']:
            check((LOT / row['path']).read_bytes(), row)
        result['publication_manifest_files'] = len(manifest['files'])
    result['historical_manifest_inputs'] = len(lock['historical_manifest_inputs'])
    result['status'] = 'PASS'
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
