# Directions re-plan when you leave the route (AetherLedger, Dec 4): the user,
# in Stormwind, saw a route that started at the Ashenvale flight master (planned
# earlier on Kalimdor, kept after a portal). Now: another continent than the
# route expects -> plan again; a flight not taken at the planned flight master
# -> plan again on landing; a failed request closes the old window.
import lupa.lua51 as l, sys
L = l.LuaRuntime(unpack_returned_tuples=True)
L.execute(r'''
OUT={}; print=function(m) OUT[#OUT+1]=tostring(m) end
local function Obj() return setmetatable({shown=false}, {__index=function(t,k)
  if k=="Show" then return function(s) s.shown=true end end
  if k=="Hide" then return function(s) s.shown=false end end
  if k=="IsShown" then return function(s) return s.shown end end
  if k=="SetShown" then return function(s,v) s.shown=v and true or false end end
  if k=="SetText" then return function(s,x) s.text=x end end
  if k=="GetText" then return function(s) return s.text end end
  if k=="GetStringHeight" or k=="GetStringWidth" or k=="GetWidth" or k=="GetHeight" then return function() return 14 end end
  if k=="CreateFontString" or k=="CreateTexture" then return function() return Obj() end end
  if type(k)=="string" and k:match("^%u") then return function() end end
  return nil end}) end
CreateFrame=function(_, name) local o=Obj(); if name then _G[name]=o end; o.RegisterEvent=function() end; o.SetScript=function(s,n,fn) s[n]=fn end; return o end
UIParent=Obj(); UISpecialFrames={}; tinsert=table.insert
C_Timer={After=function(t,fn) end, NewTicker=function() return {} end}
NOW=0; GetTime=function() return NOW end
UnitFactionGroup=function() return "Alliance" end
TAXI=false; UnitOnTaxi=function() return TAXI end
-- fake world: map -> { continent, north edge, west edge, size in yards }
WORLD={[101]={1,0,0,6000},[102]={1,0,-6000,6000},[201]={0,0,0,6000}}
NAMES={[101]="Zone A",[102]="Zone B",[201]="Other Continent"}
CreateVector2D=function(x,y) return {x=x,y=y,GetXY=function(s) return s.x,s.y end} end
PLAYER={map=101,x=0.10,y=0.50}
C_Map={GetMapInfo=function(m) return {name=NAMES[m] or ("Zone"..m), mapType=3, parentMapID=1414} end,
  GetBestMapForUnit=function() return PLAYER.map end,
  GetPlayerMapPosition=function(m) return CreateVector2D(PLAYER.x,PLAYER.y) end,
  GetWorldPosFromMapPos=function(m,v) local w=WORLD[m]; if not w then return nil end
     return w[1], {x=w[2]-v.y*w[4], y=w[3]-v.x*w[4]} end,
  GetMapChildrenInfo=function() return {} end}
-- two known flight masters: A where you start, B near the destination
FMS={ {name="Ann", map=101, x=0.12, y=0.50, known=true}, {name="Bea", map=102, x=0.90, y=0.50, known=true} }
AetherPathfinder_API={FlightMasters=function() local t={} for i,f in ipairs(FMS) do t[i]={name=f.name,map=f.map,x=f.x,y=f.y,known=f.known} end return t end}
''')
L.execute(open('/home/claude/aether-suite/AetherLedger/AetherLedger_Travel.lua').read())
L.execute('REPLANS={}; AetherLedger_Travel.debug=function(m) REPLANS[#REPLANS+1]=m end')
ok = True
def expect(name, got, want):
    global ok; good = got == want; ok &= good
    print(("ok   " if good else "FAIL ") + name + ("" if good else "   got %r, want %r" % (got, want)))
W = 'AetherLedgerTravel'
DEST = '{ name = "Gus", map = 102, x = 0.92, y = 0.50 }'

# a route on continent 1: walk to Ann, fly to Bea, walk
L.execute('AetherLedger_Travel.Start(%s)' % DEST)
expect("planned: the window shows", L.eval(W + '.shown'), True)
first = L.eval('#REPLANS')
# a portal to another continent (the user's case): plan again from there
L.execute('PLAYER.map = 201; PLAYER.x = 0.5; AetherLedger_Travel.Update()')
expect("on another continent than the route expects: planned again", L.eval('REPLANS[%d + 1]' % first), "replan: continent")
expect("...no way from there: the OLD route closes (not left on screen)", L.eval(W + '.shown'), False)
expect("...and chat says why", any('no directions' in str(L.eval('OUT[%d]' % i)) for i in range(1, L.eval('#OUT') + 1)), True)

# a failed request closes an open window too
L.execute('PLAYER.map = 101; PLAYER.x = 0.10; AetherLedger_Travel.Start(%s)' % DEST)
expect("back on continent 1: a route again", L.eval(W + '.shown'), True)
L.execute('AetherLedger_Travel.Start({ name = "Nowhere", map = 999, x = 0.5, y = 0.5 })')
expect("a request that fails closes the old window", L.eval(W + '.shown'), False)

# a flight taken somewhere else than the planned flight master -> plan again on landing
L.execute('REPLANS = {}; PLAYER.map = 101; PLAYER.x = 0.10; AetherLedger_Travel.Start(%s)' % DEST)
L.execute('PLAYER.x = 0.60; TAXI = true; AetherLedger_Travel.Update()')    # 2,900 yd from Ann, in the air
expect("in the air, but not from Ann: no re-plan yet", L.eval('#REPLANS'), 0)
L.execute('PLAYER.x = 0.70; TAXI = false; AetherLedger_Travel.Update()')
expect("...landed: planned again from where you are", L.eval('REPLANS[1]'), "replan: landed off the route")

# the planned flight: no re-plan
L.execute('REPLANS = {}; PLAYER.map = 101; PLAYER.x = 0.12; AetherLedger_Travel.Start(%s)' % DEST)
L.execute('TAXI = true; AetherLedger_Travel.Update()')
L.execute('PLAYER.map = 102; PLAYER.x = 0.90; TAXI = false; AetherLedger_Travel.Update()')
expect("boarded at Ann and landed at Bea: the route goes on, no re-plan", L.eval('#REPLANS'), 0)
expect("...window still open for the last walk", L.eval(W + '.shown'), True)

# Dec 7 (user: "the directions should update based on current location"):
# on the same continent too
L.execute('REPLANS = {}; NOW = 0; PLAYER.map = 101; PLAYER.x = 0.10; AetherLedger_Travel.Start(%s)' % DEST)
L.execute('PLAYER.x = 0.09; AetherLedger_Travel.Update()')       # a few steps the wrong way
expect("a few yards off: no re-plan", L.eval('#REPLANS'), 0)
L.execute('PLAYER.x = 0.06; AetherLedger_Travel.Update()')       # 240 yd past the closest to Ann
expect("wandered 200+ yards farther from the step: planned again", L.eval('REPLANS[1]'), "replan: wandered off")
expect("...the window stays open", L.eval(W + '.shown'), True)
L.execute('REPLANS = {}; AetherLedger_Travel.Update()')
expect("...and the new plan starts from here (no loop)", L.eval('#REPLANS'), 0)

# a faster way from here turns up (a flight master learned on the way)
L.execute('REPLANS = {}; NOW = 100; PLAYER.x = 0.50; AetherLedger_Travel.Start(%s)' % DEST)
L.execute('NOW = 115; AetherLedger_Travel.Update()')
expect("on the route, 15 s later: no re-plan", L.eval('#REPLANS'), 0)
L.execute('FMS[3] = {name="Cid", map=101, x=0.50, y=0.50, known=true}; NOW = 130; AetherLedger_Travel.Update()')
expect("a much faster way from here: planned again", L.eval('REPLANS[1]'), "replan: faster from here")
L.execute('NOW = 131; AetherLedger_Travel.Update()')
expect("...not checked again for 10 s", L.eval('#REPLANS'), 1)
L.execute('FMS[3] = nil')

# in the air: no same-continent re-plan until you land
L.execute('REPLANS = {}; NOW = 200; PLAYER.x = 0.12; AetherLedger_Travel.Start(%s)' % DEST)
L.execute('TAXI = true; PLAYER.x = 0.60; NOW = 260; AetherLedger_Travel.Update(); TAXI = false')
expect("flying the planned flight: no re-plan on the way", L.eval('#REPLANS'), 0)

# Dec 4: closing the directions takes their waypoint off the map
L.execute('REMOVED = nil; AetherCoords_API = AetherCoords_API or {}; AetherCoords_API.RemoveWaypoint = function(w) REMOVED = w end')
L.execute('AetherLedgerDB = AetherLedgerDB or {}; AetherLedgerDB.waypoint = "wp1"; AetherLedger_Travel.Close()')
expect("x: the directions' waypoint is removed", (L.eval('REMOVED'), L.eval('AetherLedgerDB.waypoint')), ("wp1", None))
expect("...and the window closes", L.eval(W + '.shown'), False)
L.execute('REMOVED = nil; AetherLedgerDB.waypoint = nil; AetherLedger_Travel.Close()')
expect("no waypoint of ours: nothing removed", L.eval('REMOVED'), None)
src = open('/home/claude/brand/AetherLedger/AetherLedger_Travel.lua').read()
# Dec 18 06:36: the X only hides the directions (the trip keeps going); End Trip ends them
expect("the window's x hides", 'close:SetScript("OnClick", function() AetherLedger_Travel.Hide() end)' in src, True)
expect("End Trip ends", 'win.endTrip:SetScript("OnClick", function() AetherLedger_Travel.End() end)' in src, True)
L.execute('REMOVED = nil; AetherLedgerDB.waypoint = "wp2"; NOW = 400; PLAYER.x = 0.12; AetherLedger_Travel.Start(%s)' % DEST)
expect("End Trip button shown while on the way", L.eval(W + '.endTrip.shown'), True)
L.execute('AetherLedger_Travel.Hide()')
expect("x: window hidden, trip still on, its waypoint stays", (L.eval(W + '.shown'), L.eval('AetherLedger_Travel.Current() ~= nil'), L.eval('REMOVED')), (False, True, None))
L.execute('REPLANS = {}; AetherLedger_Travel.Replan("test")')
expect("a re-plan to the same place stays hidden", (L.eval(W + '.shown'), L.eval('AetherLedger_Travel.IsHidden()')), (False, True))
expect("hidden: the tracker can offer Directions", (L.eval('AetherLedger_Travel.HasDirections()'), L.eval('AetherLedger_Travel.IsOpen()')), (True, False))
L.execute('AetherLedger_Travel.Reopen()')
expect("Directions (tracker): shown again, same trip", (L.eval(W + '.shown'), L.eval('AetherLedger_Travel.Current() ~= nil')), (True, True))
L.execute('AetherLedger_Travel.Hide(); AetherLedger_Travel.Start({ name = "Elsewhere", map = 102, x = 0.80, y = 0.50 })')
expect("hidden, then directions somewhere else: shown", L.eval(W + '.shown'), True)
L.execute('AetherLedger_Travel.End()')
# 06:38: "the directions window should remember the last set of requested directions"
# Dec 23 06:35: "end trip doesn't seem to work, it only hides the trip": no Directions on the tracker after it
expect("End Trip: trip over, waypoint removed, no Directions on the tracker", (L.eval('AetherLedger_Travel.Current()'), L.eval('REMOVED'), L.eval('AetherLedger_Travel.HasDirections()'), L.eval(W + '.shown')), (None, "wp2", False, False))
expect("... kept that way through a reload", L.eval('(function() for _, d in pairs(AetherLedgerDB.lastDir) do return d.ended end end)()'), True)
L.execute('AetherLedger_Travel.Reopen()')
expect("Hub's Directions, /ledger dir: still brings the last trip back", (L.eval('AetherLedger_Travel.Current() ~= nil'), L.eval(W + '.shown'), L.eval('AetherLedger_Travel.DestMap()')), (True, True, 102))
L.execute('AetherLedger_Travel.Hide()')
expect("... and hiding that one offers Directions again", L.eval('AetherLedger_Travel.HasDirections()'), True)
L.execute('AetherLedger_Travel.End()')
expect("arrival: within 40 yards", "local ARRIVED_YARDS = 40" in src, True)
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
