# AetherFrames 1.23.3 (Dec 21): the 3D portrait (model, glow, dark backing)
# sits in BACKGROUND strata, under the unit frame (LOW). A model ignores frame
# levels in its strata, so in LOW it drew over the rim and spilled past the
# face circle (user 08:28: "character models are no longer contained to the
# circle"). The frame itself stays in LOW (frames_strata_test.py).
src = open('frames_test.py').read()
pre = src.split("src=open('/home/claude/brand/AetherFrames")[0]
exec(pre)
L.execute(r'''
UnitIsVisible = function() return true end
UnitIsConnected = function() return true end
UnitGUID = function(u) return "GUID-" .. u end
local orig = CreateFrame
CreateFrame = function(kind, name, parent, tmpl)
  local f = orig(kind, name, parent, tmpl)
  f.strata = "MEDIUM"
  f.SetFrameStrata = function(self, s) self.strata = s end
  f.GetFrameStrata = function(self) return self.strata end
  if kind == "PlayerModel" then
    f.file = 0
    function f:ClearModel() self.file = 0 end
    function f:SetUnit(u) self.file = 1000; return true end
    function f:GetModelFileID() return self.file end
  end
  return f
end
AetherFramesDB = { tot = true, portrait3d = true, party = true }
''')
src = open('/home/claude/brand/AetherFrames/AetherFrames.lua').read().replace("local ADDON = ...", "local ADDON = 'AetherFrames'")
L.execute(src)
L.execute('''
for _,o in ipairs(ALL) do if o.scripts.OnEvent then EV=o end end
EV.scripts.OnEvent(EV,"ADDON_LOADED","AetherFrames"); EV.scripts.OnEvent(EV,"PLAYER_LOGIN")
AetherFramesTarget.shown=true
EV.scripts.OnEvent(EV,"PLAYER_TARGET_CHANGED")
for i=1,4 do EV.scripts.OnUpdate(EV,0.1) end
''')
bad = 0
def check(c, m):
    global bad
    print(("ok   " if c else "FAIL ") + m); bad += 0 if c else 1
for n in ["AetherFramesPlayer", "AetherFramesPet", "AetherFramesTarget"]:
    check(L.eval(n + '.strata') == "LOW", "%s stays in LOW (%s)" % (n, L.eval(n + '.strata')))
    for part in ["model", "portraitBack", "faceBacking"]:
        s = L.eval('%s.%s and %s.%s.strata' % (n, part, n, part))
        check(s == "BACKGROUND", "%s.%s in BACKGROUND, under the rim (%s)" % (n, part, s))
T = 'AetherFramesTarget'
check(L.eval(T + '.faceMode') == "3d", "target shows its 3D model (%s)" % L.eval(T + '.faceMode'))
# something sets the frame's strata later, pulling the model back up with it:
# the next model load puts it back under the rim
L.execute(T + '.model.strata = "LOW"; ' + T + '.portraitBack.strata = "LOW"')
L.execute('UnitGUID = function(u) return "GUID2-" .. u end; EV.scripts.OnEvent(EV,"PLAYER_TARGET_CHANGED"); for i=1,4 do EV.scripts.OnUpdate(EV,0.1) end')
check(L.eval(T + '.model.strata') == "BACKGROUND" and L.eval(T + '.portraitBack.strata') == "BACKGROUND",
      "after a strata change, a new target puts the model back in BACKGROUND")
# Dec 21 11:27 (the red-square test): a frame above the unit frame covers the
# model, the unit frame's own art doesn't. The rim, rings, marks and hit number
# live on f.cover, one level up; the dark disc stays behind the flat face.
for n in ["AetherFramesPlayer", "AetherFramesPet", "AetherFramesTarget"]:
    cov = L.eval(n + '.cover')
    check(cov is not None and L.eval(n + '.cover.parent == ' + n), "%s: a cover frame on the unit frame (the mock has no levels)" % n)
    check(all(L.eval('%s.%s.parent == %s.cover' % (n, k, n)) for k in ("crestRim", "crestGold", "crestGold3d")),
          "%s: rim and rings on the cover (over the model)" % n)
    check(not L.eval('%s.crestDark.parent == %s.cover' % (n, n)), "%s: the dark disc stays under the flat face" % n)
check(all(L.eval('AetherFramesTarget.marks.%s.parent == AetherFramesTarget.cover' % k) for k in ("elite", "rare", "rareelite", "worldboss", "glow")),
      "target's marks on the cover too (the skull stays over the rings)")
check(L.eval('AetherFramesPlayer.hitNumber.parent == AetherFramesPlayer.cover'), "hit number over the rim")
print("ALL OK" if not bad else "%d FAILED" % bad)
