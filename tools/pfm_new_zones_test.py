# AetherPathfinder 1.21.11 (user, Dec 23 08:21): Zephras Isle (2521, and its
# twin map 2665) and Shen'dralas (2652) had nobody: QuestieDB has the zones empty.
import sys, re
src = open('/home/claude/tools/pfm_test.py').read()
exec(src.split("def run(label):")[0])
L.execute('FACTION = "Alliance"; UnitFactionGroup = function() return FACTION end; AetherPathfinderDB.otherFaction = false')
def who(m, find=True):
    L.execute('''OUT = {}; N = 0; local function add(npc) N = N + 1; local k = {}; for c in pairs(npc.cats or {}) do k[#k + 1] = c end
      OUT[npc.name] = table.concat(k, ",") .. "|" .. tostring(npc.forClass) end; '''
      + ('AetherPathfinder_API.ForEachFindable(function(npc, m) if m == %d then add(npc) end end)' % m if find else 'AetherPathfinder_API.ForEachOnMap(%d, add)' % m))
    return dict(L.eval('OUT').items())
bad = 0
def chk(c, n):
    global bad
    print(("PASS " if c else "FAIL ") + n); bad += 0 if c else 1
z = who(2521)
raw = open('/home/claude/brand/AetherPathfinder/AetherPathfinder.lua').read()
block = raw[raw.index("    [2521] = {\n"):raw.index("local EXTRA_SAME")]
rows = re.findall(r'\{ "([^"]+)", "([^"]+)", 3, (0\.\d+), (0\.\d+)', block)
shen = {"Adarien", "Naria", "Arondel", "Kerelle", "Maralus"}
chk(len(rows) > 50 and len({r[0] for r in rows}) == len(rows), "%d people, nobody twice" % len(rows))
missing = [r[0] for r in rows if r[0] not in shen and r[0] not in z]
chk(not missing, "every one on Zephras Isle has a category Find knows %s" % missing)
for n, k in (("Coriella Calmbreeze", "inn"), ("Donaal Downbreeze", "inn"), ("Baelann Favorbreeze", "bank"), ("Zelena Favorbreeze", "auction"), ("Genn Fairweather", "stable"),
             ("Antelariaa Cloudgaze", "general"), ("Iallion Featherfall", "general"), ("Elaria Anvilwind", "repair"), ("Fevrath Skyhammer", "repair"), ("Strange Hermit", "prof"), ("Naleeia Tattermend", "prof")):
    chk(z.get(n, "").startswith(k + "|"), "%s: %s" % (n, z.get(n)))
for n, c in (("Lotheluum Starbreeze", "DRUID"), ("Aarnor Galestrike", "SHAMAN"), ("Quel'ana Quickgale", "HUNTER"), ("Blademaster Ren", "WARRIOR")):
    chk(z.get(n) == "classtrainer|" + c, "%s trains %s" % (n, z.get(n)))
chk(z.get("Quel'dora Quickgale", "").startswith("classpet"), "the pet trainer (%s)" % z.get("Quel'dora Quickgale"))
s = who(2652)
chk(s.get("Adarien", "").startswith("inn") and s.get("Naria", "").startswith("food") and s.get("Arondel", "").startswith("food") and s.get("Kerelle", "").startswith("food") and s.get("Maralus", "").startswith("general"), "Shen'dralas: the innkeeper, food and drink, trade goods (%s)" % s)
chk(not [n for n, v in list(z.items()) + list(s.items()) if v.startswith("flight")], "no flight master on either (there is none)")
a, b = who(2521, False), who(2665, False)
chk(a and a == b, "the island's other map (2665) shows the same people (%d)" % len(b))
chk(not who(2665), "... and Find lists them once")
L.execute('FACTION = "Horde"'); chk(who(2521) == z, "both sides see them")
sys.exit(bad)
