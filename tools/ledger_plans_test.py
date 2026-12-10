# Plans (AetherLedger 1.20.0, user Dec 8 16:34): several options ranked by
# leveling speed with no travel, any continent; a picked plan mutes zone
# popups until it runs out; the directions window comes back (Reopen);
# quest directions take the numbered stop markers off the map.
import os
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'ledger_planner_test.py')).read()
exec(src[:src.index('def route():')])
def route():
    r = L.eval('AetherLedger_Planner.Route(AetherLedger_API.Plan())')
    return [r[i] for i in range(1, len(r) + 1)] if r else []
# continents: Kalimdor (1) holds Zones A, B and Far; Eastern Kingdoms (2) the other
L.execute('''
CONT={[101]=1,[102]=1,[103]=1,[201]=2}
C_Map.GetMapInfo=function(m)
  if m==1 then return {mapID=1,name="Kalimdor",mapType=2} end
  if m==2 then return {mapID=2,name="Eastern Kingdoms",mapType=2} end
  return {mapID=m,name=NAMES[m] or ("Zone"..m),mapType=3,parentMapID=CONT[m] or 0} end
ROUTE={}; WPS={}
AetherCoords_API={AddWaypoint=function(m,x,y,n) local w={m,x,y,n}; WPS[#WPS+1]=w; return w, true end,
  RemoveWaypoint=function() end, RemoveOwned=function() WPS={} end, SetRoute=function(l) ROUTE=l end}
-- level 30: nothing left here. Far Zone (same continent): 4 quests with
-- objectives 1500 yards out (slow). Other Continent: 5 quests at the hub (fast).
LEVEL=30
for k in pairs(AetherLedger_Data) do AetherLedger_Data[k]=nil end
for k in pairs(AetherLedger_Plan) do AetherLedger_Plan[k]=nil end
for i=1,4 do AetherLedger_Data[100+i]={"Far "..i,20,30,103,50,50,"Far","A",0,0,30,1}; AetherLedger_Plan[100+i]={0,103,50,87.5,103,50,50} end
for i=1,5 do AetherLedger_Data[200+i]={"Over "..i,20,30,201,50,50,"Sea","A",0,0,30,1} end
AetherLedger_Data[300]={"Low Here",1,30,101,40,50,"Lo","A",0,0,30,1}
''')
L.execute('AetherLedger_Internal.Ready = AetherLedger_Internal.Ready or function() end')
ops = L.eval('(function() local r = AetherLedger_Planner.Route(); return r and r.options end)()')
ops = [ops[i] for i in range(1, len(ops) + 1)] if ops else []
expect("several plans offered", len(ops) >= 2, True)
expect("fastest first: the other continent, though the trip is long", (ops[0].name, ops[0].otherContinent, ops[0].continent), ("Other Continent", True, "Eastern Kingdoms"))
expect("travel decides nothing: it's still first", ops[0].perHour > ops[1].perHour, True)
txt = L.eval('AetherLedger_Planner.OptionText(...)', ops[0])
expect("its words name the continent", txt.startswith("Other Continent (Eastern Kingdoms): 5 quests, "), True)
# your zone: one quest left, so no plan needed yet; take it away -> pick
L.execute('COMPLETED[300]=true; AetherLedger_Data[300]=nil; AetherLedgerNotice = AetherLedgerNotice; AetherLedger_Suggest(false)')
n = L.eval('AetherLedgerNotice')
rows = [n.rows[i] for i in range(1, 7) if n.rows[i] and n.rows[i].shown]
expect("zone used up: the popup offers plans to pick", n.shown and any((r.text.text or "").startswith("Other Continent") for r in rows), True)
expect("with a Pick button", any(r.go.text == "Pick" for r in rows), True)
expect("and the words say so", "Pick a plan" in (n.text.text or ""), True)
# pick the other continent
L.execute('AetherLedgerNotice:Hide(); AetherLedger_API.PickPlan(201)')
expect("picked: saved for this character", L.eval('AetherLedger_API.Plan()'), 201)
r = route()
expect("its stops are the plan's zone", all(s.map == 201 for s in r) and len(r) > 0, True)
expect("the popup shows the plan", "Your plan: Other Continent" in (L.eval('AetherLedgerNotice.text.text') or ""), True)
# zone changes on the way: no popup
L.execute('AetherLedgerNotice:Hide(); PLAYER.map=102; AetherLedger_Suggest(false); PLAYER.map=103; AetherLedger_Suggest(false)')
expect("muted: passing through zones brings no popup", L.eval('AetherLedgerNotice.shown'), False)
# a class quest still says so once (kept on purpose)
L.execute('AetherLedger_Data[400]={"Hunter Call",20,30,103,50,50,"Gus","A",0,4,30,1,nil,nil,nil,"c"}; AetherLedger_Suggest(false)')
expect("a new class quest still shows", L.eval('AetherLedgerNotice.shown'), True)
L.execute('AetherLedgerNotice:Hide(); AetherLedger_Data[400]=nil')
# the markers: on for the plan; quest directions take them off; Go on a stop brings them back
L.execute('AetherLedger_API.PlanAgain()')
expect("the plan's stops are numbered on the map", len(list(L.eval('ROUTE').values())), 1)
L.execute('PLAYER.map=103; PLAYER.x, PLAYER.y = 0.2, 0.5; AetherLedger_API.GoQuest(101)')
expect("directions to a quest: numbered stops gone", len(list(L.eval('ROUTE').values())), 0)
expect("its waypoint replaced the old ones", len(list(L.eval('WPS').values())), 1)
L.execute('AetherLedger_API.GoStop(1)')
expect("Go on a stop: they come back", len(list(L.eval('ROUTE').values())), 1)
# directions recall
L.execute('PLAYER.map=103; PLAYER.x, PLAYER.y = 0.2, 0.5; AetherLedger_API.GoQuest(101)')
open1 = L.eval('AetherLedger_Travel.IsOpen()')
L.execute('AetherLedger_Travel.Close()')
expect("closed", (open1, L.eval('AetherLedger_Travel.IsOpen()')), (True, False))
L.execute('AetherLedger_API.Directions()')
expect("Directions brings it back, planned again", L.eval('AetherLedger_Travel.IsOpen()'), True)
expect("with its waypoint", len(list(L.eval('WPS').values())), 1)
L.execute('SlashCmdList.AETHERLEDGER("dir")')
expect("/ledger dir works too", L.eval('AetherLedger_Travel.IsOpen()'), True)
# the plan runs out: cleared, and plans are offered again
L.execute('for i=1,5 do COMPLETED[200+i]=true end; for _,f in ipairs(FR) do if f.ev.QUEST_TURNED_IN then for i=1,5 do f.OnEvent(f,"QUEST_TURNED_IN",200+i) end end end; TIMERS={}; PLAYER.map=201; PLAYER.x, PLAYER.y = 0.5, 0.5; AetherLedgerNotice:Hide(); AetherLedger_Travel.Close(); AetherLedger_Suggest(false)')
expect("plan used up: cleared", L.eval('AetherLedger_API.Plan()'), None)
expect("and the popup offers plans again (you stand in the used-up plan zone)", L.eval('AetherLedgerNotice.shown'), True)
# Dec 10: a plan with nothing left to pick up runs out (Redridge kept only turn-ins)
L.execute('AetherLedger_API.PickPlan(201); for i=1,5 do COMPLETED[200+i]=true end; AetherLedger_API.PlanAgain()')
expect("plan zone with no new quests: the plan is dropped", L.eval('AetherLedger_API.Plan()'), None)
L.execute('for i=1,5 do COMPLETED[200+i]=nil end; AetherLedger_API.PickPlan(201)')
expect("ClearPlan: no plan, stops follow your zone", L.eval('(function() AetherLedger_API.ClearPlan(); return AetherLedger_API.Plan() end)()'), None)
# Hub and docs
hub = open('/home/claude/aether-suite/AetherHub/AetherHub_Pages.lua').read()
expect("Hub: a Directions button", 'api().Directions()' in hub, True)
expect("Hub: your plan and Change Plan", '"Your plan: |cffffb000"' in hub and 'api().ClearPlan()' in hub, True)
look = open('/home/claude/aether-suite/AetherLedger/AetherLedger_TrackerLook.lua').read()
expect("tracker: a Directions button on the Quests header", 'fs:SetText("Directions")' in look, True)
print("ALL OK" if ok else "FAILED")
