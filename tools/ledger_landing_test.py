# AetherLedger 1.20.3 (Dec 9): where a flight lands = the known flight master
# with the SHORTEST RUN to the destination, the run along the zone crossings
# (user 06:31: "run duration I meant"). Flight length only breaks near-ties.
# Earlier rule (1.8.5, Nov 25 Desolace/Thunder Bluff) is now covered by
# measuring the run along the crossings.
import lupa, sys
src = open('/home/claude/brand/AetherLedger/AetherLedger_Travel.lua').read()
part = src[src.index('local function Dist('):src.index('local DIRS')] + src[src.index('local function Nearest('):src.index('-- ZONE EXITS (user')]
L = lupa.LuaRuntime(unpack_returned_tuples=True)
L.execute('''
GroundSpeed = function() return 7 end
WALK_DETOUR, FLY_SPEED, TAXI_SECONDS, FLY_RATIO, FLY_DETOUR = 1.3, 25, 20, 0.95, 1.4
RUNS = {}   -- [flight master or "start"] = yards on foot along the crossings; else straight
''' + part + '''
RunYards = function(a, am, b, bm)
    for k, v in pairs(RUNS) do if k.w == a then return v end end
    return Dist(a, b)
end
LANDING = Landing; LANDLEG = LandLeg; FLIGHTTIME = FlightTime
FLIGHTSTARTED = FlightStarted; FLIGHTENDED = FlightEnded
''')
ok = True
def expect(label, got, want):
    global ok; good = got == want; ok &= good
    print(("ok   " if good else "FAIL ") + label + ("" if good else "   got %r, want %r" % (got, want)))
L.execute('''
-- Wolves at Our Heels: Lars on Duskwood's western edge (yards, made-up axes)
SW     = { name = "Dungar", map = 1453, w = { inst = 0, x = 3000, y = 0 } }
SH     = { name = "Thor",   map = 1436, w = { inst = 0, x = 0,    y = 400 } }
DS     = { name = "Felicia", map = 1431, w = { inst = 0, x = 0,   y = -1900 } }
LARS   = { inst = 0, x = 0, y = -700 }
RUNS[SH] = 1100; RUNS[DS] = 1200    -- straight lines (overridden per test)
''')
L.execute('RUNS = {}; RUNS[SH] = 714; RUNS[DS] = 1895')
f, yards, alt, _ = L.eval('LANDING({ SW, SH, DS }, LARS, 1431, SW)')
expect("Wolves at Our Heels: Sentinel Hill (700 yd run) over Darkshire (1,900, same zone)", f.name, "Thor")
expect("...its run is reported", yards, 714)
expect("...and Darkshire is the runner-up", alt.f.name, "Felicia")
L.execute('RUNS = {}; RUNS[SH] = 4000; RUNS[DS] = 1400')
expect("a landing that's close in a straight line but a long run around the mountains loses",
       L.eval('LANDING({ SW, SH, DS }, LARS, 1431, SW).name'), "Felicia")
L.execute('RUNS = {}; RUNS[SH] = 760; RUNS[DS] = 714')
expect("near-tie on the run (under 30 s apart): the shorter flight wins",
       L.eval('LANDING({ SW, SH, DS }, LARS, 1431, SW).name'), "Thor")
L.execute('RUNS = {}; RUNS[SH] = 1400; RUNS[DS] = 714')
expect("clearly shorter run wins even with a longer flight", L.eval('LANDING({ SW, SH, DS }, LARS, 1431, SW).name'), "Felicia")
L.execute('RUNS = {}; RUNS[SW] = 10; RUNS[SH] = 714; RUNS[DS] = 1895')
expect("the flight master you start from is never the landing", L.eval('LANDING({ SW, SH, DS }, LARS, 1431, SW).name'), "Thor")
expect("no other flight master known: no landing", L.eval('LANDING({ SW }, LARS, 1431, SW)'), None)
L.execute('OTHER = { name = "Far", map = 1, w = { inst = 1, x = 0, y = 0 } }')
expect("flight masters on another continent are skipped", L.eval('LANDING({ SW, OTHER }, LARS, 1431, SW)'), None)
# LandLeg: fly or walk
L.execute('RUNS = {}; RUNS[SH] = 714; RUNS[DS] = 1895')
t, fs, toFs, ft, alt, run, _ = L.eval('LANDLEG({ inst = 0, x = 3000, y = 10 }, LARS, { SW, SH, DS }, 1431, 1453)')
expect("from Stormwind's flight master: fly, landing Sentinel Hill", (fs.name, ft.name), ("Dungar", "Thor"))
r = L.eval('LANDLEG({ inst = 0, x = 0, y = -600 }, LARS, { SW, SH, DS }, 1431, 1431)')
expect("already 100 yd from Lars: just run", r if not isinstance(r, tuple) else r[1], r if not isinstance(r, tuple) else None)
# Flight times (Dec 10): straight line x1.4 until you've flown it, then the timed one
L.execute('AetherLedgerDB = nil')
t, learned = L.eval('FLIGHTTIME(SW, SH)')
expect("an untaken flight is an estimate: straight line x1.4 plus take-off", (round(t), learned), (round(20 + 3026.5 * 1.4 / 25), False))
L.execute('AetherLedgerDB = { flightTimes = { ["Dungar>Thor"] = 170 } }')
expect("a flight you've taken uses its timed seconds", tuple(L.eval('FLIGHTTIME(SW, SH)')), (170, True))
expect("...in that direction only", L.eval('select(2, FLIGHTTIME(SH, SW))'), False)

# Timing a flight (Ledger 1.28.4, cleanup Dec 22: "fs, d = here and
# Nearest(...)" kept only the first value, so no flight was ever timed)
L.execute('''AetherLedgerDB = nil; NOW = 1000; GetTime = function() return NOW end
KnownFlights = function() return { SW, SH, DS } end
HERE = { inst = 0, x = 3010, y = 5 }; PlayerWorld = function() return HERE end
FLIGHTSTARTED(); NOW = 1180; HERE = { inst = 0, x = 5, y = 395 }; FLIGHTENDED()''')
expect("a flight you take is timed and remembered (Dungar>Thor)", L.eval('AetherLedgerDB and AetherLedgerDB.flightTimes and AetherLedgerDB.flightTimes["Dungar>Thor"]'), 190)
expect("...and used from then on", tuple(L.eval('FLIGHTTIME(SW, SH)')), (190, True))

print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
