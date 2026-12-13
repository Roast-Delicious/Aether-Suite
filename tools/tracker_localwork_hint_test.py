# AetherLedger 1.24.5 (Dec 12): nothing of this zone's in your log but
# quests to pick up here -> no zone picker, and one chat line saying so
# (once per zone and level). Same mock as tracker_handin_test, with a log
# holding only another zone's quest.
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
LOG = { {id=201, title="Catch of the Day", level=37}, {id=202, title="Ongeku", level=37},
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
AetherLedger_Zones = { [201]={1443,1443}, [202]={1443,1443}, [203]={1443,1454}, [204]={1443,1443}, [205]={1418,1418}, [206]={1417,1417} }
EV = nil
CreateFrame = function() local f = setmetatable({}, { __index = function() return function() end end })
  f.SetScript = function(self, k, fn) if k == "OnEvent" then EV = fn end end; return f end
hooksecurefunc = function() end
''')
L.execute('LOG = { {id=205, title="Badlands Reagent Run", level=38} }; LOCAL = true')
L.execute('AetherLedger_Planner = { HasLocalWork = function(map) return LOCAL and map == 1443 end }')
L.execute(open('/home/claude/brand/AetherLedger/AetherLedger_Tracker.lua').read())
def hints():
    return sum(1 for i in range(1, L.eval('#OUT') + 1) if 'quests to pick up in Desolace' in L.eval('OUT[%d]' % i))
L.execute('AetherLedger_Tracker.Apply(); for _, f in ipairs(TIMERS) do f() end')
expect("local pickups: one chat line naming the zone", hints(), 1)
L.execute('AetherLedger_Tracker.Apply(); for _, f in ipairs(TIMERS) do f() end')
expect("...said once per zone and level", hints(), 1)
L.execute('UnitLevel = function() return 37 end; AetherLedger_Tracker.Apply()')
expect("...again after a level up", hints(), 2)
L.execute('LOCAL = false; UnitLevel = function() return 38 end; AetherLedger_Tracker.Apply()')
expect("no local pickups: no hint", hints(), 2)
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
