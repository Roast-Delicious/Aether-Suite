# Dungeon quests (user, Dec 8 17:09: "We should not include dungeon quests
# in the quest suggestion/assessment"): every quest in AetherLedger_Data
# whose objectives are at least half inside a dungeon or raid, from QuestieDB
# Forever (raw area IDs of the objective spawns). Quests the quest log
# files under a dungeon were already left out of the data (extract_ledger).
# Usage: python3 extract_dungeon_quests.py /tmp/qdb/data/Forever
#        -> appends AetherLedger_DungeonQuests to AetherLedger_Plan.lua
import re, sys
from lupa import LuaRuntime
SRC = sys.argv[1] if len(sys.argv) > 1 else '/tmp/qdb/data/Forever'
REPO = '/home/claude/aether-suite'
lua = LuaRuntime(unpack_returned_tuples=True)
def body(path, var):
    s = open(path, encoding='utf-8').read()
    m = re.search(var + r"\s*=\s*\[\[(return \{.*\})\]\]", s, re.S)
    # QuestieDB's merged Forever export (tools/export-forever.lua -> src/corrections/Forever/combined/)
    # is plain Lua that returns the table; the raw data/Forever files wrap it in a string.
    return lua.execute(m.group(1) if m else s)
Q = body(SRC + '/foreverQuestDB.lua', 'QuestieDB.questData')
N = body(SRC + '/foreverNpcDB.lua', 'QuestieDB.npcData')
O = body(SRC + '/foreverObjectDB.lua', 'QuestieDB.objectData')
I = body(SRC + '/foreverItemDB.lua', 'QuestieDB.itemData')
def lst(t):
    if t is None: return []
    return [t[i] for i in range(1, len(t) + 1)]
# AreaTable IDs of the classic dungeons and raids. Each checked against the
# Forever data by where its bosses spawn (Dec 8): e.g. Edwin VanCleef 1581,
# Lord Cobrahn 718, Lord Roccor 1585, Highlord Omokk 1583, Lucifron 2717.
DUNGEON_AREAS = {
    2437: "Ragefire Chasm", 718: "Wailing Caverns", 1581: "The Deadmines", 209: "Shadowfang Keep",
    719: "Blackfathom Deeps", 717: "The Stockade", 721: "Gnomeregan", 491: "Razorfen Kraul",
    796: "Scarlet Monastery", 722: "Razorfen Downs", 1337: "Uldaman", 1176: "Zul'Farrak", 2100: "Maraudon",
    1477: "Sunken Temple", 1584: "Blackrock Depths", 1585: "Blackrock Depths", 1583: "Blackrock Spire",
    2557: "Dire Maul", 2057: "Scholomance", 2017: "Stratholme", 2159: "Onyxia's Lair", 2717: "Molten Core",
    1977: "Zul'Gurub", 2677: "Blackwing Lair", 3429: "Ruins of Ahn'Qiraj", 3428: "Temple of Ahn'Qiraj",
    3456: "Naxxramas",
}
# Forever's own dungeons (Dec 14, user's tracker showed Songblade Search 95772, an Excavation Site
# quest): QuestieDB's zones enum, "Forever: instance areas" (src/corrections/enum/zones.lua), with
# their subareas. Names match AetherLedger_DungeonLevels. Not the outdoor areas of the same name
# (KROL_DOK_STRONGHOLD 17780, THE_SHAPERS_TERRACE_FOREVER 16985, the Excavation Site exterior 17732).
FOREVER_DUNGEON_AREAS = {
    16544: "City of Dalaran", 16558: "City of Dalaran", 16559: "City of Dalaran", 16560: "City of Dalaran",
    16562: "City of Dalaran", 16550: "The Drowned City", 16554: "Blackmaw Hold",
    16611: "Ruins of Lordaeron", 16612: "Ruins of Lordaeron", 16614: "Ruins of Lordaeron",
    16615: "Ruins of Lordaeron", 16617: "Ruins of Lordaeron", 16620: "Alcaz Prison",
    16667: "The Shaper's Terrace", 16732: "Excavation Site: Wetlands", 16877: "Excavation Site: Wetlands",
    16878: "Excavation Site: Wetlands", 16879: "Excavation Site: Wetlands", 16880: "Excavation Site: Wetlands",
    16842: "Krol'dok Stronghold", 16919: "Hall of Thanes",
    17803: "Blackrock Depths", 17804: "Blackrock Spire",
}
DUNGEON_AREAS.update(FOREVER_DUNGEON_AREAS)
def areas(spawns):
    out = []
    if spawns is None: return out
    for a, coords in spawns.items():
        out += [int(a)] * max(1, len(lst(coords)))
    return out
def npc(nid):
    n = N[nid]; return areas(n[7]) if n is not None else []
def obj(oid):
    o = O[oid]; return areas(o[4]) if o is not None else []

lua.execute(open(REPO + '/AetherLedger/AetherLedger_Data.lua', encoding='utf-8').read())
DATA = {int(k) for k in lua.globals().AetherLedger_Data.keys()}
# Quests with only a tracker zone (AetherLedger_Zones) can sit on the tracker too (Dec 14).
DATA |= {int(k) for k in lua.globals().AetherLedger_Zones.keys()}
found = {}
for qid in sorted(DATA):
    q = Q[qid]
    if q is None: continue
    # The quest log files it under a dungeon (zoneOrSort): a dungeon quest, whatever its objectives.
    # Classic ones were already left out of the data; Forever's weren't (extract_ledger reads
    # QuestieDB's dungeons.lua, which lacks them).
    zos = q[17]
    if zos is not None and int(zos) in DUNGEON_AREAS:
        found[qid] = DUNGEON_AREAS[int(zos)]
        continue
    if q[10] is None: continue
    ob, pts = q[10], []
    for e in lst(ob[1]): pts += npc(int(e[1]))                        # creatures
    for e in lst(ob[2]): pts += obj(int(e[1]))                        # objects
    for e in lst(ob[3]):                                              # items
        it = I[int(e[1])]
        if it is None: continue
        for nid in lst(it[2]): pts += npc(int(nid))
        for oid in lst(it[3]): pts += obj(int(oid))
    for e in lst(ob[5]):                                              # kill credit
        for nid in lst(e[1]): pts += npc(int(nid))
    if not pts: continue
    inside = [a for a in pts if a in DUNGEON_AREAS]
    # half or more inside (Dec 13: QuestieDB's merged Forever data adds outdoor sources for some
    # dungeon-run quests, e.g. The Test of Righteousness 1654: 2 of 4 objectives in dungeons)
    if len(inside) * 2 >= len(pts):
        found[qid] = DUNGEON_AREAS[max(set(inside), key=inside.count)]
plan = REPO + '/AetherLedger/AetherLedger_Plan.lua'
s = open(plan, encoding='utf-8').read()
s = s[:s.index('\n-- Dungeon quests')] + '\n' if '\n-- Dungeon quests' in s else s
s += ('-- Dungeon quests (Dec 8): at least half the objectives inside a dungeon or raid, or filed\n'
      '-- under one in the quest log (Forever\'s dungeons, Dec 14).\n'
      '-- Left out of quest stops, plans and their speed. tools/extract_dungeon_quests.py.\n'
      'AetherLedger_DungeonQuests = {\n' + ''.join('[%d]=true,\n' % q for q in sorted(found)) + '}\n')
# Soloable dungeons (Ledger 1.26.0, Dec 13): each dungeon quest's dungeon, and every dungeon's
# level range from DonData's Data/Dungeon_Levels.lua (hand-checked against the game's Group Finder;
# DON = the unzipped DonData folder). A dungeon counts as soloable at its top level + a margin.
import os
DON = os.environ.get('DON', '/tmp/dl/dondata/x/DonData')
def q(t): return '"' + t.replace('\\', '\\\\').replace('"', '\\"') + '"'
s += ('-- Each dungeon quest\'s dungeon (the dungeon most of its objectives are in, or the one\n'
      '-- the quest log files it under).\n'
      'AetherLedger_QuestDungeon = {\n' + ''.join('[%d]=%s,\n' % (k, q(found[k])) for k in sorted(found)) + '}\n')
LEVELS_HEAD = '-- Dungeon level ranges { lowest, top } (DonData, checked against the game\'s Group Finder).\n'
if not os.path.isdir(DON):
    # Without DonData (Dec 14: only the quest lists changed): keep the level and entrance tables
    # already in the file, word for word.
    old = open(plan, encoding='utf-8').read()
    s += old[old.index(LEVELS_HEAD):]
    lv = dict((m.group(1), 1) for m in re.finditer(r'^\["([^"]+)"\]=\{\d+,\d+\}', old, re.M))
    print('no DonData at', DON, '- kept the level and entrance tables')
else:
    lv = {}
    for m in re.finditer(r'^\s*\[\d+\]\s*=\s*\{\s*(\d+),\s*(\d+)\s*\},?\s*--\s*([^(\n]+?)\s*(?:\(|$)', open(DON + '/Data/Dungeon_Levels.lua', encoding='utf-8').read(), re.M):
        lv[m.group(3).strip()] = (int(m.group(1)), int(m.group(2)))
    assert len(lv) > 25, lv
    s += (LEVELS_HEAD + 'AetherLedger_DungeonLevels = {\n'
          + ''.join('[%s]={%d,%d},\n' % (q(n), a, b) for n, (a, b) in sorted(lv.items())) + '}\n')
    # Main entrance of each dungeon (DonData's Data/Dungeon_Entrances.lua, checked by hand in the
    # game): where Show on Map puts its waypoint.
    ent = {}
    for m in re.finditer(r'^\s*\[\d+\]\s*=\s*\{\s*\{\s*(\d+),\s*([\d.]+),\s*([\d.]+)\s*\}.*?--\s*(.*)$', open(DON + '/Data/Dungeon_Entrances.lua', encoding='utf-8').read(), re.M):
        note = m.group(4).strip()
        # the dungeon's name starts the comment ("The Deadmines: the mine in Moonbrook"); names can
        # hold a colon themselves ("Excavation Site: Wetlands"), so match the longest known name first
        names = sorted((n for n in lv if note.startswith(n)), key=len, reverse=True)
        name = names[0] if names else re.split(r'[:(]', note)[0].strip()
        ent.setdefault(name, (int(m.group(1)), float(m.group(2)), float(m.group(3))))
    s += ('-- Each dungeon\'s main entrance { uiMapID, x, y } (DonData, checked in the game).\n'
          'AetherLedger_DungeonEntrances = {\n' + ''.join('[%s]={%d,%g,%g},\n' % (q(n), a, b, c) for n, (a, b, c) in sorted(ent.items())) + '}\n')
    print('entrances', len(ent), 'levels without an entrance:', sorted(set(lv) - set(ent)))
# (Classic names DonData lacks, e.g. Sunken Temple, Molten Core, are older and handled by the tracker's
# DUNGEON_ALIAS or have no solo rule; Forever's own must all have a range.)
missing = sorted(set(FOREVER_DUNGEON_AREAS.values()) - set(lv))
assert not missing, ('dungeons with no level range', missing)
open(plan, 'w', encoding='utf-8').write(s)
by = {}
for k, d in found.items(): by[d] = by.get(d, 0) + 1
print(len(found), 'dungeon quests', sorted(by.items(), key=lambda x: -x[1]))
