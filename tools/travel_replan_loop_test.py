# Dec 14 13:24 (user, standing in Stormwind with directions to the Tome of the
# Cabal turn-in in Ironforge 74.2, 9.4): "AetherCoords: Waypoint removed /
# added: Flight master: Dungar Longdrink" over and over; debug said "replan:
# faster from here" every 10 s. Plan put the tram's Ironforge end on Dun
# Morogh's map (a walk out the gate and back in, so it flew); the 10 s check
# measured straight across (the tram looked far faster). Now: the tram dock is
# on the Ironforge map, both measure the same way, a "faster" plan that comes
# out the same stops the checks, and the same step waypoint is kept.
import lupa.lua51 as l, sys
L = l.LuaRuntime(unpack_returned_tuples=True)
src = open('/home/claude/tools/travel_replan_test.py').read()
L.execute(src[src.index("L.execute(r'''") + len("L.execute(r'''"):src.index("''')")])
L.execute(r'''
-- continent 0; map -> continent, north, west, size (yards): Ironforge sits
-- inside Dun Morogh (IF 0-1 = DM 0.45-0.65 / 0.25-0.45)
WORLD={[1453]={0,-8400,900,1600},[1455]={0,-4700,-1300,600},[1426]={0,-5450,-650,3000}}
NAMES={[1453]="Stormwind City",[1455]="Ironforge",[1426]="Dun Morogh"}
LVL=30; UnitLevel=function() return LVL end
FMS={ {name="Dungar Longdrink", map=1453, x=0.711, y=0.724, known=true}, {name="Gryth Thurden", map=1455, x=0.555, y=0.477, known=true} }
ADDED, REMOVED = 0, 0
AetherCoords_API = { AddWaypoint = function(m, x, y, note) ADDED = ADDED + 1; return { map = m, x = x, y = y, note = note }, true end,
                     RemoveWaypoint = function() REMOVED = REMOVED + 1 end }
''')
L.execute(open('/home/claude/aether-suite/AetherLedger/AetherLedger_Exits.lua').read())
L.execute(open('/home/claude/aether-suite/AetherLedger/AetherLedger_Travel.lua').read())
L.execute('REPLANS={}; AetherLedger_Travel.debug=function(m) REPLANS[#REPLANS+1]=m end')
ok = True
def expect(name, got, want):
    global ok; good = got == want; ok &= good
    print(("ok   " if good else "FAIL ") + name + ("" if good else "   got %r, want %r" % (got, want)))
L.execute('''NOW=0; PLAYER={map=1453,x=0.616,y=0.705}
AetherLedger_Travel.Start({ name = "Turn in: Tome of the Cabal", map = 1455, x = 0.742, y = 0.094 })''')
L.execute('''function TEXTS() local o = {} for i, r in ipairs(AetherLedgerTravel.rows or {}) do if r.text.shown then o[#o+1] = r.text.text end end return o end''')
expect("the tram (its Ironforge end is in Tinker Town, a short walk to 74, 9)", list(L.eval('TEXTS()').values())[:2],
       ["Go to the Deeprun Tram in Stormwind's Dwarven District (Stormwind City 70, 30)", "Take the tram to Ironforge"])
for i in range(1, 13): L.execute('NOW=%d; AetherLedger_Travel.Update()' % (i * 11))
expect("standing in Stormwind for 2 min: no re-plans", list(L.eval('REPLANS').values()), [])
expect("...one step waypoint added, none removed", (L.eval('ADDED'), L.eval('REMOVED')), (1, 0))
# the "faster" check can still disagree some other way: it plans again once, then
# stops (a flight plan: no tram for this character)
L.execute('''UnitFactionGroup = function() return "Horde" end; REPLANS={}; ADDED, REMOVED = 0, 0; AetherLedger_Travel.Stop(); ADDED, REMOVED = 0, 0
AetherLedger_Travel.Start({ name = "Turn in: Tome of the Cabal", map = 1455, x = 0.742, y = 0.094 })
local real = AetherLedger_Travel.Trip
AetherLedger_Travel.Trip = function(...) local t = real(...); return t and t * 0.1 end''')
for i in range(13, 25): L.execute('NOW=%d; AetherLedger_Travel.Update()' % (i * 11))
expect("estimates that disagree: one re-plan, then no loop", list(L.eval('REPLANS').values()), ["replan: faster from here"])
expect("...the same waypoint is kept through it (no remove/add)", (L.eval('ADDED'), L.eval('REMOVED')), (1, 0))
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
