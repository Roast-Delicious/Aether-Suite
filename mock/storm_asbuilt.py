# The storm and the clouds as the addon draws them: the real Lua runs under
# the test mocks, and this draws its textures (file, coords, color, alpha,
# blend) over the user's clip. python3 storm_asbuilt.py <frames dir a*.png> <base.png dead> <out dir>
import sys, os, glob, cv2, numpy as np
FR, BASE, OUT = [os.path.abspath(p) for p in sys.argv[1:4]]; os.makedirs(OUT, exist_ok=True); ROOT = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
os.chdir(ROOT + '/tools'); src = open('frames_portrait_test.py').read(); exec(src[:src.index("ok = True")])
MED = ROOT + '/AetherHub/Media/'; PX = 57 * 4; cache = {}
def tga(name):
    if name not in cache:
        b = open(MED + name + '.tga', 'rb').read(); w, h = [int(q) for q in np.frombuffer(b[12:16], '<u2')]; cache[name] = np.frombuffer(b[18:18 + w * h * 4], np.uint8).reshape(h, w, 4)[::-1].astype(np.float32) / 255
    return cache[name]
y, x = np.mgrid[:PX, :PX]; u, v = (x + .5) / PX, (y + .5) / PX; circle = np.clip((1 - np.hypot(u * 2 - 1, v * 2 - 1)) * PX / 2, 0, 1)
def sample(im, tc, rep):
    l, r, t, b = tc; h, w = im.shape[:2]; U, V = l + (r - l) * u, t + (b - t) * v
    if rep: U = U % 1; im = np.hstack([im, im[:, :1]])
    return cv2.remap(im, (U * w - .5).astype(np.float32), (V * h - .5).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE if rep else cv2.BORDER_CONSTANT)
def draw(dst, t):
    name = t.tex.split('\\')[-1]; al = t.alpha; vc = list(t.vc.values()) if t.vc else [1, 1, 1, 1]
    if name == 'TempPortraitAlphaMask': px = np.dstack([np.ones((PX, PX, 3), np.float32), circle])
    else: px = sample(tga(name), list(t.tc.values())[:4] if t.tc else (0, 1, 0, 1), name == 'storm_cloud')
    a = px[..., 3:] * al; c = px[..., :3] * np.array(vc[:3][::-1])
    if name == 'storm_cloud': a = a * sample(tga('storm_mask'), (0, 1, 0, 1), False)[..., 3:]
    if name in ('storm_glow', 'storm_corona_1', 'storm_corona_2'): return np.clip(dst + c * a, 0, 1)
    return dst * (1 - a) + c * a
def face(f, model=None, cover=None):
    im = np.zeros((PX, PX, 3), np.float32)
    for t in [f.portraitDisc] + list(f.clouds.values()): im = draw(im, t)
    if model is not None: im = im * (1 - cover) + model * cover
    if f.storm is not None and f.storm.shown:
        s = f.storm
        for t in [s.light, s.bolt] + list(s.corona.values()) + [s.halo, s.wings, s.flash]: im = draw(im, t)
    return im
if __name__ == '__main__':
    os.chdir(ROOT + '/mock'); sys.argv = ['x', FR, OUT]; pc = open('portrait_clouds.py').read(); exec(pc.split("FL = [")[0], globals())
    pet = L.eval('AetherFramesPet'); me = L.eval('AetherFramesPlayer'); tg = L.eval('AetherFramesTarget')
    L.execute('''DEAD = false; UnitIsDeadOrGhost = function(u) return u == "pet" and DEAD end; UnitClassification = function() return "elite" end
    AetherFramesPet.shown = true; AetherFramesPlayer.shown = true; UNITS.target.lvl = UNITS.player.lvl + 3; UnitIsPlayer = function(u) return u == "player" end; UnitCanAttack = function() return true end; UnitIsUnit = function(a, b) return a == b end
    EV.scripts.OnEvent(EV, "PLAYER_TARGET_CHANGED"); EV.scripts.OnEvent(EV, "UNIT_PET", "player")''')
    dead = cv2.imread(BASE).astype(np.float32)
    def fit(cut, f, i):
        p, a, m = cut.get(i); n = 2 * cut.h; k = PX; back = face(f); r = int(round(cut.r)); b = np.zeros((n, n, 3), np.float32); s = 2 * r
        o = cut.h - r; b[o:o + s, o:o + s] = cv2.resize(back, (s, s), interpolation=cv2.INTER_AREA) * 255; q = np.clip(1 - (1 - a) * m, 0, 1); return p * q + b * (1 - q)
    for i in range(300):
        if i == 45: L.execute('DEAD = true')
        L.execute('NOWT = NOWT + 1/30; EV.scripts.OnUpdate(EV, 1/30)'); S_ = np.full((560, 1200, 3), (24, 20, 16), np.uint8)
        now = A[i % len(A)].copy()
        for cut, f in ((ME, me), (CROC, tg)): now[cut.y0:cut.y0 + 2 * cut.h, cut.x0:cut.x0 + 2 * cut.h] = fit(cut, f, i)
        q = fit(JO, pet, i) if pet.model.alpha > 0 else None; big = face(pet) * 255
        s = 54; o = np.clip(27 - np.hypot(*(np.mgrid[:s, :s] - 26.5)) + .5, 0, 1)[..., None]
        if q is None: reg = now[180:234, 92:146]; now[180:234, 92:146] = reg * (1 - o) + cv2.resize(big, (s, s), interpolation=cv2.INTER_AREA) * o
        else: now[JO.y0:JO.y0 + 2 * JO.h, JO.x0:JO.x0 + 2 * JO.h] = q
        now[198:216, 142:159] = A[i % len(A)][198:216, 142:159]
        text(S_, "As built, actual size", 20, 34); put(S_, now, 20, 48); text(S_, "Johnson's circle, zoomed", 800, 34)
        z = now[176:240, 86:150]; z = cv2.resize(z, (340, 340), interpolation=cv2.INTER_CUBIC) if q is not None else cv2.resize(big, (340, 340), interpolation=cv2.INTER_CUBIC); put(S_, z, 800, 48)
        cv2.imwrite('%s/f%04d.jpg' % (OUT, i), S_[:410], [cv2.IMWRITE_JPEG_QUALITY, 95])
