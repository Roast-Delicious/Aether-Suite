"""Health as blood in a glass tube (user 18:47: a Vecteezy stock clip of a
test tube of blood, filmed at 1000 fps). The clip is Pro-licensed and
watermarked, so nothing is cut from it: the look is drawn from scratch after
it. Deep crimson liquid, a glossy highlight along the glass, fine specks that
glint, a darker underside; the approved slosh and hit motion (round 3)."""
import numpy as np, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, '/home/claude/aether-suite/mock')
import frames_crisp as FC, frames_liquid as FL, frames_slosh2 as S2, frames_tank_health as TH
K, FPS, NFR, BOX = FL.K, FL.FPS, FL.NFR, FL.BOX
import frames_mana as FM
# round 2 (user 18:59: "you're just giving me a solid red bar"). Studied up
# close, the clip is: translucent ruby liquid, marbled with bright red flow
# lines swirling through darker crimson; bubbles and specks glittering all
# through it; a rounded glass end with a glowing rim; a bright streak along
# the glass. Drawn from those, nothing cut from the clip.
N1 = FM._pnoise(128, 512, 26, 9, 21); N2 = FM._pnoise(128, 512, 60, 16, 22); N3 = FM._pnoise(128, 512, 12, 5, 23)
# round 3 (user 19:05, their own Gemini tube GIF, mock/ref/blood_tube.gif):
# smooth, glossy, very deep red, defined by its edges. Its liquid's light top
# to bottom is sampled from frame 0, column 300, rows 186-268; its glass
# streak from rows 136-160.
_T = Image.open('/home/claude/aether-suite/mock/ref/blood_tube.gif'); _T.seek(0)
_TA = np.array(_T.convert('RGB')).astype(np.float32)
TUBE_LIQ = _TA[186:269, 280:320].mean(1)           # 83 rows of the liquid's light
TUBE_GLASS = _TA[136:161, 280:320].mean(1)         # 25 rows of the glass streak
# round 4 (user 19:18: "the mana texture is a lot more readable than the
# health. The texture is still not right"). Like the mana, the health now
# uses moving footage as its texture:
#  'tubefoot' the liquid inside the user's tube, frames 8-29, leveled
#             (rotated 4.3 deg) and cut to the band where it sits (x 200-620,
#             y 205-272), played at half speed, looped by a cross-fade
#  'redclip'  the mana's energy clip recolored glossy blood red
# smoothed (user 20:09): the GIF's 10 fps at half speed was 5 real frames a
# second, cross-faded. Now its dithering is cleaned (hqdn3d) and it is
# motion-interpolated to 60 fps (ref/blood_tube_60.mp4), one frame per bar
# frame at half speed, with a half-second seam.
_raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', '/home/claude/aether-suite/mock/ref/blood_tube_60.mp4', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
_SM = np.frombuffer(_raw, np.uint8).reshape(-1, 360, 640, 3)
_frames = []
for _k in range(48, len(_SM)):
    _im = Image.fromarray(_SM[_k]).rotate(-4.3, resample=Image.BICUBIC, center=(320, 180))
    _frames.append(np.array(_im.crop((200, 205, 620, 272))).astype(np.float32))
_F = 15
TUBEFOOT = [(_frames[i] * (i / _F) + _frames[len(_frames) - _F + i] * (1 - i / _F)) if i < _F else _frames[i] for i in range(len(_frames) - _F)]
PAL = {'redclip': ((18, 0, 2), (150, 10, 16), (255, 150, 140)),
       'greenclip': ((0, 14, 4), (14, 128, 30), (150, 255, 150))}     # Blizzard's health green (user 20:28)
def red_clip(img, kind='redclip'):
    L = np.clip(img.max(-1) / 255.0 * 1.2, 0, 1)
    lo, mid, hi = (np.array(c, np.float32) for c in PAL[kind])
    return np.where((L < 0.6)[..., None], lo + (mid - lo) * (L / 0.6)[..., None], mid + (hi - mid) * ((L - 0.6) / 0.4)[..., None])
_TEXCACHE = {}
def texture(kind, t, w, h):
    if kind == 'tubefoot':
        pos = t * 30; i0 = int(pos) % len(TUBEFOOT); fr = pos - int(pos)
        key = (kind, i0, round(fr, 2), w, h)
        if key not in _TEXCACHE:
            src = TUBEFOOT[i0] * (1 - fr) + TUBEFOOT[(i0 + 1) % len(TUBEFOOT)] * fr
            pass                        # the left side only, no mirror (user 20:14: it reads as depleting)
            _TEXCACHE.clear(); _TEXCACHE[key] = np.array(Image.fromarray(np.clip(src, 0, 255).astype(np.uint8)).resize((w * K, h * K), Image.LANCZOS)).astype(np.float32)
        return _TEXCACHE[key]
    fi = int(t * FM.FPS) % FM.NL
    key = (kind, fi, w, h)
    if key not in _TEXCACHE:
        band = min(FM.CH, int(round(FM.CW * h / w))); y0 = (FM.CH - band) // 2
        crop = FM.LOOP[fi][y0:y0 + band]
        img = np.array(Image.fromarray(crop.astype(np.uint8)).resize((w * K, h * K), Image.LANCZOS)).astype(np.float32)
        _TEXCACHE.clear(); _TEXCACHE[key] = red_clip(img, kind)
    return _TEXCACHE[key]
LOOKS = {'greenclip': ((2, 20, 6), (20, 110, 30), (110, 235, 110)), 'tubefoot': ((30, 3, 2), (120, 26, 20), (235, 70, 60)), 'redclip': ((30, 3, 2), (120, 26, 20), (235, 70, 60)), 'tube': ((30, 3, 2), (120, 26, 20), (235, 70, 60)),
'deep':  ((40, 0, 4), (120, 6, 14), (235, 60, 70)),
         'bright': ((70, 2, 8), (190, 14, 26), (255, 110, 115))}

SPRAY = {'greenclip': np.array([120, 255, 110], np.float32)}
def bar_patch(w, h, rev, wall, s, live, t, kind, seed, look):
    W, H = w * K, h * K
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    x = (xx + .5) / K; y = (yy + .5) / K
    if rev: x = w - x
    X = max(wall * w, 0.01); u = np.clip(x / X, 0, 1)
    rest = h * (1 - S2.FILL)
    tilt = np.clip(s, -1.2, 1.2) * h * 0.38 * (u - 0.5)
    rz, foam = S2.surge_profile(u, t, live)
    menis = 0.5 * (np.exp(-np.clip(x, 0, 50) / 0.9) + np.exp(-np.clip(X - x, 0, 50) / 0.9))
    surf = np.clip(rest + tilt - rz * h - menis, 0.3, h - 1.0)
    lo, mid, hi = (np.array(c, np.float32) for c in LOOKS[look])
    d = y - surf
    if look in ('tubefoot', 'redclip', 'greenclip'):
        tex = texture(look, t, w, h)
        if rev: tex = tex[:, ::-1]
        col = tex.copy()
        col = col + (np.exp(-(d / 0.55) ** 2))[..., None] * (hi - col) * 0.6          # the surface line
    elif look == 'tube':
        v = np.clip(d / np.maximum(h - surf, 0.5), 0, 1)
        prof = TUBE_LIQ[np.clip((v * (len(TUBE_LIQ) - 1)).astype(int), 0, len(TUBE_LIQ) - 1)]
        col = np.clip(prof * 1.7, 0, 255)                                   # lifted: the bar is small and the track dark
        col = col + (np.exp(-(d / 0.55) ** 2))[..., None] * (hi - col) * 0.8          # a bright surface line
        col = col + (np.exp(-((y - (h - 1.1)) / 0.55) ** 2))[..., None] * (np.array([200, 40, 30], np.float32) - col) * 0.9   # the bright bottom rim
        refl = 0.5 + 0.5 * np.sin(x * 0.09 - t * 0.6 + s * 2)                          # slow, soft reflections gliding
        col = col + (refl * np.exp(-((v - 0.35) / 0.12) ** 2) * 28)[..., None] * np.array([1.0, 0.35, 0.3], np.float32)
    else:
        pass
        # the liquid flows: everything inside drifts along the tube and rocks with the slosh
        fx = x * 1.4 - t * 2.5 + s * 8.0; fy = y * 5.0          # flow slowed by half (user 19:04)
        warp = FM._wrap(N1, fx, fy) * 1.2 + FM._wrap(N2, fx * 0.7 + 90, fy * 0.8 + t * 1.5) * 0.6
        # marbling: thin bright flow lines curling through the body
        m = np.sin((y / h * 1.7 + warp * 0.45) * np.pi * 2)
        lines = np.clip(1 - np.abs(m) / 0.28, 0, 1) ** 1.2
        blot = np.clip(0.5 + 0.38 * FM._wrap(N2, fx * 0.35 + 50, fy * 0.5), 0, 1)       # darker and lighter clouds
        col = lo + (mid - lo) * blot[..., None]
        col = col + (hi - col) * (lines * 0.75)[..., None]
        col = col * (0.75 + 0.35 * np.exp(-((y - (surf + (h - surf) * 0.45)) / (h * 0.35)) ** 2))[..., None]   # lit through the middle
        col = col + (np.exp(-(d / 0.5) ** 2))[..., None] * (hi - col) * 0.8                    # the surface line
        # glitter: many small bubbles and specks, twinkling, carried by the flow
        r = np.random.default_rng(seed)
        n = 55; px = r.uniform(0, 1, n); py = r.uniform(0.05, 1.0, n); ph = r.uniform(0, 2 * np.pi, n); sz = r.uniform(0.5, 0.9, n)
        span = max(X, 1.0); top = float(np.median(surf))
        for k in range(n):
            sx = (px[k] * 260 - t * 11.0 / 7 * (0.7 + 0.6 * (k % 3)) + s * 4) % 260
            if sx > span: continue
            sy = top + py[k] * (h - top)
            tw = np.clip(0.4 + 0.8 * np.sin(t * 3 + ph[k]), 0, 1)
            g = np.clip(1 - np.hypot(x - sx, y - sy) / sz[k], 0, 1)[..., None] * tw
            col = col + g * (np.array([255, 190, 190], np.float32) - col) * 0.85
    fw = (np.clip(foam, 0, 1) * np.clip(1 - d / 2.2, 0, 1))[..., None]
    col = col * (1 - fw * 0.6) + hi * fw * 0.6                                           # froth stays red, lighter
    liq = np.clip(d * K * 0.5, 0, 1)[..., None]
    empty = np.array([22, 14, 16], np.float32) + (np.exp(-((y - rest * 0.45) / 1.0) ** 2) * 18)[..., None]
    out = empty * (1 - liq) + col * liq
    inside = (x < X - 1.0)[..., None]
    out = np.where(inside, out, np.array([8, 8, 14], np.float32))
    # glass: a glossy streak along the top, a soft one along the bottom, the thick wall at the value
    gk = 0.9 if look in ('tube', 'tubefoot', 'redclip', 'greenclip') else 0.55                                                   # the tube's glass streak is bright white
    gl = (np.exp(-((y - 1.5) / (0.75 if look in ('tube', 'tubefoot', 'redclip', 'greenclip') else 0.55)) ** 2) * gk + np.exp(-((y - (h - 1.2)) / 0.5) ** 2) * (0.1 if look in ('tube', 'tubefoot', 'redclip', 'greenclip') else 0.25))[..., None] * inside
    out = out * (1 - gl) + np.array([255, 235, 235], np.float32) * gl
    # the tube's rounded end at the value: a curved rim that glows red where the liquid lights it
    cyv = (y - h / 2) / (h / 2)
    endx = X - 0.6 - 2.2 * (1 - np.sqrt(np.clip(1 - cyv ** 2, 0, 1)))
    rim = np.clip(1 - np.abs(x - endx) / 0.6, 0, 1)[..., None]
    glowc = np.where((y > surf)[..., None], hi, np.array([230, 220, 225], np.float32))
    out = out * (1 - rim * 0.85) + glowc * rim * 0.85
    out = np.where((x > endx + 0.4)[..., None], np.array([8, 8, 14], np.float32), out)
    for qx, qy, pr, al in S2.drops(t, live, X, h, seed):           # spray off the value end, over the emptied track
        dd = np.hypot(x - qx, y - qy); a_ = (np.clip(1.25 - dd / pr, 0, 1) * al)[..., None]; out = out * (1 - a_) + SPRAY.get(look, np.array([255, 90, 75], np.float32)) * a_
    return np.array(Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).resize((w, h), Image.LANCZOS))

if __name__ == '__main__':
    TH.render([('Smooth glossy, from your tube', 'tube'), ('Marbled crimson (slowed)', 'bright')], '/home/claude/blood/blood4', bar_patch)
