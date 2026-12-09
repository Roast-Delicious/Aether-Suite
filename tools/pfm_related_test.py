# AetherPathfinder (Nov 27): NPCs on Forever's new starter islands - more profession
# titles, Battlemaster, learning from ~28 yards, and village/zone map levels
# sharing their NPCs. Mock from pfm_test.
import lupa, sys, math
from lupa import LuaRuntime
L = LuaRuntime(unpack_returned_tuples=True)
L.execute(r'''
unpack = table.unpack; loadstring = load
wipe = function(t) for k in pairs(t) do t[k]=nil end return t end
issecretvalue = function() return false end
frames = {}
local Tex = {}
Tex.__index = function(t,k) return Tex[k] or (type(k)=="string" and k:match("^%u") and function() end or nil) end
function Tex.SetColorTexture(self,r,g,b,a) self.color={r,g,b,a} end
function Tex.AddMaskTexture(self,m) self.mask=m end
MISSING = {}
function Tex.SetTexture(self,p) if MISSING[p] then return false end self.path=p; return true end
function Tex.SetTexCoord(self,...) self.coords={...} end
function Tex.SetShown(self,v) self.shown=v end
local F = {}
F.__index = function(t,k) return F[k] or (type(k)=="string" and k:match("^%u") and function() end or nil) end
function NewFrame(kind, name, parent)
  local f = setmetatable({scripts={}, events={}, shown=true, w=0,h=0, level=1, parent=parent, kids={}}, F)
  if parent and parent.kids then table.insert(parent.kids, f) end
  frames[#frames+1]=f; if name then _G[name]=f end
  return f
end
function F.SetScript(s,k,fn) s.scripts[k]=fn end
function F.HookScript(s,k,fn) local o=s.scripts[k]; s.scripts[k]=function(...) if o then o(...) end fn(...) end end
function F.GetScript(s,k) return s.scripts[k] end
function F.RegisterEvent(s,e) s.events[e]=true end
function F.SetSize(s,w,h) s.w,s.h=w,h end
function F.GetWidth(s) return s.w end
function F.GetHeight(s) return s.h end
function F.Show(s) s.shown=true end
function F.Hide(s) s.shown=false end
function F.IsShown(s) return s.shown end
function F.IsVisible(s) return s.shown end
function F.SetAlpha(s,a) s.alpha=a end
function F.SetFrameLevel(s,l) s.level=l end
function F.GetFrameLevel(s) return s.level end
function F.GetChildren(s) return unpack(s.kids) end
function F.SetPoint(s,...) s.point={...} end
function F.ClearAllPoints(s) s.point=nil end
function F.CreateTexture(s) return setmetatable({},Tex) end
function F.CreateMaskTexture(s) return setmetatable({mask=true},Tex) end
CreateFrame = NewFrame
Minimap = NewFrame("Frame"); Minimap:SetSize(140,140); Minimap.zoom=0
function Minimap:GetZoom() return self.zoom end
IsIndoors = function() return false end
CVARS = { rotateMinimap = "0" }
GetCVar = function(k) return CVARS[k] end
FACING = 0
GetPlayerFacing = function() return FACING end
InCombatLockdown = function() return false end
UnitFactionGroup = function() return "Horde" end
UnitClass = function() return "Hunter","HUNTER" end
CLASS_ICON_TCOORDS = { HUNTER = {0,0.25,0.25,0.5} }
GameTooltip = NewFrame("GameTooltip")
C_Timer = { After = function() end }
-- one test map 100: 2000 x 2000 yards, world x = north, y = west
PLAYER = { map = 100, x = 0.5, y = 0.5 }
CreateVector2D = function(x,y) return { x=x, y=y, GetXY=function(v) return v.x, v.y end } end
C_Map = {
  GetBestMapForUnit = function() return PLAYER.map end,
  GetPlayerMapPosition = function(m) return CreateVector2D(PLAYER.x, PLAYER.y) end,
  GetWorldPosFromMapPos = function(m, v)
    if m ~= 100 then return 9, CreateVector2D(0,0) end
    return 1, CreateVector2D(1000 - v.y*2000, 1000 - v.x*2000)
  end,
}
SlashCmdList = {}
UnitName = function() return "Tester" end
GetRealmName = function() return "Forever" end
strsplit = function(sep, str) local o={} for p in string.gmatch(str,"([^"..sep.."]+)") do o[#o+1]=p end return table.unpack(o) end
UnitExists = function() return true end
UnitIsPlayer = function() return false end
NPC_GUID = nil
UnitGUID = function() return NPC_GUID end
TAXI = {}
C_TaxiMap = { GetAllTaxiNodes = function(m) return TAXI[m] or {} end }
function Tex.CreateAnimationGroup(tex)
  local g = {playing=false}
  function g:SetLooping(m) self.loop=m end
  function g:CreateAnimation() return setmetatable({}, {__index=function() return function() end end}) end
  function g:Play() self.playing=true end
  function g:Stop() self.playing=false end
  tex.group = g; return g
end
print = function(...) end
''')
d = '/home/claude/brand/AetherPathfinder/'
L.execute("AetherPathfinder_Seed = nil")
L.execute(open(d+'AetherPathfinder_Raw.lua').read())
L.execute(open(d+'AetherPathfinder_Build.lua').read())
# Replace seed with a controlled set on map 100
L.execute('''AetherPathfinder_Seed = { [100] = {
 {1,"North Guy","Stable Master",8192,2,0.5,0.45},    -- 100 yd north
 {2,"East Guy","Flight Master",8,2,0.55,0.5},        -- 100 yd east
 {3,"Far Guy","Stable Master",8192,2,0.9,0.5},       -- 800 yd east (off minimap)
 {4,"Alliance Guy","Stable Master",8192,1,0.5,0.52}, -- other faction
 {5,"Hunt Trainer","Hunter Trainer",16,2,0.5,0.55},
 {6,"Skin Trainer","Skinning Trainer",16,2,0.48,0.5},
 {7,"Pet Guy","Pet Trainer",16,2,0.52,0.52},
 {8,"Mail",nil,0,2,0.5,0.5},
}}''')
L.execute(open(d+'AetherPathfinder_Arrange.lua').read())   # 1.18: the move-aside arithmetic (toc loads it first)
L.execute(open(d+'AetherPathfinder.lua').read(), 'AetherPathfinder')
L.execute('for _,f in ipairs(frames) do if f.events.ADDON_LOADED and f.scripts.OnEvent then EV=f; f.scripts.OnEvent(f,"ADDON_LOADED","AetherPathfinder"); f.scripts.OnEvent(f,"PLAYER_LOGIN") end end')
# Map 100 = zone (2000 yd), map 101 = a village inside it covering x,y 0.4..0.6 (400 yd)
L.execute(r"""
C_Map.GetMapInfo = function(m)
  if m == 100 then return { mapID=100, mapType=3, parentMapID=1 } end
  if m == 101 then return { mapID=101, mapType=5, parentMapID=100 } end
  if m == 1 then return { mapID=1, mapType=2, parentMapID=0 } end
end
C_Map.GetMapChildrenInfo = function(m) if m == 100 then return { { mapID=101, mapType=5 } } end return {} end
local orig = C_Map.GetWorldPosFromMapPos
C_Map.GetWorldPosFromMapPos = function(m, v)
  if m == 101 then v = CreateVector2D(0.4 + v.x*0.2, 0.4 + v.y*0.2); m = 100 end
  return orig(m, v)
end
C_Map.GetMapPosFromWorldPos = function(inst, w, m)
  local x, y = (1000 - w.y)/2000, (1000 - w.x)/2000
  if m == 101 then x, y = (x-0.4)/0.2, (y-0.4)/0.2 end
  return m, CreateVector2D(x, y)
end
SUB = "Jewelcrafting Trainer"; NPCNAME="Gemma"
UnitName = function(u) if u=="player" then return "Tester" end return NPCNAME end
UnitCanAttack = function() return false end
DIST = { [2]=false, [4]=true }
CheckInteractDistance = function(u, i) return DIST[i] end
C_TooltipInfo = { GetUnit = function() return { lines = { {leftText=NPCNAME}, {leftText="<"..SUB..">"} } } end }
AetherPathfinder_Seed = {}
""")
ok = True
def check(c, m):
    global ok
    print(("ok   " if c else "FAIL ") + m); ok = ok and c
def hover(guid_id, sub, name):
    L.execute('NPC_GUID="Creature-0-1-2-3-%d-0000"; SUB=%r; NPCNAME=%r; EV.scripts.OnEvent(EV,"UPDATE_MOUSEOVER_UNIT")' % (guid_id, sub, name))
def on_map(m):
    L.execute('SEEN={}; AetherPathfinder_API.ForEachOnMap(%d, function(n) SEEN[#SEEN+1]=n end)' % m)
    out = {}
    for i in range(1, L.eval('#SEEN')+1):
        out.setdefault(L.eval('SEEN[%d].name' % i), []).append((L.eval('SEEN[%d].x' % i), L.eval('SEEN[%d].y' % i)))
    return out
L.execute('PLAYER = { map = 101, x = 0.5, y = 0.5 }')
hover(9001, "Jewelcrafting Trainer", "Gemma")
check(L.eval('AetherPathfinderDB.npcs[101][9001].cats.prof') is True and L.eval('AetherPathfinderDB.npcs[101][9001].rough') is True, "Jewelcrafting Trainer learned from ~28 yd, as a rough spot")
hover(9002, "Profession Trainer", "Pat")
check(L.eval('AetherPathfinderDB.npcs[101][9002].cats.prof') is True, "a plain 'Profession Trainer' counts")
hover(9003, "Inscription Trainer", "Ink")
check(L.eval('AetherPathfinderDB.npcs[101][9003].cats.prof') is True, "Inscription Trainer recognized")
hover(9004, "Battlemaster", "Bat")
check(L.eval('AetherPathfinderDB.npcs[101][9004].cats.battle') is True, "Battlemaster learned (new filter)")
L.execute('PLAYER.x = 0.6; DIST[2] = true'); hover(9001, "Jewelcrafting Trainer", "Gemma")
check(L.eval('AetherPathfinderDB.npcs[101][9001].x') == 0.6 and L.eval('AetherPathfinderDB.npcs[101][9001].rough') is None, "closer hover replaces the rough spot")
L.execute('PLAYER.x = 0.9; DIST[2] = false'); hover(9001, "Jewelcrafting Trainer", "Gemma")
check(L.eval('AetherPathfinderDB.npcs[101][9001].x') == 0.6, "a later rough hover doesn't move a close spot")
z = on_map(100)
gz = z.get('Gemma', [(None, None)])[0]
check(gz[0] is not None and abs(gz[0] - 0.52) < 1e-6 and abs(gz[1] - 0.5) < 1e-6, "village NPC shows on the zone map at the right spot: %r" % (gz,))
check(len(z.get('Gemma', [])) == 1, "each NPC once")
L.execute('PLAYER = { map = 100, x = 0.45, y = 0.45 }; DIST[2] = true')
hover(9005, "Leatherworking Trainer", "Lea")
v = on_map(101)
lv = v.get('Lea', [(None, None)])[0]
check(lv[0] is not None and abs(lv[0] - 0.25) < 1e-6, "zone NPC shows on the village map: %r" % (lv,))
L.execute('PLAYER = { map = 100, x = 0.95, y = 0.95 }')
hover(9006, "Skinning Trainer", "Far")
check('Far' not in on_map(101), "zone NPCs outside the village stay off the village map")
print("ALL OK" if ok else "SOME FAILED")
raise SystemExit(0 if ok else 1)
