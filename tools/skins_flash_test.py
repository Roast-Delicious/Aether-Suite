# The one-frame flash round the minimap (user Dec 25 04:27, caught on video at
# 53.52 s of the third clip): recoloring the glow's layers put their alpha
# back to 1 until the next frame. Plays every minute of the day in every
# weather through the real code, in a mock where a vertex color's alpha IS the
# layer's alpha (as in game), with the glow's own frame script run first (the
# worst order), and checks what's drawn after each step against what the
# frame script itself asks for.  python3 skins_flash_test.py [other AetherSkins.lua]
import lupa.lua51 as l, os, sys, re
H = os.path.dirname(os.path.realpath(__file__)) + '/'
src = open(H + 'skins_minimap_test.py').read()
mock = re.search(r"L\.execute\(r'''(.*?)'''\)", src, re.S).group(1)
lua = sys.argv[1] if len(sys.argv) > 1 else H + '../AetherSkins/AetherSkins.lua'
L = l.LuaRuntime(unpack_returned_tuples=True)
L.execute(mock)
L.execute(r'''
-- as in game: one alpha per layer, set by either call
local T = getmetatable(NEW("Texture")).__index
local probe = NEW("Texture")
local M = {}
local old = CreateFrame
local function share(t)
  rawset(t, "SetVertexColor", function(s, r, g, b, a) s.vc = { r, g, b, a }; s.alpha = a or 1 end)
  rawset(t, "SetGradient", function(s, o, a, b) s.vc = { a.r, a.g, a.b, a.a }; s.alpha = a.a or 1 end)
  return t
end
CreateFrame = function(...)
  local f = old(...); local mk = f.CreateTexture
  rawset(f, "CreateTexture", function(...) return share(mk(...)) end)
  return f
end
''')
L.execute(open(lua).read())
L.execute(r'''
for _, f in ipairs(FRAMES) do if f.scripts.OnEvent then f.scripts.OnEvent(f, "PLAYER_LOGIN") end end
-- the glow's layers, seen from outside: everything it and the clouds drew
GLOW, TWI, CLOUDS = AetherSkinsMinimapGlow, AetherSkinsTwilight, nil
function SNAP()
  local o = {}
  for _, f in ipairs({ AetherSkinsMinimapGlow, AetherSkinsClouds }) do
    if f and f.shown then for i, t in ipairs(f.regs) do
      o[(f.name or "?") .. ":" .. tostring(t.texture):match("([%w_]+)$") .. ":" .. i] = t.shown and t.alpha or 0
    end end
  end
  return o
end
function FRAME()                       -- worst order: the glow first, then whatever recolors it
  NOW = NOW + 0.016
  local s = AetherSkinsMinimapGlow.scripts.OnUpdate; if s then s(AetherSkinsMinimapGlow, 0.016) end
  local c = AetherSkinsClouds and AetherSkinsClouds.scripts.OnUpdate; if c then c(AetherSkinsClouds, 0.016) end
end
BAD, WORST, CHECKED, WHEN = 0, 0, 0, {}
function STEP(label)
  FRAME()
  NOW = NOW + 1
  TWI.scripts.OnUpdate(TWI, 1.01)       -- the once-a-second look at the clock and the weather
  local drawn = SNAP()                 -- what this frame shows
  AetherSkinsMinimapGlow.scripts.OnUpdate(AetherSkinsMinimapGlow, 0)
  if AetherSkinsClouds then AetherSkinsClouds.scripts.OnUpdate(AetherSkinsClouds, 0) end
  local want, bad = SNAP(), false
  for k, a in pairs(drawn) do
    CHECKED = CHECKED + 1
    local d = a - (want[k] or 0)
    if d > 0.02 then bad = true; if d > WORST then WORST = d end end
  end
  if bad then BAD = BAD + 1; WHEN[label] = (WHEN[label] or 0) + 1 end
end
''')
g = L.globals()
out = {}
for wx in (None, 1, 2, 3):
    L.execute('BAD, WHEN = 0, {}')
    for m in range(1440):
        h = m // 60
        if wx: L.execute('WX = { type = %d, intensity = %.2f }' % (wx, 0.3 + 0.6 * ((m // 7) % 5) / 4))
        else: L.execute('WX = nil')
        L.execute('GAME = { %d, %d }; DAY = %s' % (h, m % 60, 'true' if 330 <= m < 1260 else 'false'))
        if m % 5 == 0: L.execute('for _, f in ipairs(TIMERS) do f() end')
        part = 'dawn' if 300 <= m < 360 else 'dusk' if 1230 <= m < 1290 else 'day' if 360 <= m < 1230 else 'night'
        L.execute('STEP("%s")' % part)
    w = {k: v for k, v in dict(g.WHEN).items()}
    name = {None: 'fair', 1: 'rain', 2: 'snow', 3: 'sand'}[wx]
    print('PASS' if g.BAD == 0 else 'FAIL', '%s: every minute of the day, no layer drawn brighter than its own strength' % name, w or '')
    out[name] = g.BAD
assert g.CHECKED > 50000, g.CHECKED
print('checked', g.CHECKED, 'layers; worst jump %.2f' % g.WORST)
sys.exit(any(out.values()))
