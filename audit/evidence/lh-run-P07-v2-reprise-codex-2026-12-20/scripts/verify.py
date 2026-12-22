"""Pre-registered browser and durability qualification. All sessions are synthetic."""

import argparse
import hashlib
import json
from pathlib import Path
import platform
from queue import Queue
import threading
from urllib.request import Request, urlopen
from urllib.error import HTTPError

from instruments import summarize
from prototype import modules, serve
from telemetry import Capture

ROOT = Path(__file__).resolve().parents[1]
RULES = ROOT / "evidence" / "preregistration.json"


def record(checks, case, name, actual, expected):
    checks.append({"case": case, "check": name, "actual": actual, "expected": expected,
                   "ok": actual == expected})


def post(url, token, endpoint, data):
    request = Request(url + endpoint, data=json.dumps(data).encode(), headers={
        "Content-Type": "application/json", "X-P07-Token": token,
    })
    try:
        with urlopen(request, timeout=5) as response:
            return response.status, json.load(response)
    except HTTPError as error:
        return error.code, json.load(error)


def compare(case, Session, args, rules, checks):
    seed = rules["seed"]
    period = rules["p08_checkpoint_period"]
    data_path = args.out / case
    data_path.mkdir()
    base = args.base.resolve()
    control = Session(base, data_path / "control.sqlite", seed, case, period=period)
    variant = Session(base, data_path / "variant.sqlite", seed, case, period=period)
    resumes = data_path / "variant.sqlite"
    control.apply(0, "advance", 8)
    variant.apply(0, "advance", 8)
    variant.view()
    variant.view()
    control.apply(1, "act", "soutien")
    variant.apply(1, "act", "soutien")
    mid = variant.snapshot()
    record(checks, case, "mid-session tick", mid["world"]["tick"], rules["horizons"]["mid_session"])
    record(checks, case, "pending transfer before restart",
           any(event["kind"] == "transfer" for event in variant.game.world.pending), True)
    variant.store.close()
    variant = Session(base, resumes, seed, case, resume=True)
    record(checks, case, "same pending world after restart", variant.snapshot() == mid, True)
    for endpoint in ("first_followup", "second_followup"):
        target = rules["horizons"][endpoint]
        for session in (control, variant):
            session.apply(session.view()["revision"], "advance", target - session.game.world.tick)
        variant.view()
        record(checks, case, f"same world at {target} h", variant.game.digest(), control.game.digest())
        record(checks, case, f"same durable journal at {target} h", variant.store.head(), control.store.head())
    before = variant.store.head()
    try:
        variant.apply(before[0] - 1, "act", "question")
        rejected = False
    except ValueError:
        rejected = True
    record(checks, case, "stale input leaves durable head unchanged",
           [rejected, variant.store.head() == before], [True, True])

    def fail(stage):
        if stage == "before_commit":
            raise RuntimeError("controlled rollback before durable commit")

    try:
        variant.apply(before[0], "act", "question", fail)
        message = None
    except RuntimeError as error:
        message = str(error)
    record(checks, case, "failed write rolls back snapshot and journal",
           [message, variant.store.head() == before, variant.game.digest() == control.game.digest()],
           ["controlled rollback before durable commit", True, True])
    prior = variant.game.digest()
    if case == "garde":
        try:
            variant.apply(before[0], "reserve", ["film", True])
            rejected = False
        except ValueError:
            rejected = True
        record(checks, case, "work reservation still conflicts with family film",
               [rejected, variant.store.head() == before], [True, True])
    variant.apply(before[0], "reserve", ["repos", True])
    record(checks, case, "agenda admission preserves the world hash", variant.game.digest(), prior)
    record(checks, case, "archive length and durable revision", variant.store.verify_archive(), before[0] + 1)
    variant.store.close()
    control.store.close()


def browser(Session, args, rules, checks, capture_enabled=True):
    from playwright.sync_api import sync_playwright

    case = "browser-recording" if capture_enabled else "browser-control"
    folder = args.out / case
    folder.mkdir()
    ready = Queue()
    finished = Queue()

    def host():
        session = Session(args.base, folder / "test.sqlite", rules["seed"], "ordinaire")
        capture = Capture(folder / "synthetic.jsonl", "automate-test", "verification",
                          session.profile) if capture_enabled else None
        try:
            with serve(session, capture) as server:
                ready.put(server)
                server.serve_forever()
                finished.put((session.game.digest(), session.game.view("person-0001")["receipts"]))
        finally:
            session.store.close()
            if capture:
                capture.file.close()

    worker = threading.Thread(target=host)
    worker.start()
    server = ready.get(timeout=15)
    address = f"http://127.0.0.1:{server.server_port}"

    def state():
        with urlopen(address + "/state", timeout=5) as response:
            return json.load(response)

    try:
        with sync_playwright() as playwright:
            chromium = playwright.chromium.launch(executable_path=args.browser, args=["--no-sandbox"])
            page = chromium.new_page(viewport={"width": 390, "height": 844}, locale="fr-FR")
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.goto(address)
            page.get_by_role("button", name="Demander l’heure de retour").wait_for()
            if capture_enabled:
                page.get_by_role("button", name="Agenda de référence").click()
                page.get_by_text("Sortir au bar", exact=False).wait_for()
                page.get_by_role("button", name="Personnage").click()
            with page.expect_response(lambda response: response.url.endswith("/step")) as response:
                page.get_by_role("button", name="Demander l’heure de retour").click()
            receipt = response.value.json()
            record(checks, case, "browser intention admits", bool(receipt["fact"]["result"]["admitted"]), True)
            with page.expect_response(lambda response: response.url.endswith("/step")):
                page.get_by_role("button", name="Attendre", exact=True).click()
            (
                page.get_by_text("Horaire déclaré", exact=False).first
                if any(row["type"] == "social_observation" for row in state()["receipts"])
                else page.get_by_text("Question envoyée", exact=False).first
            ).wait_for()
            record(checks, case, "mobile page fits", page.evaluate(
                "document.documentElement.scrollWidth <= window.innerWidth"), True)
            if capture_enabled:
                page.screenshot(path=str(folder / "mobile.png"))
            with page.expect_response(lambda response: response.url.endswith("/observe")):
                page.get_by_role("button", name="Terminer la séance").click()
            page.get_by_role("dialog").wait_for()
            record(checks, case, "browser errors", errors, [])
            chromium.close()

        before = state()
        status, _ = post(address, server.play_token, "/step",
                         {"revision": 0, "kind": "act", "value": "question"})
        record(checks, case, "stale HTTP action and public state", [status, state() == before], [400, True])
    finally:
        server.shutdown()
        worker.join()
    world_hash, receipts = finished.get(timeout=5)
    record(checks, case, "actor-scoped view equals adapter selection", before["receipts"], receipts)
    if capture_enabled:
        metrics = summarize(folder / "synthetic.jsonl")
        (folder / "metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2) + "\n")
        record(checks, case, "human values remain null",
               [metrics["enjoyment"], metrics["perceived_agency"], metrics["significance"]], [None, None, None])
        record(checks, case, "end and indiv. intention recorded",
               [metrics["complete"], metrics["layers"]["individu"]["committed_intentions"]], [True, 1])
        record(checks, case, "zero causal acts in visited agenda layer",
               metrics["layers"]["agenda-reference"]["committed_intentions"], 0)
    return world_hash


def run(args):
    Session = modules(args.v2, args.p08)
    rules = json.loads(RULES.read_bytes())
    args.out.mkdir(exist_ok=True)
    checks = []
    result = {"scientific": "PARTIAL", "human_sessions": 0, "platform": platform.platform(),
              "python": platform.python_version(),
              "preregistration_sha256": hashlib.sha256(RULES.read_bytes()).hexdigest(),
              "checks": checks}
    try:
        for case in rules["cases"]:
            compare(case, Session, args, rules, checks)
        control = browser(Session, args, rules, checks, capture_enabled=False)
        variant = browser(Session, args, rules, checks, capture_enabled=True)
        record(checks, "browser", "logging and passive views preserve causal hash", variant, control)
    finally:
        result["passed"] = sum(row["ok"] for row in checks)
        result["total"] = len(checks)
        (args.out / "qualified.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(f'{result["passed"]}/{result["total"]} contrôles techniques')
    return 0 if all(row["ok"] for row in checks) else 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base", "v2", "p08", "out"):
        parser.add_argument("--" + name, required=True, type=Path)
    parser.add_argument("--browser", default="/usr/bin/chromium")
    raise SystemExit(run(parser.parse_args()))
