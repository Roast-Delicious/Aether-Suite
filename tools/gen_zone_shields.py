# The continent map's zone shields (user Dec 28 16:35 "love it! go ahead"): 2, painted, of mock/zone_real.py, 20% bigger than
# the flat ones, their banners in the wind (mock/zone_wind.py). Everything is a height map lit from the top left. Ours, no
# game emblems. Drawn back to front by AetherCoords, for the Alliance (a) and the Horde (h):
#   zm_axes_<a|h>.tga   128, the axes, and a soft dark edge round the whole marker
#   zm_cloth_<a|h>.tga  512, the banner: 60 frames of 54 x 70, 9 to a row, 15 a second; gray, tinted with the level color
#   zm_trim_a.tga       512, the same frames: its gold edge and tassels
#   zm_face_<a|h>.tga   128, the shield, with the shadow it throws
#   zm_shield_<a|h>_<gray|green|gold|red|city>.tga  128, all of it at rest, for the Legend
# 0.7 px to a unit of the art, about 1.7 times its size on the user's screen: clean without mipmaps. AetherCoords' ZM table
# has the same numbers. Run from tools/: python3 gen_zone_shields.py [preview.png]  (needs cairocffi; about 2 minutes)
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'mock'))
import zone_wind as Z
from zone_wind import *
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'AetherHub', 'Media')
K, PAD = .7, 6                                              # px a unit; units of room round the 148 x 168 art
AW, AH = 112, 126                                           # (148 + 12) * .7, (168 + 12) * .7
CX, CY, CW, CH, COLS = 36, 74, 54, 70, 9                    # a frame's corner in the art (units) and its size (px)
TINT = dict(green=(38, 168, 62), gold=(236, 166, 14), red=(196, 30, 30), gray=(140, 142, 150))
CITY = ((44, 74, 170), (112, 92, 76))
def crop(im, x, y, w, h):                                   # premultiplied, from the art's (x, y), w x h px
    b = 20; big = cv2.copyMakeBorder(im, b * S, b * S, b * S, b * S, cv2.BORDER_CONSTANT); M_ = np.float32([[K / S, 0, -(x + b) * K], [0, K / S, -(y + b) * K]])
    f = 1 / (K / S); big = cv2.GaussianBlur(big, (0, 0), f * .36); return cv2.warpAffine(big, M_, (w, h), flags=cv2.INTER_LINEAR)
def straight(p):
    a = p[..., 3:]; r = np.where(a > 1e-3, p[..., :3] / np.maximum(a, 1e-3), 0); return (np.clip(np.dstack([r, a]), 0, 1) * 255 + .5).astype(np.uint8)
def save(name, im, size):
    t = np.zeros((size, size, 4), np.uint8); t[:im.shape[0], :im.shape[1]] = im; Image.fromarray(t).save(os.path.join(OUT, name + '.tga'), format='TGA', compression='tga_rle'); print('ok', name)
def black(a): return np.dstack([a * 0, a * 0, a * 0, a]).astype(np.float32)
def edge(a): return np.clip(blur(cv2.dilate(a, np.ones((2 * S + 1,) * 2)), 1.5) * .62, 0, 1)
def cloth(hd, f, layer, tint=(200, 200, 200)): p = Pic(); flag(p, tint, hd, False, f / NF, layer); return sway(pre(p), f / NF)
def main(shot=None):
    lum, rest = {}, {}
    for hd in (0, 1):
        s = 'ah'[hd]; a, f, sh = still[hd]
        ax = over(black(edge(np.maximum(a[..., 3], f[..., 3]))), a); fc = over(black(1 - sh[..., 0]), f)
        axp, fcp = crop(ax, -PAD, -PAD, AW, AH), crop(fc, -PAD, -PAD, AW, AH); save('zm_axes_' + s, straight(axp), 128); save('zm_face_' + s, straight(fcp), 128)
        raw = [cloth(hd, i, 'cloth') for i in range(NF)]; solid = raw[0][..., 3] > .9; top = np.percentile(raw[0][..., 1][solid], 99.3)
        sheet = np.zeros((512, 512, 4), np.uint8)
        def cell(im, i, sh_): r, c = divmod(i, COLS); sh_[r * CH:(r + 1) * CH, c * CW:(c + 1) * CW] = straight(im)
        cl = []
        for i, im in enumerate(raw):
            g = np.clip(im[..., 1:2] / top, 0, 1); g = np.minimum(g, im[..., 3:]); g = np.dstack([g, g, g, im[..., 3]]); g = over(black(edge(g[..., 3])), g); g = crop(g, CX, CY, CW, CH); cl.append(g); cell(g, i, sheet)
        save('zm_cloth_' + s, sheet, 512); tr = None
        if not hd:
            sheet = np.zeros((512, 512, 4), np.uint8); tr = [crop(cloth(hd, i, 'trim'), CX, CY, CW, CH) for i in range(NF)]
            for i, im in enumerate(tr): cell(im, i, sheet)
            save('zm_trim_' + s, sheet, 512)
        for lv, t in list(TINT.items()) + [('city', CITY[hd])]:     # the tint that gives the mockup's color
            want = cloth(hd, 0, 'cloth', t); w = solid & (raw[0][..., 1] / top < .97); x = raw[0][..., 1][w] / top
            c = [float((x * want[..., j][w]).sum() / (x * x).sum()) for j in range(3)]; print("%s %-5s { %.2f, %.2f, %.2f }" % (s, lv, *c))
            st = axp.copy(); y, x_ = round((CY + PAD) * K), round((CX + PAD) * K)
            for l in (cl[0] * np.float32([*c, 1]), tr[0] if tr else None):
                if l is not None: h = min(CH, AH - y); r = st[y:y + h, x_:x_ + CW]; r[:] = over(r, l[:h])
            st = over(st, fcp); rest[s, lv] = st; save('zm_shield_%s_%s' % (s, lv), straight(st), 128)
    if shot:
        o = np.zeros((2 * 260, 5 * 230, 3), np.float32) + np.float32((.62, .53, .33))
        for i, v in enumerate(rest.values()): q = cv2.resize(v, (224, 252), interpolation=cv2.INTER_CUBIC); r = o[(i // 5) * 260:(i // 5) * 260 + 252, (i % 5) * 230:(i % 5) * 230 + 224]; r[:] = r * (1 - q[..., 3:]) + q[..., :3]
        Image.fromarray((np.clip(o, 0, 1) * 255).astype(np.uint8)).save(shot)
if __name__ == '__main__': main(*sys.argv[1:2])
