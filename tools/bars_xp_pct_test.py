# XP bar: the top chevron became a small gold percentage (user Dec 1 15:50,
# mockup mock/xp_percent.py "A"). Loads AetherBars' XP art code with stubs.
from lupa import lua51
L = lua51.LuaRuntime(unpack_returned_tuples=True)
src = open('/home/claude/Aether-Suite/AetherBars/AetherBars.lua', encoding='utf-8').read()
a = src.index('local XP_MEDIA'); b = src.index('TrimXP = function')
L.execute(r'''
local M = {}; M.__index = function(t, k) if M[k] then return M[k] end; if type(k) == "string" and (k:match("^Set") or k:match("^Register") or k:match("^Enable") or k:match("^Hook") or k:match("^Show") or k:match("^Hide")) then return function() end end end
function New() return setmetatable({ points = {}, scripts = {}, w = 565, h = 11 }, M) end
function M.SetPoint(s, ...) s.points[#s.points + 1] = { ... } end
function M.ClearAllPoints(s) s.points = {} end
function M.SetSize(s, w, h) s.sw, s.sh = w, h end
function M.GetWidth(s) return s.w end; function M.GetHeight(s) return s.h end
function M.SetFont(s, f, size, fl) s.font, s.size, s.flags = f, size, fl; return true end
function M.SetText(s, t) s.text = t end
function M.SetTextColor(s, r, g, b) s.color = { r, g, b } end
function M.CreateTexture(s) return New() end
function M.CreateFontString(s) local f = New(); FS = f; return f end
function M.SetScript(s, k, f) s.scripts[k] = f end
function M.GetFrameLevel() return 1 end
CreateFrame = function() return New() end
C_Timer = { After = function(_, f) f() end }
hooksecurefunc = function() end
STANDARD_TEXT_FONT = "STD"
function NewPill() local p = New(); p.Set = function() end; return p end
EARNED = 0.341
UnitXP = function() return EARNED * 10000 end; UnitXPMax = function() return 10000 end; GetXPExhaustion = function() return nil end
xpBar = New(); xpBar.isExpBar = true; db = { trim = true }
''' + src[a:b] + r'''
BuildXPArt(); LayoutXPArt(); LAY = LayoutXPArt; XA = xpArt
''')
ok = True
def expect(label, got, want):
    global ok
    good = got == want; ok &= good
    print(("ok  " if good else "FAIL"), label, got)
expect("percentage text, whole number", L.eval('FS.text'), "34%")
expect("gold", [round(v, 2) for v in L.eval('FS.color').values()], [1, 0.69, 0])
expect("Fira Sans Bold, outlined, ~72% of the bar's height",
       (L.eval('FS.font').split('\\')[-1], L.eval('FS.size'), L.eval('FS.flags')), ("FiraSans-Bold.ttf", 8, "OUTLINE"))
pt = L.eval('FS.points[1]')
expect("sits above the gold mark (BOTTOM to the bar's top, at the mark)", (pt[1], pt[3], pt[4] > 150 and pt[4] < 250, pt[5]), ("BOTTOM", "TOPLEFT", True, 3))
expect("only the bottom chevron is left", (L.eval('XA.chev.top == nil'), L.eval('XA.chev.bottom ~= nil')), (True, True))
L.execute('EARNED = 0.9996; LAY()')
expect("never rounds up to 100%", L.eval('FS.text'), "99%")
L.execute('EARNED = 0; LAY()')
expect("0% at the start of a level", L.eval('FS.text'), "0%")
print("PASS" if ok else "FAIL")
