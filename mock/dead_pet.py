# Dead pet's portrait, on the user's own frames (Dec 24 clips). In: base
# (dead, 0 health), lie (Death pose, shift -20 30), up (Walk), empty (Death, out of view).
# The lying bird is raised UP px (about 8 shift units: -20 38). Out: a sheet.
import sys, cv2, numpy as np
base, lie, up, empty = [cv2.imread(p) for p in sys.argv[1:5]]
UP = 11
C, R = (53, 57), 27
yy, xx = np.mgrid[:100, :330]
m = ((xx-C[0])**2+(yy-C[1])**2 <= R*R) & ((xx-84.5)**2+(yy-57)**2 > 81) & ~((yy > 80) & (abs(xx-53) < 11))
bird = m & (np.abs(lie.astype(int)-empty).sum(2) > 45)
hi = empty.copy(); ys, xs = np.nonzero(bird); hi[ys-UP, xs] = lie[ys, xs]; lie = hi
def put(src, gray, dy=0):
    o = base.copy(); s = np.roll(src, dy, 0)
    if gray:
        g = cv2.cvtColor(cv2.cvtColor(s, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR); s = cv2.convertScaleAbs(g, alpha=0.72)
    o[m] = s[m]; return o
rows = [("Today: keeps flapping", put(up, False)), ("A  Lying down, higher", put(lie, False)),
        ("B  Lying down, higher, gray", put(lie, True)), ("C  Holds still, gray", put(up, True))]
W, H = 1200, 270
sheet = np.full((H*4, W, 3), (24, 20, 16), np.uint8)
for i, (t, im) in enumerate(rows):
    y = i*H
    cv2.putText(sheet, t, (24, y+36), cv2.FONT_HERSHEY_SIMPLEX, .85, (240, 240, 240), 2, cv2.LINE_AA)
    sheet[y+100:y+200, 24:354] = im
    z = cv2.resize(im[8:98, 8:240], None, fx=2.6, fy=2.6, interpolation=cv2.INTER_CUBIC)
    sheet[y+22:y+22+z.shape[0], 540:540+z.shape[1]] = z
    cv2.putText(sheet, "actual size", (24, y+226), cv2.FONT_HERSHEY_SIMPLEX, .5, (170, 170, 170), 1, cv2.LINE_AA)
cv2.imwrite(sys.argv[5], sheet)
