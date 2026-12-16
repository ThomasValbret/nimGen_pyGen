import gzip, hashlib
from pathlib import Path
p=Path(__file__).resolve().parent
b=b''.join((p/'original'/f'pass1.gz.part{i:02d}').read_bytes() for i in range(4))
raw=gzip.decompress(b)
assert len(raw)==32641
assert hashlib.sha256(raw).hexdigest()=='f280d8708413ca2ad72acf2c0926b2dd52d8bdfc17fca89a2e31a72d1414cb1f'
dest=p/'analysis_pass1.md'
if dest.exists():
    assert dest.read_bytes()==raw, 'refuse overwrite'
else:
    dest.write_bytes(raw)
print('PASS: exact original report, SHA-256 verified')
