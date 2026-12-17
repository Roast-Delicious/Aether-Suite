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
# through a reload (user Dec 16 06:28): the directions are saved per character
expect("saved for this character, with its waypoint", (L.eval('(function() local k,v = next(AetherLedgerDB.lastDir); return v.map, v.wp ~= nil end)()')), (103, True))
L.execute('AetherLedger_Travel.Close(); AetherLedger_LastWaypoint = nil; WPS = {}')
L.globals().TRAVEL_SRC = open(os.path.join(HERE, '..', 'AetherLedger', 'AetherLedger_Travel.lua')).read()
L.execute('local f = assert(loadstring(TRAVEL_SRC, "AetherLedger_Travel.lua")); f("AetherLedger", {})')
expect("after a reload: there are directions to bring back", L.eval('AetherLedger_Travel.HasDirections()'), True)
L.execute('AetherLedger_Travel.Reopen()')
expect("and they come back, with their waypoint", (L.eval('AetherLedger_Travel.IsOpen()'), len(list(L.eval('WPS').values()))), (True, 1))
# a waypoint's own directions don't bring back an old quest waypoint
L.execute('AetherLedger_Travel.Start({ name = "your waypoint", map = 101, x = 0.7, y = 0.7 }); AetherLedger_Travel.Close(); WPS = {}')
L.execute('AetherLedger_Travel.Reopen()')
expect("directions to your own waypoint: no stale quest waypoint re-added", len(list(L.eval('WPS').values())), 0)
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

# Wetlands at 25: the first local pickups are green, some chains are not
# workable yet, and starting gray quests is useful only with a real payoff.
L.execute('''
LEVEL=25; PLAYER.map=101; UnitQuestTrivialLevelRange=function() return 5 end
for id in pairs(AetherLedger_Data) do AetherLedger_Data[id]=nil end
for id in pairs(AetherLedger_Plan) do AetherLedger_Plan[id]=nil end
local function quest(id, level, top, len, pre, all)
    AetherLedger_Data[id]={"Quest "..id,1,level,101,50,50,"Gus","A",0,0,top,len,pre,all}
end
for id=700,710 do quest(id,22,22,1) end
quest(711,19,19,1)                     -- gray dead end
quest(712,19,25,2); quest(713,25,25,1,{712})
quest(714,19,30,2); quest(715,30,30,1,{714})
quest(716,28,29,2); quest(717,29,29,1,{716})
quest(718,19,25,2); quest(719,25,25,1,nil,{718,720})
quest(720,25,25,1); AetherLedger_Data[720][8]="H"
quest(721,25,25,1); AetherLedger_Plan[721]={1,101,50,50,101,50,50}
WET=AetherLedger_Planner.Route()
''')
wet = L.globals().WET
ids = sorted(it.id for i in range(1, len(wet) + 1) for it in wet[i].hub['items'].values())
expect("stay with 11 green pickups, one gray unlock, and one optional elite", ids, list(range(700, 711)) + [712, 721])
expect("local pickups suppress the tracker zone picker", L.eval("AetherLedger_Planner.HasLocalWork(101)"), True)
expect("the available count excludes locked and group quests", (wet.options[1].quests, wet.options[1].unlocks, wet.options[1].group), (12, 1, 1))

L.execute('''
for id in pairs(AetherLedger_Data) do AetherLedger_Data[id]=nil end
for id in pairs(AetherLedger_Plan) do AetherLedger_Plan[id]=nil end
for id=800,802 do
    AetherLedger_Data[id]={"Shared "..id,20,25,101,50,50,"Gus","A",0,0,25,1}
    AetherLedger_Plan[id]={0,101,70,50,101,50,50}
end
SHARED=AetherLedger_Planner.Route().options[1].work
AetherLedger_Plan[801][4]=65; AetherLedger_Plan[802][4]=35
SPLIT=AetherLedger_Planner.Route().options[1].work
LOG={{"Zone A",nil,nil,true},{"Shared 800",25,nil,false,nil,nil,nil,800}}
GetQuestLogRewardXP=function(id) if id==800 then return 15 end end
AetherLedger_Tracker={Progress=function() return 9,10 end}
PROGRESS=AetherLedger_Planner.Route()[1]
AetherLedger_Tracker.Progress=function() return 0,10 end
UNFINISHED=AetherLedger_Planner.Route()[1]
''')
expect("three quests at the same camp pay for one round trip",
       round(L.globals().SHARED, 1), round(60 + 3 * (180 + 20) + 1600 / 7, 1))
expect("spreading the same objectives out takes longer", L.globals().SPLIT > L.globals().SHARED, True)
expect("actual journal XP replaces the estimate", round(L.globals().PROGRESS.levels, 2), 0.28)
expect("90 percent objective progress saves work time", round(L.globals().UNFINISHED.work - L.globals().PROGRESS.work), 162)
# A zone whose quests are all in your log already (user Dec 17 15:02:
# Redridge, the fastest at 0.9 levels an hour, quests all in the log, was
# dropped as soon as it was picked): offered by its rate, it holds once
# picked until you've been there; there, nothing to pick up ends it (Dec 10).
L.execute('''
for k in pairs(AetherLedger_Data) do AetherLedger_Data[k]=nil end
for k in pairs(AetherLedger_Plan) do AetherLedger_Plan[k]=nil end
LOG={{"Other Continent",nil,nil,true}}
for i=1,5 do AetherLedger_Data[600+i]={"Held "..i,20,25,201,50,50,"Sea","A",0,0,25,1}; LOG[#LOG+1]={"Held "..i,25,nil,false,nil,1,nil,600+i} end
for i=1,5 do AetherLedger_Data[700+i]={"New "..i,20,25,103,50,50,"Far","A",0,0,25,1} end
GetQuestLogRewardXP=nil; AetherLedger_Tracker=nil
OPS=AetherLedger_Planner.Route().options
AetherLedger_API.PickPlan(201)
PLAN1=AetherLedger_API.Plan()
HEAD1=AetherLedgerNotice.text.text
STOPS1=AetherLedger_Planner.Route(AetherLedger_API.Plan(), false)
''')
ops = L.globals().OPS
names = [ops[i].name for i in range(1, len(ops) + 1)]
expect("a zone of quests you hold, ranked by its rate, is offered", "Other Continent" in names, True)
expect("picking it makes it your plan", L.globals().PLAN1, 201)
expect("the window names it", "Your plan: Other Continent" in (L.globals().HEAD1 or ""), True)
st = L.globals().STOPS1
expect("its stops are there (turn-ins)", st[1] is not None and st[1].map == 201, True)
L.execute('PLAYER.map=201; AetherLedger_Suggest(false); PLAN2=AetherLedger_API.Plan()')
expect("once you're there with nothing to pick up, it runs out (Dec 10)", L.globals().PLAN2, None)
L.execute('LOG={}; PLAYER.map=103')
print("ALL OK" if ok else "FAILED")
