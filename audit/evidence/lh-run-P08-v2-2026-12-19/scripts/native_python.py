"""Reference projection and actual execution counterpart for the Nim kernel."""
from copy import deepcopy
import json
from pathlib import Path
import sys

from store import canonical


def run(data):
    state, observations = deepcopy(data["initial"]), []
    for row in data["transactions"]:
        for op, path, *values in row["operations"]:
            if not path:
                if op != "set":
                    raise ValueError("root deletion")
                state = deepcopy(values[0])
                continue
            node = state
            for key in path[:-1]:
                node = node[key]
            if op == "set":
                node[path[-1]] = deepcopy(values[0])
            elif op == "del":
                del node[path[-1]]
            else:
                raise ValueError("unknown delta")
        fact = row["fact"]
        received = fact.get("audience", {}).get(data["reader"])
        if received is not None and received <= data["as_of"]:
            observations.append({"fact":fact["public"],"received":received})
    return {"state":state,"observations":observations}


if __name__=="__main__":
    print(canonical(run(json.loads(Path(sys.argv[1]).read_bytes()))).decode())
