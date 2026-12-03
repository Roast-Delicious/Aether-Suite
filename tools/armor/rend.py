import numpy as np, cv2
from gl import *
def raster(ms, view, H=900, skip=(), pad=20, colorfn=None):
    # view: 'z+' looks along -z (camera at +z), etc. returns image + label map
    allP = np.concatenate([m['P'][np.unique(m['I'])] for m in ms if not any(k in (m['node'] or '') for k in skip)])
    def proj(P):
        if view == 'z+': return np.c_[P[:, 0], -P[:, 1]], P[:, 2]
        if view == 'z-': return np.c_[-P[:, 0], -P[:, 1]], -P[:, 2]
        if view == 'x+': return np.c_[-P[:, 2], -P[:, 1]], P[:, 0]
        if view == 'x-': return np.c_[P[:, 2], -P[:, 1]], -P[:, 0]
    xy, _ = proj(allP); lo = xy.min(0); hi = xy.max(0); sc = (H - 2 * pad) / (hi[1] - lo[1])
    W = int((hi[0] - lo[0]) * sc + 2 * pad)
    img = np.zeros((H, W, 3), np.uint8); zb = np.full((H, W), -1e9)
    lab = np.zeros((H, W), np.int32)
    for mi, m in enumerate(ms):
        if any(k in (m['node'] or '') for k in skip): continue
        xy, d = proj(m['P']); px = ((xy - lo) * sc + pad)
        for t in m['I']:
            pts = px[t]; dz = d[t].mean()
            x0, y0 = np.floor(pts.min(0)).astype(int); x1, y1 = np.ceil(pts.max(0)).astype(int)
            x0 = max(x0, 0); y0 = max(y0, 0); x1 = min(x1, W - 1); y1 = min(y1, H - 1)
            if x1 < x0 or y1 < y0: continue
            sub = np.zeros((y1 - y0 + 1, x1 - x0 + 1), np.uint8)
            cv2.fillPoly(sub, [np.round((pts - [x0, y0]) * 4).astype(np.int32)], 1, shift=2)
            mk = (sub > 0) & (dz > zb[y0:y1 + 1, x0:x1 + 1])
            if not mk.any(): continue
            zb[y0:y1 + 1, x0:x1 + 1][mk] = dz
            col = colorfn(m, t) if colorfn else (200, 200, 200)
            img[y0:y1 + 1, x0:x1 + 1][mk] = col
            lab[y0:y1 + 1, x0:x1 + 1][mk] = mi + 1
    return img, lab
