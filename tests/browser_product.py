"""Portable recipe for the actual household browser and restart."""

import argparse
from contextlib import contextmanager
import json
from pathlib import Path
import signal
import subprocess
import sys
import time

from playwright.sync_api import expect, sync_playwright


@contextmanager
def serve(db, *, resume=False):
    cmd = [sys.executable, "-B", "-m", "worldfit", "play", "--db", str(db), "--port", "0"]
    if resume:
        cmd.append("--resume")
    with subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) as process:
        try:
            url = process.stdout.readline().strip()
            if not url.startswith("http://127.0.0.1:"):
                raise RuntimeError(f"Unable to start the local browser host: {process.stderr.read()}")
            yield url
        finally:
            if process.poll() is None:
                process.send_signal(signal.SIGINT)
                process.wait(timeout=15)


def state(page):
    return page.evaluate("fetch('/state').then(r => r.json())")


def run(output, browser_path):
    started = time.monotonic()
    output.mkdir()
    db = output / "foyer.sqlite"
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=browser_path)
        with serve(db) as url:
            page = browser.new_page(viewport={"width": 1280, "height": 900})
            page.goto(url)
            expect(page.get_by_text("900 jetons", exact=True)).to_be_visible(timeout=10000)
            before = state(page)
            assert state(page) == before
            page.get_by_role("button", name="Réserver · Feuilleter un album").click()
            expect(page.get_by_role("status")).to_have_text("Créneau réservé.")
            expect(page.get_by_role("button", name="Réserver · Jouer à la table")).to_be_disabled()
            expect(page.get_by_text("Une personne est déjà engagée sur ce créneau.")).to_be_visible()
            page.get_by_role("button", name="Soutenir un proche · 12 jetons").click()
            expect(page.get_by_role("status")).to_have_text("Partie sauvegardée.")
            assert state(page)["hour"] == 1
            page.get_by_label("Temps à laisser passer").fill("18")
            page.get_by_role("button", name="Attendre", exact=True).click()
            expect(page.get_by_role("status")).to_have_text("Partie sauvegardée.", timeout=150000)
            before = state(page)
            assert before["hour"] == 19 and before["position"] == "Maison"
            page.get_by_role("button", name="Aller à l’atelier").click()
            expect(page.get_by_role("status")).to_contain_text("présentes et disponibles")
            assert state(page) == before
            page.get_by_label("Temps à laisser passer").fill("4")
            page.get_by_role("button", name="Attendre jusqu’à un avis").click()
            expect(page.get_by_role("status")).to_have_text("Un avis vous est parvenu.")
            expect(page.get_by_text("Feuilleter un album · En cours", exact=False)).to_be_visible()
            active = state(page)
            assert active["hour"] == 20
            page.screenshot(path=str(output / "foyer.png"), full_page=True)
            page.close()
        with serve(db, resume=True) as url:
            page = browser.new_page(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
            page.goto(url)
            expect(page.get_by_text("Feuilleter un album · En cours", exact=False)).to_be_visible()
            assert state(page) == active
            page.get_by_label("Temps à laisser passer").fill("1")
            page.get_by_role("button", name="Attendre", exact=True).click()
            expect(page.get_by_text("Feuilleter un album · Terminé", exact=False)).to_be_visible()
            after = state(page)
            executions = [event for event in after["notices"] if event["type"] == "social_agenda_activity"]
            assert [(event["tick"], event["details"]["reservation"]) for event in executions] == [
                (19, active["bookings"][0]["occurrence"]), (20, active["bookings"][0]["occurrence"])
            ]
            assert after["hour"] == 21
            page.screenshot(path=str(output / "reprise-mobile.png"), full_page=True)
            browser_version = browser.version
        browser.close()
    result = {"status": "PASS", "browser": browser_version, "desktop": [1280, 900], "mobile": [390, 844],
              "passive_reads_neutral": True, "overlap_refused": True, "conflicting_move_immutable": True,
              "resumed_hour": active["hour"], "completion_hour": after["hour"], "executions": len(executions),
              "elapsed_seconds": round(time.monotonic() - started, 2)}
    (output / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--chromium", default="/usr/bin/chromium")
    args = parser.parse_args()
    run(args.out.resolve(), args.chromium)
