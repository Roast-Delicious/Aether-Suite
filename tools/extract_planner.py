# Hub planner data (Nov 28): for every quest in AetherLedger_Data, from
# QuestieDB Forever (github.com/Questie/QuestieDB, data/Forever):
#   elite     1 if a creature you must kill is elite/rare elite/boss
#             (directly, by kill credit, or most of an item's drop sources)
#   objective zone + spot (median of the objective spawns in that zone)
#   turn-in zone + spot (the ender's spawn)
# Area IDs -> uiMapIDs are learned from our own data (giver spawns and
# quest-log zones), since that table isn't in the QuestieDB repo.
# Usage: python3 extract_planner.py /tmp/qdb/data/Forever
#        -> AetherLedger/AetherLedger_Plan.lua
# Then run extract_dungeon_quests.py again: it appends the dungeon list
# (AetherLedger_DungeonQuests) to the same file, which this rewrites.
import re, sys, statistics
from collections import Counter, defaultdict
from lupa import LuaRuntime
SRC = sys.argv[1] if len(sys.argv) > 1 else '/tmp/qdb/data/Forever'
REPO = '/home/claude/brand'   # setup.sh links it to the repo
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

# our data
lua.execute(open(REPO + '/AetherLedger/AetherLedger_Data.lua', encoding='utf-8').read())
G = lua.globals()
DATA = {int(k): v for k, v in G.AetherLedger_Data.items()}
ZONES = {int(k): (v[1], v[2]) for k, v in G.AetherLedger_Zones.items()}

# ---- area -> uiMap, learned ----
votes = defaultdict(Counter)
for qid, d in DATA.items():
    q = Q[qid]
    if q is None: continue
    sb = q[2]
    for nid in lst(sb[1]) if sb is not None else []:
        n = N[nid]
        if n is None or n[7] is None: continue
        for a, coords in n[7].items():
            for c in lst(coords):
                if c and abs(c[1] - d[5]) < 0.6 and abs(c[2] - d[6]) < 0.6:
                    votes[int(a)][int(d[4])] += 3
    zos = int(q[17] or 0)
    home = ZONES.get(qid, (0, 0))[0]
    if zos > 0 and home: votes[zos][int(home)] += 1
AREA = {a: c.most_common(1)[0][0] for a, c in votes.items()}

def spots(spawns):
    out = []
    if spawns is None: return out
    for a, coords in spawns.items():
        mp = AREA.get(int(a))
        if not mp: continue
        for c in lst(coords):
            if c and c[1] is not None and c[1] >= 0 and c[2] >= 0:
                out.append((mp, c[1], c[2]))
    return out

def npc_spots(nid):
    n = N[nid]; return spots(n[7]) if n is not None else []
def obj_spots(oid):
    o = O[oid]; return spots(o[4]) if o is not None else []
def rank(nid):
    n = N[nid]; return int(n[6] or 0) if n is not None else 0
ELITE = {1, 2, 3}

out, stats = {}, Counter()
for qid in sorted(DATA):
    q = Q[qid]
    if q is None: stats['missing'] += 1; continue
    pts, elite = [], False
    ob = q[10]
    if ob is not None:
        for e in lst(ob[1]):                                   # creatures
            nid = int(e[1]); pts += npc_spots(nid); elite |= rank(nid) in ELITE
        for e in lst(ob[2]):                                   # objects
            pts += obj_spots(int(e[1]))
        for e in lst(ob[3]):                                   # items
            it = I[int(e[1])]
            if it is None: continue
            drops = [int(x) for x in lst(it[2])]
            for nid in drops: pts += npc_spots(nid)
            for oid in lst(it[3]): pts += obj_spots(int(oid))
            withspawn = [nid for nid in drops if npc_spots(nid)]
            if withspawn and sum(rank(n) in ELITE for n in withspawn) * 2 >= len(withspawn): elite = True
        for e in lst(ob[5]):                                   # kill credit
            for nid in lst(e[1]):
                pts += npc_spots(int(nid)); elite |= rank(int(nid)) in ELITE
    obj = None
    if pts:
        z = Counter(p[0] for p in pts).most_common(1)[0][0]
        zp = [p for p in pts if p[0] == z]
        obj = (z, round(statistics.median(p[1] for p in zp), 1), round(statistics.median(p[2] for p in zp), 1))
        stats['obj'] += 1
    turn = None
    fb = q[3]
    if fb is not None:
        for nid in lst(fb[1]):
            s = npc_spots(int(nid))
            if s: turn = Counter((p[0]) for p in s).most_common(1)[0][0]; tp = [p for p in s if p[0] == turn][0]; turn = tp; break
        if not turn:
            for oid in lst(fb[2]):
                s = obj_spots(int(oid))
                if s: turn = s[0]; break
    if turn: stats['turn'] += 1
    if elite: stats['elite'] += 1
    if obj or turn or elite:
        out[qid] = (1 if elite else 0, obj, turn)

def f(t): return '0,0,0' if not t else '%d,%s,%s' % (t[0], ('%g' % t[1]), ('%g' % t[2]))
lines = ['[%d]={%d,%s,%s},' % (qid, e, f(o), f(t)) for qid, (e, o, t) in sorted(out.items())]
hdr = '''-- AetherLedger hub planner data, generated from QuestieDB (Forever), GPLv3:
-- see DATA_NOTICE.txt. tools/extract_planner.py.
-- [questID] = { elite (1 = an elite to kill), objective uiMapID, x, y,
--   turn-in uiMapID, x, y }  (0 = unknown; x, y in percent)
AetherLedger_Plan = {
'''
open(REPO + '/AetherLedger/AetherLedger_Plan.lua', 'w').write(hdr + '\n'.join(lines) + '\n}\n')
print('areas', len(AREA), 'quests', len(DATA), dict(stats))
