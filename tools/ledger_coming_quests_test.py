# AetherLedger 1.28.7 (Dec 23 04:53): the map's hover on a zone with nothing
# for you yet says when it opens. Real quest data: the user's Riverglades at 35.
import sys
src = open('ledger_journal_zones_test.py').read()
exec(src.split("# quests: [id]=")[0])
L.execute('''AetherLedger_Plan = {}; AetherLedger_Zones = {}
UnitRace = function() return "Night Elf", "NightElf", 4 end; LEVEL = 35
bit = bit or { band = function(a, b) local r, p = 0, 1; while a > 0 and b > 0 do if a % 2 == 1 and b % 2 == 1 then r = r + p end; a, b, p = math.floor(a / 2), math.floor(b / 2), p * 2 end return r end }''')
for f in ('AetherLedger_Data.lua', 'AetherLedger.lua'): L.execute(open('/home/claude/brand/AetherLedger/' + f).read())
ok = True
def check(c, m):
    global ok; ok = ok and bool(c); print(("ok   " if c else "FAIL ") + m)
L.execute('RG = nil; for _, z in ipairs(AetherLedger_API.JournalZones()) do if z.map == 2548 then RG = z end end')
check(L.eval('RG == nil'), "35: nothing in Riverglades yet")
at, n = L.eval('AetherLedger_API.ComingQuests(2548)')
check(at == 36 and n >= 10, "it opens at 36, with %s quests" % n)
L.execute('LEVEL = 36; GetTime = function() return 100 end; for _, z in ipairs(AetherLedger_API.JournalZones()) do if z.map == 2548 then RG = z end end')
check(L.eval('RG and #RG.avail') == n, "at 36 the map shows that same number (%s)" % L.eval('RG and #RG.avail'))
r = L.eval('AetherLedger_API.ComingQuests(99999)')
check(r is None or r == (None, None), "a zone we have no quests for: nothing")
L.execute('LEVEL = 60'); r = L.eval('AetherLedger_API.ComingQuests(2548)')
check(r is None or r == (None, None), "level 60: nothing to come")
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
