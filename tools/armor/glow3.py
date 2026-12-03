# Round 14 (user 21:14: "either smaller or less prevalent"): two options on
# the gray-outline flames. A: shorter still. B: same height as now but only
# the hottest spots of the outline flare, so flames come and go along it.
import sys; sys.argv = ['x']; sys.path.insert(0, '/home/claude/models')
import glow2, figs
d4 = figs.d4
def make(mode):
    src = glow2.src
    if 'dy = (3.2 + 3.0 * n1) * S' in src: pass
    def rep(a, b):
        nonlocal src
        assert a in src, a; src = src.replace(a, b)
    rep('(0, 0), 1.8 * S) * 0.75', '(0, 0), 1.6 * S) * 0.7')
    if mode == 'E':   # B, with no glow at all: only gold (damaged) and red (broken) flames
        rep('(0, 0), 1.6 * S) * 0.7', '(0, 0), 1.6 * S) * 0.0')
        rep('fire2 = np.clip(lick2 * (0.4 + 0.8 * heat), 0, 1)', 'fire2 = np.clip(lick2 * np.clip((heat - 0.5) * 3.2, 0, 1), 0, 1)')
        rep('_fl = np.clip(_lk * (0.35 + 0.8 * heat) * 1.25, 0, 1)', '_fl = np.clip(_lk * np.clip((heat - 0.5) * 3.0, 0, 1) * 1.4, 0, 1)')
        # keep each color true in the flames (no whitening toward pink): red stays red, gold goes yellow at the core
        rep("add(_fl, c * (1 - heat[..., None] * 0.3) + (0.55 * c + 0.45 * 255) * heat[..., None] * 0.3)",
            "over(np.clip(_fl * 1.3, 0, 1), c * (1 - heat[..., None] * 0.6) + (c + (255 - c) * np.array([0.18, 0.06, 0.04] if conds[part] == 'broken' else [0.3, 0.4, 0.15])) * heat[..., None] * 0.6)")
        # broken (red) pieces flare a little more often than damaged (gold) ones (user Dec 3 02:06)
        rep("_fl = np.clip(_lk * np.clip((heat - 0.5) * 3.0, 0, 1) * 1.4, 0, 1)",
            "_fl = np.clip(_lk * np.clip((heat - (0.34 if conds[part] == 'broken' else 0.44)) * 3.0, 0, 1) * (1.6 if conds[part] == 'broken' else 1.4), 0, 1)"
            " * np.clip(cv2.dilate(m, np.ones((int(0.5 * S) * 2 + 1,) * 2, np.uint8)), 0, 1)")
        # shorter flames that stay close to their piece (user Dec 3 02:12)
        rep('dy = (2.4 + 2.25 * n1) * S', 'dy = (1.75 + 1.65 * n1) * S')
        rep('fire2 = np.clip(lick2 * np.clip((heat - 0.5) * 3.2, 0, 1), 0, 1)',
            'fire2 = np.clip(lick2 * np.clip((heat - 0.44) * 3.2, 0, 1), 0, 1) * np.clip(cv2.dilate(lit, np.ones((int(1.1 * S) * 2 + 1,) * 2, np.uint8)), 0, 1)')
        ns = dict(d4.__dict__); exec(src, ns)
        ns['COND'] = dict(ns['COND'], damaged=(255, 176, 0), broken=(220, 16, 20))   # a true red, user Dec 3 02:18
        ns['cond'] = lambda p: 'broken' if p <= 0 else 'damaged' if p <= 25 else 'good'
        return ns
    if mode == 'C':   # between A and B: a little shorter, a little sparser
        rep('dy = (2.4 + 2.25 * n1) * S', 'dy = (2.05 + 1.9 * n1) * S')
        rep('fire2 = np.clip(lick2 * (0.4 + 0.8 * heat), 0, 1)', 'fire2 = np.clip(lick2 * np.clip((heat - 0.32) * 2.2, 0, 1), 0, 1)')
        rep('_fl = np.clip(_lk * (0.35 + 0.8 * heat) * 1.25, 0, 1)', '_fl = np.clip(_lk * np.clip((heat - 0.32) * 2.1, 0, 1) * 1.3, 0, 1)')
    elif mode == 'A':
        rep('dy = (2.4 + 2.25 * n1) * S', 'dy = (1.7 + 1.6 * n1) * S')
    else:
        rep('fire2 = np.clip(lick2 * (0.4 + 0.8 * heat), 0, 1)', 'fire2 = np.clip(lick2 * np.clip((heat - 0.5) * 3.2, 0, 1), 0, 1)')
        rep('_fl = np.clip(_lk * (0.35 + 0.8 * heat) * 1.25, 0, 1)', '_fl = np.clip(_lk * np.clip((heat - 0.5) * 3.0, 0, 1) * 1.4, 0, 1)')
    ns = dict(d4.__dict__); exec(src, ns); return ns
NS = {'A': make('A'), 'B': make('B'), 'C': make('C'), 'E': make('E')}
def render(mode, figset, t, pct):
    ns = NS[mode]; MS, ALL = figset
    ns['MS'], ns['ALL'], ns['EXTRA'] = MS, ALL, ns['np'].zeros((d4.Hp, d4.Wp), ns['np'].float32)
    ns['P_ORDER'] = ['ranged', 'legs', 'feet', 'waist', 'chest', 'wrists', 'hands', 'shoulders', 'head', 'mainhand', 'offhand']
    return ns['render'](t, pct)
