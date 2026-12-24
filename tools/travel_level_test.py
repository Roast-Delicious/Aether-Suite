# Your level counts when directions pick a way (user, Dec 24 08:42-08:47:
# Deadwind Pass "is a lvl 50-60 area" ... "ledger should consider character
# level when giving directions"). A zone starting 5 or more levels above you
# is gone round when there's another way; with none, the step warns you.
import lupa.lua51 as l, sys
L = l.LuaRuntime(unpack_returned_tuples=True)
L.execute(r'''
OUT={}; print=function(m) OUT[#OUT+1]=tostring(m) end
local function Obj() return setmetatable({shown=false}, {__index=function(t,k)
  if k=="Show" then return function(s) s.shown=true end end
  if k=="Hide" then return function(s) s.shown=false end end
  if k=="IsShown" then return function(s) return s.shown end end
  if k=="SetText" then return function(s,x) s.text=x end end
  if k=="GetText" then return function(s) return s.text end end
  if k=="GetStringHeight" or k=="GetStringWidth" or k=="GetWidth" or k=="GetHeight" then return function() return 14 end end
  if k=="CreateFontString" or k=="CreateTexture" then return function() return Obj() end end
  if type(k)=="string" and k:match("^%u") then return function() end end
  return nil end}) end
CreateFrame=function(_, name) local o=Obj(); if name then _G[name]=o end; o.RegisterEvent=function() end; o.SetScript=function(s,n,fn) s[n]=fn end; return o end
UIParent=Obj(); UISpecialFrames={}; tinsert=table.insert
C_Timer={After=function(t,fn) end, NewTicker=function() return {} end}
GetTime=function() return NOW or 0 end
UnitFactionGroup=function() return "Horde" end
UnitLevel=function() return 30 end
UnitOnTaxi=function() return false end
-- fake continent: A | B on top, D | C below; 4000 yards each
-- WORLD[map] = { continent, north edge, west edge, size }; world x = north, y = west
WORLD={[101]={1,0,0,4000},[102]={1,0,-4000,4000},[103]={1,-4000,-4000,4000},[104]={1,-4000,0,4000},
       [105]={1,-20000,0,4000},[110]={1,0,0,4000}}
NAMES={[101]="Zone A",[102]="Zone B",[103]="Zone C",[104]="Zone D",[105]="Island",[110]="Town in A"}
PARENT={[110]=101}
CreateVector2D=function(x,y) return {x=x,y=y,GetXY=function(s) return s.x,s.y end} end
PLAYER={map=101,x=0.10,y=0.50}
C_Map={GetMapInfo=function(m) return {name=NAMES[m] or ("Zone"..m), mapType=(m==110) and 5 or 3, parentMapID=PARENT[m] or 1414} end,
  GetBestMapForUnit=function() return PLAYER.map end,
  GetPlayerMapPosition=function(m) return CreateVector2D(PLAYER.x,PLAYER.y) end,
  GetWorldPosFromMapPos=function(m,v) local w=WORLD[m]; if not w then return nil end
     return w[1], {x=w[2]-v.y*w[4], y=w[3]-v.x*w[4]} end,
  GetMapChildrenInfo=function() return CHILDREN or {} end}
CHILDREN = { { name = "Zone B", mapID = 102 } }   -- the game's zone names (read once, on the first directions)
FMS={}
AetherPathfinder_API={FlightMasters=function() local t={} for i,f in ipairs(FMS) do t[i]={name=f.name,map=f.map,x=f.x,y=f.y,known=true} end return t end}
AetherLedger_Exits = {
  { 101, 99, 20, 102, 1, 20 },      -- A -> B, east side of A, near the top
  { 102, 50, 99, 103, 50, 1 },      -- B -> C, bottom of B
  { 103, 0, 0, 104, 0, 0 },         -- C | D: an open border
}
WPS={}
AetherCoords_API={
  AddWaypoint=function(m,x,y,note,npc)
    for _,w in ipairs(WPS) do if w.map==m and math.abs(w.x-x)<0.002 and math.abs(w.y-y)<0.002 then return w, false end end
    local w={map=m,x=x,y=y,note=note}; WPS[#WPS+1]=w; return w, true end,
  RemoveWaypoint=function(wp) for i,w in ipairs(WPS) do if w==wp then table.remove(WPS,i) return end end end}
''')
L.execute(open('/home/claude/brand/AetherLedger/AetherLedger_Travel.lua').read())
ok = True
def expect(name, got, want):
    global ok; good = got == want; ok &= good
    print(("ok   " if good else "FAIL ") + name + ("" if good else "   got %r, want %r" % (got, want)))

L.execute(r"""
-- A | B on top, D | C below. A -> C: through B (short) or D (long way round)
AetherLedger_Exits = { { 101, 99, 90, 102, 1, 90 }, { 102, 5, 99, 103, 5, 1 }, { 101, 2, 99, 104, 2, 1 }, { 104, 99, 50, 103, 1, 50 } }
AetherLedger_Travel_ForgetCrossings()
LEVELS = { [102] = { 50, 60 }, [104] = { 15, 25 }, [103] = { 36, 43 } }
AetherCoords_API.ZoneLevels = function(m) local r = LEVELS[m]; if r then return r[1], r[2] end end
LVL = 35; UnitLevel = function() return LVL end
function TEXTS() local o = {} for i, r in ipairs(AetherLedgerTravel.rows or {}) do if r.text.shown then o[#o+1] = r.text.text end end return table.concat(o, "\n") end
function GO(lvl, map, x, y) LVL = lvl; AetherLedger_Travel.Stop(); AetherLedger_Travel.Start({ name = "Gus", map = map or 103, x = x or 0.1, y = y or 0.1 }); return TEXTS() end
PLAYER = { map = 101, x = 0.9, y = 0.9 }
""")
E = L.eval
t = E('GO(60)'); expect("level 60: the short way, through B", "to Zone B" in t and "Zone D" not in t, True)
expect("...no warning", "mobs" in t, False)
t = E('GO(35)'); expect("level 35: round B (50-60), through D", "to Zone D" in t and "Zone B" not in t, True)
expect("...C starts at 36, close enough: no warning", "mobs" in t, False)
expect("level 46: B starts 4 above, fine", "to Zone B" in E('GO(46)'), True)
expect("level 45: 5 above, round it", "to Zone B" in E('GO(45)'), False)
expect("going TO B itself: straight there, with a warning", ("Zone D" in E('GO(35, 102, 0.5, 0.5)'), "to Zone B (99, 90), coming in at 1, 90 (mobs 50-60)" in E('TEXTS()')), (False, True))
L.execute('table.remove(AetherLedger_Exits, 4); AetherLedger_Travel_ForgetCrossings()')
t = E('GO(35)'); expect("no way round: through B, and the step says so", "to Zone B (99, 90), coming in at 1, 90 (mobs 50-60)" in t, True)
L.execute('AetherLedger_Exits[4] = { 104, 99, 50, 103, 1, 50 }; AetherLedger_Travel_ForgetCrossings()')
# landings: Ann beside you; Bob's in B's corner of A (short run through B), Dee in D (longer, safe)
L.execute('FMS = { { name="Ann", map=101, x=0.1, y=0.1 }, { name="Bob", map=101, x=0.98, y=0.88 }, { name="Dee", map=104, x=0.9, y=0.5 } }; PLAYER = { map = 101, x = 0.1, y = 0.12 }')
t = E('GO(60, 103, 0.02, 0.02)'); expect("level 60: land at Bob, the shortest run", "(Bob)" in t, True)
t = E('GO(35, 103, 0.02, 0.02)'); expect("level 35: land at Dee, not past B's mobs", "(Dee)" in t, True)
# times shown stay real: no half hour of risk in them
L.execute('FMS = {}; table.remove(AetherLedger_Exits, 4); AetherLedger_Travel_ForgetCrossings(); PLAYER = { map = 101, x = 0.9, y = 0.9 }; LVL = 35')
a = E('(AetherLedger_Travel.Trip(nil, { map = 103, x = 0.1, y = 0.1 }))'); L.execute('LVL = 39'); b = E('(AetherLedger_Travel.Trip(nil, { map = 103, x = 0.1, y = 0.1 }))'); L.execute('LEVELS[102] = nil'); c = E('(AetherLedger_Travel.Trip(nil, { map = 103, x = 0.1, y = 0.1 }))')
expect("the trip's time is the walk's, risky or not", (round(a), round(b)), (round(c), round(c)))
# no levels to go by: as before
L.execute('LEVELS[102] = { 50, 60 }; AetherLedger_Exits[4] = { 104, 99, 50, 103, 1, 50 }; AetherLedger_Travel_ForgetCrossings(); AetherCoords_API.ZoneLevels = nil')
expect("without Coords' levels: the short way", "to Zone B" in E('GO(35)'), True)
L.execute('AetherCoords_API.ZoneLevels = function(m) local r = LEVELS[m]; if r then return r[1], r[2] end end; UnitLevel = function() return nil end')
expect("level unreadable: the short way, no error", "to Zone B" in E('(function() AetherLedger_Travel.Stop(); AetherLedger_Travel.Start({ name = "Gus", map = 103, x = 0.1, y = 0.1 }); return TEXTS() end)()'), True)
sys.exit(0 if ok else 1)
