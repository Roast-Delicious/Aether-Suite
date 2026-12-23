# AetherLedger 1.26.0 (user, Dec 13 07:27, design B + C): soloable dungeons. A dungeon counts as
# soloable at its top level + a margin (15 by default, Hub 5-25). Its quests come back to the
# tracker with a "solo" tag and leave the Dungeon counter; when you level into one, a notice
# opens (once per dungeon and character; never on the first run). Mock: Westfall (1436), with
# quests under the quest log's "The Deadmines" header (17-26) and one in Wailing Caverns (15-24).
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
LEVEL = 36
UnitLevel = function() return LEVEL end; UnitName = function() return "Jay" end; GetRealmName = function() return "Forever" end
UnitClass = function() return "Hunter", "HUNTER" end
InCombatLockdown = function() return false end
UnitOnTaxi = function() return false end
GetTime = function() return 1000 end
TIMERS = {}
C_Timer = { After = function(t, f) TIMERS[#TIMERS+1] = f end }
function RUN() local t = TIMERS; TIMERS = {}; for _, f in ipairs(t) do f() end end
-- log: Westfall: 301 an ordinary quest; The Deadmines: 302, 303 (tagged Dungeon), 304 finished;
-- Wailing Caverns: 305 (tagged Dungeon)
LOG = { {header="Westfall"}, {id=301, title="[36] Westfall Stew", level=36},
        {header="The Deadmines"}, {id=302, title="[18] Collecting Memories", level=18}, {id=303, title="[20] Oh Brother. . .", level=20},
        {id=304, title="[22] The Defias Brotherhood", level=22, done=true},
        {header="Wailing Caverns"}, {id=305, title="[20] Leaders of the Fang", level=20} }
WATCH = {}
C_QuestLog = {
  GetNumQuestLogEntries = function() return #LOG end,
  GetInfo = function(i) local q = LOG[i]; if not q then return nil end
             if q.header then return { isHeader = true, title = q.header } end
             return { questID = q.id, title = q.title, level = q.level } end,
  GetQuestWatchType = function(id) for _, w in ipairs(WATCH) do if w == id then return 0 end end end,
  IsComplete = function(id) for _, q in ipairs(LOG) do if q.id == id then return q.done or false end end return false end,
  AddQuestWatch = function(id) table.insert(WATCH, 1, id) end,
  RemoveQuestWatch = function(id) for i, w in ipairs(WATCH) do if w == id then table.remove(WATCH, i) end end end,
  GetNumQuestWatches = function() return #WATCH end,
  GetQuestIDForQuestWatchIndex = function(i) return WATCH[i] end,
  GetMaxNumQuestsCanWatch = function() return 25 end,
  GetQuestTagInfo = function(id) if id >= 302 and id <= 305 then return { tagID = 81, tagName = "Dungeon" } end end,
}
MAPS = { [1436] = "Westfall", [1413] = "The Barrens" }
C_Map = { GetBestMapForUnit = function() return 1436 end,
          GetMapInfo = function(m) if MAPS[m] then return { name = MAPS[m], mapType = 3, parentMapID = 13 } end
                                   return { name = "Eastern Kingdoms", mapType = 2 } end }
AetherLedger_Zones = { [301]={1436,1436}, [302]={1436,1436}, [303]={1436,1436}, [304]={1436,1436}, [305]={1413,1413} }
AetherLedger_DungeonLevels = { ["The Deadmines"] = {17,26}, ["Wailing Caverns"] = {15,24}, ["Shadowfang Keep"] = {20,30} }
AetherLedger_DungeonEntrances = { ["The Deadmines"] = {1436,42.5,71.7} }
AetherLedger_QuestDungeon = {}
AetherLedgerDB = {}
EVS = {}
CreateFrame = function() local f = setmetatable({}, { __index = function() return function() end end })
  f.SetScript = function(self, k, fn) if k == "OnEvent" then EVS[#EVS+1] = fn end end
  f.Show = function(self) self.shown = true end; f.Hide = function(self) self.shown = false end
  f.IsShown = function(self) return self.shown end
  f.SetShown = function(self, v) self.shown = v and true or false end
  f.SetText = function(self, t) self.txt = t end; f.GetText = function(self) return self.txt end
  f.CreateFontString = function() return CreateFrame() end; f.CreateTexture = function() return CreateFrame() end
  return f end
hooksecurefunc = function() end
''')
B = '/home/claude/brand/AetherLedger/'
L.execute(open(B + 'AetherLedger_Tracker.lua').read())
def apply(): L.execute('AetherLedger_Tracker.Apply()')
def shown(): return [L.eval('WATCH[%d]' % i) for i in range(1, L.eval('#WATCH') + 1)]
L.execute('function IDS(kind) local h = AetherLedger_Tracker.GroupQuests(); local t = {} for _, q in ipairs(h[kind]) do t[#t+1] = q.id end table.sort(t); return table.concat(t, ",") end')

apply(); s = shown()
expect("level 36: Deadmines quests stay off the tracker", 302 in s or 303 in s, False)
expect("level 36: they're in the Dungeon counter", L.eval('IDS("dungeon")'), "302,303")
expect("level 36: no solo tag", L.eval('AetherLedger_Tracker.SoloOf(302)'), None)
expect("level 36: The Deadmines isn't soloable (26 + 15 = 41)", L.eval('AetherLedger_Tracker.Soloable("The Deadmines")'), False)
expect("...Wailing Caverns isn't either (24 + 15 = 39)", L.eval('AetherLedger_Tracker.Soloable("Wailing Caverns")'), False)

L.execute('LEVEL = 41'); apply(); s = shown()
expect("level 41: Deadmines quests are back on the tracker", 302 in s and 303 in s, True)
expect("level 41: they've left the counter", L.eval('IDS("dungeon")'), "")
expect("level 41: tagged solo, for The Deadmines", L.eval('AetherLedger_Tracker.SoloOf(303)'), "The Deadmines")
expect("level 41: an ordinary quest has no tag", L.eval('AetherLedger_Tracker.SoloOf(301)'), None)
expect("quest log header 'Deadmines' (no 'The') counts too", L.eval('(AetherLedger_Tracker.DungeonLevels("Deadmines"))'), "The Deadmines")
expect("soloable list at 41: Wailing Caverns and The Deadmines",
       L.eval('(function() local t = {} for _, d in ipairs(AetherLedger_Tracker.SoloableDungeons()) do t[#t+1] = d.name end return table.concat(t, ",") end)()'),
       "Wailing Caverns,The Deadmines")

L.execute('AetherLedgerDB.soloMargin = 20'); apply(); s = shown()
expect("margin 20: not soloable at 41 (needs 46); quests off again", 302 in s, False)
expect("margin is kept between 5 and 25", (L.execute('AetherLedgerDB.soloMargin = 99; return AetherLedger_Tracker.SoloMargin()'),
                                            L.execute('AetherLedgerDB.soloMargin = 1; return AetherLedger_Tracker.SoloMargin()')), (25, 5))
L.execute('AetherLedgerDB.soloMargin = nil')
L.execute('AetherLedgerDB.soloDungeons = false'); apply(); s = shown()
expect("switched off: no solo quests on the tracker, no tag", (302 in s, L.eval('AetherLedger_Tracker.SoloOf(302)')), (False, None))
L.execute('AetherLedgerDB.soloDungeons = nil')

# the tag on a tracker line, and its tooltip
L.execute(open(B + 'AetherLedger_TrackerLook.lua').read())
L.execute('LEVEL = 41'); apply()
# Blocks and journal buttons are plain tables here: the mock frames answer any missing field with a
# function, so a real frame would look like it already had a tag (WoW's frames don't).
L.execute('''TT = {}
GameTooltip = { SetOwner = function() end, AddLine = function(_, t) TT[#TT+1] = t end, Show = function() end, Hide = function() end }
BLOCK = { id = 303, HeaderText = CreateFrame() }
AetherLedger_TrackerSoloTag(BLOCK)''')
expect("the tracker line gets a 'solo' tag", L.eval('BLOCK.aetherSolo and BLOCK.aetherSolo.shown'), True)
expect("...for The Deadmines", L.eval('BLOCK.aetherSolo.dungeon'), "The Deadmines")
L.execute('''BLOCK2 = { id = 301, HeaderText = CreateFrame() }; AetherLedger_TrackerSoloTag(BLOCK2)''')
expect("an ordinary quest's line gets none", L.eval('BLOCK2.aetherSolo == nil'), True)
L.execute('''TT = {}; local f = BLOCK.aetherSolo; for _, fn in ipairs(EVS) do end
-- point at the tag: the tooltip explains it
local enter
f.SetScript = nil
''')
# the quest journal (user, Dec 13 07:33): same tag after the title
L.execute('''JB = { Text = CreateFrame(), GetQuestID = function() return 302 end }
JB2 = { Text = CreateFrame(), GetQuestID = function() return 301 end }
POOL = { EnumerateActive = function() local t, i = { JB, JB2 }, 0; return function() i = i + 1; return t[i] end end }
QuestMapFrame = { QuestsFrame = { ScrollFrame = { Contents = { buttonPool = POOL } } } }
QuestLogQuests_Update = function() end
AetherLedger_TrackerLook_PaintJournalForTest = true''')
L.execute('''for k, v in pairs(_G) do end''')
L.execute('''AetherLedger_SoloTagOn(JB, JB.Text, JB:GetQuestID()); AetherLedger_SoloTagOn(JB2, JB2.Text, JB2:GetQuestID())''')
expect("journal: a soloable dungeon quest gets the tag", L.eval('JB.aetherSolo and JB.aetherSolo.shown'), True)
expect("journal: an ordinary quest doesn't", L.eval('JB2.aetherSolo == nil'), True)
src = open(B + 'AetherLedger_TrackerLook.lua').read()
pj = src[src.index('local function PaintJournal()'):src.index('local journalHooked')]
expect("the journal painter puts the tag on every quest button", 'SoloTagOn(button, button.Text or button.Title, button:GetQuestID())' in pj, True)

# the notice
L.execute(open(B + 'AetherLedger_Solo.lua').read())
S = 'AetherLedger_Solo'
L.execute('AetherLedgerDB.soloSeen = nil; LEVEL = 36; %s.Check(36, true)' % S)
expect("first run: nothing announced", L.eval('%s.Card() == nil or not %s.Card().shown' % (S, S)), True)
L.execute('LEVEL = 39; %s.Check(39, true)' % S)
expect("ding 39: Wailing Caverns announced", L.eval('%s.Card() and %s.Card().shown and %s.Card().dungeon' % (S, S, S)), "Wailing Caverns")
L.execute('%s.Card():Hide(); %s.Check(39, true)' % (S, S))
expect("...only once", L.eval('%s.Card().shown' % S), False)
L.execute('LEVEL = 41; AetherLedger_Tracker.Apply(); %s.Check(41, true)' % S)
expect("ding 41: The Deadmines", L.eval('%s.Card().dungeon' % S), "The Deadmines")
body = L.eval('%s.Card().body.txt' % S)
expect("...lists your 2 quests there (not the finished one)", body.startswith("2 of your quests are there:") and "Collecting Memories" in body and "Defias" not in body, True)
expect("...Track Quests and Show on Map are offered", (L.eval('%s.Card().track.shown' % S), L.eval('%s.Card().map.shown' % S)), (True, True))
L.execute('%s.Card():Hide(); %s.ShowAgain()' % (S, S))
expect("Show Again brings back the last one", (L.eval('%s.Card().shown' % S), L.eval('%s.Card().dungeon' % S)), (True, "The Deadmines"))
expect("Hub list text", L.eval('%s.ListText()' % S), "Wailing Caverns 15-24  ·  The Deadmines 17-26")
L.execute('AetherLedger_Tracker.Keep({302, 303}); RUN(); AetherLedgerDB.soloMargin = 20; AetherLedger_Tracker.Apply()')
s = shown()
expect("Track Quests keeps them on the tracker even when no longer soloable", 302 in s and 303 in s, True)
# Ledger 1.28.6 (Dec 22 17:18: "Also soloable now: Ragefire Chasm (Hub >
# Que..." cut short): the body has a width of its own and wraps, and the card
# grows with it, because it's sized before it has a place on screen
L.execute('''
local card = AetherLedgerSoloCard
if card and card.body then
  local b = card.body
  BODY = { w = b.w, wrap = b.wrap }
end''')
L.execute('''
local cf = CreateFrame
CreateFrame = function(kind, name, ...) local f = cf(kind, name, ...)
  if name then _G[name] = f end
  f.SetWidth = function(self, w) self.w = w end; f.SetWordWrap = function(self, v) self.wrap = v end
  f.SetHeight = function(self, h) self.h = h end
  f.GetStringHeight = function(self) local n = 1; for _ in tostring(self.txt or ""):gmatch("\\n") do n = n + 1 end
    if self.w and #tostring(self.txt or "") > 0 then n = n + math.floor(#tostring(self.txt) / 80) end
    return n * 15 end
  return f end
AetherLedgerSoloCard = nil''')
L.execute(open(B + 'AetherLedger_Solo.lua').read())
L.execute('UnitLevel = function() return 35 end; AetherLedger_Solo.Show("Wailing Caverns", {"Ragefire Chasm", "The Deadmines", "Shadowfang Keep"})')
expect("the notice's text has its own width (300 - 24) and wraps", (L.eval('AetherLedgerSoloCard.body.w'), L.eval('AetherLedgerSoloCard.body.wrap')), (276, True))
h_long = L.eval('AetherLedgerSoloCard.h')
expect("the whole also-list is in the text, uncut", 'Shadowfang Keep (Hub > Quests & Mobs)' in str(L.eval('AetherLedgerSoloCard.body.txt') or ''), True)
L.execute('AetherLedger_Solo.Show("Wailing Caverns", nil)')
h_short = L.eval('AetherLedgerSoloCard.h')
expect("a longer note makes a taller card (%s > %s)" % (h_long, h_short), h_long is not None and h_short is not None and h_long > h_short, True)
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
