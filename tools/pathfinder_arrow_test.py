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
FRAMES = {}; T.SetScript = function(s, k, f) s.tick = f; FRAMES[#FRAMES + 1] = s end; T.SetFrameLevel = function(s, l) s.level = l end
T.SetScale = function(s, v) s.scale = v end; T.SetPoint = function(s, ...) s.at = { ... }; PLACED = (PLACED or 0) + 1 end
T.CreateTexture = function(s) s.art = setmetatable({}, T); return s.art end; T.SetTexture = function(s, p) s.path = p end
T.SetTexCoord = function(s, ...) SETS = SETS + 1; s.tc = { ... } end
GetCVar = function() return ROT end; GetPlayerFacing = function() return FACE end
AetherPathfinderDB = { arrow = true, arrowLap = 1.3 }
THEIRS = setmetatable({ pinTemplate = "GroupMembersPinTemplate", up = true }, T); THEIRS.IsShown = function(s) return s.up end; THEIRS.GetFrameLevel = function() return 2300 end; ALPHA = 1
H = {}; LAYER = 1; THEIRS.HookScript = function(s, k, f) H[k] = f end; THEIRS.SetAlpha = function(s, a) LAYER = a end; THEIRS.SetUnitColor = function(s, u, r, g, b, a) if u == "player" then ALPHA = a end end
GAME = function() ALPHA = 1; if H.OnUpdate then H.OnUpdate(THEIRS) end end   -- the game's update shows its arrow; our hook runs after it
CANVAS = setmetatable({}, T); CANVAS.GetChildren = function() return setmetatable({}, T), THEIRS end; CANVAS.GetWidth = function() return 1000 end; CANVAS.GetHeight = function() return 660 end
ZOOM, MAP, PX, PY, ASKED = 0.7, 52, 100, 200, 0
WorldMapFrame = { ScrollContainer = { Child = CANVAS, GetCanvasScale = function() return ZOOM end }, GetMapID = function() return MAP end }
UnitPosition = function() return PX, PY end; NOPOS = false
C_Map = { GetPlayerMapPosition = function() ASKED = ASKED + 1; if not NOPOS then return { GetXY = function() return 0.427, 0.539 end } end end }''')
L.execute(open('/home/claude/brand/AetherPathfinder/AetherPathfinder_Arrow.lua').read())
L.execute('MINI = FRAMES[1]; local W = WorldMapFrame; WorldMapFrame = nil; FRAMES[2].tick(FRAMES[2]); EARLY = #FRAMES; WorldMapFrame = W; FRAMES[2].tick(FRAMES[2]); WORLD = FRAMES[3]; TICK = function(_, e) MINI.tick(MINI, e) end; TEX, PATH = MINI.art, MINI.art.path; TC = nil')
tick = lambda e=0.0: L.eval('function(e) TICK(nil, e) end')(e)
def tc(): t = list(L.eval('MINI.art.tc').values()); return [(t[i], t[i + 1]) for i in range(0, 8, 2)]   # UL, LL, UR, LR
expect("the art is in the Hub's Media", os.path.exists('/home/claude/brand/' + L.eval('PATH').replace('Interface\\AddOns\\', '').replace('\\', '/')), True)
tick()
expect("shown, over the icons and under the buttons", (L.eval('TEX.shown'), L.eval('MINI.level')), (True, 11))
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
L.execute('AetherPathfinderDB.arrow = true; FACE = math.pi / 2; TICK(nil, 0)')
expect("the world map loads later: waits for it, then attaches", (L.eval('EARLY'), L.eval('#FRAMES')), (2, 3))
# ---- world map (user 09:05: "world map got no love?")
w = lambda e=0.0: L.eval('function(e) WORLD.tick(WORLD, e) end')(e); up = lambda: L.eval('WORLD.art.shown')
w()
expect("world map: shown, just above the game's own pin, the minimap's art", (up(), L.eval('WORLD.level'), os.path.exists('/home/claude/brand/' + L.eval('WORLD.art.path').replace('Interface\\AddOns\\', '').replace('\\', '/'))), (True, 2301, True))
def on_map(): return (round(L.eval('WORLD.at[4]') * L.eval('WORLD.scale'), 3), round(L.eval('WORLD.at[5]') * L.eval('WORLD.scale'), 3))
expect("...on your spot", on_map(), (427.0, -355.74))
L.execute('GAME()'); expect("...the game's silver arrow is see-through", L.eval('ALPHA'), 0)
g = lambda n=1: [L.execute('GAME()') for _ in range(n)] and L.eval('LAYER')
g(3); expect("...and once it settles, your group's layer is shown", L.eval('LAYER'), 1)
L.execute('ZOOM = 1.2'); expect("zooming: the layer hides for two frames, so no silver flash", [g(), g(), g()], [0, 0, 1])
L.execute('ZOOM = 1.3'); a = g(); L.execute('ZOOM = 1.4'); b = g(); expect("...and all the way through a longer zoom", [a, b, g(), g()], [0, 0, 0, 1])
for k in ('OnShow', 'OnEvent'): L.execute('H.%s(THEIRS)' % k); expect("the same after %s" % k, [g(), g(), g()], [0, 0, 1])
L.execute('ZOOM = 1.9'); w(); expect("...and still there, the same size, zoomed in", (on_map(), round(L.eval('WORLD.scale') * 1.9, 6)), ((427.0, -355.74), 1.0))
expect("...turned like the minimap's", [round(v % .125, 6) for v in L.eval('WORLD.art.tc').values()], [round(v % .125, 6) for v in L.eval('MINI.art.tc').values()])
n = L.eval('ASKED'); p = L.eval('PLACED')
for _ in range(50): w(0.016)
expect("standing still: position not asked again, not placed again", (L.eval('ASKED'), L.eval('PLACED')), (n, p))
L.execute('PX = 101'); w(); expect("moving: asked again", L.eval('ASKED'), n + 1)
L.execute('THEIRS.up = false'); w(); expect("a map where the game hides its arrow: ours hides too", up(), False)
L.execute('THEIRS.up = true; MAP = 1; NOPOS = true'); w(); expect("a map you're not on: hidden", up(), False)
L.execute('MAP = 52; NOPOS = false; PX = nil'); w(); L.execute('GAME()'); expect("dungeons: hidden, the game's shows", (up(), L.eval('ALPHA')), (False, 1))
L.execute('PX = 5'); w(); expect("back outside: shown", up(), True)
L.execute('H.OnShow(THEIRS)'); g(); L.execute('AetherPathfinderDB.arrow = false'); w(); L.execute('GAME()'); expect("the same switch turns it off, and the game's arrow is back, even mid-zoom", (up(), L.eval('ALPHA'), L.eval('LAYER')), (False, 1, 1))
expect("nothing was written to the game's pin", L.eval('(function() local n = 0; for k in pairs(THEIRS) do n = n + 1 end; return n end)()'), 7)
L.execute('AetherPathfinderDB.arrow = true; FACE = 0; collectgarbage(); collectgarbage("stop"); M0 = collectgarbage("count"); for i = 1, 20000 do FACE = i / 1000; TICK(nil, 0.016) end; M1 = collectgarbage("count")')
print("     memory for 20,000 updates (the test's own texture stub included): %.0f KB" % (L.eval('M1 - M0')))
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
