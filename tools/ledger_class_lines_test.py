# Class quests in several lines, by race or city (user Dec 30 17:30: Soup, Undead, had
# done his own line and was offered the Orc one). tools/apply_class_lines.py.
import io, contextlib, sys
base = open('ledger_rank_quest_test.py').read().split("def special(")[0]; ok = True
def check(c, t):
    global ok; ok &= bool(c); print(("ok   " if c else "FAIL ") + t)
def offered(race, rid, cls, cid, side, level, done):
    g = {'__file__': 'ledger_rank_quest_test.py'}
    with contextlib.redirect_stdout(io.StringIO()): exec(base, g)
    L = g['L']
    L.execute('''LEVEL = %d; AetherHub_Profile.Get = function() return { level = LEVEL, professions = {} } end
AetherHub_Profile.Interest = function(k) return k == "classQuests" end; AetherHub_Profile.Wants = nil
UnitLevel = function() return LEVEL end; UnitName = function() return "Tester" end; UnitClass = function() return "%s", "%s", %d end
UnitRace = function() return "%s", "%s", %d end; UnitFactionGroup = function() return "%s" end
DONE = {%s}; C_QuestLog = C_QuestLog or {}; C_QuestLog.IsQuestFlaggedCompleted = function(id) return DONE[id] == true end; IsQuestFlaggedCompleted = C_QuestLog.IsQuestFlaggedCompleted
C_QuestLog.GetAllCompletedQuestIDs = function() local t = {}; for id in pairs(DONE) do t[#t + 1] = id end; table.sort(t); return t end; GetQuestsCompleted = nil
AetherLedgerDB = {}''' % (level, cls, cls.upper(), cid, race, race, rid, side, ','.join('[%d]=true' % q for q in done)))
    r = L.eval('AetherLedger_API.Special()'); r = r[0] if isinstance(r, tuple) else r
    return {(q.id, q.name) for q in r.values()} if r else set()
ids = lambda *a: {q for q, _ in offered(*a)}
LOK, WAR, SHA = ("Warlock", 9), ("Warrior", 1), ("Shaman", 7)
soup = [1470, 1471, 1473, 1478, 3099]
s = ids("Scourge", 5, *LOK, "Horde", 12, soup); check(not s & {1470, 1473, 1478, 1485, 1499, 1501, 1504, 1506}, "Soup, Undead warlock 12, his line done: nothing from the Orc and Troll line   (offered: %s)" % sorted(s))
s = ids("Scourge", 5, *LOK, "Horde", 10, [1470]); check(1478 in s and 1506 not in s, "an Undead warlock at 10: Halgar's Summons, not Gan'rul's   %s" % sorted(s))
s = ids("Scourge", 5, *LOK, "Horde", 4, []); check(1470 in s and not s & {1485, 1499}, "...at 4: Piercing the Veil   %s" % sorted(s))
for race, rid in (("Orc", 2), ("Troll", 8)):
    s = ids(race, rid, *LOK, "Horde", 10, [1485, 1499]); check(1506 in s and not s & {1478, 1473}, "%s warlock at 10: Gan'rul's Summons, not Halgar's   %s" % (race, sorted(s)))
    s = ids(race, rid, *LOK, "Horde", 11, [1485, 1499, 1506]); check(1501 in s, "...then Gan'rul's own quest   %s" % sorted(s))
    s = ids(race, rid, *LOK, "Horde", 4, [1485]); check(1499 in s and 1470 not in s, "...at 4, after the first Vile Familiars: the second   %s" % sorted(s))
s = ids("Dwarf", 3, *WAR, "Alliance", 11, [1679, 1678]); check(1680 in s and not s & {1640, 1681, 1686}, "a warrior after Vejrek: Tormus Deepforge only   %s" % sorted(s))
s = ids("Human", 1, *WAR, "Alliance", 11, [1638, 1639]); check(1640 in s and not s & {1680, 1686}, "...after Bartleby the Drunk: Beat Bartleby only   %s" % sorted(s))
s = ids("Scourge", 5, *WAR, "Horde", 11, [1818, 1819]); check(1820 in s and not s & {1502, 1821}, "...after Ulag the Cleaver: Speak with Coleman only   %s" % sorted(s))
s = ids("Tauren", 6, *SHA, "Horde", 5, [1519]); check(1520 in s and not s & {1517, 92467}, "a shaman after Seer Ravenfeather's Call of Earth: his next, not Canaga's   %s" % sorted(s))
s = ids("Orc", 2, *SHA, "Horde", 5, [1516, 1517]); check(1518 in s and not s & {1520, 1521}, "...and Canaga's third after his second   %s" % sorted(s))
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
