# AetherLedger 1.24.6 (user, Dec 12): dungeon quests stay off the tracker,
# like the planner. Kept: ready to turn in, class quests, ones you track
# yourself. Same mock as tracker_handin_test (Desolace, 1443).
import lupa.lua51 as l, sys
ok = True
def expect(label, got, want):
    global ok
    good = got == want; ok &= good
    print(("ok   " if good else "FAIL ") + label + ("" if good else "   got %r, want %r" % (got, want)))
L = l.LuaRuntime(unpack_returned_tuples=True)
L.execute(r'''
OUT = {}
print = function(...) OUT[#OUT+1] = table.concat({...}, " ") end
UnitLevel = function() return 36 end; UnitName = function() return "Jay" end; GetRealmName = function() return "Forever" end
InCombatLockdown = function() return false end
UnitOnTaxi = function() return false end
GetTime = function() return 1000 end
TIMERS = {}
C_Timer = { After = function(t, f) TIMERS[#TIMERS+1] = f end }
GetQuestDifficultyColor = nil
-- 201/202: in progress here; 203: finished here, handed in in Orgrimmar (1454);
-- 204: finished here, handed in here; 205: a quest elsewhere (Badlands); 206: red, just accepted
LOG = { {id=207, title="Dungeon Tagged", level=37}, {id=208, title="Dungeon Listed", level=37}, {id=209, title="Dungeon Done", level=37, done=true}, {id=210, title="Class In A Dungeon", level=37}, {id=201, title="Catch of the Day", level=37}, {id=202, title="Ongeku", level=37},
        {id=203, title="Bodyguard for Hire", level=35, done=true}, {id=204, title="The Corrupter", level=35, done=true},
        {id=205, title="Badlands Reagent Run", level=38}, {id=206, title="Horde Trauma", level=45} }
WATCH = {}
C_QuestLog = {
  GetNumQuestLogEntries = function() return #LOG + 1 end,
  GetInfo = function(i) if i == 1 then return { isHeader = true, title = "Desolace" } end
             local q = LOG[i-1]; return { questID = q.id, title = q.title, level = q.level } end,
  GetQuestWatchType = function(id) for _, w in ipairs(WATCH) do if w == id then return 0 end end end,
  IsComplete = function(id) for _, q in ipairs(LOG) do if q.id == id then return q.done or false end end return false end,
  AddQuestWatch = function(id) table.insert(WATCH, 1, id) end,
  RemoveQuestWatch = function(id) for i, w in ipairs(WATCH) do if w == id then table.remove(WATCH, i) end end end,
  GetNumQuestWatches = function() return #WATCH end,
  GetQuestIDForQuestWatchIndex = function(i) return WATCH[i] end,
  GetMaxNumQuestsCanWatch = function() return 25 end,
}
MAPS = { [1443] = "Desolace", [1454] = "Orgrimmar", [1418] = "Badlands" }
C_Map = { GetBestMapForUnit = function() return 1443 end,
          GetMapInfo = function(m) if MAPS[m] then return { name = MAPS[m], mapType = 3, parentMapID = 12 } end
                                   return { name = "Kalimdor", mapType = 2 } end }
AetherLedger_DungeonQuests = { [208] = true, [209] = true, [210] = true }
AetherLedger_Internal = { DATA = { [210] = { 'c' } }, F = { KIND = 1 } }
C_QuestLog.GetQuestTagInfo = function(id) if id == 207 then return { tagID = 81, tagName = "Dungeon" } end end
AetherLedger_Zones = { [207]={1443,1443}, [208]={1443,1443}, [209]={1443,1443}, [210]={1443,1443}, [201]={1443,1443}, [202]={1443,1443}, [203]={1443,1454}, [204]={1443,1443}, [205]={1418,1418}, [206]={1417,1417} }
EV = nil
CreateFrame = function() local f = setmetatable({}, { __index = function() return function() end end })
  f.SetScript = function(self, k, fn) if k == "OnEvent" then EV = fn end end; return f end
hooksecurefunc = function() end
''')
L.execute(open('/home/claude/brand/AetherLedger/AetherLedger_Tracker.lua').read())
L.execute('AetherLedger_Tracker.Apply()')
def shown(): return [L.eval('WATCH[%d]' % i) for i in range(1, L.eval('#WATCH') + 1)]
s = shown()
expect("a quest the game tags Dungeon stays off", 207 in s, False)
expect("a quest on our dungeon list stays off", 208 in s, False)
expect("a dungeon quest ready to turn in stays on", 209 in s, True)
expect("a class quest in a dungeon stays on, at the top", s[0] if s else None, 210)
expect("ordinary quests here still show", 201 in s and 202 in s, True)
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
