# AetherFrames (Dec 6): a player in the target frame gets exactly your
# portrait's camera (pulled back a little and raised); mobs keep theirs. The
# target of target takes your pet frame's shape (taller resource bar with
# numbers when your pet shows them). Unlocked frames move 1 px per arrow key
# (Shift: 10) after you click them.
import sys
src = open('frames_test.py').read()
pre = src.split("src=open('/home/claude/brand/AetherFrames")[0]
exec(pre)
L.execute(r'''
NOWT = 1000; GetTime = function() return NOWT end
GUIDS = { target = "Player-1", player = "Player-0" }
UnitGUID = function(u) return GUIDS[u] end
UnitIsVisible = function() return true end
UnitIsConnected = function() return true end
ISPLAYER = { player = true, target = true }
UnitIsPlayer = function(u) return ISPLAYER[u] == true end
UnitClass = function() return "Warlock", "WARLOCK", 9 end
SHIFT = false; IsShiftKeyDown = function() return SHIFT end
local orig = CreateFrame
CreateFrame = function(kind, name, parent, tmpl)
  local f = orig(kind, name, parent, tmpl)
  if kind == "PlayerModel" then
    f.file = 0
    function f:ClearModel() self.file = 0 end
    function f:SetUnit(u) self.file = 1000 + #u; return true end
    function f:GetModelFileID() return self.file end
    function f:SetCamDistanceScale(z) self.zoom = z end
    function f:SetViewTranslation(x, y) self.tx, self.ty = x, y end
  end
  return f
end
AetherFramesDB = { tot = true, portrait3d = true, portraitTune = { all = { x = 0, y = -2, zoom = 1.3 }, player = { x = 6, y = 2, zoom = 1.8 } } }
''')
src = open('/home/claude/brand/AetherFrames/AetherFrames.lua').read().replace("local ADDON = ...", "local ADDON = 'AetherFrames'")
L.execute(src)
L.execute('''
for _,o in ipairs(ALL) do if o.scripts.OnEvent then EV=o end end
EV.scripts.OnEvent(EV,"ADDON_LOADED","AetherFrames"); EV.scripts.OnEvent(EV,"PLAYER_LOGIN")
AetherFramesTarget.shown=true; AetherFramesPlayer.shown=true
EV.scripts.OnEvent(EV,"PLAYER_TARGET_CHANGED")
for i=1,4 do EV.scripts.OnUpdate(EV,0.1) end
''')
bad = 0
def check(c, m):
    global bad
    print(("ok   " if c else "FAIL ") + m); bad += 0 if c else 1
E = L.eval
T, P = 'AetherFramesTarget.model', 'AetherFramesPlayer.model'
L.execute('SetFace = SetFace')  # no-op
L.execute('for _, f in ipairs({AetherFramesTarget, AetherFramesPlayer}) do if f.model then f.model:GetScript("OnModelLoaded") end end')
# fit both cameras the way the game does when a model loads
L.execute('''local function fit(f) local s = f.model.scripts and f.model.scripts.OnModelLoaded; if s then s(f.model) end end
fit(AetherFramesPlayer); fit(AetherFramesTarget)''')
pz, tz = E(P + '.zoom'), E(T + '.zoom')
check(pz is not None and abs(pz - 1.8 * 1.12) < 1e-6, "your portrait: your zoom, pulled back a little (%s)" % pz)
check(tz == pz and E(T + '.tx') == E(P + '.tx') and E(T + '.ty') == E(P + '.ty'), "a player target: exactly your camera (%s %s,%s)" % (tz, E(T + '.tx'), E(T + '.ty')))
check(E(P + '.ty') == 4, "raised a little (2 + 2)")
L.execute('ISPLAYER.target = false; GUIDS.target = "Creature-9"; EV.scripts.OnEvent(EV,"PLAYER_TARGET_CHANGED"); for i=1,4 do EV.scripts.OnUpdate(EV,0.1) end')
check(E(T + '.zoom') == 1.3 and E(T + '.ty') == -2, "a mob target: the mob framing as before")
# target of target follows your pet frame (warlock: numbers on)
check(E('AetherFramesTargetTarget.spec.art') == "pet12" and E('AetherFramesTargetTarget.spec.bars[2].h') == 12, "target of target: the same shape as a warlock's pet frame")
check(E('AetherFramesTargetTarget.h') == E('AetherFramesPet.h'), "same height as the pet frame")
# nudging
L.execute('SlashCmdList.AETHERFRAMES("unlock")')
L.execute('''for _, o in ipairs(ALL) do if o.hint and o.hint.text and o.hint.text:find("^Your frame") then PM = o end end''')
check(E('PM ~= nil'), "your frame's mover")
L.execute('AetherFramesPlayer.l = AetherFramesPlayer.l or 100; AetherFramesPlayer.t = AetherFramesPlayer.t or 300')
L.execute('AetherFramesPlayer.GetLeft = function() return (AetherFramesDB.pos and AetherFramesDB.pos.player and AetherFramesDB.pos.player[1]) or 100 end; AetherFramesPlayer.GetTop = function() return (AetherFramesDB.pos and AetherFramesDB.pos.player and AetherFramesDB.pos.player[2]) or 300 end')
L.execute('PM.scripts.OnKeyDown(PM, "LEFT")')
check(E('AetherFramesDB.pos == nil or AetherFramesDB.pos.player == nil or AetherFramesDB.pos.player[1] == 100'), "arrow keys do nothing until you click a frame")
L.execute('PM.scripts.OnMouseDown(PM, "LeftButton"); PM.scripts.OnKeyDown(PM, "LEFT")')
x1 = E('AetherFramesDB.pos.player[1]')
check(x1 < 100, "click it, then Left: it moves left (%s)" % x1)
L.execute('SHIFT = true; PM.scripts.OnKeyDown(PM, "UP"); SHIFT = false')
check(E('AetherFramesDB.pos.player[2]') > 300 + 9 * (100 - x1), "Shift + Up: 10 times as far")
check(E('PM.goldEdge.shown') is True, "the chosen frame has a gold edge")
L.execute('SlashCmdList.AETHERFRAMES("lock")')
check(not E('PM.goldEdge.shown'), "lock: the gold edge goes")
sys.exit(bad)
