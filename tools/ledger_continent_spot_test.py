# A quest shown only on the continent's map (user's clip, Dec 24 07:20): from
# the Riverglades, directions for Nat Pagle, Angler Extreme said "Walk to ... in
# Eastern Kingdoms (57, 74)": no zone exits. Now: our own spot first, and a
# continent's spot becomes the zone's. Real map sizes, the real exits.
import re
src = open('ledger_goto_test.py').read()
exec(src[:src.index("ok = True")].replace("['AetherLedger/AetherLedger.lua'", "['AetherLedger/AetherLedger_Exits.lua', 'AetherLedger/AetherLedger.lua'"))
ok = True
def check(c, m):
    global ok; ok = ok and bool(c); print(("ok   " if c else "FAIL ") + m)
L.execute(r'''
-- map -> west, east, north, south edges in yards (the game's own numbers; the Riverglades' are made up)
R = { [1415]={16000,-19199.9,7466.6,-16000}, [1435]={-2222.9,-4516.7,-9620.8,-11150}, [1433]={-1570.8,-3741.7,-8575,-10022.9},
      [1430]={-833.3,-3333.3,-9866.7,-11533.3}, [1431]={833.3,-1866.7,-9716.7,-11516.7}, [1429]={1535.4,-1935.4,-7939.6,-10254.2},
      [2548]={-3700,-6700,-7600,-9600} }
N = { [1415]="Eastern Kingdoms", [1435]="Swamp of Sorrows", [1433]="Redridge Mountains", [1430]="Deadwind Pass", [1431]="Duskwood", [1429]="Elwynn Forest", [2548]="Riverglades", [947]="Azeroth" }
C_Map.GetMapInfo = function(m) if not N[m] then return nil end return { mapID = m, name = N[m], mapType = m == 947 and 1 or m == 1415 and 2 or 3, parentMapID = m == 947 and 0 or m == 1415 and 947 or 1415 } end
C_Map.GetWorldPosFromMapPos = function(m, v) local r = R[m]; if not r then return nil end return 0, CreateVector2D(r[3] + (r[4] - r[3]) * v.y, r[1] + (r[2] - r[1]) * v.x) end
C_Map.GetMapPosFromWorldPos = function(_, w, m) local r = R[m]; if not r then return nil end return m, CreateVector2D((w.y - r[1]) / (r[2] - r[1]), (w.x - r[3]) / (r[4] - r[3])) end
C_Map.GetMapChildrenInfo = function() local t = {} for m in pairs(R) do if m ~= 1415 then t[#t + 1] = C_Map.GetMapInfo(m) end end table.sort(t, function(a, b) return a.mapID < b.mapID end) return t end
UNDER = 1435; C_Map.GetMapInfoAtPosition = function() return UNDER and C_Map.GetMapInfo(UNDER) or C_Map.GetMapInfo(1415) end
PLAYER = { map = 2548, x = 0.651, y = 0.807 }
C_QuestLog.GetTitleForQuestID = function() return "Nat Pagle, Angler Extreme" end
SHOWN = { [1415] = { 0.572, 0.735 } }
C_QuestLog.GetQuestsOnMap = function(m) local s = SHOWN[m]; return s and { { questID = 6607, x = s[1], y = s[2] } } or {} end
AetherLedger_Zones[6607] = { 0, 1445 }; AetherLedger_Plan[6607] = { 0, 1435, 88.8, 73.2, 1445, 58.61, 60.06 }
REAL = AetherLedger_Travel.Start; AetherLedger_Travel.Start = function(d) D = d end
AetherCoords_API = { AddWaypoint = function(m, x, y) WPT = { map = m, x = x, y = y }; return WPT, true end, RemoveWaypoint = function() end }
AetherLedger_Travel_ForgetCrossings()
''')
def go(fn="AetherLedger_GoToQuest"):
    L.execute('D = nil; %s(6607)' % fn); return L.eval('D and D.map'), L.eval('D and math.floor(D.x * 1000 + 0.5) / 10'), L.eval('D and math.floor(D.y * 1000 + 0.5) / 10')
g = go(); check(g == (1435, 88.8, 73.2), "the user's case: Misty Reed Strand, not Eastern Kingdoms %s" % (g,))
check(L.eval('WPT.map') == 1435, "the star goes on the Swamp's map too")
# no spot of our own: the continent's becomes the zone's
L.execute('AetherLedger_Plan[6607] = nil')
g = go(); check(g[0] == 1435 and abs(g[1] - 83.3) < .5 and abs(g[2] - 10.5) < .8, "no data: the continent's spot, in the zone it's in %s" % (g,))
L.execute('UNDER = nil'); g = go(); check(g[0] == 1435, "the continent's map names no zone there (coast): still found %s" % (g,))
L.execute('SHOWN[1433] = { 0.5, 0.5 }; SHOWN[1435] = { 0.84, 0.11 }; UNDER = 1433'); g = go(); check(g[0] == 1435, "the zone that shows the quest beats a neighbor's name")
L.execute('SHOWN[1433], SHOWN[1435] = nil, nil; SHOWN[1415] = { 0.05, 0.05 }; UNDER = nil'); g = go(); check(g[0] == 1415, "out at sea: left as it was, no error")
L.execute('SHOWN = {}; C_QuestLog.GetNextWaypoint = function() return 1415, 0.572, 0.735 end; UNDER = 1435'); g = go(); check(g[0] == 1435, "the game's next waypoint on a continent: the zone's too")
g = go("AetherLedger_GoToTurnIn"); check(g[0] == 1435, "a hand-in given on the continent: the zone's too")
L.execute('C_QuestLog.GetNextWaypoint = nil; SHOWN = { [2548] = { 0.3, 0.4 }, [1415] = { 0.572, 0.735 } }; AetherLedger_Plan[6607] = { 0, 1435, 88.8, 73.2, 1445, 58.61, 60.06 }')
g = go(); check(g == (2548, 30.0, 40.0), "a quest in the zone you're in: that zone's marker, as before")
# the whole trip, with the addon's own exits
L.execute('SHOWN = { [1415] = { 0.572, 0.735 } }; AetherLedger_Travel.Start = REAL; AetherLedger_GoToQuest(6607)')
L.execute('T = {}; for _, r in ipairs(AetherLedgerTravel.rows or {}) do if r.text.shown then T[#T + 1] = r.text.text end end')
t = list(L.eval('T').values()); print("     " + "\n     ".join(re.sub(r'\|c........|\|r', '', str(q)) for q in t))
j = " ".join(map(str, t)); check(len(t) == 3 and "Deadwind" not in j and "Eastern Kingdoms" not in j and "Swamp of Sorrows" in j and "Redridge" in j, "the trip goes zone by zone")
# hidden with the X, then the quest's icon again (clip 07:28): the window comes back
L.execute('AetherLedger_Travel.Hide()'); check(not L.eval('AetherLedgerTravel.shown'), "the X hides the directions")
L.execute('AetherLedger_Travel.Replan("test")'); check(not L.eval('AetherLedgerTravel.shown'), "Ledger's own re-plan keeps them hidden")
L.execute('AetherLedger_GoToQuest(6607)'); check(L.eval('AetherLedgerTravel.shown') and not L.eval('AetherLedger_Travel.IsHidden()'), "clicking the quest again shows them")
print("ALL OK" if ok else "FAILED")
