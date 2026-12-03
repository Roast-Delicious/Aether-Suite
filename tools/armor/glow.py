# Round 12 idea (user 18:47): flames glow round the piece's outline instead of
# filling it. A lit piece stays dark inside with a bright rim in its color;
# fire licks off its outer edge into the space round the figure only (never
# over a neighbouring piece), slow (8 s loop).
import sys; sys.argv = ['x']; sys.path.insert(0, '/home/claude/models')
import figs
d8 = figs.d8; d4 = figs.d4; src = d8.d7.src
def rep(a, b):
    global src
    assert a in src, a; src = src.replace(a, b)
rep('add(np.asarray(el, np.float32) / 255 * (WT > 0.3), FIELD * 0.6 + 100)', 'pass')
rep("if cnd != 'broken': continue", 'continue')
rep('over(em * 0.6, (40, 44, 52))', 'pass')
rep('over(edge * 0.9, STEELC[None, None] * (1 - WT[..., None]) + FIELD * WT[..., None])', 'over(edge * 0.9, STEELC[None, None] + 0 * WT[..., None])')
# softer, slower licks; worn pieces only glow (no licks)
rep('lit = np.maximum(lit, MS[part] * LIGHT[conds[part]])', 'lit = np.maximum(lit, MS[part] * (1.0 if LIGHT[conds[part]] >= 1 else 0.0))')
rep('add(cv2.GaussianBlur(lit, (0, 0), 2.5 * S) * 0.9 * (0.85 + 0.15 * math.sin(2 * math.pi * 2 * t)), FIELD)',
    'add(cv2.GaussianBlur(np.maximum(lit, sum(MS[p_] * (0.6 if conds[p_] == "worn" else 0) for p_ in P_ORDER)), (0, 0), 2.2 * S) * 0.8 * (0.9 + 0.1 * math.sin(2 * math.pi * t)), FIELD)')
rep('add(np.clip(fire2 * 1.6, 0, 1),', 'add(np.clip(fire2 * 0.8, 0, 1),')
# inside: dark with a faint tint of its color, bright rim on top
i = src.index("FILL_START") if "FILL_START" in src else None
import re
k0 = src.index('_ys = np.where(m.max(axis=1) > 0.5)[0]')
k1 = src.index("over(cv2.erode(m, np.ones((3, 3), np.uint8)) * (0.6 + 0.38 * w_), fillc)") + len("over(cv2.erode(m, np.ones((3, 3), np.uint8)) * (0.6 + 0.38 * w_), fillc)")
src = src[:k0] + 'over(m * 0.22, c * 0.5)' + src[k1:]
rep('over(rim * w_ * pulse, 0.7 * c + 0.3 * 255)',
    '_k1 = np.ones((int(0.5 * S) * 2 + 1,) * 2, np.uint8); over(np.clip(m - cv2.erode(m, _k1), 0, 1), 0.75 * c + 0.25 * 255)')
exec(src, d4.__dict__); render = d4.render
