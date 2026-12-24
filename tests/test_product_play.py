import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from worldfit.play_profile import OWNER
from worldfit.play_session import open_play
from worldfit.social_life import SocialWorld
from worldfit.world_boundary import Refusal


class HouseholdPlayTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name)
        self.path = self.directory / "household.sqlite"

    def test_household_support_and_agenda_share_identity_clock_and_balance(self):
        with open_play(self.path, "foyer-a") as session:
            root = session.world.head()
            view = session.view()
            self.assertEqual(root, session.world.head())
            self.assertEqual(view["actor"], "person-0000")
            reserve = session.apply(view["revision"], "reserve", "album")
            with self.assertRaisesRegex(Refusal, "person_conflict"):
                session.apply(reserve["state"]["revision"], "reserve", "table")
            self.assertEqual(session.view(), reserve["state"])
            support = session.apply(reserve["state"]["revision"], "act", "support")
            owner = session.world.read(OWNER)
            snapshot = owner["state"]["snapshot"]
            self.assertEqual(owner["version"], 2)
            self.assertEqual(snapshot["tick"], 1)
            self.assertEqual(snapshot["book"][-1]["actor"], view["actor"])
            self.assertEqual(snapshot["book"][-1]["kind"], "social.support")
            transfer = next(event for event in snapshot["pending"] if event["kind"] == "transfer")
            self.assertEqual(transfer["payload"]["amount"], 12)
            self.assertEqual(snapshot["accounts"]["escrow:" + transfer["id"]], 12)
            self.assertEqual(snapshot["accounts"][view["actor"]], support["state"]["balance"])
            self.assertTrue(SocialWorld.from_snapshot(snapshot).conservation_report()["ok"])
            self.assertEqual(
                session.world.receipt(support["occurrence"]).authority,
                session.world.receipt(reserve["occurrence"]).authority,
            )
            self.assertEqual(support["state"]["bookings"][0]["occurrence"], reserve["occurrence"])
            self.assertNotIn("participants", support["state"]["bookings"][0])
            self.assertNotIn("assents", support["state"]["offers"][0])
            session.apply(2, "advance", None)
            state = session.world.read(OWNER)["state"]["snapshot"]
            self.assertNotIn("escrow:" + transfer["id"], state["accounts"])
            self.assertTrue(SocialWorld.from_snapshot(state).conservation_report()["ok"])

    def test_replay_and_resume_retain_pending_booking_and_receipts(self):
        commands = [("reserve", "table"), ("act", "ask"), ("advance", None)]
        for path in (self.path, self.directory / "replay.sqlite"):
            with open_play(path, "foyer-a") as session:
                for revision, (kind, value) in enumerate(commands):
                    session.apply(revision, kind, value)
                if path == self.path:
                    head, state = session.world.head(), session.view()
                else:
                    self.assertEqual(session.world.head(), head)
                    self.assertEqual(session.view(), state)
        with open_play(self.path, "foyer-a", resume=True) as session:
            self.assertEqual(session.view(), state)
            self.assertEqual(session.apply(0, "reserve", "table")["state"], state)
            self.assertEqual(session.world.head(), head)
            with self.assertRaisesRegex(Refusal, "stale_revision"):
                session.apply(0, "reserve", "album")
            cancelled = session.apply(3, "cancel", state["bookings"][0]["occurrence"])
            self.assertEqual(cancelled["state"]["bookings"][0]["status"], "cancelled")
            self.assertEqual(cancelled["state"]["hour"], state["hour"])

    def test_before_and_after_commit_recovery(self):
        class PowerCut(RuntimeError):
            pass

        for cut, revision in (("before_commit", 0), ("after_commit", 1)):
            path = self.directory / (cut + ".sqlite")

            def fail(phase):
                if phase == cut:
                    raise PowerCut(phase)

            with open_play(path, "foyer-a") as session:
                with self.assertRaises(PowerCut):
                    session.apply(0, "reserve", "album", hook=fail)
            with open_play(path, "foyer-a", resume=True) as session:
                self.assertEqual(session.view()["revision"], revision)
                reply = session.apply(0, "reserve", "album")
                self.assertEqual(reply["state"]["revision"], 1)
                self.assertEqual([x["offer"] for x in reply["state"]["bookings"]], ["album"])
                self.assertEqual(session.world.notify(session.world.receipt(reply["occurrence"]), tick=0), "duplicate")

    def test_resume_rejects_lost_acknowledged_prefix_and_missing_audience(self):
        prefix = self.directory / "prefix.sqlite"
        bookmark = self.path.with_name(self.path.name + ".resume.json")
        with open_play(self.path, "foyer-a"):
            pass
        prefix.write_bytes(self.path.read_bytes())
        with open_play(self.path, "foyer-a", resume=True) as session:
            session.apply(0, "reserve", "album")
        prefix.with_name(prefix.name + ".resume.json").write_bytes(bookmark.read_bytes())
        with self.assertRaisesRegex(ValueError, "plus court"):
            with open_play(prefix, "foyer-a", resume=True):
                self.fail("An incomplete copy was opened")
        with sqlite3.connect(self.path) as database:
            database.execute("DELETE FROM access")
        with self.assertRaisesRegex(ValueError, "destinataires"):
            with open_play(self.path, "foyer-a", resume=True):
                self.fail("A lost audience was accepted")

    def test_same_file_rejects_implicit_replacement_and_foreign_seed(self):
        with open_play(self.path, "foyer-a"):
            with self.assertRaisesRegex(ValueError, "déjà ouverte"):
                with open_play(self.path, "foyer-a", resume=True):
                    self.fail("Concurrent local writer")
        with self.assertRaisesRegex(ValueError, "existe déjà"):
            with open_play(self.path, "foyer-a"):
                self.fail("A saved game was replaced")
        with self.assertRaisesRegex(ValueError, "graine"):
            with open_play(self.path, "foyer-b", resume=True):
                self.fail("A different seed was accepted")
