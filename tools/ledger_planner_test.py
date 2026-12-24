# Hub planner (AetherLedger 1.9.0, Nov 28): hubs, travel, stay rule, elites,
# chain-to-chain carry, follow-ups. Synthetic data on a fake world.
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
  if k=="GetStringHeight" then return function() return 14 end end
  if k=="CreateFontString" or k=="CreateTexture" then return function() return Obj() end end
  if type(k)=="string" and k:match("^%u") then return function() end end
  return nil end}) end
FR={}; CreateFrame=function(_, name) local o=Obj(); FR[#FR+1]=o; if name then _G[name]=o end; o.ev={}; o.RegisterEvent=function(s,e) s.ev[e]=true end; o.SetScript=function(s,n,fn) s[n]=fn end; return o end
UIParent=Obj(); UISpecialFrames={}; tinsert=table.insert
TIMERS={}; C_Timer={After=function(t,fn) TIMERS[#TIMERS+1]=fn end}
InCombatLockdown=function() return false end; IsInInstance=function() return false end
GetTime=function() return 0 end
LEVEL=17; UnitLevel=function() return LEVEL end; UnitXP=function() return 0 end; UnitXPMax=function() return 100 end
UnitName=function() return "Soup" end; GetRealmName=function() return "" end
UnitClass=function() return "Hunter","HUNTER",3 end; UnitRace=function() return "Human","Human",1 end
UnitFactionGroup=function() return "Alliance" end
strlower=string.lower; strtrim=function(s) return s end; SlashCmdList={}; hooksecurefunc=function() end
-- fake world: map -> { continent, north edge, west edge, size in yards }
WORLD={[101]={1,0,0,4000},[102]={1,0,-4000,4000},[103]={1,-30000,0,4000},[201]={0,0,0,4000}}
NAMES={[101]="Zone A",[102]="Zone B",[103]="Far Zone",[201]="Other Continent",[1]="Kalimdor",[0]="EK"}
CreateVector2D=function(x,y) return {x=x,y=y,GetXY=function(s) return s.x,s.y end} end
PLAYER={map=101,x=0.50,y=0.50}
C_Map={GetMapInfo=function(m) return {name=NAMES[m] or ("Zone"..m), mapType=3, parentMapID=1414} end,
  GetBestMapForUnit=function() return PLAYER.map end,
  GetPlayerMapPosition=function(m) return CreateVector2D(PLAYER.x,PLAYER.y) end,
  GetWorldPosFromMapPos=function(m,v) local w=WORLD[m]; if not w then return nil end
     return w[1], {x=w[2]-v.y*w[4], y=w[3]-v.x*w[4]} end}
C_QuestLog={}
COMPLETED={}
GetQuestsCompleted=function() return COMPLETED end
LOG={}
GetNumQuestLogEntries=function() return #LOG end
GetQuestLogTitle=function(i) return unpack(LOG[i], 1, 8) end
GetNumQuestLeaderBoards=function() return 0 end
AetherPathfinder_API={FlightMasters=function() return {} end}
''')
# quests: [id]={name, req, level, map, x, y, giver, side, races, classes, top, len, preAny, preAll, notWith}
L.execute(r'''
AetherLedger_Data = {
 -- hub H1 in Zone A at 50,50 (where you stand): two quests
 [1]={"Here One",14,17,101,50.0,50.0,"Gus","A",0,0,17,1},
 [2]={"Here Two",14,17,101,51.0,50.5,"Gus","A",0,0,17,1},
 -- hub H2 in Zone A at 80,50 (1200 yards east): five quests, one elite
 [3]={"East A",14,17,101,80.0,50.0,"Ena","A",0,0,17,1},
 [4]={"East B",14,17,101,80.5,50.0,"Ena","A",0,0,17,1},
 [5]={"East C",14,18,101,80.0,51.0,"Ena","A",0,0,18,1},
 [6]={"East D",14,18,101,81.0,50.5,"Bo","A",0,0,18,1},
 [7]={"East Elite",14,19,101,80.2,50.2,"Ena","A",0,0,19,1},
 -- hub H3 in Far Zone: six quests but 30000 yards away
 [8]={"Far 1",14,17,103,50,50,"Far","A",0,0,17,1},[9]={"Far 2",14,17,103,50,50,"Far","A",0,0,17,1},
 [10]={"Far 3",14,17,103,50,50,"Far","A",0,0,17,1},[11]={"Far 4",14,17,103,50,50,"Far","A",0,0,17,1},
 [12]={"Far 5",14,17,103,50,50,"Far","A",0,0,17,1},[13]={"Far 6",14,17,103,50,50,"Far","A",0,0,17,1},
 -- hub H4 in Zone B at 50,50: follow-up of East A opens there
 [14]={"Follow Up",14,18,102,50,50,"Zed","A",0,0,18,1,{3}},
 -- Horde-only quest next to you: not for Soup
 [15]={"Horde Thing",14,17,101,50,50,"Gus","H",0,0,17,1},
}
AetherLedger_Plan = {
 [7]={1,101,82,52,101,80.2,50.2},          -- elite
 [3]={0,101,82,50,102,50,50},              -- East A is handed in at Zone B's hub (Zed)
}
AetherLedger_Zones = {}
''')
for f in ['AetherLedger/AetherLedger.lua', 'AetherLedger/AetherLedger_Travel.lua', 'AetherLedger/AetherLedger_Planner.lua']:
    L.execute(open('/home/claude/brand/' + f).read())
ok = True
def expect(name, got, want):
    global ok
    g = got == want; ok = ok and g
    print(("ok   " if g else "FAIL ") + name + ("" if g else "  got %r want %r" % (got, want)))
def route():
    r = L.eval('AetherLedger_Planner.Route()')
    return [r[i] for i in range(1, len(r) + 1)] if r else []

r = route()
names = [s.giver for s in r]
expect("Dec 4, zone first: every hub in your zone with quests at your level (Gus, Ena)", sorted(names), ["Ena", "Gus"])
expect("two quests here and no travel: do them first (Now = here)", (r[0].here, r[0].giver, r[0].travel), (True, "Gus", 0))
expect("then the busier hub next door", r[1].giver, "Ena")
expect("that stop counts its quests (5) and its elite (1)", (r[1].quests, r[1].elite), (5, 1))
expect("its travel: a 1200 yd walk (x1.3 for roads and hills)", (r[1].words, abs(r[1].travel - 1200 * 1.3 / 7) < 10), ("Walk", True))
expect("the far hub (30000 yd) isn't picked over closer ones", "Far" in names[:2], False)
expect("zone first: Zone B's hub (Zed) isn't listed while Zone A still has quests", "Zed" in names, False)
expect("the Horde quest isn't counted for Soup", any(it.id == 15 for s in r for it in s.hub["items"].values()), False)
# the popup (P1): route steps and "Go to <next hub>" when you're not at stop 1
L.execute('for _,f in ipairs(FR) do if f.ev.QUEST_TURNED_IN then f.OnEvent(f,"QUEST_TURNED_IN",1); f.OnEvent(f,"QUEST_TURNED_IN",2) end end')
L.execute('AetherLedger_API.Check()')
n = L.eval('AetherLedgerNotice')
expect("popup: asked for, it shows your quest stops", "Your quest stops" in (n.text.text or ""), True)
expect("popup: Go button names the next hub", n.goRoute.text, "Go to Ena")
expect("popup: step 1 is that hub", "Ena" in (n.steps.rows[1].title.text or ""), True)
expect("popup: each stop shows its trip from here (shown, not counted)", "Walk" in (n.steps.rows[1].travel.text or ""), True)
expect("popup: summary counts the elite in purple", "d78cff1 elite" in (n.steps.rows[1].sum.text or ""), True)
L.execute('WP={}; AetherCoords_API={AddWaypoint=function(m,x,y,n) WP={m,x,y,n}; return WP end, RemoveWaypoint=function() end}')
L.execute('AetherLedgerNotice.goRoute.OnClick()')
expect("Go sets a waypoint on the hub's giver", (L.eval('WP[1]'), L.eval('WP[4]')), (101, "Quests: Ena"))
L.execute('_G.AetherLedgerDB.shown = {}; AetherLedgerNotice:Hide()')
# put the two quests back for the next checks (fresh state)
L.execute('AetherLedger_Data[16]={"Here Three",14,17,101,50.5,49.5,"Gus","A",0,0,17,1}; AetherLedger_Data[17]={"Here Four",14,17,101,49.5,50.5,"Gus","A",0,0,17,1}; AetherLedger_Data[18]={"Here Five",14,18,101,50,49,"Gus","A",0,0,18,1}')
r = route()
expect("enough left here: stay (Now = here)", (r[0].here, r[0].giver), (True, "Gus"))
expect("staying costs no travel", r[0].travel, 0)
L.execute('for _, id in ipairs({16,17,18}) do AetherLedger_Data[id] = nil end')
L.execute('for _,f in ipairs(FR) do if f.ev.QUEST_TURNED_IN then f.OnEvent(f,"QUEST_TURNED_IN",1); f.OnEvent(f,"QUEST_TURNED_IN",2) end end')
r = route()
expect("here used up: move on (stop 1 is not here)", (r[0].here, r[0].giver), (False, "Ena"))
L.execute('for _,f in ipairs(FR) do if f.ev.QUEST_TURNED_IN then f.OnEvent(f,"QUEST_TURNED_IN",3) end end')
r = route()
expect("done quests aren't counted again", r[0].quests, 4)
# Nov 30 (user video): finished quests whose hand-in spot isn't known (not in
# our plan data, no game waypoint) were left out, so two ready quests in
# Lakeshire still gave "No quests nearby". They now count at the giver's spot.
L.execute('AetherLedger_Data[40]={"Ready Far",14,19,102,20,20,"Rex","A",0,0,19,1}; AetherLedger_Data[41]={"Ready Too",14,19,102,20.5,20,"Rex","A",0,0,19,1}')
L.execute('LOG={ {"Zone B",nil,nil,true}, {"Ready Far",19,nil,false,nil,1,nil,40}, {"Ready Too",19,nil,false,nil,1,nil,41} }')
L.execute('PLAYER.map = 102; PLAYER.x = 0.21; PLAYER.y = 0.20')      # in Zone B (zone first: its stops show there)
r = route()
stop = [x for x in r if x.ready == 2 and x.map == 102]
expect("finished quests with no known hand-in count at their giver", (len(stop) == 1, stop[0].ready if stop else None), (True, 2))
L.execute('PLAYER.map = 101; PLAYER.x = 0.50; PLAYER.y = 0.50')
L.execute('LOG={}; AetherLedger_Data[40]=nil; AetherLedger_Data[41]=nil')
# Dec 1 05:01 (user): Auberdine said "2 to turn in" for two finished
# deliveries handed in over in Ashenvale. A quest whose objective names
# another zone isn't counted back at its giver.
L.execute(r"""
SEL=0; SelectQuestLogEntry=function(i) SEL=i end; GetQuestLogSelection=function() return SEL end
OBJ={[2]="Bring the crate to Rex.", [3]="Find Rex's cousin in Zone A."}
GetQuestLogQuestText=function() return "Some story.", OBJ[SEL] end
C_Map.GetMapChildrenInfo=function(m) if m==1414 then return {{mapID=101,name="Zone A"},{mapID=102,name="Zone B"},{mapID=103,name="Far Zone"}} end return {} end
AetherLedger_Data[40]={"Ready Far",14,19,102,20,20,"Rex","A",0,0,19,1}; AetherLedger_Data[41]={"Ready Too",14,19,102,20.5,20,"Rex","A",0,0,19,1}
LOG={ {"Zone B",nil,nil,true}, {"Ready Far",19,nil,false,nil,1,nil,40}, {"Ready Too",19,nil,false,nil,1,nil,41} }
""")
r = route()
expect("no stop counts both at the giver", any(x.map == 102 and x.ready >= 2 for x in r), False)
expect("the delivery is seen as handed in in Zone A; the other stays at its giver",
       (L.eval("AetherLedger_Internal.TurnElsewhere(41,102,3)"), L.eval("AetherLedger_Internal.TurnElsewhere(40,102,2)")), (101, False))
expect("the quest log selection is put back", L.eval('SEL'), 0)
L.execute('LOG={}; AetherLedger_Data[40]=nil; AetherLedger_Data[41]=nil; SelectQuestLogEntry=nil; GetQuestLogQuestText=nil')
# Nov 30 13:15 (user): Soup is "High Order Skyborne", race 95. The data marks
# Alliance quests with race bits 1,3,4,7 and 33 (Skyborne); read as-is no
# Alliance quest was open to her. A quest with that real mask must be open.
L.execute('AetherLedger_Data[50]={"Skyborne OK",14,17,101,50.2,50.2,"Gus","A",4294967373,0,17,1}; AetherLedger_Data[51]={"Skyborne Too",14,17,101,50.3,50.2,"Gus","A",4294967373,0,17,1}')
L.execute('SAVEDRACE=UnitRace; UnitRace=function() return "High Order Skyborne","Skyborne",95 end')
r = route()
got = any(it.id == 50 for s_ in r for it in s_.hub["items"].values())
expect("a Skyborne (race 95) Alliance character can take Alliance quests", got, True)
L.execute('UnitRace=function() return "Orc","Orc",2 end')
r = route()
got = any(it.id == 50 for s_ in r for it in s_.hub["items"].values())
expect("an Orc still can't", got, False)
L.execute('UnitRace=SAVEDRACE; AetherLedger_Data[50]=nil; AetherLedger_Data[51]=nil')
L.execute('LEVEL=30')
r = route()
expect("at 30, quests of 17-19 are out of range: nothing to plan", len(r), 0)
expect("levels text", L.eval('AetherLedger_Planner.LevelsText(0.62)'), "~0.6 level")
expect("levels text plural", L.eval('AetherLedger_Planner.LevelsText(1.24)'), "~1.2 levels")
expect("minutes text", L.eval('AetherLedger_Planner.MinutesText(410)'), "~7 min")
expect("gray quest share", round(L.eval('AetherLedger_Planner.LevelShare(10, 17)'), 4), round(0.065 * (1 + 0.04 * -7) * 0.6, 4))
# travel words: a boat (Ratchet -> Booty Bay) between continents
L.execute("WORLD[1413]={1,0,-8000,4000}; WORLD[1434]={0,-8000,0,4000}")
t, words, _ = L.eval('AetherLedger_Travel.Trip({map=1413,x=0.6,y=0.4},{map=1434,x=0.3,y=0.7})')
expect("trip across the sea takes the Ratchet boat", words, "Boat to Booty Bay")
expect("and the ride counts its 4 minutes", t > 240, True)
# Nov 29 (user): the words left out how you get to the boat ("Boat to
# Menethil Harbor" from Ratchet, flying to Auberdine first)
L.execute('''AetherPathfinder_API={FlightMasters=function() return {
  {name="North", map=1413, x=0.30, y=0.05, known=true}, {name="Bragok", map=1413, x=0.63, y=0.37, known=true} } end}''')
t, words, _ = L.eval('AetherLedger_Travel.Trip({map=1413,x=0.30,y=0.05},{map=1434,x=0.3,y=0.7})')
expect("far from the boat: the flight to it is named first", (words.startswith("Fly to ") and words.endswith(", boat to Booty Bay"), words), (True, words))
L.execute('AetherPathfinder_API={FlightMasters=function() return {} end}')
# class/profession quests (Nov 29): new ones once by themselves; all of them
# when you ask (Show Route Now / /ledger check), each with a Go row
L.execute('LEVEL=17; AetherLedger_Data[20]={"Hunter Thing",10,17,101,50,50,"Gus","A",0,4,17,1,nil,nil,nil,"c"}')
L.execute('AetherLedgerNotice:Hide(); AetherLedger_API.Check()')
# Dec 8: plans come first (Pick rows), then the class quests under their own heading
def special_row():
    n = L.eval('AetherLedgerNotice')
    for i in range(1, 7):
        r = n.rows[i]
        if r and r.shown and r.text.text and r.text.text.startswith("[17]"):
            return r
expect("forced check: heading for the class quests", (special_row() or {}).headText if special_row() else None, "Class and profession quests:")
expect("forced check: a Go row for it", special_row().text.text if special_row() else None, "[17] Hunter Thing (Hunter, Zone A)")
L.execute('AetherLedgerNotice:Hide(); AetherLedger_API.Check()')
expect("asked again: still listed (it used to show only once)", special_row().text.text if special_row() else None, "[17] Hunter Thing (Hunter, Zone A)")
sp = L.eval('AetherLedger_API.Special()')
expect("API.Special lists it", (sp[1].name, sp[1].what, sp[1].giver), ("Hunter Thing", "Hunter", "Gus"))
# Nov 29 (user screenshot, Auberdine at 19): green quests a few levels below
# you count (the game's green range, 5 at this level), gray ones don't.
L.execute('''LEVEL=19; AetherLedgerNotice:Hide()
UnitQuestTrivialLevelRange=function() return 5 end
for id, q in pairs({ [30]={"Low A",10,14}, [31]={"Low B",10,15}, [32]={"Low C",10,16}, [33]={"Low D",10,16}, [34]={"Low E",10,16}, [35]={"Gray",8,13} }) do
  AetherLedger_Data[id] = { q[1], q[2], q[3], 101, 50.2, 50.2, "Lo", "A", 0, 0, q[3], 1 }
end''')
r = route()
expect("at 19: green pickups count, but level 13 is gray", sorted(it.id for s in r for it in s.hub["items"].values() if it.id >= 30), [30, 31, 32, 33, 34])
L.execute('UnitQuestTrivialLevelRange=function() return 2 end')
r = route()
expect("a narrower green range from the game is followed", any(s.giver == "Lo" for s in r), False)
L.execute('UnitQuestTrivialLevelRange=nil')
# Dec 1 (the user's saved data): the game's list of finished quests came back
# empty, and quests in the log said level 0.
L.execute('LEVEL=17; COMPLETED={}; for k in pairs(AetherLedger_Data) do if k >= 30 and k <= 35 then AetherLedger_Data[k]=nil end end')
L.execute('IsQuestFlaggedCompleted=nil; C_QuestLog.IsQuestFlaggedCompleted=function(id) return id == 1 or id == 2 end')
L.execute(open('/home/claude/brand/AetherLedger/AetherLedger.lua').read())
L.execute(open('/home/claude/brand/AetherLedger/AetherLedger_Planner.lua').read())
r = route()
expect("finished quests the game's list missed (asked one by one): not offered again", any(s.giver == "Gus" and s.quests > 0 for s in r), False)
# a finished quest in your log that says level 0: counted at its real level
L.execute('LOG={ {"Zone B",nil,nil,true}, {"Ready Far",0,nil,false,nil,1,nil,40} }; AetherLedger_Data[40]={"Ready Far",14,17,102,50,50,"Zed","A",0,0,17,1}')
lv = L.eval('AetherLedger_Internal.LogQuests()[40].level')
expect("a log quest at level 0 takes our data's level (17)", lv, 17)
L.execute('LOG={}; AetherLedger_Data[40]=nil; C_QuestLog.IsQuestFlaggedCompleted=nil')
# Dec 1: a recording taken while logging out had no finished quests and level 0
L.execute('date=os.date; COMPLETED={[5]=true,[6]=true}; LOG={ {"Zone A",nil,nil,true}, {"Here One",17,nil,false,nil,0,nil,1} }; SNAP=AetherLedger_API.Snapshot()')
good = L.eval('#AetherLedgerDB.characters["Soup"].completed')
L.execute('COMPLETED={}; LOG={ {"Zone A",nil,nil,true}, {"Here One",0,nil,false,nil,0,nil,1} }')
L.execute('AetherLedger_API.SnapshotAtLogout()')
expect("logging out with the quest data gone: the last good recording is kept", (good, L.eval('#AetherLedgerDB.characters["Soup"].completed')), (2, 2))
L.execute('LOG={}; COMPLETED={}')
# ---- Dec 4 (user): zone first, your order, no re-planning by itself ----
L.execute(open('/home/claude/brand/AetherLedger/AetherLedger.lua').read())
L.execute(open('/home/claude/brand/AetherLedger/AetherLedger_Planner.lua').read())
L.execute('LEVEL=17; COMPLETED={}; LOG={}; IsQuestFlaggedCompleted=nil; C_QuestLog.IsQuestFlaggedCompleted=nil; PLAYER.map=101; PLAYER.x=0.50; PLAYER.y=0.50')
L.execute('_G.AetherLedgerDB = _G.AetherLedgerDB or {}; _G.AetherLedgerDB.routeOrder = nil')
r = route()
expect("Nearest (the default): you're at Gus, so Gus first, then Ena", [x.giver for x in r], ["Gus", "Ena"])
L.execute('_G.AetherLedgerDB.routeOrder = "most"')
r = route()
expect("Most Quests: Ena (5) before Gus (2)", [x.giver for x in r], ["Ena", "Gus"])
L.execute('_G.AetherLedgerDB.routeOrder = nil')
api = 'AetherLedger_API'
def stops(): 
    rr = L.eval('(' + api + '.Route())')
    return [rr[i].giver for i in range(1, len(rr) + 1)] if rr else []
L.execute(api + '.PlanAgain()')
expect("the API's list: Gus, Ena", stops(), ["Gus", "Ena"])
L.execute(api + '.SetOrder("most")')
expect("switching to Most Quests re-sorts the same list", stops(), ["Ena", "Gus"])
expect("...and remembers it", L.eval('_G.AetherLedgerDB.routeOrder'), "most")
L.execute(api + '.SetOrder("nearest")')
expect("back to Nearest", stops(), ["Gus", "Ena"])
# a new hub opens nearby: the list doesn't change until Plan Again
L.execute('AetherLedger_Data[50]={"New Spot",14,17,101,20,50,"Neo","A",0,0,17,1}; AetherLedger_Data[51]={"New Spot 2",14,17,101,20.3,50,"Neo","A",0,0,17,1}')
L.execute(api + '.Refresh()')
expect("a check (quest turned in, level up...) doesn't add stops: no re-plan by itself", "Neo" in stops(), False)
L.execute(api + '.PlanAgain()')
expect("Plan Again builds the list again: Neo now listed", "Neo" in stops(), True)
L.execute('AetherLedger_Data[50]=nil; AetherLedger_Data[51]=nil; ' + api + '.PlanAgain()')
# a stop you empty drops off, the rest keep their order
L.execute('for _,f in ipairs(FR) do if f.ev.QUEST_TURNED_IN then f.OnEvent(f,"QUEST_TURNED_IN",1); f.OnEvent(f,"QUEST_TURNED_IN",2) end end')
L.execute(api + '.Refresh()')
expect("Gus emptied (both turned in): it drops off, Ena stays", stops(), ["Ena"])
# your pick shows gold: "your next stop"
L.execute('AetherCoords_API={AddWaypoint=function() return {} end, RemoveWaypoint=function() end}; AetherLedger_Travel.Start=function() end')
L.execute(api + '.GoStop(1)')
expect("Go on a stop marks it as your next stop", L.eval(api + '.Route()[1].chosen'), True)
L.execute(api + '.Refresh()')
expect("...and a check keeps your pick", L.eval(api + '.Route()[1].chosen'), True)
# zone used up: the zone with the most quests at your level (travel doesn't choose)
L.execute('for id = 3, 7 do COMPLETED[id] = true end; LOG = {}')
L.execute('for _,f in ipairs(FR) do if f.ev.QUEST_TURNED_IN then for id = 3, 7 do f.OnEvent(f,"QUEST_TURNED_IN",id) end end end')
L.execute(api + '.Refresh()')
rr = L.eval('(' + api + '.Route())')
expect("Zone A used up: Far Zone (6 quests) over Zone B (1), though it's 30000 yd away",
       (rr.moved, rr[1].giver if rr and rr[1] else None), (True, "Far"))
print("ALL OK" if ok else "FAILED"); sys.exit(0 if ok else 1)
