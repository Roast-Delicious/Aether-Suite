# Your pet in the target or target-of-target frame gets the pet frame's
# camera and pose (user's clip, Dec 24: Johnson flew out of the small circle:
# his pet frame has zoom 3 and the Walk pose, the target of target 1.3 and
# his swooping idle).
src = open('frames_camera_nudge_test.py').read()
# the shared mock's models don't have OnModelLoaded; the game's do
src = src.replace("    f.file = 0\n", "    f.file = 0\n    function f:HasScript() return true end\n", 1)
exec(src.split("bad = 0")[0])
bad = 0
def check(c, m):
    global bad
    print(("ok   " if c else "FAIL ") + m); bad += 0 if c else 1
E = L.eval
L.execute(r'''
SAME = {}; ISPLAYER.target = false
UnitIsUnit = function(a, b) return SAME[a] == b end
UnitExists = function() return true end
UnitName = function(u) return u == "pet" and "Johnson" or "Croc" end
AetherFramesDB.portraitTune.pet = { zoom = 3 }
AetherFramesDB.portraitPose = { pets = { Johnson = 4 } }
FRAMES = { target = AetherFramesTarget, targettarget = AetherFramesTargetTarget, pet = AetherFramesPet }
for _, f in pairs(FRAMES) do f.model.SetAnimation = function(self, id) self.anim = id end end
function fit(u) local m = FRAMES[u].model; m.anim = nil; m.scripts.OnModelLoaded(m); return m.zoom, m.anim end
''')
def fit(u): return tuple(L.eval('{fit("%s")}' % u)[i] for i in (1, 2))
check(fit("pet") == (3, 4), "pet frame: zoom 3, Walk %s" % (fit("pet"),))
for u in ("target", "targettarget"):
    L.execute('SAME = {}')
    check(fit(u) == (1.3, None), "%s, a mob: its own framing, no pose %s" % (u, fit(u)))
    L.execute('SAME = { %s = "pet" }' % u)
    check(fit(u) == (3, 4), "%s, your pet: the pet frame's zoom and pose %s" % (u, fit(u)))
# the game hides UnitIsUnit's answer: the ids decide; hidden too: as before
L.execute('''SECRET = {}; issecretvalue = function(v) return v == SECRET end
UnitIsUnit = function() return SECRET end; GUIDS.pet = "Pet-1"; GUIDS.targettarget = "Pet-1"''')
check(fit("targettarget") == (3, 4), "answer hidden: the ids match, the pet's camera")
L.execute('GUIDS.targettarget = "Creature-2"')
check(fit("targettarget") == (1.3, None), "answer hidden, other id: its own framing")
L.execute('GUIDS.targettarget = SECRET')
check(fit("targettarget") == (1.3, None), "both hidden: its own framing, no error")
L.execute('GUIDS.pet = nil; GUIDS.targettarget = nil')
check(fit("targettarget") == (1.3, None), "no pet, no ids: not taken for your pet")
print("ALL OK" if not bad else "FAILED"); sys.exit(1 if bad else 0)
