# AetherLedger 1.24.6 (user, Dec 12, design A): elite and dungeon quests stay
# off the tracker; a counter under it counts them by difficulty color, hover
# lists them, click shows them. Kept: ready to turn in, class quests, ones
# you track yourself. Same mock as tracker_handin_test (Desolace, 1443), level 36.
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
UnitClass = function() return "Hunter", "HUNTER" end
LOG = { {id=207, title="Dungeon Tagged", level=37}, {id=208, title="Dungeon Listed", level=37}, {id=209, title="Dungeon Done", level=37, done=true}, {id=210, title="Class In A Dungeon", level=37}, {id=211, title="[37+] Big Ogre (Elite)", level=0}, {id=212, title="Plan Elite", level=40}, {id=213, title="Red Elite", level=42}, {id=201, title="Catch of the Day", level=37}, {id=202, title="Ongeku", level=37},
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
AetherLedger_Plan = { [212] = { 1 }, [213] = { 1 } }
AetherLedger_Internal = { DATA = { [210] = { 'c' } }, F = { KIND = 1 } }
C_QuestLog.GetQuestTagInfo = function(id) if id == 207 then return { tagID = 81, tagName = "Dungeon" } end end
AetherLedger_Zones = { [207]={1443,1443}, [208]={1443,1443}, [209]={1443,1443}, [210]={1443,1443}, [211]={1443,1443}, [212]={1443,1443}, [213]={1443,1443}, [201]={1443,1443}, [202]={1443,1443}, [203]={1443,1454}, [204]={1443,1443}, [205]={1418,1418}, [206]={1417,1417} }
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
expect("an elite named in its title stays off (log level 0)", 211 in s, False)
expect("an elite in our data stays off", 212 in s, False)
L.execute('function IDS(kind) local h = AetherLedger_Tracker.GroupQuests(); local t = {} for _, q in ipairs(h[kind]) do t[#t+1] = q.id end table.sort(t); return table.concat(t, ",") end')
expect("counter: elite 211, 212, and the red 213", L.eval('IDS("elite")'), "211,212,213")
expect("counter: dungeon 207, 208 (not the finished one or the class quest)", L.eval('IDS("dungeon")'), "207,208")
expect("tiers: 37 is gold for a 36", L.eval('AetherLedger_Tracker.Tier(37)'), "gold")
expect("tiers: 40 orange, 42 red, 32 green", [L.eval('AetherLedger_Tracker.Tier(%d)' % n) for n in (40, 42, 32)], ["orange", "red", "green"])
L.execute(open('/home/claude/brand/AetherLedger/AetherLedger_TrackerLook.lua').read())
txt = L.eval('AetherLedger_TrackerCounterText(AetherLedger_Tracker.GroupQuests())')
expect("counter text: Elite gold 1, orange 1, red 1; Dungeon gold 2",
       txt, "|cffaab4c8Elite|r  |cffffb0001|r |cffff96541|r |cffff60581|r      |cffaab4c8Dungeon|r  |cffffb0002|r")
# click: they show (red stays off), and the text says so
L.execute('AetherLedger_Tracker.ToggleGroup(); for _, f in ipairs(TIMERS) do f() end; TIMERS = {}; AetherLedger_Tracker.Apply()')
s = shown()
expect("after a click: elite and dungeon quests show", all(i in s for i in (207, 208, 211, 212)), True)
expect("...but the red one stays off", 213 in s, False)
expect("...and the counter says (shown)", L.eval('AetherLedger_TrackerCounterText(AetherLedger_Tracker.GroupQuests())').endswith("(shown)|r"), True)
L.execute('AetherLedger_Tracker.ToggleGroup(); for _, f in ipairs(TIMERS) do f() end; AetherLedger_Tracker.Apply()')
s = shown()
expect("click again: off again", any(i in s for i in (207, 208, 211, 212)), False)
L.execute('''
local function Noop() end
local function Region()
    return setmetatable({
        SetText = function(self, text) self.value = text end,
    }, { __index = function() return Noop end })
end
CreateFrame = function()
    FOOTER = setmetatable({
        CreateTexture = Region, CreateFontString = Region, scripts = {},
        SetScript = function(self, event, handler) self.scripts[event] = handler end,
        Show = function(self) self.shown = true end,
        Hide = function(self) self.shown = false end,
    }, { __index = function() return Noop end })
    return FOOTER
end
GameTooltip = {
    SetOwner = function(self) self.lines = {} end,
    AddLine = function(self, line) self.lines[#self.lines + 1] = line end,
    Show = Noop, Hide = Noop,
}
function LAST_TIP()
    FOOTER.scripts.OnEnter(FOOTER)
    for _, f in ipairs(TIMERS) do f() end; TIMERS = {}
    return GameTooltip.lines[#GameTooltip.lines]
end
ObjectiveTrackerFrame = {}
QuestObjectiveTracker = { Header = { aether = true }, usedBlocks = {}, Update = Noop }
AetherLedger_TrackerLook.Install()
AetherLedgerDB.manualWatch["Jay-Forever"].hide[201] = true
LOG[#LOG + 1] = { id = 214, title = "Low Quest", level = 27 }
LOG[#LOG + 1] = { id = 215, title = "Green Quest", level = 32 }
AetherLedger_Tracker.Keep({205})  -- pinned but belongs to Badlands
for _, f in ipairs(TIMERS) do f() end
TIMERS = {}
''')
expect("All counts all local quests on a second line, grouped from gray to red",
       L.eval('FOOTER.text.value').splitlines(),
       [txt, "|cffaab4c8All|r  |cff9d9d9d1|r |cff40bf401|r |cffffb0009|r |cffff96541|r |cffff60581|r"])
expect("tooltip counts watched local quests and user-hidden quests, not the pinned remote quest",
       L.eval('LAST_TIP()'), "All: 13 (7 on the tracker, 1 hidden by you)")
# Dec 20 08:59 (user: the summary tooltip "appears immediately"): it waits 0.7 s, and leaving first cancels it
L.execute('GameTooltip.lines = nil; TIMERS = {}; DELAYS = {}; local after = C_Timer.After; C_Timer.After = function(t, f) DELAYS[#DELAYS + 1] = t; after(t, f) end; FOOTER.scripts.OnEnter(FOOTER)')
expect("summary tooltip: not at once, after 0.7 s", (L.eval('GameTooltip.lines'), L.eval('DELAYS[1]')), (None, 0.7))
L.execute('FOOTER.scripts.OnLeave(FOOTER); for _, f in ipairs(TIMERS) do f() end; TIMERS = {}')
expect("summary tooltip: the mouse left before 0.7 s: never shows", L.eval('GameTooltip.lines'), None)
L.execute('FOOTER.scripts.OnClick(FOOTER); for _, f in ipairs(TIMERS) do f() end; TIMERS = {}')
expect("showing group quests changes the watched count, not the total",
       L.eval('LAST_TIP()'), "All: 13 (11 on the tracker, 1 hidden by you)")
L.execute('LOG = {LOG[#LOG]}; WATCH = {}; AetherLedger_Tracker.Apply(); for _, f in ipairs(TIMERS) do f() end; TIMERS = {}')
expect("All still shows with no group quests",
       L.eval('FOOTER.text.value'), "|cffaab4c8All|r  |cff40bf401|r")
L.execute('FOOTER.scripts.OnClick(FOOTER)')
expect("clicking an All-only footer doesn't toggle group quests", L.eval('#TIMERS'), 0)
L.execute('LOG = {}; AetherLedger_Tracker.Apply()')
expect("empty log hides the footer", L.eval('FOOTER.shown'), False)
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
