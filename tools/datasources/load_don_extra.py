"""DonData's learned tables -> JSON: python3 -I load_don_extra.py <DonData folder> don_extra.json"""
import json, sys
from lupa import LuaRuntime
D, OUT = sys.argv[1], sys.argv[2]
L = LuaRuntime(unpack_returned_tuples=True)
ns = L.eval('{}')
fn = L.execute('return function(src, ns) local f = assert(load(src)); f("DonData", ns) end')
for f in ['ATT_Quests', 'Extra_Quests']:
    fn(open(f'{D}/Data/{f}.lua', encoding='utf-8').read(), ns)
def py(v):
    return {str(k): py(v[k]) for k in v.keys()} if hasattr(v, 'keys') else v
T = ['GAME_LEVELS', 'COLLECTION_FILLED', 'LEARNED_REWARDS', 'LEARNED_PREREQS', 'EXTRA_NOT_HERE',
     'QUEST_EXCL', 'EXTRA_LEVELS', 'EXTRA_BREADCRUMB_FOR']
json.dump({t: py(ns[t]) for t in T}, open(OUT, 'w'))
