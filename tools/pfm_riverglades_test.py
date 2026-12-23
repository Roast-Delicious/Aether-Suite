# AetherPathfinder 1.21.10 (user, Dec 23 04:30): the Riverglades map (2548)
# showed no NPCs: QuestieDB has nobody there. The ones the guides agree on are
# built in, by faction; the learned one replaces the built-in copy.
import sys
src = open('/home/claude/tools/pfm_test.py').read()
exec(src.split("def run(label):")[0])
L.execute('FACTION = "Alliance"; UnitFactionGroup = function() return FACTION end; AetherPathfinderDB.otherFaction = false')
def on_map(find=False):
    L.execute('''OUT = {}; local function add(npc) local k = {}; for c in pairs(npc.cats or {}) do k[#k + 1] = c end
      OUT[npc.name] = table.concat(k, ",") .. string.format(" %.3f %.3f", npc.x, npc.y) end; '''
      + ('AetherPathfinder_API.ForEachFindable(function(npc, m) if m == 2548 then add(npc) end end)' if find else 'AetherPathfinder_API.ForEachOnMap(2548, add)'))
    return dict(L.eval('OUT').items())
bad = 0
def chk(c, n):
    global bad
    print(("PASS " if c else "FAIL ") + n); bad += 0 if c else 1
a = on_map(); f = on_map(True)
chk(a.get("Gretchen Mayberry") == "flight 0.606 0.816", "Alliance: Gretchen Mayberry, flight master, Farholde Keep (%s)" % a.get("Gretchen Mayberry"))
chk(a.get("Wheatley", "").startswith("stable"), "the stable master too")
for n, k in (("Barracks Master Harlan", "inn"), ("Innkeeper Zizplink", "inn"), ("Melanie Sable", "prof")):
    chk(f.get(n, "").startswith(k), "Find has %s (%s)" % (n, f.get(n)))
chk("Grakna" not in f and "Innkeeper Toka" not in f, "not Rog'mar's")
L.execute('FACTION = "Horde"'); h = on_map(True)
chk(h.get("Grakna", "").startswith("flight") and "Innkeeper Zizplink" in h and "Gretchen Mayberry" not in h, "Horde: Grakna and the neutral port, not Farholde Keep")
L.execute('''FACTION = "Alliance"; AetherPathfinderDB.npcs[2548] = { [99002] = { id = 99002, name = "Gretchen Mayberry", sub = "Gryphon Master", cats = { flight = true }, x = 0.6055, y = 0.8150, faction = 1 } }''')
chk(on_map().get("Gretchen Mayberry") == "flight 0.606 0.815" or on_map().get("Gretchen Mayberry") == "flight 0.605 0.815", "met in game: her real spot replaces the built-in one (%s)" % on_map().get("Gretchen Mayberry"))
sys.exit(bad)
