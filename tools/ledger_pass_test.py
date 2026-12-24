# Redridge Pass and the shipped exits (Ledger 1.31.0, user Dec 24 08:42-09:15):
# the road from the Riverglades to the Swamp of Sorrows down the east of
# Redridge, cut off from the rest of the zone; exits where the borders are;
# crossings just off a map's edge get recorded. Real map bounds and exits.
import lupa.lua51 as l, sys
L = l.LuaRuntime(unpack_returned_tuples=True)
L.execute(r'''
MADE={}; OUT={}; print=function(m) OUT[#OUT+1]=tostring(m) end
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


L.execute(r"""
RC={[1415]={16000,-19199.9,7466.6,-16000},[1435]={-2222.9,-4516.7,-9620.8,-11150},[1433]={-1570.8,-3741.7,-8575,-10022.9},[1430]={-833.3,-3333.3,-9866.7,-11533.3},
[1431]={833.3,-1866.7,-9716.7,-11516.7},[1429]={1535.4,-1935.4,-7939.6,-10254.2},[2548]={-1740.7,-6824,-6364,-9753},[1417]={-866.7,-4466.7,-133.3,-2533.3},
[1418]={-2079.2,-4566.7,-5889.6,-7547.9},[1419]={-1241.7,-4591.7,-10566.7,-12800},[1426]={1802.1,-3122.9,-3877.1,-7160.4},[1432]={-1993.7,-4752.1,-4487.5,-6327},
[1428]={-266.7,-3195.8,-7031.2,-8983.3},[1427]={-322.9,-2554.2,-6100,-7587.5},[1453]={1722.9,-14.6,-7995.8,-9154.2},[1434]={2220.8,-4160.4,-11168.7,-15422.9},
[1437]={-389.6,-4525,-2147.9,-4904.2},[1436]={3016.7,-483.3,-9400,-11733.3},[1455]={-713.6,-1504.2,-4569.2,-5096.8},[1424]={1066.7,-2133.3,400,-1733.3},[1425]={-1575,-5425,1466.7,-1100},[1416]={783.3,-2016.7,1500,-366.7}}
NM={[1415]="Eastern Kingdoms",[1435]="Swamp of Sorrows",[1433]="Redridge Mountains",[1430]="Deadwind Pass",[1431]="Duskwood",[1429]="Elwynn Forest",[2548]="Riverglades",[1418]="Badlands",[1428]="Burning Steppes",[1427]="Searing Gorge",[1453]="Stormwind City",[1455]="Ironforge",[1419]="Blasted Lands",[1417]="Arathi Highlands",[1437]="Wetlands",[1434]="Stranglethorn Vale",[1432]="Loch Modan",[1436]="Westfall",[1426]="Dun Morogh"}

LVL=35; UnitLevel=function() return LVL end; UnitFactionGroup=function() return "Alliance" end
C_Map.GetMapInfo=function(m) return {mapID=m,name=NM[m] or "Zone"..tostring(m),mapType=3,parentMapID=1415} end
C_Map.GetWorldPosFromMapPos=function(m,v) local r=RC[m]; if not r then return nil end return 0,CreateVector2D(r[3]+(r[4]-r[3])*v.y,r[1]+(r[2]-r[1])*v.x) end
C_Map.GetMapPosFromWorldPos=function(_,w,m) local r=RC[m]; if not r then return nil end return m,CreateVector2D((w.y-r[1])/(r[2]-r[1]),(w.x-r[3])/(r[4]-r[3])) end
C_Map.GetMapChildrenInfo=function() local t={} for m in pairs(RC) do t[#t+1]=C_Map.GetMapInfo(m) end return t end
C_Map.GetPlayerMapPosition=function(m) if PLAYER.x then return CreateVector2D(PLAYER.x,PLAYER.y) end end
Z={[1435]={36,43},[1433]={15,25},[1430]={50,60},[1431]={20,31},[1429]={5,10},[2548]={36,44},[1428]={50,59},[1418]={36,45},[1419]={46,55}}
AetherCoords_API.ZoneLevels=function(m) local r=Z[m]; if r then return r[1],r[2] end end
""")
import re
R = '/home/claude/aether-suite/AetherLedger/'
for f in ('Exits', 'Travel'): L.execute(open(R + 'AetherLedger_%s.lua' % f).read())
ok = True; E = L.eval
def expect(name, got, want=True):
    global ok; good = got == want; ok &= good
    print(("ok   " if good else "FAIL ") + name + ("" if good else "   got %r, want %r" % (got, want)))
L.execute("""function TEXTS() local o = {} for i, r in ipairs(AetherLedgerTravel.rows or {}) do if r.text.shown then o[#o+1] = r.text.text end end return table.concat(o, "\\n") end
function GO(m, x, y, tm, tx, ty) AetherLedger_Travel.Stop(); PLAYER = { map = m, x = x, y = y }; AetherLedger_Travel.Start({ name = "Nat", map = tm, x = tx, y = ty }); return TEXTS() end
function PART(x, y) return AetherLedger_Travel_Piece(1433, AetherLedger_Travel.World(1433, x / 100, y / 100)) end""")
if E('AetherLedger_Travel.World') is None:
    L.execute("""AetherLedger_Travel.World = function(m, x, y) local i, p = C_Map.GetWorldPosFromMapPos(m, CreateVector2D(x, y)); return { inst = i, x = p.x, y = p.y } end""")
# where he stood today: on the road, and in the valley
for x, y in ((66.56, 17.98), (68.2, 21.4), (69, 21.8), (78, 27.4), (86.7, 44.5), (96.4, 60.7), (96.5, 70)): expect("%.0f, %.0f is on the pass" % (x, y), E('PART(%s,%s)' % (x, y)), 1433.5)
for x, y in ((27.7, 49), (72.6, 41.6), (45.35, 7.48), (70.3, 31.6), (2.5, 71.7), (6, 93), (83.5, 71), (40.5, 6), (74, 60)): expect("%.0f, %.0f is in the rest of Redridge" % (x, y), E('PART(%s,%s)' % (x, y)), 1433)
SW = '1435,.888,.732'
t = E('GO(2548,.255,.70,%s)' % SW); print('   ' + t.replace('\n', '\n   '))
expect("Riverglades to the Swamp: the pass, not Deadwind", ("Redridge Mountains (25, 73), coming in at 67, 18" in t, "Swamp of Sorrows (96, 70), coming in at 63, 0" in t, "Deadwind" in t), (True, True, False))
t = E('GO(1433,.964,.607,%s)' % SW); expect("on the pass (09:15): straight on south", t.startswith("Redridge Mountains: head south to Swamp of Sorrows (96, 70)"), True)
t = E('GO(1433,.277,.49,%s)' % SW); print('   ' + t.replace('\n', '\n   '))
expect("from Lakeshire: round through the Riverglades, never over the mountains", re.findall(r"^(.*?): head \w+ to (.*?) \(", t, re.M), [("Redridge Mountains", "Riverglades"), ("Riverglades", "Redridge Mountains"), ("Redridge Mountains", "Swamp of Sorrows")])
L.execute('AetherLedger_Travel.Update()'); expect("...the first step isn't ticked because the trip comes back to Redridge", E('AetherLedgerTravel.rows[1].check.shown') or False, False)
L.execute('PLAYER = { map = 2548, x = .17, y = .69 }; AetherLedger_Travel.Update()'); expect("...in the Riverglades: on to the pass", E('AetherLedger_Travel_StepWaypoint().map'), 2548)
L.execute('PLAYER = { map = 1433, x = .67, y = .20 }; AetherLedger_Travel.Update()'); expect("...on the pass: its south end", (E('AetherLedger_Travel_StepWaypoint().map'), round(E('AetherLedger_Travel_StepWaypoint().x'), 3)), (1433, .965))
t = E('GO(1435,.46,.55,1433,.277,.49)'); expect("Swamp to Lakeshire: the same way back", "Riverglades" in t and "Deadwind" not in t, True)
# flight masters: on the pass, Lakeshire is close by but behind the mountains
L.execute('FMS = { { name="Ariena", map=1433, x=.255, y=.593 }, { name="Gretchen", map=2548, x=.606, y=.815 }, { name="Dungar", map=1453, x=.711, y=.725 } }')
t = E('GO(1433,.85,.36,1453,.5,.5)'); print('   ' + t.replace('\n', '\n   '))
expect("on the pass, flying home: back out through the Riverglades first, not over the mountains", t.startswith("Redridge Mountains: head northwest to Riverglades (67, 18)"), True)
L.execute('FMS = {}')
# exits where the borders are
t = E('GO(1433,.277,.49,1431,.75,.45)'); print('   ' + t.replace('\n', '\n   '))
expect("Redridge to Duskwood: the road out of the bottom left (09:15: 'out of place')", "Duskwood (16, 67)" not in t and "coming in at 94, 11" in t, True)
e = E('(function() local a, b = AetherLedger_Travel_Ends({ ma = 1431, mb = 1433, on = 1431, ax = 93.75, ay = 11.43, bon = 1431, bx = 93.75, by = 11.43, wa = AetherLedger_Travel.World(1431, .9375, .1143), wb = AetherLedger_Travel.World(1431, .9375, .1143) }); return b.x * 100 end)()'), E('(function() local a, b = AetherLedger_Travel_Ends({ ma = 1431, mb = 1433, on = 1431, ax = 93.75, ay = 11.43, bon = 1431, bx = 93.75, by = 11.43, wa = AetherLedger_Travel.World(1431, .9375, .1143), wb = AetherLedger_Travel.World(1431, .9375, .1143) }); return b.y * 100 end)()')
expect("...the gate is at about 6, 93", (round(e[0]), round(e[1])), (6, 93))
# both ends of every two-sided exit here agree, now that they're walked spots
# the recorder: the Swamp's map starts a few steps after its border
L.execute("""AetherLedgerDB = { crossings = {} }; AetherLedger_Travel.Stop(); UnitOnTaxi = function() return false end; NOW = 1000
function AT(m, x, y, dt) NOW = NOW + (dt or .5); PLAYER = { map = m, x = x, y = y }; AetherLedger_Travel_RecordTick() end
AT(1433, .965, .690); AT(1433, .965, .695); AT(1435, nil); AT(1435, nil); AT(1435, nil, nil, 2); AT(1435, .629, .004)""")
expect("walked off one map before the next one starts: recorded", (E('#AetherLedgerDB.crossings'), E('AetherLedgerDB.crossings[1] and AetherLedgerDB.crossings[1][4]')), (1, 1435))
L.execute("""AetherLedgerDB = { crossings = {} }; AT(1433, .965, .690); AT(1435, nil); AT(1435, nil, nil, 20); AT(1435, .629, .004)""")
expect("...not after 15 seconds out of sight", E('#AetherLedgerDB.crossings'), 0)
L.execute("""AetherLedgerDB = { crossings = {} }; AT(1433, .965, .690); AT(1435, nil); AT(1435, .46, .55)""")
expect("...nor far away (a port, a summon)", E('#AetherLedgerDB.crossings'), 0)
sys.exit(0 if ok else 1)
