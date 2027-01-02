# Green quests in the cleanup window (AetherLedger 1.18.0, Dec 4 14:58,
# layout A): green quests that lead nowhere are offered (each your call),
# except ready to turn in, dungeon/elite, class/profession, nearly done,
# handed in on your route. The window opens by itself near a full log.
import lupa.lua51 as l, sys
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
GetTime=function() return 0 end
C_Map={GetBestMapForUnit=function() return 1417 end, GetMapInfo=function(m) return {name=({[1417]="Arathi Highlands",[1424]="Hillsbrad Foothills"})[m] or ("Zone"..m), mapType=3, parentMapID=1415} end}
UnitOnTaxi=function() return false end
LEVEL=41; UnitLevel=function() return LEVEL end; UnitName=function() return "Jay" end; GetRealmName=function() return "" end
AetherLedger_Zones = {}
-- { name, req, level, map, x, y, giver, side, races, classes, top, len, ..., [16] kind }
AetherLedger_Data = {
 [101]={"Bracers of Binding",30,36,1417,50,50,"A","H",0,0,36,1},
 [102]={"Leads On",30,36,1417,50,50,"A","H",0,0,40,2},
 [103]={"Ready One",30,37,1417,50,50,"A","H",0,0,37,1},
 [104]={"Group One",30,36,1417,50,50,"A","H",0,0,36,1},
 [105]={"Almost",30,36,1417,50,50,"A","H",0,0,36,1},
 [106]={"Class Thing",30,36,1417,50,50,"A","H",0,0,36,1,nil,nil,nil,"c"},
 [107]={"Old Gray",20,30,1417,50,50,"A","H",0,0,30,1},
 [108]={"Yellow",36,40,1417,50,50,"A","H",0,0,40,1},
 [109]={"On The Way",30,37,1417,50,50,"A","H",0,0,37,1},
 [110]={"Dungeon One",30,36,1417,50,50,"A","H",0,0,36,1},
 [111]={"Stones of Binding",30,37,1417,50,50,"A","H",0,0,37,1},
}
AetherLedger_Plan = {
 [101]={0,0,0,0,1417,40,60}, [109]={0,0,0,0,1417,70.5,30.2}, [111]={0,0,0,0,1424,60,20}, [104]={1,0,0,0,1417,10,10},
}
AetherLedger_DungeonZone = { ["Shadowfang Keep"] = "Silverpine Forest" }
ROUTE = { { map = 1417, spot = { x = 0.70, y = 0.30 } } }
AetherLedger_API = { Route = function() return ROUTE end }
REW = { [101] = { xp = 1450, items = {}, choices = {} }, [111] = { xp = 1800, items = {}, choices = { { name = "Cloak" } } } }
AetherLedger_Rewards = { Get = function(id) return REW[id] end }
OBJ = { [101] = { { numFulfilled = 2, numRequired = 5 } }, [105] = { { numFulfilled = 4, numRequired = 5 } } }
LOG={
 {title="Arathi Highlands", header=true},
 {title="Bracers of Binding", level=36, id=101},
 {title="Leads On", level=36, id=102},
 {title="Ready One", level=37, id=103, complete=true},
 {title="Group One", level=36, id=104},
 {title="Almost", level=36, id=105},
 {title="Class Thing", level=36, id=106},
 {title="Old Gray", level=30, id=107},
 {title="Yellow", level=40, id=108},
 {title="On The Way", level=37, id=109},
 {title="Shadowfang Keep", header=true},
 {title="Dungeon One", level=36, id=110},
 {title="Hillsbrad Foothills", header=true},
 {title="Stones of Binding", level=0, id=111},
}
MAXQ = 40
local function idx(id) for i,q in ipairs(LOG) do if q.id==id then return i end end end
WATCH={}
C_QuestLog={
  GetNumQuestLogEntries=function() return #LOG end,
  GetInfo=function(i) local q=LOG[i]; return {title=q.title, level=q.level, isHeader=q.header, questID=q.id, suggestedGroup=q.group} end,
  GetQuestWatchType=function() return nil end,
  IsComplete=function(id) return LOG[idx(id)].complete end,
  AddQuestWatch=function(id) WATCH[#WATCH+1]=id end, RemoveQuestWatch=function() end,
  GetNumQuestWatches=function() return #WATCH end, GetQuestIDForQuestWatchIndex=function(n) return WATCH[n] end,
  GetMaxNumQuestsCanWatch=function() return 25 end,
  GetMaxNumQuestsCanAccept=function() return MAXQ end,
  GetQuestObjectives=function(id) return OBJ[id] or {} end,
  SetSelectedQuest=function(id) SEL=id end, SetAbandonQuest=function() end,
  AbandonQuest=function() local i=idx(SEL); ABANDONED=LOG[i].title; table.remove(LOG,i) end,
}
hooksecurefunc=function() end
''')
L.execute(open('/home/claude/brand/AetherLedger/AetherLedger_Tracker.lua').read())
ok = True
def expect(name, got, want):
    global ok; good = got == want; ok &= good
    print(("ok   " if good else "FAIL ") + name + ("" if good else "   got %r, want %r" % (got, want)))
L.execute('G = AetherLedger_Tracker_GreenCleanup()')
ids = [L.eval('G[%d].quest.id' % i) for i in range(1, L.eval('#G') + 1)]
expect("offered: only the green quests that lead nowhere (Bracers 36, Stones 37)", ids, [101, 111])
expect("...not: chain leads on, ready, group/elite, nearly done (4/5), class quest, on your route, dungeon", True, True)
expect("Bracers: ~XP, turned in in Arathi, 2/5", (L.eval('G[1].xp'), L.eval('G[1].turnIn'), L.eval('G[1].done'), L.eval('G[1].need'), L.eval('G[1].reward')), (1450, "Arathi Highlands", 2, 5, False))
expect("Stones: the game says level 0, our data says 37; it has a reward", (L.eval('G[2].level'), L.eval('G[2].reward')), (37, True))
# the window, layout A
L.execute('AetherLedger_Tracker.ShowCleanup()')
W = 'AetherLedgerCleanup'
expect("window: the log count at the top", L.eval(W + '.count.text'), "Quest log 11 / 40")
expect("...gray section first", (L.eval(W + '.grayHead.shown'), L.eval(W + '.rows[1].text.text')), (True, "|cff9d9d9d[30]|r Old Gray"))
expect("...then the green section", (L.eval(W + '.greenHead.shown'), L.eval(W + '.greens[1].text.text')), (True, "|cff40bf40[36] Bracers of Binding|r"))
sub = L.eval(W + '.greens[1].sub.text')
expect("...second line: XP, where it's handed in, progress", ("~1,450 XP" in sub, "turn in: Arathi Highlands" in sub, "2/5" in sub), (True, True, True))
expect("...a reward tag on Stones of Binding only", (L.eval(W + '.greens[1].tag.text'), L.eval(W + '.greens[2].tag.text')), ("", "reward"))
# Abandon: first click asks, second drops
L.execute('local b = ' + W + '.greens[1].drop; b.OnClick(b)')
expect("first click: Sure?", L.eval('ABANDONED'), None)
L.execute('local b = ' + W + '.greens[1].drop; b.OnClick(b)')
expect("second click: dropped", L.eval('ABANDONED'), "Bracers of Binding")
# near full: opens by itself once, and again only after it has room again
L.execute(W + ':Hide(); MAXQ = 15')       # 10 quests in the log now: 5 free
expect("log nearly full (10/15): opens by itself", (L.eval('AetherLedger_Tracker.NearFull()'), L.eval(W + '.shown')), (True, True))
L.execute(W + ':Hide()')
expect("...not again at the next quest", L.eval('AetherLedger_Tracker.NearFull()'), False)
L.execute('MAXQ = 40; AetherLedger_Tracker.NearFull(); MAXQ = 15')
expect("...room again, then full again: opens again", L.eval('AetherLedger_Tracker.NearFull()'), True)
L.execute(W + ':Hide(); MAXQ = 40; AetherLedger_Tracker.NearFull(); MAXQ = 15; AetherLedgerDB = { cleanupNearFull = false }')
expect("switched off: doesn't open", L.eval('AetherLedger_Tracker.NearFull()'), False)
L.execute('AetherLedgerDB = {}; COMBAT = true')
expect("in combat: waits", L.eval('AetherLedger_Tracker.NearFull()'), False)
# Jan 2 06:19, Toast, 28, in Hillsbrad: dungeon quests offered as gray, and a quest done right there as green
L.execute("""LEVEL = 41; COMBAT = false
AetherLedger_Data[120] = {"Rath'mael",15,22,1420,65,60,"K","H",0,0,22,1}; AetherLedger_Data[121] = {"Vantages",19,36,1424,64,53,"M","H",0,0,36,1}
AetherLedger_Plan[121] = {0,1417,72,51,1424,64,53}
LOG[#LOG+1] = {title="Shadowfang Keep", header=true}; LOG[#LOG+1] = {title="Rath'mael", level=22, id=120}
LOG[#LOG+1] = {title="Arathi Highlands", header=true}; LOG[#LOG+1] = {title="Vantages", level=36, id=121}
function GRAY() local o = {} for _, q in ipairs(AetherLedger_Tracker.Gray()) do o[#o+1] = q.id end return table.concat(o, " ") end
function GREEN() local o = {} for _, g in ipairs(AetherLedger_Tracker_GreenCleanup()) do o[#o+1] = g.quest.id end return " " .. table.concat(o, " ") .. " " end""")
expect("a gray dungeon quest isn't offered", L.eval('GRAY()'), "107")
expect("a green quest done in this zone isn't offered", " 121 " in L.eval('GREEN()'), False)
L.execute('C_Map.GetBestMapForUnit = function() return 1424 end'); expect("...in another zone it is", " 121 " in L.eval('GREEN()'), True)
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
