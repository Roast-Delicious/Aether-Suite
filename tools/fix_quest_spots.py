# Spots the merged sources get wrong; run last by rebuild_ledger_data.sh.
# Minor Manifestation of Earth (5891) stands in Durotar (Spirit Rock) and
# Mulgore (Kodo Rock). QuestieDB's Forever fixes give it one spot, the
# dwarves' in Dun Morogh, and that sent Mousse, a Tauren standing beside it, on
# a 40-minute trip (user Dec 29 09:53; his spot 51.9, 80.2). QuestieDB's own
# base list has both; Skyborne (92467/8) and dwarves (94374/5) are right.
import os, re
A = os.path.dirname(os.path.realpath(__file__)) + '/../AetherLedger/'
SPOT = {1517: (1411, 44.0, 76.2), 1518: (1411, 44.0, 76.2), 1520: (1412, 52.0, 80.4), 1521: (1412, 52.0, 80.4)}
data, plan = open(A + 'AetherLedger_Data.lua', encoding='utf-8').read(), open(A + 'AetherLedger_Plan.lua', encoding='utf-8').read()
def put(s, pat, new):
    s, n = re.subn(pat, new, s, flags=re.M); assert n == 1, (pat, n); return s
for q, (m, x, y) in SPOT.items():
    if q in (1518, 1521): data = put(data, r'^(\[%d\]=\{"Call of Earth",4,4,)[\d.]+,[\d.]+,[\d.]+,' % q, r'\g<1>%d,%g,%g,' % (m, x, y))
    else:
        data = put(data, r'^\[%d\]=\{0,\d+\},' % q, '[%d]={0,%d},' % (q, m))
        plan = put(plan, r'^(\[%d\]=\{0,0,0,0,)[\d.]+,[\d.]+,[\d.]+\},' % q, r'\g<1>%d,%g,%g},' % (m, x, y))
open(A + 'AetherLedger_Data.lua', 'w', encoding='utf-8').write(data); open(A + 'AetherLedger_Plan.lua', 'w', encoding='utf-8').write(plan)
