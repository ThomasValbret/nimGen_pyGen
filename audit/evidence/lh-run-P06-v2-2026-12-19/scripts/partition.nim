# Independent integer fixture. The time quantum is one half of a fixture tick.
type
  Hazard = object
    elapsed: int
    remaining: int
    crossed: bool

proc advance(state: var Hazard; duration, rate: int) =
  doAssert duration >= 0 and rate >= 0
  if state.crossed:
    return
  let exposure = duration * rate
  if rate > 0 and exposure >= state.remaining:
    doAssert state.remaining mod rate == 0
    state.elapsed += state.remaining div rate
    state.remaining = 0
    state.crossed = true
  else:
    state.elapsed += duration
    state.remaining -= exposure

var uninterrupted = Hazard(remaining: 3)
advance(uninterrupted, 4, 1)
var split = Hazard(remaining: 3)
advance(split, 1, 1)
advance(split, 1, 1)
advance(split, 2, 1)
doAssert uninterrupted == split and split.elapsed == 3 and split.crossed
var paused = Hazard(remaining: 3)
advance(paused, 1, 1)
let residual = paused.remaining
advance(paused, 4, 0)
doAssert paused.remaining == residual
advance(paused, 2, 1)
doAssert paused.elapsed == 7 and paused.remaining == 0 and paused.crossed
echo "uninterrupted_half_ticks=", split.elapsed, " paused_half_ticks=", paused.elapsed,
  " remaining=", paused.remaining
