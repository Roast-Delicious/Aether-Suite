# AetherMarks built-in drop data (user, Dec 8 20:03, "oh god yes"): for
# every quest item objective in QuestieDB Forever, the mobs that drop it, so
# they're baby blue from the start, before any drop or tooltip.
# Usage: python3 extract_marks_drops.py /tmp/qdb/data/Forever
#        -> AetherMarks/AetherMarks_Drops.lua
import re, sys
from lupa import LuaRuntime
SRC = sys.argv[1] if len(sys.argv) > 1 else '/tmp/qdb/data/Forever'
REPO = '/home/claude/aether-suite'
lua = LuaRuntime(unpack_returned_tuples=True)
def body(path, var):
    s = open(path, encoding='utf-8').read()
    m = re.search(var + r"\s*=\s*\[\[(return \{.*\})\]\]", s, re.S)
    return lua.execute(m.group(1))
Q = body(SRC + '/foreverQuestDB.lua', 'QuestieDB.questData')
N = body(SRC + '/foreverNpcDB.lua', 'QuestieDB.npcData')
I = body(SRC + '/foreverItemDB.lua', 'QuestieDB.itemData')
def lst(t):
    if t is None: return []
    return [t[i] for i in range(1, len(t) + 1)]
drops, names = {}, {}
for qid, q in Q.items():
    ob = q[10] if q is not None else None
    if ob is None: continue
    for e in lst(ob[3]):                                   # item objectives
        it = I[int(e[1])]
        if it is None or not it[1]: continue
        mobs = []
        for nid in lst(it[2]):                             # NPCs that drop it
            n = N[int(nid)]
            if n is None or not n[1]: continue
            if n[7] is None: continue                      # never spawns: nothing to color
            mobs.append(int(nid)); names[int(nid)] = n[1]
        if mobs:
            drops.setdefault(it[1], set()).update(mobs)
def q(s): return '"' + s.replace('\\', '\\\\').replace('"', '\\"') + '"'
out = ['-- Which mobs drop each quest item, generated from QuestieDB (Forever),',
       '-- GPLv3: see DATA_NOTICE.txt. tools/extract_marks_drops.py.',
       '-- AetherMarks_Drops[item name] = { NPC IDs }; AetherMarks_DropNames[NPC ID] = name',
       '-- (names match mobs whose ID the game hides, in combat or far away).',
       'AetherMarks_Drops = {']
for name in sorted(drops):
    out.append('[%s]={%s},' % (q(name), ','.join(str(n) for n in sorted(drops[name]))))
out.append('}')
out.append('AetherMarks_DropNames = {')
row = []
for nid in sorted(names):
    row.append('[%d]=%s,' % (nid, q(names[nid])))
    if len(row) == 6: out.append(''.join(row)); row = []
if row: out.append(''.join(row))
out.append('}')
open(REPO + '/AetherMarks/AetherMarks_Drops.lua', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print(len(drops), 'quest items,', len(names), 'mobs')
for k in ('Bloodscalp Tusk', 'Gnoll Paw', 'Red Burlap Bandana', 'Murloc Fin'):
    if k in drops: print(' ', k, [names[n] for n in sorted(drops[k])][:6])
