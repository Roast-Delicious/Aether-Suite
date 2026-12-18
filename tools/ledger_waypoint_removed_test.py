# Taking a waypoint off yourself (user Dec 18 06:33-06:36): the destination's
# star ends the directions; a step's star moves them on to the next step.
import lupa.lua51 as l, sys
L = l.LuaRuntime(unpack_returned_tuples=True)
L.execute(r'''
OUT={}; print=function(m) OUT[#OUT+1]=tostring(m) end
local function Obj() return setmetatable({shown=true}, {__index=function(t,k)
  if k=="Show" then return function(s) s.shown=true end end
  if k=="Hide" then return function(s) s.shown=false end end
  if k=="IsShown" then return function(s) return s.shown end end
  if k=="CreateFontString" or k=="CreateTexture" then return function() return Obj() end end
  if k=="SetScript" then return function(s,n,f) s[n]=f end end
  if type(k)=="string" and k:match("^%u") then return function() end end
  return nil end}) end
CreateFrame=function(_, name) local o=Obj(); if name then _G[name]=o end; return o end
UIParent=Obj(); C_Timer={After=function() end}; GetTime=function() return 0 end
C_Map={GetMapInfo=function(m) return {name="Zone"..m} end}
UnitName=function() return "Roast" end; GetRealmName=function() return "" end
AetherDecorate=function() end; AetherClose=function() return Obj() end
CLEARED=0; AetherLedger_ClearWaypoints=function() CLEARED=CLEARED+1 end
REMOVED={}; AetherCoords_API={RemoveWaypoint=function(w) REMOVED[#REMOVED+1]=w end}
ENDED=0
''')
src = open('/home/claude/brand/AetherLedger/AetherLedger_Travel.lua').read()
src += '\nfunction TEST_Set(t, s) trip = t; stepWp = s end\nfunction TEST_Trip() return trip end\n'
L.execute(src)
L.execute('AetherLedger_Travel.OnEnd = function() ENDED = ENDED + 1 end')
ok = True
def expect(name, got, want):
    global ok
    g = got == want; ok = ok and g
    print(("ok   " if g else "FAIL ") + name + ("" if g else "  got %r want %r" % (got, want)))
SET = 'DEST={name="Gus",map=56,x=0.40,y=0.60}; STEP={map=56,x=0.10,y=0.20}; MINE={map=56,x=0.9,y=0.9}; TEST_Set({dest=DEST,steps={},at=1}, STEP); CLEARED=0; ENDED=0; REMOVED={}'
L.execute(SET)
expect("a star of yours the directions don't lead to: nothing", (L.eval('AetherLedger_Travel.WaypointRemoved(MINE)'), L.eval('TEST_Trip() ~= nil')), (False, True))
expect("the destination's star: directions end, Ledger's stars cleared",
       (L.eval('AetherLedger_Travel.WaypointRemoved({map=56,x=0.4001,y=0.5999})'), L.eval('TEST_Trip()'), L.eval('CLEARED'), L.eval('ENDED')), (True, None, 1, 1))
expect("it says so in chat", "directions stopped" in L.eval('OUT[#OUT]'), True)
# Dec 18 06:36: a step's star doesn't end them: on to the next step
L.execute(SET + '; TEST_Trip().steps = {{kind="walk"},{kind="fly"},{kind="walk"}}; AetherLedger_Travel.Update = function() UPD = true end')
expect("the step's star (flight master): directions go on to the next step",
       (L.eval('AetherLedger_Travel.WaypointRemoved(STEP)'), L.eval('TEST_Trip() ~= nil'), L.eval('TEST_Trip().at'), L.eval('CLEARED'), L.eval('UPD')), (True, True, 2, 0, True))
L.execute(SET)
expect("/way clear (all): directions end", (L.eval('AetherLedger_Travel.WaypointRemoved(nil)'), L.eval('TEST_Trip()')), (True, None))
# Dec 18 06:38: a waypoint you place yourself ends directions to somewhere else
L.execute(SET)
expect("you place a waypoint where the directions lead: they go on", (L.eval('AetherLedger_Travel.WaypointPlaced({map=56,x=0.40,y=0.60})'), L.eval('TEST_Trip() ~= nil')), (False, True))
expect("you place one somewhere else: the directions end, Ledger's stars go", (L.eval('AetherLedger_Travel.WaypointPlaced(MINE)'), L.eval('TEST_Trip()'), L.eval('CLEARED')), (True, None, 1))
expect("...and it says so", "ended" in L.eval('OUT[#OUT]'), True)
pf = open('/home/claude/brand/AetherPathfinder/AetherPathfinder.lua').read()
expect("Pathfinder's NPC waypoint (right-click an NPC) tells AetherLedger too", "pcall(AetherLedger_Travel.WaypointPlaced, wp)" in pf, True)
L.execute('TEST_Set(nil, nil)')
expect("no directions running: nothing", L.eval('AetherLedger_Travel.WaypointRemoved(nil)'), False)
print("ALL OK" if ok else "FAILED"); sys.exit(0 if ok else 1)
