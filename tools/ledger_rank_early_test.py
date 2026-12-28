# Rank reminders when a rank OPENS, not 5 points below the cap (user Dec 28:
# "the reminder for fishing popped up once I reached 70"), and class and
# profession quests up to 10 levels above you once they're open.
src = open('ledger_rank_quest_test.py').read()
exec(src.split("def special(")[0])
L.execute('KIND = "second"; AetherHub_Profile.Get = function() return { level = LEVEL, professions = { { key = KEY, name = NAME, id = ID, kind = KIND, rank = FISH, max = MAX } } } end')
def due(name, rank, top):
    L.execute('KEY, NAME, FISH, MAX = "%s", "%s", %d, %d' % (name.lower().replace(' ', ''), name, rank, top))
    n = L.eval('AetherHub_Profile.NextRank({ name = NAME, rank = FISH, max = MAX })'); return n and (n.name, n.level)
for name, rank, top, want in (("Fishing", 49, 75, None), ("Fishing", 50, 75, ("Journeyman", 10)), ("Fishing", 124, 150, None), ("Fishing", 125, 150, ("Expert", 20)),
        ("Fishing", 219, 225, None), ("Fishing", 220, 225, ("Artisan", 35)), ("Tailoring", 199, 225, None), ("Tailoring", 200, 225, ("Artisan", 35)),
        ("Mining", 50, 75, ("Journeyman", 1)), ("Mining", 125, 150, ("Expert", 10)), ("Herbalism", 200, 225, ("Artisan", 25)), ("Fishing", 300, 300, None), ("Fishing", 60, 150, None)):
    got = due(name, rank, top); check(got == want, "%s %d/%d: %s" % (name, rank, top, want or "nothing yet") + ("" if got == want else "   got %r" % (got,)))
L.execute('''TEXTS = {}; local mk = CreateFrame
CreateFrame = function(...) local o = mk(...); o.CreateFontString = function() local t = mk("x"); t.SetText = function(_, s) t.text = s; if s and s ~= "" then TEXTS[#TEXTS + 1] = s end end; return t end; return o end
AetherHub_Profile.Interest = function(k) return k == "rankUps" or k == WANT end''')
def says(level, name, id_, rank, top):
    L.execute('TEXTS = {}; LEVEL, ID = %d, %d' % (level, id_)); due(name, rank, top); L.execute('AetherLedger_Suggest(false)'); return "\n".join(L.eval('TEXTS').values())
check("train" not in says(12, "Fishing", 356, 49, 75), "fishing 49 at level 12: quiet")
check("Fishing 50/75: train Journeyman" in says(12, "Fishing", 356, 50, 75), "fishing 50: says so right then")
check("train" not in says(12, "Fishing", 356, 70, 75), "...once, not again at 70")
check("train" not in says(8, "Cooking", 185, 50, 75), "cooking 50 at level 8: quiet, can't train it yet")
check("once you're level 10" in says(8, "Cooking", 185, 70, 75), "...70: about to be stuck, so it says when")
check("Cooking 70/75: train Journeyman." in says(10, "Cooking", 185, 70, 75).replace(" (only", "."), "...level 10: says it again, now you can")
# class quests 6 to 10 levels above the level they open at, with no quest before them
CLASS = {1: 1, 2: 2, 4: 3, 8: 4, 16: 5, 64: 7, 128: 8, 256: 9, 1024: 11}
L.execute('WANT = "classQuests"; AetherLedgerDB = nil')
def lists(cls, level):
    L.execute('UnitClass = function() return "X", "X", %d end; LEVEL = %d - 1; AetherLedger_API.Special(); LEVEL = %d' % (cls, level, level)); return set(q.id for q in L.eval('AetherLedger_API.Special()').values())
picks = [(i, CLASS[q[10]], q[2]) for i, q in L.eval('AetherLedger_Data').items() if q[16] == 'c' and q[10] in CLASS and q[2] > 5 and 5 < q[3] - q[2] <= 10 and not q[13] and not q[14] and not q[15] and 'A' in (q[8] or 'A') and not (q[9] or 0)]
check(len(picks) > 0, "%d class quests to try" % len(picks))
bad = [(i, at) for i, c, at in picks if i not in lists(c, at) or i in lists(c, at - 1)]
check(not bad, "each listed at the level it opens, not before %s" % (bad or ""))
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
