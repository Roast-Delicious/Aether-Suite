# Gates on the map where your trip enters and leaves each zone (Ledger
# 1.29.0, user Dec 24 07:40 "entry/exit didn't show up in the swamp of
# sorrows", design U1 08:09). Both ends of every crossing on the way, on
# their own maps; the critter in every one (Dec 25), no levels; clear of the star; gone with the trip.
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
-- the other way round: a world spot on a map
C_Map.GetMapPosFromWorldPos=function(inst,v,m) local w=WORLD[m]; if not w or w[1]~=inst then return nil end
  return m, CreateVector2D((w[3]-v.y)/w[4], (w[2]-v.x)/w[4]) end
LEVELS={[102]={20,30},[103]={36,43},[104]={10,20}}
AetherCoords_API.ZoneLevels=function(m) local r=LEVELS[m]; if r then return r[1],r[2] end end
AetherCoords_API.MapLevel=function() return 50 end
-- a map whose frames remember what's done to them
local function Rec(parent) local o={shown=true,scripts={},parent=parent}
  return setmetatable(o,{__index=function(t,k)
    if k=="Show" then return function(s) s.shown=true end end
    if k=="Hide" then return function(s) s.shown=false end end
    if k=="SetShown" then return function(s,v) s.shown=v and true or false end end
    if k=="SetPoint" then return function(s,...) s.point={...} end end
    if k=="SetAlpha" then return function(s,a) s.alpha=a end end
    if k=="SetTexture" then return function(s,a) s.tex=a end end
    if k=="SetTexCoord" then return function(s,...) s.tc={...} end end
    if k=="SetScale" then return function(s,a) s.scale=a end end
    if k=="SetFrameLevel" then return function(s,a) s.level=a end end
    if k=="SetScript" then return function(s,n,f) s.scripts[n]=f end end
    if k=="SetMouseClickEnabled" then return function(s,v) s.clicks=v end end
    if k=="CreateTexture" then return function(s) return Rec(s) end end
    if type(k)=="string" and k:match("^%u") and k~="Child" and k~="ScrollContainer" then return function() end end end}) end
CANVAS=Rec(); CANVAS.GetWidth=function() return 1000 end; CANVAS.GetHeight=function() return 600 end; CANVAS.GetFrameLevel=function() return 10 end
SCALE=0.7
SC=Rec(); SC.Child=CANVAS; SC.GetCanvasScale=function() return SCALE end
WorldMapFrame=Rec(); WorldMapFrame.ScrollContainer=SC; MAP=101; WorldMapFrame.GetMapID=function() return MAP end
local plain=CreateFrame
CreateFrame=function(kind,name,parent) if parent==CANVAS or parent==SC then return Rec(parent) end return plain(kind,name,parent) end
TIP={}; GameTooltip=setmetatable({AddLine=function(_,t) TIP[#TIP+1]=t end, SetOwner=function() TIP={} end},{__index=function() return function() end end})
""")
L.execute('AetherLedgerDB = { exits = false }')      # the trip's gates alone first; the quiet ones are at the end
for f in ('Travel', 'Gates'): L.execute(open('/home/claude/aether-suite/AetherLedger/AetherLedger_%s.lua' % f).read())
ok = True
def expect(name, got, want=True):
    global ok; good = got == want; ok &= good
    print(("ok   " if good else "FAIL ") + name + ("" if good else "   got %r, want %r" % (got, want)))
L.execute("""function SHOW(m) MAP=m; local o={}
  for _,g in ipairs(AetherLedger_Gates.For(m)) do o[#o+1]=string.format("%s %.0f,%.0f %d>%d", g.into and "in" or "out", g.x*100, g.y*100, g.from, g.to) end
  return table.concat(o," | ") end
function UP() local n=0 for _,p in ipairs(AetherLedger_Gates.pins) do if p.shown then n=n+1 end end return n end
function HOVER(i) local p=AetherLedger_Gates.pins[i]; p.scripts.OnEnter(p); return table.concat(TIP," / ") end
function GO(m,x,y) AetherLedger_Travel.Start({ name = "Gus", map = m, x = x, y = y }) end
TICK=function(dt) AetherLedger_Gates.Tick(dt or 0) end""")
E = L.eval
expect("no trip: no gates", E('SHOW(101)'), ""); L.execute('TICK()'); expect("...none on the map", E('UP()'), 0)
L.execute('GO(103, 0.5, 0.5)')
expect("A -> C: A has the way out", E('SHOW(101)'), "out 99,20 101>102")
expect("...B has both, in and out", E('SHOW(102)'), "in 1,20 101>102 | out 50,99 102>103")
expect("...C has the way in", E('SHOW(103)'), "in 50,1 102>103")
expect("...D, not on the way, has none", E('SHOW(104)'), "")
expect("...the steps say where you come in", [E('AetherLedgerTravel.rows[%d].text.text' % i) for i in (1, 2)],
       ["Zone A: head east to Zone B (99, 20), coming in at 1, 20", "Zone B: head southeast to Zone C (50, 99), coming in at 50, 1 (mobs 36-43)"])
# on the map: A's exit is the step you're on, so the star's there too
L.execute('MAP=101; TICK()'); P = 'AetherLedger_Gates.pins[1]'
expect("map A: one gate", E('UP()'), 1)
expect("...clear of the star, and inside the map", [round(v) for v in list(E(P + '.point').values())[3:]], [round(700 - 18), -round(.2 * 420 - 27)])
expect("...the same size at any zoom", round(E(P + '.scale'), 3), round(1 / .7, 3))
expect("...under the stars", E(P + '.level'), 49)
expect("...clicks go through to the map", E(P + '.clicks'), False)
expect("...the critter, though B is below your level", E(P + '.eyes.shown'), True)
expect("...hover", E('HOVER(1)'), "You leave here for Zone B / Zone A  99.0, 20.0")
L.execute('MAP=102; TICK()')
expect("map B: two gates", E('UP()'), 2)
expect("...one on its spot (no star there)", [round(v) for v in list(E(P + '.point').values())[3:]], [18, -84])
expect("...hover, the way in", E('HOVER(1)'), "You come in here from Zone A / Zone B  1.0, 20.0")
expect("...hover, the way out: where it goes, no levels", E('HOVER(2)'), "You leave here for Zone C / Zone B  50.0, 99.0")
Q = 'AetherLedger_Gates.pins[2]'
expect("...the critter's in both", (E(P + '.eyes.shown'), E(Q + '.eyes.shown')), (True, True))
expect("...closed as the map opens", (E(Q + '.eyes.alpha'), E(Q + '.calm.shown')), (0, True))
L.execute('TICK(1.0)'); expect("...opening a second in", round(E(Q + '.eyes.alpha'), 2), .5)
L.execute('TICK(1.0)'); expect("...then open, one picture drawn", (E(Q + '.eyes.alpha'), E(Q + '.calm.shown')), (1, False))
fr = lambda: tuple(round(v, 4) for v in E(Q + '.eyes.tc').values())
f = int(2.0 / 8.4 * 128); expect("...the right frame of the loop", fr(), (round(f % 8 / 8, 4), round((f % 8 + 1) / 8, 4), round(f // 8 / 16, 4), round((f // 8 + 1) / 16, 4)))
L.execute('TICK(6.4)'); expect("...round to the first frame, still open", (fr()[0], fr()[2], E(Q + '.eyes.alpha')), (0, 0, 1))
L.execute('MAP=103; TICK()'); expect("map C: the way in, with eyes", (E('UP()'), E(P + '.eyes.shown'), E('HOVER(1)')),
       (1, True, "You come in here from Zone B / Zone C  50.0, 1.0"))
expect("...not cut off by the top edge", E(P + '.point[5]'), -18)
L.execute('PLAYER.keep=1; LEVELS={}; MAP=102; TICK(); MAP=103; TICK()'); expect("a city, no levels: the critter's there too", E(P + '.eyes.shown'), True)
# capitals: their own picture from the first frame, no zone gate underneath
L.execute("OLDG=AetherLedger_Travel.Gates; ONE={ { from=1420, to=1458, out={map=101,x=.5,y=.5}, into={map=102,x=.5,y=.5} } }; AetherLedger_Travel.Gates=function() return ONE end; MAP=101; TICK()")
expect("a capital's own gate", (E(P + '.eyes.tex')[-14:], E(P + '.eyes.alpha'), E(P + '.calm.shown')), ("gate_undercity", 1, False))
L.execute("ONE={ { from=1458, to=1420, out={map=101,x=.5,y=.5} } }; TICK()"); expect("...leaving it for a zone: a zone's gate", (E(P + '.eyes.tex')[-9:], E(P + '.city')), ("gate_eyes", False))
import os
for m in range(1453, 1459): L.execute("ONE={ { from=1, to=%d, out={map=101,x=.5,y=.5} } }; TICK()" % m); n = E(P + '.eyes.tex').split(chr(92))[-1]; expect("...%d %s is in the art" % (m, n), n != "gate_eyes" and os.path.exists('/home/claude/aether-suite/AetherHub/Media/%s.tga' % n))
L.execute("AetherLedger_Travel.Gates=OLDG; MAP=103; TICK()")
# the switch
L.execute('AetherLedgerDB = AetherLedgerDB or {}; AetherLedgerDB.gates = false; TICK()'); expect("switched off: none", E('UP()'), 0)
L.execute('AetherLedgerDB.gates = nil; TICK()'); expect("...and back", E('UP()'), 1)
# hidden directions keep them; the end of the trip clears them
L.execute('AetherLedger_Travel.Hide(); TICK()'); expect("directions hidden: the trip goes on, so do the gates", E('UP()'), 1)
L.execute('AetherLedger_Travel.End(); TICK()'); expect("End Trip: gone", (E('UP()'), E('SHOW(102)')), (0, ""))
# a one-sided crossing: D's end comes from the world position
L.execute('AetherLedger_Exits[4] = { 101, 50, 99.5, 104 }; AetherLedger_Travel_ForgetCrossings(); PLAYER.x=0.5; PLAYER.y=0.9; GO(104, 0.5, 0.5)')
expect("one-sided: A's end as written", E('SHOW(101)'), "out 50,100 101>104")
expect("...D's end worked out (just over its top edge)", E('SHOW(104)'), "in 50,0 101>104")
expect("...and the step says so", E('AetherLedgerTravel.rows[1].text.text'), "Zone A: head south to Zone D (50, 100), coming in at 50, 0")
# an open border has no gate
L.execute('AetherLedger_Travel.Stop(); PLAYER.map=103; PLAYER.x=0.1; PLAYER.y=0.5; GO(104, 0.9, 0.5)')
expect("open border: no gate, no spot in the step", (E('SHOW(103)'), E('SHOW(104)'), "coming in" in E('AetherLedgerTravel.rows[1].text.text')), ("", "", False))
# QUIET GATES (Dec 30 13:20): every way out, trip or not
L.execute("""AetherLedger_Travel.Stop(); AetherLedgerDB = { crossings = { { 101, 98, 21, 102, 2, 21, 1 }, { 101, 97, 24, 102, 3, 24, 5 }, { 101, 97, 70, 102, 3, 70, 2 }, { 103, 2, 50, 104, 98, 50, 4 } } }
AetherLedger_Exits[5] = { 101, 20, 1, 1454, mobs = 40 }; AetherLedger_Travel_ForgetCrossings(); TIP={}
function QUIETS(m) MAP=m; TICK(); local o={} for _,p in ipairs(AetherLedger_Gates.pins) do if p.shown and p.entry.quiet then o[#o+1]=string.format("%.0f,%.0f>%d", p.entry.x*100, p.entry.y*100, p.entry.to) end end table.sort(o); return table.concat(o," | ") end""")
expect("no trip: A's exits, one for each road, the most walked", E('QUIETS(101)'), "20,1>1454 | 50,100>104 | 97,24>102 | 97,70>102")
expect("...C and D: an open border, though it's been walked: none between them", (E('QUIETS(103)'), E('QUIETS(104)')), ("50,1>102", "50,0>101"))
E('QUIETS(101)'); pins = [E('AetherLedger_Gates.pins[%d]' % i) for i in range(1, 5)]
expect("...small, dim, and under the icons", {(p.alpha, p.level) for p in pins}, {(.82, 46)})
L.execute('TICK(3)'); expect("...each blinks in its own time", len({tuple(p.eyes.tc.values()) for p in pins}), 4)
i = [p.entry.to for p in pins].index(1454) + 1
expect("...hover: where it goes, and a warning", E('HOVER(%d)' % i), "The way to Zone1454 / Zone A  20.0, 1.0 / Mobs level 40 and up on the way")
expect("...a capital's keeps its own picture", pins[i - 1].eyes.tex.endswith('gate_orgrimmar'))
L.execute('PLAYER.map=101; PLAYER.x=.5; PLAYER.y=.2; GO(102, 0.5, 0.2)')
q = E('QUIETS(101)'); expect("a trip to B: its gate is the full one, the others stay quiet", ("97,24>102" in q, "97,70>102" in q, E(P + '.entry.quiet') or False, E(P + '.alpha'), E(P + '.level')), (False, True, False, 1, 49))
L.execute('AetherLedgerDB.gates = false'); expect("trip gates off: that road gets a quiet one", "97,24>102" in E('QUIETS(101)'))
L.execute('AetherLedgerDB.gates = nil; AetherLedgerDB.exits = false'); expect("exits off: only the trip's", (E('QUIETS(101)'), E('UP()')), ("", 1))
L.execute('AetherLedgerDB.exits = nil; AetherLedger_Travel.Stop(); QUIETS(101); AetherLedgerDB.crossings[#AetherLedgerDB.crossings+1] = { 101, 1, 50, 105, 1, 50, 1 }; AetherLedger_Travel_ForgetCrossings()')
expect("a crossing you've just walked shows with the map open", "1,50>105" in E('QUIETS(101)'))
t = E('(function() local a = os.clock(); for i = 1, 20000 do AetherLedger_Gates.Tick(1/60) end return (os.clock() - a) / 20000 * 1000 end)()'); print('     map open, 6 gates: %.4f ms a frame' % t); expect("light enough", t < .05)
sys.exit(0 if ok else 1)
