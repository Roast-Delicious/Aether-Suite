# Glow (of mock/castbar_smoke_aether.py) for every spell color, at a fast cast
# (1.5 s) and at Hearthstone's speed (10 s) (user Dec 17 13:18: "show glow
# for all skills. hearthstone speed and fast cast").
import os, sys
exec(open('/home/claude/aether-suite/mock/castbar_smoke_aether.py').read().split("ROWS = [('mist', 'Mist')")[0])
COLORS = [('Physical', (1.00, 0.69, 0.00)), ('Holy', (1.00, 0.90, 0.50)), ('Fire', (1.00, 0.50, 0.00)),
          ('Nature', (0.30, 1.00, 0.30)), ('Frost', (0.50, 1.00, 1.00)), ('Shadow', (0.50, 0.50, 1.00)),
          ('Arcane', (1.00, 0.50, 1.00))]
SP = [('1.5 s cast', 1.5), ('10 s cast (Hearthstone)', 10.0)]
def compose(t):
    global DUR
    cols = []
    for lab, dur in SP:
        rows = []
        for name, col in COLORS:
            keep = DUR; DUR = dur
            try: img = strip('B', np.array(col), t, 'glow')
            finally: DUR = keep
            rows.append(tile(img, name, lab))
        cols.append(np.vstack(rows))
    return np.hstack([cols[0], np.zeros((cols[0].shape[0], 6, 3), np.uint8), cols[1]])
if os.environ.get('STILL'):
    _I.fromarray(compose(1.0)).save(OUT + 'castbar_smoke_glow_all.png'); sys.exit()
render(OUT + 'castbar_smoke_glow_all.mp4', [i / 30 for i in range(int(30 * 11.3))])
print('ok')
