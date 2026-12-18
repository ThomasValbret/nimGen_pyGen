# Independent integer witnesses for the integration clock and ledger.
# Reads the same declared fixture inputs as the Python scenario runner.
import std/[json, os, strutils]

proc arrival(startTick, duration, closedAt, openedAt: int64): int64 =
  var remaining = duration
  var tick = startTick
  while remaining > 0:
    let elapsed = tick - startTick
    if elapsed < closedAt or elapsed >= openedAt:
      dec remaining
    inc tick
  tick

proc practiceCrossing(startTick, threshold: int64, segments: openArray[(int64, int64)]): int64 =
  var elapsed = startTick
  var unspent = threshold
  for (duration, rate) in segments:
    if rate > 0 and unspent <= duration * rate:
      doAssert unspent mod rate == 0
      return elapsed + unspent div rate
    unspent -= duration * rate
    elapsed += duration
  raise newException(ValueError, "unreached threshold")

proc reservation(cash, stock, quantity, price: int64, activeAuthority: bool): int64 =
  if not activeAuthority or quantity <= 0 or price <= 0 or stock < quantity or cash div price < quantity:
    return 0
  quantity

proc numerator4(text: string): int64 =
  let parts = text.split('/')
  doAssert parts.len == 2
  let numerator = int64(parseBiggestInt(parts[0]))
  let denominator = int64(parseBiggestInt(parts[1]))
  doAssert denominator > 0 and (4 * numerator) mod denominator == 0
  4 * numerator div denominator

let docs = parseFile(paramStr(1))["examples"]
let m = docs["market"]
let l = docs["learning"]
let p = docs["procedure"]
let prior = numerator4(l["prior_fixture_score"].getStr)
let feedback = numerator4(l["observed_fixture_feedback"].getStr)
let weight = numerator4(l["fixture_weight"].getStr)
let completedNumerator = (4 - weight) * prior + weight * feedback
doAssert completedNumerator mod 4 == 0
let openArrival = arrival(1, 3, 0, 0)
let closedArrival = arrival(1, 3, m["closure_tick"].getBiggestInt, m["reopen_tick"].getBiggestInt)
let accepted = reservation(m["cash"].getBiggestInt, m["stock"].getBiggestInt, m["quantity"].getBiggestInt,
                           m["price"].getBiggestInt, true)
let revoked = reservation(m["cash"].getBiggestInt, m["stock"].getBiggestInt, m["quantity"].getBiggestInt,
                          m["price"].getBiggestInt, false)
var executed = false
var executions = 0
let verdictDue = p["effective_tick"].getBiggestInt
let noticeDue = p["notification_due_tick"].getBiggestInt
for tick in [verdictDue, verdictDue]:
  if not executed and tick >= verdictDue:
    executed = true
    inc executions
doAssert noticeDue >= verdictDue and executed
echo $(%*{
  "market_open_arrival": openArrival, "market_closed_arrival": closedArrival,
  "market_paid": accepted * m["price"].getBiggestInt, "precommit_revoked_settlements": revoked,
  "practice_no_pause": practiceCrossing(1, 2, [(2'i64, 1'i64)]),
  "practice_paused": practiceCrossing(1, 2, [(1'i64, 1'i64), (2'i64, 0'i64), (1'i64, 1'i64)]),
  "practice_cancelled_score_num4": prior, "practice_completed_score_num4": completedNumerator div 4,
  "civil_executions": executions, "civil_notice_at": noticeDue
})
