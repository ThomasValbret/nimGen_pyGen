"""EXP-07 reference contrast against the delivered ENGINE-01 owner ports."""

from collections import Counter
from contextlib import ExitStack
from dataclasses import asdict, replace
from fractions import Fraction
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from worldfit import _p05j_e as population
from worldfit import _p05j_g as registry
from worldfit._p08_store import Store
from worldfit.world_boundary import Refusal
from worldfit.world_ports import WorldPorts

from test_world_ports import command, fixture


PREREGISTRATION = Path(__file__).resolve().parents[1] / 'audit/implementation/resolution/preregistration.json'
DESIGN = json.loads(PREREGISTRATION.read_bytes())


def inputs(pairs):
    ports, owners = fixture()
    port = ports[2]
    template = next(row for row in port.state['rights'] if row['id'] == 'b')
    rights = [row for row in port.state['rights'] if row != template]
    rights.extend(template | {'subject': subject, 'id': target} for subject, target in pairs)
    return (*ports[:2], replace(port, state=port.state | {'rights': rights}), *ports[3:]), owners


def rights_view(state):
    """The declared marginal candidate and its omitted joint relation."""
    rights = state['ports']['G']['state']['rights']
    jurisdiction = DESIGN['domain']['jurisdiction']
    subjects = sorted({row['subject'] for row in rights})
    joint = {subject: registry.rights_at(rights, subject, 0, jurisdiction) for subject in subjects}
    return {
        'per_subject': {subject: len(targets) for subject, targets in joint.items()},
        'per_target': dict(Counter(target for targets in joint.values() for target in targets)),
    }, joint


def state_at(world, store, tick):
    state = store.restore()
    return {
        'head': world.head(),
        'state': state,
        'H_balance': world.balance('H'),
        'E_presence': {site: world.presence('E', site) for site in ('N', 'S')},
        'E_resident_ledger': {site: population.resident_ledger(state['ports']['E']['state']['population'], site)
                              for site in ('N', 'S')},
        'visible_to_b': world.observe('b', tick=tick),
    }


def commit(world, request, tick):
    return world.engage(world.resolve(world.propose(request, tick=tick)), tick=tick)


def checkpoint_sequences(store):
    return [row['seq'] for row in store.db.execute('SELECT seq FROM checkpoints ORDER BY seq')]


def journal(store):
    entries = [dict(row) for row in store.db.execute('SELECT * FROM journal ORDER BY seq')]
    for row in entries:
        for field in ('payload', 'fact'):
            row[field] = json.loads(row[field])
    return entries


class CheckpointCut(Exception):
    pass


def interrupt_checkpoint(stage):
    if stage == 'before_commit':
        raise CheckpointCut(stage)


class ResolutionTests(unittest.TestCase):
    def resumed(self, stack, path, world, store, expected):
        anchor = world.source_anchor
        self.assertEqual(checkpoint_sequences(store), [0])
        with self.assertRaisesRegex(CheckpointCut, 'before_commit'):
            store.compact(hook=interrupt_checkpoint)
        world.close()
        store.close()
        world = stack.enter_context(WorldPorts(path, expected_anchor=anchor))
        store = Store(path)
        stack.callback(store.close)
        tick = DESIGN['cut']['tick_us']
        self.assertEqual(checkpoint_sequences(store), [0])
        self.assertEqual(state_at(world, store, tick), expected)
        store.compact()
        checkpoint = expected['head'][0]
        self.assertEqual(checkpoint_sequences(store), [0, checkpoint])
        world.close()
        store.close()
        world = stack.enter_context(WorldPorts(path, expected_anchor=anchor))
        store = Store(path)
        stack.callback(store.close)
        self.assertEqual(checkpoint_sequences(store), [0, checkpoint])
        self.assertEqual(state_at(world, store, tick), expected)
        return world, store, {'tick_us': tick, 'source_anchor': anchor,
                              'interruption': 'before_commit', 'after_interruption': [0],
                              'after_compaction': [0, checkpoint], 'restored_head': expected['head']}

    def run_arm(self, path, name, *, treatment, recover):
        ports, owners = inputs(DESIGN['domain']['states'][name])
        with ExitStack() as stack:
            world = stack.enter_context(WorldPorts.create(path, world_uid=DESIGN['domain']['world'],
                                                          authorities=owners, ports=ports))
            store = Store(path)
            stack.callback(store.close)
            initial = state_at(world, store, 0)
            dispatch = command('dispatch', 'H', 0, 'dispatch',
                               {'cargo': 'b', 'route': ['NS'], 'unit_uid': 'person'}, permission=True)
            registry_state = initial['state']['ports']['G']['state']
            self.assertTrue(registry.competence(registry_state['rule'], registry_state['mandates'],
                                                'm', 'b', 'dispatch', 'J', 'b', 0))
            outcome = 'control_no_intervention'
            if treatment and name == 'crossed':
                with self.assertRaises(Refusal) as failure:
                    commit(world, dispatch, 0)
                outcome = failure.exception.code
                self.assertEqual(outcome, 'permission_denied')
                self.assertEqual(state_at(world, store, 0), initial)
            if treatment and name == 'aligned':
                departure = commit(world, dispatch, 0)
                self.assertEqual(departure.fact['earliest_tick'], 20)
                self.assertEqual([owner.authority_key for owner in departure.dependencies], ['G'])
                transfer = command('depart', 'E', 0, 'record_departure',
                                   {'person_uid': 'b', 'transport_receipt': 'dispatch'})
                self.assertEqual(commit(world, transfer, 0).dependencies, (departure.authority,))
                outcome = 'committed'
            snapshots = {'0': state_at(world, store, 0)}
            guard = None
            for time, availability in DESIGN['intervention']['availability_by_tick_us'].items():
                tick = int(time)
                advance = command(f'advance:{time}', 'H', world.read('H')['version'], 'advance',
                                  {'availability': availability})
                arrived = commit(world, advance, tick)
                snapshots[time] = state_at(world, store, tick)
                if recover and tick == DESIGN['cut']['tick_us']:
                    world, store, guard = self.resumed(stack, path, world, store, snapshots[time])
            horizon = DESIGN['domain']['horizon_us']
            self.assertEqual(arrived.committed_at.tick, 30)
            arrival = command('arrive', 'E', world.read('E')['version'], 'record_arrival',
                              {'person_uid': 'b', 'transport_receipt': arrived.occurrence_uid})
            receipts = {'dispatch': asdict(dispatch), 'dispatch_outcome': outcome}
            active = treatment and name == 'aligned'
            if active:
                final = commit(world, arrival, horizon)
                self.assertEqual(final.dependencies, (arrived.authority,))
                self.assertEqual(final.fact, {'person_uid': 'b', 'source_receipt': 'advance:30',
                                             'effective_tick': 30, 'location': 'S', 'residence': 'N'})
                self.assertEqual(final.committed_at.tick, 31)
                before = state_at(world, store, horizon)
                self.assertEqual(commit(world, arrival, horizon), final)
                with self.assertRaises(Refusal) as duplicate:
                    commit(world, replace(arrival, occurrence_uid='duplicate', expected_version=2), horizon)
                self.assertEqual(duplicate.exception.code, 'transport_receipt_used')
                self.assertEqual(state_at(world, store, horizon), before)
                receipts.update({'replay': final.occurrence_uid, 'second_occurrence': duplicate.exception.code})
            snapshots[str(horizon)] = state_at(world, store, horizon)
            self.verify_invariants(initial, snapshots, active)
            final_person = snapshots[str(horizon)]['state']['ports']['E']['state']['population']['people']['b']
            outcome_vector = [int(world.receipt('dispatch') is not None),
                              int('b' in snapshots['10']['state']['ports']['H']['state']['transport']['trips']),
                              int(final_person['location'] == 'S')]
            self.assertEqual(store.verify_archive(), world.head()[0])
            return {'initial': initial, 'observations': snapshots, 'commands': receipts,
                    'binary': outcome_vector, 'journal': journal(store)}, guard

    def verify_invariants(self, initial, snapshots, active):
        for time, snapshot in snapshots.items():
            state = snapshot['state']
            self.assertEqual(state['authorities'], initial['state']['authorities'])
            for bindings in state['authorities'].values():
                self.assertEqual(sum(row['validity']['start'] <= int(time) < row['validity']['end']
                                     for row in bindings), 1)
            self.assertEqual(state['ports']['G'], initial['state']['ports']['G'])
            person = state['ports']['E']['state']['population']['people']
            self.assertEqual({uid: row['residence'] for uid, row in person.items()}, {'b': 'N', 'c': 'N'})
            self.assertEqual([v['residual'] for v in snapshot['E_resident_ledger'].values()], [0, 0])
            self.assertTrue(all(v['world'] == 2 for v in snapshot['E_presence'].values()))
            in_h_trip = int(active and int(time) < 30)
            self.assertEqual(snapshot['H_balance'], {
                'quantity': {'unit': 'person', 'held': 1 - in_h_trip, 'in_transit': in_h_trip,
                             'lost': 0, 'total': 1}, 'energy_J': 3 if active else 10,
            })
            in_e_trip = int(active and int(time) < 31)
            self.assertEqual([uid for uid, row in person.items() if row['journey']], ['b'] if in_e_trip else [])
            if in_e_trip:
                self.assertEqual(person['b']['journey']['arrival'], 20)
            if in_h_trip:
                trips = state['ports']['H']['state']['transport']['trips']
                self.assertEqual(list(trips), ['b'])
                self.assertEqual(trips['b']['remaining'], 1 if int(time) == 20 else 2)
            self.assertEqual(sum(v['physical'] for v in snapshot['E_presence'].values()) + in_e_trip, 2)
            self.assertEqual(snapshot['E_presence']['S']['physical'], int(active and int(time) == 31))
        self.assertEqual(snapshots['31']['head'][0], 6 if active else 3)

    def test_equal_margins_have_different_interventional_effects(self):
        results = {}
        cuts = {}
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for state in DESIGN['domain']['states']:
                results[state] = {}
                for name, treatment in (('control', False), ('intervention', True)):
                    tag = f'{state}-{name}'
                    run, _ = self.run_arm(root / f'{tag}.sqlite', state, treatment=treatment, recover=False)
                    recovered, cut = self.run_arm(root / f'{tag}-cut.sqlite', state, treatment=treatment, recover=True)
                    self.assertEqual(recovered, run)
                    results[state][name] = run
                    cuts[tag] = cut

        a = results['aligned']['intervention']['initial']['state']
        b = results['crossed']['intervention']['initial']['state']
        self.assertEqual(a | {'ports': a['ports'] | {'G': b['ports']['G']}}, b)
        self.assertEqual(a['ports']['G']['state'] | {'rights': b['ports']['G']['state']['rights']},
                         b['ports']['G']['state'])
        margins, joint_a = rights_view(a)
        other_margins, joint_b = rights_view(b)
        self.assertEqual(margins, other_margins)
        self.assertEqual(margins, DESIGN['domain']['margins'])
        self.assertNotEqual(joint_a, joint_b)
        contrasts = {name: [treated - control for treated, control in
                            zip(arms['intervention']['binary'], arms['control']['binary'], strict=True)]
                     for name, arms in results.items()}
        self.assertEqual(contrasts, DESIGN['observables']['contrasts_treatment_minus_control'])
        gaps = [abs(left - right) for left, right in zip(*contrasts.values(), strict=True)]
        bounds = [str(Fraction(gap, 2)) for gap in gaps]
        self.assertEqual(bounds, ['1/2', '1/2', '1/2'])
        if output := os.environ.get('P11_RESOLUTION_EVIDENCE'):
            evidence = {'status': 'REJECT_MARGINAL_CANDIDATE_EXACT', 'arms': results,
                        'recovery_equal_to_continuous': cuts, 'margins': margins,
                        'joint': {'aligned': joint_a, 'crossed': joint_b},
                        'intervention_contrasts': contrasts, 'minimax_absolute_error_lower_bounds': bounds}
            with Path(output).open('x', encoding='utf-8') as stream:
                json.dump(evidence, stream, indent=2, sort_keys=True, ensure_ascii=False)
                stream.write('\n')
