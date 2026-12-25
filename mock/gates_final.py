# N1's stones, the critter, and the six capitals together (user, Dec 25 05:41
# "I'm thinking N1").   python3 gates_final.py <map.png> <out dir>
import os, sys, subprocess
A0 = sys.argv[:]; H0 = os.path.dirname(os.path.realpath(__file__)); _m = {'__name__': 'x', '__file__': H0 + '/gate_masonry.py'}; sys.argv = A0[:]
exec(compile(open(H0 + '/gate_masonry.py').read(), H0 + '/gate_masonry.py', 'exec'), _m); N1 = _m['FR'][1]
sys.argv = A0[:]; __file__ = H0 + '/city_mist.py'
exec(open(H0 + '/city_mist.py').read().split("f = lambda s, w='Regular'")[0]); DEST = A0[2]
FRONT = N1; SHADE = cv2.GaussianBlur(cv2.dilate(FRONT[..., 3], np.ones((5, 5))), (0, 0), 7) * .8 * EDGE; TF6 = {k: tint(FRONT, v[2]) for k, v in C6.items()}
f = lambda s, w='Regular': ImageFont.truetype(H0 + '/../AetherHub/Media/Fonts/FiraSans-%s.ttf' % w, s)
M = cv2.imread(A0[1]); GX, GY = 1391, 966; mk = np.zeros(M.shape[:2], np.uint8); cv2.rectangle(mk, (GX - 19, GY - 20), (GX + 19, GY + 18), 255, -1); L0 = cv2.inpaint(M, mk, 6, cv2.INPAINT_TELEA).astype(np.float32); land = L0[GY - 50:GY + 50, GX - 50:GX + 50]
ALL = [('zone', 'Any zone', 'your critter, as it is now')] + [(k, z[0], z[1]) for k, z in C6.items()]
CW, CH = 372, 372; im0 = Image.new('RGB', (4 * CW + 16, 2 * CH + 16), (22, 25, 31)); d0 = ImageDraw.Draw(im0)
for i, (k, n, s) in enumerate(ALL): x, y = 16 + i % 4 * CW, 14 + i // 4 * CH; d0.text((x, y + 270), n, font=f(23, 'Medium'), fill=(255, 255, 255)); d0.text((x, y + 300), s, font=f(17), fill=(200, 204, 212))
def stamp(m, g, z, x, y): s = cv2.resize(g, (z, z), interpolation=cv2.INTER_AREA); a, b = y - z // 2, x - z // 2; m[a:a + z, b:b + z] = m[a:a + z, b:b + z] * (1 - s[..., 3:] / 255) + s[..., :3]
def frame(t):
    o = np.array(im0)[..., ::-1].astype(np.float32)
    for i, (k, _, _) in enumerate(ALL):
        x, y = 16 + i % 4 * CW, 14 + i // 4 * CH; g = gate(t, True).astype(np.float32) if k == 'zone' else misty(k, t); b = np.zeros((262, 236, 3), np.float32); b[:] = (92, 168, 160); s = cv2.resize(g, (252, 252), interpolation=cv2.INTER_AREA)[:, 8:244]; b[5:257] = b[5:257] * (1 - s[..., 3:] / 255) + s[..., :3]; o[y:y + 262, x:x + 236] = b
        m = land.copy(); stamp(m, g, 44, 50, 50); o[y + 81:y + 181, x + 244:x + 344] = m
        if k == 'zone': z0 = g
    x, y = 16 + 3 * CW, 14 + CH; m = L0[GY - 45:GY + 145, GX - 280:GX + 60].copy(); [stamp(m, z0, z, X_, 105) for z, X_ in ((35, 55), (44, 165), (52, 280))]; o[y:y + 190, x:x + 340] = m
    return np.clip(o, 0, 255).astype(np.uint8)
x, y = 16 + 3 * CW, 14 + CH; [d0.text((x + q, y + 200), n, font=f(19, 'Medium'), fill=(255, 255, 255), anchor='ma') for q, n in ((55, 'Now'), (165, '25% larger'), (280, '50% larger'))]; d0.text((x, y + 270), 'Size on your map', font=f(23, 'Medium'), fill=(255, 255, 255)); d0.text((x, y + 300), 'the others here are 25% larger', font=f(17), fill=(200, 204, 212))
n = 105; os.makedirs('/tmp/cg', exist_ok=True)
for j in ([8, 37] if 'still' in A0 else range(n)): cv2.imwrite('/tmp/cg/%03d.png' % j, frame(j * T / n))
if 'still' not in A0: subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '12.5', '-i', '/tmp/cg/%03d.png', '-lavfi', 'split[a][b];[a]palettegen=max_colors=256:stats_mode=full[p];[b][p]paletteuse=dither=sierra2_4a', DEST + '/gates_final.gif'], check=True)
