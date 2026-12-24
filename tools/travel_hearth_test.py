# Hearthstone in directions (AetherLedger 1.19.0, user Dec 7 14:25-14:40,
# mockup B): a second route, "Walk and fly" | "Hearthstone", offered when
# hearthing beats the normal trip (not counting the wait), picked first when
# it's faster counting the wait; your inn's spot is learned by name.
# (harness from travel_replan_test) Directions re-plan when you leave the route (AetherLedger, Dec 4): the user,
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
  if k=="SetText" then return function(s,x) s.text=x end end
  if k=="GetText" then return function(s) return s.text end end
  if k=="GetStringHeight" or k=="GetStringWidth" or k=="GetWidth" or k=="GetHeight" then return function() return 14 end end
  if k=="CreateFontString" or k=="CreateTexture" then return function() return Obj() end end
  if type(k)=="string" and k:match("^%u") then return function() end end
  return nil end}) end
FRAMES={}; CreateFrame=function(_, name) local o=Obj(); FRAMES[#FRAMES+1]=o; if name then _G[name]=o end; o.RegisterEvent=function() end; o.SetScript=function(s,n,fn) s[n]=fn end; return o end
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

L.execute(r"""
BIND = "Duskhaven"; GetBindLocation = function() return BIND end
HAS = 1; GetItemCount = function(id) return id == 6948 and HAS or 0 end
CD = 0; GetItemCooldown = function(id) if CD > 0 then return NOW - (1800 - CD), 1800, 1 end return 0, 0, 1 end
SUB = ""; GetSubZoneText = function() return SUB end; GetZoneText = function() return NAMES[PLAYER.map] end
AetherPathfinder_Seed = { [102] = { {1, "Innkeeper Ivy", "Innkeeper", 135, 1, 0.95, 0.50} },
                          [201] = { {2, "Innkeeper Oz", "Innkeeper", 135, 1, 0.50, 0.50} } }
AetherLedgerDB = {}
C_Map.GetMapChildrenInfo = function(root) if root == 946 then return { { name = "Other Continent", mapID = 201 } } end return {} end
""")
L.execute(open('/home/claude/aether-suite/AetherLedger/AetherLedger_Travel.lua').read())
L.execute('REPLANS={}; AetherLedger_Travel.debug=function(m) REPLANS[#REPLANS+1]=m end')
ok = True
def expect(name, got, want):
    global ok; good = got == want; ok &= good
    print(("ok   " if good else "FAIL ") + name + ("" if good else "   got %r, want %r" % (got, want)))
W = 'AetherLedgerTravel'
DEST = '{ name = "Gus", map = 102, x = 0.92, y = 0.50 }'
def row(i): return L.eval(W + '.rows[%d] and %s.rows[%d].text.text' % (i, W, i))
def mark(i): return L.eval(W + '.rows[%d].mark.text' % i)
def tabs(): return L.eval(W + '.tabWalk.shown') and L.eval(W + '.tabHearth.shown')

# the inn isn't known yet: one route, no tabs
L.execute('NOW = 10000; PLAYER.map = 101; PLAYER.x = 0.10; AetherLedger_Travel.Start(%s)' % DEST)
expect("inn not known: no tabs", bool(tabs()), False)
expect("...the normal route", row(1).startswith("Go to Ann"), True)

# learned in a place with the inn's name: the innkeeper nearest you there
L.execute('PLAYER.map = 102; PLAYER.x = 0.93; SUB = "Duskhaven"; AetherLedger_Travel.LearnInn(); SUB = ""')
expect("learned: Duskhaven = Innkeeper Ivy's spot", (L.eval('AetherLedgerDB.innSpots.Duskhaven[1]'), L.eval('AetherLedgerDB.innSpots.Duskhaven[2]')), (102, 0.95))
L.execute('AetherLedgerDB.innSpots = {}; PLAYER.map = 101; PLAYER.x = 0.50; SUB = "Duskhaven"; AetherLedger_Travel.LearnInn(); SUB = ""')
expect("...not from far away (no innkeeper near)", L.eval('AetherLedgerDB.innSpots.Duskhaven'), None)
# set at the innkeeper (HEARTHSTONE_BOUND): where you stand
ev = [L.eval('FRAMES[%d]' % i) for i in range(1, L.eval('#FRAMES') + 1)]
ev = [f for f in ev if f['OnEvent']]
L.execute('PLAYER.map = 102; PLAYER.x = 0.95')
for f in ev: f['OnEvent'](f, "HEARTHSTONE_BOUND")
expect("HEARTHSTONE_BOUND: the spot you set it at", (L.eval('AetherLedgerDB.innSpots.Duskhaven[1]'), L.eval('AetherLedgerDB.innSpots.Duskhaven[2]')), (102, 0.95))

# stone ready, hearth much faster: two tabs, Hearthstone picked
L.execute('NOW = 10000; CD = 0; PLAYER.map = 101; PLAYER.x = 0.10; AetherLedger_Travel.Start(%s)' % DEST)
expect("ready and faster: two tabs", bool(tabs()), True)
expect("...the Hearthstone route first", row(1), "Use your Hearthstone: Duskhaven")
expect("...then the walk from the inn", row(2).startswith("Walk to Gus"), True)
expect("...tab names", (L.eval(W + '.tabWalk.name.text'), L.eval(W + '.tabHearth.name.text')), ("Walk and fly", "Hearthstone"))
expect("...extra says it's ready", L.eval(W + '.extra.text'), "Your Hearthstone is ready (cast 10 sec)")

# on cooldown (25 min): still offered, but the normal route is picked first
L.execute('CD = 1500; AetherLedger_Travel.Stop(); AetherLedger_Travel.Start(%s)' % DEST)
expect("on cooldown: still two tabs", bool(tabs()), True)
expect("...normal route first (faster counting the wait)", row(1).startswith("Go to Ann"), True)
expect("...the tab says how long", L.eval(W + '.tabHearth.time.text'), "about 1 min  ready in 25")
expect("...walk tab time", L.eval(W + '.tabWalk.time.text'), "about 11 min")  # flights now 1.4x the straight line (Dec 10)
# pick the Hearthstone tab
L.execute('AetherLedger_Travel.Choose("hearth")')
expect("picked Hearthstone: its route", row(1), "Use your Hearthstone: Duskhaven")
expect("...waiting line", L.eval(W + '.extra.text'), "Ready in 25 min (cast 10 sec)\nWaiting for your Hearthstone...")
L.execute('NOW = NOW + 15; AetherLedger_Travel.Update()')
expect("...waiting at the stone: no re-plan back", L.eval('#REPLANS'), 0)
# land at the inn
L.execute('PLAYER.map = 102; PLAYER.x = 0.95; AetherLedger_Travel.Update()')
expect("landed at the inn: on to the walk", (mark(1), mark(2)), ("", ">"))
L.execute('AetherLedger_Travel.Stop()')

# the choice stays through a re-plan
L.execute('REPLANS = {}; NOW = 10000; CD = 1500; PLAYER.map = 101; PLAYER.x = 0.10; AetherLedger_Travel.Start(%s)' % DEST)
L.execute('AetherLedger_Travel.Choose("hearth"); AetherLedger_Travel.Replan("test")')
expect("re-plan keeps the Hearthstone pick", row(1), "Use your Hearthstone: Duskhaven")
L.execute('AetherLedger_Travel.Choose("walk")')
expect("...and back to Walk and fly", row(1).startswith("Go to Ann"), True)
L.execute('AetherLedger_Travel.Stop()')

# an inn on another continent: hearthing there is the expected jump
L.execute('AetherLedgerDB.innSpots = { Duskhaven = { 201, 0.5, 0.5 } }')
L.execute('REPLANS = {}; CD = 0; PLAYER.map = 101; PLAYER.x = 0.10; AetherLedger_Travel.Start({ name = "Oz", map = 201, x = 0.52, y = 0.5 })')
expect("no boat there, but the inn is: Hearthstone only (no tabs)", (row(1), bool(tabs())), ("Use your Hearthstone: Duskhaven", False))
L.execute('PLAYER.map = 201; PLAYER.x = 0.5; AetherLedger_Travel.Update()')
expect("...landing on the other continent is no re-plan", L.eval('#REPLANS'), 0)
L.execute('AetherLedger_Travel.Stop(); AetherLedgerDB.innSpots = { Duskhaven = { 102, 0.95, 0.5 } }')

# not worth it (close to the destination anyway): no tabs
L.execute('PLAYER.map = 102; PLAYER.x = 0.90; AetherLedger_Travel.Start(%s)' % DEST)
expect("hearth not clearly faster: no tabs", bool(tabs()), False)
L.execute('AetherLedger_Travel.Stop()')
# no stone in your bags
L.execute('HAS = 0; PLAYER.map = 101; PLAYER.x = 0.10; AetherLedger_Travel.Start(%s); HAS = 1' % DEST)
expect("no Hearthstone in your bags: no tabs", bool(tabs()), False)
L.execute('AetherLedger_Travel.Stop()')
# switched off (/ledger hearth off)
L.execute('AetherLedgerDB.hearth = false; AetherLedger_Travel.Start(%s)' % DEST)
expect("switched off: no tabs", bool(tabs()), False)
L.execute('AetherLedgerDB.hearth = nil; AetherLedger_Travel.Stop()')
# a minute or so saved isn't worth the stone (user's shot, Dec 24 07:32: 14 min by
# air or 13 with the Hearthstone): still a tab, but the normal route is picked
L.execute('AetherLedgerDB.innSpots = { Duskhaven = { 102, 0.95, 0.5 } }; CD = 0; PLAYER.map = 101; PLAYER.x = 0.10; AetherLedger_Travel.HEARTH_SAVES = 1e5; AetherLedger_Travel.Start(%s)' % DEST)
expect("saves too little: both tabs, the normal route first", (bool(tabs()), row(1).startswith("Go to Ann")), (True, True))
L.execute('AetherLedger_Travel.Stop(); AetherLedger_Travel.HEARTH_SAVES = 180')
# a capital: its own innkeeper, nothing to learn
L.execute('AetherLedgerDB.innSpots = {}; BIND = "Other Continent"')
expect("bind named like a city map: its innkeeper", L.eval('AetherLedger_Travel.BindSpot() and AetherLedger_Travel.BindSpot().name'), "Other Continent")
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
