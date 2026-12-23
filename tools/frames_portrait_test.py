# Dungeon portraits (user, Dec 1 02:56: "instead of mob portraits, I'm getting
# random humans, dwarves"). The game sometimes won't give a mob's model in an
# instance; the frame used to keep the last model it had (often a party member).
src = open('frames_test.py').read()
pre = src.split("src=open('/home/claude/brand/AetherFrames")[0]
exec(pre)
L.execute(r'''
NOWT = 1000; GetTime = function() return NOWT end
NOMODEL = {}                 -- units the game won't give a model for
GUIDS = { target = "Creature-1" }
UnitGUID = function(u) return GUIDS[u] end
UnitIsVisible = function() return true end
UnitIsConnected = function() return true end
local orig = CreateFrame
CreateFrame = function(kind, name, parent, tmpl)
  local f = orig(kind, name, parent, tmpl)
  if kind == "PlayerModel" then
    f.file = 0
    function f:ClearModel() self.file = 0; self.cleared = (self.cleared or 0) + 1 end
    function f:SetUnit(u) if NOMODEL[u] then return false end self.file = 1000 + #u; self.who = u; return true end
    function f:GetModelFileID() return self.file end
  end
  return f
end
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
ok = True
def check(c, m):
    global ok
    print(("ok   " if c else "FAIL ") + m); ok = ok and c
T = 'AetherFramesTarget'
check(L.eval(T + '.faceMode') == "3d" and L.eval(T + '.model.file') != 0, "a target with a model: 3D (%s)" % L.eval(T + '.faceMode'))
# since 1.28.0 the target has the water ring: its gold line rings the bigger face (was look B, Dec 15 14:29)
check(L.eval(T + '.ringGold.shown') and not any(L.eval(T + '.%s.shown' % k) for k in ('crestGold', 'crestGold3d', 'crestRim')),
      "3D: only the ring's own gold line shows, no older rim or gold ring")
f = 'AetherFramesTarget'
check(abs(L.eval(f + '.portraitBack.w') - 64) < 0.01 and abs(L.eval(f + '.ringGold.w') * 0.97 - 64) < 0.01,
      "Target: the glow fills the face, the gold line sits on its edge (64)")
# Dec 21 (the threat ring): your pet's face glow fills out to the ring (0.80 of the radius since 15:09)
f = 'AetherFramesPet'
S = 2 * L.eval(f + '.R')
check(abs(L.eval(f + '.portraitBack.w') - S * 0.80) < 0.01, "Pet: the face glow fills out to the threat ring (%.1f)" % L.eval(f + '.portraitBack.w'))
# a dungeon mob the game won't model: a new target, SetUnit gives nothing
L.execute('NOMODEL.target = true; GUIDS.target = "Creature-2"; EV.scripts.OnEvent(EV,"PLAYER_TARGET_CHANGED")')
check(L.eval(T + '.model.file') == 0, "the old model is cleared first, not left showing")
L.execute('NOWT = NOWT + 1; for i=1,4 do EV.scripts.OnUpdate(EV,0.1) end')
check(L.eval(T + '.faceMode') == "2d", "no model for it: the flat portrait instead (%s, %s)" % (L.eval(T + '.faceMode'), L.eval(T + '.faceWhy')))
check(not L.eval(T + '.model.shown'), "the 3D model is hidden")
check(L.eval(T + '.crestGold.shown') and not L.eval(T + '.crestGold3d.shown'), "flat portrait: the usual gold ring is back")
# a mob with a model again
L.execute('NOMODEL.target = nil; GUIDS.target = "Creature-3"; EV.scripts.OnEvent(EV,"PLAYER_TARGET_CHANGED"); NOWT = NOWT + 1; for i=1,4 do EV.scripts.OnUpdate(EV,0.1) end')
check(L.eval(T + '.faceMode') == "3d" and L.eval(T + '.model.shown'), "next target with a model: 3D again")
# Dec 23 07:59: target of target in a dungeon (the game hides the unit's id and has no model): the
# twice-a-second check tried 3D again and again, an empty blue disc 0.75 s of every second
O = 'AetherFramesTargetTarget'
L.execute("""NOMODEL.targettarget = true; NOMODEL.target = true; GUIDS.targettarget = nil; UNITS.targettarget = UNITS.targettarget or UNITS.target
%s.shown = true; EV.scripts.OnEvent(EV, "PLAYER_TARGET_CHANGED")
function RUNFOR(n) local blank = 0; for i = 1, n do NOWT = NOWT + 0.1; EV.scripts.OnUpdate(EV, 0.1); if not %s.face.shown and %s.model.file == 0 then blank = blank + 1 end end return blank end""" % (O, O, O))
L.execute('FIRST = RUNFOR(10)')
check(L.eval(O + '.faceMode') == "2d" and L.eval(O + '.face.shown'), "target of target, no model: the flat face")
check(L.eval('RUNFOR(100)') == 0, "... and it stays: never empty in the next 10 s")
L.execute('EV.scripts.OnEvent(EV, "UNIT_TARGET", "target")')
check(L.eval('RUNFOR(20)') == 0, "it switches to someone else without a model: still never empty")
L.execute('NOMODEL.targettarget = nil; EV.scripts.OnEvent(EV, "UNIT_TARGET", "target")')
check(L.eval(O + '.face.shown') and L.eval(O + '.model.alpha') == 0, "someone with a model: tried behind the flat face")
check(L.eval('RUNFOR(10)') == 0 and L.eval(O + '.faceMode') == "3d" and L.eval(O + '.model.alpha') == 1 and not L.eval(O + '.face.shown'), "... then 3D takes over")
print("ALL OK" if ok else "FAILED")
