## Apply the P08 boundary delta packet and project the declared actor receipts.
import std/[json, os]

proc applyDelta(state: var JsonNode; operations: JsonNode) =
  for op in operations:
    let kind = op[0].getStr()
    let path = op[1]
    if path.len == 0:
      if kind != "set": raise newException(ValueError, "root deletion")
      state = op[2].copy()
    else:
      var position = state
      for i in 0 ..< path.len - 1:
        position = position[path[i].getStr()]
      let slot = path[path.len - 1].getStr()
      case kind
      of "set": position[slot] = op[2].copy()
      of "del": position.delete(slot)
      else: raise newException(ValueError, "unknown delta")

let input = parseFile(paramStr(1))
var world = input["initial"].copy()
let reader = input["reader"].getStr()
let latest = input["as_of"].getBiggestInt()
var observations = newJArray()
for change in input["transactions"]:
  applyDelta(world, change["operations"])
  let fact = change["fact"]
  if fact.hasKey("audience") and fact["audience"].hasKey(reader):
    let received = fact["audience"][reader]
    if received.getBiggestInt() <= latest:
      observations.add(%*{"fact": fact["public"], "received": received})
echo $(%*{"state": world, "observations": observations})
