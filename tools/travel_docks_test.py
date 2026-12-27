# The run to a dock or zeppelin tower is measured like any other (user, Dec 27
# 13:35, a level 14 at the Southern Gold Road: directions to Loch Modan went
# through Thousand Needles and Tanaris to Steamwheedle Port: "wouldn't it be
# faster to take the zeppelin to UC?"). Plan and Trip left out the dock's map,
# so that run was a straight line with no danger in it. Real zone sizes (yards:
# west edge, north edge, width, height); Riverglades worked out from its crossings.
import lupa.lua51 as l, sys, re
L = l.LuaRuntime(unpack_returned_tuples=True)
src = open('/home/claude/brand/AetherLedger/AetherLedger_Travel.lua').read() if len(sys.argv) < 2 else open(sys.argv[1]).read()
setup = open(__file__.rsplit('/', 1)[0] + '/travel_level_test.py').read()
L.execute(setup.split("L.execute(r'''", 1)[1].split("''')", 1)[0])      # the same stand-ins for the game
L.execute(r'''
Z = { -- continent, west, north, width, height, name, lowest and highest level
 [1413]={1,2622.9,1612.5,10133.3,6756.3,"The Barrens",10,25}, [1411]={1,-1962.5,1808.3,5287.5,3525,"Durotar",5,10}, [1454]={1,-3680.6,2273.9,1402.6,935.4,"Orgrimmar"},
 [1441]={1,-433.3,-3966.7,4400,2933.3,"Thousand Needles",24,35}, [1446]={1,-218.8,-5875,6900,4600,"Tanaris",40,50}, [1445]={1,-975,-2033.3,5250,3500,"Dustwallow Marsh",36,43},
 [1420]={0,3033.3,3837.5,4518.8,3012.5,"Tirisfal Glades",5,12}, [1458]={0,873.2,1877.9,959.4,640.1,"Undercity"}, [1421]={0,3450,1666.7,4200,2800,"Silverpine Forest",10,20}, [1424]={0,1066.7,400,3200,2133.3,"Hillsbrad Foothills",20,31},
 [1417]={0,-866.7,-133.3,3600,2400,"Arathi Highlands",30,40}, [1437]={0,-389.6,-2147.9,4135.4,2756.3,"Wetlands",20,30}, [1432]={0,-1993.8,-4487.5,2758.3,1839.6,"Loch Modan",10,18},
 [1418]={0,-2079.2,-5889.6,2487.5,1658.3,"Badlands",36,45}, [1434]={0,2220.8,-11168.8,6381.3,4254.2,"Stranglethorn Vale",30,44}, [1433]={0,-1570.8,-8575,2170.8,1447.9,"Redridge Mountains",15,25},
 [1431]={0,833.3,-9716.7,2700,1800,"Duskwood",19,30}, [1429]={0,1535.4,-7939.6,3470.8,2314.6,"Elwynn Forest",5,10}, [1436]={0,3016.7,-9400,3500,2333.3,"Westfall",9,18}, [1428]={0,-266.7,-7031.2,2929.2,1952.1,"Burning Steppes",50,59},
 [1427]={0,-322.9,-6100,2231.2,1487.5,"Searing Gorge",43,48}, [1426]={0,1802.1,-3877.1,4925,3283.3,"Dun Morogh",4,12}, [2548]={0,-1714,-6415,5250,3400,"Riverglades",36,44} }
C_Map.GetMapInfo = function(m) return { name = Z[m] and Z[m][6] or ("Zone" .. m), mapType = 3, parentMapID = 947 } end
C_Map.GetWorldPosFromMapPos = function(m, v) local z = Z[m]; if z then return z[1], { x = z[3] - v.y * z[5], y = z[2] - v.x * z[4] } end end
C_Map.GetMapChildrenInfo = function() return { { name = "Riverglades", mapID = 2548 } } end
AetherCoords_API.ZoneLevels = function(m) local z = Z[m]; if z and z[7] then return z[7], z[8] end end
LVL = 14; UnitLevel = function() return LVL end; PLAYER = { map = 1413, x = 0.461, y = 0.744 }; FMS = {}''')
L.execute(open('/home/claude/brand/AetherLedger/AetherLedger_Exits.lua').read()); L.execute(src)
L.execute('''function TEXTS() local o = {} for i, r in ipairs(AetherLedgerTravel.rows or {}) do if r.text.shown then o[#o+1] = r.text.text end end return table.concat(o, "\\n") end
function GO() AetherLedger_Travel.Stop(); AetherLedger_Travel.Start({ name = "Turn in: Wet Job", map = 1432, x = 0.49, y = 0.13 }); return TEXTS() end''')
ok = True
def expect(name, got, want):
    global ok; good = got == want; ok &= good
    print(("ok   " if good else "FAIL ") + name + ("" if good else "   got %r, want %r" % (got, want)))
def trip(): return L.eval('(function() local t, w, k = AetherLedger_Travel.Trip(nil, { map = 1432, x = 0.49, y = 0.13 }); return ("%.0f min, %s, risk %d"):format(t / 60, w, (k or 0) / 1e6) end)()')
t = L.eval('GO()'); print(t); print('   ', trip())
expect("level 14, the Barrens to Loch Modan: the zeppelin to Undercity", ("zeppelin to Undercity" in t, "Tanaris" in t), (True, False))
L.execute('AetherLedger_Travel.Choose("risk")'); r = L.eval('TEXTS()'); tab = lambda n: L.eval('(function() local b = AetherLedgerTravel.tab%s; return b.name.text .. " | " .. b.time.text .. " | " .. b.note.text end)()' % n)
print('   ', tab('Walk')); print('   ', tab('Risk'))
expect("...and the shorter way through Tanaris is there to pick, as Risk it", ("Tanaris" in r, tab('Risk').startswith("Risk it")), (True, True))
L.execute('LVL = 60'); t60 = L.eval('GO()'); print('   ', trip()); expect("level 60: nothing's too high, so the shortest way, the Steamwheedle boat", "boat to Powderfuse" in t60, True)
L.execute('LVL = 14; FMS = { { name = "Devrak", map = 1413, x = 0.515, y = 0.3034 }, { name = "Doras", map = 1454, x = 0.451, y = 0.639 }, { name = "Omusa", map = 1413, x = 0.4445, y = 0.5915 } }')
t = L.eval('GO()'); print(t); print('   ', trip())
expect("knowing flights: still the zeppelin", "zeppelin to Undercity" in t, True)
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
