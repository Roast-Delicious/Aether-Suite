# Capitals told apart by their mist and by how the thing in it watches you
# (user, Dec 25 05:22: the body "melts in with the mist, which I love ... the
# only reason we know something's alive in there is that it suddenly blinks";
# "I definitely do not want the user to be able to say, oh, cat gateway").
# The current gate, its soft ember eyes, no outlines. Every loop is 8.4 s.
# python3 city_mist.py <map.png> <out dir>
import os, sys, subprocess
A = sys.argv[:]; HERE0 = os.path.dirname(os.path.realpath(__file__))
exec(open(HERE0 + '/city_gates_dark.py').read().split("if __name__ == '__main__' or True")[0]); DEST = A[2]
def bl(t, *at, w=.07):                                  # open, but for blinks at these seconds
    o = 1.
    for q in at: d = (t - q + T / 2) % T - T / 2; o *= 1 - math.exp(-(d / w) ** 2)
    return o
def show(t, a, b, f=.35): return sm(min((t - a) / f, (b - t) / f)) if a < t < b else 0.      # there from a to b only
# (across, up/down: -1..1 in the arch, size, how open: one number, or one for each eye)
def undercity(t): return [(-.30, .30, .85, (bl(t, 2.6, 6.5), bl(t, 2.95, 6.5)))]
def thunder(t): return [(.04, -.22, 1.45, bl(t, 3.3, 7.5, w=.20))]
def orgrimmar(t): return [(-.42, .12, .62, bl(t, 1.6, 5.8)), (.36, -.16, .78, bl(t, 3.1, 7.4)), (.16, .42, .54, bl(t, 2.4, 2.75, 6.7))]
def stormwind(t): return [(-.34, -.06, .85, show(t, .2, 3.9, .12) * bl(t, 2.2)), (.34, .24, .85, show(t, 4.7, 8.2, .12) * bl(t, 6.4))]
def ironforge(t): return [(-.54, .36, .46, bl(t, 1.2, 6.0)), (-.17, .24, .46, bl(t, 1.5, 6.9)), (.20, .37, .46, bl(t, 1.8, 4.4)), (.55, .25, .46, bl(t, 2.1, 7.6))]
def darnassus(t): return [(0, .16, .95, (bl(t, 3.0, 7.0), bl(t, 3.0, 7.0), bl(t, 3.45, 5.2)))]        # and a third, above
C6 = dict(                                              # light, its two mists, eyes; the look in words
    undercity=('Undercity', 'low, and one eye blinks before the other', (.16, .80, .26), (.20, .46, .20), (.52, .82, .42), (1, .80, .25), undercity),
    thunder=('Thunder Bluff', 'high up, wide apart, a slow blink', (.72, .42, .17), (.42, .27, .15), (.80, .62, .42), (1, .66, .28), thunder),
    orgrimmar=('Orgrimmar', 'three of them, never blinking together', (.86, .12, .06), (.44, .10, .08), (.80, .36, .28), (1, .78, .34), orgrimmar),
    stormwind=('Stormwind', 'shuts its eyes, opens them somewhere else', (.60, .70, .84), (.38, .42, .50), (.84, .88, .94), (1, .70, .28), stormwind),
    ironforge=('Ironforge', 'a row of small ones, blinking down the line', (.95, .44, .07), (.44, .22, .08), (.86, .58, .30), (1, .93, .70), ironforge),
    darnassus=('Darnassus', 'three eyes, and the third has its own mind', (.50, .24, .95), (.30, .17, .50), (.72, .56, .92), (.82, .95, 1), darnassus))
def mist(t, i):
    sp, amt = ((.035, .7), (-.055, .9))[i]
    n = drift(lambda u: tap(F[i], X * .16 + u * sp + i * .4 + .04 * np.sin(Y * 5 + t * W1), Y * .30 + .5 + .03 * math.sin(t * W1 + i)), t); return np.clip((n - .34) * 2.2, 0, 1) * np.clip((Y + .85 - i * .45) * .75, 0, 1) * amt
def inside(key, t):
    _, _, L, m1, m2, e, watch = C6[key]; pu = .88 + .12 * math.sin(t * W1 * 2); lamp = np.exp(-((X / .42) ** 2 + ((Y + .12) / .50) ** 2)) * pu; k = np.array(L) * 255
    im = ramp(np.clip(lamp * .62, 0, 1), (0, tuple(k * .05 + 2)), (.3, tuple(k * .38)), (.62, tuple(k * .92))); lit = (.62 + .38 * np.clip(lamp + (Y + 1) * .4, 0, 1))[..., None]; ds = [mist(t, 0), mist(t, 1)]; cs = [np.array(c, np.float32)[::-1] * 255 for c in (m1, m2)]
    for d, c in zip(ds, cs): im = im * (1 - d[..., None]) + c * d[..., None] * lit
    E = np.array(e)[::-1] * 255
    for (x, y, z, o) in watch(t):
        o = o if isinstance(o, tuple) else (o, o); dx = x + .05 * math.sin(t * W1) * (1 if z > .6 else .5)
        spots = [(-.27, 0, o[0]), (.27, 0, o[1])] + ([(0, -.34, o[2])] if len(o) > 2 else [])
        for q, up, op in spots:
            u, v = X - dx - q * z, Y - y - up * z; sl = .22 * (1 if q > 0 else -1 if q < 0 else 0)
            g = np.exp(-((u / (.155 * z)) ** 2 + ((v - sl * (X - dx)) / max(.01, .078 * z * op * 1.05)) ** 2)) * op; h = np.exp(-((u / (.33 * z)) ** 2 + (v / (.2 * z)) ** 2)) * op
            im = im * (1 - .55 * h[..., None]) + h[..., None] * E * .24 * np.array((.6, .75, 1)) + g[..., None] * E * 1.35
    v = np.clip(ds[1] * .55, 0, .5)[..., None]; return im * (1 - v) + cs[1] * lit * v     # the near mist drifts across the eyes too
TF6 = {k: tint(FRONT, v[2]) for k, v in C6.items()}
def misty(key, t):
    ins = inside(key, t) * np.clip((yy - 6.5) / 6, .35, 1)[..., None]; a = over(np.dstack([np.clip(ins, 0, 255) * HOLE, HOLE * 255]), TF6[key])
    m, c = spill(t, np.array(C6[key][4])[::-1] * 240); a = over(a, np.dstack([np.broadcast_to(c, (R, R, 3)), np.full((R, R), 255.)]) * m)
    a[..., 3] = np.maximum(a[..., 3], SHADE * (1 - a[..., 3] / 255) + a[..., 3]); return np.clip(a, 0, 255) * np.clip(EDGE * 2, 0, 1)[..., None]
f = lambda s, w='Regular': ImageFont.truetype(os.path.join(ROOT, '../AetherHub/Media/Fonts/FiraSans-%s.ttf' % w), s)
M = cv2.imread(A[1]); GX, GY = 1391, 966; mk = np.zeros(M.shape[:2], np.uint8); cv2.rectangle(mk, (GX - 19, GY - 20), (GX + 19, GY + 18), 255, -1); land = cv2.inpaint(M, mk, 6, cv2.INPAINT_TELEA)[GY - 50:GY + 50, GX - 50:GX + 50].astype(np.float32)
CW, CH = 380, 400; im0 = Image.new('RGB', (3 * CW + 20, 2 * CH + 20), (22, 25, 31)); d0 = ImageDraw.Draw(im0)
for i, (k, z) in enumerate(C6.items()): x, y = 20 + i % 3 * CW, 16 + i // 3 * CH; d0.text((x, y + 304), z[0], font=f(24, 'Medium'), fill=(255, 255, 255)); d0.text((x, y + 336), z[1], font=f(18), fill=(200, 204, 212))
def frame(t):
    o = np.array(im0)[..., ::-1].astype(np.float32)
    for i, k in enumerate(C6):
        x, y = 20 + i % 3 * CW, 16 + i // 3 * CH; g = misty(k, t); b = np.zeros((296, 246, 3), np.float32); b[:] = (92, 168, 160); s = cv2.resize(g, (262, 262), interpolation=cv2.INTER_AREA)[:, 8:254]; b[20:282] = b[20:282] * (1 - s[..., 3:] / 255) + s[..., :3]; o[y:y + 296, x:x + 246] = b
        m = land.copy(); s = cv2.resize(g, (35, 35), interpolation=cv2.INTER_AREA); m[32:67, 32:67] = m[32:67, 32:67] * (1 - s[..., 3:] / 255) + s[..., :3]; o[y + 98:y + 198, x + 254:x + 354] = m
    return np.clip(o, 0, 255).astype(np.uint8)
n = 105; os.makedirs('/tmp/cm', exist_ok=True)
for j in range(n): cv2.imwrite('/tmp/cm/%03d.png' % j, frame(j * T / n))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '12.5', '-i', '/tmp/cm/%03d.png', '-lavfi', 'split[a][b];[a]palettegen=max_colors=256:stats_mode=full[p];[b][p]paletteuse=dither=sierra2_4a', DEST + '/city_mist.gif'], check=True)
