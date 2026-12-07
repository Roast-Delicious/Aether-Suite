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
# Zones the Classic data doesn't cover (new Forever zones, and zones where
# neither Classic source has pools): Wowhead's WoW Forever world map
# (wowhead.com/forever/world-map, its "Fishing" layer: where each fish is
# caught in Forever), read in the browser on Dec 7 from the page's own data
# (nether.wowhead.com/forever/data/world-map, wow.worldMap.classicplus.nodes),
# zone coordinates from the page's own Zones.locate. Only the pool fish
# (Oily Blackmouth, Firefin Snapper, Sagefish, Greater Sagefish, Stonescale
# Eel, Deviate Fish, Elemental Water, Whimsyfin); grouped within 7% on a real
# catch spot, groups >= 3, at most 8 per zone. The same data puts a pool-fish
# catch within 5% of 84 of the 91 Classic pins above (Westfall 6 of 6).
WOWHEAD = {
    1422: ("Western Plaguelands", [("Oily Blackmouth", 63.5, 81.3, 24), ("Oily Blackmouth", 33.6, 71.6, 23), ("Oily Blackmouth", 66.8, 63.5, 21),
           ("Oily Blackmouth", 51.8, 73.7, 20), ("Oily Blackmouth", 79.1, 80.4, 13), ("Oily Blackmouth", 54.0, 92.4, 12),
           ("Oily Blackmouth", 39.1, 76.9, 10), ("Oily Blackmouth", 75.9, 63.8, 9)]),
    1423: ("Eastern Plaguelands", [("Stonescale Eel", 86.5, 67.7, 5)]),
    1425: ("The Hinterlands", [("Firefin Snapper, Stonescale Eel", 76.4, 86.1, 27), ("Oily Blackmouth", 28.3, 43.8, 13),
           ("Oily Blackmouth", 49.7, 37.9, 13), ("Firefin Snapper, Stonescale Eel", 82.2, 56.0, 8), ("Stonescale Eel, Firefin Snapper", 77.9, 74.9, 7),
           ("Firefin Snapper, Oily Blackmouth", 79.0, 46.0, 6), ("Firefin Snapper, Stonescale Eel", 93.1, 20.9, 5), ("Firefin Snapper, Stonescale Eel", 87.9, 27.4, 4)]),
    1433: ("Redridge Mountains", [("Whimsyfin", 73.8, 57.4, 10), ("Whimsyfin", 61.4, 70.2, 9)]),
    1435: ("Swamp of Sorrows", [("Oily Blackmouth, Firefin Snapper", 74.7, 97.2, 7), ("Firefin Snapper, Oily Blackmouth", 94.4, 82.9, 6),
           ("Firefin Snapper, Oily Blackmouth", 83.1, 11.8, 4), ("Oily Blackmouth, Firefin Snapper", 90.4, 73.4, 3)]),
    1448: ("Felwood", [("Oily Blackmouth", 37.3, 49.1, 8), ("Oily Blackmouth", 61.2, 25.4, 5)]),
    1449: ("Un'Goro Crater", [("Oily Blackmouth", 34.3, 24.9, 8), ("Oily Blackmouth", 30.6, 50.5, 5)]),
    1450: ("Moonglade", [("Oily Blackmouth", 44.4, 53.5, 25), ("Oily Blackmouth", 50.3, 41.6, 24), ("Oily Blackmouth", 46.5, 66.4, 21),
           ("Oily Blackmouth", 55.6, 64.5, 11), ("Oily Blackmouth", 60.4, 47.0, 11), ("Oily Blackmouth", 46.6, 33.6, 10), ("Oily Blackmouth", 62.1, 55.7, 5)]),
    # Capitals (user Dec 7 06:52: none showed in Stormwind; the one built-in
    # city spot sat right under the fishing trainer's marker): where any fish
    # is caught in Forever, same grouping. Ironforge and Undercity aren't on
    # Wowhead's map, so they keep their built-in spot.
    1453: ("Stormwind City", [("Longjaw Mud Snapper, Brilliant Smallfish +1", 58.4, 73.1, 115), ("Longjaw Mud Snapper, Bristle Whisker Catfish +1", 69.7, 67.7, 88),
           ("Longjaw Mud Snapper, Bristle Whisker Catfish +1", 59.7, 59.4, 42), ("Longjaw Mud Snapper, Bristle Whisker Catfish +1", 61.6, 79.8, 36),
           ("Longjaw Mud Snapper, Bristle Whisker Catfish +1", 74.7, 79.9, 36), ("Rainbow Fin Albacore, Slitherskin Mackerel +4", 42.0, 66.6, 34)]),
    1454: ("Orgrimmar", [("Longjaw Mud Snapper, Bristle Whisker Catfish +1", 66.3, 30.4, 88), ("Longjaw Mud Snapper, Brilliant Smallfish +1", 36.2, 84.0, 29)]),
    1456: ("Thunder Bluff", [("Longjaw Mud Snapper, Bristle Whisker Catfish +1", 38.3, 58.4, 32), ("Longjaw Mud Snapper, Brilliant Smallfish +1", 24.7, 19.8, 15),
           ("Brilliant Smallfish, Longjaw Mud Snapper", 22.6, 4.7, 4)]),
    1457: ("Darnassus", [("Longjaw Mud Snapper, Bristle Whisker Catfish +1", 47.9, 51.9, 46), ("Longjaw Mud Snapper, Bristle Whisker Catfish +1", 52.4, 31.6, 33),
           ("Longjaw Mud Snapper, Brilliant Smallfish +1", 37.6, 35.9, 24), ("Longjaw Mud Snapper, Brilliant Smallfish +1", 44.4, 24.5, 21),
           ("Longjaw Mud Snapper, Bristle Whisker Catfish +1", 35.9, 44.9, 16), ("Longjaw Mud Snapper, Bristle Whisker Catfish +1", 38.1, 61.5, 12)]),
    2482: ("Mount Hyjal", [("Elemental Water", 74.2, 38.9, 47), ("Firefin Snapper", 34.3, 46.1, 8), ("Firefin Snapper", 22.9, 66.6, 6)]),
    2548: ("Riverglades", [("Firefin Snapper, Oily Blackmouth +1", 79.3, 50.9, 35), ("Firefin Snapper, Stonescale Eel +1", 67.7, 77.0, 23),
           ("Stonescale Eel, Firefin Snapper +1", 75.6, 65.5, 15), ("Oily Blackmouth, Stonescale Eel +1", 85.9, 25.5, 15), ("Greater Sagefish", 58.9, 36.5, 12),
           ("Oily Blackmouth, Firefin Snapper +1", 64.5, 88.5, 9), ("Greater Sagefish", 48.4, 51.8, 9), ("Firefin Snapper, Greater Sagefish +2", 56.5, 81.1, 8)]),
}
for mid, (zn, pins) in WOWHEAD.items():
    rows = ['{ "%s", %.3f, %.3f, %d, 0, "forever" }' % (lab, x / 100, y / 100, n) for lab, x, y, n in pins]
    lines.append('    [%d] = { -- %s (Wowhead Forever catches)\n        %s },' % (mid, zn, ",\n        ".join(rows)))
    report.append("%s: %d pins (Wowhead Forever)" % (zn, len(rows)))
out = '''-- Fishing pool spots (generated by tools/gen_fish_pools.py; don't edit by hand).
-- Spawn points of the Classic pool objects from pfQuest's vanilla database
-- (github.com/shagu/pfQuest, MIT; built on VMaNGOS), grouped into pins on a
-- real spawn point. Cross-checked against GatherMate2 Classic data.
-- [uiMapID] = { { pools, x, y, spawns in the group, of them also in GatherMate2 [, "forever"] }, ... }
-- "forever": from where each pool fish is caught in WoW Forever (Wowhead's Forever world map).
-- Classic data: WoW Forever may have moved some pools.
AetherPathfinder_FishPools = {
''' + "\n".join(lines) + "\n}\n"
open('../AetherPathfinder/AetherPathfinder_Fish.lua', 'w').write(out)
print("\n".join(report))
