# Directions to an unfinished quest (AetherLedger 1.10.6, Nov 29): our objective
# spot beats the game's quest area on a neighboring zone (Deepmoss Spider Eggs).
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
for f in ['AetherLedger/AetherLedger.lua', 'AetherLedger/AetherLedger_Travel.lua', 'AetherLedger/AetherLedger_Planner.lua']:
    L.execute(open('/home/claude/brand/' + f).read())
ok = True
def expect(name, got, want):
    global ok
    g = got == want; ok = ok and g
    print(("ok   " if g else "FAIL ") + name + ("" if g else "  got %r want %r" % (got, want)))
L.execute("""
STARTED = nil; AetherLedger_Travel.Start = function(d) STARTED = d end
AetherCoords_API = nil
C_QuestLog.GetTitleForQuestID = function() return "Deepmoss Spider Eggs" end
C_QuestLog.GetQuestsOnMap = function(m) if m == 1413 then return { { questID = 1069, x = 0.31, y = 0.04 } } elseif m == 1442 then return { { questID = 1069, x = 0.77, y = 0.49 } } end return {} end
C_QuestLog.GetNextWaypoint = function() return 1413, 0.27, 0.03 end
AetherLedger_Zones = { [1069] = { 1413, 1413 } }
AetherLedger_Plan[1069] = { 0, 1442, 61.4, 53.7, 1413, 62.37, 37.62 }
PLAYER = { map = 1439, x = 0.38, y = 0.43 }
""")
L.execute('AetherLedger_GoToQuest(1069)')
expect("from Darkshore: to the eggs in Stonetalon (61, 54), not the Barrens corner",
       L.eval('STARTED and STARTED.map == 1442 and math.abs(STARTED.x - 0.614) < 1e-6 and math.abs(STARTED.y - 0.537) < 1e-6'), True)
L.execute('PLAYER = { map = 1442, x = 0.7, y = 0.5 }; STARTED = nil; AetherLedger_GoToQuest(1069)')
expect("in Stonetalon: the game's marker on your own map still wins", L.eval('STARTED and STARTED.map == 1442 and STARTED.x == 0.77'), True)
L.execute('AetherLedger_Plan[1069] = nil; PLAYER = { map = 1439, x = 0.38, y = 0.43 }; STARTED = nil; AetherLedger_GoToQuest(1069)')
expect("no objective in our data: the game's waypoint, as before", L.eval('STARTED and STARTED.map == 1413 and STARTED.x == 0.27'), True)
L.execute('AetherLedger_GoToTurnIn = AetherLedger_GoToTurnIn; C_QuestLog.GetNextWaypoint = function() return 1413, 0.62, 0.37 end; STARTED = nil; AetherLedger_GoToTurnIn(1069)')
expect("turn-ins unchanged: the game's waypoint first", L.eval('STARTED and STARTED.map == 1413 and STARTED.x == 0.62'), True)
# Dec 18 07:27: the game gives no turn-in spot (no waypoint, no marker it reports): our data's
L.execute("""C_QuestLog.GetNextWaypoint = function() return nil end; C_QuestLog.GetNextWaypointForMap = nil
C_QuestLog.GetQuestsOnMap = function() return {} end; AetherLedger_Zones[306] = { 1437, 1437 }
AetherLedger_Plan[306] = { 0, 0, 0, 0, 1437, 11.5, 52.17 }; PLAYER = { map = 1437, x = 0.10, y = 0.57 }; STARTED = nil""")
expect("ready, no spot from the game: directions to our turn-in (Tarrel, 11.5, 52.2)",
       L.eval('AetherLedger_GoToTurnIn(306) and STARTED ~= nil and STARTED.map == 1437 and math.abs(STARTED.x - 0.115) < 1e-6 and math.abs(STARTED.y - 0.5217) < 1e-6'), True)
L.execute('AetherLedger_Plan[306] = nil; STARTED = nil; OUT = {}')
expect("not in our data either: still says so", (L.eval('AetherLedger_GoToTurnIn(306)'), "no exact turn-in spot" in L.eval('table.concat(OUT, " ")')), (False, True))
print("ALL OK" if ok else "FAILED"); sys.exit(0 if ok else 1)
