# Dec 7 (AetherSkins 1.22.0): grips show more, never bigger text. The macro
# window and its icon picker resize; their grids get more columns and the
# macro window's lower half moves down with the bottom edge. Fixed panels get
# no grip, and old saved scales are dropped once. Icon pickers get the
# Aether look (no title strip).
import os, sys
from lupa import LuaRuntime
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'round_dec3_test.py')).read()
MOCK = src.split("MOCK = r'''")[1].split("'''")[0]
ROOT = os.path.join(HERE, '..')
def rd(p): return open(os.path.join(ROOT, p)).read()
fails = 0
def check(name, ok):
    global fails
    print(('ok   ' if ok else 'FAIL ') + name)
    if not ok: fails += 1

L = LuaRuntime(unpack_returned_tuples=True)
L.execute(MOCK)
p3 = rd('AetherSkins/AetherSkins_Pass3.lua')
a = p3.index('local NO_GRIP')
b = p3.index('-- ------------------------------------------\n-- Wiring: after the second pass')
# load the slice first, then the scenario (the slice defines Grip on P3)
L.execute('''
local P3 = {}
_G.P3 = P3
local GOLD, WHITE = {1, 0.69, 0}, "w"
local function weak() return setmetatable({}, {__mode="k"}) end
local function T(o, k) return type(o) == "table" and rawget(o, k) or nil end
local onceT = {}
local function Once(f, k) onceT[f] = onceT[f] or {}; if onceT[f][k] then return false end; onceT[f][k] = true; return true end
local function Tex(parent, layer, sub, file, c) return parent:CreateTexture() end
''' + p3[a:b])
L.execute('''
function NewSel(stride, padH)
  local s = New("Frame"); s.base = stride; s.updates = 0; s.initialized = true
  s.ScrollBox = New("Frame"); local view = { stride = stride }
  function view.SetStride(v, n) v.stride = n end
  s.ScrollBox.GetView = function() return view end; s.view = view
  s.SetCustomStride = function(self, n) self.customStride = n end
  s.GetStride = function(self) return self.customStride or self.base end
  s.GetButtonWidth = function() return 36 end
  s.GetPadding = function() return 5, 5, 5, 5, padH, padH end
  s.UpdateSelections = function(self) self.updates = self.updates + 1 end
  return s
end
MacroFrame = New("Frame", "MacroFrame"); MacroFrame.l, MacroFrame.b, MacroFrame.w, MacroFrame.h = 100, 300, 338, 424
MacroFrame.MacroSelector = NewSel(6, 13); MacroFrame.MacroSelector.w, MacroFrame.MacroSelector.h = 319, 146
for _, n in ipairs({"MacroHorizontalBarLeft", "MacroFrameSelectedMacroBackground"}) do _G[n] = New("Texture", n) end
MacroFrameTextBackground = New("Frame", "MacroFrameTextBackground"); MacroFrameTextBackground.w = 322
for _, n in ipairs({"MacroFrameScrollFrame", "MacroFrameText", "MacroFrameTextButton"}) do _G[n] = New("Frame", n); _G[n].w = 286 end
UIPanelWindows = { MacroFrame = {} }
MacroPopupFrame = New("Frame", "MacroPopupFrame"); MacroPopupFrame.l, MacroPopupFrame.b, MacroPopupFrame.w, MacroPopupFrame.h = 438, 229, 525, 495
MacroPopupFrame.IconSelector = NewSel(10, 10)
MacroPopupFrame.BorderBox = New("Frame"); MacroPopupFrame.BorderBox.IconDragArea = New("Frame")
MacroPopupFrame.pt = {"TOPLEFT", MacroFrame, "TOPRIGHT", 0, 5}
CHAR = New("Frame", "CharacterFrame"); CHAR.w, CHAR.h = 380, 520
GRIPS = {}; local grips = GRIPS
local cf = CreateFrame
CreateFrame = function(...) local f = cf(...); grips[#grips + 1] = f; return f end
P3.Grip(MacroFrame); GM = grips[#grips]
P3.Grip(MacroPopupFrame); GP = grips[#grips]
NG = #grips; P3.Grip(CHAR); CHARGRIP = #grips > NG
AetherSkinsDB = AetherSkinsDB or {}; AetherSkinsDB.scale = { CharacterFrame = 1.3 }
''')
E = L.eval
check("fixed panel (Character): no grip", E('CHARGRIP') is False)
# drag the macro window 98 wider (2 more columns of 36+13) and 120 taller
L.execute('CURSOR = {0, 0}; GM.scripts.OnMouseDown(GM, "LeftButton"); CURSOR = {98, -120}; GM.scripts.OnUpdate(); GM.scripts.OnMouseUp(GM)')
check("macro window: bigger box, text size untouched", E('MacroFrame.w') == 436 and E('MacroFrame.h') == 544 and E('MacroFrame.scale') == 1)
check("macro slots take the room", E('MacroFrame.MacroSelector.w') == 417 and E('MacroFrame.MacroSelector.h') == 266)
check("two more macro columns (6 -> 8), grid refreshed", E('MacroFrame.MacroSelector.customStride') == 8 and E('MacroFrame.MacroSelector.view.stride') == 8 and E('MacroFrame.MacroSelector.updates') >= 1)
check("selected macro and its text move down with the bottom", E('MacroFrameSelectedMacroBackground.pt[5]') == -338 and E('MacroHorizontalBarLeft.pt[5]') == -330)
check("the box behind the macro text moves and widens with it (user Dec 7 06:56)", E('MacroFrameTextBackground.pt[5]') == -409 and E('MacroFrameTextBackground.w') == 420)
check("macro text box gets the new width", E('MacroFrameScrollFrame.w') == 384 and E('MacroFrameText.w') == 384 and E('MacroFrameTextButton.w') == 384)
check("Blizzard places the macro window itself (not re-anchored)", E('MacroFrame.pt') is None)
check("size saved", E('AetherSkinsDB.size.MacroFrame[1]') == 436)
L.execute('GM.scripts.OnClick()')
check("right-click: back to Blizzard's size, 6 columns, parts back in place",
      E('MacroFrame.w') == 338 and E('MacroFrame.MacroSelector.customStride') == 6 and E('MacroFrameSelectedMacroBackground.pt[5]') == -218 and E('MacroFrameText.w') == 286 and E('MacroFrameTextBackground.pt[5]') == -289)
# icon picker: 140 wider = 3 more columns of 36+10
L.execute('CURSOR = {0, 0}; GP.scripts.OnMouseDown(GP, "LeftButton"); CURSOR = {140, -100}; GP.scripts.OnUpdate(); GP.scripts.OnMouseUp(GP)')
check("icon picker: bigger, more icons per row (10 -> 13)", E('MacroPopupFrame.w') == 665 and E('MacroPopupFrame.IconSelector.customStride') == 13)
check("icon grid takes the room", E('MacroPopupFrame.IconSelector.w') == 634 and E('MacroPopupFrame.IconSelector.h') == 461)
check("icon picker stays hung on the macro window", E('MacroPopupFrame.pt[2] == MacroFrame'))
L.execute('FR = New("Frame", "FriendsFrame"); FR.l, FR.b, FR.w, FR.h = 0, 300, 338, 424; P3.Grip(FR); GF = GRIPS[#GRIPS]')
L.execute('CURSOR = {0, 0}; GF.scripts.OnMouseDown(GF, "LeftButton"); CURSOR = {150, -200}; GF.scripts.OnUpdate(); GF.scripts.OnMouseUp(GF)')
check("Friends: taller only (fixed columns)", E('FR.w') == 338 and E('FR.h') == 624 and E('FR.scale') == 1)
L.execute('P3.RetireScales()')
check("old scales dropped once", E('next(AetherSkinsDB.scale)') is None and E('AetherSkinsDB.scalesRetired') is True)
L.execute('AetherSkinsDB.scale.X = 1.2; P3.RetireScales()')
check("...only once", E('AetherSkinsDB.scale.X') == 1.2)
# icon picker look (Windows.lua)
w = rd('AetherSkins/AetherSkins_Windows.lua')
check("icon pickers count as windows", 'if IsIconPopup(f) then return true end' in w and '"MacroPopupFrame"' in w)
check("icon picker: Blizzard border art faded, name box styled, no title strip", 'Frame(f, popup)' in w and 'IconSelectorPopupNameMiddle' in w and 'if not noStrip and AetherHub_B3Strip' in w)
print("ALL OK" if not fails else "%d FAILED" % fails)
sys.exit(fails)
