# AetherPathfinder 1.18.0 (Dec 9): MOVE ASIDE arithmetic. Icons on a quest
# marker or on your arrow step aside just far enough; stacked icons become one
# pile (user 08:33-08:55).
import lupa, sys, math
L = lupa.LuaRuntime(unpack_returned_tuples=True)
L.execute(open('/home/claude/brand/AetherPathfinder/AetherPathfinder_Arrange.lua').read())
ok = True
def expect(label, got, want):
    global ok; good = got == want; ok &= good
    print(("ok   " if good else "FAIL ") + label + ("" if good else "   got %r, want %r" % (got, want)))

L.execute('''
SIZE = 13.2
function RUN(items, obstacles, inside, wasMoved)
  local g, n = AetherPathfinder_Arrange.Arrange(items, obstacles, { size = SIZE, inside = inside, wasMoved = wasMoved })
  OUT = {}
  for k = 1, n do
    local m = {}
    for j, i in ipairs(g[k].members) do m[j] = i end
    OUT[k] = { x = g[k].x, y = g[k].y, tx = g[k].tx, ty = g[k].ty, moved = g[k].moved, members = m, key = g[k].key }
  end
  return n
end
function D(ax, ay, bx, by) return math.sqrt((ax - bx) ^ 2 + (ay - by) ^ 2) end
''')
def run(items, obstacles, inside='nil', moved='nil'):
    return L.eval('RUN(%s, %s, %s, %s)' % (items, obstacles, inside, moved))

# 1) nothing in the way
n = run('{ { x = 40, y = 0, key = 1 } }', '{ { x = 0, y = 0, r = 12 } }')
expect("an icon clear of everything stays put", (n, L.eval('OUT[1].moved'), L.eval('OUT[1].x')), (1, False, 40))

# 2) an icon on a quest marker steps aside, just far enough
n = run('{ { x = 20, y = 3, key = 1 } }', '{ { x = 0, y = 0, r = 12 }, { x = 20, y = 0, r = 11 } }')
expect("an icon on a quest marker moves", L.eval('OUT[1].moved'), True)
d = L.eval('D(OUT[1].x, OUT[1].y, 20, 0)')
expect("...clear of the marker (>= 11)", d >= 11, True)
expect("...but only just (< 11 + one step)", d < 11 + 13.2 * 0.25 + 0.01, True)
expect("...away from the marker (it was above it, it goes up)", L.eval('OUT[1].y') > 3, True)
expect("...and keeps where the NPC really is", (L.eval('OUT[1].tx'), L.eval('OUT[1].ty')), (20, 3))

# 3) icons stacked on each other become one pile
n = run('{ { x = 30, y = 30, key = 1 }, { x = 33, y = 31, key = 2 }, { x = 29, y = 34, key = 3 }, { x = 60, y = 30, key = 4 } }',
        '{ { x = 0, y = 0, r = 12 } }')
expect("three stacked icons make one pile, the fourth stays alone", (n, len(L.eval('OUT[1].members')), len(L.eval('OUT[2].members'))), (2, 3, 1))
expect("a pile nobody covers stays put", L.eval('OUT[1].moved'), False)
expect("the pile's key is the smallest key in it", L.eval('OUT[1].key'), 1)

# 3b) any overlap at all makes a pile (Dec 9 09:07: no half-covered icons)
n = run('{ { x = 30, y = 30, key = 1 }, { x = 39, y = 30, key = 2 } }', '{ { x = 0, y = 0, r = 12 } }')
expect("two icons 9 apart (mostly hidden) make one pile", n, 1)
n = run('{ { x = 30, y = 30, key = 1 }, { x = 42, y = 30, key = 2 } }', '{ { x = 0, y = 0, r = 12 } }')
expect("two icons 12 apart (just touching) stay single (Dec 9 18:44)", n, 2)

# 3c) gap and spacing: a moved icon keeps extra room from what it left and from others
L.execute('function RUN2(items, obstacles) local g, n = AetherPathfinder_Arrange.Arrange(items, obstacles, { size = SIZE, gap = 8, spacing = 3 }); OUT = { { x = g[1].x, y = g[1].y } }; return n end')
L.eval('RUN2({ { x = 3, y = 0, key = 1 } }, { { x = 0, y = 0, r = 12 } })')
expect("with gap 8, a moved icon sits >= 20 from your arrow", L.eval('D(OUT[1].x, OUT[1].y, 0, 0)') >= 20, True)

# 4) a pile on your arrow (the Darkshire inn, zoomed out) moves as one
n = run('{ { x = 2, y = 1, key = 1 }, { x = -1, y = 3, key = 2 }, { x = 1, y = -2, key = 3 } }',
        '{ { x = 0, y = 0, r = 12 }, { x = 4, y = -3, r = 11, kind = "?" } }')
expect("one pile of three", (n, len(L.eval('OUT[1].members'))), (1, 3))
expect("...moved off your arrow and the \"?\"",
       (L.eval('OUT[1].moved'), L.eval('D(OUT[1].x, OUT[1].y, 0, 0)') >= 12, L.eval('D(OUT[1].x, OUT[1].y, 4, -3)') >= 11),
       (True, True, True))

# 5) a moved icon doesn't land on another icon
n = run('{ { x = 0, y = 5, key = 1 }, { x = 0, y = 22, key = 2 } }', '{ { x = 0, y = 0, r = 12 } }')
moved = [k for k in (1, 2) if L.eval('OUT[%d].moved' % k)]
expect("only the icon on the arrow moves", moved, [1])
expect("...and it stays a whole icon away from the other",
       L.eval('D(OUT[1].x, OUT[1].y, OUT[2].x, OUT[2].y)') >= 13.2 - 1e-9, True)

# 6) the minimap's edge: an icon pushed outward goes another way instead
inside = 'function(x, y) return x * x + y * y <= 60 * 60 end'
n = run('{ { x = 55, y = 0, key = 1 } }', '{ { x = 50, y = 0, r = 11 } }', inside)
expect("near the edge it moves but stays inside",
       (L.eval('OUT[1].moved'), L.eval('OUT[1].x ^ 2 + OUT[1].y ^ 2') <= 3600), (True, True))

# 7) no flicker: just outside the marker it stays moved if it was moved
items, obs = '{ { x = 12.5, y = 0, key = 7 } }', '{ { x = 0, y = 0, r = 12 } }'
run(items, obs)
expect("12.5 from the arrow (clear by 0.5): not moved", L.eval('OUT[1].moved'), False)
run(items, obs, 'nil', '{ [7] = true }')
expect("...but moved last time: stays moved", L.eval('OUT[1].moved'), True)

# 8) dead center on the arrow: up and to the left
run('{ { x = 0, y = 0, key = 1 } }', '{ { x = 0, y = 0, r = 12 } }')
expect("dead center goes up-left", (L.eval('OUT[1].x') < 0, L.eval('OUT[1].y') > 0), (True, True))

# 9) a crowd: 12 NPCs around the arrow, none ends up on it or on each other
L.execute('''
CROWD = {}
for i = 1, 12 do CROWD[i] = { x = math.cos(i) * 6, y = math.sin(i) * 6, key = i } end
for i = 13, 20 do CROWD[i] = { x = 20 + (i - 13) * 14, y = 0, key = i } end
''')
n = L.eval('RUN(CROWD, { { x = 0, y = 0, r = 12 } }, nil, nil)')
L.execute('''
BAD = 0
for a = 1, #OUT do
  if D(OUT[a].x, OUT[a].y, 0, 0) < 12 - 1e-9 then BAD = BAD + 1 end
end
''')
expect("crowd: nothing left on the arrow", L.eval('BAD'), 0)
expect("crowd: the 12 around you pile up", len(L.eval('OUT[1].members')) >= 2, True)
# Dec 10: what you need piles only with its own kind (kin); the rest piles together
n = run('{ { x = 100, y = 100, key = 1, kin = "prof" }, { x = 102, y = 100, key = 2 }, { x = 101, y = 101, key = 3 } }', '{}')
groups = sorted(len(L.eval('OUT[%d].members' % k)) for k in range(1, n + 1))
expect("your tailoring trainer stays out of the other trainers' pile", (n, groups), (2, [1, 2]))
n = run('{ { x = 100, y = 100, key = 1, kin = "auction" }, { x = 101, y = 100, key = 2, kin = "auction" }, { x = 100, y = 101, key = 3, kin = "bank" } }', '{}')
groups = sorted(len(L.eval('OUT[%d].members' % k)) for k in range(1, n + 1))
expect("auctioneers pile with each other, the banker on its own", (n, groups), (2, [1, 2]))
moved = [L.eval('OUT[%d].moved' % k) for k in range(1, n + 1)]
expect("...and the one that would hide the other steps aside", any(moved), True)
# Dec 10 07:25: Ironforge's auctioneers only touched (1.5 icons apart): same kind still piles
n = run('{ { x = 100, y = 100, key = 1, kin = "auction" }, { x = 119.8, y = 100, key = 2, kin = "auction" }, { x = 110, y = 117, key = 3, kin = "auction" } }', '{}')
expect("three auctioneers a step apart: one pile of 3", (n, len(L.eval('OUT[1].members'))), (1, 3))
n = run('{ { x = 100, y = 100, key = 1 }, { x = 119.8, y = 100, key = 2 } }', '{}')
expect("other marks that far apart don't pile", n, 2)
n = run('{ { x = 100, y = 100, key = 1, kin = "auction" }, { x = 140, y = 100, key = 2, kin = "auction" } }', '{}')
expect("auctioneers 3 icons apart stay separate", n, 2)
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
