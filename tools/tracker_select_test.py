# Ledger 1.33.0 (user, Dec 25 07:12-07:21): the selected quest stays on the
# tracker across zones, continents and reloads, and hands over to the next
# quest of its chain; pinned quests show only in their own zones. His own
# log that morning (Sauce, 36, Riverglades), the real quest data, and a chain
# across the sea.
import os, re, sys, lupa.lua51 as l
R = os.path.dirname(os.path.realpath(__file__)) + '/../'; ok = True
def expect(label, got, want):
    global ok; good = got == want; ok &= good; print(("ok   " if good else "FAIL ") + label + ("" if good else "   got %r, want %r" % (got, want)))
src = open(R + 'tools/tracker_autopin_test.py').read(); mock = re.search(r"L\.execute\(r'''(.*?)'''\)", src, re.S).group(1)
L = l.LuaRuntime(unpack_returned_tuples=True); L.execute(mock)
for f in ('Data', 'Plan', 'DungeonData', 'ObjectiveSpots'): L.execute(open(R + 'AetherLedger/AetherLedger_%s.lua' % f, encoding='utf-8').read())
L.execute(r'''
UnitLevel = function() return 36 end; UnitName = function(u) if u == "player" then return "Sauce" end return u == "questnpc" and TALK or nil end
MAPS = { [2548]="Riverglades", [1443]="Desolace", [1435]="Swamp of Sorrows", [1453]="Stormwind City", [1424]="Hillsbrad Foothills", [1417]="Arathi Highlands", [1437]="Wetlands", [1413]="The Barrens", [1455]="Ironforge", [1441]="Thousand Needles", [1440]="Ashenvale" }
C_QuestLog.GetQuestUiMapID = nil
HERE = 2548; C_Map.GetBestMapForUnit = function() return HERE end; AetherLedger_API = nil
LOG = { {h="Riverglades"}, {id=95330,t="Love Thy Neighbor",lv=37}, {h="Desolace"}, {id=1373,t="Ongeku",lv=37}, {id=261,t="Down the Scarlet Path",lv=39}, {id=6134,t="Ghost-o-plasm Round Up",lv=39},
        {h="Stormwind City"}, {id=538,t="Southshore",lv=38,done=true} }
AetherLedgerDB = { manualWatchVersion = 2, manualWatch = { ["Sauce-"] = { keep = { [6134]=true, [1373]=true, [261]=true }, hide = {}, fresh = {}, freshMoved = true, groupPinsCleared = true } } }
-- a chain of our own: 900001 (Desolace) -> 900002 (Wetlands); 900003 isn't in the data
AetherLedger_Data[900001] = {"Across the Sea",30,44,1443,50,50,"Tess","A",0,0,44,3}; AetherLedger_Data[900002] = {"Across the Sea",30,44,1437,50,50,"Orin","A",0,0,44,3,{900001}}
AetherLedger_Data[900004] = {"Bread",30,36,1437,50,50,"Orin","A",0,0,36,1}
AetherLedger_Zones[900001] = {1443,1437}; AetherLedger_Zones[900002] = {1437,1443}; AetherLedger_Zones[900004] = {1437,1437}
AetherLedger_Internal = { DATA = AetherLedger_Data, F = { KIND = 16, PRE_ANY = 13, PRE_ALL = 14 } }
AetherLedger_Learn = { _internal = { seed = { data = { [900002]=true, [900004]=true } } } }
function HAS(id) for _, w in ipairs(WATCH) do if w == id then return true end end return false end
function DROP(id) for i, e in ipairs(LOG) do if e.id == id then table.remove(LOG, i) end end C_QuestLog.RemoveQuestWatch(id) end
function GO(z) HERE = z; NOW = NOW + 10; EV.OnEvent(EV, "ZONE_CHANGED_NEW_AREA"); Fire(); Fire() end
-- (the "which zone?" window needs frames that answer)
do local mt = {}; mt.__index = function(_, k) return function(s) if k == "IsShown" then return ZPUP end if k == "Show" and s.zp then ZPUP = true end if k == "Hide" and s.zp then ZPUP = false end return setmetatable({}, mt) end end
  local old = CreateFrame; CreateFrame = function(kind, name, ...) if name == "AetherLedgerZonePick" then return setmetatable({ zp = true }, mt) end
    local f = old(kind, name, ...); if kind == "Button" then return setmetatable({}, mt) end return f end end
ZPUP = false
function LOAD(src)
  FRAMES = {}; EV = nil; assert(loadstring(src))()
  for _, f in ipairs(FRAMES) do if f.ev.GLOBAL_MOUSE_DOWN and f.onEvent then local h = f; EV = { OnEvent = function(_, ...) h.onEvent(h, ...) end } end end
  EV.OnEvent(EV, "PLAYER_LOGIN"); NOW = NOW + 20; Fire(); Fire()
end
function PICK(id) AetherLedger_Tracker.Select(id); Fire() end
function TAKE(id, npc) TALK = npc; EV.OnEvent(EV, "QUEST_DETAIL"); EV.OnEvent(EV, "QUEST_ACCEPTED", id); NOW = NOW + 3; Fire() end
''')
T = open(R + 'AetherLedger/AetherLedger_Tracker.lua', encoding='utf-8').read(); L.globals().LOAD(T); g = L.globals()
has = lambda *i: tuple(bool(g.HAS(x)) for x in i); sel = lambda: L.eval('AetherLedger_Tracker.Selected()'); top = lambda: L.eval('WATCH[1]')
expect("Riverglades: its own quest, and none of the pinned Desolace ones", has(95330, 1373, 261, 6134), (True, False, False, False))
expect("...the finished one still says where to go", (has(538), L.eval('AetherLedger_Tracker.ElsewhereZone(538)')), ((True,), "Hillsbrad Foothills"))
g.GO(1443); expect("back in Desolace: all three return", has(95330, 1373, 261, 6134), (False, True, True, True))
g.GO(1435); expect("Swamp of Sorrows: only Ongeku, whose shard is there", has(1373, 261, 6134), (True, False, False))
expect("the pins are still saved", L.eval('(function() local k=AetherLedgerDB.manualWatch["Sauce-"].keep; return k[1373] and k[261] and k[6134] end)()'), True)
# Deepmoss Spider Eggs (Toast, Dec 31 15:21): pinned, taken in Ratchet, eggs in Stonetalon, and it sat on the Barrens tracker
L.execute('C_QuestLog.GetQuestUiMapID = function(id) return id == 1069 and 1442 or 0 end; MAPS[1442] = "Stonetalon Mountains"; table.insert(LOG,{id=1069,t="Deepmoss Spider Eggs",lv=36}); AetherLedgerDB.manualWatch["Sauce-"].keep[1069]=true')
g.GO(1413); a = has(1069); g.GO(1442); b = has(1069); expect("a pinned quest shows where you do it, not where you got it", (a, b), ((False,), (True,)))
L.execute('for _, e in ipairs(LOG) do if e.id == 1069 then e.done = true end end'); g.GO(1413); expect("...and once it's done, where you hand it in", has(1069), (True,))
L.execute('DROP(1069); C_QuestLog.GetQuestUiMapID = nil'); g.GO(1435)
# selected: a red one, across the sea
L.execute('table.insert(LOG, {id=900001,t="Across the Sea",lv=44})'); g.GO(2548); expect("a red quest from elsewhere isn't there", has(900001), (False,))
g.PICK(900001); expect("...until you select it: there, and on top", (has(900001), top()), ((True,), 900001))
for z in (1443, 1437, 1453): g.GO(z); expect("...in %s too, on top" % L.eval('MAPS[%d]' % z), (has(900001), top()), ((True,), 900001))
g.LOAD(T); expect("...and after a reload", (sel(), has(900001), top()), (900001, (True,), 900001))
g.GO(2548)
# on the way with it, the "which zone?" window keeps quiet
g.GO(1455); expect("a zone with nothing for you, a quest selected: no window", L.eval('ZPUP'), False); g.GO(2548)
# pinned from afar: in sight until you leave this zone
L.execute('''NOW=NOW+20; QuestMapFrame={}; GetMouseFoci=function() return {QuestMapFrame} end; IsShiftKeyDown=function() return true end; EV.OnEvent(EV,"GLOBAL_MOUSE_DOWN","LeftButton")
table.insert(LOG,{id=900006,t="Far",lv=36}); AetherLedger_Zones[900006]={1443,1443}; C_QuestLog.AddQuestWatch(900006); IsShiftKeyDown=nil; GetMouseFoci=nil; QuestMapFrame=nil; NOW=NOW+5; AetherLedger_Tracker.Apply()''')
a = has(900006); g.GO(1437); b = has(900006); g.GO(2548); c = has(900006); g.GO(1443); expect("pinned from another zone: here until you leave, then only at home", (a, b, c, has(900006)), ((True,), (False,), (False,), (True,))); L.execute('DROP(900006)'); g.GO(2548)
# hand in, the next one from someone else, days later
L.execute('TALK="Orin"; EV.OnEvent(EV,"QUEST_COMPLETE"); DROP(900001); EV.OnEvent(EV,"QUEST_TURNED_IN",900001); NOW=NOW+3; Fire()'); expect("handed in: nothing selected", sel(), None)
L.execute('table.insert(LOG,{id=900004,t="Bread",lv=36})'); g.TAKE(900004, "Orin"); expect("a quest outside the chain, same NPC: not selected", sel(), None)
g.LOAD(T); L.execute('NOW=NOW+90000; table.insert(LOG,{id=900002,t="Across the Sea",lv=44})'); g.TAKE(900002, "Someone Else")
expect("the chain's next quest takes its place, a reload and a day later", (sel(), has(900002), top()), (900002, (True,), 900002))
# a quest our data doesn't know: the same NPC, right after
L.execute('TALK="Orin"; EV.OnEvent(EV,"QUEST_COMPLETE"); EV.OnEvent(EV,"QUEST_TURNED_IN",900002); DROP(900002); NOW=NOW+5; table.insert(LOG,{id=900003,t="New to Us",lv=40})'); g.TAKE(900003, "Orin"); expect("an unknown quest from the same NPC right after: selected", sel(), 900003)
L.execute('TALK="Orin"; EV.OnEvent(EV,"QUEST_COMPLETE"); EV.OnEvent(EV,"QUEST_TURNED_IN",900003); DROP(900003); NOW=NOW+200; table.insert(LOG,{id=900005,t="Later",lv=36})'); g.TAKE(900005, "Orin"); expect("...three minutes later: not", sel(), None)
g.GO(1455); expect("...and nothing selected: it asks which zone, as before", L.eval('ZPUP'), True); g.GO(2548)
g.PICK(261); g.PICK(6134); expect("one at a time: the last one you picked", (sel(), has(6134, 261)), (6134, (True, False)))
L.execute('NOW=NOW+20; C_QuestLog.RemoveQuestWatch(6134); Fire()'); expect("untracking it ends that", (sel(), has(6134)), (None, (False,)))
g.PICK(538); expect("a finished one selected: on top, still says where", (top(), L.eval('AetherLedger_Tracker.ElsewhereZone(538)')), (538, "Hillsbrad Foothills"))
L.execute('for i,e in ipairs(LOG) do if e.id==538 then table.remove(LOG,i) end end; EV.OnEvent(EV,"QUEST_REMOVED",538); NOW=NOW+3; Fire()'); expect("abandoned: nothing selected", sel(), None)
L.execute('table.insert(LOG,{id=95772,t="Songblade Search",lv=31}); AetherLedgerDB.manualWatch["Sauce-"].keep[95772]=true'); g.GO(2548); a = has(95772); g.GO(1437); expect("a pinned dungeon quest: only by its entrance", (a, has(95772)), ((False,), (True,)))
L.execute('HERE=nil; GetInstanceInfo=function() return "Excavation Site: Wetlands","party" end; NOW=NOW+10; AetherLedger_Tracker.Apply()'); expect("...and inside", has(95772), (True,))
L.execute('GetInstanceInfo=nil; OUT={}; HERE=2548; AetherLedger_Tracker.Select(95330); AetherLedger_Tracker.Explain()'); out = "\n".join(L.eval('OUT').values()); expect("/ledger tracker says so", "selected by you" in out and "pinned by you (shown in its own zones)" in out, True)
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
