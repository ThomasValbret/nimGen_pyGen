"""Integration contrasts for the P11 producer fixture."""
from dataclasses import asdict, replace
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from worldfit import _p05j_e as population
from worldfit import _p05j_h as transport
from worldfit import _p05j_market_fixture as market
from worldfit.world_boundary import Authority, CALENDAR, Interval, MANDATES, RIGHTS, Refusal
from worldfit.world_ports import Command, Permission, Port, WorldPorts


def fixture():
    scopes = [["reserve_slot", "J", "agenda"], ["reserve_order", "J", "food"],
              ["dispatch", "J", "b"]]
    registry = {
        "version": 0, "rule": {"start": 0, "end": 100, "scope": scopes},
        "rights": [{"id": uid, "subject": "b", "jurisdiction": "J", "status": "recognized",
                    "start": 0, "end": 100} for uid in ("agenda", "food", "b")],
        "mandates": {"m": {"principal": "registrar", "agent": "b", "start": 0, "end": 100,
                           "scope": scopes, "parent": None, "root_authorized": True}},
        "revocation_effect": "emit",
    }
    journey = transport.Transport(
        0, {"NS": transport.Link("N", "S", 1, 2, 7, 0)}, {"b": ("N", 1)}, {}, 10,
    )
    people = population.init_state()
    for person in ("b", "c"):
        people = population.transition(people, {"kind": "entry", "id": "entry:" + person,
                                                "uid": person, "tick": 0, "residence": "N"})
    ports = (
        Port("D", "D", "agenda", "place", {"capacity": 1, "reservations": []}),
        Port("F", "F", "book", None, market.open_book()),
        Port("G", "G", "registry", None, registry),
        Port("H", "H", "route-person", "person",
             {"transport": asdict(journey), "departures": {}, "origin_tick": 0, "quantum_us": 10}),
        Port("E", "E", "population", None,
             {"population": people, "transport_keys": {"b": "H"}, "applied": {},
              "active_departures": {}}),
    )
    return ports, tuple(Authority(port.authority_key, port.kind, PROFILE_SOURCE, Interval(0, 100))
                        for port in ports)


PROFILE_SOURCE = "fixture:P05J"


def command(occurrence, key, version, action, payload, *, permission=False, actor="b"):
    return Command(occurrence, key, key, version, action, actor, payload,
                   Permission("G", 0, "m", "J") if permission else None)


def slot(occurrence="d1", version=0, **changes):
    return command(occurrence, "D", version, "reserve_slot",
                   {"start": 20, "end": 50, "quantity": 1, "unit_uid": "place"} | changes,
                   permission=True)


def order(occurrence="f1", version=0, **changes):
    return command(occurrence, "F", version, "reserve_order",
                   {"seller": "s", "currency": "X", "good": "food", "quantity": 2, "price": 3} | changes,
                   permission=True)


class OwnerPortTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "ports.sqlite"
        self.ports, self.owners = fixture()
        self.world = WorldPorts.create(self.path, world_uid="producer-reference",
                                       authorities=self.owners, ports=self.ports)
        self.addCleanup(self.world.close)

    def witness(self, case, status, **data):
        if path := os.environ.get("P11_PORT_EVIDENCE"):
            with Path(path).open("a", encoding="utf-8") as stream:
                stream.write(json.dumps({"case": case, "status": status, **data}, sort_keys=True) + "\n")

    def commit(self, request, tick=0):
        proposal = self.world.propose(request, tick=tick)
        return self.world.engage(self.world.resolve(proposal), tick=tick)

    def rejected(self, label, reason, action):
        before = self.world.head()
        with self.assertRaises(Refusal) as failure:
            action()
        self.assertEqual(failure.exception.code, reason)
        self.assertEqual(self.world.head(), before)
        self.witness(label, "refused", code=reason, before=before, after=self.world.head())

    def test_agenda_protocol_replay_and_visibility(self):
        request = slot()
        before = self.world.head()
        proposed = self.world.propose(request, tick=0)
        resolved = self.world.resolve(proposed)
        self.assertEqual(self.world.head(), before)
        self.assertEqual(self.world.observe("b", tick=0), [])
        receipt = self.world.engage(resolved, tick=0)
        self.assertEqual([r.schema_uid for r in receipt.reads], [CALENDAR, RIGHTS, MANDATES])
        self.assertEqual([r.version for r in receipt.reads], [0, 0, 0])
        self.assertEqual([stamp.phase for stamp in (receipt.proposed_at, receipt.resolved_at,
                                                    receipt.committed_at)],
                         ["propose", "resolve", "commit"])
        self.assertEqual(self.world.balance("D", tick=20), {
            "unit": "place", "capacity": 1, "reserved": 1, "available": 0,
        })
        self.assertEqual(self.world.balance("D", tick=50)["available"], 1)
        committed = self.world.head()
        self.assertEqual(self.commit(request, 60), receipt)
        self.assertEqual(self.world.receipt("d1"), receipt)
        self.assertEqual(self.world.notify(receipt, tick=0), "received")
        self.assertEqual(self.world.notify(receipt, tick=0), "duplicate")
        self.assertEqual(self.world.observe("c", tick=100), [])
        self.assertEqual(len(self.world.observe("b", tick=100)), 1)
        self.assertEqual(self.world.head(), committed)
        self.witness("agenda_commit_replay", "committed", fact=receipt.fact,
                     versions=[r.version for r in receipt.reads], balance=self.world.balance("D", tick=20),
                     head=committed)
        self.rejected("agenda_conflicting_occurrence", "occurrence_conflict",
                      lambda: self.commit(slot(quantity=2)))

    def test_agenda_refuses_wrong_unit_and_contending_interval(self):
        self.rejected("agenda_foreign_unit", "unit_mismatch",
                      lambda: self.commit(slot(unit_uid="hour")))
        self.commit(slot())
        self.rejected("agenda_occupied", "owner_refused",
                      lambda: self.commit(slot("d2", 1, start=30, end=45)))
        self.commit(slot("d3", 1, start=50, end=60))
        self.witness("agenda_adjacent", "committed",
                     at_49=self.world.balance("D", tick=49), at_50=self.world.balance("D", tick=50))

    def test_authority_unique_and_mandatory(self):
        old = self.owners[0]
        self.assertRaisesRegex(ValueError, "overlapping authority", WorldPorts.create,
                               self.path.with_name("overlap.sqlite"), world_uid="invalid",
                               authorities=(*self.owners, replace(old, owner_uid="other", version=1)),
                               ports=self.ports)
        self.assertFalse(self.path.with_name("overlap.sqlite").exists())
        self.witness("overlapping_authorities", "refused", key="D",
                     intervals=[[0, 100], [0, 100]], versions=[0, 1])
        self.rejected("foreign_owner", "foreign_owner",
                      lambda: self.commit(replace(slot(), owner_uid="F")))
        self.rejected("missing_registry_permission", "permission_missing",
                      lambda: self.commit(replace(slot(), permission=None)))

    def test_authority_turnover_with_half_open_bounds(self):
        d = self.owners[0]
        path = self.path.with_name("turnover.sqlite")
        owners = (replace(d, validity=Interval(0, 50)),
                  replace(d, owner_uid="D-next", version=1, validity=Interval(50, 100)),
                  *self.owners[1:])
        with WorldPorts.create(path, world_uid="turnover", authorities=owners, ports=self.ports) as world:
            past = world.propose(slot(end=50), tick=0)
            first = world.engage(world.resolve(past), tick=0)
            crossing = world.propose(slot("crossing", 1, start=45, end=60), tick=0)
            with self.assertRaisesRegex(Refusal, "authority_inactive"):
                world.resolve(crossing)
            current = replace(slot("next", 1, start=50, end=60), owner_uid="D-next")
            next_receipt = world.engage(world.resolve(world.propose(current, tick=50)), tick=50)
            self.assertEqual((first.authority.version, next_receipt.authority.version), (0, 1))
            self.witness("authority_half_open", "committed", previous=asdict(first.authority),
                         following=asdict(next_receipt.authority))

    def test_stale_agenda_and_revocation_before_engage(self):
        request = slot()
        resolution = self.world.resolve(self.world.propose(request, tick=0))
        revoked = command("revoke", "G", 0, "revoke_mandate",
                          {"mandate_uid": "m", "receipt_tick": 12}, actor="registrar")
        self.commit(revoked, 2)
        self.rejected("registry_version_changed", "stale_permission",
                      lambda: self.world.engage(resolution, tick=2))
        newer = replace(request, permission=replace(request.permission, expected_version=1))
        self.rejected("registry_effect_before_notice", "permission_denied",
                      lambda: self.commit(newer, 2))
        self.assertEqual(self.world.read("D")["version"], 0)

    def test_owner_refuses_stale_writes(self):
        resolved = self.world.resolve(self.world.propose(slot("contender"), tick=0))
        self.commit(slot())
        self.rejected("agenda_stale_resolution", "stale_version",
                      lambda: self.world.engage(resolved, tick=0))

    def test_book_separates_currency_and_goods_and_replays_once(self):
        receipt = self.commit(order())
        expected = {"currency": {"X": {"total": 16, "reserved": 6, "available": 10},
                                 "Y": {"total": 9, "reserved": 0, "available": 9}},
                    "goods": {"food": {"total": 3, "reserved": 2, "available": 1, "in_transit": 0},
                              "tool": {"total": 1, "reserved": 0, "available": 1, "in_transit": 0}}}
        self.assertEqual(receipt.fact["balance"], expected)
        self.assertEqual(self.world.balance("F"), expected)
        self.assertEqual(self.commit(order()), receipt)
        self.witness("book_unit_balances", "committed", balance=expected, version=receipt.version,
                     order=receipt.fact["order"])
        self.rejected("book_reserved_stock_shortage", "order_unfilled",
                      lambda: self.commit(order("f2", 1)))
        self.rejected("book_unsupported_counterparty_currency", "owner_refused",
                      lambda: self.commit(order("f3", 1, currency="Y", quantity=1)))

    def test_presence_requires_arrival_and_preserves_residence(self):
        dispatch = command("dispatch", "H", 0, "dispatch", {"cargo": "b", "route": ["NS"],
                                                            "unit_uid": "person"}, permission=True)
        departed = self.commit(dispatch)
        to_presence = command("depart", "E", 0, "record_departure",
                              {"person_uid": "b", "transport_receipt": departed.occurrence_uid})
        self.commit(to_presence)
        self.assertEqual(self.world.presence("E", "N"), {"physical": 1, "residents": 2, "world": 2})
        pending = command("arrive", "E", 1, "record_arrival", {"person_uid": "b",
                                                              "transport_receipt": "forged"})
        self.rejected("arrival_without_receipt", "transport_receipt_missing",
                      lambda: self.commit(pending))
        self.rejected("departure_is_not_arrival", "transport_receipt_used",
                      lambda: self.commit(replace(pending, payload=pending.payload |
                                                 {"transport_receipt": "dispatch"})))
        self.commit(command("delay", "H", 1, "advance", {"availability": {"NS": False}}), 10)
        before = self.world.head()
        with WorldPorts(self.path, expected_anchor=self.world.source_anchor) as resumed:
            self.assertEqual(resumed.head(), before)
            self.assertEqual(resumed.read("H")["state"]["transport"]["trips"]["b"]["remaining"], 2)
            self.assertEqual(resumed.presence("E", "S"), {"physical": 0, "residents": 0, "world": 2})
        self.commit(command("progress", "H", 2, "advance", {"availability": {"NS": True}}), 20)
        early = replace(pending, payload=pending.payload | {"transport_receipt": "progress"})
        self.rejected("progress_without_arrival", "arrival_unconfirmed", lambda: self.commit(early, 20))
        arrived = self.commit(command("land", "H", 3, "advance", {}), 30)
        bound = replace(pending, payload=pending.payload | {"transport_receipt": "land"})
        final = self.commit(bound, 30)
        self.assertEqual(self.commit(bound, 30), final)
        self.assertEqual(final.fact, {"person_uid": "b", "source_receipt": "land", "effective_tick": 30,
                                      "location": "S", "residence": "N"})
        self.assertEqual(self.world.presence("E", "S"), {"physical": 1, "residents": 0, "world": 2})
        self.assertEqual(self.world.presence("E", "N"), {"physical": 1, "residents": 2, "world": 2})
        e_state = self.world.read("E")["state"]["population"]
        self.assertEqual([population.resident_ledger(e_state, site)["residual"] for site in ("N", "S")], [0, 0])
        self.assertEqual(arrived.fact["balance"], {
            "quantity": {"unit": "person", "held": 1, "lost": 0, "in_transit": 0, "total": 1},
            "energy_J": 3,
        })
        self.witness("delayed_arrival_presence", "committed", departure=departed.fact, arrival=arrived.fact,
                     projection=final.fact, resumed_head=before, N=self.world.presence("E", "N"),
                     S=self.world.presence("E", "S"))
        self.rejected("arrival_receipt_reused", "transport_receipt_used",
                      lambda: self.commit(replace(bound, occurrence_uid="duplicate", expected_version=2), 30))
        self.rejected("settlement_authority_open", "unsupported_action",
                      lambda: self.commit(replace(bound, action="settle", occurrence_uid="settle"), 30))

    def test_atomic_failure_and_resume(self):
        resolution = self.world.resolve(self.world.propose(order(), tick=0))
        before = self.world.head()

        def fail(stage):
            if stage == "before_commit":
                raise RuntimeError(stage)

        with self.assertRaisesRegex(RuntimeError, "before_commit"):
            self.world.engage(resolution, tick=0, hook=fail)
        with WorldPorts(self.path, expected_anchor=self.world.source_anchor) as fresh:
            self.assertEqual(fresh.head(), before)
            self.assertIsNone(fresh.receipt("f1"))
            self.assertEqual(fresh.observe("b", tick=0), [])
            after = fresh.engage(resolution, tick=0)
            self.assertEqual(fresh.receipt("f1"), after)
            self.witness("precommit_rollback_and_retry", "committed", before=before,
                         after=fresh.head(), amount=after.fact["order"]["qty"])

    def test_competing_connections_share_one_commit(self):
        request = slot()
        resolved = self.world.resolve(self.world.propose(request, tick=0))
        with WorldPorts(self.path) as second:
            competing = second.resolve(second.propose(slot("rival"), tick=0))
            receipt = self.world.engage(resolved, tick=0)
            self.assertEqual(second.engage(resolved, tick=0), receipt)
            self.rejected("second_connection_stale", "stale_version",
                          lambda: second.engage(competing, tick=0))
            self.assertEqual(second.head()[0], 1)

    def test_expired_right_horizon_keeps_agenda_empty(self):
        expired = slot(end=90)
        ports = list(self.ports)
        g = ports[2]
        rights = [right | {"end": 80} if right["id"] == "agenda" else right
                  for right in g.state["rights"]]
        ports[2] = replace(g, state=g.state | {"rights": rights})
        with WorldPorts.create(self.path.with_name("expired.sqlite"), world_uid="expired",
                               authorities=self.owners, ports=ports) as world:
            before = world.head()
            with self.assertRaisesRegex(Refusal, "permission_denied"):
                world.resolve(world.propose(expired, tick=0))
            self.assertEqual(world.head(), before)
            self.witness("right_expires_inside_slot", "refused", code="permission_denied",
                         before=before, after=world.head())

    def test_concurrent_distinct_commands_have_one_winner(self):
        from concurrent.futures import ThreadPoolExecutor
        from threading import Barrier

        rendezvous = Barrier(2)

        def compete(occurrence):
            with WorldPorts(self.path) as connection:
                candidate = connection.resolve(connection.propose(slot(occurrence), tick=0))
                rendezvous.wait(timeout=10)
                try:
                    connection.engage(candidate, tick=0)
                    return "committed"
                except Refusal as exc:
                    return exc.code

        with ThreadPoolExecutor(max_workers=2) as pool:
            outcomes = sorted(pool.map(compete, ("candidate-a", "candidate-b")))
        self.assertEqual(outcomes, ["committed", "stale_version"])
        self.assertEqual(self.world.head()[0], 1)
        balance = self.world.balance("D", tick=20)
        self.assertEqual((balance["reserved"], balance["available"]), (1, 0))
        self.witness("concurrent_owner_writes", "committed", outcomes=outcomes,
                     commits=self.world.head()[0], balance=balance)

    def test_registry_authority_turnover_invalidates_proposal(self):
        g = self.owners[2]
        owners = (*self.owners[:2], replace(g, validity=Interval(0, 10)),
                  replace(g, owner_uid="G-next", version=1, validity=Interval(10, 100)),
                  *self.owners[3:])
        with WorldPorts.create(self.path.with_name("registry-turnover.sqlite"), world_uid="g-turnover",
                               authorities=owners, ports=self.ports) as world:
            request = order()
            resolution = world.resolve(world.propose(request, tick=0))
            before = world.head()
            with self.assertRaisesRegex(Refusal, "stale_read"):
                world.engage(resolution, tick=10)
            self.assertEqual(world.head(), before)
            fresh = world.resolve(world.propose(request, tick=10))
            receipt = world.engage(fresh, tick=10)
            self.assertEqual(receipt.dependencies[0].version, 1)
            self.witness("registry_authority_turnover", "refused_then_committed", code="stale_read",
                         old_authority=asdict(resolution.dependencies[0]),
                         new_authority=asdict(receipt.dependencies[0]))
