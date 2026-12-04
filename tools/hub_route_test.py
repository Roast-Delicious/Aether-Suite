# AetherHub 1.16.4 (Nov 28): Quests & Mobs "Your route" band (design A) fed
# by AetherLedger's planner. Hub mock from hub_pages_test; synthetic quests.
src = open('hub_pages_test.py').read()
pre = src.split("L.execute('wipe = wipe")[0]
exec(pre)
L.execute('wipe = wipe or function(t) for k in pairs(t) do t[k] = nil end return t end')
L.execute(r'''
UnitLevel=function() return 17 end; UnitFactionGroup=function() return "Alliance" end
UnitRace=function() return "Human","Human",1 end; UnitXP=function() return 0 end; UnitXPMax=function() return 100 end
WORLD[101]={1,0,0,4000}; NAMES[101]="Zone A"
C_Map.GetMapInfo=function(m) return {name=NAMES[m] or ("Zone"..m), mapType=3, parentMapID=1414} end
PLAYER={map=101,x=0.5,y=0.5}
GetQuestsCompleted=function() return {} end
GetNumQuestLogEntries=function() return 0 end
AetherLedger_Data = {
 [1]={"Here One",14,17,101,50.0,50.0,"Gus","A",0,0,17,1},[2]={"Here Two",14,17,101,51.0,50.5,"Gus","A",0,0,17,1},
 [3]={"East A",14,17,101,80.0,50.0,"Ena","A",0,0,17,1},[4]={"East B",14,17,101,80.5,50.0,"Ena","A",0,0,17,1},
 [5]={"East C",14,18,101,80.0,51.0,"Ena","A",0,0,18,1},
 [9]={"Moonglow Vest",12,18,101,60,60,"Lotherias","A",0,0,18,1,nil,nil,nil,"p",165,90},[7]={"East Elite",14,19,101,80.2,50.2,"Ena","A",0,0,19,1},
}
AetherLedger_Plan = { [7]={1,101,82,52,101,80.2,50.2} }
AetherLedger_Zones = {}
''')
for f in ['AetherLedger/AetherLedger.lua', 'AetherLedger/AetherLedger_Travel.lua', 'AetherLedger/AetherLedger_Planner.lua']:
    L.execute(open('/home/claude/brand/' + f).read())
L.execute('AetherHubDB = AetherHubDB or {}; AetherHubDB.open = setmetatable({}, { __index = function() return true end })')  # every fold open
L.execute(open('/home/claude/brand/AetherHub/AetherHub.lua').read().replace('local ADDON_NAME = ...', 'local ADDON_NAME = "AetherHub"')); L.execute(open('/home/claude/brand/AetherHub/AetherHub_Pages.lua').read())
L.execute('for _,o in ipairs(FR) do if rawget(o,"ev") and o.ev.ADDON_LOADED and rawget(o,"OnEvent") and o.ev.PLAYER_LOGIN and not o.ev.QUEST_TURNED_IN then HUBEV=o end end; HUBEV.OnEvent(HUBEV,"ADDON_LOADED","AetherHub"); HUBEV.OnEvent(HUBEV,"PLAYER_LOGIN")')
L.execute('AetherHub_Toggle("Quests")')
L.execute('function FIND(text) for _,o in ipairs(FR) do if rawget(o,"text")==text then return o end end end')
ok = True
def check(c, m):
    global ok
    print(("ok   " if c else "FAIL ") + m); ok = ok and c
texts = [t for t in L.eval('ALLTEXT').values() if isinstance(t, str)]
check(not any("hit an error" in t for t in texts), "Quests page builds without an error")
check("Hide your route" in texts, "fold: Your route (open)")
check("Pick a zone" not in texts, "Pick a zone is gone")
check(any("Gus" in t and "you're here" in t for t in texts), "stop 1: Gus (you're here)")
check(any("Ena" in t and "Zone A" in t for t in texts), "stop 2: Ena, in Zone A")
check("Order:" in texts and "Nearest" in texts and "Most Quests" in texts, "Dec 4: the order switch (Nearest / Most Quests)")
check(any("1 elite" in t for t in texts), "elite counted on a step")
check(any("From here:" in t and "Walk" in t and "min" in t for t in texts), "each stop: its trip from here")
check("Plan Again" in texts and "Levels are estimates" in texts, "Plan Again + estimate note")
L.execute('for _,o in ipairs(FR) do if rawget(o,"text")=="Go" and rawget(o,"stop") and o.shown then GOB=o end end')
check(L.eval('GOB ~= nil and GOB.stop') == 2, "Go button on the first stop away (stop 2)")
L.execute('WP=nil; AetherCoords_API={AddWaypoint=function(m,x,y,n) WP={m,x,y,n}; return WP end, RemoveWaypoint=function() end}')
L.execute('rawget(GOB,"OnClick")(GOB)')
check(L.eval('WP and WP[4]') == "Quests: Ena", "Go -> waypoint on Ena")
texts = [t for t in L.eval('ALLTEXT').values() if isinstance(t, str)]
check("Hide class & profession quests" in texts, "fold: Class & profession quests (open)")
check(any("Moonglow Vest" in t and "Leatherworking" in t for t in texts), "row: Moonglow Vest + Leatherworking")
check(any(t.startswith("Lotherias, ") for t in texts), "row: giver and place")
check("Details" in texts and "Zone details" not in texts, "Zone details renamed Details")
check(not any("To pick up in" in t for t in texts), "Details no longer lists a zone's quests")
# route markers (Nov 30 17:18): Ledger hands its stops to AetherCoords
L.execute('ROUTE=nil; AetherCoords_API.SetRoute=function(l) ROUTE=l end; AetherLedger_API.PlanAgain()')
names = [L.eval('ROUTE[%d].name' % i) for i in range(1, (L.eval('#ROUTE') or 0) + 1)]
check(len(names) >= 2 and "Gus" in names[0] and "Ena" in names[1], "markers: the route's stops, in order: %s" % names)
check(all(L.eval('ROUTE[%d].map ~= nil and ROUTE[%d].x ~= nil and type(ROUTE[%d].go) == "function"' % (i, i, i)) for i in range(1, len(names) + 1)), "markers: each with a map spot and a Go")
L.execute('WP=nil; ROUTE[2].go()')
check(L.eval('WP and WP[4]') == "Quests: Ena", "marker 2 clicked -> Go on Ena")
L.execute('SlashCmdList.AETHERLEDGER("markers off")')
check(L.eval('#ROUTE') == 0 and L.eval('AetherLedgerDB.routeMarkers') is False, "/ledger markers off clears them")
L.execute('SlashCmdList.AETHERLEDGER("markers on")')
check(L.eval('#ROUTE') >= 2, "/ledger markers on puts them back")
check(L.eval('FIND("Number your quest stops on the map")') is not None or "Number your quest stops on the map" in [t for t in L.eval('ALLTEXT').values() if isinstance(t, str)], "Hub: the markers switch on Quests & Mobs")
# Not now (Dec 4): the numbered markers leave the map until Plan Again
L.execute('SlashCmdList.AETHERLEDGER("check"); NN = FIND("Not now"); rawget(NN, "OnClick")(NN)')
check(L.eval('#ROUTE') == 0 and L.eval('AetherLedger_API.MarkersHidden()') is True, "Not now: the stop markers go")
L.execute('SlashCmdList.AETHERLEDGER("markers on")')
check(L.eval('#ROUTE') == 0, "...and stay gone on the next refresh")
L.execute('AetherLedger_API.PlanAgain()')
check(L.eval('#ROUTE') >= 2, "Plan Again brings them back")
L.execute('rawget(NN, "OnClick")(NN); WP=nil; AetherLedger_API.GoStop(2)')
check(L.eval('#ROUTE') >= 2, "picking a stop brings them back too")
print("ALL OK" if ok else "FAILED")
import sys; sys.exit(0 if ok else 1)
