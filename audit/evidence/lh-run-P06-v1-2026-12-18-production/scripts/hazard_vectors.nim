# Independent integer-scaled crossing vectors. This covers the surrogate only.
type Segment = tuple[years, rate: int]

proc crossing(target: int; segments: openArray[Segment]): tuple[numerator, denominator: int] =
  var elapsed = 0
  var residual = target
  for (duration, rate) in segments:
    if rate > 0 and duration * rate >= residual:
      return (elapsed * rate + residual, rate)
    residual -= duration * rate
    elapsed += duration
  (-1, 1)

proc equal(a, b: tuple[numerator, denominator: int]): bool =
  a.numerator * b.denominator == b.numerator * a.denominator

let whole = [(2, 2), (3, 0), (12, 4)]
let partition = [(1, 2), (1, 2), (1, 0), (2, 0), (4, 4), (8, 4)]
var count = 0
for target in [1, 4, 5, 6, 20, 52, 53]:
  let first = crossing(target, whole)
  let second = crossing(target, partition)
  doAssert equal(first, second)
  echo target, ",", first.numerator, ",", first.denominator
  inc count
doAssert equal(crossing(6, whole), (11, 2))
doAssert equal(crossing(4, whole), (2, 1))
doAssert equal(crossing(53, whole), (-1, 1))
echo "PASS ", count, " partitions et 3 valeurs témoins"
