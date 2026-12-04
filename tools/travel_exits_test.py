# Zone exits in directions (AetherLedger 1.16.0, Dec 4: "I'm running through
# the Wetlands to the Badlands. I don't know where the exit is"). A walk that
# leaves its zone goes zone by zone through AetherLedger_Exits; one step per
# zone; crossing into the next zone ticks it; the waypoint follows the step.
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
GetTime=function() return 0 end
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
C_Map={GetMapInfo=function(m) return {name=NAMES[m] or ("Zone"..m), mapType=3, parentMapID=PARENT[m] or 1414} end,
  GetBestMapForUnit=function() return PLAYER.map end,
  GetPlayerMapPosition=function(m) return CreateVector2D(PLAYER.x,PLAYER.y) end,
  GetWorldPosFromMapPos=function(m,v) local w=WORLD[m]; if not w then return nil end
     return w[1], {x=w[2]-v.y*w[4], y=w[3]-v.x*w[4]} end,
  GetMapChildrenInfo=function() return {} end}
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
W = 'AetherLedgerTravel'
def steps():
    n = L.eval('AetherLedgerTravel and #(AetherLedger_Travel_Trip and AetherLedger_Travel_Trip() or {})') or 0
    return n
L.execute('''function STEPS() local t = AetherLedger_Travel_Debug and AetherLedger_Travel_Debug() end''')
# expose the trip through Render: the window rows hold the step texts
L.execute('''function TEXTS() local o = {} for i, r in ipairs(AetherLedgerTravel.rows or {}) do if r.text.shown then o[#o+1] = r.text.text end end return o end''')

# 1) from A to C: through B, then into C
L.execute('AetherLedger_Travel.Start({ name = "Gus", map = 103, x = 0.5, y = 0.5 })')
t = list(L.eval('TEXTS()').values())
expect("A -> C: one step per zone, then the walk", len(t), 3)
expect("...step 1: which way, which zone, the exit's spot", t[0] if t else None, "Zone A: head east to Zone B (99, 20)")
expect("...step 2", t[1] if len(t) > 1 else None, "Zone B: head southeast to Zone C (50, 99)")
expect("...step 3: the walk to Gus", (t[2] if len(t) > 2 else "").startswith("Walk to Gus in Zone C"), True)
expect("waypoint on exit 1 (Zone A 99, 20)", (L.eval('AetherLedger_Travel_StepWaypoint().map'), round(L.eval('AetherLedger_Travel_StepWaypoint().x'), 2), L.eval('AetherLedger_Travel_StepWaypoint().note')), (101, 0.99, "Exit to Zone B"))
# 2) cross into B: step 1 ticks, the waypoint moves to exit 2
L.execute('PLAYER.map = 102; PLAYER.x = 0.05; PLAYER.y = 0.20; AetherLedger_Travel.Update()')
expect("in Zone B: the waypoint moves to exit 2 (Zone B 50, 99)", (L.eval('AetherLedger_Travel_StepWaypoint().map'), round(L.eval('AetherLedger_Travel_StepWaypoint().y'), 2)), (102, 0.99))
expect("...the old one is gone (one step waypoint at a time)", L.eval('#WPS'), 1)
# 3) into C: the last walk, no step waypoint (the destination has its own)
L.execute('PLAYER.map = 103; PLAYER.x = 0.5; PLAYER.y = 0.05; AetherLedger_Travel.Update()')
expect("in Zone C: no step waypoint on the last walk", L.eval('AetherLedger_Travel_StepWaypoint()'), None)
expect("...and none left on the map", L.eval('#WPS'), 0)
# 4) overshoot: from A straight into C ticks both exits
L.execute('PLAYER.map = 101; PLAYER.x = 0.10; PLAYER.y = 0.50; AetherLedger_Travel.Start({ name = "Gus", map = 103, x = 0.5, y = 0.5 })')
L.execute('PLAYER.map = 103; PLAYER.x = 0.5; PLAYER.y = 0.1; AetherLedger_Travel.Update()')
expect("A then straight into C: both exits ticked", L.eval('AetherLedger_Travel_StepWaypoint()'), None)
# 5) open border C | D
L.execute('PLAYER.map = 102; PLAYER.x = 0.5; PLAYER.y = 0.5; AetherLedger_Travel.Start({ name = "Dee", map = 104, x = 0.5, y = 0.5 })')
t = list(L.eval('TEXTS()').values())
expect("B -> D: exit into C, then an open border", t[:2], ["Zone B: head south to Zone C (50, 99)", "Zone C: head southwest into Zone D"])
L.execute('PLAYER.map = 103; PLAYER.x = 0.5; PLAYER.y = 0.1; AetherLedger_Travel.Update()')
expect("...open border step: no waypoint of its own", L.eval('AetherLedger_Travel_StepWaypoint()'), None)
L.execute('PLAYER.map = 104; AetherLedger_Travel.Update()')
expect("...crossing into D ticks it (the last walk)", L.eval('AetherLedger_Travel_StepWaypoint()'), None)
# 6) a town inside A counts as A
L.execute('PLAYER.map = 110; PLAYER.x = 0.10; PLAYER.y = 0.50; AetherLedger_Travel.Start({ name = "Gus", map = 103, x = 0.5, y = 0.5 })')
t = list(L.eval('TEXTS()').values())
expect("from a town in Zone A: the same exits", t[:1], ["Zone A: head east to Zone B (99, 20)"])
# 7) no chain of crossings (an island): just the walk, as before
L.execute('PLAYER.map = 101; AetherLedger_Travel.Start({ name = "Isa", map = 105, x = 0.5, y = 0.5 })')
t = list(L.eval('TEXTS()').values())
expect("no crossings to it: one walk, as before", len(t), 1)
# 8) a flight master to walk to gets the waypoint too
L.execute('FMS = { {name="Ann", map=101, x=0.12, y=0.50}, {name="Bea", map=103, x=0.5, y=0.45} }')
L.execute('PLAYER.map = 101; PLAYER.x = 0.10; PLAYER.y = 0.50; AetherLedger_Travel.Start({ name = "Gus", map = 103, x = 0.5, y = 0.5 })')
expect("walk to the flight master: waypoint on him", L.eval('AetherLedger_Travel_StepWaypoint() and AetherLedger_Travel_StepWaypoint().note'), "Flight master: Ann")
# 9) a waypoint already there isn't ours to remove
L.execute('AetherLedger_Travel.Stop(); WPS = { {map=101, x=0.12, y=0.50, note="mine"} }; AetherLedger_Travel.Start({ name = "Gus", map = 103, x = 0.5, y = 0.5 })')
expect("your own waypoint on that spot: reused, not owned", L.eval('AetherLedger_Travel_StepWaypoint()'), None)
L.execute('AetherLedger_Travel.Close()')
expect("...closing the directions leaves it", (L.eval('#WPS'), L.eval('WPS[1].note')), (1, "mine"))
L.execute('FMS = {}; WPS = {}; PLAYER.map = 101; AetherLedger_Travel.Start({ name = "Gus", map = 103, x = 0.5, y = 0.5 }); AetherLedger_Travel.Close()')
expect("closing the directions takes the step waypoint off", L.eval('#WPS'), 0)
# 10) the shipped data
L.execute('AetherLedger_Exits = nil')
L.execute(open('/home/claude/brand/AetherLedger/AetherLedger_Exits.lua').read())
pairs_ = set()
for i in range(1, L.eval('#AetherLedger_Exits') + 1):
    pairs_.add(frozenset((L.eval('AetherLedger_Exits[%d][1]' % i), L.eval('AetherLedger_Exits[%d][4]' % i))))
expect("data: Wetlands <-> Loch Modan (Dun Algaz)", frozenset((1437, 1432)) in pairs_, True)
expect("data: Loch Modan <-> Badlands", frozenset((1432, 1418)) in pairs_, True)
expect("data: no Loch Modan <-> Searing Gorge (a locked gate)", frozenset((1432, 1427)) in pairs_, False)
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
