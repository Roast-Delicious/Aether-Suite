# AetherLedger 1.27.6 (Dec 14, user's screenshot 16:42): Roast, level 30 in the
# Barrens, plan Wetlands. Songblade Search (Dungeon) and The Thandol Span (Elite)
# sat on the tracker:
# 1. Songblade was "pinned by you" though the user never tracked it: the game's
#    own tracking counted as his while the map was open. Now only a shift-click
#    or a click on a check box counts; old elite/dungeon pins are cleared once.
# 2. Forever's dungeons (Excavation Site: Wetlands, ...) weren't on our dungeon
#    list or among the dungeon headings.
# 3. Thandol Span: the game says elite in the tag table's isElite field.
# Same log as the screenshot, with the real Ledger data.
import lupa.lua51 as l, sys
ok = True
def expect(label, got, want):
    global ok
    good = got == want; ok &= good
    print(("ok   " if good else "FAIL ") + label + ("" if good else "   got %r, want %r" % (got, want)))
L = l.LuaRuntime(unpack_returned_tuples=True)
L.execute(r'''
OUT = {}
print = function(...) local t = {} for i = 1, select("#", ...) do t[i] = tostring((select(i, ...))) end OUT[#OUT+1] = table.concat(t, " ") end
UnitLevel = function() return 30 end; UnitName = function() return "Roast" end; GetRealmName = function() return "" end
UnitClass = function() return "Hunter", "HUNTER" end
InCombatLockdown = function() return false end; UnitOnTaxi = function() return false end
NOW = 1000; GetTime = function() return NOW end
TIMERS = {}; C_Timer = { After = function(t, f) TIMERS[#TIMERS+1] = f end }
function Fire() for _ = 1, 3 do local t = TIMERS; TIMERS = {}; for _, f in ipairs(t) do f() end end end
-- The log as the game gives it: titles without the tracker's "[31+]" or "(Elite)".
LOG = {
 {h="Dustwallow Marsh"}, {id=1133, t="Journey to Astranaar", lv=20, done=true}, {id=1117, t="Highperch Venom", lv=30},
 {h="Ironforge"}, {id=1453, t="Reclaimers' Business in Desolace", lv=33, done=true}, {id=707, t="Ironband Wants You!", lv=37, done=true},
 {h="Stranglethorn Vale"}, {id=198, t="Supplies to Private Thorsen", lv=32, done=true},
 {h="Wetlands"}, {id=324, t="The Lost Ingots", lv=29}, {id=98230, t="This Land Was Their Land", lv=29},
   {id=631, t="The Thandol Span", lv=31, tag={tagID=0, isElite=true}},
 {h="Excavation Site: Wetlands"}, {id=95772, t="Songblade Search", lv=31},
}
WATCH = {}
C_QuestLog = {
  GetNumQuestLogEntries = function() return #LOG end,
  GetInfo = function(i) local e = LOG[i]; if e.h then return { isHeader = true, title = e.h } end
             return { questID = e.id, title = e.t, level = e.lv } end,
  GetQuestWatchType = function(id) for _, w in ipairs(WATCH) do if w == id then return 0 end end end,
  IsComplete = function(id) for _, e in ipairs(LOG) do if e.id == id then return e.done or false end end return false end,
  AddQuestWatch = function(id) table.insert(WATCH, 1, id); if EV then EV.OnEvent(EV, "QUEST_WATCH_LIST_CHANGED", id, true) end end,
  RemoveQuestWatch = function(id) for i, w in ipairs(WATCH) do if w == id then table.remove(WATCH, i) end end
                     if EV then EV.OnEvent(EV, "QUEST_WATCH_LIST_CHANGED", id, false) end end,
  GetNumQuestWatches = function() return #WATCH end,
  GetQuestIDForQuestWatchIndex = function(i) return WATCH[i] end,
  GetMaxNumQuestsCanWatch = function() return 25 end,
  -- The game's objective area (the tracker asks it first): Lost Ingots is filed under Duskwood in
  -- QuestieDB (zoneOrSort 10), but its objectives are in the Wetlands, as the game says.
  GetQuestUiMapID = function(id) if id == 324 then return 1437 end return 0 end,
  GetQuestTagInfo = function(id) for _, e in ipairs(LOG) do if e.id == id then return e.tag end end end,
}
MAPS = { [1413]="The Barrens", [1437]="Wetlands", [1445]="Dustwallow Marsh", [1455]="Ironforge",
  [1434]="Stranglethorn Vale", [1440]="Ashenvale", [1443]="Desolace", [1432]="Loch Modan", [1441]="Thousand Needles" }
C_Map = { GetBestMapForUnit = function() return 1413 end,
  GetMapInfo = function(m) if MAPS[m] then return { name = MAPS[m], mapType = 3, parentMapID = 12 } end return { name = "Kalimdor", mapType = 2 } end }
AetherLedger_API = { Plan = function() return 1437 end }
-- Saved from before: the old rule pinned Songblade (Roast's AetherLedger.lua, Dec 14 16:41).
AetherLedgerDB = { manualWatchVersion = 2, manualWatch = { ["Roast-"] = { keep = { [95772] = true }, hide = {}, fresh = {}, freshMoved = true } } }
EV = nil
FRAMES = {}
CreateFrame = function() local f = setmetatable({ ev = {} }, { __index = function() return function() end end })
  f.RegisterEvent = function(self, e) self.ev[e] = true end
  f.SetScript = function(self, k, fn) if k == "OnEvent" then self.onEvent = fn end end; FRAMES[#FRAMES+1] = f; return f end
hooksecurefunc = function() end
''')
B = '/home/claude/brand/AetherLedger/'
import re
for f in ('AetherLedger_Data.lua', 'AetherLedger_Plan.lua', 'AetherLedger_DungeonData.lua'):
    L.execute(open(B + f, encoding='utf-8').read())
# AetherLedger.lua needs the whole UI; take just its dungeon headings table.
src = open(B + 'AetherLedger.lua', encoding='utf-8').read()
L.execute(re.search(r'local DUNGEON_ZONE = \{.*?\n\}\n', src, re.S).group(0) + 'AetherLedger_DungeonZone = DUNGEON_ZONE')
L.execute(open(B + 'AetherLedger_Tracker.lua', encoding='utf-8').read())
def ids():
    return [L.eval('WATCH[%d]' % i) for i in range(1, L.eval('#WATCH') + 1)]
# The tracker's event frame: the one that registers the mouse event; EV calls its handler.
L.execute('''TEV = nil
for _, f in ipairs(FRAMES) do if f.ev.GLOBAL_MOUSE_DOWN and f.onEvent then TEV = f end end
EV = TEV and { OnEvent = function(_, ...) TEV.onEvent(TEV, ...) end } or nil''')
expect("the tracker listens for mouse clicks (GLOBAL_MOUSE_DOWN)", L.eval('TEV ~= nil'), True)

L.execute('AetherLedger_Tracker.Apply()')
s = ids()
expect("screenshot: Songblade Search (dungeon) is off the tracker", 95772 in s, False)
expect("screenshot: The Thandol Span (elite, isElite) is off the tracker", 631 in s, False)
expect("screenshot: the Wetlands quests at your level stay", 324 in s and 98230 in s, True)
expect("screenshot: finished quests to hand in elsewhere stay", all(i in s for i in (1133, 198, 1453, 707)), True)
expect("Songblade's old pin is cleared once", L.eval('AetherLedgerDB.manualWatch["Roast-"].keep[95772]'), None)
L.execute('function IDS(kind) local h = AetherLedger_Tracker.GroupQuests(); local t = {} for _, q in ipairs(h[kind]) do t[#t+1] = q.id end table.sort(t); return table.concat(t, ",") end')
expect("counter: Dungeon has Songblade", L.eval('IDS("dungeon")'), "95772")
expect("counter: Elite has Thandol Span", L.eval('IDS("elite")'), "631")

# Pins from now on.
L.execute('NOW = NOW + 20; AetherLedger_Tracker.Apply(); Fire()')
# The game tracks Highperch Venom by itself (e.g. you clicked its pin) with the map open.
L.execute('WorldMapFrame = { IsVisible = function() return true end }; NOW = NOW + 20; C_QuestLog.AddQuestWatch(1117); Fire()')
expect("the game tracking a quest with the map open isn't a pin", L.eval('AetherLedgerDB.manualWatch["Roast-"].keep[1117]'), None)
expect("...and the tracker goes back to the way it should be", 1117 in ids(), False)
# A tick in the quest log's check box: a mouse-down on a CheckButton just before.
L.execute('''BOX = { GetObjectType = function() return "CheckButton" end }
GetMouseFoci = function() return { BOX } end
NOW = NOW + 20; EV.OnEvent(EV, "GLOBAL_MOUSE_DOWN", "LeftButton"); NOW = NOW + 0.2
C_QuestLog.AddQuestWatch(1117); GetMouseFoci = nil; Fire()''')
expect("ticking its box pins it", L.eval('AetherLedgerDB.manualWatch["Roast-"].keep[1117]'), True)
expect("...and it stays on the tracker", 1117 in ids(), True)
# The newer quest log's box may be a plain button: its row calls it Checkbox.
L.execute('''ROW = {}; ROWBOX = { GetObjectType = function() return "Button" end, GetParent = function() return ROW end }
ROW.Checkbox = ROWBOX
GetMouseFoci = function() return { ROWBOX } end
NOW = NOW + 20; EV.OnEvent(EV, "GLOBAL_MOUSE_DOWN", "LeftButton"); NOW = NOW + 0.2
C_QuestLog.AddQuestWatch(98230); GetMouseFoci = nil; Fire()''')
expect("ticking a row's Checkbox button pins it too", L.eval('AetherLedgerDB.manualWatch["Roast-"].keep[98230]'), True)
# A box click long ago doesn't count for a later game-made change.
L.execute('''GetMouseFoci = function() return { BOX } end
NOW = NOW + 20; EV.OnEvent(EV, "GLOBAL_MOUSE_DOWN", "LeftButton"); GetMouseFoci = nil; NOW = NOW + 5
C_QuestLog.AddQuestWatch(324); Fire()''')
expect("a box click 5 s earlier doesn't count", L.eval('AetherLedgerDB.manualWatch["Roast-"].keep[324]'), None)
# A click on something else (a map pin) doesn't count.
L.execute('''PIN = { GetObjectType = function() return "Button" end }
GetMouseFoci = function() return { PIN } end
NOW = NOW + 20; EV.OnEvent(EV, "GLOBAL_MOUSE_DOWN", "LeftButton"); NOW = NOW + 0.2
C_QuestLog.AddQuestWatch(631); GetMouseFoci = nil; Fire()''')
expect("clicking a map pin doesn't pin the quest", L.eval('AetherLedgerDB.manualWatch["Roast-"].keep[631]'), None)
expect("...and the elite stays off", 631 in ids(), False)
# Shift alone doesn't (Dec 25: Shift key bindings), a shift-click on a quest does.
L.execute('IsShiftKeyDown = function() return true end; NOW = NOW + 20; C_QuestLog.AddQuestWatch(631); IsShiftKeyDown = nil; Fire()')
expect("Shift held while the game tracks a quest isn't a pin", L.eval('AetherLedgerDB.manualWatch["Roast-"].keep[631]'), None)
L.execute('''ObjectiveTrackerFrame = {}; QROW = { GetParent = function() return ObjectiveTrackerFrame end, GetObjectType = function() return "Button" end }
IsShiftKeyDown = function() return true end; GetMouseFoci = function() return { QROW } end
NOW = NOW + 20; EV.OnEvent(EV, "GLOBAL_MOUSE_DOWN", "LeftButton"); NOW = NOW + 0.1
C_QuestLog.AddQuestWatch(631); IsShiftKeyDown = nil; GetMouseFoci = nil; Fire()''')
expect("shift-click pins it (even an elite)", L.eval('AetherLedgerDB.manualWatch["Roast-"].keep[631]'), True)
L.execute('SAVEHERE = C_Map.GetBestMapForUnit; C_Map.GetBestMapForUnit = function() return 1437 end; NOW = NOW + 10; AetherLedger_Tracker.Apply()')
expect("...and it shows in its zone, elite or not", 631 in ids(), True)
L.execute('C_Map.GetBestMapForUnit = SAVEHERE; NOW = NOW + 10; AetherLedger_Tracker.Apply()')
expect("a pin made now isn't cleared again (once only)", L.eval('AetherLedgerDB.manualWatch["Roast-"].groupPinsCleared'), True)
# Taking one off still counts from anywhere.
L.execute('WorldMapFrame = nil; NOW = NOW + 20; C_QuestLog.RemoveQuestWatch(98230); Fire()')
expect("untracking still counts as yours", L.eval('AetherLedgerDB.manualWatch["Roast-"].hide[98230]'), True)
# /ledger tracker says what the game reports
L.execute('OUT = {}; AetherLedger_Tracker.Explain()')
out = "\n".join(L.eval('OUT').values())
line = [x for x in out.splitlines() if "Thandol" in x]
expect("/ledger tracker shows the game's tag", bool(line) and "tag 0/nil/isElite" in line[0] and "elite" in line[0], True)
line = [x for x in out.splitlines() if "Songblade" in x]
expect("/ledger tracker shows dungeon for Songblade", bool(line) and "dungeon" in line[0], True)

# Data: Forever's dungeons are on the lists.
excav = [95646, 95647, 95663, 95664, 95682, 95697, 95737, 95772, 98815]
expect("Excavation Site quests are dungeon quests", all(L.eval('AetherLedger_DungeonQuests[%d] == true' % i) for i in excav), True)
expect("Songblade's dungeon is Excavation Site: Wetlands", L.eval('AetherLedger_QuestDungeon[95772]'), "Excavation Site: Wetlands")
expect("Drowned City and Ruins of Lordaeron quests too",
       [L.eval('AetherLedger_QuestDungeon[%d]' % i) for i in (95775, 92415)], ["The Drowned City", "Ruins of Lordaeron"])
forever = ["Excavation Site: Wetlands", "City of Dalaran", "Hall of Thanes", "Ruins of Lordaeron", "The Drowned City",
           "Alcaz Prison", "Blackmaw Hold", "Krol'dok Stronghold", "The Shaper's Terrace"]
expect("every Forever dungeon is a dungeon heading", [n for n in forever if L.eval('AetherLedger_DungeonZone[%r]' % n) is None], [])
expect("...and has a level range (soloable rule)", [n for n in forever if L.eval('AetherLedger_DungeonLevels[%r]' % n) is None], [])
expect("The Thandol Span isn't a dungeon quest", L.eval('AetherLedger_DungeonQuests[631]'), None)
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
