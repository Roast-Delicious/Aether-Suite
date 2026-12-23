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
UnitFactionGroup = function(u) if u == "npc" or u == "mouseover" then return NPC_FACTION end return "Alliance" end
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
GetTaxiMapID = function() return 100 end
UnitName = function(u) if u == 'npc' then return 'Here Guy' end return 'Tester' end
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
L.execute("""AetherPathfinder_Seed = { [100] = {
 {21,"Krak","Armorer",16388,2,0.36,0.31},
 {22,"Ally Smith","Armorer",16388,1,0.40,0.40},
}}""")
L.execute("SEED = AetherPathfinder_Seed"); L.execute(open(d+'AetherPathfinder_Data.lua').read()); L.execute("AetherPathfinder_Seed = SEED")
# Elu, learned by Jay without a faction, and an apprentice with a second job
L.execute("""AetherPathfinderDB = { npcs = { [100] = { [10377] = {id=10377, name="Elu", sub="Wind Rider Apprentice", cats={flight=true}, x=0.45, y=0.49},
  [31] = {id=31, name="Two Jobs", sub="Wind Rider Apprentice", cats={flight=true, vendor=true}, x=0.1, y=0.1},
  [32] = {id=32, name="Real One", sub="Wind Rider Master", cats={flight=true}, x=0.2, y=0.2} } } }""")
L.execute(open(d+'AetherPathfinder_Arrange.lua').read())   # 1.18: the move-aside arithmetic (toc loads it first)
L.execute(open(d+'AetherPathfinder.lua').read(), 'AetherPathfinder')
L.execute("""for _,f in ipairs(frames) do if f.events.ADDON_LOADED and f.scripts.OnEvent then f.scripts.OnEvent(f,"ADDON_LOADED","AetherPathfinder"); f.scripts.OnEvent(f,"PLAYER_LOGIN") end end
function names() local o = {} AetherPathfinder_API.ForEachOnMap(100, function(n) o[#o+1] = n.name end) table.sort(o) return table.concat(o, ",") end""")
ok = True
def expect(label, got, want):
    global ok
    good = got == want; ok = ok and good
    print(("ok   " if good else "FAIL ") + label + ("" if good else "  got %r want %r" % (got, want)))
expect("Elu (an apprentice) is dropped from the saved list", L.eval('AetherPathfinderDB.npcs[100][10377] == nil'), True)
expect("...one with another job keeps that", L.eval('(function() local c = AetherPathfinderDB.npcs[100][31].cats return c.flight == nil and c.vendor == true end)()'), True)
expect("...a real flight master stays", L.eval('AetherPathfinderDB.npcs[100][32].cats.flight'), True)
L.execute("""UnitName = function(u) if u == "npc" then return "Elu" end return "Tester" end
C_TooltipInfo = { GetUnit = function() return { lines = { {leftText="Elu"}, {leftText=SUB} } } end }; NPC_GUID = "Creature-0-0-0-0-10377-0000000000"
function talk(sub) SUB = sub for _,f in ipairs(frames) do if f.events.GOSSIP_SHOW and f.scripts.OnEvent then f.scripts.OnEvent(f,"GOSSIP_SHOW") end end return AetherPathfinderDB.npcs[100][10377] ~= nil end""")
expect("talking to him doesn't bring him back", L.eval('talk("Wind Rider Apprentice")'), False)
expect("...while a Wind Rider Master is learned", L.eval('talk("Wind Rider Master")'), True)
L.execute("C_TooltipInfo = nil")
expect("sides: 405 more NPCs, Elu is Horde", L.eval('(function() local n = 0 for _ in pairs(AetherPathfinder_Sides) do n = n + 1 end return n .. ":" .. AetherPathfinder_Sides[10377] end)()'), "405:2")
L.execute("""AetherPathfinderDB.npcs[100] = { [%d] = {id=%d, name="Old Horde", cats={vendor=true}, x=0.3, y=0.3}, [%d] = {id=%d, name="Old Ally", cats={vendor=true}, x=0.3, y=0.4} } AetherPathfinder_API.Refresh()""" % (1408, 1408, 264, 264))
expect("saved without a faction: the Horde one hidden, the Alliance one shown", L.eval('names()'), "Ally Smith,Old Ally")
# Jay (Horde) learned Krak and a Horde NPC with no built-in copy, before factions were saved
L.execute("""AetherPathfinderDB.npcs[100] = { [21] = {id=21, name="Krak", cats={vendor=true}, x=0.364, y=0.309, exact=true},
  [23] = {id=23, name="Old Unknown", cats={vendor=true}, x=0.5, y=0.5},
  [24] = {id=24, name="Horde Learned", cats={vendor=true}, x=0.6, y=0.6, faction=2},
  [25] = {id=25, name="Neutral Learned", cats={vendor=true}, x=0.7, y=0.7, faction=3} }
AetherPathfinder_API.Refresh()""")
expect("Alliance: learned Horde NPCs hidden (Krak by built-in faction)", L.eval('names()'), "Ally Smith,Neutral Learned,Old Unknown")
L.execute("AetherPathfinderDB.otherFaction = true")
expect("'Show the other faction' still shows them", L.eval('names()'), "Ally Smith,Horde Learned,Krak,Neutral Learned,Old Unknown")
L.execute("AetherPathfinderDB.otherFaction = false")
# talking to an NPC saves its faction
L.execute("""NPC_FACTION = "Horde"; UnitName = function(u) if u == "npc" then return "New Horde Guy" end return "Tester" end
NPC_GUID = "Creature-0-0-0-0-26-0000000000"
for _,f in ipairs(frames) do if f.events.PET_STABLE_SHOW and f.scripts.OnEvent then f.scripts.OnEvent(f,"PET_STABLE_SHOW") end end""")
expect("an NPC you talk to keeps its faction", L.eval('(AetherPathfinderDB.npcs[100][26] or {}).faction'), 2)
expect("...and is hidden on the other faction's map", L.eval('names()'), "Ally Smith,Neutral Learned,Old Unknown")
print("ALL OK" if ok else "FAILED"); sys.exit(0 if ok else 1)
