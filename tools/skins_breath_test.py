# AetherSkins_Breath (user Dec 28): the breath bubble and the fatigue / Feign
# Death bar. Runs the real file on frames that keep their geometry.
#   python3 skins_breath_test.py                        the test
#   python3 skins_breath_test.py render <frame> <out>   also draws what the addon
#       draws, from its own calls and art, on a 2304 x 1440 screenshot
import lupa.lua51 as lupa, sys, os, time
L = lupa.LuaRuntime(unpack_returned_tuples=True); ok = True
B = '/home/claude/brand/'
def expect(label, got, want):
    global ok; good = got == want; ok &= good; print(("ok   " if good else "FAIL ") + label + ("" if good else "   got %r, want %r" % (got, want)))
L.execute(r'''
ALL, WRITES = {}, 0
local M = {}; M.__index = function(_, k) return M[k] or (type(k) == "string" and k:match("^[A-Z]") and function() end) or nil end
local function New(kind, parent) local o = setmetatable({ kind = kind, parent = parent, shown = true, alpha = 1, scale = 1, pts = {}, masks = {}, n = 0, lvl = parent and parent.lvl or 0, col = { 1, 1, 1, 1 } }, M); ALL[#ALL + 1] = o; o.id = #ALL; return o end
function CreateFrame(_, _, p) return New("Frame", p) end
function M.CreateTexture(s, _, layer, _, sub) local t = New("Texture", s); t.layer, t.sub = layer, sub or 0; return t end
function M.CreateMaskTexture(s) return New("Mask", s) end
function M.CreateFontString(s) return New("Text", s) end
function M.SetTexture(s, p, h) s.file, s.tiled = p, h == "REPEAT" end
function M.AddMaskTexture(s, m) s.masks[#s.masks + 1] = m end
function M.SetBlendMode(s, m) s.blend = m end
function M.SetSize(s, w, h) s.w, s.h = w, h end
function M.SetPoint(s, p, rel, rp, x, y) if type(rel) ~= "table" then rel, rp, x, y = s.parent, p, 0, 0 end; s.pts[p] = { rel, rp, x or 0, y or 0 } end
function M.SetAllPoints(s, o) s.pts = { ALL = { o or s.parent } } end
function M.GetPoint(s) local k, a = next(s.pts); if k then return k, a[1], a[2], a[3], a[4] end end
function M.ClearAllPoints(s) s.pts = {} end
function M.SetTexCoord(s, a, b, c, d) assert(a >= 0 and a <= 2 and b >= 0 and b <= 2, "texcoord range"); s.tc = { a, b, c, d } end
function M.SetVertexColor(s, r, g, b, a) s.col = { r, g, b, a or 1 }; s.alpha = a or 1 end
function M.SetAlpha(s, a) s.alpha = a; if s.kind == "Texture" then s.col[4] = a end end
function M.GetScale(s) return s.scale end
function M.SetScale(s, v) s.scale = v end
function M.Show(s) s.shown = true end
function M.Hide(s) s.shown = false end
function M.SetShown(s, v) s.shown = v and true or false end
function M.SetFrameLevel(s, l) s.lvl = l end
function M.GetFrameLevel(s) return s.lvl end
function M.SetDrawLayer(s, l, n) s.layer, s.sub = l, n or 0 end
function M.SetRotation(s, a) assert(math.abs(a) < 6.3, "rotation range"); s.rot = a end
function M.SetScript(s, k, f) s[k] = f end
function M.SetFont(s, _, z) s.size = z end
function M.SetTextColor(s, r, g, b) s.col = { r, g, b, 1 } end
function M.SetText(s, t) s.text = t; s.n = s.n + 1 end
function M.SetFormattedText(s, f, ...) s:SetText(f:format(...)) end
UIParent = New("Frame"); UIParent.w, UIParent.h = 1705.6, 1066
MirrorTimerContainer = New("Frame", UIParent); MirrorTimerContainer.w, MirrorTimerContainer.h = 206, 32; MirrorTimerContainer:SetPoint("TOP", UIParent, "TOP", 0, -100)
MirrorTimerContainer.mirrorTimers = { New("Frame", MirrorTimerContainer), New("Frame", MirrorTimerContainer), New("Frame", MirrorTimerContainer) }
CB = {}; EventRegistry = { RegisterCallback = function(_, n, f) CB[n] = f end }
MS, INFO = {}, {}
function GetMirrorTimerProgress(n) return MS[n] end
function GetMirrorTimerInfo(i) local v = INFO[i]; if v then return v[1], v[2], v[2], -1, 0, v[3], 0 end; return "UNKNOWN", 0, 0, 0, 0, "", 0 end
AetherSkinsDB = {}
MARK = #ALL
''')
L.execute(open(B + 'AetherSkins/AetherSkins_Breath.lua').read())
L.execute('''EV = ALL[MARK + 1]; function E(...) EV.OnEvent(EV, ...) end
E("PLAYER_LOGIN"); H = ALL[MARK + 2]
function T(e) if H.shown then H.OnUpdate(H, e) end end
function RUN(n, e) for _ = 1, n do T(e) end end
function THEIRS() return MirrorTimerContainer.mirrorTimers[1].alpha end
function UPNOW() local n = 0; for i = MARK + 3, #ALL do local o = ALL[i]; if o.parent == H and o.shown then n = n + 1 end end; return n end
function FINDT(t) for i = MARK + 3, #ALL do local o = ALL[i]; if o.kind == "Text" and o.text == t and o.parent.parent.shown then return o end end end
function ART(f) for i = MARK + 3, #ALL do local o = ALL[i]; if o.file and o.file:match(f .. "$") then return o end end end
function KEYS() local n = 0; for _, b in ipairs(MirrorTimerContainer.mirrorTimers) do for _ in pairs(b) do n = n + 1 end end; for _ in pairs(MirrorTimerContainer) do n = n + 1 end; return n end
K0 = KEYS()''')
g = L.eval; x = L.execute
start = lambda n, ms, most, lab: x('MS.%s = %d; E("MIRROR_TIMER_START", "%s", %d, %d, -1, 0, "%s")' % (n, ms, n, ms, most, lab))
if __name__ == '__main__':
    files = sorted(f for f in os.listdir(B + 'AetherHub/Media') if f.startswith('br_'))
    src = open(B + 'AetherSkins/AetherSkins_Breath.lua').read()
    expect("every art file is used, and every one used exists", sorted({f for f in files if '"%s"' % f[:-4] in src}), files)
    expect("the toc lists it", 'AetherSkins_Breath.lua' in open(B + 'AetherSkins/AetherSkins.toc').read(), True)
    expect("dry land: the game's bars see-through, ours hidden, nothing running", (g('THEIRS()'), g('H.shown')), (0, False))
    start('BREATH', 120000, 120000, 'Breath'); x('T(0)')
    expect("underwater: the bubble, with its time", (g('H.shown'), g('UPNOW()'), g('FINDT("2:00") ~= nil'), g('FINDT("Breath") ~= nil')), (True, 1, True, True))
    x('function BUBBLES() local n = 0; for i = MARK + 3, #ALL do local o = ALL[i]; if o.kind == "Texture" and o.file and o.file:match("br_blobs") and o.shown and o.col[4] > 0.02 then n = n + 1 end end; return n end')
    x('function LIT() local n = 0; for i = MARK + 3, #ALL do local o = ALL[i]; if o.file and o.file:match("br_seg$") then n = n + o.col[4] / 0.95 end end; return math.floor(n * 10 + .5) / 10 end')
    x('function HANGS() local o = H; while o ~= UIParent do if o == MirrorTimerContainer then return "on theirs" end; local _, a = next(o.pts); o = a[1] end; local _, a = next(H.pts); return a[4] end')
    expect("it hangs in their spot, not on their frame (no size on dry land)", g('HANGS()'), -100)
    expect("underwater, the test leaves the real one alone", g('AetherSkins_BreathTest()')[0], False)
    expect("a full breath doesn't glare (Dec 29)", (g('ART("br_sun").col[4]') < .35, g('ART("br_light").col[4]') < .45, g('ART("br_glow").col[4]') < .4), (True, True, True))
    many = g('BUBBLES()'); expect("the ring is whole", g('LIT()'), 48); expect("no skull yet", g('ART("br_skull").shown'), False)
    x('MS.BREATH = 60000; RUN(60, 1/60)'); mid = g('BUBBLES()'); expect("half the ring at half", g('LIT()'), 24)
    x('MS.BREATH = 6000; T(0.1)'); few = g('BUBBLES()'); print("     bubbles: %d, %d, %d" % (many, mid, few)); expect("lots of bubbles, fewer, a few", many > 25 and many > mid > few and few <= 8, True)
    expect("the skull is out, its eyes on fire, its jaw open", (g('ART("br_skull").shown'), g('ART("br_eyes").col[4]') > .5, list(g('ART("br_skull").tc').values()) != [0, .25, 0, .5]), (True, True, True))
    expect("red when low, blue before", (round(g('ART("br_glass").col[1]'), 2), round(g('ART("br_glass").col[3]'), 2)), (1.0, .28))
    x('W0 = FINDT("0:06")'); a = []
    for ms in (6000, 5750, 5500, 5250, 5000): x('MS.BREATH = %d; T(0.1)' % ms); a.append((round(g('W0.alpha'), 1), round(g('ART("br_skull").col[4]'), 2)))
    expect("under 10 seconds: the number goes and comes each second", [v[0] for v in a], [1, .9, 0, .9, 1] if a[1][0] == .9 else [1, 1, 0, 1, 1]); expect("...and the skull is brighter while it's gone", a[2][1] > a[0][1] + .2, True)
    x('MS.BREATH = 11500; T(0.1)'); expect("over 10: it stays", g('W0.alpha'), 1); x('MS.BREATH = 5000; T(.1); MS.BREATH = 5500; T(.1)'); expect("coming up for air: no blinking", g('W0.alpha'), 1)
    x('MS.BREATH = 90000; T(0.1)'); expect("...the ring fills again, blue, no skull", (g('LIT()'), round(g('ART("br_glass").col[1]'), 2), g('ART("br_skull").shown')), (36, .5, False))
    n = g('FINDT("1:30").n'); x('RUN(100, 1/60)'); expect("the words change only when the second does", g('FINDT("1:30").n'), n)
    x('E("MIRROR_TIMER_STOP", "BREATH"); T(0.2)'); expect("breath back: fades...", (g('H.shown'), g('UPNOW()')), (True, 1))
    x('RUN(10, 0.1)'); expect("...then nothing runs", (g('H.shown'), g('UPNOW()')), (False, 0))
    start('EXHAUSTION', 60000, 60000, 'Fatigue'); x('T(0.5)'); expect("fatigue: the bar, where the game's is", (g('UPNOW()'), g('FINDT("Fatigue").parent.parent.pts.CENTER[4]')), (1, -9))
    start('BREATH', 30000, 60000, 'Breath'); x('T(0.5)'); expect("both: the bar goes under the bubble", (g('UPNOW()'), g('FINDT("Fatigue").parent.parent.pts.CENTER[4]')), (2, -56))
    x('E("MIRROR_TIMER_STOP", "BREATH"); E("MIRROR_TIMER_STOP", "EXHAUSTION"); RUN(10, .1)')
    start('NEWTHING', 5000, 5000, 'New'); x('T(0.5)'); expect("a timer we don't know still gets a bar", (g('UPNOW()'), g('FINDT("New") ~= nil')), (1, True)); x('E("MIRROR_TIMER_STOP", "NEWTHING"); RUN(10, .1)')
    x('MIN = MirrorTimerContainer; MIN.pts = { BOTTOM = { UIParent, "BOTTOM", 40, 300 } }'); start('BREATH', 50000, 60000, 'Breath'); expect("moved in Edit Mode: it follows", (g('next(H.pts)')[0], g('H.pts.BOTTOM[4]')), ("BOTTOM", 300)); x('MIN.pts = { TOP = { UIParent, "TOP", 0, -100 } }')
    x('MIN.scale = 1.5'); start('BREATH', 50000, 60000, 'Breath'); expect("Edit Mode's size for it", g('H.scale'), 1.5); x('MIN.scale = 1')
    x('CB["EditMode.Enter"]()'); expect("Edit Mode open: the game's bars show, ours doesn't", (g('THEIRS()'), g('H.shown')), (1, False))
    x('INFO[2] = { "BREATH", 60000, "Breath" }; CB["EditMode.Exit"](); T(0.1)'); expect("closed, still underwater: ours is back", (g('THEIRS()'), g('H.shown')), (0, True))
    expect("switched off underwater: the game's bar at once", (g('AetherSkins_Breath(false)'), g('THEIRS()'), g('H.shown'), g('AetherSkinsDB.breath')), (False, 1, False, False))
    start('BREATH', 50000, 60000, 'Breath'); expect("...and it stays off", g('H.shown'), False)
    expect("switched on: ours at once", (g('AetherSkins_Breath(true)'), g('THEIRS()'), g('H.shown'), g('AetherSkinsDB.breath')), (True, 0, True, None))
    x('E("PLAYER_ENTERING_WORLD"); T(0.1)'); expect("a loading screen underwater: still there", g('UPNOW()'), 1)
    x('INFO = {}; E("PLAYER_ENTERING_WORLD")'); expect("...on land: gone", g('H.shown'), False)
    expect("the test: 60 to 13 in 6 seconds, the rest in real time, then it goes", g('AetherSkins_BreathTest()')[0], True)
    x('RUN(60 * 6, 1/60)'); a = g('FINDT("0:13") ~= nil'); x('RUN(60 * 8, 1/60)'); b = g('FINDT("0:05") ~= nil'); x('RUN(60 * 6, 1/60)'); expect("...it did", (a, b, g('H.shown')), (True, True, False))
    start('BREATH', 100, 60000, 'Breath'); x('E("MIRROR_TIMER_STOP", "BREATH"); T(1)'); expect("over before it's drawn once: no error", g('H.shown'), False)
    start('BREATH', 50000, 60000, 'Breath'); x('T(.1); MS.BREATH = nil; T(.2)'); expect("a blink of nothing from the game: still up", g('H.shown'), True)
    x('MS.BREATH = 40000; T(.1); MS.BREATH = nil; RUN(20, .1)'); expect("nothing for a second: it's over, ours stays in charge", (g('H.shown'), g('THEIRS()')), (False, 0))
    start('BREATH', 50000, 60000, 'Breath'); x('T(.1)'); expect("...and the next dive shows", g('H.shown'), True); x('E("MIRROR_TIMER_STOP", "BREATH"); RUN(10, .1)')
    x('MS.BREATH = nil; INFO[1] = { "BREATH", 60000, "Breath" }; E("PLAYER_ENTERING_WORLD"); RUN(30, .1)'); expect("login with a leftover timer (his 11:29 screenshot): nothing shows", (g('H.shown'), g('THEIRS()')), (False, 0))
    expect("...and the test runs", g('AetherSkins_BreathTest()')[0], True); x('T(.1)'); expect("...run again: starts over", (g('AetherSkins_BreathTest()')[0], g('UPNOW()')), (True, 1)); x('RUN(210, .1); INFO = {}')
    x('AetherSkins_Breath(false)'); expect("...switched off: says so", "switched off" in g('AetherSkins_BreathTest()')[1], True); x('AetherSkins_Breath(true); CB["EditMode.Enter"]()'); expect("...Edit Mode: says so", "Edit Mode" in g('AetherSkins_BreathTest()')[1], True); x('CB["EditMode.Exit"]()')
    expect("nothing was written to the game's frames", g('KEYS()'), g('K0'))
    # a fresh copy whose time is hidden
    x('MARK = #ALL'); x(src); x('EV = ALL[MARK + 1]; E("PLAYER_LOGIN"); H = ALL[MARK + 2]; issecretvalue = function(v) return v == 77 end; '); start('BREATH', 77, 60000, 'Breath'); x('T(.1)')
    expect("hidden time: no error, the game's bar shows", (g('H.shown'), g('THEIRS()')), (False, 1))
    expect("...the test still runs", g('AetherSkins_BreathTest()')[0], True); x('RUN(5, .1)'); expect("...and stays up", g('H.shown'), True)
    x('issecretvalue = nil; MARK = #ALL'); x(src); x('EV = ALL[MARK + 1]; E("PLAYER_LOGIN"); H = ALL[MARK + 2]'); start('BREATH', 30000, 60000, 'Breath'); start('EXHAUSTION', 30000, 60000, 'Fatigue')
    x('H.OnUpdate(H, 250000); H.OnUpdate(H, 250000)'); expect("after days underwater the art still scrolls in range", g('H.shown'), True)
    t = time.perf_counter(); x('RUN(20000, 1/60)'); t = (time.perf_counter() - t) / 20000 * 1e6
    print("     both up: %.0f microseconds a frame (test stubs included)" % t); expect("cheap", t < 250, True)
    if len(sys.argv) < 3: print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
# ---------- draw it
import numpy as np, cv2, math
from PIL import Image, ImageDraw, ImageFont
TEX = {}
def tex(p):
    k = p.split('\\')[-1]
    if k not in TEX: TEX[k] = np.asarray(Image.open(B + 'AetherHub/Media/' + k + '.tga').convert('RGBA'), np.float32) / 255
    return TEX[k]
FRAC = {'TOP': (.5, 1), 'CENTER': (.5, .5), 'LEFT': (0, .5), 'RIGHT': (1, .5)}
def rect(o):                                              # left, bottom, width, height in UI units
    p = dict(o.pts.items())
    if 'ALL' in p: return rect(p['ALL'][1])
    if not p: return (0, 0, o.w, o.h)
    (k, a), = p.items(); l, b, w, h = rect(a[1]); fx, fy = FRAC[a[2]]; sx, sy = FRAC[k]; w0, h0 = o.w or 0, o.h or 0
    return (l + w * fx + a[3] - w0 * sx, b + h * fy + a[4] - h0 * sy, w0, h0)
def draw(img, cx, cy, W, H, px):
    """img: float RGB, W x H output px showing the UI around (cx, cy) units, px per unit."""
    X = ((np.arange(W) + .5) - W / 2) / px + cx; Y = cy - ((np.arange(H) + .5) - H / 2) / px
    def layer(o, tc, tiled):
        l, b, w, h = rect(o); t = tex(o.file); th, tw = t.shape[:2]; u = (X - l) / w; v = (b + h - Y) / h; iu, iv = (u >= 0) & (u < 1), (v >= 0) & (v < 1)
        u, v = u[None].repeat(len(v), 0), v[:, None].repeat(len(u), 1)
        if o.rot: k_, s_ = math.cos(o.rot), math.sin(o.rot); u, v = .5 + (u - .5) * k_ - (v - .5) * s_, .5 + (u - .5) * s_ + (v - .5) * k_
        U, V = tc[0] + (tc[1] - tc[0]) * u, tc[2] + (tc[3] - tc[2]) * v
        mx, my = (U * tw - .5).astype(np.float32), (V * th - .5).astype(np.float32); return cv2.remap(t, mx % tw if tiled else mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) * (iv[:, None] & iu[None])[..., None]
    items = []
    for o in g('ALL').values():
        if o.kind not in ('Texture', 'Text') or not o.shown: continue
        q, a = o.parent, 1.0
        while q is not None: a *= q.alpha if q.shown else 0; q = q.parent
        if a > 0 and (o.kind == 'Text' or o.file): items.append(((o.parent.lvl, 9 if o.kind == 'Text' else ['BACKGROUND', 'BORDER', 'ARTWORK', 'OVERLAY'].index(o.layer), o.sub or 0, o.id), o, a))
    for _, o, a in sorted(items, key=lambda i: i[0]):
        c = list(o.col.values())
        if o.kind == 'Text':
            a *= o.alpha                                      # a faded word
            p = dict(o.pts.items()); (k, z), = p.items(); l, b, w, h = rect(z[1]); f = FRAC[z[2]]; tx, ty = l + w * f[0] + z[3], b + h * f[1] + z[4]; m = Image.new('L', (W, H)); ft = ImageFont.truetype(B + 'AetherHub/Media/Fonts/FiraSans-SemiBold.ttf', o.size * px)
            for off, col, al in (((1, 1), (0, .01, .03), .9), ((0, 0), c[:3], 1)):
                m = Image.new('L', (W, H)); ImageDraw.Draw(m).text(((tx - cx) * px + W / 2 + off[0] * px, (cy - ty) * px + H / 2 + off[1] * px), o.text, 255, ft, anchor={'CENTER': 'mm', 'LEFT': 'lm', 'RIGHT': 'rm'}[k]); m = np.asarray(m, np.float32)[..., None] / 255 * al * a; img += (np.float32(col) - img) * m
            continue
        t = layer(o, list(o.tc.values()) if o.tc else [0, 1, 0, 1], o.tiled); al = t[..., 3:] * c[3] * a
        for mk in o.masks.values(): al = al * layer(mk, [0, 1, 0, 1], False)[..., 3:]
        rgb = t[..., :3] * np.float32(c[:3]); img += rgb * al if o.blend == 'ADD' else (rgb - img) * al
    return np.clip(img, 0, 1)
if __name__ == '__main__':
    x('for i = 1, MARK do ALL[i].shown = ALL[i].shown end; MARK2 = MARK; MARK = #ALL'); x(src); x('EV = ALL[MARK + 1]; for i = 3, MARK do if ALL[i].parent == UIParent then ALL[i].shown = false end end; E("PLAYER_LOGIN"); H = ALL[MARK + 2]')
    sys.path.insert(0, B + 'mock'); av = sys.argv; sys.argv = ['x', av[2], av[3]]; import breath_bar as mk; bgf = mk.full.astype(np.float32) / 255
    S = 1440 / 1066; W_, H_ = 150, 116
    def shot(z, w_u=W_, h_u=H_, cy=1066 - 112):
        w, h = int(w_u * S), int(h_u * S); px = S * z; y = int((1066 - cy) * S); b = bgf[y - h // 2:y - h // 2 + h, 1152 - w // 2:1152 - w // 2 + w]; b = cv2.resize(b, (int(w * z), int(h * z)), interpolation=cv2.INTER_CUBIC).copy()
        return draw(b, 1705.6 / 2, cy, b.shape[1], b.shape[0], px)
    to8 = lambda i: (i * 255 + .5).astype(np.uint8); outs = []
    start('BREATH', 60000, 60000, 'Breath'); x('T(1)')
    for f in (57, 40, 22, 11, 5, 3.5): x('MS.BREATH = %d; RUN(50, 1/30)' % (f * 1000)); outs.append(to8(shot(2.6, 96, 96)))
    top = np.hstack(outs); x('MS.BREATH = 45000; T(.1)'); one = to8(shot(1, 300, 116)); x('MS.BREATH = 4500; T(.1)'); one = np.hstack([one, to8(shot(1, 300, 116))]); x('E("MIRROR_TIMER_STOP", "BREATH"); RUN(10, .1)'); start('EXHAUSTION', 40000, 60000, 'Fatigue'); x('RUN(10, .1)'); t1 = to8(shot(2.6, 240, 40, 1066 - 109)); x('MS.EXHAUSTION = 8000; RUN(3, .1)'); t2 = to8(shot(2.6, 240, 40, 1066 - 109)); tb = np.hstack([t1, t2])
    w = max(i.shape[1] for i in (top, one, tb)); fit = lambda i: np.pad(i, ((0, 6), (0, w - i.shape[1]), (0, 0))); Image.fromarray(np.vstack([fit(top), fit(one), fit(tb)])).save(av[3] + '/breath_asbuilt.png')
    print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
