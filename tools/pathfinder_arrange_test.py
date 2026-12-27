# AetherPathfinder_Arrange: where icons go on a crowded map. Main NPCs (kin)
# stay on their spots, icons are nudged off a quest marker only when they
# really cover it, the rest stack (user, Dec 27 02:38-02:51).
import lupa, sys, math, random
L = lupa.LuaRuntime(unpack_returned_tuples=True)
L.execute(open('/home/claude/brand/AetherPathfinder/AetherPathfinder_Arrange.lua').read())
ok = True
def expect(label, got, want):
    global ok; good = got == want; ok &= good
    print(("ok   " if good else "FAIL ") + label + ("" if good else "   got %r, want %r" % (got, want)))
S, HALF = 13.2, 6.6
A = L.eval('AetherPathfinder_Arrange.Arrange')
def I(x, y, key, kin=None, near=None): return dict(x=x, y=y, key=key, kin=kin, near=near)
def M(x, y, kind='!'): return dict(x=x, y=y, hw=2.5 if kind == '!' else 4, hh=6.5)
def tab(rows): return L.table_from([L.table_from({k: v for k, v in r.items() if v is not None}) for r in rows])
def run(items, marks=(), inside=None, moved=None):
    o = dict(size=S)
    if inside: o['inside'] = L.eval(inside)
    if moved: o['wasMoved'] = L.table_from({k: True for k in moved})
    g, n = A(tab(items), tab(marks), L.table_from(o))
    return [dict(x=g[k].x, y=g[k].y, tx=g[k].tx, ty=g[k].ty, moved=g[k].moved, off=g[k].off, key=g[k].key,
                 kin=g[k].kin, m=list(g[k].members.values())) for k in range(1, n + 1)]
def edge(m, g): return math.hypot(max(abs(g['x'] - m['x']) - m['hw'], 0), max(abs(g['y'] - m['y']) - m['hh'], 0))
def shift(g): return math.hypot(g['x'] - g['tx'], g['y'] - g['ty'])

g, = run([I(40, 0, 1)], [M(0, 0)])
expect("an icon clear of everything stays put", (g['moved'], g['x'], g['y']), (False, 40, 0))
g, = run([I(12, 4.5, 1, 'general')], [M(0, 0)])
expect("12 to the side of a \"!\" (Barg, Dec 27): never touched it, stays", g['moved'], False)
m = M(0, 0)
g, = run([I(4.4, -7.2, 1, 'flight')], [m])
expect("really on it (Devrak): nudged clear", (g['moved'], edge(m, g) >= HALF - 1e-6), (True, True))
expect("...a little, so no lead line", (shift(g) < HALF, g['off']), (True, False))
g, = run([I(0, 0, 1)], [m])
expect("dead center: beside it, just clear", (edge(m, g) >= HALF - 1e-6, shift(g) < 10.4), (True, True))
g, = run([I(0, 0, 1)], [M(x, 0) for x in range(-12, 13, 6)])
expect("a wall of markers: far off its spot, so it gets a line", (g['moved'], g['off']), (True, True))

# at the edge of a marker: no flicker
x = 2.5 + HALF - 0.8
expect("overlapping by 0.8: left alone", run([I(x, 0, 7)], [m])[0]['moved'], False)
expect("...but if it was moved, it stays moved", run([I(x, 0, 7)], [m], moved=[7])[0]['moved'], True)
g, = run([I(55, 0, 1)], [M(52, 0)], 'function(x, y) return x * x + y * y <= 58 * 58 end')
expect("near the map's edge it stays inside", (g['moved'], math.hypot(g['x'], g['y']) <= 58), (True, True))

# stacks
r = run([I(30, 30, 1), I(33, 31, 2), I(29, 34, 3), I(60, 30, 4)])
expect("three stacked extras make one pile", [len(g['m']) for g in r], [3, 1])
expect("...its key is the smallest", r[0]['key'], 1)
r = run([I(3, 3, 1, near=True), I(5, 3, 2, near=True)])
expect("extras stack near you too (no opening up), unmoved", (len(r), r[0]['moved']), (1, False))
expect("two extras that only touch stay single", len(run([I(30, 30, 1), I(42, 30, 2)])), 2)
r = run([I(100, 100, 2), I(101, 101, 3), I(102, 100, 1, 'prof')])
main = [g for g in r if g['kin']][0]; rest = [g for g in r if not g['kin']][0]
expect("a main icon stays out of the pile and on its spot", (len(r), main['moved'], len(rest['m'])), (2, False, 2))
expect("...the pile makes room: half of it shows, no line",
       (math.hypot(main['x'] - rest['x'], main['y'] - rest['y']) >= HALF - 1e-6, rest['off']), (True, False))
r = run([I(100, 100, 1, 'mytrainer'), I(100, 100, 2, 'classpet')])
expect("two main icons on one spot: both show, no lines",
       (math.hypot(r[0]['x'] - r[1]['x'], r[0]['y'] - r[1]['y']) >= HALF - 1e-6, r[0]['off'] or r[1]['off']), (True, False))
AUC = [(100, 100), (119.8, 100), (110, 117)]
expect("three auctioneers a step apart: one icon", len(run([I(x, y, i, 'auction') for i, (x, y) in enumerate(AUC)])), 1)
expect("...each on its own spot when you're near",
       [g['moved'] for g in run([I(x, y, i, 'auction', True) for i, (x, y) in enumerate(AUC)])], [False] * 3)
expect("auctioneers 3 icons apart stay separate", len(run([I(100, 100, 1, 'auction'), I(140, 100, 2, 'auction')])), 2)

# a stack counts whole (Ratchet, Dec 27 03:15: its rings covered a "!")
def pile(marks, up=1, moved=None):
    g, n = A(tab([I(0, 0, 1), I(1, 0, 2)]), tab(marks), L.table_from(dict(size=S, up=up, ring=4, count=5, countHalf=5.25))); assert n == 1
    return dict(x=g[1].x, y=g[1].y, moved=g[1].moved, off=g[1].off)
def whole(m, g, up=1): return edge(m, g) >= HALF - 1e-6 and edge(m, dict(x=g['x'] - 4, y=g['y'] + 4 * up)) >= HALF - 1e-6 and edge(m, dict(x=g['x'] + 5, y=g['y'] - 5 * up)) >= 5.25 - 1e-6
for up in (1, -1):
    m = M(-9.5, 4 * up); g = pile([m], up)
    expect("a \"!\" under a stack's rings (%s): nudged until all of it is clear, no line" % ("minimap" if up == 1 else "world map"), (g['moved'], whole(m, g, up), g['off']), (True, True, False))
m = M(10.5, -9); g = pile([m]); expect("a \"!\" under its count: the same", (g['moved'], whole(m, g)), (True, True))
expect("a lone icon there never touched it", run([I(0, 0, 1)], [M(-9.5, 4)])[0]['moved'], False)

# random towns: nothing hides a marker or a main icon, and lines are rare
random.seed(27); lines = groups = bad = 0
for _ in range(400):
    items = [I(random.uniform(-90, 90), random.uniform(-90, 90), i, random.choice([None, None, 'flight', 'general', 'inn', 'prof', 'mail'])) for i in range(25)]
    marks = [M(random.uniform(-90, 90), random.uniform(-90, 90), random.choice('!?')) for _ in range(8)]
    r = run(items, marks)
    for i, g in enumerate(r):
        groups += 1; lines += bool(g['off'])
        if min(edge(k, g) for k in marks) < HALF - 1.5 - 1e-6: bad += 1
        if any(h['kin'] and h is not g and math.hypot(h['x'] - g['x'], h['y'] - g['y']) < HALF - 1e-6 for h in r): bad += 1
expect("400 random towns: no marker or main icon hidden", bad, 0)
print("     lines: %d of %d icons" % (lines, groups))
expect("...and under 2% of icons need a line", lines < groups * 0.02, True)
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
