# AetherFrames 1.17.1 (Dec 6): unit frames sit in LOW strata, like Blizzard's,
# so windows (MEDIUM) cover the whole frame. In MEDIUM the 3D portrait's head
# showed through the transmog window (a model ignores frame levels).
src = open('frames_test.py').read()
pre = src.split("src=open('/home/claude/brand/AetherFrames")[0]
exec(pre)
L.execute(r'''
STRATA = {}
local orig = CreateFrame
CreateFrame = function(kind, name, parent, tmpl)
  local f = orig(kind, name, parent, tmpl)
  if name and name:match("^AetherFrames") then
    f.SetFrameStrata = function(self, s) STRATA[name] = s end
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
''')
bad = 0
def check(c, m):
    global bad
    print(("ok   " if c else "FAIL ") + m); bad += 0 if c else 1
for n in ["AetherFramesPlayer", "AetherFramesPet", "AetherFramesTarget", "AetherFramesTargetTarget", "AetherFramesParty1"]:
    check(L.eval('STRATA["%s"]' % n) == "LOW", "%s in LOW strata (%s)" % (n, L.eval('STRATA["%s"]' % n)))
print("ALL OK" if not bad else "%d FAILED" % bad)
