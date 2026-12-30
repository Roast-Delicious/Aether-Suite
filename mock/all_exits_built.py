# What Ledger 1.37.0's own list of exits puts on the Barrens map, with the user's walked crossings.
import os, sys, io, contextlib
os.chdir('/home/claude/aether-suite/tools'); src = open('ledger_next_zone_spot_test.py').read()
g = {}
with contextlib.redirect_stdout(io.StringIO()): exec(src[:src.index("\ndef go(")], g)
L = g['L']
L.execute('''R[1454]={-3680.6,-5083.2,2273.9,1338.5}; N[1454]="Orgrimmar"; R[1445]={-975,-6225,-2033.3,-5533.3}; N[1445]="Dustwallow Marsh"; R[1439]=nil
AetherLedgerDB.crossings = {{1411,34.16,42.62,1413,63.04,19.34,4},{1411,34.77,57.32,1413,63.36,27.02,2},{1412,41.33,12.68,1442,67.87,97.33,2},{1412,38.53,40.65,1456,38.81,78.77,2},{1413,68.86,41.29,1411,45.52,84.78,1},{1413,63.05,25.22,1411,34.16,53.86,2},
{1413,73.19,20.41,1411,53.55,44.68,1},{1413,44.27,91.99,1441,32.46,21.78,3},{1413,34.14,27.76,1442,83.52,97.58,2},{1413,34.45,26.89,1442,84.17,95.83,1},{1440,68.82,86.81,1413,48.27,4.14,3},{1445,28.47,47.24,1413,50.21,78.43,1},{1454,49.32,94.97,1411,45.59,12.1,16},
{1456,58.46,16.92,1412,41.84,30.01,3},{1456,24.03,52.81,1412,35.91,36.18,1},{1456,50.52,12.41,1412,40.46,29.24,1}}
AetherLedger_Travel_ForgetCrossings()''')
def exits(m): return [(L.eval('N[%d]' % e.to) or str(e.to), round(e.x * 100, 1), round(e.y * 100, 1)) for e in L.eval('AetherLedger_Travel.Exits(%d)' % m).values()]
for m in (1413, 1412, 1411, 1454, 1456, 1442): print(L.eval('N[%d]' % m), exits(m))
sys.argv = ['x', '/mnt/user-data/uploads/54fd94a4-image.png', '/dev/null']
s = open('../mock/all_exits.py').read(); exec(s[:s.index("box = [")])
im = CLEAN.copy()
for i, (n, x, y) in enumerate(exits(1413), 1):
    a_ = art('gate_orgrimmar' if n == 'Orgrimmar' else 'gate_eyes', E_).copy(); b = np.asarray(a_).copy(); b[..., 3] = (b[..., 3] * .82).astype(np.uint8)
    put(im, Image.fromarray(b), x, y, 35)
im.crop([int(v) for v in (X0, Y0, X1, Y1)]).save('/home/claude/frames/exits_built.png')
c = im.crop([int(v) for v in (P(30, 0)[0], Y0, P(70, 0)[0], P(0, 34)[1])]); c.resize((c.size[0] * 3, c.size[1] * 3), 3).save('/home/claude/frames/exits_zoom.png')
