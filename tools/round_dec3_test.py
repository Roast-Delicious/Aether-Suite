# Dec 3 round: the secure Reload button (AetherHub), the corner grip that
# truly resizes list windows (AetherSkins Pass3), the equipped-item outline
# fitted to the Aether icon (AetherBars), Ledger windows on the normal layer.
import os, re, sys
from lupa import LuaRuntime
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
def src(p): return open(os.path.join(ROOT, p)).read()
fails = 0
def check(name, ok):
    global fails
    print(('ok   ' if ok else 'FAIL ') + name)
    if not ok: fails += 1

MOCK = r'''
local M = {}
M.__index = function(t,k) return M[k] or (type(k)=="string" and k:match("^%u") and function() end or nil) end
function New(kind, name) local f = setmetatable({kind=kind, name=name, shown=true, alpha=1, attr={}, scripts={}, hooks={}, l=0, b=0, w=100, h=100, scale=1}, M); return f end
function M.CreateTexture(s) local t = New("Texture"); return t end
function M.SetColorTexture(s,r,g,b,a) s.color={r,g,b,a} end
function M.SetPoint(s,a,rel,b,x,y) s.pt={a,rel,b,x,y} end
function M.ClearAllPoints(s) s.pt=nil end
function M.SetSize(s,w,h) s.w=w; s.h=h end
function M.SetWidth(s,w) s.w=w end
function M.SetHeight(s,h) s.h=h end
function M.GetWidth(s) return s.w end
function M.GetHeight(s) return s.h end
function M.GetLeft(s) return s.l end
function M.GetTop(s) return s.b + s.h end
function M.GetRect(s) return s.l, s.b, s.w, s.h end
function M.Show(s) s.shown=true; for _,f in ipairs(s.hooks.Show or {}) do f(s) end end
function M.Hide(s) s.shown=false; for _,f in ipairs(s.hooks.Hide or {}) do f(s) end end
function M.SetShown(s,v) s.shown=v and true or false end
function M.IsShown(s) return s.shown end
function M.IsVisible(s) return s.shown end
function M.SetAlpha(s,a) s.alpha=a; for _,f in ipairs(s.hooks.SetAlpha or {}) do f(s,a) end end
function M.SetScale(s,v) s.scale=v end
function M.SetTexture(s,f) s.file=f; for _,h in ipairs(s.hooks.SetTexture or {}) do h(s,f) end end
function M.SetAtlas(s,f) s.file=f; for _,h in ipairs(s.hooks.SetAtlas or {}) do h(s,f) end end
function M.GetScale(s) return s.scale end
function M.GetEffectiveScale(s) return s.scale end
function M.SetAttribute(s,k,v) s.attr[k]=v end
function M.SetScript(s,k,f) s.scripts[k]=f end
function M.HookScript(s,k,f) s.scripts[k]=f end
function M.GetName(s) return s.name end
function M.GetFrameLevel(s) return 1 end
function M.RegisterEvent(s,e) end
function M.SetText(s,t) s.text=t end
hooksecurefunc = function(obj, m, f) obj.hooks[m] = obj.hooks[m] or {}; table.insert(obj.hooks[m], f) end
CreateFrame = function(kind, name, parent, template) local f = New(kind, name); f.template = template; if name then _G[name]=f end; return f end
UIParent = New("Frame", "UIParent"); UIParent.w, UIParent.h = 2560, 1440
COMBAT = false
InCombatLockdown = function() return COMBAT end
GameTooltip = New("Frame")
CURSOR = {0, 0}
GetCursorPosition = function() return CURSOR[1], CURSOR[2] end
C_Timer = { After = function(t, f) f() end }
'''

# ---------------------------------------------------------------- Reload
L = LuaRuntime(unpack_returned_tuples=True)
L.execute(MOCK)
hub = src('AetherHub/AetherHub.lua')
a = hub.index('local reloadBtn, reloadOwner')
b = hub.index('function AetherHub_HideReload')
b = hub.index('\nend\n', b) + 5
L.execute('''
local function AetherButton(parent, name, small, template) return CreateFrame("Button", name, parent, template) end
local cf0 = CreateFrame
CreateFrame = function(kind, name, ...) local f = cf0(kind, name, ...); if not name then WATCH = f end; return f end
''' + hub[a:b] + '''
HUB = New("Frame", "AetherHubFrame"); HUB.l, HUB.b, HUB.w, HUB.h = 300, 200, 800, 600
AetherHub_ShowReload(HUB, "BOTTOMRIGHT", -24, 13)
B = AetherHubReloadButton
''')
B = L.eval('B')
check('reload button is a secure action button', 'SecureActionButtonTemplate' in B.template)
check('it runs the macro text /reload', B.attr['type'] == 'macro' and B.attr['macrotext'] == '/reload')
check('it is parented to UIParent, not the Hub', 'AetherButton(UIParent, "AetherHubReloadButton"' in src('AetherHub/AetherHub.lua'))
check('shown at the Hub footer corner', B.shown and B.pt[1] == 'BOTTOMRIGHT' and L.eval('B.pt[2] == UIParent') and abs(B.pt[4] - (300 + 800 - 24)) < 0.01 and abs(B.pt[5] - (200 + 13)) < 0.01)
L.execute('HUB.l = 500; WATCH.scripts.OnUpdate()')
check('follows the Hub when it moves', abs(B.pt[4] - (500 + 800 - 24)) < 0.01)
L.execute('WATCH.scripts.OnEvent(WATCH, "PLAYER_REGEN_DISABLED")')
check('hidden as combat starts', not B.shown)
L.execute('WATCH.scripts.OnEvent(WATCH, "PLAYER_REGEN_ENABLED")')
check('back when combat ends', B.shown)
L.execute('HUB.shown = false; WATCH.scripts.OnUpdate(); HUB.shown = true')
check('hidden while the Hub is hidden', not B.shown)
L.execute('WATCH.scripts.OnUpdate()')
L.execute('AetherHub_HideReload(HUB)')
check('hidden when the Hub closes', not B.shown)
L.execute('AetherHub_ShowReload(HUB, "BOTTOMRIGHT", -24, 13); COMBAT = true; B.shown = false; AetherHub_HideReload(HUB)')
check('never touched in combat (stays as it was)', not B.shown)
L.execute('COMBAT = true; B.shown = false; AetherHub_ShowReload(HUB, "BOTTOMRIGHT", -24, 13)')
check('not shown while in combat', not B.shown)
check('Hub footer: always there while the Hub is open', 'hub:HookScript("OnShow", hub.ShowReloadButton)' in hub and 'AetherHub_HideReload(hub)' in hub)

# ---------------------------------------------------------------- Grip
L = LuaRuntime(unpack_returned_tuples=True)
L.execute(MOCK)
p3 = src('AetherSkins/AetherSkins_Pass3.lua')
a = p3.index('local NO_GRIP')
b = p3.index('-- ------------------------------------------\n-- Wiring: after the second pass')
L.execute('''
local P3 = {}
local GOLD, WHITE = {1, 0.69, 0}, "w"
local function weak() return setmetatable({}, {__mode="k"}) end
local onceT = {}
local function Once(f, k) onceT[f] = onceT[f] or {}; if onceT[f][k] then return false end; onceT[f][k] = true; return true end
local function Tex(parent, layer, sub, file, c) return parent:CreateTexture() end
''' + p3[a:b] + '''
LFG = New("Frame", "PVEFrame"); LFG.l, LFG.b, LFG.w, LFG.h = 100, 300, 560, 430
CHAR = New("Frame", "CharacterFrame"); CHAR.w, CHAR.h = 380, 520
local grips = {}
local cf = CreateFrame
CreateFrame = function(...) local f = cf(...); grips[#grips + 1] = f; return f end
P3.Grip(LFG); GL = grips[#grips]
P3.Grip(CHAR); GC = grips[#grips]
GRIP = P3
''')
L.execute('CURSOR = {0, 0}; GL.scripts.OnMouseDown(GL, "LeftButton"); CURSOR = {120, -80}; GL.scripts.OnUpdate()')
lfg = L.eval('LFG')
check('list window: grip changes width and height', abs(lfg.w - 680) < 0.01 and abs(lfg.h - 510) < 0.01)
check('list window: text size untouched (scale stays 1)', lfg.scale == 1)
check('list window: size saved', L.eval('AetherSkinsDB.size.PVEFrame[1]') == 680)
L.execute('CURSOR = {-500, 500}; GL.scripts.OnUpdate()')
check('never smaller than Blizzard\'s own size', abs(lfg.w - 560) < 0.01 and abs(lfg.h - 430) < 0.01)
L.execute('CURSOR = {120, -80}; GL.scripts.OnUpdate(); GL.scripts.OnMouseUp(GL); LFG.w, LFG.h = 560, 430; LFG.scripts.OnShow()')
check('saved size comes back when it opens', abs(lfg.w - 680) < 0.01)
L.execute('COMBAT = true; GL.scripts.OnClick(); COMBAT = false')
check('not changed in combat', abs(lfg.w - 680) < 0.01)
L.execute('GL.scripts.OnClick()')
check('right-click: normal size', abs(lfg.w - 560) < 0.01 and L.eval('AetherSkinsDB.size.PVEFrame') is None)
L.execute('CURSOR = {0, 0}; GC.scripts.OnMouseDown(GC, "LeftButton"); CURSOR = {100, -100}; GC.scripts.OnUpdate()')
ch = L.eval('CHAR')
check('fixed panel: grip still scales', ch.scale > 1 and ch.w == 380)
L.execute('W = New("Frame", "AetherChatCopy"); W.aetherResize = true; AetherSkins_Grip(W)')
check('Aether windows can ask for the grip; aetherResize = true resizes', L.eval('AetherSkinsDB.size') is not None)
for f in ['AetherLedger/AetherLedger.lua', 'AetherLedger/AetherLedger_Tracker.lua', 'AetherLedger/AetherLedger_Travel.lua', 'AetherChat/AetherChat.lua', 'AetherCoords/AetherCoords.lua']:
    check('grip on ' + f, 'AetherSkins_Grip(' in src(f))

# ---------------------------------------------------------------- Ledger layer
led = src('AetherLedger/AetherLedger.lua')
check('direction suggestions on the normal window layer', 'notice:SetFrameStrata("MEDIUM")' in led and 'notice:SetToplevel(true)' in led)
check('no Ledger window always on top', 'FULLSCREEN_DIALOG' not in re.sub(r'--[^\n]*', '', src('AetherLedger/AetherLedger.lua') + src('AetherLedger/AetherLedger_Tracker.lua') + src('AetherLedger/AetherLedger_Travel.lua')))

# ---------------------------------------------------------------- Equipped outline
L = LuaRuntime(unpack_returned_tuples=True)
L.execute(MOCK)
bars = src('AetherBars/AetherBars.lua')
a = bars.index('    -- 5b) The green "equipped item" outline')
b = bars.index('    -- 6) Remove any other slot/background art')
L.execute('''
BTN = New("CheckButton", "ActionButton1"); ICON = New("Texture"); BORDER = New("Texture"); BTN.Border = BORDER; BORDER.shown = false
local function IsSecret() return false end
local M = getmetatable(New("x")); unpack = unpack or table.unpack
function M.GetVertexColor(s) return unpack(s.vc or {1, 1, 1, 1}) end
function M.IsObjectType(s, t) return s.kind == t end
function M.GetAlpha(s) return s.alpha end
function M.GetRegions(s) return unpack(s.regions or {}) end
function M.GetChildren(s) return unpack(s.children or {}) end
function Style(button, icon, name)
    local edge = { socket = {} }
''' + bars[a:b] + '''
end
Style(BTN, ICON, "ActionButton1")
''')
check('Blizzard\'s own outline art hidden', L.eval('BORDER.alpha') == 0)
check('no outline while nothing is equipped there', not L.eval('BTN.cleanEquipped[1].shown'))
L.execute('BORDER:Show()')
lines = L.eval('BTN.cleanEquipped')
check('equipped: four green lines shown', all(lines[i].shown for i in range(1, 5)))
check('lines sit on the icon edge', all(L.eval('BTN.cleanEquipped[%d].pt[2] == ICON' % i) for i in range(1, 5)) and lines[1].color[2] == 1)
L.execute('BORDER:SetAlpha(1)')
check('Blizzard turning its art back up stays hidden', L.eval('BORDER.alpha') == 0)
L.execute('BORDER:SetAtlas("UI-HUD-ActionBar-IconFrame-Border")')
check('Blizzard\'s border has no picture left (probe: its alpha came back to 0.5)', L.eval('BORDER.file') is None)
L.execute('BORDER:Hide()')
check('unequipped: outline gone', not any(lines[i].shown for i in range(1, 5)))

L.execute('''
BTN2 = New("CheckButton", "ActionButton2"); ICON2 = New("Texture"); B2 = New("Texture"); BTN2.Border = B2; B2.shown = false
GLOW = New("Texture"); GLOW.vc = {0, 1, 0, 0.35}
KID = New("Frame"); KGLOW = New("Texture"); KGLOW.vc = {0.1, 0.9, 0.2, 1}; KID.regions = { KGLOW }
GOLDT = New("Texture"); GOLDT.vc = {1, 0.69, 0, 1}
BTN2.regions = { GLOW, GOLDT, ICON2, B2 }; BTN2.children = { KID }
Style(BTN2, ICON2, "ActionButton2")
B2:Show()
''')
check('equipped: other green art on the button hidden too', L.eval('GLOW.alpha') == 0 and L.eval('KGLOW.alpha') == 0)
check('...but not other colors', L.eval('GOLDT.alpha') == 1)
L.execute('GLOW:SetAlpha(0.8)')
check('...and it stays hidden', L.eval('GLOW.alpha') == 0)
check('/cb probe exists', 'cmd == "probe"' in bars)

print('ALL PASSED' if not fails else '%d FAILED' % fails)
sys.exit(1 if fails else 0)
