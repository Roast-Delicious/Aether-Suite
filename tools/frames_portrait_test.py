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
# look B (user, Dec 15 14:29): in 3D the gold ring hugs the face, sized to the model's square
check(L.eval(T + '.crestGold3d.shown') and not L.eval(T + '.crestGold.shown') and L.eval(T + '.crestRim.shown'),
      "3D: the hugging gold ring and the rim show, the usual gold ring hides")
f = 'AetherFramesTarget'
check(abs(L.eval(f + '.crestGold3d.w') - L.eval(f + '.model.w')) < 0.01 and abs(L.eval(f + '.portraitBack.w') - L.eval(f + '.model.w')) < 0.01,
      "Target: gold ring and glow are the model's square (%.1f)" % L.eval(f + '.model.w'))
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
print("ALL OK" if ok else "FAILED")
