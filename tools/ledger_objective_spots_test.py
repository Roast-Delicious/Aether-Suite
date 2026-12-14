# Objectives in different places (AetherLedger 1.27.2, user Dec 14 11:26): with
# Tome of the Cabal's Moldy Tome done in Hillsbrad, the directions went there
# still (the game's quest area on the Hillsbrad map) instead of to the Tattered
# Manuscript in Thousand Needles. Now: the spot of an unfinished objective, and
# directions already running are re-aimed when one gets done.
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
GetQuestLogTitle=function(i) return unpack(LOG[i]) end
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
for f in ['AetherLedger/AetherLedger_ObjectiveSpots.lua', 'AetherLedger/AetherLedger.lua', 'AetherLedger/AetherLedger_Travel.lua', 'AetherLedger/AetherLedger_Planner.lua']:
    L.execute(open('/home/claude/brand/' + f).read())
ok = True
def expect(name, got, want):
    global ok
    g = got == want; ok = ok and g
    print(("ok   " if g else "FAIL ") + name + ("" if g else "  got %r want %r" % (got, want)))
E = L.eval
expect("the data: Tome of the Cabal's two objectives, Hillsbrad and Thousand Needles",
       (E('AetherLedger_ObjectiveSpots[1802][1][1]'), E('AetherLedger_ObjectiveSpots[1802][1][2]'),
        E('AetherLedger_ObjectiveSpots[1802][2][1]'), E('AetherLedger_ObjectiveSpots[1802][2][2]')),
       ("Moldy Tome", 1424, "Tattered Manuscript", 1441))
L.execute("""
STARTED = nil; AetherLedger_Travel.Start = function(d) STARTED = d end
AetherLedger_Travel.Current = function() return STARTED end
AetherCoords_API = nil
C_QuestLog.GetTitleForQuestID = function() return "Tome of the Cabal" end
-- the game still marks the quest's area in Hillsbrad (the user's screenshot: 27.8, 72.8)
C_QuestLog.GetQuestsOnMap = function(m) if m == 1424 then return { { questID = 1802, x = 0.278, y = 0.728 } } end return {} end
C_QuestLog.GetNextWaypoint = function() return 1424, 0.278, 0.728 end
AetherLedger_Zones = { [1802] = { 1424, 1455 } }
AetherLedger_Plan[1802] = { 0, 1424, 27.8, 72.8, 1455, 74.19, 9.39 }
OBJ = { { text = "Moldy Tome: 0/1", finished = false }, { text = "Tattered Manuscript: 0/1", finished = false } }
C_QuestLog.GetQuestObjectives = function() return OBJ end
PLAYER = { map = 1424, x = 0.312, y = 0.716 }
""")
L.execute('AetherLedger_GoToQuest(1802)')
expect("nothing done yet, in Hillsbrad: the Moldy Tome there, as before", E('STARTED.map == 1424 and STARTED.x == 0.278'), True)
L.execute('OBJ[1].finished = true; OBJ[1].text = "Moldy Tome: 1/1"; STARTED = nil; AetherLedger_GoToQuest(1802)')
expect("Moldy Tome done: to the Tattered Manuscript in Thousand Needles (43.4, 32.7)",
       E('STARTED.map == 1441 and math.abs(STARTED.x - 0.434) < 1e-6 and math.abs(STARTED.y - 0.327) < 1e-6'), True)
# directions running to Hillsbrad when the tome is looted: re-aimed
L.execute('OBJ[1].finished = false; OBJ[1].text = "Moldy Tome: 0/1"; STARTED = nil; AetherLedger_GoToQuest(1802)')
L.execute('OBJ[1].finished = true; OBJ[1].text = "Moldy Tome: 1/1"; OUT = {}')
L.execute('for _, f in ipairs(FR) do if f.ev and f.ev.QUEST_LOG_UPDATE and f.OnEvent then f.OnEvent(f, "QUEST_LOG_UPDATE") end end; local t = TIMERS; TIMERS = {}; for _, fn in ipairs(t) do fn() end')
expect("on the way when the tome is looted: directions re-aimed to Thousand Needles", E('STARTED.map'), 1441)
said = [v for v in E('OUT').values()]
expect("...and chat says so", any("next: Tattered Manuscript" in s for s in said), True)
# turn-in trips are never re-aimed
L.execute('STARTED = { name = "Turn in", map = 1455, x = 0.74, y = 0.09, qid = 1802 }')
L.execute('for _, f in ipairs(FR) do if f.ev and f.ev.QUEST_LOG_UPDATE and f.OnEvent then f.OnEvent(f, "QUEST_LOG_UPDATE") end end; local t = TIMERS; TIMERS = {}; for _, fn in ipairs(t) do fn() end')
expect("a turn-in trip is left alone", E('STARTED.map'), 1455)
# all done: the turn-in, not an objective
L.execute('OBJ[2].finished = true; OBJ[2].text = "Tattered Manuscript: 1/1"')
expect("both done: no objective spot (the quest goes to its turn-in)", E('AetherLedger_ObjectiveSpot(1802)'), None)
# a quest whose objectives aren't apart: unchanged
expect("quests not in the table: unchanged", E('AetherLedger_ObjectiveSpot(1069)'), None)
print("ALL OK" if ok else "FAILED"); sys.exit(0 if ok else 1)
