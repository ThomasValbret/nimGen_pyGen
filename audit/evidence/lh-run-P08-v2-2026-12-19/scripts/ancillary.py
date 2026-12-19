"""Targeted replay of the actual P06 composition and the P07 contested witness."""
import json
from pathlib import Path
import sys
import time

kind, first, second = sys.argv[1:]
if kind=="p06":
    p06,p05j=Path(first),Path(second)
    sys.path[:0]=[str(p06/"scripts"),str(p05j/"scripts")]
    from experiment import Checks, composition
    from trace import load_references
    oracle=Checks()
    result=composition(load_references(p05j),oracle)
    if not all(row["passed"] for row in oracle.rows):
        raise SystemExit("P06 reference failed")
    print(json.dumps({"checks":[x for x in oracle.rows],"data":result},
                     default=lambda value: str(value),allow_nan=False))
elif kind=="p06v2":
    p06,p05j=Path(first),Path(second)
    sys.path[:0]=[str(p06/"scripts"),str(p05j/"data/reference")]
    import witnesses
    from profile import fingerprint
    from store import Store, canonical
    first_resume=witnesses.resume
    captures=[]
    def record(snapshot, digest):
        value=first_resume(snapshot,digest)
        captures.append((value,digest))
        return value
    witnesses.resume=record
    rows,scenes=witnesses.exercise()
    assert all(r["pass"] for r in rows) and len(captures)==1
    state,digest=captures[0]
    state=json.loads(canonical(state))
    target=Path.cwd()
    samples=[]
    for mode,period in (("full",1),("diff",16)):
        for rep in range(3):
            path=target/f"p06v2-{mode}-{rep}.sqlite"
            begin=time.perf_counter_ns()
            db=Store(path,create=True,initial=state,period=period)
            checkpoint_ns=time.perf_counter_ns()-begin
            db.close()
            begin=time.perf_counter_ns()
            db=Store(path)
            restored=first_resume(db.restore(),digest)
            reopen_ns=time.perf_counter_ns()-begin
            db.close()
            assert fingerprint(restored)==digest
            samples.append({"method":mode,"repeat":rep,"create_full_anchor_checkpoint_ns":checkpoint_ns,
                            "reopen_and_owner_pending_hash_ns":reopen_ns,"physical_bytes":path.stat().st_blocks*512})
    print(json.dumps({"checks":rows,"scenes":scenes,"checkpoint":state,"fingerprint":digest,
                      "samples":samples,"scope":"P06 v2 exhaustive F/H checkpoint plus qualified joint-anchor contrast"},
                     allow_nan=False,default=str))
else:
    base,qualified=Path(first),Path(second)
    sys.path.insert(0,str(qualified/"scripts"))
    from experiment import ordinary_life
    from session import load_worldfit
    load_worldfit(base)
    rows=[]
    result=ordinary_life(base,rows)
    original=json.loads((qualified/"results/ordinary_life.json").read_bytes())["vacancy_counterexample"]
    if result["vacancy_counterexample"]!=original:
        raise SystemExit("P07 contested counterexample changed")
    print(json.dumps({"checks":rows,"vacancy_counterexample":original},allow_nan=False,default=str))
