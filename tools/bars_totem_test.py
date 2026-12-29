# The totem bar (user Dec 29 07:32: "Mousse's totem bar cannot be moved"): left
# whole, in the pet bar's spot until it's dragged. Mousse's own saved numbers.
#   python3 bars_totem_test.py [AetherBars.lua]
import sys
from lupa.lua51 import LuaRuntime
P = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/brand/AetherBars/AetherBars.lua'
src = open(P).read()
c = LuaRuntime(); c.execute('function chk(s) assert(loadstring(s)) end'); c.eval('chk')(src)
h = open('/home/claude/tools/bars_trim_test.py').read(); h = h[:h.index("LayoutTrims(); UpdateFade()")].replace('from lupa import LuaRuntime', 'from lupa.lua51 import LuaRuntime').replace('/home/claude/brand/AetherBars/AetherBars.lua', P)
extra = r"""
hooksecurefunc = function(t, n, f) local o = t[n]; t[n] = function(...) o(...); f(...) end end
bar = New("Frame"); MultiCastActionBarFrame = bar; bar.shown = true; default = true; MOVES = 0
function bar.IsShown(s) return s.shown end
function bar.IsInDefaultPosition() return default end
function bar.ClearAllPoints() end
function bar.SetPoint(s, p, rel, rp, x, y) MOVES = MOVES + 1; s.l, s.b = x, y; for i = 1, 4 do _G["MultiCastSlotButton" .. i].l = x + 3 + (i - 1) * 38; _G["MultiCastSlotButton" .. i].b = y + 3 end end
for i = 1, 4 do local x = New("CheckButton"); _G["MultiCastSlotButton" .. i] = x; x.shown = i == 1; x.l, x.b = 0, 0 end
PetActionBar = New("Frame"); PetActionBar.shown = false
db.heldBars = {}; db.align = { PetActionBar = { 353.8, 105.7 }, MainActionBar = { 353.8, 9.7 }, MultiBarBottomRight = { 863.4, 57.7 }, MultiCastActionPage1 = { 815.4, 60.7 } }
db.alignUndo = { MultiBarBottomRight = { 815.4, 57.7 }, MultiCastActionPage1 = { 386.8, 52.7 } }
TOTEM.Mend()
bar:SetPoint("BOTTOMLEFT", nil, nil, 383.8, 49.7)             -- where Blizzard stacks it: on Action Bar 2
LayoutTrims()
local lt, tt = LayoutTrims, TOTEM; _G.LayoutTrims, _G.TOTEM = lt, tt
function blizzard() bar:SetPoint("BOTTOMLEFT", nil, nil, 383.8, 49.7) end
""" 
ns = {}; exec(h + "''' + " + repr(extra) + ")\n", ns); L = ns['L']; g, x = L.eval, L.execute; bad = 0
def expect(label, got, want):
    global bad; good = got == want; bad += not good; print(("ok   " if good else "FAIL ") + label + ("" if good else "   got %r, want %r" % (got, want)))
at = lambda: (round(g('bar.l') + 3, 1), round(g('bar.b') + 3, 1))
expect("the old Align is taken back: Action Bar 3 where it was, the buttons with their bar", (g('db.align.MultiBarBottomRight[1]'), g('db.align.MultiCastActionPage1'), g('db.align.MainActionBar[1]')), (815.4, None, 353.8))
expect("the totem bar goes where the pet bar goes", at(), (353.8, 105.7))
n = g('MOVES'); x('LayoutTrims(); LayoutTrims()'); expect("...and isn't moved again", g('MOVES'), n)
x('blizzard()'); expect("Blizzard restacks it: straight back", at(), (353.8, 105.7))
x('COMBAT = true; blizzard()'); expect("in combat: hands off", at(), (386.8, 52.7)); x('COMBAT = false; LayoutTrims()'); expect("...after it: back", at(), (353.8, 105.7))
x('PetActionBar.shown = true; LayoutTrims()'); expect("a pet bar showing: above it", at(), (353.8, 143.7)); x('PetActionBar.shown = false; LayoutTrims()')
x('TOTEM.editing = true; bar.isDragging = true; blizzard(); LayoutTrims()'); expect("being dragged in Edit Mode: hands off", at(), (386.8, 52.7))
x('bar:SetPoint("BOTTOMLEFT", nil, nil, 700, 400); bar.isDragging = false; default = false; TOTEM.editing = false; LayoutTrims()'); expect("dropped: it stays where you put it", at(), (703, 403))
x('default = true; LayoutTrims()'); expect("Reset To Default Position: back to the pet bar's spot", at(), (353.8, 105.7))
x('db.align, db.heldBars = {}, {}; blizzard(); LayoutTrims()'); expect("no pet bar spot known: Blizzard's place", at(), (386.8, 52.7))
x('MultiCastActionBarFrame = nil; LayoutTrims()'); expect("no totem bar (other classes): no error", True, True)
i = src.index('local function IsActionButton'); M = LuaRuntime(); M.execute(src[i:src.index('local function IsXPBar')].replace('local function', 'function', 1) + 'function B(n) return IsActionButton({ IsForbidden = function() return false end, IsObjectType = function() return true end, GetName = function() return n end, action = 1, icon = 1 }) end')
expect("totem buttons aren't a stray bar; others still count", (M.eval('B("MultiCastActionButton1")'), M.eval('B("OtherButton1")'), M.eval('B(nil)')), (False, True, True))
print("FAILED" if bad else "PASS"); sys.exit(bad)
