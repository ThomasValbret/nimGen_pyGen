"""Contrats locaux IMP-01 sur les profils de persistance P08."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from test_world_circuits import SHIP
from test_world_ports import order

if sys.platform == "linux":
    from audit.implementation.storage_profiles import campaign as bench

@unittest.skipUnless(sys.platform == "linux", "banc SIGKILL et compteurs /proc Linux")
class StorageProfiles(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def test_matched_profiles_and_cold_compaction(self):
        for workload in bench.WORKLOADS:
            with self.subTest(workload=workload):
                runs = [bench.benchmark(self.root / f"{workload}-{profile}.sqlite", profile, workload)
                        for profile in bench.PROFILES]
                bench.compare(runs)
                snapshot, diff, boundary = runs
                head = snapshot["state"]["head"][0]
                self.assertEqual(snapshot["layout"]["checkpoints"], list(range(head + 1)))
                self.assertEqual(diff["layout"]["checkpoints"], [0])
                self.assertEqual(boundary["layout"]["suffix_rows"], head)
                self.assertTrue(all(r["compacted_layout"]["suffix_rows"] == 0 for r in runs))
                self.assertEqual(len({r["state"]["head"][1] for r in runs}), 3)
                self.assertEqual(len({r["state"]["head"][2] for r in runs}), 1)
                self.assertEqual(snapshot["state"]["score"], "2/3" if workload == "fret_pratiques" else "1/4")
                self.assertEqual(snapshot["state"]["balance"]["F"]["currency"]["X"]["reserved"], 0)

    def test_process_cuts_and_retries(self):
        for workload in bench.WORKLOADS:
            for profile in bench.PROFILES:
                for cut in bench.CUTS:
                    with self.subTest(workload=workload, profile=profile, cut=cut):
                        directory = self.root / f"{workload}-{profile}-{cut}"
                        directory.mkdir()
                        result = bench.fault(directory / "live.sqlite", profile, workload, cut)
                        self.assertEqual(result["commit_survived"], cut not in bench.CUTS[:2])
                        self.assertEqual(bool(result["without_wal"]), result["commit_survived"])

    def test_wrong_parent_lost_prefix_and_missing_audience(self):
        for profile in bench.PROFILES:
            with self.subTest(profile=profile):
                folder = self.root / profile
                folder.mkdir()
                self.assertEqual(set(bench.negative_controls(folder / "live.sqlite", profile)),
                                 {"wrong_parent", "missing_journal", "missing_audience"})

    def test_incomplete_business_delta_is_atomic(self):
        with bench.create_world(self.root / "world.sqlite", "frontiere") as world:
            bench.execute(world, (order("o1"), 1, None), [])
            head = world.head()
            resolution = world.resolve(world.propose(SHIP, tick=1))
            submit = world._store.append

            def drop_cargo(*args, operations):
                incomplete = [op for op in operations if op[1] != ["ports", "cargo"]]
                self.assertEqual(len(incomplete), len(operations) - 1)
                return submit(*args, operations=incomplete)

            with patch.object(world._store, "append", side_effect=drop_cargo):
                with self.assertRaisesRegex(ValueError, "business delta does not reconstruct"):
                    world.engage(resolution, tick=1)
            self.assertEqual(world.head(), head)
            self.assertIsNone(world.receipt("shipment"))
            self.assertEqual([world.read(k)["version"] for k in ("F", "cargo")], [1, 0])
            self.assertEqual(world.engage(resolution, tick=1).occurrence_uid, "shipment")
            self.assertEqual([world.read(k)["version"] for k in ("F", "cargo")], [2, 1])

    def test_existing_diff_database_accepts_boundary_writes_on_reopen(self):
        path = self.root / "existing.sqlite"
        with bench.create_world(path, "diff") as world:
            bench.execute(world, (order("o1"), 1, None), [])
            anchor = world.source_anchor
        with bench.open_world(path, "frontiere", anchor) as world:
            bench.execute(world, (SHIP, 1, None), [])
            head = world.head()
        with bench.open_world(path, anchor=anchor) as world:
            self.assertEqual(world.head(), head)
            self.assertIsNotNone(world.receipt("shipment"))
            self.assertEqual(world.balance("cargo")["quantity"]["in_transit"], 2)
