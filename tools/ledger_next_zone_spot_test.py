# A quest in the next zone, shown on the map you're on (user Dec 30 12:49, Toast
# at the Crossroads): Apothecary Zamah is in Thunder Bluff, but her spot came as
# "The Barrens (23, 39)", so the directions were one long walk over the
# mountains and no exit was marked. Real map sizes, the real exits.
src = open('ledger_continent_spot_test.py').read()
exec(src[:src.index("def go(")])
L.execute(r'''
-- west, east, north, south edges in yards; Mulgore's is Forever's bigger map (6154 x 4102), placed by the user's walked crossings
R = { [1414]={17066.6,-19733.2,12799.9,-11733.3}, [1411]={-1962.5,-7250,1808.3,-1716.7}, [1413]={2622.9,-7510.4,1612.5,-5143.8}, [1442]={3245.8,-1637.5,2916.7,-339.6},
      [1456]={516.7,-527.1,-850,-1545.8}, [1412]={2473.3,-3680.7,267.5,-3834.5}, [1440]={1700,-4066.7,4672.9,829.2}, [1441]={-433.3,-4833.3,-3966.7,-6900} }
N = { [1414]="Kalimdor", [1411]="Durotar", [1413]="The Barrens", [1442]="Stonetalon Mountains", [1456]="Thunder Bluff", [1412]="Mulgore", [1440]="Ashenvale", [1441]="Thousand Needles", [947]="Azeroth" }
C_Map.GetMapInfo = function(m) if not N[m] then return nil end return { mapID = m, name = N[m], mapType = m == 947 and 1 or m == 1414 and 2 or 3, parentMapID = m == 947 and 0 or m == 1414 and 947 or 1414 } end
C_Map.GetWorldPosFromMapPos = function(m, v) local r = R[m]; if not r then return nil end return 1, CreateVector2D(r[3] + (r[4] - r[3]) * v.y, r[1] + (r[2] - r[1]) * v.x) end
UNDER = 1412; C_Map.GetMapInfoAtPosition = function() return C_Map.GetMapInfo(UNDER) end
PLAYER = { map = 1413, x = 0.513, y = 0.333 }; SHOWN = { [1413] = { 0.2313, 0.386 } }
C_QuestLog.GetTitleForQuestID = function() return "Apothecary Zamah" end
C_QuestLog.GetQuestsOnMap = function(m) local s = SHOWN[m]; return s and { { questID = 853, x = s[1], y = s[2] } } or {} end
C_Map.GetBestMapForUnit = function() return PLAYER.map end; C_Map.GetPlayerMapPosition = function(m) return CreateVector2D(PLAYER.x, PLAYER.y) end
AetherLedger_Zones[853] = { 1413, 1456 }; AetherLedger_Plan[853] = { 0, 0, 0, 0, 1456, 22.81, 20.89 }; AetherLedgerDB = AetherLedgerDB or {}; AetherLedgerDB.crossings = nil
AetherLedger_Travel_ForgetCrossings()''')
def go(q=853, fn="AetherLedger_GoToTurnIn"):
    L.execute('D = nil; %s(%d)' % (fn, q)); return L.eval('D and D.map'), L.eval('D and math.floor(D.x * 1000 + 0.5) / 10'), L.eval('D and math.floor(D.y * 1000 + 0.5) / 10')
g = go(); check(g == (1456, 22.8, 20.9), "the user's case: Zamah is in Thunder Bluff, not the Barrens %s" % (g,))
check(L.eval('WPT.map') == 1456, "her star goes on Thunder Bluff's map")
L.execute('AetherLedger_Zones[853] = { 1413, 1412 }; AetherLedger_Plan[853] = nil'); g = go()
check(g[0] == 1412 and 30 < g[1] < 45 and 25 < g[2] < 40, "no spot of our own, but it's handed in in Mulgore: Mulgore's map %s" % (g,))
L.execute('UNDER = 1413'); g = go(); check(g[0] == 1413, "...but not when the continent's map says that spot is the Barrens")
L.execute('UNDER = 1412; AetherLedger_Zones[853] = nil'); g = go(); check(g[0] == 1413, "nothing known about the quest: left as it was")
L.execute('AetherLedger_Zones[853] = { 1413, 1413 }; AetherLedger_Plan[853] = { 0, 0, 0, 0, 1413, 51.4, 30.1 }; SHOWN[1413] = { .51, .30 }'); g = go(); check(g == (1413, 51, 30), "a quest in your own zone: untouched %s" % (g,))
# the whole way there, with the real exits
L.execute('AetherLedger_Zones[853] = { 1413, 1456 }; AetherLedger_Plan[853] = { 0, 0, 0, 0, 1456, 22.81, 20.89 }; SHOWN[1413] = { 0.2313, 0.386 }; AetherLedger_Travel.Start = REAL')
def path(m, x, y, tm, tx, ty):
    return L.eval('''(function() local T = AetherLedger_Travel; local function W(m, x, y) local i, p = C_Map.GetWorldPosFromMapPos(m, CreateVector2D(x / 100, y / 100)); return { inst = i, x = p.x, y = p.y } end
      local s, yards = AetherLedger_Travel_ExitPath(W(%s, %s, %s), %s, W(%s, %s, %s), %s); local o = {}; for _, c in ipairs(s or {}) do o[#o + 1] = N[math.floor(c.from)] .. " > " .. N[math.floor(c.to)] .. (c.w and "" or " open") end return table.concat(o, ", ") .. " | " .. math.floor(yards or 0) end)()''' % (m, x, y, m, tm, tx, ty, tm))
p1 = path(1413, 51.3, 33.3, 1456, 22.81, 20.89); print('     Crossroads: ' + p1); check("> Mulgore" in p1 and p1.split(" |")[0].endswith("Mulgore > Thunder Bluff"), "from the Crossroads: out of the Barrens, through Mulgore, up to Thunder Bluff")
p2 = path(1413, 45, 60, 1412, 47, 60); print('     Taurajo: ' + p2); check(p2.startswith("The Barrens > Mulgore |"), "from Camp Taurajo: straight into Mulgore")
p3 = path(1412, 47, 60, 1413, 44.5, 59.1); check(p3.startswith("Mulgore > The Barrens |"), "...and back out")
W = lambda m, x, y: L.eval('(function() local _, p = C_Map.GetWorldPosFromMapPos(%d, CreateVector2D(%f, %f)); return p.x * 1e6 + p.y end)()' % (m, x / 100, y / 100)) and [L.eval('(select(2, C_Map.GetWorldPosFromMapPos(%d, CreateVector2D(%f, %f)))).%s' % (m, x / 100, y / 100, k)) for k in 'xy']
far = 0
for c in L.eval('AetherLedger_Exits').values():
    if 1412 in (c[1], c[4]) and c[5]: a, b = W(c[1], c[2], c[3]), W(c[4], c[5], c[6]); far = max(far, ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** .5)
check(far < 25, "Mulgore's crossings: both sides are the same place on Forever's map (%.0f yd at most)" % far)
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
