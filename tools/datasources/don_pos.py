"""DonData quest spots -> JSON for extract_ledger.py (DON_POS):
python3 -I don_pos.py <DonData folder> don_pos.json   ->  {questID: [uiMapID, x, y, faction]}"""
import json, sys
from lupa import LuaRuntime
D, OUT = sys.argv[1], sys.argv[2]
L = LuaRuntime(unpack_returned_tuples=True)
ns = L.eval('{}')
fn = L.execute('return function(src, ns) local f = assert(load(src)); f("DonData", ns) end')
for f in ['ATT_Quests', 'Extra_Quests']:
    fn(open(f'{D}/Data/{f}.lua', encoding='utf-8').read(), ns)
pos = {}
for t in ('ATT_QUESTS', 'EXTRA_QUESTS'):          # ATT first: EXTRA is only merged where ATT has nothing
    for k, q in ns[t].items():
        if int(k) not in pos and q[1] and q[2] is not None and q[3] is not None:
            pos[int(k)] = [int(q[1]), float(q[2]), float(q[3]), q[4]]
json.dump({str(k): v for k, v in sorted(pos.items())}, open(OUT, 'w'))
print(len(pos), 'quest spots')
