# AetherLedger 1.10.3 (user screenshot Nov 29 14:17): the popup's bottom
# buttons overlapped ("Clean up" under "Show Route") when all four showed
# with a long hub name. Each button now fits its words and the window grows
# so none overlap.
from lupa import LuaRuntime
L = LuaRuntime(unpack_returned_tuples=True)
src = open('/home/claude/brand/AetherLedger/AetherLedger.lua').read()
a = src.index('local NOTICE_W, BTN_GAP'); b = src.index('local function ShowNotice')
L.execute(r'''
function Btn(text, shown)
  local b = { text = text, shown = shown ~= false, w = 80, pts = {} }
  b.GetFontString = function(s) return { GetStringWidth = function() return #s.text * 6.5 end } end
  b.SetWidth = function(s, w) s.w = w end; b.GetWidth = function(s) return s.w end
  b.IsShown = function(s) return s.shown end
  b.ClearAllPoints = function(s) s.pts = {} end
  b.SetPoint = function(s, p, _, _, x) s.pts = { p, x } end
  return b
end
N = { w = 390, SetWidth = function(s, w) s.w = w end }
''' + src[a:b] + r'''
function LAYOUT(cleanup, hub)
  N.later = Btn("Not now"); N.go = Btn("Clean up", cleanup); N.show = Btn("Show Route")
  N.goRoute = Btn(hub and ("Go to " .. hub) or "", hub ~= nil)
  AetherLedger_LayoutNoticeButtons(N)
  -- left edges and right edges in window units
  local spans = {}
  for _, b in ipairs({ N.later, N.go, N.show, N.goRoute }) do
    if b.shown then
      local l = b.pts[1] == "BOTTOMLEFT" and b.pts[2] or (N.w + b.pts[2] - b.w)
      spans[#spans + 1] = { l, l + b.w, b.text }
    end
  end
  table.sort(spans, function(x, y) return x[1] < y[1] end)
  local overlap = false
  for i = 2, #spans do if spans[i][1] < spans[i - 1][2] + 4 then overlap = true end end
  return overlap, N.w, spans[1][1], N.w - spans[#spans][2]
end
''')
ok = True
def check(c, m):
    global ok
    print(("ok   " if c else "FAIL ") + m); ok = ok and c
ov, w, l, r = L.eval('LAYOUT')(True, "Ziz Fizziks")
check(not ov, "all four buttons, long hub name: no overlap (window %d wide)" % w)
check(w > 390 and l == 12 and r == 12, "window grows to fit, 12 from each edge")
ov, w, l, r = L.eval('LAYOUT')(False, "Ratchet")
check(not ov and w == 390, "three buttons: no overlap, window stays 390")
ov, w, l, r = L.eval('LAYOUT')(True, None)
check(not ov and w == 390, "no Go button: no overlap")
ov, w, l, r = L.eval('LAYOUT')(True, "The Crossroads Flight Master Tower")
check(not ov, "very long hub name: still no overlap (window %d wide)" % w)
print("ALL OK" if ok else "SOME FAILED")
