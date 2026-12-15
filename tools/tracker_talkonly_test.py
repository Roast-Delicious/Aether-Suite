# AetherLedger 1.27.7 (user's /ledger tracker, Dec 14 18:40): Songblade Search
# (Dungeon) and The Thandol Span (Elite) are "go find someone" quests with no
# objectives, so the game calls them complete from the start, and "ready to
# turn in" kept them on the tracker past the elite/dungeon rule. Their hand-in
# is inside the dungeon / the elite area, so they now count as not done:
# off the tracker, in the counter. A quest whose objectives you finished still
# stays (ready), and so does a walk-to quest that isn't elite or a dungeon.
# The game's tags are real in Forever: 1/Elite, 81/Dungeon (same output).
import lupa.lua51 as l, re, sys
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
ELITE, DUNGEON = { tagID = 1, tagName = "Elite" }, { tagID = 81, tagName = "Dungeon" }
-- From the user's /ledger tracker (level 30). obj = objectives the game lists.
LOG = {
 {h="Wetlands"},
   {id=631, t="The Thandol Span", lv=31, done=true, obj={}, tag=ELITE},            -- find Ol' Rustlocke
   {id=98230, t="This Land Was Their Land", lv=29, done=true, obj={}},             -- find Howin: not elite
   {id=324, t="The Lost Ingots", lv=29, obj={{numRequired=5, numFulfilled=1}}},
   {id=630, t="Carnage", lv=30, obj={{numRequired=1, numFulfilled=0}}, tag=ELITE},
 {h="Excavation Site: Wetlands"},
   {id=95772, t="Songblade Search", lv=31, done=true, obj={}, tag=DUNGEON},        -- find Daewyn inside
 {h="Gnomeregan"},
   {id=2922, t="Save Techbot's Brain!", lv=26, done=true, obj={{numRequired=1, numFulfilled=1}}, tag=DUNGEON},
 {h="Stranglethorn Vale"},
   {id=198, t="Supplies to Private Thorsen", lv=32, done=true, obj={}},
}
WATCH = {}
C_QuestLog = {
  GetNumQuestLogEntries = function() return #LOG end,
  GetInfo = function(i) local e = LOG[i]; if e.h then return { isHeader = true, title = e.h } end
             return { questID = e.id, title = e.t, level = e.lv } end,
  GetQuestWatchType = function(id) for _, w in ipairs(WATCH) do if w == id then return 0 end end end,
  IsComplete = function(id) for _, e in ipairs(LOG) do if e.id == id then return e.done or false end end return false end,
  GetQuestObjectives = function(id) for _, e in ipairs(LOG) do if e.id == id then return e.obj end end return {} end,
  AddQuestWatch = function(id) table.insert(WATCH, 1, id) end,
  RemoveQuestWatch = function(id) for i, w in ipairs(WATCH) do if w == id then table.remove(WATCH, i) end end end,
  GetNumQuestWatches = function() return #WATCH end,
  GetQuestIDForQuestWatchIndex = function(i) return WATCH[i] end,
  GetMaxNumQuestsCanWatch = function() return 25 end,
  -- the game's objective areas (asked first); QuestieDB files Lost Ingots under Duskwood
  GetQuestUiMapID = function(id) if id == 324 or id == 630 then return 1437 end return 0 end,
  GetQuestTagInfo = function(id) for _, e in ipairs(LOG) do if e.id == id then return e.tag end end end,
}
MAPS = { [1437]="Wetlands", [1426]="Dun Morogh", [1434]="Stranglethorn Vale", [1453]="Stormwind City" }
HERE = 1437
C_Map = { GetBestMapForUnit = function() return HERE end,
  GetMapInfo = function(m) if MAPS[m] then return { name = MAPS[m], mapType = 3, parentMapID = 13 } end return { name = "Eastern Kingdoms", mapType = 2 } end }
AetherLedgerDB = {}
-- frames, textures and font strings: every method works and returns another mock
local function Mock() local m; m = setmetatable({}, { __index = function() return function() return Mock() end end }); return m end
CreateFrame = function() return Mock() end
UIParent = Mock()
hooksecurefunc = function() end
''')
B = '/home/claude/brand/AetherLedger/'
for f in ('AetherLedger_Data.lua', 'AetherLedger_Plan.lua', 'AetherLedger_DungeonData.lua'):
    L.execute(open(B + f, encoding='utf-8').read())
src = open(B + 'AetherLedger.lua', encoding='utf-8').read()
L.execute(re.search(r'local DUNGEON_ZONE = \{.*?\n\}\n', src, re.S).group(0) + 'AetherLedger_DungeonZone = DUNGEON_ZONE')
L.execute(open(B + 'AetherLedger_Tracker.lua', encoding='utf-8').read())
def ids(): return [L.eval('WATCH[%d]' % i) for i in range(1, L.eval('#WATCH') + 1)]
L.execute('function IDS(kind) local h = AetherLedger_Tracker.GroupQuests(); local t = {} for _, q in ipairs(h[kind]) do t[#t+1] = q.id end table.sort(t); return table.concat(t, ",") end')

L.execute('AetherLedger_Tracker.Apply()')
s = ids()
expect("in the Wetlands: The Thandol Span (find a corpse in the elite area) is off", 631 in s, False)
expect("...Songblade Search (find Daewyn in the dungeon) is off", 95772 in s, False)
expect("...an unfinished elite (Carnage) is off, as before", 630 in s, False)
expect("...a walk-to quest that isn't elite stays (This Land Was Their Land)", 98230 in s, True)
expect("...an ordinary quest stays (The Lost Ingots)", 324 in s, True)
expect("...a dungeon quest whose objectives are done stays, ready (Techbot's Brain)", 2922 in s, True)
expect("...a finished quest handed in elsewhere stays (Supplies to Private Thorsen)", 198 in s, True)
expect("counter: Elite has Carnage and Thandol Span", L.eval('IDS("elite")'), "630,631")
expect("counter: Dungeon has Songblade (not the finished Techbot's Brain)", L.eval('IDS("dungeon")'), "95772")

# Somewhere else (Stormwind), as in the user's output: the hand-in-elsewhere list skips them too.
L.execute('HERE = 1453; AetherLedger_Tracker.Refresh(); for _, f in ipairs(TIMERS) do f() end; TIMERS = {}')
s = ids()
expect("in Stormwind: Thandol Span and Songblade aren't in the hand-in-elsewhere list", 631 in s or 95772 in s, False)
expect("...while real hand-ins elsewhere are (Thorsen, Techbot's Brain, This Land)", all(i in s for i in (198, 2922, 98230)), True)

# Track one yourself (shift-click): it stays, like any quest you pin.
L.execute('HERE = 1437; AetherLedger_Tracker.Keep({631}); for _, f in ipairs(TIMERS) do f() end; TIMERS = {}')
expect("a walk-to elite you pin yourself stays", 631 in ids(), True)
# The counter click shows them all for a group.
L.execute('AetherLedger_Tracker.ToggleGroup(); for _, f in ipairs(TIMERS) do f() end; TIMERS = {}')
expect("clicking the counter shows Songblade too", 95772 in ids(), True)

# An older quest log with no objective API: GetNumQuestLeaderBoards says 0 -> walk-to too.
L.execute('''AetherLedger_Tracker.ToggleGroup(); for _, f in ipairs(TIMERS) do f() end; TIMERS = {}
C_QuestLog.GetQuestObjectives = nil
GetNumQuestLeaderBoards = function(index) local e = LOG[index]; return e and e.obj and #e.obj or 0 end
AetherLedgerDB.manualWatch["Roast-"].keep[631] = nil
AetherLedger_Tracker.Refresh(); for _, f in ipairs(TIMERS) do f() end; TIMERS = {}''')
s = ids()
expect("without GetQuestObjectives, the leaderboard count works the same", (631 in s, 95772 in s, 2922 in s), (False, False, True))
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
