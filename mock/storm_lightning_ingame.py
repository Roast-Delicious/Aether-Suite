# What AetherSkins 1.33.0 really draws in rain (Dec 30, option C): runs the addon's Lua,
# reads back every coat, flash and bolt it shows, and paints them in draw order on the
# user's clip. Usage: python3 -I mock/storm_lightning_ingame.py clip out.mp4 sheet.png [still]
import sys, io, contextlib
clip, OUT_, SHEET_ = sys.argv[1:4]; STILL_ = len(sys.argv) > 4; ROOT = '/home/claude/aether-suite/'
code = open(ROOT + 'mock/storm_lightning.py').read().split("L.execute('AetherSkinsClouds.stormSeed")[0]
a, b = code.index('v = cv2.VideoCapture'), code.index('yy, xx = np.mgrid')            # only the frames it needs (the clip is big)
code = code[:a] + '''v = cv2.VideoCapture(clip); F = []
for i in range(330):
    ok, f = v.read()
    if not ok: break
    if i >= 164: F.append(f[Y0:Y0 + H, X0:X0 + W, ::-1].copy())
plate = np.median(np.stack(F[:16]), 0).astype(np.float32); LIVE = F[6:]
''' + code[b:]
sys.argv = ['x', clip, 'x', 'x', 'x']; exec(code)
def art(n, c={}):
    if n not in c: c[n] = np.asarray(Image.open(M + n + '.tga').convert('RGBA')).astype(np.float32) / 255; c[n][..., :3] *= c[n][..., 3:]
    return c[n]
L.execute('AetherSkinsClouds.stormSeed = 3127; UIParent.GetWidth = function() return Minimap.cx + 1.27 * Minimap.w / 2 end')
READ = L.eval("""function() local o, c = {}, AetherSkinsClouds
  local function Put(t, z, p, w, h) o[#o + 1] = { z, t.texture, p[4], p[5], w, h, t.alpha, t.tc[1], t.tc[2], t.tc[3], t.tc[4], t.vc and t.vc[1] or 1, t.vc and t.vc[2] or 1, t.vc and t.vc[3] or 1, t.blend or "BLEND" } end
  for _, s in ipairs(c.clouds) do if s.up then local p = s.box.points[#s.box.points]; s.box.points = { p }
    for _, t in pairs(s.coats) do if t.shown then Put(t, t.k > 2 and 20 or t.dl[2], p, s.box.w, s.box.h) end end
    if c.strike == s then for i = 1, 4 do if c.sky[i].shown then Put(c.sky[i], 30, p, s.box.w, s.box.h) end end end end end
  local b = c.sky and c.sky[5]; if b and b.shown then Put(b, 40, b.points[#b.points], b.w, b.h) end
  return o end""")
def paint(live):
    im = plate * (1 - keep) + live.astype(np.float32) * keep
    for z, f, x, y, w, h, a, u0, u1, v0, v1, cr, cg, cb, bm in sorted((list(q.values()) for q in READ().values()), key=lambda q: q[0]):
        T = art(f.replace('\\', '/').split('/')[-1]); th, tw = T.shape[:2]; w, h = w / RL * R, h / RL * R
        m = (xx - (CX + x / RL * R - w / 2)) / w; n = (yy - (CY - y / RL * R - h / 2)) / h
        q = cv2.remap(T, ((u0 + m * (u1 - u0)) * tw - .5).astype(np.float32), ((v0 + n * (v1 - v0)) * th - .5).astype(np.float32), cv2.INTER_LINEAR) * (((m >= 0) & (m <= 1) & (n >= 0) & (n <= 1)) * face * a)[..., None]
        im = im * (1 - q[..., 3:] * (bm != 'ADD')) + q[..., :3] * np.float32([cr, cg, cb]) * 255
        im = im.clip(0, 255)
    return im
font = ImageFont.truetype(M + 'Fonts/FiraSans-Bold.ttf', 23); S_ = 1.6; TW, TH = int(W * S_) // 2 * 2, int(H * S_) // 2 * 2
def tile(im, name):
    t = Image.fromarray(im.astype(np.uint8)).resize((TW, TH), Image.LANCZOS); d = ImageDraw.Draw(t); d.rectangle((0, 0, d.textlength(name, font=font) + 22, 34), fill=(8, 16, 34)); d.text((10, 3), name, font=font, fill=(255, 176, 0)); return t
c_ = L.eval('AetherSkinsClouds'); step = lambda dt: L.execute('AetherSkinsClouds.scripts.OnUpdate(AetherSkinsClouds, %r)' % dt)
L.execute('math.randomseed(7)'); [step(.1) for _ in range(180)]
sh = Image.new('RGB', (TW * 3 + 12, TH * 2 + 6)); sh.paste(tile(paint(LIVE[0]), 'between strikes'), (0, 0)); k = 1
while k < 6:
    step(1 / 60)
    if c_.strike and c_.t - c_.struck >= .03 and L.eval('SEEN ~= AetherSkinsClouds.struck'):
        L.execute('SEEN = AetherSkinsClouds.struck'); sh.paste(tile(paint(LIVE[0]), 'strike %d%s' % (k, ', with a bolt' if c_.bolt else '')), (k % 3 * (TW + 6), k // 3 * (TH + 6))); k += 1
sh.save(SHEET_)
if not STILL_:
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{TW}x{TH}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUT_], stdin=subprocess.PIPE)
    for i in range(30 * 45): step(1 / 30); ff.stdin.write(np.asarray(tile(paint(LIVE[i % len(LIVE)]), 'The build, real speed')).tobytes())
    ff.stdin.close(); ff.wait()
