# AetherPathfinder (Dec 6): Transmogrifier and Barber NPC types. Forever's
# three transmogrifiers are built in (not in Questie's data); the learned
# one replaces the built-in copy; each faction sees its own.
import sys
src = open('/home/claude/tools/pfm_test.py').read()
exec(src.split("def run(label):")[0])
L.execute('FACTION = "Alliance"; UnitFactionGroup = function() return FACTION end')
def on_map(m):
    L.execute('OUT = {}; AetherPathfinder_API.ForEachOnMap(%d, function(npc, key) OUT[#OUT + 1] = npc.name .. "=" .. ((npc.cats and npc.cats.transmog and "transmog") or "other") end)' % m)
    return list(L.eval('OUT').values())
bad = 0
def chk(c, n):
    global bad
    print(("PASS " if c else "FAIL ") + n); bad += 0 if c else 1
sw = on_map(1453)
chk(any(x.startswith("Fyrenz Vishonar=transmog") for x in sw), "Alliance in Stormwind: Fyrenz Vishonar as a Transmogrifier (%s)" % [x for x in sw if "Fyrenz" in x])
chk(any(x.startswith("Spellweaver Thaldris=transmog") for x in on_map(1416)), "Dalaran's transmogrifier in Alterac Mountains")
L.execute('FACTION = "Horde"')
chk(not any("Fyrenz" in x for x in on_map(1453)), "Horde: not Stormwind's")
chk(any(x.startswith("Mon'ye=transmog") for x in on_map(1454)), "Horde in Orgrimmar: Mon'ye")
chk(L.eval('AetherPathfinder_API.Shown("transmog")') is True and L.eval('AetherPathfinder_API.Shown("barber")') is True, "Transmogrifier and Barber are on to start")
# learned with its real id: the built-in copy steps aside
L.execute('''AetherPathfinderDB.npcs[1454] = AetherPathfinderDB.npcs[1454] or {}
AetherPathfinderDB.npcs[1454][99001] = { id = 99001, name = "Mon'ye", sub = "Transmogrifier", cats = { transmog = true }, x = 0.4625, y = 0.5351, faction = 2 }''')
n = [x for x in on_map(1454) if "Mon'ye" in x]
chk(len(n) == 1, "learned: shown once (%s)" % n)
sys.exit(bad)
