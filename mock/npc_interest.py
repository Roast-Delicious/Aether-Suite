# NPCs of interest stand out on the maps (user Dec 28 13:47: "make NPCs of
# interest stand out somehow, along the lines of what we do with the flight
# master, but different approach"). On his 11:29 screenshot's minimap; the
# hunter trainer's pin plays "has something new for you".
# usage: npc_interest.py <screenshot 2560x1600> <out dir>
import sys, os, math, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
F = os.path.dirname(os.path.realpath(__file__)) + '/../AetherHub/Media/Fonts/FiraSans-SemiBold.ttf'
im = np.asarray(Image.open(sys.argv[1]).convert('RGB')); X0, Y0, N = 2256, 126, 150                     # px of his screen
base = im[Y0:Y0 + N, X0:X0 + N]; PX, PY, R = 2206 + 510 / 3.78 - X0, 68 + 417 / 3.78 - Y0, 9.7
BLUE, HOT = np.float32((77, 166, 255)) / 255, np.float32((205, 235, 255)) / 255
def panel(kind, t, z):
    """one minimap piece at z times his pixels"""
    n = N * z; c = cv2.resize(base, (n, n), interpolation=cv2.INTER_CUBIC if z > 1 else cv2.INTER_AREA).astype(np.float32) / 255
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32); x, y = (xx + .5) / z - PX, (yy + .5) / z - PY; d = np.hypot(x, y); add = np.zeros_like(c)
    def glow(col, a): nonlocal add; add += np.float32(col) * a[..., None]
    if kind == 1:                                                         # a spark runs round the ring, then rests
        p = (t % 3.2) / 2.0
        if p < 1.15:
            head = p * 2 * math.pi; ang = np.arctan2(x, -y) % (2 * math.pi); back = (head - ang) % (2 * math.pi); on = np.where(back < min(head, 2.6), np.exp(-back / .9), np.exp(-((2 * math.pi - back) / .16) ** 2)) * min(1, (1.15 - p) * 7)
            glow(BLUE, on * np.exp(-((d - R) / 2.3) ** 2) * 1.0); glow(HOT, on * np.exp(-((d - R) / 1.0) ** 2) * 1.0)
            hx, hy = math.sin(head) * R, -math.cos(head) * R; glow(HOT, np.exp(-((x - hx) ** 2 + (y - hy) ** 2) / 3.2) * min(1, (1.15 - p) * 7) * 1.1)
    if kind == 2:                                                         # a soft halo, breathing
        b = .45 + .55 * (.5 - .5 * math.cos(t * 2 * math.pi / 3.2)); glow(BLUE, np.exp(-np.maximum(d - R, 0) / 3.6) * (d > R - 1) * b * .95)
    if kind == 3:                                                         # a ripple goes out from it
        for off in (0, .22):
            p = (t / 3.2 - off) % 1 * 1.7
            if p < 1: glow(BLUE, np.exp(-((d - R - 13 * p) / (.9 + .8 * p)) ** 2) * (1 - p) ** 1.3 * 1.1)
    if kind == 4:                                                         # bigger, with a second ring; nothing moves
        s = 1.4; m = np.float32([[1 / s, 0, PX * z * (1 - 1 / s)], [0, 1 / s, PY * z * (1 - 1 / s)]]); big = cv2.warpAffine(c, m, (n, n), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP); a = np.clip((R * s + .6 - d) * z, 0, 1)[..., None]; c = big * a + c * (1 - a); glow(BLUE, np.exp(-((d - R * s - 2.4) / .75) ** 2) * .95)
    if kind == 5:                                                         # today's undiscovered flight master, to compare
        a = np.exp(-((d - R) / 1.1) ** 4) * (1 if t % 1 < .5 else .25); c += (np.float32((1, .1, .1)) - c) * a[..., None]
    return (np.clip(c + add, 0, 1) * 255 + .5).astype(np.uint8)
NAMES = ['1  Spark runs round it', '2  Soft glow, breathing', '3  Ripple goes out', '4  Bigger, extra ring', 'Today: new flight master']
def frame(t):
    cols = []
    for i, name in enumerate(NAMES):
        top = Image.new('RGB', (300, 40), (10, 18, 32)); ImageDraw.Draw(top).text((10, 20), name, (255, 176, 0) if i < 4 else (170, 176, 190), ImageFont.truetype(F, 20), anchor='lm')
        z = panel(i + 1, t, 5); cx, cy = int(PX * 5), int(PY * 5); z = cv2.copyMakeBorder(z, 150, 150, 150, 150, cv2.BORDER_REPLICATE)[cy:cy + 300, cx:cx + 300]
        act = np.zeros((N + 16, 300, 3), np.uint8) + np.uint8((10, 18, 32)); act[8:8 + N, 75:75 + N] = panel(i + 1, t, 1); cols.append(np.vstack([np.asarray(top), z, act]))
    return np.hstack(cols)
if __name__ == '__main__':
    fps = 20; n = 64; p = None                                            # 3.2 s, loops cleanly
    for i in range(n):
        f = frame(i / fps)
        if p is None: p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (f.shape[1], f.shape[0]), '-r', str(fps), '-i', '-', '-vf', 'split[a][b];[a]palettegen=stats_mode=full[p];[b][p]paletteuse=dither=bayer:bayer_scale=5', sys.argv[2] + '/npc_interest_options.gif'], stdin=subprocess.PIPE)
        p.stdin.write(f.tobytes())
        if i == 20: Image.fromarray(f).save(sys.argv[2] + '/npc_interest_still.png')
    p.stdin.close(); p.wait()
