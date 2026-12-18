import std/json

# Independent integer fixture for exact stock, current and simple route obligations.
proc arrival(duration, pause: int): int =
  var remaining = duration
  var tick = 0
  while remaining > 0:
    if tick != pause:
      dec remaining
    inc tick
  tick

let voltageDifference = 5 - 3
let current = 2 * voltageDifference
let witness = %* {
  "energy_j": 30 + (10 - 9 - 1) * 7,
  "current_a": current,
  "heat_w": current * voltageDifference,
  "mass_total": 5 + 4 + 1,
  "arrival_open": arrival(3, -1),
  "arrival_reopened": arrival(3, 1)
}
echo witness
