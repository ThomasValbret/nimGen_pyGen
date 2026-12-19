"""SIGKILL on the durable boundary including the new business-delta path."""
import json
import os
from pathlib import Path
import signal
import subprocess
import sys

from store import Store, canonical, state_hash
from workload import ledger_operations


def append(store, args, kill=lambda _:None):
    return store.append(args["id"], args["before"], args["after"], args["stamp"], args["fact"],
                        kill, operations=args.get("operations"))


def run(cases, p07, scratch, stages, check):
    trials={}
    for name in ("market","care","civil","learning"):
        event=next(e for e in cases[name] if e["operation"]=="transfer")
        trials[name]={"id":event["id"], "before":event["before"],"after":event["after"],
                      "stamp":event["time"][0],"fact":event["fact"],"operations":ledger_operations([],event)}
    trials["p07-active"]={"id":p07["intent"]["id"],"before":p07["frozen"],"after":p07["queued"],
                          "stamp":p07["intent"]["time"],"fact":{"parent_receipt":p07["past_receipt"]["id"]}}
    rows=[]
    for name,args in trials.items():
        for stage in stages:
            cut=scratch/f"crash-{name}-{stage}"
            cut.mkdir()
            path=cut/"state.sqlite"
            packet=cut/"packet.json"
            packet.write_bytes(canonical(args))
            store=Store(path,create=True,initial=args["before"],period=16)
            store.close()
            child=subprocess.run([sys.executable,"-B",__file__,str(path),str(packet),stage],
                                 capture_output=True,timeout=25)
            key=f"{name}/{stage}"
            check(key+"/sigkill",child.returncode,-signal.SIGKILL)
            store=Store(path)
            wanted=int(stage=="after_commit")
            check(key+"/durable-prefix",store.verify_archive(),wanted)
            check(key+"/state",state_hash(store.restore()),state_hash(args["after"] if wanted else args["before"]))
            check(key+"/retry",append(store,args),"duplicate" if wanted else "committed")
            check(key+"/final-state",state_hash(store.restore()),state_hash(args["after"]))
            rows.append({"test":key,"process_status":child.returncode,"prefix":wanted,"result_hash":store.head()[2],
                         "stdout":child.stdout.decode(errors="replace"),"stderr":child.stderr.decode(errors="replace")})
            store.close()
    # Discarded candidates must leave both sequence and state untouched.
    event=trials["market"]
    replay=Store(scratch/"mutant.sqlite",create=True,initial=event["before"])
    for kind,bad,reason in (
        ("omitted-ownership",event|{"operations":event["operations"][:1]},"business delta"),
        ("wrong-state-version",event|{"before":event["after"],"operations":None},"stale state")
    ):
        head=replay.head()
        try:
            append(replay,bad)
        except ValueError as exc:
            check(kind+"/refusal",reason in str(exc),True)
        else:
            check(kind+"/refusal",False,True)
        check(kind+"/head-unchanged",replay.head(),head)
    replay.close()
    return rows


if __name__=="__main__":
    path, source, phase=sys.argv[1:]
    db=Store(path)
    def kill(stage):
        if stage==phase:
            os.kill(os.getpid(),signal.SIGKILL)
    append(db,json.loads(Path(source).read_bytes()),kill)
    db.close()
