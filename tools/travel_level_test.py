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
a = E('(AetherLedger_Travel.Trip(nil, { map = 103, x = 0.1, y = 0.1 }))'); L.execute('LVL = 39'); b = E('(AetherLedger_Travel.Trip(nil, { map = 103, x = 0.1, y = 0.1 }))'); L.execute('LEVELS[102] = nil; AetherLedger_Travel_ForgetCrossings()'); c = E('(AetherLedger_Travel.Trip(nil, { map = 103, x = 0.1, y = 0.1 }))')
expect("the trip's time is the walk's, risky or not", (round(a), round(b)), (round(c), round(c)))
# no levels to go by: as before
L.execute('LEVELS[102] = { 50, 60 }; AetherLedger_Exits[4] = { 104, 99, 50, 103, 1, 50 }; AetherLedger_Travel_ForgetCrossings(); AetherCoords_API.ZoneLevels = nil; AetherLedger_Travel_ForgetCrossings()')
expect("without Coords' levels: the short way", "to Zone B" in E('GO(35)'), True)
L.execute('AetherCoords_API.ZoneLevels = function(m) local r = LEVELS[m]; if r then return r[1], r[2] end end; UnitLevel = function() return nil end')
expect("level unreadable: the short way, no error", "to Zone B" in E('(function() AetherLedger_Travel.Stop(); AetherLedger_Travel.Start({ name = "Gus", map = 103, x = 0.1, y = 0.1 }); return TEXTS() end)()'), True)

# ---- the choice (08:50 "ledger should give the user a choice", A 08:53) ----
L.execute(r"""
AetherLedger_Travel.Stop(); UnitLevel = function() return LVL end; AetherLedger_Travel_ForgetCrossings()      -- (the levels came back)
TIP = {}; GameTooltip = setmetatable({ AddLine = function(_, t) TIP[#TIP+1] = t end, SetOwner = function() TIP = {} end }, { __index = function() return function() end end })
function TABS() local o = {} for _, n in ipairs({ "Walk", "Risk", "Hearth" }) do local b = AetherLedgerTravel["tab" .. n]
  if b and b.shown then o[#o+1] = b.name.text .. " / " .. b.time.text .. (b.note.text ~= "" and " / " .. b.note.text or "") .. (b.line.on and " *" or "") end end return table.concat(o, " | ") end
function HOVER(n) TIP = {}; AetherLedgerTravel["tab" .. n].OnEnter(AetherLedgerTravel["tab" .. n]); return table.concat(TIP, ": ") end
""")
for n in ('Walk', 'Risk', 'Hearth'): L.execute('AetherLedgerTravel.tab%s.line.SetShown = function(s, v) s.on = v end' % n)
L.execute('PLAYER = { map = 101, x = 0.9, y = 0.9 }; FMS = {}')
t = E('GO(35)'); tabs = E('TABS()'); print('  ', tabs)
import re
m = re.match(r'Play it safe / about (\d+) min / (\d+) min longer \* \| Risk it / about (\d+) min / mobs 50-60$', tabs)
expect("both ways: two tabs, the safe one picked", m is not None, True)
expect("...the difference adds up", int(m.group(1)) - int(m.group(3)), int(m.group(2)))
expect("...the directions are the safe way's", "Zone D" in t, True)
expect("...hover Risk it", E('HOVER("Risk")'), "Risk it: Goes through Zone B, mobs 50-60 (you: 35). Stay on the road!")
expect("...hover Play it safe", E('HOVER("Walk")'), "Play it safe: Goes around zones that start 5 or more levels above you.")
L.execute('AetherLedger_Travel.Choose("risk")'); t = E('TEXTS()')
expect("Risk it: through B, with the warning", "to Zone B (99, 90), coming in at 1, 90 (mobs 50-60)" in t, True)
expect("...its tab is lit", E('TABS()').endswith("mobs 50-60 *"), True)
L.execute('AetherLedger_Travel.Replan("test")'); expect("...and it stays picked when Ledger plans again", "to Zone B" in E('TEXTS()') and E('TABS()').endswith("*"), True)
L.execute('NOW = 100; AetherLedger_Travel.Update(); NOW = 200; AetherLedger_Travel.Update()'); expect("...the faster-from-here check leaves it alone", "to Zone B" in E('TEXTS()'), True)
L.execute('PLAYER = { map = 102, x = 0.05, y = 0.9 }; AetherLedger_Travel.Update(); AetherLedger_Travel.Replan("test")')
expect("in B: on to C, not back out", ("to Zone C" in E('TEXTS()'), "Zone A" in E('TEXTS()')), (True, False))
L.execute('PLAYER = { map = 101, x = 0.9, y = 0.9 }; AetherLedger_Travel.Stop(); GO(35); AetherLedger_Travel.Choose("risk"); AetherLedger_Travel.Choose("walk")')
expect("...and back to Play it safe", "Zone D" in E('TEXTS()'), True)
E('GO(35)'); expect("asked again: safe first", "Zone D" in E('TEXTS()'), True)
E('GO(60)'); expect("level 60: one way, no tabs", E('TABS()'), "")
E('GO(35, 102, 0.5, 0.5)'); expect("headed to B itself: no choice to make, no tabs", E('TABS()'), "")
L.execute('table.remove(AetherLedger_Exits, 4); AetherLedger_Travel_ForgetCrossings()')
E('GO(35)'); expect("no safe way: no tabs, the step warns", (E('TABS()'), "(mobs 50-60)" in E('TEXTS()')), ("", True))
# however long the way round is, it's there
L.execute('AetherLedger_Exits[4] = { 104, 99, 50, 103, 1, 50 }; AetherLedger_Exits[3] = { 101, 2, 99, 104, 2, 1 }; AetherLedger_Travel_ForgetCrossings(); GroundSpeedWas = 1')
# speed (user, Dec 24 09:11: a 0.3 s freeze every 10 s on a trip): once
# planned, a check from a few steps on measures only the runs from where you are
L.execute('FMS = {}; for i = 1, 20 do FMS[i] = { name="F"..i, map=({ 101, 102, 104 })[i % 3 + 1], x=0.05 * (i % 19), y=0.04 * i } end; PLAYER = { map = 101, x = 0.5, y = 0.5 }')
E('GO(35)'); n = E('AetherLedger_Travel_RunsMeasured()'); L.execute('PLAYER.x = 0.51; AetherLedger_Travel.Trip(nil, { map = 103, x = 0.1, y = 0.1 })')
expect("a check a few steps on: at most 2 new runs (of %d)" % n, E('AetherLedger_Travel_RunsMeasured()') - n <= 2 and n > 5, True)
L.execute('AetherLedger_Travel_ForgetCrossings(); LVL = 60; AetherLedger_Travel.Trip(nil, { map = 103, x = 0.1, y = 0.1 })'); expect("new crossings: everything's measured again", E('AetherLedger_Travel_RunsMeasured()') > 2, True)
L.execute('PLAYER = { map = 101, x = 0.9, y = 0.9 }; FMS = {}'); expect("your level goes up mid-session: nothing old is used", ("Zone D" in E('GO(45)'), "to Zone B" in E('GO(46)')), (True, True))
# landing in a zone above your level counts too: Bob in B (next to C) or Dee in D
L.execute('FMS = { { name="Ann", map=101, x=0.1, y=0.1 }, { name="Bob", map=102, x=0.05, y=0.97 }, { name="Dee", map=104, x=0.9, y=0.5 } }; PLAYER = { map = 101, x = 0.1, y = 0.12 }')
t = E('GO(35, 103, 0.05, 0.05)'); expect("landing inside B is a risk: Dee first", "(Dee)" in t, True)
L.execute('AetherLedger_Travel.Choose("risk")'); expect("...Bob with Risk it", ("(Bob)" in E('TEXTS()'), "mobs 50-60" in E('TABS()')), (True, True))
sys.exit(0 if ok else 1)
