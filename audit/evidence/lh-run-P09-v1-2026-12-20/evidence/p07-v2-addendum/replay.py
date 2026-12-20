"""Replay the published P07 v2 agenda and the bounded vacancy guard."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parent
inputs = root.parent / "inputs"
p07 = inputs / "p07v2"

sys.path.insert(0, str(p07 / "scripts"))
from p07_delta import Game, Refusal

agenda = root / "agenda.json"
subprocess.run(
    [sys.executable, "-B", str(p07 / "scripts/agenda.py"), "--campaign", str(agenda)],
    check=True,
)
expected_agenda = (p07 / "results/agenda.json").read_bytes()
assert agenda.read_bytes() == expected_agenda
assert json.loads(expected_agenda)["passed"] == json.loads(expected_agenda)["total"] == 38

candidates = ("person-0002", "person-0003")
requests = [{"principal": actor, "actor": actor, "verb": "social.job_join", "args": {}}
            for actor in candidates]
rows = []
for order in (requests, requests[::-1]):
    game = Game(inputs / "base", "vacancy-delta", "vacance")
    before = game.digest()
    try:
        game.batch(order)
    except Refusal as refusal:
        rows.append({"actors": [request["actor"] for request in order], "before": before,
                     "after": game.digest(), "reason": str(refusal), "tick": game.world.tick})
    else:
        raise AssertionError("A contested admission was accepted")
assert rows == json.loads((p07 / "results/contention.json").read_bytes())
game = Game(inputs / "base", "vacancy-delta", "vacance")
single = game.command(candidates[0], candidates[0], "social.job_join", {})
assert single["admitted"] and single["tick"] == 1

receipt = {"agenda_checks": 38, "agenda_sha256": sha256(expected_agenda).hexdigest(),
           "same_published_vacancy_refusals": rows, "single_candidate": single,
           "general_D2": "OPEN", "human_sessions": 0}
(root / "p07_recent_receipt.json").write_text(
    json.dumps(receipt, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8"
)
