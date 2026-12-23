# AetherLedger 1.28.8 (Dec 23 05:53): at Fishing 220 the reminder named no
# quest and its button opened the leveling route; the Hub said "None open".
# Artisan fishing, cooking and first aid come from a quest: name it, with Go.
import sys
src = open('ledger_journal_zones_test.py').read()
exec(src.split("# quests: [id]=")[0])
L.execute(r'''AetherLedger_Plan = {}; AetherLedger_Zones = {}
UnitRace = function() return "Night Elf", "NightElf", 4 end; LEVEL = 35
bit = bit or { band = function(a, b) local r, p = 0, 1; while a > 0 and b > 0 do if a % 2 == 1 and b % 2 == 1 then r = r + p end; a, b, p = math.floor(a / 2), math.floor(b / 2), p * 2 end return r end }
FISH, KEY, NAME, ID = 221, "fishing", "Fishing", 356
C_Map.GetMapInfo = function(m) return { name = ({ [1445] = "Dustwallow Marsh", [1446] = "Tanaris" })[m] or ("Zone" .. m), mapType = 3, parentMapID = 1414 } end''')
hub = open('/home/claude/brand/AetherHub/AetherHub.lua').read()
body = hub[hub.index("local PROFESSIONS = {"):]
i, j = hub.index("local PROFESSIONS = {"), hub.index("local profCache, profDirty")
k = hub.index("local function NextRank("); m = hub.index("\nend\n", k) + 5
L.execute(hub[i:j] + hub[k:m] + '''
AetherHub_Profile = { NextRank = NextRank, Get = function() return { level = LEVEL, professions = { { key = KEY, name = NAME, id = ID, kind = "second", rank = FISH, max = MAX or 225 } } } end, Wants = function() return true end }
AetherHub_Profile.GetProfile = AetherHub_Profile.Get''')
for f in ('AetherLedger_Data.lua', 'AetherLedger.lua'): L.execute(open('/home/claude/brand/AetherLedger/' + f).read())
ok = True
def check(c, m):
    global ok; ok = ok and bool(c); print(("ok   " if c else "FAIL ") + m)
def special(level, rank):
    L.execute('LEVEL = %d - 1; AetherLedger_API.Special(); LEVEL = %d; FISH = %d' % (level, level, rank))
    return {q.id: q for q in L.eval('AetherLedger_API.Special()').values()}
s = special(35, 221); q = s.get(6607)
check(q and q.giver.startswith("Nat Pagle") and "Dustwallow" in q.place, "Fishing 221/225 at 35: the Hub lists Nat Pagle's quest (%s, %s)" % (q and q.giver, q and q.place))
check(q and q.soon == "opens at Fishing 225 (you're at 221)", "... and says when it opens")
s = special(35, 225); q = s.get(6607)
check(q and q.soon is None, "225/225 at 35: open (it's a level 45 quest: it stayed hidden until 40)")
check(6607 not in special(35, 219), "219: not yet"); check(6607 not in special(34, 225), "level 34: not yet")
L.execute('KEY, NAME, ID = "cooking", "Cooking", 185'); check(6610 in special(35, 222) and 6607 not in special(35, 222), "cooking 222: Clamlette Surprise")
L.execute('KEY, NAME, ID = "firstaid", "First Aid", 129'); s = special(35, 222); check(6624 in s and 6622 not in s, "first aid 222, Alliance: Triage in Theramore, not the Horde one")
# the reminder
L.execute('KEY, NAME, ID = "fishing", "Fishing", 356; for i = #FR, 1, -1 do FR[i] = nil end; LEVEL = 34; AetherLedger_API.Special(); LEVEL = 35; FISH = 221')
L.execute('''TEXTS = {}; local mk = CreateFrame
CreateFrame = function(...) local o = mk(...); o.CreateFontString = function() local t = mk("x"); t.SetText = function(_, s) t.text = s; if s and s ~= "" then TEXTS[#TEXTS + 1] = s end end; return t end; o.SetText = function(s, x) s.text = x; s.isButton = true end; return o end''')
L.execute('AetherLedger_Suggest(false)'); t = "\n".join(L.eval('TEXTS').values())
check('"Nat Pagle, Angler Extreme", from Nat Pagle in Dustwallow Marsh (59, 60)' in t.replace("(58, 60)", "(59, 60)"), "the reminder names the quest, giver, and place")
check("[45] Nat Pagle, Angler Extreme (Fishing" in t and "opens at Fishing 225" in t, "... with its own row (Go)")
L.execute('GONE = nil; AetherLedger_Travel = AetherLedger_Travel or {}; AetherLedger_Travel.Start = function(d) GONE = d end; AetherLedger_API.GoQuest(6607)')
check(L.eval('GONE and GONE.map') == 1445, "Go: directions to Nat Pagle")
L.execute('TEXTS = {}; AetherLedger_Suggest(false)'); check("Angler" not in "\n".join(L.eval('TEXTS').values()), "said once")
L.execute('LEVEL = 34; AetherLedger_API.Special(); LEVEL = 35; FISH = 225; TEXTS = {}; AetherLedger_Suggest(false)'); t = "\n".join(L.eval('TEXTS').values())
check("Angler Extreme" in t and "opens at" not in t, "at 225: once more, now that it's open")
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
