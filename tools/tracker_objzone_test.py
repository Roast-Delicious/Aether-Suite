import lupa.lua51 as l, sys
MODE = "modern"
L = l.LuaRuntime(unpack_returned_tuples=True)
L.execute(r'''
OUT={}; print=function(m) OUT[#OUT+1]=tostring(m) end
local function Obj() return setmetatable({shown=false}, {__index=function(t,k)
  if k=="Show" then return function(s) s.shown=true end end
  if k=="Hide" then return function(s) s.shown=false end end
  if k=="IsShown" then return function(s) return s.shown end end
  if k=="SetShown" then return function(s,v) s.shown=v and true or false end end
  if k=="SetText" then return function(s,x) s.text=x end end
  if k=="GetStringHeight" then return function() return 14 end end
  if k=="CreateFontString" or k=="CreateTexture" then return function() return Obj() end end
  return function() end end}) end
FR={}; CreateFrame=function(_, name) local o=Obj(); FR[#FR+1]=o; if name then _G[name]=o end; o.ev={}; o.RegisterEvent=function(s,e) s.ev[e]=true end; o.SetScript=function(s,n,fn) s[n]=fn end; return o end
UIParent=Obj(); UISpecialFrames={}; tinsert=table.insert
TIMERS={}; C_Timer={After=function(t,fn) TIMERS[#TIMERS+1]=fn end}
function Fire() for _=1,3 do local t=TIMERS; TIMERS={}; for _,f in ipairs(t) do f() end end end
COMBAT=false; InCombatLockdown=function() return COMBAT end
NOW=0; GetTime=function() return NOW end
NAMES={[1454]="Orgrimmar",[1443]="Desolace",[1434]="Stranglethorn Vale",[1417]="Arathi Highlands",[1456]="Thunder Bluff",[1458]="Undercity",[1441]="Thousand Needles",[1411]="Durotar",[1414]="Kalimdor",[1415]="Eastern Kingdoms"}
PARENT={[1454]=1414,[1443]=1414,[1456]=1414,[1441]=1414,[1411]=1414,[1434]=1415,[1417]=1415,[1458]=1415}
HERE=1454
C_Map={GetBestMapForUnit=function() return HERE end, GetMapInfo=function(m) if m==1414 or m==1415 then return {name=NAMES[m],mapType=2} end return {name=NAMES[m] or ("Zone"..m), mapType=3, parentMapID=PARENT[m] or 1414} end}
ONTAXI=false; UnitOnTaxi=function() return ONTAXI end
LEVEL=32; UnitLevel=function() return LEVEL end; UnitName=function() return "Jay" end; GetRealmName=function() return "" end
''')

# Nov 27 (new Alliance hunter): new quests vanished from the tracker.
# Nov 28: they stay only until you open the world map.
# 1) a quest we can't place (no zone data, header not a zone) is shown
# 2) a quest you just accepted stays even if it belongs to another zone
L.execute(r"""
NAMES[1429]="Elwynn Forest"; NAMES[1436]="Westfall"; PARENT[1429]=1415; PARENT[1436]=1415; NAMES[5000]="Fargodeep Mine"; PARENT[5000]=1429
LEVEL=8; HERE=1429
LOG={
 {title="Elwynn Forest", header=true},
 {title="Wolves Across the Border", level=6, id=33},
 {title="Riverpaw Gnoll Bounty", level=10, id=11},
 {title="Somewhere New", header=true},
 {title="A Forever Quest", level=8, id=990001},
 {title="Westfall", header=true},
 {title="The Forgotten Heirloom", level=9, id=64},
}
WATCH={}
local function find(v) for i,x in ipairs(WATCH) do if x==v then return i end end end
AetherLedger_Zones = AetherLedger_Zones or {}
AetherLedger_Zones[33]={1429,1429}; AetherLedger_Zones[11]={1429,1429}; AetherLedger_Zones[64]={1436,1436}
AetherLedger_Zones[990001]=nil
""")
L.execute(r'''
    local function idx(id) for i,q in ipairs(LOG) do if q.id==id then return i end end end
    C_QuestLog={
      GetNumQuestLogEntries=function() return #LOG end,
      GetInfo=function(i) local q=LOG[i]; return {title=q.title, level=q.level, isHeader=q.header, questID=q.id} end,
      GetQuestWatchType=function(id) for _,x in ipairs(WATCH) do if x==id then return 0 end end return nil end,
      IsComplete=function(id) return LOG[idx(id)].complete end,
      AddQuestWatch=function(id) WATCH[#WATCH+1]=id; EV.OnEvent(EV,"QUEST_WATCH_LIST_CHANGED",id,true) end,
      RemoveQuestWatch=function(id) for k,x in ipairs(WATCH) do if x==id then table.remove(WATCH,k) end end; EV.OnEvent(EV,"QUEST_WATCH_LIST_CHANGED",id,false) end,
      GetNumQuestWatches=function() return #WATCH end,
      GetQuestIDForQuestWatchIndex=function(n) return WATCH[n] end,
      GetMaxNumQuestsCanWatch=function() return 25 end,
      SetSelectedQuest=function(id) SEL=id end, SetAbandonQuest=function() end,
      AbandonQuest=function() local i=idx(SEL); ABANDONED=LOG[i].title; table.remove(LOG,i) end,
    }
    function Shown() local t={} for _,id in ipairs(WATCH) do local q=LOG[idx(id)]; t[#t+1]="["..q.level.."] "..q.title end return t end
    function UserWatch(i, on) if on then C_QuestLog.AddQuestWatch(LOG[i].id) else C_QuestLog.RemoveQuestWatch(LOG[i].id) end end
    ''')

L.execute(open('/home/claude/brand/AetherLedger/AetherLedger_Data.lua').read())
L.execute("""AetherLedger_Zones[33]={1429,1429}; AetherLedger_Zones[11]={1429,1429}; AetherLedger_Zones[64]={1436,1436}; AetherLedger_Zones[990001]=nil""")
L.execute("""HOOKS={}; hooksecurefunc=function(name, fn) local orig=_G[name]; _G[name]=function(...) local r=orig(...); fn(...); return r end end""")
L.execute("""WorldMapFrame = { shown=false, HookScript=function(s,n,fn) s.onShow=fn end }
function OpenMap() WorldMapFrame.shown=true; if WorldMapFrame.onShow then WorldMapFrame.onShow(WorldMapFrame) end; WorldMapFrame.shown=false end""")
L.execute(open('/home/claude/brand/AetherLedger/AetherLedger_Tracker.lua').read())
L.execute('for _,f in ipairs(FR) do if f.ev.QUEST_ACCEPTED then EV=f end end')
ok=True
def expect(name, got, want):
    global ok
    g = got == want; ok = ok and g
    print(("ok   " if g else "FAIL ") + name + ("" if g else "  got %r want %r" % (got, want)))
def shown(): return list(L.eval('Shown()').values())
# Nov 28: a quest given in Elwynn whose objectives the game shows in Westfall
# (like Deepmoss Spider Eggs: Ratchet giver, eggs in Stonetalon)
L.execute("""
OBJ = { [33] = 1436, [11] = 5000 }        -- 33: objectives in Westfall; 11: in a mine inside Elwynn
C_QuestLog.GetQuestUiMapID = function(id) return OBJ[id] or 0 end
local gmi = C_Map.GetMapInfo
C_Map.GetMapInfo = function(m) if m == 5000 then return { name = "Fargodeep Mine", mapType = 4, parentMapID = 1429 } end return gmi(m) end
""")
L.execute('NOW=0; EV.OnEvent(EV,"PLAYER_LOGIN"); NOW=11; Fire()')
s = shown()
expect("Elwynn: a quest whose objectives are in Westfall is left off", "[6] Wolves Across the Border" in s, False)
expect("Elwynn: objectives in a mine inside Elwynn count as Elwynn", "[10] Riverpaw Gnoll Bounty" in s, True)
L.execute('HERE=1436; NOW=NOW+10; EV.OnEvent(EV,"ZONE_CHANGED_NEW_AREA"); Fire()')
s = shown()
expect("Westfall: that quest shows where its objectives are", "[6] Wolves Across the Border" in s, True)
L.execute('C_QuestLog.GetQuestUiMapID = nil; HERE=1429; NOW=NOW+10; EV.OnEvent(EV,"ZONE_CHANGED_NEW_AREA"); Fire()')
expect("no answer from the game: back to the quest's home zone", "[6] Wolves Across the Border" in shown(), True)
# Nov 28 23:21: Forever's GetQuestUiMapID gives 0; the map's quest markers
# (GetQuestsOnMap) say where the objectives are
L.execute("""
C_QuestLog.GetQuestUiMapID = function() return 0 end
ONMAP = { [1436] = { { questID = 33 } }, [1429] = { { questID = 11 } } }
C_QuestLog.GetQuestsOnMap = function(m) return ONMAP[m] or {} end
C_Map.GetMapChildrenInfo = function(root, kind, all) return { { mapID = 1429 }, { mapID = 1436 } } end
""")
L.execute('HERE=1429; NOW=NOW+10; EV.OnEvent(EV,"ZONE_CHANGED_NEW_AREA"); Fire()')
expect("map markers: a quest with objectives in Westfall leaves the Elwynn tracker", "[6] Wolves Across the Border" in shown(), False)
expect("map markers: a quest with objectives here stays", "[10] Riverpaw Gnoll Bounty" in shown(), True)
L.execute('HERE=1436; NOW=NOW+10; EV.OnEvent(EV,"ZONE_CHANGED_NEW_AREA"); Fire()')
expect("map markers: it shows in Westfall", "[6] Wolves Across the Border" in shown(), True)
# Nov 28 23:32 (user's /run): Deepmoss Spider Eggs is listed on three maps
# because zone rectangles overlap: Barrens 31,4 (top edge), Ashenvale 38,87,
# Stonetalon 77,49. You stand in the Barrens (scanned first). The quest
# belongs to the map that has the spot well inside: Stonetalon.
L.execute("""
NAMES[1413]="The Barrens"; NAMES[1440]="Ashenvale"; NAMES[1442]="Stonetalon Mountains"
ONMAP = { [1413] = { { questID = 33, x = 0.3088, y = 0.0439 } },
          [1440] = { { questID = 33, x = 0.3825, y = 0.8733 } },
          [1442] = { { questID = 33, x = 0.7683, y = 0.4916 } },
          [1436] = { { questID = 11, x = 0.5, y = 0.98 } },
          [1429] = { { questID = 11, x = 0.5, y = 0.98 } } }
C_Map.GetMapChildrenInfo = function() return { {mapID=1413},{mapID=1440},{mapID=1442},{mapID=1429},{mapID=1436} } end
AetherLedger_Zones[33]={1413,1413}
LEVEL=6
""")
L.execute('HERE=1413; NOW=NOW+10; EV.OnEvent(EV,"ZONE_CHANGED_NEW_AREA"); Fire()')
expect("overlap: in the Barrens, a quest whose spot is inside Stonetalon is left off", "[6] Wolves Across the Border" in shown(), False)
L.execute('HERE=1442; NOW=NOW+10; EV.OnEvent(EV,"ZONE_CHANGED_NEW_AREA"); Fire()')
expect("overlap: it shows in Stonetalon", "[6] Wolves Across the Border" in shown(), True)
L.execute('HERE=1429; NOW=NOW+10; EV.OnEvent(EV,"ZONE_CHANGED_NEW_AREA"); Fire()')
expect("overlap: an exact tie goes to the zone you're in", "[10] Riverpaw Gnoll Bounty" in shown(), True)
L.execute("""
CreateVector2D = function(x, y) return { x = x, y = y, GetXY = function(v) return v.x, v.y end } end
C_Map.GetWorldPosFromMapPos = function(m, v) return 1, { m = m, x = v.x, y = v.y } end
C_Map.GetMapPosFromWorldPos = function(c, w, cont) return c, CreateVector2D(w.x, w.y) end
C_Map.GetMapInfoAtPosition = function(cont, x, y) return { mapID = 1440 } end   -- continent says Ashenvale
""")
L.execute('HERE=1440; NOW=NOW+10; EV.OnEvent(EV,"ZONE_CHANGED_NEW_AREA"); Fire()')
expect("continent map answer wins when the game has it", "[6] Wolves Across the Border" in shown(), True)
print("ALL OK" if ok else "FAILED"); sys.exit(0 if ok else 1)
