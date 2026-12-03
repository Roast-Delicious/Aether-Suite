# Round 13 (user 18:58): the glow version, but every piece's outline stays
# gray; damage shows only as flames in the condition color: flames lick up
# off a damaged piece's outline (over its neighbours too, so a chest in the
# middle of the body still burns) and off the figure's outer edge.
import sys; sys.argv = ['x']; sys.path.insert(0, '/home/claude/models')
import glow
src = glow.src
def rep(a, b):
    global src
    assert a in src, a; src = src.replace(a, b)
rep('over(m * 0.22, c * 0.5)', 'pass')
rep('_k1 = np.ones((int(0.5 * S) * 2 + 1,) * 2, np.uint8); over(np.clip(m - cv2.erode(m, _k1), 0, 1), 0.75 * c + 0.25 * 255)',
    '_k1 = np.ones((int(0.5 * S) * 2 + 1,) * 2, np.uint8); _rb = np.clip(m - cv2.erode(m, _k1), 0, 1)\n'
    '        _sb = cv2.GaussianBlur(_rb, (0, 0), 0.6 * S)\n'
    '        _lk = cv2.remap(_sb, xx + dx.astype(np.float32), yy + np.maximum(dy * 0.42, 0).astype(np.float32), cv2.INTER_LINEAR, borderValue=0)\n'
    '        _fl = np.clip(_lk * (0.35 + 0.8 * heat) * 1.25, 0, 1) if w_ >= 1 else np.clip(cv2.GaussianBlur(_rb, (0, 0), 1.0 * S) * 1.4, 0, 1) * 0.7\n'
    '        add(_fl, c * (1 - heat[..., None] * 0.3) + (0.55 * c + 0.45 * 255) * heat[..., None] * 0.3)')
# gray outlines on every piece, drawn last so the shapes always read
rep("    out = np.concatenate(", "    _k1 = np.ones((int(0.45 * S) * 2 + 1,) * 2, np.uint8)\n    for part in P_ORDER:\n        m = MS[part]; over(np.clip(m - cv2.erode(m, _k1), 0, 1) * 0.9, (112, 120, 136))\n    out = np.concatenate(")
rep('dy = (3.2 + 3.0 * n1) * S', 'dy = (2.4 + 2.25 * n1) * S')   # flames 25% shorter (user 20:22)
rep('(0, 0), 2.2 * S) * 0.8', '(0, 0), 1.8 * S) * 0.75')
exec(src, glow.d4.__dict__); render = glow.d4.render
