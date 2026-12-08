# AetherHub 1.38.0: the Wisp (user, Dec 8 15:23-15:29, look C). Runs the
# real Wisp code: layers, a blink every 3-7 s (face cells open/half/shut
# with a small squash), a gentle bob, a glance every third blink, and the
# "Wisp blinks" switch holding him still. Also checks the art files exist.
import lupa.lua51 as l, sys, os
src = open('/home/claude/aether-suite/AetherHub/AetherHub.lua').read()
wa = src.index("local WISP_BLINK"); wb = src.index("\n    return w\nend\n", wa) + len("\n    return w\nend\n")
L = l.LuaRuntime(unpack_returned_tuples=True)
L.execute(r'''
local M = {}
local function new() return setmetatable({ scripts = {} }, { __index = function(t, k)
  local v = M[k]; if v then return v end
  if type(k) == "string" and k:match("^%u") then return function() end end end }) end
function M.CreateTexture(s, _, layer, _t, sub) local t = new(); t.layer, t.sub = layer, sub; return t end
function M.SetTexture(s, x) s.tex = x end
function M.SetTexCoord(s, a, b) s.tc = { a, b } end
function M.SetVertexColor(s, r, g, b) s.vc = { r, g, b } end
function M.SetSize(s, w, h) s.w, s.h = w, h end
function M.ClearAllPoints(s) s.pt = nil end
function M.SetPoint(s, p, rel, rp, x, y) s.pt = { p, rel, rp, x or 0, y or 0 } end
function M.SetScript(s, k, f) s.scripts[k] = f end
CreateFrame = function() return new() end
ROUND_MEDIA = "M\\"
hubDB = {}
math.randomseed(1)
''')
L.execute(src[wa:wb])
L.execute('W = AetherHub_MakeWisp(nil, 62)')
ok = True
def check(c, label):
    global ok; ok &= bool(c); print(("ok   " if c else "FAIL ") + label)
check(L.eval('W.base.tex') == "M\\wisp_base" and L.eval('W.front.tex') == "M\\wisp_front", "four layers: base, body, face, front")
check(L.eval('W.base.sub < W.body.sub and W.body.sub < W.face.sub and W.face.sub < W.front.sub'), "...stacked in that order (the orbit's front over the body)")
L.execute(r'''
CELLS, YS, LOOK, SQ = {}, {}, false, false
local up = W.scripts.OnUpdate
for i = 1, 30 * 20 do      -- 20 s at 30 fps
  up(W, 1 / 30)
  local c = math.floor(W.face.tc[1] / 0.25 + 0.5); CELLS[c] = (CELLS[c] or 0) + 1
  YS[#YS + 1] = W.body.pt[5]
  if W.face.pt[4] ~= 0 then LOOK = true end
  if W.body.h < 62 then SQ = true end
end
''')
cells = L.eval('CELLS')
check(cells[0] and cells[2] and cells[1], "blinks: open, half, and shut faces all shown")
check(cells[2] < 30, "...a blink is quick (shut for %s frames in 20 s)" % cells[2])
check(L.eval('SQ'), "the body squashes a little as he blinks")
ys = list(L.eval('YS').values())
check(max(ys) > 0.5 and min(ys) < -0.5, "he bobs gently (%.2f to %.2f px)" % (min(ys), max(ys)))
check(max(abs(y) for y in ys) < 3, "...never more than a pixel or two")
check(L.eval('LOOK'), "and now and then glances aside")
L.execute('hubDB.wispBlink = false; W.scripts.OnUpdate(W, 1/30)')
check(L.eval('W.face.tc[1]') == 0 and L.eval('W.body.pt[5]') == 0 and L.eval('W.body.h') == 62, "switch off: he holds still, eyes open")
# Dec 8 16:11: every Bobby on his own timing; the bare Bobby (Legend slots)
L.execute('hubDB.wispBlink = nil; A = AetherHub_MakeWisp(nil, 30, true, true); B = AetherHub_MakeWisp(nil, 30, true, true)')
check(L.eval('A.phase ~= B.phase') and L.eval('A.nextBlink ~= B.nextBlink'), "two Bobbys start their bob and first blink at different times")
check(L.eval('A.base == nil and A.front == nil'), "bare Bobby: no disc, no orbit")
check(L.eval('A.body.tex') == "M\\wisp_body_small" and L.eval('A.face.tc[1]') > 0, "...the small art, cropped round him")
L.execute('A.scripts.OnUpdate(A, 0.5); B.scripts.OnUpdate(B, 0.5)')
check(L.eval('A.body.pt[5] ~= B.body.pt[5]'), "...and they don't bob in step")
for f in ('wisp_base', 'wisp_body', 'wisp_face', 'wisp_front'):
    for sfx in ('', '_small'):
        check(os.path.exists('/home/claude/aether-suite/AetherHub/Media/%s%s.tga' % (f, sfx)), "art: %s%s.tga" % (f, sfx))
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
