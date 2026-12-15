# Candidate independent raw-block port, not executed in current environment.
import std/[strutils]

proc low32(x: uint64): uint32 =
  uint32(x and 0xffffffff'u64)

proc add32(x, y: uint32): uint32 =
  low32(uint64(x) + uint64(y))

proc philox(c0: array[4,uint32], k0: array[2,uint32]): array[4,uint32] =
  var c = c0
  var k = k0
  for r in 0..<10:
    let a = uint64(c[0]) * 0xd2511f53'u64
    let b = uint64(c[2]) * 0xcd9e8d57'u64
    c = [uint32(b shr 32) xor c[1] xor k[0], low32(b),
         uint32(a shr 32) xor c[3] xor k[1], low32(a)]
    k[0] = add32(k[0], 0x9e3779b9'u32)
    k[1] = add32(k[1], 0xbb67ae85'u32)
  result = c

proc threefry(c: array[2,uint32], k: array[2,uint32]): array[2,uint32] =
  const rot = [13,15,26,6,17,29,16,24]
  let ks = [k[0], k[1], 0x1bd11bda'u32 xor k[0] xor k[1]]
  var x = add32(c[0], ks[0])
  var y = add32(c[1], ks[1])
  for r in 0..<20:
    x = add32(x, y)
    let n = rot[r mod 8]
    y = ((y shl n) or (y shr (32-n))) xor x
    if (r+1) mod 4 == 0:
      let j = (r+1) div 4
      x = add32(x, ks[j mod 3])
      y = add32(add32(y, ks[(j+1) mod 3]), uint32(j))
  result = [x,y]

proc word(s: string): uint32 =
  if s.len == 0 or s.len > 8:
    raise newException(ValueError, "invalid word width")
  for c in s:
    let d = case c
      of '0'..'9': ord(c)-ord('0')
      of 'a'..'f': ord(c)-ord('a')+10
      of 'A'..'F': ord(c)-ord('A')+10
      else: raise newException(ValueError, "invalid hex")
    result = (result shl 4) or uint32(d)

for line in stdin.lines:
  let parts = line.splitWhitespace()
  if parts.len != 6:
    raise newException(ValueError, "six uint32 words required")
  let c = [word(parts[0]),word(parts[1]),word(parts[2]),word(parts[3])]
  let k = [word(parts[4]),word(parts[5])]
  let p = philox(c,k)
  let t = threefry([c[0],c[1]],k)
  var outWords: seq[string] = @[]
  for v in p: outWords.add(toHex(v,8).toLowerAscii())
  for v in t: outWords.add(toHex(v,8).toLowerAscii())
  echo outWords.join(" ")
