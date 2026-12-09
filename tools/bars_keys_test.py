# AetherBars key numbers (Dec 9): 12pt, halo, gold/red/white by range, /cb keys off.
from lupa import LuaRuntime
L = LuaRuntime(unpack_returned_tuples=True)
L.execute(r'''
SECRET = {}; issecretvalue = function(v) return SECRET[v] == true end
AETHER_FONT_DIR = "F-"
RANGE_INDICATOR = "\u{25CF}"
ACTIONBAR_HOTKEY_FONT_COLOR = { GetRGB = function() return 0.6, 0.6, 0.6 end }
local M = {}
M.__index = function(t,k) return M[k] or (type(k)=="string" and k:match("^%u") and function() end or nil) end
function New(kind) return setmetatable({kind=kind, shown=true, w=36, layer="OVERLAY", sub=0, pts={}, tcol={0.6,0.6,0.6}, col={1,1,1}}, M) end  -- the font's 0.6 gray, like NumberFontNormalSmallGray
function M.SetFont(s,f,size,flags) s.font=f; s.size=size; s.flags=flags; return true end
function M.SetText(s,t) s.text=t end
function M.GetText(s) return s.text end
function M.Show(s) s.shown=true end
function M.Hide(s) s.shown=false end
function M.SetShown(s,v) s.shown=v and true or false end
function M.IsShown(s) return s.shown end
function M.SetVertexColor(s,r,g,b) s.col={r,g,b} end
function M.GetVertexColor(s) return s.col[1], s.col[2], s.col[3] end
function M.SetTextColor(s,r,g,b) s.tcol={r,g,b} end
function M.SetAlpha(s,a) s.alpha=a end
function M.GetWidth(s) return s.w end
function M.SetWidth(s,w) s.w=w end
function M.SetHeight(s,h) s.h=h end
function M.GetDrawLayer(s) return s.layer, s.sub end
function M.SetDrawLayer(s,l,n) s.layer=l; s.sub=n end
function M.GetParent(s) return s.parent end
function M.ClearAllPoints(s) s.pts={} end
function M.SetPoint(s,...) table.insert(s.pts,{...}) end
function M.GetJustifyH() return "RIGHT" end
function M.GetJustifyV() return "TOP" end
function M.CreateFontString(s,_,layer) local f=New("fs"); f.layer=layer; f.sub=0; f.parent=s; return f end  -- no sublevel arg, like the game
hooksecurefunc = function(obj, name, fn)
    if type(obj)=="string" then local f=name; local o=_G[obj]; _G[obj]=function(...) o(...); f(...) end; return end
    local o=obj[name]; obj[name]=function(...) local r={o(...)}; fn(...); return table.unpack(r) end
end
REAL = {}   -- what a secret value really is (only Blizzard's own code may read it)
ActionButton_UpdateRangeIndicator = function(self, checksRange, inRange)
    if SECRET[checksRange] then checksRange = REAL[checksRange] end
    if SECRET[inRange] then inRange = REAL[inRange] end
    if checksRange and not inRange then self.HotKey:SetVertexColor(1, 0.1, 0.1)
    else self.HotKey:SetVertexColor(0.6, 0.6, 0.6) end
end
''')
src = open('/home/claude/brand/AetherBars/AetherBars.lua').read()
start = src.index('-- KEY NUMBERS'); end_ = src.index('local function StyleButton(button)')
L.execute('local db = { }\nDB = db\nlocal function IsSecret(v) return issecretvalue and issecretvalue(v) end\n' + src[start:end_]
          + '\nSetup = SetupKey; Hook = HookRangeKeys; Fit = FitKey')
L.execute('''
btn = New("button"); hk = New("fs"); hk.parent = btn; btn.HotKey = hk; hk.text = "1"
function btn:UpdateHotkeys() hk:SetHeight(10); hk:SetText(hk.text) end
Setup(btn, hk); Hook()
-- what you see: text color times vertex color
function col() return string.format("%.3f,%.3f,%.3f", hk.col[1]*hk.tcol[1], hk.col[2]*hk.tcol[2], hk.col[3]*hk.tcol[3]) end
''')
ok = 0; bad = 0
def check(name, cond):
    global ok, bad
    if cond: ok += 1
    else: bad += 1; print("FAIL", name)
ev = L.eval('function(c,i) ActionButton_UpdateRangeIndicator(btn,c,i) return col() end')
check("12pt thick", L.eval('hk.size') == 12 and L.eval('hk.flags') == "THICKOUTLINE")
check("room for 12pt", L.eval('hk.h') == 16 and L.eval('hk.w') == 32)
check("four halo copies, a layer under the number", L.eval('#btn.cleanKeyHalo') == 4 and L.eval('btn.cleanKeyHalo[1].layer') == "ARTWORK")
check("white right away, not the font's gray", L.eval('col()') == "0.940,0.940,0.940")
check("halo black, faint", L.eval('btn.cleanKeyHalo[1].tcol[1]') == 0 and abs(L.eval('btn.cleanKeyHalo[1].alpha') - 0.35) < 1e-9)
check("in range -> gold", ev(True, True) == "1.000,0.690,0.000")
check("out of range -> light red", ev(True, False) == "1.000,0.376,0.345")
check("no range check -> white", ev(False, False) == "0.940,0.940,0.940")
L.execute('ActionButton_UpdateRangeIndicator(btn, true, true); hk:SetVertexColor(1, 1, 1)')
check("Blizzard's recolor doesn't stick", L.eval('col()') == "1.000,0.690,0.000")
L.execute('hk:SetTextColor(0.6, 0.6, 0.6)')
check("font gray reset doesn't stick", L.eval('col()') == "1.000,0.690,0.000")
L.execute('hk:SetText("a-4")')
check("halo follows text", L.eval('btn.cleanKeyHalo[2].text') == "a-4" and L.eval('btn.cleanKeyHalo[2].shown'))
L.execute('hk:Hide()')
check("halo hides with number", not L.eval('btn.cleanKeyHalo[3].shown'))
L.execute('hk:Show()')
check("halo shows with number", L.eval('btn.cleanKeyHalo[3].shown'))
L.execute('btn:UpdateHotkeys()')
check("Blizzard resize undone", L.eval('hk.h') == 16)
# secret values: fall back to the color Blizzard just set
L.execute('S1, S2, S3 = {}, {}, {}; for _, v in ipairs({S1,S2,S3}) do SECRET[v] = true end; REAL[S1] = true; REAL[S2] = false; REAL[S3] = true')
check("secret, out of range -> light red", ev(L.eval('S1'), L.eval('S2')) == "1.000,0.376,0.345")
check("secret, in range -> white (can't tell gold)", ev(L.eval('S1'), L.eval('S3')) == "0.940,0.940,0.940")
# switch off: Blizzard's colors and 10pt come back, halo hidden
L.execute('DB.rangeKeys = false; AetherBars_RefreshKeys()')
check("off -> 10pt outline", L.eval('hk.size') == 10 and L.eval('hk.flags') == "OUTLINE")
check("off -> halo hidden", not L.eval('btn.cleanKeyHalo[1].shown'))
check("off -> Blizzard's dark red (gray x red)", ev(True, False) == "0.600,0.060,0.060")
L.execute('DB.rangeKeys = nil; AetherBars_RefreshKeys()')
check("back on -> 12pt", L.eval('hk.size') == 12 and L.eval('btn.cleanKeyHalo[1].shown'))
check("back on -> gold again", ev(True, True) == "1.000,0.690,0.000")
L.execute('hk:SetText(RANGE_INDICATOR)')
check("range dot keeps Blizzard's font", L.eval('hk.font') == "Fonts\\ARIALN.TTF" and L.eval('btn.cleanKeyHalo[1].font') == "Fonts\\ARIALN.TTF")
L.execute('hk:SetText("5")')
check("key back to Fira", L.eval('hk.font') == "F-Bold.ttf")
print(f"bars_keys_test: {ok}/{ok+bad} passed")
if bad: raise SystemExit(1)
