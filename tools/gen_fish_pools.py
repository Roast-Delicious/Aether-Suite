# Fishing pool spots for AetherPathfinder (user Dec 7 05:31: "do a deep search
# on the web and find location source info").
# Source of the spawn points: pfQuest's vanilla database (github.com/shagu/
# pfQuest, db/objects.lua, MIT; "powered by the database of VMaNGOS"), every
# spawn of the Classic pool objects. Cross-checked against GatherMate2
# Classic data (Wowhead-based player data: github.com/E1ila/GatherMate2_Data
# and github.com/Thurdi/GatherMate2_Data_Classic): a pin's "confirmed" count
# is how many of its spawns have a GatherMate2 node within 3% of the map.
# Spawns are grouped within 7% of the map; each pin sits on a real spawn (the
# one with the most others nearby), so it's on the water. Groups of fewer
# than 3 spawns are dropped; at most 8 pins per zone.
# Parses the downloaded files as text (never runs them).
# Usage: python3 -I gen_fish_pools.py <pfQuest db dir> <E1ila FishData.lua> <Thurdi FishData.lua>
import re, sys, math, collections
db, gmA, gmB = sys.argv[1:4]
ZID = {"Durotar": 1411, "The Barrens": 1413, "Alterac Mountains": 1416, "Arathi Highlands": 1417,
       "Silverpine Forest": 1421, "Hillsbrad Foothills": 1424, "Loch Modan": 1432, "Stranglethorn Vale": 1434,
       "Westfall": 1436, "Wetlands": 1437, "Darkshore": 1439, "Ashenvale": 1440, "Stonetalon Mountains": 1442,
       "Desolace": 1443, "Feralas": 1444, "Dustwallow Marsh": 1445, "Tanaris": 1446, "Azshara": 1447,
       "Swamp of Sorrows": 1435, "The Hinterlands": 1425, "Western Plaguelands": 1422, "Eastern Plaguelands": 1423,
       "Felwood": 1448, "Un'Goro Crater": 1449, "Winterspring": 1452, "Thousand Needles": 1441,
       "Blasted Lands": 1419, "Moonglade": 1450, "Silithus": 1451, "Redridge Mountains": 1433, "Duskwood": 1431}
SHORT = {"Floating Debris": "Floating Debris", "Floating Wreckage": "Wreckage", "Oily Blackmouth School": "Oily Blackmouth",
         "Firefin Snapper School": "Firefin Snapper", "Sagefish School": "Sagefish", "Greater Sagefish School": "Greater Sagefish",
         "Stonescale Eel Swarm": "Stonescale Eel", "School of Deviate Fish": "Deviate Fish", "Oil Spill": "Oil Spill",
         "Patch of Elemental Water": "Elemental Water", "School of Tastyfish": "Tastyfish"}
def strings(path):
    return {int(m.group(1)): m.group(2) for m in re.finditer(r'\[(\d+)\] = "((?:[^"\\]|\\.)*)"', open(path).read())}
names, zones = strings(db + '/enUS/objects.lua'), strings(db + '/enUS/zones.lua')
ids = {i for i, n in names.items() if n in SHORT}
pf = collections.defaultdict(list)
for m in re.finditer(r'\n  \[(\d+)\] = \{(.*?)\n  \},', open(db + '/objects.lua').read(), re.S):
    oid = int(m.group(1))
    if oid in ids:
        for c in re.finditer(r'\{ ([\d.]+), ([\d.]+), (\d+), (\d+) \}', m.group(2)):
            zn = zones.get(int(c.group(3)))
            if zn in ZID: pf[zn].append((float(c.group(1)), float(c.group(2)), names[oid]))
INV = {v: k for k, v in ZID.items()}
gm = collections.defaultdict(list)
for path in (gmA, gmB):
    for zm in re.finditer(r"\[(\d+)\]\s*=\s*\{([^{}]*)\}", open(path).read()):
        zn = INV.get(int(zm.group(1)))
        for c, _ in re.findall(r"\[(\d+)\]\s*=\s*(\d+)", zm.group(2)):
            c = int(c); gm[zn].append(((c // 1000000) / 100, (c // 100 % 10000) / 100))
R, CAP, MIN = 7.0, 8, 3
lines, report = [], []
for zn in sorted(pf, key=lambda z: ZID[z]):
    left, pins = list(pf[zn]), []
    while left:
        best = max(left, key=lambda p: sum(1 for q in left if math.hypot(p[0]-q[0], p[1]-q[1]) < R))
        mem = [q for q in left if math.hypot(best[0]-q[0], best[1]-q[1]) < R]
        left = [q for q in left if q not in mem]
        if len(mem) >= MIN: pins.append((best, mem))
    pins.sort(key=lambda c: -len(c[1]))
    rows = []
    for best, mem in pins[:CAP]:
        kinds = [SHORT[k] for k, _ in collections.Counter(m[2] for m in mem).most_common()]
        conf = sum(1 for m in mem if any(math.hypot(m[0]-g[0], m[1]-g[1]) < 3 for g in gm[zn]))
        label = ", ".join(kinds[:2]) + (" +%d" % (len(kinds) - 2) if len(kinds) > 2 else "")
        rows.append('{ "%s", %.3f, %.3f, %d, %d }' % (label, best[0] / 100, best[1] / 100, len(mem), conf))
    if rows:
        lines.append('    [%d] = { -- %s\n        %s },' % (ZID[zn], zn, ",\n        ".join(rows)))
        report.append("%s: %d spawns, %d pins" % (zn, len(pf[zn]), len(rows)))
# New Forever zones have no Classic data. Riverglades (uiMapID 2548): the 5%
# map squares where WoW Forever players fished (wowgoldscout.com item pages
# for Mithril Bound Trunk, Stonescale Eel and Raw Greater Sagefish, Dec 7),
# grouped within 11%; pins go on the busiest square of each group.
RIVERGLADES = ("77.5,17.5 82.5,22.5 87.5,27.5 57.5,32.5 87.5,32.5 57.5,37.5 62.5,37.5 87.5,37.5 57.5,42.5 "
    "62.5,42.5 87.5,42.5 92.5,42.5 77.5,47.5 82.5,47.5 42.5,52.5 47.5,52.5 52.5,52.5 77.5,52.5 82.5,52.5 "
    "47.5,57.5 77.5,57.5 42.5,62.5 72.5,62.5 77.5,62.5 52.5,67.5 77.5,67.5 62.5,72.5 67.5,72.5 72.5,72.5 "
    "77.5,72.5 57.5,77.5 62.5,77.5 67.5,77.5 72.5,77.5 77.5,77.5 52.5,82.5 57.5,82.5 67.5,82.5 57.5,87.5 "
    "62.5,87.5 67.5,87.5")
sq = [tuple(map(float, p.split(","))) for p in RIVERGLADES.split()]
left, rows = list(sq), []
while left:
    best = max(left, key=lambda p: sum(1 for q in left if math.hypot(p[0]-q[0], p[1]-q[1]) < 11))
    mem = [q for q in left if math.hypot(best[0]-q[0], best[1]-q[1]) < 11]
    left = [q for q in left if q not in mem]
    if len(mem) >= 3:
        rows.append('{ "Fishing waters", %.3f, %.3f, %d, 0, "forever" }' % (best[0] / 100, best[1] / 100, len(mem)))
lines.append('    [2548] = { -- Riverglades (where Forever players fish)\n        %s },' % ",\n        ".join(rows[:CAP]))
report.append("Riverglades: %d squares, %d pins" % (len(sq), len(rows[:CAP])))
out = '''-- Fishing pool spots (generated by tools/gen_fish_pools.py; don't edit by hand).
-- Spawn points of the Classic pool objects from pfQuest's vanilla database
-- (github.com/shagu/pfQuest, MIT; built on VMaNGOS), grouped into pins on a
-- real spawn point. Cross-checked against GatherMate2 Classic data.
-- [uiMapID] = { { pools, x, y, spawns in the group, of them also in GatherMate2 [, "forever"] }, ... }
-- "forever": a new Forever zone, from where Forever players fished (wowgoldscout.com).
-- Classic data: WoW Forever may have moved some pools.
AetherPathfinder_FishPools = {
''' + "\n".join(lines) + "\n}\n"
open('../AetherPathfinder/AetherPathfinder_Fish.lua', 'w').write(out)
print("\n".join(report))
