import re, json, sys
from lupa import LuaRuntime
SRC = sys.argv[1]; OUT = sys.argv[2]
lua = LuaRuntime(unpack_returned_tuples=True)
def body(path, var):
    s = open(path, encoding='utf-8').read()
    m = re.search(var + r"\s*=\s*\[\[(return \{.*\})\]\]", s, re.S)
    return lua.execute(m.group(1))
def lst(t):
    if t is None: return []
    if not hasattr(t, 'keys'): return [t]
    return [t[k] for k in sorted(t.keys())]
Q = body(SRC + '/foreverQuestDB.lua', 'QuestieDB.questData')
I = body(SRC + '/foreverItemDB.lua', 'QuestieDB.itemData')
out = {}
for qid, q in Q.items():
    sb = q[2]; fb = q[3]
    out[int(qid)] = dict(
        name=q[1], level=q[5], minLevel=q[4], races=q[6], classes=q[7],
        zone=q[17], preGroup=[int(x) for x in lst(q[12])], preSingle=[int(x) for x in lst(q[13])],
        next=q[22], excl=[int(x) for x in lst(q[16])], breadcrumbFor=q[27],
        givers=(['c%d' % x for x in lst(sb[1])] + ['o%d' % x for x in lst(sb[2])] + ['i%d' % x for x in lst(sb[3])]) if sb else [],
        enders=(['c%d' % x for x in lst(fb[1])] + ['o%d' % x for x in lst(fb[2])]) if fb else [],
        rep={str(int(e[1])): e[2] for e in lst(q[26])} if q[26] else {},
        rewItems=[])
for iid, it in I.items():
    for qid in lst(it[6]):
        if int(qid) in out: out[int(qid)]['rewItems'].append(int(iid))
json.dump(out, open(OUT, 'w'))
print(len(out), 'quests;', sum(1 for v in out.values() if v['rewItems']), 'with reward items')
