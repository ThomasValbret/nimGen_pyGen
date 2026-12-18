"""Deterministic design-time kernels. No world engine or empirical constants.

API: run_kernel(kernel_id, inputs, params).
All numerical inputs are exact integers or rational/decimal strings.
Missing information is an error; no kernel supplies an unknown world's value.
"""
from __future__ import annotations
from copy import deepcopy
from fractions import Fraction
import json


class KernelError(Exception):
    def __init__(self, code, message):
        self.code = code
        super().__init__(message)


def fail(code, message):
    raise KernelError(code, message)


def need(obj, key):
    if key not in obj:
        fail("MISSING_INPUT", key)
    return obj[key]


def q(value):
    if isinstance(value, bool) or isinstance(value, float):
        fail("INEXACT_NUMBER", repr(value))
    if not isinstance(value, (int, str, Fraction)):
        fail("INVALID_NUMBER", repr(value))
    try:
        return Fraction(value)
    except (ValueError, ZeroDivisionError):
        fail("INVALID_NUMBER", repr(value))


def nonnegative(value, label):
    value = q(value)
    if value < 0:
        fail("DOMAIN", label + " must be nonnegative")
    return value


def encode(value):
    if isinstance(value, Fraction):
        return str(value)
    if isinstance(value, list):
        return [encode(x) for x in value]
    if isinstance(value, tuple):
        return [encode(x) for x in value]
    if isinstance(value, dict):
        return {k: encode(v) for k, v in value.items()}
    return value


def records_selected(inputs, params):
    records = need(inputs, "records")
    where = need(params, "where")
    id_field = need(params, "id_field")
    if not isinstance(records, list) or not isinstance(where, dict):
        fail("SHAPE", "records/list and where/dict required")
    seen = set()
    answer = []
    for row in records:
        ident = need(row, id_field)
        if not isinstance(ident, str) or ident in seen:
            fail("DUPLICATE_ID", "record IDs must be unique strings")
        seen.add(ident)
        matches = True
        for field, value in where.items():
            if need(row, field) != value:
                matches = False
        if matches:
            answer.append(row)
    return sorted(answer, key=lambda r: r[id_field])


def identity(inputs, params):
    return deepcopy(need(inputs, "value"))


def project_records(inputs, params):
    rows = records_selected(inputs, params)
    fields = need(params, "fields")
    if fields is None:
        return deepcopy(rows)
    if not isinstance(fields, list) or not fields:
        fail("SHAPE", "fields must be a nonempty list or explicit null")
    return [{field: need(row, field) for field in fields} for row in rows]

def project_values(inputs, params):
    rows = records_selected(inputs, params)
    field = need(params, "value_field")
    values = [need(row, field) for row in rows]
    if not all(isinstance(v, str) for v in values):
        fail("SHAPE", "this identifier-set projection requires string IDs")
    if len(set(values)) != len(values):
        fail("DUPLICATE_LOGICAL_RECORD", "two active records for the same selected instance")
    return sorted(values)


def expression(expr, row, context):
    """Small explicit predicate/projection language; no eval or implicit fields."""
    if not isinstance(expr, dict):
        fail("SHAPE", "expression must be an object")
    if "const" in expr:
        return deepcopy(expr["const"])
    if "ref" in expr:
        parts = expr["ref"].split(".")
        if parts[0] not in ("row", "context"):
            fail("UNKNOWN_REFERENCE", expr["ref"])
        value = row if parts.pop(0) == "row" else context
        for part in parts:
            if not isinstance(value, dict):
                fail("SHAPE", "reference traverses a non-object")
            value = need(value, part)
        return value
    op, args = need(expr, "op"), need(expr, "args")
    if op in ("and", "or"):
        if not isinstance(args, list) or not args:
            fail("SHAPE", "nonempty boolean argument list required")
        values = []
        for arg in args:
            value = expression(arg, row, context)
            if value is not True and value is not False:
                fail("SHAPE", "predicate must produce a bool")
            values.append(value)
            if op == "and" and value is False:
                return False
            if op == "or" and value is True:
                return True
        return all(values) if op == "and" else any(values)
    values = [expression(a, row, context) for a in args]
    if op == "valid_at" and len(values) == 3:
        start, end, now = values
        start, now = q(start), q(now)
        if end is not None and q(end) < start:
            fail("CAUSAL_TIME", "reversed validity interval")
        return start <= now and (end is None or now < q(end))
    if op == "nonempty" and len(values) == 1:
        if not isinstance(values[0], (list, dict, str)):
            fail("SHAPE", "nonempty requires a collection")
        return len(values[0]) > 0
    if op == "not" and len(values) == 1:
        if values[0] is not True and values[0] is not False:
            fail("SHAPE", "not requires a bool")
        return not values[0]
    if len(values) != 2:
        fail("SHAPE", "binary predicate requires two operands")
    left, right = values
    if op == "eq": return left == right
    if op == "ne": return left != right
    if op == "in":
        if not isinstance(right, list):
            fail("SHAPE", "membership requires an explicit list")
        return left in right
    if op == "le": return q(left) <= q(right)
    if op == "lt": return q(left) < q(right)
    if op == "ge": return q(left) >= q(right)
    if op == "gt": return q(left) > q(right)
    fail("UNKNOWN_OPERATOR", op)


def relational_query(inputs, params):
    """Chosen normalized-register contract, including explicit predicates and joins."""
    tables, context = need(inputs, "tables"), need(inputs, "context")
    source_names = need(params, "sources")
    rows = []
    for source in source_names:
        records = need(tables, source)
        if not isinstance(records, list):
            fail("SHAPE", "a table must be a list")
        seen = set()
        for original in records:
            row = deepcopy(original)
            ident = need(row, "id")
            if not isinstance(ident, str) or ident in seen:
                fail("DUPLICATE_ID", "unique IDs required inside each source table")
            seen.add(ident)
            row["_source_table"] = source
            rows.append(row)
    result = []
    for row in rows:
        if need(params, "active_at_now"):
            now, start, end = q(need(context, "now")), q(need(row, "start")), need(row, "end")
            if end is not None and q(end) < start:
                fail("CAUSAL_TIME", "reversed validity interval")
            if now < start or (end is not None and now >= q(end)):
                continue
        if "base_where" in params and expression(params["base_where"], row, context) is not True:
            continue
        for join in need(params, "joins"):
            other = need(tables, join["table"])
            key = expression(join["left_key"], row, context)
            matches = [deepcopy(r) for r in other if need(r, join["right_key"]) == key]
            if "where" in join:
                matches = [r for r in matches if expression(join["where"], r, context) is True]
            if join["cardinality"] == "one":
                if len(matches) != 1:
                    fail("JOIN_CARDINALITY", join["table"] + " must have exactly one matching row")
                row[join["as"]] = matches[0]
            elif join["cardinality"] == "zero_or_one":
                if len(matches) > 1:
                    fail("JOIN_CARDINALITY", join["table"] + " has competing current records")
                row[join["as"]] = matches[0] if matches else None
            elif join["cardinality"] == "many":
                row[join["as"]] = sorted(matches, key=lambda x: need(x, "id"))
            else:
                fail("SHAPE", "unsupported join cardinality")
        accepted = expression(need(params, "where"), row, context)
        if accepted is not True and accepted is not False:
            fail("SHAPE", "where must be boolean")
        if not accepted:
            continue
        if need(params, "evaluate_record_condition"):
            applies = expression(need(row, "condition"), row, context)
            if applies is not True and applies is not False:
                fail("SHAPE", "record condition must be boolean")
            if not applies:
                continue
        selection = need(params, "select")
        if selection == "record":
            projected = {k: v for k, v in row.items() if k != "_source_table"}
        elif isinstance(selection, dict):
            projected = expression(selection["$value"], row, context) if set(selection) == {"$value"} else {k: expression(v, row, context) for k, v in selection.items()}
        else:
            fail("SHAPE", "select must be record or an explicit projection map")
        result.append(projected)
    distinct_on = need(params, "distinct_on")
    if distinct_on:
        unique = {}
        for row in result:
            key = tuple(json.dumps(row if k == "@value" else need(row, k), ensure_ascii=False, sort_keys=True) for k in distinct_on)
            if key in unique and unique[key] != row:
                fail("DUPLICATE_LOGICAL_RECORD", "conflicting values under the selected logical identity")
            unique[key] = row
        result = list(unique.values())
    return sorted(result, key=lambda x: json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":")))

def relational_sum(inputs, params):
    rows = relational_query(inputs, need(params, "query"))
    unit, value_field, unit_field = need(params, "unit"), need(params, "value_field"), need(params, "unit_field")
    total = Fraction()
    for row in rows:
        if need(row, unit_field) != unit:
            fail("UNIT_MISMATCH", "normalized quantities must use the declared output unit")
        value = q(need(row, value_field))
        if need(params, "signed") is False and value < 0:
            fail("DOMAIN", "negative physical quantity")
        total += value
    return total


def relational_rate(inputs, params):
    context = need(inputs, "context")
    begin, end = q(need(context, "window_start")), q(need(context, "window_end"))
    if end <= begin:
        fail("DOMAIN", "positive rate window required")
    mode = need(params, "mode")
    if mode == "count":
        numerator = Fraction(len(relational_query(inputs, need(params, "query"))))
    elif mode == "sum":
        numerator = relational_sum(inputs, params)
    else:
        fail("SHAPE", "rate mode must be count or sum")
    return numerator / (end - begin)


def ledger_flow(inputs, params):
    context, postings = need(inputs, "context"), need(inputs, "postings")
    accounts, currency = need(context, "accounts"), need(context, "currency")
    begin, end = q(need(context, "window_start")), q(need(context, "window_end"))
    if end <= begin or not isinstance(accounts, list):
        fail("SHAPE", "explicit accounts and positive window required")
    groups, seen = {}, set()
    for row in postings:
        ident = need(row, "id")
        if ident in seen:
            fail("DUPLICATE_ID", ident)
        seen.add(ident)
        key = (need(row, "transaction"), need(row, "currency"))
        groups.setdefault(key, []).append(row)
    total = Fraction()
    direction = need(params, "direction")
    if direction not in ("inflow", "outflow"):
        fail("SHAPE", "flow direction")
    for (_, cur), rows in groups.items():
        if sum((q(need(r, "amount")) for r in rows), Fraction()) != 0:
            fail("UNBALANCED_LEDGER", "complete double-entry transactions required")
        times = {q(need(r, "time")) for r in rows}
        if len(times) != 1:
            fail("CAUSAL_TIME", "this transaction contract requires one posting time")
        time = next(iter(times))
        if cur != currency or not begin <= time < end:
            continue
        net = sum((q(r["amount"]) for r in rows if need(r, "account") in accounts), Fraction())
        total += max(Fraction(), net if direction == "inflow" else -net)
    return total / (end - begin)


def count_selected(inputs, params):
    return len(records_selected(inputs, params))


def sum_selected(inputs, params):
    rows = records_selected(inputs, params)
    value_field = need(params, "value_field")
    unit_field, unit = need(params, "unit_field"), need(params, "unit")
    if not rows and need(params, "empty_policy") != "zero_empty_sum":
        fail("EMPTY_UNDEFINED", "empty source is not an implicit zero")
    total = Fraction()
    for row in rows:
        if need(row, unit_field) != unit:
            fail("UNIT_MISMATCH", "explicit conversion required")
        value = q(need(row, value_field))
        if need(params, "signed") is False and value < 0:
            fail("DOMAIN", "negative term in an unsigned stock")
        total += value
    return total


def latest_time(inputs, params):
    rows = records_selected(inputs, params)
    if not rows:
        fail("EMPTY_UNDEFINED", "no event has a latest time")
    return max(q(need(r, need(params, "time_field"))) for r in rows)


def duration_since(inputs, params):
    result = q(need(inputs, "now")) - q(need(inputs, "then"))
    if result < 0:
        fail("CAUSAL_TIME", "future event used as past")
    return result


def sum_delays(inputs, params):
    if need(params, "composition") != "sequential_nonoverlapping":
        fail("UNDEFINED_COMPOSITION", "overlapping waits cannot be added")
    delay = nonnegative(need(inputs, "propagation"), "propagation")
    remote = need(inputs, "remote")
    if remote is not True and remote is not False:
        fail("SHAPE", "remote must be a bool")
    if remote and delay <= 0:
        fail("CAUSAL_TIME", "remote propagation must be positive")
    return delay + nonnegative(need(inputs, "queue"), "queue") + nonnegative(need(inputs, "service"), "service")


def interval_union_duration(inputs, params):
    begin, end = q(need(inputs, "window_start")), q(need(inputs, "window_end"))
    if end <= begin:
        fail("DOMAIN", "positive observation window required")
    intervals = []
    for row in records_selected(inputs, params):
        start, stop = q(need(row, need(params, "start_field"))), q(need(row, need(params, "end_field")))
        if stop < start:
            fail("CAUSAL_TIME", "reversed interval")
        left, right = max(begin, start), min(end, stop)
        if right > left:
            intervals.append((left, right))
    intervals.sort()
    total = Fraction()
    left = right = None
    for x, y in intervals:
        if left is None:
            left, right = x, y
        elif x <= right:
            right = max(right, y)
        else:
            total += right - left
            left, right = x, y
    if left is not None:
        total += right - left
    return total


def interval_fraction(inputs, params):
    return interval_union_duration(inputs, params) / (q(inputs["window_end"]) - q(inputs["window_start"]))


def available_duration(inputs, params):
    return q(need(inputs, "window_end")) - q(need(inputs, "window_start")) - interval_union_duration(inputs, params)


def stock_balance(inputs, params):
    previous = nonnegative(need(inputs, "previous"), "previous")
    unit = need(params, "unit")
    seen, delta = set(), Fraction()
    for transfer in need(inputs, "transfers"):
        ident = need(transfer, "id")
        if ident in seen:
            fail("DUPLICATE_ID", ident)
        seen.add(ident)
        if need(transfer, "unit") != unit:
            fail("UNIT_MISMATCH", "transfer unit")
        delta += q(need(transfer, "signed_amount"))
    result = previous + delta
    if result < 0:
        fail("CONSERVATION", "overdraw cannot be hidden by clipping")
    return result


def flow_integral(inputs, params):
    if need(params, "sampling_contract") != "constant_on_interval":
        fail("UNDEFINED_INTEGRATION", "split interval or provide an integration rule")
    return nonnegative(need(inputs, "previous"), "previous") + nonnegative(need(inputs, "rate"), "rate") * nonnegative(need(inputs, "dt"), "dt")


def ledger_balance(inputs, params):
    currency, account = need(params, "currency"), need(params, "account")
    postings = need(inputs, "postings")
    totals, seen = {}, set()
    for row in postings:
        ident = need(row, "id")
        if ident in seen:
            fail("DUPLICATE_ID", ident)
        seen.add(ident)
        key = (need(row, "transaction"), need(row, "currency"))
        totals[key] = totals.get(key, Fraction()) + q(need(row, "amount"))
    if any(v != 0 for v in totals.values()):
        fail("UNBALANCED_LEDGER", "complete double-entry transactions required")
    return q(need(inputs, "opening_balance")) + sum((q(r["amount"]) for r in postings if r["currency"] == currency and need(r, "account") == account), Fraction())


def bounded_relaxation(inputs, params):
    # Chosen discrete model: implicit Euler for dx/dt = rate*(target-x).
    # It does NOT derive a psychological target from arbitrary parent records.
    low, high = q(need(params, "low")), q(need(params, "high"))
    x, target = q(need(inputs, "previous")), q(need(inputs, "target"))
    k, dt = nonnegative(need(inputs, "rate"), "rate"), nonnegative(need(inputs, "dt"), "dt")
    if high <= low or not low <= x <= high or not low <= target <= high:
        fail("DOMAIN", "state and supplied target must lie in the declared interval")
    return (x + k * dt * target) / (1 + k * dt)

def positive_relaxation(inputs, params):
    x = nonnegative(need(inputs, "previous"), "previous")
    target = nonnegative(need(inputs, "target"), "target")
    k, dt = nonnegative(need(inputs, "rate"), "rate"), nonnegative(need(inputs, "dt"), "dt")
    return (x + k * dt * target) / (1 + k * dt)


def hysteresis_binary(inputs, params):
    low, high = q(need(params, "low")), q(need(params, "high"))
    if low >= high:
        fail("DOMAIN", "ordered thresholds required")
    previous, value = need(inputs, "previous"), q(need(inputs, "value"))
    if previous not in ("inactive", "active"):
        fail("SHAPE", "this kernel has exactly two declared states")
    direction = need(params, "activation_direction")
    if direction == "high":
        return "active" if value >= high else "inactive" if value <= low else previous
    if direction == "low":
        return "active" if value <= low else "inactive" if value >= high else previous
    fail("SHAPE", "activation_direction must be high or low")


def normalized_weights(inputs, params):
    weights = need(inputs, "weights")
    if not isinstance(weights, dict) or not weights:
        fail("SHAPE", "nonempty weight map required")
    weights = {k: nonnegative(v, k) for k, v in weights.items()}
    total = sum(weights.values())
    if total <= 0:
        fail("DOMAIN", "zero preference vector has no normalization")
    return {k: v / total for k, v in sorted(weights.items())}


def weighted_choice(inputs, params):
    if need(params, "tie_policy") != "return_ties":
        fail("UNSUPPORTED_TIE_POLICY", "no arbitrary identity-based decision")
    weights = normalized_weights(inputs, params)
    rows = need(inputs, "candidates")
    if not rows:
        fail("EMPTY_UNDEFINED", "no feasible perceived plan")
    scores, seen = {}, set()
    for row in rows:
        ident = need(row, "id")
        if ident in seen:
            fail("DUPLICATE_ID", ident)
        seen.add(ident)
        criteria = need(row, "criteria")
        if set(criteria) != set(weights):
            fail("MISSING_CRITERION", "every criterion must be supplied, not filled with zero")
        scores[ident] = sum((weights[k] * q(criteria[k]) for k in weights), Fraction()) - nonnegative(need(row, "switch_cost"), "switch_cost")
    maximum = max(scores.values())
    winners = sorted(k for k, v in scores.items() if v == maximum)
    return {"selected": winners[0] if len(winners) == 1 else None, "ties": winners if len(winners) > 1 else [], "scores": dict(sorted(scores.items()))}


def append_events(inputs, params):
    previous, incoming = deepcopy(need(inputs, "previous")), deepcopy(need(inputs, "incoming"))
    if not isinstance(previous, list) or not isinstance(incoming, list):
        fail("SHAPE", "event arrays required")
    seen, time = set(), None
    for row in previous + incoming:
        ident, stamp = need(row, "id"), q(need(row, "time"))
        if ident in seen:
            fail("DUPLICATE_ID", ident)
        if time is not None and stamp < time:
            fail("CAUSAL_TIME", "event order goes backward")
        seen.add(ident)
        time = stamp
    return previous + incoming


def registry_transaction(inputs, params):
    # Storage semantics only. This does not invent the substantive permission to change a right.
    state = deepcopy(need(inputs, "state"))
    if not isinstance(state, dict):
        fail("SHAPE", "registry map required")
    for op in need(inputs, "operations"):
        ident, mode = need(op, "id"), need(op, "op")
        if mode == "add":
            if ident in state:
                fail("CONFLICT", "record already exists")
            value = deepcopy(need(op, "value"))
            if need(value, "version") != 0:
                fail("VERSION", "new record version must be zero")
            state[ident] = value
        elif mode in ("replace", "remove"):
            if ident not in state:
                fail("CONFLICT", "record does not exist")
            version = need(state[ident], "version")
            if need(op, "expected_version") != version:
                fail("CONFLICT", "stale write")
            if mode == "remove":
                del state[ident]
            else:
                value = deepcopy(need(op, "value"))
                if need(value, "version") != version + 1:
                    fail("VERSION", "replacement must increment version")
                state[ident] = value
        else:
            fail("SHAPE", "unsupported operation")
    return state

def scoped_event_transaction(inputs, params):
    """Event-sourced reducer with explicit subject, time, event kind and guard.

    Generating an event or choosing its requested payload remains an upstream
    process. Guards are executable predicates, not an unexplained valid=True.
    """
    context = need(inputs, "context")
    state = need(inputs, "state")
    if not isinstance(state, dict):
        fail("SHAPE", "scoped state must be a versioned record map")
    for record_id, record in state.items():
        if record_id != need(context, "record_id"):
            fail("SCOPE_MISMATCH", "state contains another scoped record")
        validate_payload(need(record, "value"), need(params, "value_schema"))
    operations, seen = [], set()
    previous_order = None
    for event in need(inputs, "events"):
        ident = need(event, "id")
        if ident in seen:
            fail("DUPLICATE_ID", ident)
        seen.add(ident)
        if need(event, "subject") != need(context, "person"):
            continue
        if need(event, "property") != need(params, "property"):
            continue
        if need(event, "kind") not in need(params, "event_kinds"):
            fail("UNSUPPORTED_EVENT", event["kind"])
        time, sequence = q(need(event, "time")), q(need(event, "sequence"))
        order = (time, sequence)
        if previous_order is not None and order <= previous_order:
            fail("CAUSAL_TIME", "event ordering must be strict")
        previous_order = order
        if time > q(need(context, "now")):
            fail("CAUSAL_TIME", "future event cannot change current state")
        if expression(need(params, "guard"), event, context) is not True:
            fail("UNAUTHORIZED_EVENT", "explicit guard rejected the event")
        operation = need(event, "operation")
        if need(operation, "op") not in need(params, "allowed_operations"):
            fail("UNSUPPORTED_OPERATION", operation["op"])
        if need(operation, "id") != need(context, "record_id"):
            fail("SCOPE_MISMATCH", "operation targets another state record")
        payload = need(need(operation, "value"), "value")
        validate_payload(payload, need(params, "value_schema"))
        semantics = need(params, "value_semantics")
        if semantics == "consent":
            if payload["partner"] != need(context, "partner") or payload["act"] != need(context, "act"):
                fail("SCOPE_MISMATCH", "consent partner or act")
            if q(payload["issued_at"]) != time:
                fail("CAUSAL_TIME", "consent issue time must be this event time")
            if payload["expires_at"] is not None and q(payload["expires_at"]) < time:
                fail("CAUSAL_TIME", "consent expires before issue")
            decision = need(need(params, "event_decisions"), event["kind"])
            if payload["decision"] != decision:
                fail("PAYLOAD_VALUE", "consent event kind and decision disagree")
        if semantics == "legal_status" and payload["jurisdiction"] != need(context, "jurisdiction"):
            fail("SCOPE_MISMATCH", "legal jurisdiction")
        operations.append(operation)
    return registry_transaction({"state": state, "operations": operations}, {})

def validate_payload(value, schema):
    kind = need(schema, "type")
    if kind == "string":
        if not isinstance(value, str) or (schema.get("nonempty") and not value):
            fail("PAYLOAD_TYPE", "nonempty string required")
    elif kind == "boolean":
        if value is not True and value is not False:
            fail("PAYLOAD_TYPE", "boolean required")
    elif kind == "exact_number":
        q(value)
    elif kind == "nullable_exact_number":
        if value is not None:
            q(value)
    elif kind == "object":
        if not isinstance(value, dict):
            fail("PAYLOAD_TYPE", "object required")
        for field in need(schema, "required"):
            need(value, field)
        for field, sub in schema.get("properties", {}).items():
            if field in value:
                validate_payload(value[field], sub)
    elif kind == "array":
        if not isinstance(value, list):
            fail("PAYLOAD_TYPE", "array required")
        for member in value:
            validate_payload(member, need(schema, "items"))
    else:
        fail("PAYLOAD_TYPE", "unknown payload schema")
    if "enum" in schema and value not in schema["enum"]:
        fail("PAYLOAD_VALUE", "value outside declared enum")


def bayes_update(inputs, params):
    # Conditional identity given a supplied likelihood; not an invented model of credibility.
    prior, likelihood = need(inputs, "prior"), need(inputs, "likelihood")
    if set(prior) != set(likelihood) or not prior:
        fail("SHAPE", "same nonempty hypothesis support required")
    prior = {k: nonnegative(v, k) for k, v in prior.items()}
    if sum(prior.values()) != 1:
        fail("DOMAIN", "prior probabilities must sum exactly to one")
    products = {k: prior[k] * nonnegative(likelihood[k], k) for k in prior}
    total = sum(products.values())
    if total <= 0:
        fail("ZERO_LIKELIHOOD", "evidence is impossible under the supplied model")
    return {k: v / total for k, v in sorted(products.items())}


KERNELS = {f.__name__: f for f in (
    identity, project_records, project_values, relational_query, relational_sum, relational_rate, ledger_flow, count_selected, sum_selected, latest_time,
    duration_since, sum_delays, interval_fraction, available_duration,
    stock_balance, flow_integral, ledger_balance, bounded_relaxation, positive_relaxation,
    hysteresis_binary, normalized_weights, weighted_choice, append_events,
    registry_transaction, scoped_event_transaction, bayes_update,
)}


def run_kernel(kernel_id, inputs, params):
    if kernel_id not in KERNELS:
        fail("UNKNOWN_KERNEL", kernel_id)
    if not isinstance(inputs, dict) or not isinstance(params, dict):
        fail("SHAPE", "inputs and params must be objects")
    def reject_floats(value):
        if isinstance(value, float):
            fail("INEXACT_NUMBER", "supply an exact rational/decimal string")
        if isinstance(value, dict):
            for v in value.values():
                reject_floats(v)
        elif isinstance(value, (list, tuple)):
            for v in value:
                reject_floats(v)
    reject_floats(inputs)
    reject_floats(params)
    return encode(KERNELS[kernel_id](inputs, params))

def resolve_bound_params(value, inputs):
    """Resolve only explicit context placeholders. Query expressions remain intact."""
    if isinstance(value, dict):
        if set(value) == {"$context"}:
            result = need(inputs, "context")
            for key in value["$context"].split("."):
                result = need(result, key)
            return deepcopy(result)
        return {k: resolve_bound_params(v, inputs) for k, v in value.items()}
    if isinstance(value, list):
        return [resolve_bound_params(v, inputs) for v in value]
    return deepcopy(value)


def execute_item(item, inputs, params=None):
    """Run a compiled item with intrinsic query fixed by the catalogue compiler."""
    if item.get("item_executable_from_supplied_ports") is not True:
        fail("ITEM_BLOCKED", item["id"] + ": " + item["compile_status"])
    if "bound_params" not in item:
        fail("MISSING_ITEM_BINDING", item["id"])
    bound = resolve_bound_params(item["bound_params"], inputs)
    for key, value in (params or {}).items():
        if key in bound and bound[key] != value:
            fail("INTRINSIC_OVERRIDE", key + " changes the item's compiled meaning; use run_kernel for an explicit experiment")
        bound[key] = value
    return run_kernel(item["kernel_id"], inputs, bound)


def run_fixtures(fixtures, items_by_id=None):
    """Run independent synthetic expectations, optionally exercising item bindings.

    Pass compiled item records (list or ID map) to check item fixtures through
    execute_item. Their old raw `params` snapshots are then deliberately ignored;
    only explicitly supplied `parameter_overrides` are allowed.
    """
    item_map = {r["id"]: r for r in items_by_id} if isinstance(items_by_id, list) else items_by_id
    results = []
    for f in fixtures:
        try:
            if f.get("item_id"):
                if item_map is None:
                    fail("ITEM_CATALOGUE_REQUIRED", "supply items_by_id to exercise compiled item fixtures")
                if f["item_id"] not in item_map:
                    fail("UNKNOWN_ITEM", f["item_id"])
                result = execute_item(item_map[f["item_id"]], f["inputs"], f.get("parameter_overrides"))
            else:
                result = run_kernel(f["kernel"], f["inputs"], f["params"])
            ok = "expected_error" not in f and result == f["expected"]
            results.append({"id": f["id"], "item_id": f.get("item_id"), "status": "PASS" if ok else "FAIL", "actual": result, "expected": f.get("expected")})
        except KernelError as exc:
            ok = exc.code == f.get("expected_error")
            results.append({"id": f["id"], "item_id": f.get("item_id"), "status": "PASS" if ok else "FAIL", "actual_error": exc.code, "detail": str(exc)})
    return {"scope": "Synthetic kernel and supplied item-binding contract fixtures only; no empirical fit, world-engine execution or causal validation.", "item_bindings_used": item_map is not None, "status": "PASS" if all(r["status"] == "PASS" for r in results) else "FAIL", "count": len(results), "results": results}


if __name__ == "__main__":
    import argparse
    from pathlib import Path
    parser = argparse.ArgumentParser()
    parser.add_argument("--fixtures", type=Path, required=True)
    parser.add_argument("--catalogue", type=Path)
    args = parser.parse_args()
    doc = json.loads(args.fixtures.read_text(encoding="utf-8"))
    items = json.loads(args.catalogue.read_text(encoding="utf-8"))["items"] if args.catalogue else None
    report = run_fixtures(doc["fixtures"], items)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    raise SystemExit(0 if report["status"] == "PASS" else 1)
