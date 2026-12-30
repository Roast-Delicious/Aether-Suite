# Taming the Beast's lead-in (94007: go and see Quel'ana) isn't offered once her
# own quest (94978) is taken or done (user Dec 30: Toast, a Skyborne hunter of
# 17 with the whole chain done, was still reminded of it).
src = open('ledger_class_again_test.py').read()
exec(src.split("t = says(8)")[0])
L.execute('''UnitName = function() return "Toast" end; UnitClass = function() return "Hunter", "HUNTER", 3 end
UnitRace = function() return "Skyborne", "Skyborne", 95 end; LEVEL = 17; DONE = {}
C_QuestLog = C_QuestLog or {}; C_QuestLog.GetAllCompletedQuestIDs = nil; GetQuestsCompleted = nil
C_QuestLog.IsQuestFlaggedCompleted = function(id) return DONE[id] == true end''')
L.execute(open('/home/claude/brand/AetherLedger/AetherLedger.lua').read())      # again, so it asks our "done?"
def taming(*done):
    L.execute('AetherLedgerDB = {}; for _, q in ipairs({ %s }) do DONE[q] = true end; LEVEL = 16; AetherLedger_API.Special(); LEVEL = 17' % ", ".join(map(str, done)))
    return sorted(q.id for q in L.eval('AetherLedger_API.Special()').values() if q.name in ("Taming the Beast", "Training the Beast"))
t = taming(); check(94978 in t and 94007 in t, "nothing done: the lead-in and Quel'ana's quest are open   %s" % t)
t = taming(94978); check(t == [94979], "her first one done: the next part, no lead-in   %s" % t)
t = taming(94979, 94013, 94050); check(t == [], "the whole chain done (Toast): nothing   %s" % t)
# the same for every class errand (user 08:10: "the ledger should check whether the next
# quest in the chain was picked up and skip it"): tools/mark_lead_ins.py works out what's next
import subprocess
out = subprocess.run([sys.executable, "tools/mark_lead_ins.py"], capture_output=True, text=True, cwd="/home/claude/aether-suite").stdout
check(out.strip().endswith("0 errands to mark (--write)"), "every class errand knows the quest it leads to   (%s)" % out.strip().split("\n")[-1])
def rogue(*done):
    L.execute('''UnitClass = function() return "Rogue", "ROGUE", 4 end; UnitRace = function() return "Human", "Human", 1 end; UnitFactionGroup = function() return "Alliance" end
      DONE = {}; AetherLedgerDB = {}; for _, q in ipairs({ %s }) do DONE[q] = true end; LEVEL = 15; AetherLedger_API.Special(); LEVEL = 16''' % ", ".join(map(str, done)))
    return {q.id for q in L.eval('AetherLedger_API.Special()').values()}
b, a = rogue(), rogue(2281)
check({2300, 2281} <= b and not a & {2259, 2260, 2298, 2299, 2300}, "a rogue who went straight to Renzik: no more errands to him   %s" % sorted(a))
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
