# Flat micro menu (AetherBars_Micro.lua, Dec 3 2026): tiles, glyphs, the
# portrait kept, Blizzard's pictures faded but pips/latency kept, pressed and
# disabled looks, on/off, probe, wiring, and every glyph image exists.
import os, sys
from lupa.lua51 import LuaRuntime
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
def src(p): return open(os.path.join(ROOT, p)).read()
fails = 0
def check(name, ok):
    global fails
    print(('ok   ' if ok else 'FAIL ') + name)
    if not ok: fails += 1

MOCK = r'''
local M = {}
M.__index = M
function New(kind, name, parent) local o = setmetatable({kind=kind, name=name, shown=true, alpha=1, regions={}, hooks={}, parent=parent}, M)
  if name then _G[name] = o end; return o end
function M.CreateTexture(s, n, layer, tmpl, sub) local t = New("Texture", n, s); t.layer = layer; t.sub = sub
  s.regions[#s.regions + 1] = t; return t end
function M.GetRegions(s) return unpack(s.regions) end
function M.IsObjectType(s, k) return s.kind == k end
function M.SetTexture(s, f) s.file = f end
function M.SetColorTexture(s, r, g, b, a) s.color = {r, g, b, a} end
function M.SetAlpha(s, a) s.alpha = a end
function M.GetAlpha(s) return s.alpha end
function M.Show(s) s.shown = true end
function M.Hide(s) s.shown = false end
function M.SetShown(s, v) s.shown = v and true or false end
function M.SetAllPoints(s, o) s.anchor = o end
function M.ClearAllPoints(s) s.points = {} end
function M.SetPoint(s, ...) s.points = s.points or {}; s.points[#s.points + 1] = {...} end
function M.SetSize(s, w, h) s.w, s.h = w, h end
function M.SetHeight(s, h) s.h = h end
function M.SetWidth(s, w) s.w = w end
function M.GetWidth(s) return s.w or 28 end
function M.GetHeight(s) return s.h or 36 end
function M.GetName(s) return s.name end
function M.GetEffectiveScale() return 1 end
function M.SetFrameLevel(s, l) s.level = l end
function M.GetFrameLevel(s) return 3 end
function M.EnableMouse() end
function M.SetDrawLayer(s, l, sub) s.layer, s.sub = l, sub end
function M.GetHitRectInsets(s) return 0, 0, 18, 0 end
function M.HookScript(s, k, f) s.hooks[k] = f end
function M.IsEnabled(s) return not s.disabled end
function M.GetButtonState(s) return s.state or "NORMAL" end
function M.SetButtonState(s, st) s.state = st end
function M.RegisterEvent() end
function M.GetChildren(s) return unpack(s.children or {}) end
function M.RegisterUnitEvent(s, e, u) s.events = s.events or {}; s.events[e] = u end
function M.SetUnit(s, u) s.unit = u end
function M.SetPortraitZoom(s, z) s.zoom = z end
function M.SetScript(s, k, f) s[k] = f end
CreateFrame = function(kind, name, parent) return New(kind, name, parent) end
function hooksecurefunc(t, k, f) local o = t[k]; t[k] = function(...) local r = o(...); f(...); return r end end
function wipe(t) for k in pairs(t) do t[k] = nil end end
UnitExists = function() return true end
C_Timer = { After = function(t, f) f() end, NewTicker = function() return {} end }
MICRO_BUTTONS = { "CharacterMicroButton", "ProfessionMicroButton", "SpellbookMicroButton", "TalentMicroButton",
  "AchievementMicroButton", "QuestLogMicroButton", "GuildMicroButton", "LFDMicroButton",
  "CollectionsMicroButton", "MainMenuMicroButton", "HelpMicroButton", "EJMicroButton", "LegacyMicroButton" }
for _, n in ipairs(MICRO_BUTTONS) do
  local b = New("Button", n)
  b.normal = b:CreateTexture(n .. "NormalTexture", "ARTWORK")
  b.Flash = b:CreateTexture(n .. "Flash", "OVERLAY")
  b.aetherEdge = b:CreateTexture(nil, "BACKGROUND", nil, -8)
  b.aetherEdge.socket = b:CreateTexture(nil, "BACKGROUND", nil, -7)
  b.aetherEdge.lines = { b:CreateTexture(nil, "BACKGROUND") }
end
MicroMenu = New("Frame", "MicroMenu"); MicroMenu.children = { New("Button", "ForeverNewMicroButton") }
ForeverNewMicroButton.normal = ForeverNewMicroButton:CreateTexture(nil, "ARTWORK")
MicroButtonPortrait = CharacterMicroButton:CreateTexture("MicroButtonPortrait", "OVERLAY")
MainMenuBarPerformanceBar = MainMenuMicroButton:CreateTexture("MainMenuBarPerformanceBar", "OVERLAY")
AetherBarsDB = {}
'''

L = LuaRuntime(unpack_returned_tuples=True)
L.execute(MOCK)
L.execute(src('AetherBars/AetherBars_Bags.lua'))   # AetherBars_Outline lives there
L.execute(src('AetherBars/AetherBars_Micro.lua'))
G = L.globals()
E = L.eval
G.ev = None
L.execute('AetherBars_UpdateMicroArt()')

KINDS = {'ProfessionMicroButton': 'prof', 'SpellbookMicroButton': 'book', 'TalentMicroButton': 'talents',
         'AchievementMicroButton': 'achieve', 'QuestLogMicroButton': 'quest', 'GuildMicroButton': 'guild',
         'LFDMicroButton': 'lfg', 'CollectionsMicroButton': 'collect', 'MainMenuMicroButton': 'menu',
         'HelpMicroButton': 'shop', 'LegacyMicroButton': 'achieve'}
ok = all(E('%s.aetherMicro.glyph.file' % n) == 'Interface\\AddOns\\AetherHub\\Media\\micro\\' + k for n, k in KINDS.items())
check("each button gets its glyph (Help = Shop, Forever's Legacy = shield)", ok)
check('glyphs shown, gold art over the navy fill (ARTWORK 5 over -7)',
      E('QuestLogMicroButton.aetherMicro.glyph.shown') and E('QuestLogMicroButton.aetherMicro.glyph.sub') == 5
      and E('QuestLogMicroButton.aetherMicro.fill.sub') == -7)
check('navy fill', E('QuestLogMicroButton.aetherMicro.fill.color[3]') == 0.29)
check('blue outline, 4 lines on top (ARTWORK 7)', E('#QuestLogMicroButton.aetherMicro.lines') == 4
      and E('QuestLogMicroButton.aetherMicro.lines[1].sub') == 7 and E('QuestLogMicroButton.aetherMicro.lines[2].color[3]') == 1)
check('tile covers only the clickable part (hit rect top inset 18)',
      E('QuestLogMicroButton.aetherMicro.tile.points[1][4]') == 0 and E('QuestLogMicroButton.aetherMicro.tile.points[1][5]') == -18)
check("Blizzard's picture faded", E('QuestLogMicroButton.normal.alpha') == 0)
check("Blizzard's glowing icon copy (Flash) faded too: it hid our glyph on pip buttons",
      E('AchievementMicroButton.Flash.alpha') == 0 and E('HelpMicroButton.Flash.alpha') == 0)
L.execute('AchievementMicroButton.NotificationOverlay = AchievementMicroButton:CreateTexture("AchievementMicroButtonNotification", "OVERLAY")')
L.execute('AetherBars_UpdateMicroArt()')
check('notification pip kept', E('AchievementMicroButton.NotificationOverlay.alpha') == 1)
check('latency bar kept', E('MainMenuBarPerformanceBar.alpha') == 1)
check("AetherBars' older socket and edge faded", E('QuestLogMicroButton.aetherEdge.alpha') == 0
      and E('QuestLogMicroButton.aetherEdge.socket.alpha') == 0 and E('QuestLogMicroButton.aetherEdge.lines[1].alpha') == 0)
check('portrait: no glyph, outline and tile', E('CharacterMicroButton.aetherMicro.glyph') is None
      and E('CharacterMicroButton.aetherMicro.lines[1].shown'))
check('portrait: live 3D head of the player, framed to fit, over the tile', E('CharacterMicroButton.aetherMicro.head.unit') == 'player'
      and abs(E('CharacterMicroButton.aetherMicro.head.zoom') - 0.62) < 1e-9 and E('CharacterMicroButton.aetherMicro.head.shown')
      and E('CharacterMicroButton.aetherMicro.head.points[1][2] == CharacterMicroButton.aetherMicro.tile')
      and E('CharacterMicroButton.aetherMicro.head.points[1][4]') == 1)
check('head redraws when your look changes', E('CharacterMicroButton.aetherMicro.head.events.UNIT_MODEL_CHANGED') == 'player'
      and E('CharacterMicroButton.aetherMicro.head.events.UNIT_PORTRAIT_UPDATE') == 'player')
check('flat portrait faded under the head', E('MicroButtonPortrait.alpha') == 0)
check('portrait button frame faded', E('CharacterMicroButton.normal.alpha') == 0)
check("unknown button keeps Blizzard's look", E('EJMicroButton.aetherMicro') is None
      and E('EJMicroButton.normal.alpha') == 1)
L.execute('QuestLogMicroButton.normal:SetAlpha(1)')
check("Blizzard setting a faded picture's alpha again (hover/click) is undone at once",
      E('QuestLogMicroButton.normal.alpha') == 0)
L.execute('QuestLogMicroButton.pushedNew = QuestLogMicroButton:CreateTexture(nil, "ARTWORK"); QuestLogMicroButton.hooks.OnMouseDown()')
check('a picture Blizzard adds on click is faded on the click itself', E('QuestLogMicroButton.pushedNew.alpha') == 0)
L.execute('QuestLogMicroButton.hooks.OnMouseUp()')
L.execute('CharacterMicroButton.aetherMicro.head.zoom = 0; CharacterMicroButton.aetherMicro.head.OnModelLoaded(CharacterMicroButton.aetherMicro.head)')
check('portrait zoom set again once the model has loaded (1.16.1 showed the whole body)',
      abs(E('CharacterMicroButton.aetherMicro.head.zoom') - 0.62) < 1e-9)
check('glyph square = tile width', E('QuestLogMicroButton.aetherMicro.glyph.w') == 28)

L.execute('QuestLogMicroButton:SetButtonState("PUSHED")')
check('pressed / window open: lighter tile, glyph 1 px down-right',
      E('QuestLogMicroButton.aetherMicro.fill.color[3]') == 0.42 and E('QuestLogMicroButton.aetherMicro.glyph.points[1][4]') == 1
      and E('QuestLogMicroButton.aetherMicro.glyph.points[1][5]') == -1)
L.execute('QuestLogMicroButton:SetButtonState("NORMAL")')
check('released: back to navy, centered', E('QuestLogMicroButton.aetherMicro.fill.color[3]') == 0.29
      and E('QuestLogMicroButton.aetherMicro.glyph.points[1][4]') == 0)
L.execute('GuildMicroButton.disabled = true; AetherBars_UpdateMicroButton(GuildMicroButton)')
check('disabled button: glyph dimmed', E('GuildMicroButton.aetherMicro.glyph.alpha') == 0.35)

out = []
G.AetherBars_MicroArtCommand('off', lambda s: out.append(s))
check('/cb micro off: saved false, ours hidden, Blizzard back', G.AetherBarsDB.microArt is False
      and not E('QuestLogMicroButton.aetherMicro.glyph.shown') and not E('QuestLogMicroButton.aetherMicro.lines[1].shown')
      and E('QuestLogMicroButton.normal.alpha') == 1 and E('QuestLogMicroButton.aetherEdge.alpha') == 1
      and (L.execute('QuestLogMicroButton.normal:SetAlpha(1)') or E('QuestLogMicroButton.normal.alpha') == 1)
      and not E('CharacterMicroButton.aetherMicro.head.shown') and E('MicroButtonPortrait.alpha') == 1)
G.AetherBars_MicroArtCommand('on', lambda s: out.append(s))
check('/cb micro on: setting cleared, flat again', G.AetherBarsDB.microArt is None
      and E('QuestLogMicroButton.aetherMicro.glyph.shown') and E('QuestLogMicroButton.normal.alpha') == 0)
out.clear(); G.AetherBars_MicroArtCommand('probe', lambda s: out.append(s))
check('probe: one line per button, incl. unknown micro-menu buttons', len(out) == 14
      and any("ForeverNewMicroButton -> Blizzard's look" in s for s in out) and any('QuestLogMicroButton -> quest' in s for s in out)
      and any("EJMicroButton -> Blizzard's look" in s for s in out))

media = os.path.join(ROOT, 'AetherHub', 'Media', 'micro')
missing = [k for k in KINDS.values() if not os.path.exists(os.path.join(media, k + '.tga'))]
check('all glyph images exist', not missing)
toc = src('AetherBars/AetherBars.toc')
check('toc: Micro loads after Bags (needs AetherBars_Outline)',
      'AetherBars_Micro.lua' in toc and toc.index('AetherBars_Bags.lua') < toc.index('AetherBars_Micro.lua'))
check('/cb micro routed', 'AetherBars_MicroArtCommand(val, Print)' in src('AetherBars/AetherBars.lua'))
pg = src('AetherHub/AetherHub_Pages.lua')
check('Hub switch, beside the bag-art switch', 'Aether look for the game menu buttons' in pg and '"micro " .. (v and "on" or "off")' in pg)

print('%d failed' % fails)
sys.exit(1 if fails else 0)
