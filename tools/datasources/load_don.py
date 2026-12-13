import json, sys
from lupa import LuaRuntime
D = sys.argv[1]; OUT = sys.argv[2]
L = LuaRuntime(unpack_returned_tuples=True)
ns = L.eval('{}')
for f in ['ATT_Quests', 'Extra_Quests', 'Item_Starts']:
    fn = L.execute('return function(src, ns) local f = assert(load(src)); f("DonData", ns) end')
    fn(open(f'{D}/Data/{f}.lua', encoding='utf-8').read(), ns)
def lst(t):
    if t is None: return []
    if not hasattr(t, 'keys'): return [t]
    return [t[k] for k in sorted(t.keys())]
out = {}
for tab, tag in (('ATT_QUESTS', 'att'), ('EXTRA_QUESTS', 'extra')):
    T = ns[tab]
    for qid, q in T.items():
        qid = int(qid)
        if qid in out: out[qid]['also'] = tag; continue
        out[qid] = dict(tab=tag, map=q[1], faction=q[4], level=q[5],
            prereqs=[int(x) for x in lst(q[6])], givers=[int(x) if not isinstance(x, str) else x for x in lst(q[7])],
            flags=q[8], classes=[int(x) for x in lst(q[9])], races=[int(x) for x in lst(q[10])],
            prereqsNeeded=q[11], name=q[13], origin=q[14], dungeon=q[15])
print({tab: len(list(ns[tab].keys())) for tab in ('ATT_QUESTS','EXTRA_QUESTS')}, 'union', len(out))
json.dump(out, open(OUT, 'w'))
from collections import Counter
print(Counter((v['tab'], v['origin']) for v in out.values()))
print(Counter(v.get('also') for v in out.values()))
