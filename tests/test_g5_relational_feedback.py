"""Reproducible EXP-06 structural contrasts, with synthetic inputs only."""

from dataclasses import asdict, replace
from decimal import Decimal
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from test_world_boundary import REQUEST, open_world, resolve
from worldfit.relational_feedback import (
    OPENESM_SCALES, Episode, FeedbackAddress, FeedbackDelivery, OrdinalObservation,
    feedback_as_of, require_held_out,
)
from worldfit.world_boundary import Interval


ADDRESS = FeedbackAddress(REQUEST.actor_uid, "fixture:partner", "fixture:domain", 1)
DELIVERY = FeedbackDelivery(ADDRESS, "fixture:origin", "fixture:report", "fixture:transport",
                            True, issued_at=3, received_at=4)
DEVELOPMENT = Episode("dev:unit", "dev:episode", ("dev:actor", "dev:partner"), Interval(0, 3))
EVALUATION = Episode("eval:unit", "eval:episode", (ADDRESS.receiver_uid, ADDRESS.subject_uid),
                     Interval(3, 10))


def witness(case, **data):
    target = os.environ.get("P11_EXP06_EVIDENCE")
    if target:
        with Path(target).open("a", encoding="utf-8") as file:
            file.write(json.dumps({"case": case, **data}, sort_keys=True, default=str) + "\n")


class RelationalFeedbackTests(unittest.TestCase):
    def test_matched_receipt_contrast_uses_engine_commit_and_notify(self):
        require_held_out([DEVELOPMENT], [EVALUATION])
        arms = {
            "addressed": (4, None),
            "late": (9, None),
            "same_origin_copy": (4, 9),
        }
        cases = {}
        with TemporaryDirectory() as directory:
            for arm, (received_at, copy_at) in arms.items():
                with self.subTest(arm=arm), open_world(Path(directory) / f"{arm}.sqlite") as world:
                    receipt = world.engage(resolve(world), tick=3)
                    before_notify = world.observe(ADDRESS.receiver_uid, tick=3)
                    wrong_audience = world.observe(ADDRESS.subject_uid, tick=3)
                    self.assertEqual(len(before_notify), 1)
                    self.assertEqual(wrong_audience, [])
                    before = world.head()
                    attempts = [(received_at, world.notify(receipt, tick=received_at))]
                    self.assertEqual(attempts[0][1], "received")
                    delivery = replace(DELIVERY, origin_uid=receipt.request.occurrence_uid,
                                       issued_at=receipt.committed_at.tick, received_at=received_at)
                    journal = [delivery]
                    if copy_at is not None:
                        attempts.append((copy_at, world.notify(receipt, tick=copy_at)))
                        self.assertEqual(attempts[-1][1], "duplicate")
                        journal.append(replace(delivery, delivery_uid="fixture:relay", received_at=copy_at))
                    self.assertEqual(world.head(), before)
                    projections = {tick: feedback_as_of(journal, address=ADDRESS, tick=tick)
                                   for tick in (3, 4, 9)}
                    self.assertEqual(projections[3].first_receipts, ())
                    self.assertEqual(projections[4].first_receipts,
                                     () if arm == "late" else (delivery,))
                    self.assertEqual(projections[4].copies, ())
                    self.assertEqual(projections[9].first_receipts, (delivery,))
                    self.assertEqual(projections[9].copies, tuple(journal[1:]))
                    cases[arm] = receipt, before
                    witness(arm, episode=asdict(EVALUATION), action=asdict(REQUEST),
                            baseline={"ordinal": None}, exposure="fixture:same-exposure",
                            context=asdict(ADDRESS), commit=asdict(receipt), visibility_at_commit=before_notify,
                            wrong_audience=wrong_audience, notify_attempts=attempts, head_before=before,
                            head_after=world.head(), journal=list(map(asdict, journal)),
                            projections={tick: asdict(view) for tick, view in projections.items()},
                            independent_outcome=None)
        self.assertEqual(cases["addressed"], cases["late"])
        self.assertEqual(cases["addressed"], cases["same_origin_copy"])

    def test_exact_address_and_missing_receipt(self):
        other_addresses = (
            replace(ADDRESS, receiver_uid="fixture:stranger"),
            FeedbackAddress(ADDRESS.subject_uid, ADDRESS.receiver_uid, ADDRESS.domain_uid, ADDRESS.version),
            replace(ADDRESS, subject_uid="fixture:other-object"),
            replace(ADDRESS, domain_uid="fixture:other-domain"),
            replace(ADDRESS, version=2),
        )
        pending = replace(DELIVERY, received_at=None)
        journal = [pending, *(replace(DELIVERY, address=address) for address in other_addresses)]
        view = feedback_as_of(journal, address=ADDRESS, tick=9)
        self.assertEqual((view.first_receipts, view.copies), ((), ()))
        self.assertIsNone(pending.received_at)
        witness("address_scope_and_missing_receipt", address=asdict(ADDRESS), tick=9,
                journal=list(map(asdict, journal)), result=asdict(view))

    def test_replay_preserves_first_receipt_and_distinct_origins_are_only_reports(self):
        copy = replace(DELIVERY, delivery_uid="fixture:late-copy", received_at=8)
        other_origin = replace(copy, origin_uid="fixture:other-origin", delivery_uid="fixture:other")
        journal = [other_origin, copy, DELIVERY, DELIVERY]
        view = feedback_as_of(journal, address=ADDRESS, tick=8)
        self.assertEqual(view.first_receipts, (DELIVERY, other_origin))
        self.assertEqual(view.copies, (copy,))
        self.assertEqual(view, feedback_as_of(reversed(journal), address=ADDRESS, tick=8))
        witness("replay_copy_and_distinct_origin", journal=list(map(asdict, journal)), tick=8,
                result=asdict(view))

    def test_conflicts_do_not_change_as_of_prefix(self):
        cases = (
            ("conflicting feedback provenance",
             replace(DELIVERY, delivery_uid="fixture:changed-copy", received_at=8, reported_value=False)),
            ("conflicting delivery identity", replace(DELIVERY, received_at=8)),
        )
        for error, conflict in cases:
            with self.subTest(error=error):
                journal = [DELIVERY, conflict]
                prefix = feedback_as_of(journal, address=ADDRESS, tick=7)
                self.assertEqual(prefix.first_receipts, (DELIVERY,))
                with self.assertRaisesRegex(ValueError, error) as refusal:
                    feedback_as_of(journal, address=ADDRESS, tick=8)
                self.assertEqual(feedback_as_of(journal, address=ADDRESS, tick=7), prefix)
                witness("rejected_conflict", journal=list(map(asdict, journal)), prefix_at=7,
                        prefix=asdict(prefix), refused_at=8, reason=str(refusal.exception))

    def test_receipt_before_issue_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "receipt precedes issue") as refusal:
            replace(DELIVERY, received_at=2)
        witness("rejected_premature_receipt", issued_at=3, received_at=2, reason=str(refusal.exception))

    def test_ordinal_values_missingness_and_questionnaire_time_stay_intact(self):
        rows = [OrdinalObservation("fixture:participant", "fixture:block-1", item, bound,
                                   Decimal("1.125")) for item, bound in OPENESM_SCALES.items()]
        rows += [OrdinalObservation("fixture:participant", "fixture:block-2", item, None, None)
                 for item in OPENESM_SCALES]
        rows.append(OrdinalObservation("fixture:participant", "fixture:block-3", "rumination",
                                       None, Decimal("9.25"), "fixture:item-not-answered"))
        self.assertEqual([row.value for row in rows[:9]], list(OPENESM_SCALES.values()))
        self.assertEqual([row.value for row in rows[9:]], [None] * 10)
        self.assertEqual([row.questionnaire_elapsed_hours for row in rows[9:]],
                         [None] * 9 + [Decimal("9.25")])
        witness("ordinal_and_missing", observations=list(map(asdict, rows)))

    def test_refuse_values_outside_the_qualified_item_scales(self):
        for item, value in (("feel_loved", 0), ("rumination", 6), ("suppression", True),
                            ("rely_on", 1.0), ("feedback", 1)):
            with self.subTest(item=item, value=value):
                with self.assertRaises(ValueError) as refusal:
                    OrdinalObservation("fixture:participant", "fixture:block", item, value, None)
                witness("rejected_ordinal", item=item, value=value, reason=str(refusal.exception))

    def test_evaluation_separation_rejects_each_leakage_path(self):
        require_held_out([DEVELOPMENT], [EVALUATION])
        witness("separate_evaluation", development=asdict(DEVELOPMENT), evaluation=asdict(EVALUATION))
        cases = (
            ("shared unit_uid", replace(EVALUATION, unit_uid=DEVELOPMENT.unit_uid)),
            ("shared episode_uid", replace(EVALUATION, episode_uid=DEVELOPMENT.episode_uid)),
            ("shared person_uid", replace(EVALUATION, person_uids=("eval:actor", "dev:partner"))),
            ("overlapping periods", replace(EVALUATION, period=Interval(2, 10))),
        )
        for error, episode in cases:
            with self.subTest(error=error):
                with self.assertRaisesRegex(ValueError, error) as refusal:
                    require_held_out([DEVELOPMENT], [episode])
                witness("rejected_evaluation_leakage", development=asdict(DEVELOPMENT),
                        evaluation=asdict(episode), reason=str(refusal.exception))
        with self.assertRaisesRegex(ValueError, "both required"):
            require_held_out([DEVELOPMENT], [])
