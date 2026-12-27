# AetherPathfinder_Arrow (user Dec 27): our arrow above the minimap's icons.
# Turns with you, laps at the set speed, hides when off or facing is unknown.
import lupa, sys, math, os
L = lupa.LuaRuntime(unpack_returned_tuples=True); ok = True
def expect(label, got, want):
    global ok; good = got == want; ok &= good; print(("ok   " if good else "FAIL ") + label + ("" if good else "   got %r, want %r" % (got, want)))
L.execute('''
SETS, ROT, FACE = 0, "0", 0
local T = {}; T.__index = function(_, k) return T[k] or function() end end
T.SetShown = function(s, v) s.shown = v end; T.Hide = function(s) s.shown = false end
T.SetTexCoord = function(s, ...) SETS = SETS + 1; TC = { ... } end; T.SetTexture = function(s, p) PATH = p end
T.SetScript = function(s, k, f) TICK = f end; T.SetFrameLevel = function(s, l) LEVEL = l end; T.GetFrameLevel = function() return 3 end
T.CreateTexture = function() TEX = setmetatable({}, T); return TEX end; T.SetSize = function(s, w) SIZE = w end
Minimap = setmetatable({}, T); CreateFrame = function() return setmetatable({}, T) end
GetCVar = function() return ROT end; GetPlayerFacing = function() return FACE end
AetherPathfinderDB = { arrow = true, arrowLap = 1.3 }''')
L.execute(open('/home/claude/brand/AetherPathfinder/AetherPathfinder_Arrow.lua').read())
tick = lambda e=0.0: L.eval('function(e) TICK(nil, e) end')(e)
def tc(): t = list(L.eval('TC').values()); return [(t[i], t[i + 1]) for i in range(0, 8, 2)]   # UL, LL, UR, LR
expect("the art is in the Hub's Media", os.path.exists('/home/claude/brand/' + L.eval('PATH').replace('Interface\\AddOns\\', '').replace('\\', '/')), True)
tick()
expect("shown, over the icons and under the buttons", (L.eval('TEX.shown'), L.eval('LEVEL')), (True, 11))
ul, ll, ur, lr = tc()
expect("facing north: upright", (abs(ul[1] - ur[1]) < 1e-9, ul[1] < ll[1], ul[0] < ur[0]), (True, True, True))
def spot(x, y):                       # which part of the art (east, north of its center; 1 = edge) shows at a screen spot
    ul, ll, ur, lr = tc(); a, b = (x + 1) / 2, (1 - y) / 2; h = 1 / 1.42 / 8 / 2
    u = [(ul[i] * (1 - a) + ur[i] * a) * (1 - b) + (ll[i] * (1 - a) + lr[i] * a) * b for i in (0, 1)]; cx, cy = [(ul[i] + lr[i]) / 2 for i in (0, 1)]
    return round((u[0] - cx) / h, 6) + 0.0, round((cy - u[1]) / h, 6) + 0.0
for name, face, at in (("north", 0, (0, 1)), ("west", math.pi / 2, (-1, 0)), ("south", math.pi, (0, -1)), ("east", 3 * math.pi / 2, (1, 0))):
    L.globals().FACE = face; tick(); expect("facing %s: the tip points there" % name, spot(*at), (0, 1))
L.globals().FACE = math.pi / 4; tick(); c = tc()
expect("turned, it stays inside its own frame", all(0 <= u <= 1 / 8 and 0 <= v <= 1 / 8 for u, v in c), True)
n = L.eval('SETS'); tick(0.0); expect("nothing changed: the texture isn't touched", L.eval('SETS'), n)
def frames(secs, step=1 / 60):
    seen = []; 
    for _ in range(round(secs / step)):
        tick(step); u, v = [sum(p[i] for p in tc()) / 4 for i in (0, 1)]; f = int(v * 8) * 8 + int(u * 8)
        if not seen or seen[-1] != f: seen.append(f)
    return seen
s = frames(2.6); expect("two laps in 2.6 seconds show all 64 frames in order", (len(set(s)), all((b - a) % 64 == 1 for a, b in zip(s, s[1:]))), (64, True))
L.execute('AetherPathfinderDB.arrowLap = 2.6'); expect("twice as slow: half the frames", 31 <= len(frames(2.6)) <= 34, True)
L.execute('ROT = "1"; FACE = 1'); tick(0.6); expect("rotating minimap: always up", spot(0, 1), (0, 1))
L.execute('ROT = "0"; FACE = nil'); tick(0.6); expect("facing unknown (dungeons): hidden", L.eval('TEX.shown'), False)
L.execute('FACE = 1; issecretvalue = function() return true end'); tick(); expect("facing secret: hidden", L.eval('TEX.shown'), False)
L.execute('issecretvalue = nil'); tick(); expect("known again: back", L.eval('TEX.shown'), True)
L.execute('AetherPathfinderDB.arrow = false'); tick(); expect("switched off: hidden", L.eval('TEX.shown'), False)
L.execute('AetherPathfinderDB.arrow = true; FACE = 0; collectgarbage(); collectgarbage("stop"); M0 = collectgarbage("count"); for i = 1, 20000 do FACE = i / 1000; TICK(nil, 0.016) end; M1 = collectgarbage("count")')
print("     memory for 20,000 updates (the test's own texture stub included): %.0f KB" % (L.eval('M1 - M0')))
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
