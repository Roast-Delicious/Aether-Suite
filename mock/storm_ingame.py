# What AetherSkins really draws in rain (Dec 30): runs the addon's Lua, reads
# back every cloud coat it shows, and paints them, in draw order, on the clip.
# Usage: python3 -I mock/storm_ingame.py clip vol.npz out.mp4 sheet.png
import sys, io, contextlib, subprocess, numpy as np, cv2
clip, vol, OUT_, SHEET_ = sys.argv[1:5]; ROOT = '/home/claude/aether-suite/'
code = open(ROOT + 'mock/storm_clouds_v3.py').read(); sys.argv = ['x', clip, vol, '/home/claude/frames/spr.npz', 'x', 'x', 'still']
exec(code.split('T0 = 400')[0])
t_src = open(ROOT + 'tools/skins_minimap_test.py').read().split("L.execute(CL + '.scripts.OnUpdate(' + CL + ', 10)')")[0]
with contextlib.redirect_stdout(io.StringIO()): g_ = {}; exec(t_src, g_)
L = g_['L']
art = {}
def tex(name):
    if name not in art: art[name] = al(name)
    return art[name]
RL = L.eval('Minimap.w') / 2
READ = L.eval(r"""function() local o = {}
  for _, r in ipairs({ AetherSkinsClouds:GetRegions() }) do if r.shown and r.texture then
    for _, s in ipairs(AetherSkinsClouds.clouds) do for _, t in pairs(s.coats) do if t == r then
      local p = s.box.points[#s.box.points]
      o[#o + 1] = { r.texture, p[4], p[5], s.box.w, s.box.h, r.alpha, r.tc[1], r.tc[2], r.tc[3], r.tc[4], r.vc[1], r.vc[2], r.vc[3], r.dl or 0 } end end end end end
  for _, s in ipairs(AetherSkinsClouds.clouds or {}) do s.box.points = { s.box.points[#s.box.points] } end
  return o end""")
L.execute('getmetatable(AetherSkinsClouds).__index = (function(old) return function(t, k) if k == "SetDrawLayer" then return function(s, l, sub) s.dl = sub end end return old(t, k) end end)(getmetatable(AetherSkinsClouds).__index)')
face = lay(al('mm_cloud_face'), 1.6); face = np.where(np.maximum(np.abs(px), np.abs(py)) < 1.59, face, np.where((py > 1) & (np.abs(px) < .45), 0, 1)).astype(np.float32)
ui = (1 - np.where(r > 1.036, keep[..., 0], 0)).astype(np.float32)
def cloudlayer(img, t):
    rows = [list(q.values()) for q in READ().values()]; rows.sort(key=lambda q: q[13])
    for f, x, y, w, h, a, u0, u1, v0, v1, cr, cg, cb, _ in rows:
        T = tex(f.replace('\\', '/').split('/')[-1]); th_, tw_ = T.shape
        w, h = w / RL * R, h / RL * R; m = (xx - (CX + x / RL * R - w / 2)) / w; n = (yy - (CY - y / RL * R - h / 2)) / h
        q = cv2.remap(T, ((u0 + m * (u1 - u0)) * tw_ - .5).astype(np.float32), ((v0 + n * (v1 - v0)) * th_ - .5).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        img = over(img, (cr, cg, cb), a * q * ((m >= 0) & (m <= 1) & (n >= 0) & (n <= 1)) * face * ui)
    return img
def step(dt): L.execute('AetherSkinsClouds.scripts.OnUpdate(AetherSkinsClouds, %r)' % dt)
sheet = Image.new('RGB', (TW * 3 + 12, TH * 2 + 6))
for i in range(6):
    step(2.0 if i == 0 else 12.0); sheet.paste(tile(frame2(i * 12, F[60]), 'Rain started %d s ago' % (2 + i * 12)), ((i % 3) * (TW + 6), (i // 3) * (TH + 6)))
sheet.save(SHEET_)
OF, SEC = 25, 30
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{TW}x{TH}', '-r', str(OF), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', OUT_], stdin=subprocess.PIPE)
for i in range(OF * SEC):
    step(1 / OF); ff.stdin.write(np.asarray(tile(frame2(i / OF, F[int(i / OF * FPS) % len(F)]), 'The build, real speed')).tobytes())
ff.stdin.close(); ff.wait()
