import re, json, sys
from lupa import LuaRuntime
R = sys.argv[1]; OUT = sys.argv[2]
lua = LuaRuntime(unpack_returned_tuples=True)
C = R + '/src/corrections/Forever/combined/'
Q = lua.execute(open(C + 'foreverQuestDB.lua', encoding='utf-8').read())
I = lua.execute(open(C + 'foreverItemDB.lua', encoding='utf-8').read())
def lst(t):
    if t is None: return []
    if not hasattr(t, 'keys'): return [t]
    return [t[k] for k in sorted(t.keys())]
out = {}
for qid, q in Q.items():
    sb = q[2]; fb = q[3]
    out[int(qid)] = dict(
        name=q[1], level=q[5], minLevel=q[4], races=q[6], classes=q[7], zone=q[17],
        preGroup=[int(x) for x in lst(q[12])], preSingle=[int(x) for x in lst(q[13])],
        next=q[22], excl=[int(x) for x in lst(q[16])], breadcrumbFor=q[27],
        givers=(['c%d' % x for x in lst(sb[1])] + ['o%d' % x for x in lst(sb[2])] + ['i%d' % x for x in lst(sb[3])]) if sb else [],
        enders=(['c%d' % x for x in lst(fb[1])] + ['o%d' % x for x in lst(fb[2])]) if fb else [],
        rewItems=[])
for iid, it in I.items():
    for qid in lst(it[6]):
        if int(qid) in out: out[int(qid)]['rewItems'].append(int(iid))
# which layer touched each quest
F = R + '/src/corrections/Forever/'
def ids(path):
    return {int(m) for m in re.findall(r'^\s*\[(\d+)\]\s*=\s*\{', open(path, encoding='utf-8').read(), re.M)}
base = {int(m) for m in re.findall(r'^\[(\d+)\]', open(R + '/data/Forever/foreverQuestDB.lua', encoding='utf-8').read(), re.M)}
layers = dict(delta=ids(F + 'generated/foreverBaseQuest.lua'), traces=ids(F + 'traces/foreverQuestTraces.lua'),
              relations=ids(F + 'traces/foreverQuestRelationTraces.lua'), authored=ids(F + 'foreverQuestFixes.lua'),
              legacy=ids(F + 'legacy/classicQuestFixes.lua'))
for qid, v in out.items():
    v['layers'] = [k for k, s in layers.items() if qid in s]
# quest XP: Classic table and Forever traces
def xp(path):
    d = {}
    for m in re.finditer(r'\[(\d+)\]\s*=\s*\{(\d+),\s*(\d+)\}', open(path, encoding='utf-8').read()):
        d[int(m.group(1))] = [int(m.group(2)), int(m.group(3))]
    return d
X = R + '/support/Forever/QuestXP/'
json.dump(dict(quests=out, xp_classic=xp(X + 'xpDB-classic.lua'), xp_traces=xp(X + 'xpDB-traces.lua'),
               layer_sizes={k: len(v) for k, v in layers.items()}), open(OUT, 'w'))
print(len(out), 'quests;', sum(1 for v in out.values() if v['rewItems']), 'with reward items;',
      {k: len(v) for k, v in layers.items()}, 'base rows', len(base))
