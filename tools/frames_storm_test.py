# Storm clouds behind the portraits and the storm over a dead pet (user, Dec 24
# 06:28-07:02): tinted by level, class, or Aether blue; still behind a flat
# face; on death your pet's model gives way to wings and a dark halo, and
# comes back exactly as it was.
import os, struct
src = open('frames_portrait_test.py').read()
exec(src[:src.index("ok = True")])
ok = True
def check(c, m):
    global ok; ok = ok and bool(c); print(("ok   " if c else "FAIL ") + m)
E = L.eval
L.execute(r'''
DEADU = {}; UnitIsDeadOrGhost = function(u) return DEADU[u] == true end
SAME = {}; UnitIsUnit = function(a, b) return a == b or SAME[a] == b end
ISP = { player = true }; UnitIsPlayer = function(u) return ISP[u] == true end
UnitCanAttack = function(_, u) return not ISP[u] end
CLASS = "HUNTER"; UnitClass = function(u) return CLASS, CLASS end
CCOL = { HUNTER = {r=.67,g=.83,b=.45}, SHAMAN = {r=0,g=.44,b=.87}, WARLOCK = {r=.53,g=.53,b=.93}, MAGE = {r=.25,g=.78,b=.92}, ROGUE = {r=1,g=.96,b=.41} }
C_ClassColor = { GetClassColor = function(t) return CCOL[t] end }
P, T, O, ME = AetherFramesPet, AetherFramesTarget, AetherFramesTargetTarget, AetherFramesPlayer
P.shown, ME.shown, O.shown = true, true, false
SAID = {}; print = function(...) SAID[#SAID + 1] = table.concat({ ... }, " ") end
function RUN(sec, each) for i = 1, math.floor(sec * 30 + 0.5) do NOWT = NOWT + 1/30; EV.scripts.OnUpdate(EV, 1/30); if each then each() end end end
function RETARGET() EV.scripts.OnEvent(EV, "PLAYER_TARGET_CHANGED") end
EV.scripts.OnEvent(EV, "UNIT_PET", "player"); EV.scripts.OnEvent(EV, "PLAYER_ENTERING_WORLD"); RUN(1)
function HI(f) local v = f.clouds[1].vc; return v[1], v[2], v[3] end
function LO(f) local v = f.portraitDisc.vc; return v[1], v[2], v[3] end
''')
def hi(f): return E('HI(%s)' % f)
# ---- the sky ----
check(all(E(f + '.clouds') is not None and E(f + '.portraitBack.shown') for f in ('ME', 'P', 'T')), "you, your pet and the target have clouds")
b = hi('ME'); check(b[2] > b[1] > b[0] and b == hi('P'), "you and your pet: the same blue %s" % (tuple(round(v, 2) for v in b),))
check(E('ME.cloudAt ~= P.cloudAt'), "but not the same piece of sky")
lvl = E('UNITS.player.lvl')
def mob(d): L.execute('UNITS.target.lvl = %d; RETARGET()' % (lvl + d)); return hi('T')
r, o, y, g, gr = mob(6), mob(3), mob(0), mob(-5), mob(-30)
check(r[0] > 3 * r[1] and o[0] > o[1] > o[2] and g[1] > 2 * g[0] and max(gr) - min(gr) < 1e-6, "mobs: red, orange, green, gray by level")
check(abs(y[1] / y[0] - .69) < .06 and y[2] < .2, "your level: Aether gold, not lemon (green/red %.2f)" % (y[1] / y[0]))
L.execute('ISP.target = true; RETARGET()'); h = hi('T')
check(h[1] > h[0] > h[2], "a player: their class color (Hunter)")
L.execute('CLASS = "SHAMAN"; RETARGET()'); sh = E('(function() return LO(T) end)()'); check(hi('T')[2] > .95 and sh[2] > .3, "Shaman blue is lifted, not muddy")
L.execute('CLASS = "WARLOCK"; RETARGET()'); w, wl = hi('T'), E('(function() return LO(T) end)()')
check(abs(w[0] - .701) < .02 and abs(w[1] - .354) < .02 and w[2] > .9 and wl[0] > 2 * wl[1], "a warlock: deep purple, as in the mockup (W3): %s" % (tuple(round(v, 2) for v in w),))
L.execute('CLASS = "MAGE"; RETARGET()'); mg = hi('T'); check(mg[1] > 1.5 * mg[0] and w[0] > 1.8 * w[1], "...nothing like a mage's"); L.execute('CLASS = "SHAMAN"; RETARGET()')
L.execute('SlashCmdList.AETHERFRAMES("classglow off")'); check(hi('T') == b, "class color off: Aether blue"); L.execute('SlashCmdList.AETHERFRAMES("classglow on"); ISP.target = nil; RETARGET()')
# it drifts, and never leaves the texture's range (the PC's uptime bug, Dec 21)
L.execute('LAST = P.clouds[1].tc[1]; RUN(2)'); check(E('P.clouds[1].tc[1] ~= LAST'), "the clouds drift")
L.execute('BAD = 0; for i = 1, 40 do EV.scripts.OnUpdate(EV, 86400.3 * i); for _, c in ipairs(P.clouds) do if c.tc[1] < 0 or c.tc[2] > 1.5 then BAD = BAD + 1 end end end')
check(E('BAD') == 0, "... and stay in range after weeks")
# ---- flat ----
L.execute('SlashCmdList.AETHERFRAMES("portraits 2d"); RUN(1); LAST = ME.clouds[1].tc[1]; RUN(3)')
check(E('ME.face.shown and ME.portraitBack.shown and not ME.model.shown and not ME.crestDark.shown'), "flat: the face over the clouds, no dark disc between")
check(E('ME.clouds[1].tc[1] == LAST'), "flat: the clouds hold still")
check('storm_facemask' in E('ME.face.mask.tex'), "flat: the picture's edge fades")
L.execute('SlashCmdList.AETHERFRAMES("portraits 3d"); RUN(1)')
# ---- your pet dies ----
P0 = hi('P'); L.execute('AetherFramesDB.portraitPose = { pets = { Steve = 4 } }; AetherFramesDB.portraitTune = { pet = { zoom = 3 } }; TUNE = AetherFramesDB.portraitTune')
check(not E('P.storm.shown') and E('P.model.alpha') == 1, "alive: no storm")
L.execute('DEADU.pet = true; TOP = 0; RUN(1.2, function() TOP = math.max(TOP, P.storm.flash.alpha) end)')
check(E('TOP') > .9 and E('P.storm.flash.alpha') < .01, "it dies: a flash that's gone again")
check(E('P.storm.shown and P.storm.wings.alpha == 1 and P.storm.halo.alpha == 1 and P.model.alpha == 0'), "the wings and the halo in the model's place")
s = hi('P'); check(s != P0 and max(s) - min(s) < .2, "under a gray storm sky")
L.execute('EV.scripts.OnEvent(EV, "UNIT_MODEL_CHANGED", "pet"); EV.scripts.OnEvent(EV, "UNIT_HAPPINESS", "pet"); EV.scripts.OnEvent(EV, "UNIT_LEVEL", "pet"); RUN(.1)')
check(hi('P') == s and E('P.model.alpha') == 0, "updates don't bring the model or the blue back")
check(E('ME.storm == nil and ME.model.alpha == 1') and not E('T.storm.shown'), "only your pet's: not you, not the target")
L.execute('CELLS = {}; N = 0; BMAX = 0; HITS = 0; UP = false; RUN(8.6, function() local c = P.storm.cell; if not CELLS[c] then CELLS[c] = true; N = N + 1 end local a = P.storm.bolt.alpha; BMAX = math.max(BMAX, a); if a > .5 and not UP then HITS = HITS + 1; UP = true elseif a < .3 then UP = false end end)')
check(E('N') >= 90, "the wings run through their beat (%d of 100 frames seen)" % E('N'))
check(E('BMAX') > .7 and E('HITS') <= 5, "lightning now and then (%d flashes in 8.6 s, never a strobe)" % E('HITS'))
L.execute('TOP = 0; DEADU.pet = nil; RUN(1.2, function() TOP = math.max(TOP, P.storm.flash.alpha) end)')
check(E('TOP') > .9 and not E('P.storm.shown') and E('P.model.alpha') == 1 and hi('P') == P0, "revived: a flash, then the model and the blue are back")
check(E('AetherFramesDB.portraitPose.pets.Steve == 4 and AetherFramesDB.portraitTune == TUNE and TUNE.pet.zoom == 3 and TUNE.pet.x == nil'), "its pose and zoom weren't touched")
# gone and another pet comes: no storm left over, no flash
L.execute('DEADU.pet = true; RUN(1.5); P.shown = false; RUN(3); DEADU.pet = nil; P.shown = true; TOP = 0; EV.scripts.OnEvent(EV, "UNIT_PET", "player"); RUN(.5, function() TOP = math.max(TOP, P.storm.flash.alpha) end)')
check(not E('P.storm.shown') and E('P.model.alpha') == 1 and E('TOP') < .05, "another pet: its own face at once")
# your dead pet as the target; then a mob
L.execute('SAME.target = "pet"; DEADU.target = true; DEADU.pet = true; RETARGET(); RUN(.3)')
check(E('T.storm.shown and T.model.alpha == 0'), "your dead pet as the target: the storm there too")
L.execute('SAME.target = nil; RETARGET(); RUN(.3)')
check(not E('T.storm.shown') and E('T.model.alpha') == 1, "a dead mob or player as the target: no storm")
# flat portraits get it too
L.execute('DEADU.pet = nil; RUN(1.5); SlashCmdList.AETHERFRAMES("portraits 2d"); RUN(1); DEADU.pet = true; RUN(1.5)')
check(E('P.storm.shown and P.face.alpha == 0'), "flat portraits: the storm hides the face")
L.execute('DEADU.pet = nil; RUN(1.5)'); check(E('not P.storm.shown and P.face.alpha == 1'), "... and gives it back")
L.execute('SlashCmdList.AETHERFRAMES("portraits 3d"); RUN(1)')
# the switch, the test, and a hidden answer
L.execute('SlashCmdList.AETHERFRAMES("petstorm off"); DEADU.pet = true; RUN(2)'); check(not E('P.storm.shown') and E('P.model.alpha') == 1, "/af petstorm off: no storm")
L.execute('SlashCmdList.AETHERFRAMES("petstorm on"); RUN(1.5)'); check(E('P.storm.shown'), "/af petstorm on: there it is")
L.execute('DEADU.pet = nil; RUN(1.5); SlashCmdList.AETHERFRAMES("petstorm test"); RUN(2)'); check(E('P.storm.shown'), "/af petstorm test: the storm, pet alive")
L.execute('RUN(10)'); check(not E('P.storm.shown') and E('P.model.alpha') == 1, "... for ten seconds")
L.execute('SECRET = {}; issecretvalue = function(v) return v == SECRET end; UnitIsDeadOrGhost = function(u) if u == "pet" then return SECRET end return false end')
L.execute('AetherFrames_StormHidden = pcall(RUN, 1)'); check(E('AetherFrames_StormHidden') and not E('P.storm.shown'), "the game hides the answer: no storm, no error")
# ---- the art ----
M = '/home/claude/brand/AetherHub/Media/'
for n, size in dict(cloud=(512, 256), mask=(128, 128), facemask=(128, 128), wings=(1024, 1024), halo=(256, 256), corona_1=(256, 256), corona_2=(256, 256), glow=(128, 128)).items():
    f = M + 'storm_%s.tga' % n; check(os.path.exists(f) and struct.unpack('<HH', open(f, 'rb').read(16)[12:16]) == size, "art: storm_" + n)
print("ALL OK" if ok else "FAILED")
