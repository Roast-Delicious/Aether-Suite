# The painted zone shields (2 of zone_real.py) with their banners in the wind (user Dec 28 16:31: "can the banners sway in the
# wind :)"). In game: a flipbook for the banner alone, between the still axes and the still shield.
# usage: zone_wind.py <clip frame with a map> <out dir>
import os, sys; os.environ['ZR_S'] = '4'
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
from zone_real import *
import subprocess
from PIL import Image, ImageDraw, ImageFont
NF, FPS = 60, 15
def over(b, t): k = t[..., 3:]; return b * (1 - k) + t
def pre(p):
    r = np.clip(p.rgb, 0, None); r = np.where(r > .8, .8 + .2 * np.tanh((r - .8) / .2), r) ** .92; o = np.dstack([np.clip(r, 0, 1), np.clip(p.a, 0, 1)]); o[..., :3] *= o[..., 3:]; return o.astype(np.float32)
def sway(im, t):                                            # the cloth swings from its top, the tip last; gusts come and go (user Dec 28 19:58: "more wind", half again as wide)
    q = np.clip((YY - 84) / 78, 0, 1); g = .72 + .28 * math.sin(2 * math.pi * t); a = 4 * math.pi * t
    dx = g * 9.0 * q ** 1.5 * np.sin(a - q * 1.9) + 3.6 * q ** 1.3 * math.sin(2 * math.pi * t + .8); dy = -2.4 * q * np.abs(np.sin(a - q * 1.9)) * g
    return cv2.remap(im, ((XX - dx) * S).astype(np.float32), ((YY - dy) * S).astype(np.float32), cv2.INTER_LINEAR)
still = {}
for hd in (0, 1):
    a = Pic(); axe(a, False, hd); axe(a, True, hd); s = Pic(); shield(s, hd, True); m = s.a
    sh = blur(cv2.warpAffine(m, np.float32([[1, 0, 1.6 * S], [0, 1, 2.8 * S]]), (N, M)), 2.4) * .85; still[hd] = (pre(a), pre(s), (1 - sh)[..., None])
def banner(hd, lv, f):
    p = Pic(); flag(p, LEVEL[lv], hd, False, f / NF); return sway(pre(p), f / NF)
def whole(hd, b):
    a, s, sh = still[hd]; k = b[..., 3]; thrown = blur(cv2.warpAffine(k, np.float32([[1, 0, 1.2 * S], [0, 1, 2 * S]]), (N, M)), 1.6)[..., None] * .6
    x = a.copy(); x[..., :3] *= 1 - thrown; x = over(x, b); x[..., :3] *= sh; return over(x, s)
F = os.path.dirname(os.path.realpath(__file__)) + '/../AetherHub/Media/Fonts/FiraSans-'
def put(bg, im, x, y, k, mark, c):
    i = cv2.resize(im, (round(W * k), round(H * k)), interpolation=cv2.INTER_AREA); h, w = i.shape[:2]
    g = cv2.GaussianBlur(cv2.dilate(np.pad(i[..., 3], 6), np.ones((3, 3))), (0, 0), max(.8, k * 1.4)) * .55; bg[y - 6:y + h + 6, x - 6:x + w + 6] *= (1 - g)[..., None]
    r = bg[y:y + h, x:x + w]; r[:] = over(np.dstack([r, r[..., :1]]), i)[..., :3]
    if mark:
        z = max(9, round(50 * k)); t = Image.new('RGBA', (w, h)); ImageDraw.Draw(t).text((74 * k, 62 * k), mark, c, ImageFont.truetype(F + 'Bold.ttf', z), anchor='mm', stroke_width=max(1, round(3 * k)), stroke_fill=(12, 10, 8))
        t = np.asarray(t).astype(np.float32) / 255; r[:] = r * (1 - t[..., 3:]) + t[..., :3] * t[..., 3:]
if __name__ == '__main__':
    GOLD, GREEN = (255, 176, 0), (40, 215, 85); lvs = list(LEVEL); U = 25.1 / 73 * 1.2                     # 20% bigger than today (user 16:32)
    fr = {(hd, lv): [whole(hd, banner(hd, lv, f)) for f in range(NF)] for hd in (0, 1) for lv in lvs}
    par = np.asarray(Image.open(sys.argv[1]).convert('RGB').crop((330, 420, 480, 500)).resize((1000, 533), Image.BICUBIC)).astype(np.float32) / 255
    base = np.vstack([np.full((440, 1000, 3), .0, np.float32) + np.float32((.30, .255, .175)), par[:150]]); p = None
    for f in range(NF):
        bg = base.copy()
        for i, (hd, lv, mk) in enumerate(((0, 'green', ('!', GOLD)), (1, 'red', ('?', GREEN)))): put(bg, fr[hd, lv][(f + i * 17) % NF], 70 + i * 490, 18, 2.4, *mk)
        for i in range(8): hd, lv = i // 4, lvs[i % 4]; put(bg, fr[hd, lv][(f + i * 23) % NF], 25 + i * 122, 470, U, *(('!', GOLD), ('?', GREEN), (None, None), ('?', GOLD))[i % 4])
        b = (np.clip(bg, 0, 1) * 255 + .5).astype(np.uint8)
        if p is None: p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (b.shape[1], b.shape[0]), '-r', str(FPS), '-i', '-', '-vf', 'split[a][b];[a]palettegen=stats_mode=full[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle', sys.argv[2] + '/zone_shields_wind.gif'], stdin=subprocess.PIPE)
        p.stdin.write(b.tobytes())
        if f in (0, 8, 16, 24): Image.fromarray(b).save(sys.argv[2] + '/zw_%02d.png' % f)
    p.stdin.close(); p.wait()
