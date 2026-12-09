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
PLAYER_GUID = "Player-1-0ABC"
UnitGUID = function(u) if u == "player" then return PLAYER_GUID end return NPC_GUID end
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
# three Horde flight masters on map 100 (2000 yd square), one on another continent (map 200)
L.execute("""AetherPathfinder_Seed = { [100] = {
 {11,"Here Guy","Flight Master",8,2,0.5,0.5},
 {12,"Near Town","Flight Master",8,2,0.2,0.2},
 {13,"Far Town","Flight Master",8,2,0.8,0.8},
}, [200] = { {14,"Other Continent","Flight Master",8,2,0.5,0.5} } }""")
L.execute(open(d+'AetherPathfinder_Arrange.lua').read())   # 1.18: the move-aside arithmetic (toc loads it first)
L.execute(open(d+'AetherPathfinder.lua').read(), 'AetherPathfinder')
L.execute("""for _,f in ipairs(frames) do if f.events.ADDON_LOADED and f.scripts.OnEvent then f.scripts.OnEvent(f,"ADDON_LOADED","AetherPathfinder"); f.scripts.OnEvent(f,"PLAYER_LOGIN") end end
function openTaxi() for _,f in ipairs(frames) do if f.events.TAXIMAP_OPENED and f.scripts.OnEvent then f.scripts.OnEvent(f,"TAXIMAP_OPENED") end end end
function known() local o = {} for _, fm in ipairs(AetherPathfinder_API.FlightMasters()) do if fm.known then o[#o+1] = fm.name end end table.sort(o) return table.concat(o, ",") end""")
ok = True
def expect(label, got, want):
    global ok
    good = got == want; ok = ok and good
    print(("ok   " if good else "FAIL ") + label + ("" if good else "  got %r want %r" % (got, want)))
# 1) flight map lists Here (current), Near (reachable), Far (unreachable = not discovered)
L.execute("""TAXI[100] = { {position={x=0.5,y=0.5}, state=0}, {position={x=0.2,y=0.2}, state=1}, {position={x=0.8,y=0.8}, state=2} }; openTaxi()""")
expect("greyed-out (unreachable) flight point is not known", L.eval('known()'), "Here Guy,Near Town")
# 2) an older version wrongly marked Far Town and a point on another continent
L.execute("""local who = PLAYER_GUID; AetherPathfinderDB.knownFlights[who][13] = true; AetherPathfinderDB.knownFlights[who][14] = true; openTaxi()""")
expect("next flight map clears the wrong one on this continent, keeps the other continent", L.eval('known()'), "Here Guy,Near Town,Other Continent")
# 3) a read that matches nothing never wipes the list
L.execute("""TAXI[100] = {}; openTaxi()""")
expect("empty flight map read keeps the list", L.eval('known()'), "Here Guy,Near Town,Other Continent")
# 4) the flight master you're standing at stays known even if the map read misses it
L.execute("""TAXI[100] = { {position={x=0.2,y=0.2}, state=1} }; openTaxi()""")
expect("the one you're talking to stays known", L.eval('known()'), "Here Guy,Near Town,Other Continent")
# 5) Dec 4: one character under two old name keys (the realm name changed):
# merged into the GUID list; only flight points both lists have count
L.execute("""PLAYER_GUID = "Player-1-0DEF"
AetherPathfinderDB.knownFlights["Tester-Realm 7"] = { [11] = true, [12] = true, [14] = true }
AetherPathfinderDB.knownFlights["Tester-"] = { [11] = true, [12] = true }
AetherPathfinderDB.knownFlights["Tester-?"] = {}      -- an empty list doesn't wipe the merge
AetherPathfinderDB.knownFlights["Other-Realm 7"] = { [13] = true }""")
expect("two old lists merged: only what both have (the wrong Other Continent mark stays out)", L.eval('known()'), "Here Guy,Near Town")
expect("...the old name lists are gone, another character's stays",
       (L.eval('AetherPathfinderDB.knownFlights["Tester-Realm 7"] or AetherPathfinderDB.knownFlights["Tester-?"]'), L.eval('AetherPathfinderDB.knownFlights["Tester-"]'),
        L.eval('AetherPathfinderDB.knownFlights["Other-Realm 7"][13]')), (None, None, True))
L.execute('GetRealmName = function() return "" end')
expect("the realm name changes: same list (by GUID)", L.eval('known()'), "Here Guy,Near Town")
L.execute('PLAYER_GUID = nil')
expect("no GUID yet (early in loading): nothing new saved, the GUID list kept",
       (L.eval('AetherPathfinderDB.knownFlights["Tester-"]'), L.eval('AetherPathfinderDB.knownFlights["Player-1-0DEF"][11]')), (None, True))
print("ALL OK" if ok else "FAILED"); sys.exit(0 if ok else 1)
