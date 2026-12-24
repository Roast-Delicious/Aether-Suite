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
W = 'AetherLedgerTravel'
def steps():
    n = L.eval('AetherLedgerTravel and #(AetherLedger_Travel_Trip and AetherLedger_Travel_Trip() or {})') or 0
    return n
L.execute('''function STEPS() local t = AetherLedger_Travel_Debug and AetherLedger_Travel_Debug() end''')
# expose the trip through Render: the window rows hold the step texts
# (without where you come in, ledger_gates_test checks that)
L.execute('''function TEXTS() local o = {} for i, r in ipairs(AetherLedgerTravel.rows or {}) do if r.text.shown then o[#o+1] = (r.text.text:gsub(", coming in at %d+, %d+", "")) end end return o end''')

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
# directions TO the step's waypoint (user Dec 16 07:43: the clicked "Exit to"
# star vanished): it stays, as the destination's waypoint, and isn't Ledger's
L.execute("""AetherLedger_Travel.Stop(); WPS = {}
PLAYER.map = 101; PLAYER.x = 0.10; PLAYER.y = 0.50
AetherLedger_Travel.Start({ name = "Gus", map = 103, x = 0.5, y = 0.5 })
local w = AetherLedger_Travel_StepWaypoint()
AetherLedger_Travel.Start({ name = w.note, map = w.map, x = w.x, y = w.y })""")
expect("star click on the exit: its waypoint stays", (L.eval('#WPS'), L.eval('WPS[1] and WPS[1].note')), (1, "Exit to Zone B"))
expect("...it isn't a step waypoint any more", L.eval('AetherLedger_Travel_StepWaypoint()'), None)
L.execute('AetherLedger_Travel.Stop()')
expect("...and closing the directions leaves it", L.eval('#WPS'), 1)
L.execute('WPS = {}')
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
# 11) one side given: the same spot on both sides; the other way, no numbers in the text (the waypoint has them)
L.execute('AetherLedger_Travel.Stop(); FMS = {}; WPS = {}; AetherLedger_Exits = { { 101, 50, 99, 104 } }; AetherLedger_Travel_ForgetCrossings()')
L.execute('PLAYER.map = 101; PLAYER.x = 0.5; PLAYER.y = 0.5; AetherLedger_Travel.Start({ name = "Dee", map = 104, x = 0.5, y = 0.5 })')
t = list(L.eval('TEXTS()').values())
expect("one-sided crossing: A -> D at A's spot", t[:1], ["Zone A: head south to Zone D (50, 99)"])
L.execute('PLAYER.map = 104; PLAYER.x = 0.5; PLAYER.y = 0.5; AetherLedger_Travel.Start({ name = "Gus", map = 101, x = 0.5, y = 0.2 })')
t = list(L.eval('TEXTS()').values())
expect("...D -> A: the way, no numbers from the other map", t[:1], ["Zone D: head north to Zone A"])
expect("...its waypoint on Zone A's map at 50, 99", (L.eval('AetherLedger_Travel_StepWaypoint().map'), round(L.eval('AetherLedger_Travel_StepWaypoint().y'), 2)), (101, 0.99))
# 12) a new Forever zone by name
L.execute('AetherLedger_Travel.Stop(); AetherLedger_Exits = { { "Zone B", 1, 20, 101, 99, 20 } }; AetherLedger_Travel_ForgetCrossings()')
L.execute('PLAYER.map = 101; PLAYER.x = 0.5; PLAYER.y = 0.5; AetherLedger_Travel.Start({ name = "Bo", map = 102, x = 0.5, y = 0.5 })')
t = list(L.eval('TEXTS()').values())
expect("a zone given by name is found in the game", t[:1], ["Zone A: head northeast to Zone B (99, 20)"])
# 13) crossings you walk are recorded on both maps
L.execute('AetherLedger_Travel.Stop(); AetherLedgerDB = {}; AetherLedger_Exits = { { 101, 99, 20, 102, 1, 20 } }; AetherLedger_Travel_ForgetCrossings()')
L.execute('PLAYER.map = 101; PLAYER.x = 0.998; PLAYER.y = 0.5; AetherLedger_Travel_RecordTick(); PLAYER.map = 102; PLAYER.x = 0.002; AetherLedger_Travel_RecordTick()')
expect("walked from A into B: recorded, on A's map and on B's", (L.eval('#AetherLedgerDB.crossings'), L.eval('AetherLedgerDB.crossings[1][1]'), round(L.eval('AetherLedgerDB.crossings[1][2]'), 1), L.eval('AetherLedgerDB.crossings[1][4]'), round(L.eval('AetherLedgerDB.crossings[1][5]'), 1)), (1, 101, 99.8, 102, 0.2))
L.execute('NOW = 200; AetherLedger_Travel_RecordTick(); PLAYER.map = 101; PLAYER.x = 0.998; PLAYER.y = 0.505; AetherLedger_Travel_RecordTick()')   # later (not straight back)
expect("walked back nearby: the same one, seen twice (averaged)", (L.eval('#AetherLedgerDB.crossings'), L.eval('AetherLedgerDB.crossings[1][7]'), round(L.eval('AetherLedgerDB.crossings[1][3]'), 1)), (1, 2, round(50.25, 1)))
L.execute('PLAYER.map = 102; PLAYER.x = 0.5; PLAYER.y = 0.5; AetherLedger_Travel_RecordTick(); PLAYER.map = 101; PLAYER.x = 0.5; AetherLedger_Travel_RecordTick()')
expect("a jump (flight, portal): not a crossing", L.eval('#AetherLedgerDB.crossings'), 1)
L.execute('UnitOnTaxi = function() return true end; PLAYER.map = 101; PLAYER.x = 0.998; PLAYER.y = 0.9; AetherLedger_Travel_RecordTick(); PLAYER.map = 102; PLAYER.x = 0.002; AetherLedger_Travel_RecordTick(); UnitOnTaxi = function() return false end')
expect("on a flight: nothing recorded", L.eval('#AetherLedgerDB.crossings'), 1)
L.execute('PLAYER.map = 110; PLAYER.x = 0.5; PLAYER.y = 0.5; AetherLedger_Travel_RecordTick(); PLAYER.map = 101; AetherLedger_Travel_RecordTick()')
expect("a town inside the zone isn't a zone crossing", L.eval('#AetherLedgerDB.crossings'), 1)
# 14) the directions use it: a walked crossing far from the built-in one is another way; close to it, it replaces it
L.execute('PLAYER.map = 101; PLAYER.x = 0.9; PLAYER.y = 0.5; AetherLedger_Travel.Start({ name = "Bo", map = 102, x = 0.5, y = 0.5 })')
t = list(L.eval('TEXTS()').values())
expect("your crossing (A 100, 50) is the closer way: used", t[:1], ["Zone A: head east to Zone B (100, 50)"])
L.execute('AetherLedgerDB.crossings = { { 101, 99.6, 21, 102, 0.4, 21, 3 } }; AetherLedger_Travel_ForgetCrossings()')
L.execute('PLAYER.x = 0.9; PLAYER.y = 0.2; AetherLedger_Travel.Start({ name = "Bo", map = 102, x = 0.5, y = 0.2 })')
t = list(L.eval('TEXTS()').values())
expect("walked near the built-in crossing: yours replaces it", t[:1], ["Zone A: head east to Zone B (100, 21)"])
L.execute('AetherLedger_Travel.Stop(); AetherLedger_Travel.ForgetCrossings()')
expect("forget: your crossings are gone", L.eval('AetherLedgerDB.crossings'), None)
# 10) the shipped data
L.execute('AetherLedger_Exits = nil')
L.execute(open('/home/claude/brand/AetherLedger/AetherLedger_Exits.lua').read())
pairs_ = set()
for i in range(1, L.eval('#AetherLedger_Exits') + 1):
    pairs_.add(frozenset((L.eval('AetherLedger_Exits[%d][1]' % i), L.eval('AetherLedger_Exits[%d][4]' % i))))
expect("data: Wetlands <-> Loch Modan (Dun Algaz)", frozenset((1437, 1432)) in pairs_, True)
expect("data: Loch Modan <-> Badlands", frozenset((1432, 1418)) in pairs_, True)
expect("data: no Loch Modan <-> Searing Gorge (a locked gate)", frozenset((1432, 1427)) in pairs_, False)
expect("data: The Great Lift (Barrens <-> Thousand Needles)", frozenset((1413, 1441)) in pairs_, True)
dt = [(L.eval('AetherLedger_Exits[%d][2]' % i), L.eval('AetherLedger_Exits[%d][3]' % i)) for i in range(1, L.eval('#AetherLedger_Exits') + 1) if frozenset((L.eval('AetherLedger_Exits[%d][1]' % i), L.eval('AetherLedger_Exits[%d][4]' % i))) == frozenset((1445, 1441))]
expect("data: Dustwallow <-> Thousand Needles only by Scalding Ridge (66.8, 68.5; not 42.4, 77.6)", dt, [(66.8, 68.5)])
sr = [L.eval('AetherLedger_Exits[%d].mobs' % i) for i in range(1, L.eval('#AetherLedger_Exits') + 1) if L.eval('AetherLedger_Exits[%d][1]' % i) == 1445 and L.eval('AetherLedger_Exits[%d][4]' % i) == 1441]
expect("data: Scalding Ridge mobs 40+", sr, [40])
expect("data: Dustwallow -> Barrens, for the way round by the Great Lift", frozenset((1445, 1413)) in pairs_, True)
expect("data: Mount Hyjal, by name", frozenset((1452, "Mount Hyjal")) in pairs_, True)
expect("data: no Hillsbrad <-> Western Plaguelands (it's through Alterac)", frozenset((1424, 1422)) in pairs_, False)
hb = [L.eval('AetherLedger_Exits[%d][2]' % i) for i in range(1, L.eval('#AetherLedger_Exits') + 1) if L.eval('AetherLedger_Exits[%d][1]' % i) == 1424 and L.eval('AetherLedger_Exits[%d][4]' % i) == 1417]
expect("data: Hillsbrad -> Arathi at the user's 82.6 (not 69.3)", hb, [82.6])
# 11) Theramore to Splithoof Hold with the shipped exits (user Dec 14 11:48: Ledger
# said "Dustwallow Marsh: head southwest to Thousand Needles (42, 78)", a crossing
# that isn't there; 11:54: Forever's Scalding Ridge trail is). World positions
# fitted from quest givers (ForeverDB spawns).
FIT = {}
L.execute("""
FIT = { [1445] = { -34.99881671294323, -2033.187285311953, -52.473639513149486, -976.3918337057071 }, [1441] = { -29.32756000357381, -3967.19954744156, -43.99439728869917, -433.98423725771477 }, [1413] = { -67.56432284545959, 1612.5464793840345, -101.28434646619853, 2620.588004336908 } }
NAMES[1445] = "Dustwallow Marsh"; NAMES[1413] = "The Barrens"; NAMES[1441] = "Thousand Needles"
CHILDREN = { { name = "Dustwallow Marsh", mapID = 1445 }, { name = "The Barrens", mapID = 1413 }, { name = "Thousand Needles", mapID = 1441 } }
local old = C_Map.GetWorldPosFromMapPos
C_Map.GetWorldPosFromMapPos = function(m, v)
  local f = FIT[m]; if not f then return old(m, v) end
  return 1, { x = f[1] * v.y * 100 + f[2], y = f[3] * v.x * 100 + f[4] } end
FMS = {}; WPS = {}
PLAYER = { map = 1445, x = 0.66, y = 0.45 }
AetherLedger_Travel.Stop()
AetherLedger_Travel.Start({ name = "Quest: Tome of the Cabal", map = 1441, x = 0.434, y = 0.327 })
""")
t = list(L.eval('TEXTS()').values())
print("   level 30:", t)
# 12:06 "bit of a death run. all nearby mobs are lvl 40+": below 40, the way round
expect("level 30: not over Scalding Ridge", any("(67, 68)" in s for s in t), False)
expect("level 30: through the Barrens", any("to The Barrens" in s for s in t), True)
expect("level 30: then the walk in Thousand Needles", any(s.startswith("Walk to Quest: Tome of the Cabal in Thousand Needles") for s in t), True)
expect("level 30: not the old southwest 'exit' (42, 78)", any("(42, 78)" in s for s in t), False)
# (from further south: with the exact Barrens border, Dec 24, the two ways are 30 yards apart from Theramore)
L.execute("""UnitLevel = function() return 45 end; PLAYER.y = 0.58
AetherLedger_Travel.Stop()
AetherLedger_Travel.Start({ name = "Quest: Tome of the Cabal", map = 1441, x = 0.434, y = 0.327 })""")
t = list(L.eval('TEXTS()').values())
print("   level 45:", t)
expect("level 45: south to Scalding Ridge, with the warning", t[0] if t else None, "Dustwallow Marsh: head south to Thousand Needles (67, 68) (mobs 40+)")
expect("level 45: then the walk in Thousand Needles", any(s.startswith("Walk to Quest: Tome of the Cabal in Thousand Needles") for s in t), True)
L.execute('PLAYER.y = 0.45')
# the only way: below 40 it's still used, with the warning
L.execute("""UnitLevel = function() return 30 end
SAVED_EXITS = AetherLedger_Exits
AetherLedger_Exits = { { 1445, 66.8, 68.5, 1441, 89.5, 43.1, mobs = 40 } }
AetherLedger_Travel_ForgetCrossings()
AetherLedger_Travel.Stop()
AetherLedger_Travel.Start({ name = "Quest: Tome of the Cabal", map = 1441, x = 0.434, y = 0.327 })""")
t = list(L.eval('TEXTS()').values())
expect("level 30, no other way: the ridge, with the warning", t[0] if t else None, "Dustwallow Marsh: head south to Thousand Needles (67, 68) (mobs 40+)")
L.execute("AetherLedger_Exits = SAVED_EXITS; AetherLedger_Travel_ForgetCrossings()")
# walking the ridge once (your crossing replaces the built-in one) doesn't make it safe
L.execute("""AetherLedgerDB = AetherLedgerDB or {}
AetherLedgerDB.crossings = { { 1445, 66.9, 68.4, 1441, 89.4, 43.0, 1 } }
AetherLedger_Travel_ForgetCrossings()
AetherLedger_Travel.Stop()
AetherLedger_Travel.Start({ name = "Quest: Tome of the Cabal", map = 1441, x = 0.434, y = 0.327 })""")
t = list(L.eval('TEXTS()').values())
expect("walked the ridge, level 30: still the way round", any("to The Barrens" in s for s in t) and not any("(67, 68)" in s for s in t), True)
L.execute("AetherLedgerDB.crossings = nil; AetherLedger_Travel_ForgetCrossings()")
# a crossing you walked once, far from the built-in road between the same
# zones, isn't used (user Dec 16 07:58-08:08: one step onto the cliff over
# the Stonewrought Dam put you in the Wetlands; directions sent you there)
L.execute("""AetherLedger_Exits = { { 101, 99, 20, 102, 1, 20 } }
AetherLedgerDB = AetherLedgerDB or {}
AetherLedgerDB.crossings = { { 102, 1, 80, 101, 99, 80, 1 } }    -- far down the same border
AetherLedger_Travel_ForgetCrossings()
AetherLedger_Travel.Stop(); WPS = {}
PLAYER.map = 101; PLAYER.x = 0.5; PLAYER.y = 0.8
AetherLedger_Travel.Start({ name = "Gus", map = 102, x = 0.5, y = 0.8 })""")
t = list(L.eval('TEXTS()').values())
expect("a dead end you walked once: the built-in road instead", t[0] if t else None, "Zone A: head northeast to Zone B (99, 20)")
L.execute("""AetherLedgerDB.crossings = { { 102, 1, 23, 101, 99, 23, 1 } }
AetherLedger_Travel_ForgetCrossings(); AetherLedger_Travel.Stop()
AetherLedger_Travel.Start({ name = "Gus", map = 102, x = 0.5, y = 0.8 })""")
t = list(L.eval('TEXTS()').values())
expect("once, near the road: yours corrects it", (t[0] if t else "").endswith("(99, 23)"), True)
L.execute("""AetherLedgerDB.crossings = { { 102, 1, 80, 101, 99, 80, 2 } }
AetherLedger_Travel_ForgetCrossings(); AetherLedger_Travel.Stop()
AetherLedger_Travel.Start({ name = "Gus", map = 102, x = 0.5, y = 0.8 })""")
t = list(L.eval('TEXTS()').values())
expect("twice, far from the road: another way", (t[0] if t else "").endswith("(99, 80)"), True)
L.execute("""AetherLedger_Exits = { { 102, 50, 99, 103, 50, 1 } }
AetherLedgerDB.crossings = { { 102, 1, 80, 101, 99, 80, 1 } }
AetherLedger_Travel_ForgetCrossings(); AetherLedger_Travel.Stop()
AetherLedger_Travel.Start({ name = "Gus", map = 102, x = 0.5, y = 0.8 })""")
t = list(L.eval('TEXTS()').values())
expect("no built-in road between those zones: yours, once is enough", (t[0] if t else "").endswith("(99, 80)"), True)
# a step over the border and straight back: not recorded
L.execute("""AetherLedger_Exits = { { 101, 99, 20, 102, 1, 20 } }
AetherLedger_Travel.Stop(); AetherLedgerDB.crossings = {}; AetherLedger_Travel.lastCross = nil; AetherLedger_Travel_ForgetCrossings()
NOW = 1000; PLAYER.map = 101; PLAYER.x = 0.998; PLAYER.y = 0.8; AetherLedger_Travel_RecordTick()
PLAYER.map = 102; PLAYER.x = 0.002; AetherLedger_Travel_RecordTick()""")
expect("over the border: recorded", L.eval('#AetherLedgerDB.crossings'), 1)
L.execute('NOW = 1001; PLAYER.map = 101; PLAYER.x = 0.998; AetherLedger_Travel_RecordTick()')
expect("...and straight back: undone (a dead end, not a way through)", L.eval('#AetherLedgerDB.crossings'), 0)
L.execute("AetherLedgerDB.crossings = nil; AetherLedger_Travel_ForgetCrossings()")
# 12) the user's case (Dec 16 07:43-08:08): in the Wetlands (67.5, 72.1),
# directions to Loch Modan (48, 18). Their saved crossings: the cliff over the
# Stonewrought Dam (once) and the Dun Algaz road. World positions fitted from
# those crossings (the same spot on both maps; the two scales agree, 0.67).
L.execute(open('/home/claude/brand/AetherLedger/AetherLedger_Exits.lua').read())
L.execute("""
FIT[1437] = { -27.56, 0, -41.35, 0 }                -- Wetlands
FIT[1432] = { -18.39, -2337.8, -27.58, -1604.0 }    -- Loch Modan
NAMES[1437] = "Wetlands"; NAMES[1432] = "Loch Modan"
CHILDREN = { { name = "Wetlands", mapID = 1437 }, { name = "Loch Modan", mapID = 1432 } }
AetherLedgerDB = { crossings = {
  { 1432, 48.62194657325745, 10.06366014480591, 1437, 71.20966911315918, 91.54671430587769, 1 },
  { 1432, 25.29258131980896, 0.1582503318786621, 1437, 55.65332174301148, 84.85751152038574, 1 } } }
AetherLedger_Travel_ForgetCrossings()
FMS = {}; WPS = {}
PLAYER = { map = 1437, x = 0.675, y = 0.721 }
AetherLedger_Travel.Stop()
AetherLedger_Travel.Start({ name = "1", map = 1432, x = 0.48, y = 0.18 })
""")
t = list(L.eval('TEXTS()').values())
print("   Wetlands -> Loch Modan:", t)
expect("Wetlands to Loch Modan: by Dun Algaz, not the cliff over the dam (71, 92)",
       bool(t) and "Loch Modan (56, " in t[0] and "(71, 92)" not in t[0], True)
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
