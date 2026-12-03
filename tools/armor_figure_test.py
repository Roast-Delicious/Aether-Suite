# AetherSkins_Armor.lua against a small mock: picks your race/sex figure,
# lights damaged (gold) and broken (red) pieces from GetInventoryAlertStatus,
# shapes the weapons by item type, steps Blizzard's figure aside, and the
# "only when something needs repair" switch.
import lupa.lua51 as l, sys, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
L = l.LuaRuntime(unpack_returned_tuples=True)
L.execute(r'''
local M = {}
local function new(kind, name)
  local o = { kind = kind, name = name, shown = true, alpha = 1, regs = {}, kids = {}, scripts = {}, points = {}, w = 0, h = 0, masks = {} }
  if name then _G[name] = o end
  return setmetatable(o, { __index = function(t, k) local v = M[k]; if v then return v end
    if type(k) == "string" and k:match("^%u") then return function() end end end })
end
function M.CreateTexture(s, _, layer, _, sub) local t = new("Texture"); t.layer, t.sub, t.parent = layer, sub, s; s.regs[#s.regs+1] = t; return t end
function M.CreateMaskTexture(s) local t = new("MaskTexture"); t.parent = s; return t end
function M.AddMaskTexture(s, m) s.masks[#s.masks+1] = m end
function M.SetTexture(s, x) s.texture = x end
function M.SetVertexColor(s, r, g, b, a) s.vc = {r, g, b} end
function M.SetAlpha(s, a) s.alpha = a end
function M.Show(s) s.shown = true end
function M.Hide(s) s.shown = false end
function M.IsShown(s) return s.shown end
function M.SetShown(s, v) s.shown = v and true or false end
function M.SetSize(s, w, h) s.w, s.h = w, h end
function M.GetWidth(s) return s.w end
function M.SetPoint(s, ...) s.points[#s.points+1] = {...} end
function M.ClearAllPoints(s) s.points = {} end
function M.SetScript(s, k, f) s.scripts[k] = f end
function M.HookScript(s, k, f) s.scripts[k] = f end
function M.SetTexCoord(s, ...) s.tc = {...} end
function M.SetDrawLayer(s, layer, sub) s.layer, s.sub = layer, sub end
function M.RegisterForClicks() end
function M.EnableMouse(s, v) s.mouse = v end
function M.RegisterEvent() end
function M.GetEffectiveScale(s) return s.scale or 1 end
function M.GetFrameLevel(s) return s.level or 1 end
function M.SetFrameLevel(s, v) s.level = v end
function M.GetLeft(s) return s.l end
function M.GetBottom(s) return s.b end
function M.GetCenter(s) return s.cx, s.cy end
FRAMES = {}
function CreateFrame(kind, name, parent) local f = new(kind, name); f.parent = parent; if parent then parent.kids[#parent.kids+1] = f end; FRAMES[#FRAMES+1] = f; return f end
UIParent = new("Frame", "UIParent")
-- a 1440p-like layout: minimap at the top right, the pills under it
Minimap = new("Frame", "Minimap"); Minimap.w = 280; Minimap.cx, Minimap.cy = 2240, 1220
AetherSkinsZonePill = new("Frame", "AetherSkinsZonePill"); AetherSkinsZonePill.l, AetherSkinsZonePill.b = 2145, 1000
COORDS = new("Frame", "COORDS"); COORDS.l, COORDS.b = 2185, 1035
function AetherCoords_MiniUnderMap() return COORDS end
DurabilityFrame = new("Frame", "DurabilityFrame")
C_Timer = { After = function(_, f) f() end, NewTicker = function(_, f) return { Cancel = function() end } end }
NOW = 0; function GetTime() return NOW end
RACE, SEX = "Troll", 2
function UnitRace() return RACE, RACE end
function UnitSex() return SEX end
function strlower(s) return string.lower(s) end
ALERT = {}
function GetInventoryAlertStatus(i) return ALERT[i] or 0 end
ITEMS = {}
function GetInventoryItemID(_, slot) return ITEMS[slot] and slot or nil end
function GetItemInfoInstant(id) local it = ITEMS[id]; return id, nil, nil, it.loc, nil, it.class, it.sub end
function GetInventoryItemDurability(slot) return 50, 100 end
GameTooltip = new("Frame", "GameTooltip"); LINES = {}
function GameTooltip.AddDoubleLine(_, a, b, ...) LINES[#LINES+1] = a .. "=" .. b end
function GameTooltip.AddLine(_, a) LINES[#LINES+1] = a end
''')
L.execute(open('../AetherSkins/AetherSkins_ArmorData.lua').read())
L.execute(open('../AetherSkins/AetherSkins_Armor.lua').read())
ok = True
def expect(name, got, want):
    global ok
    good = got == want
    ok = ok and good
    print(("ok   " if good else "FAIL ") + name, got if good else (got, "want", want))

L.execute('ALERT = { [7] = 1 }; AetherSkins_ArmorUpdate()')
A = 'AetherSkinsArmor'
expect("shown (worn wrists), Blizzard's figure faded", (L.eval(A + '.shown'), L.eval('DurabilityFrame.alpha')), (True, 0))
L.execute('''function FIND(pat, shownOnly) local out = {}
  for _, r in ipairs(AetherSkinsArmor.regs) do
    if r.texture and tostring(r.texture):find(pat) and (not shownOnly or r.shown) then out[#out+1] = r end
  end; return out end''')
expect("male troll figure, drawn in the BORDER layer", (L.eval('#FIND("fig_trollmale$")'), L.eval('FIND("fig_trollmale$")[1].layer')), (1, "BORDER"))
expect("everything on one frame (no child frames but the hover button)", L.eval('#AetherSkinsArmor.kids'), 1)
L.execute('ALERT = {}; AetherSkins_ArmorUpdate()')
expect("nothing burns (and nothing shows) when all is fine", (L.eval('AetherSkinsArmor.burning'), L.eval(A + '.shown')), (None, False))
L.execute('RACE, SEX = "Scourge", 3; AetherSkins_ArmorUpdate()')
expect("female undead figure (Scourge)", L.eval('#FIND("fig_scourgefemale$")'), 1)
L.execute('RACE = "SkyborneHighOrder"; AetherSkins_ArmorUpdate()')
expect("a Skyborne race file finds the Skyborne figure", L.eval('#FIND("fig_skybornefemale$")'), 1)
L.execute('RACE = "Pandaren"; AetherSkins_ArmorUpdate()')
expect("an unknown race falls back to human", L.eval('#FIND("fig_humanfemale$")'), 1)
# damaged helmet + boots (gold), broken gloves (red, the fuller book)
L.execute('RACE, SEX = "Troll", 2; ALERT = { [1] = 1, [6] = 1, [8] = 2 }')
# log in: the event frame (the one with an OnEvent script and no name)
L.execute('for _, f in ipairs(FRAMES) do if f.scripts.OnEvent and not f.name then f.scripts.OnEvent(f, "PLAYER_ENTERING_WORLD") end end')
expect("the helmet and boots play their books in gold", (L.eval('#FIND("fb_trollmale_head$", true)'), L.eval('#FIND("fb_trollmale_feet$", true)'),
       [round(v, 2) for v in L.eval('FIND("fb_trollmale_head$", true)[1].vc').values()]), (2, 2, [1, 0.69, 0]))
expect("broken gloves play the fuller book in red", (L.eval('#FIND("fb_trollmale_hands_b$", true)'), [round(v, 2) for v in L.eval('FIND("fb_trollmale_hands_b$", true)[1].vc').values()]), (2, [0.86, 0.06, 0.08]))
expect("their flames in the ARTWORK layer, over the body", L.eval('FIND("fb_trollmale_head$", true)[1].layer'), "ARTWORK")
L.execute('AetherSkinsArmor.scripts.OnUpdate(AetherSkinsArmor, 1.3)')
tc = L.eval('FIND("fb_trollmale_head$", true)[1].tc')
expect("the book plays: a cell of the 8x4 atlas", tc is not None and round(L.eval('FIND("fb_trollmale_head$", true)[1].tc[2]') - L.eval('FIND("fb_trollmale_head$", true)[1].tc[1]'), 3) < 0.126, True)
a1 = L.eval('FIND("fb_trollmale_head$", true)[1].alpha'); a2 = L.eval('FIND("fb_trollmale_head$", true)[2].alpha')
expect("this frame and the next, cross-faded", round(a1 + a2, 3), 1.0)
h1 = L.eval('FIND("fb_trollmale_head$", true)[1].tc[1]'); f1 = L.eval('FIND("fb_trollmale_feet$", true)[1].tc[1]')
expect("pieces start at different places in their loops", h1 != f1, True)
expect("no flare at login", L.eval('#FIND("_f$", true)'), 0)
# the chest turns damaged: it flares, then settles
L.execute('NOW = 100; ALERT = { [1] = 1, [3] = 1, [6] = 1, [8] = 2 }; AetherSkins_ArmorUpdate()')
expect("the chest just turned damaged: it flares", L.eval('#FIND("fb_trollmale_chest_f$", true)'), 2)
L.execute('NOW = 101; AetherSkinsArmor.scripts.OnUpdate(AetherSkinsArmor, 1)')
expect("mid-flare it's showing", L.eval('FIND("fb_trollmale_chest_f$", true)[1].alpha + FIND("fb_trollmale_chest_f$", true)[2].alpha') > 0.3, True)
L.execute('NOW = 102.5; AetherSkinsArmor.scripts.OnUpdate(AetherSkinsArmor, 1)')
expect("after 2 s it's gone (the chest keeps burning)", (L.eval('#FIND("fb_trollmale_chest_f$", true)'), L.eval('#FIND("fb_trollmale_chest$", true)')), (0, 2))
L.execute('NOW = 103; ALERT = { [1] = 1, [3] = 1, [6] = 1, [8] = 2 }; AetherSkins_ArmorUpdate()')
expect("no change, no flare", L.eval('#FIND("_f$", true)'), 0)
L.execute('NOW = 104; ALERT = { [1] = 2, [3] = 1, [6] = 1, [8] = 2 }; AetherSkins_ArmorUpdate()')
expect("damaged to broken flares too", L.eval('#FIND("fb_trollmale_head_f$", true)'), 2)
# weapons by type
L.execute('ALERT = { [9] = 2 }; ITEMS = { [16] = { class = 2, sub = 10 }, [17] = { class = 4, sub = 6, loc = "INVTYPE_SHIELD" }, [18] = { class = 2, sub = 18 } }; AetherSkins_ArmorUpdate()')
expect("staff beside, shield in hand, crossbow on the back", (L.eval('#FIND("wp_staff$", true)'), L.eval('#FIND("wp_shield$", true)'), L.eval('#FIND("wp_crossbow$", true)')), (1, 1, 1))
expect("the crossbow behind the body, staff and shield in front", (L.eval('FIND("wp_crossbow$")[1].layer'), L.eval('FIND("wp_staff$")[1].layer'), L.eval('FIND("wp_shield$")[1].layer')), ("BACKGROUND", "OVERLAY", "OVERLAY"))
expect("a broken staff burns red (its fuller book)", [round(v, 2) for v in L.eval('FIND("fb_w_staff_b$", true)[1].vc').values()], [0.86, 0.06, 0.08])
L.execute('ALERT = { [11] = 1 }; ITEMS = { [16] = { class = 2, sub = 7 }, [17] = { class = 2, sub = 15 }, [18] = { class = 2, sub = 19 } }; AetherSkins_ArmorUpdate()')
expect("one-hand sword, off hand dagger, wand", (L.eval('#FIND("wp_sword$", true)'), L.eval('#FIND("wp_offdagger$", true)'), L.eval('#FIND("wp_wand$", true)')), (1, 1, 1))
expect("the wand is in front of the body, at the hip, and its flames too", (L.eval('FIND("wp_wand$")[1].layer'), L.eval('FIND("fb_w_wand$", true)[1].layer')), ("OVERLAY", "OVERLAY"))
# by default only while something needs repair (user Dec 3 02:55)
L.execute('ALERT = {}; AetherSkins_ArmorUpdate()')
expect("default: hidden while all is fine", (L.eval(A + '.shown'), L.eval('AetherSkinsDB and AetherSkinsDB.armorAlways')), (False, None))
L.execute('ALERT = { [5] = 1 }; AetherSkins_ArmorUpdate()')
expect("... and up when the chest is damaged", L.eval(A + '.shown'), True)
L.execute('ALERT = {}; AetherSkins_ArmorFigure(nil, true)')
expect("'keep it up': shown with nothing to repair", (L.eval(A + '.shown'), L.eval('AetherSkinsDB.armorAlways')), (True, True))
L.execute('AetherSkins_ArmorFigure(nil, false)')
expect("back to the default (nil)", (L.eval(A + '.shown'), L.eval('AetherSkinsDB.armorAlways')), (False, None))
# hover and click
L.execute('ALERT = { [5] = 1 }; AetherSkins_ArmorUpdate(); LINES = {}; AetherSkinsArmor.hit.scripts.OnEnter(AetherSkinsArmor.hit)')
expect("hover lists the pieces", L.eval('LINES[1]') == "Armor" and L.eval('LINES[2]') == "Head=50%", True)
expect("... and says a click opens your character", L.eval('LINES[#LINES]'), "Click: open your character")
L.execute('OPENED = nil; function ToggleCharacter(w) OPENED = w end; AetherSkinsArmor.hit.scripts.OnClick(AetherSkinsArmor.hit)')
expect("clicking opens the character pane", L.eval('OPENED'), "PaperDollFrame")
# off: Blizzard's figure back
L.execute('AetherSkins_ArmorFigure(false)')
expect("off: hidden, Blizzard's back, saved", (L.eval(A + '.shown'), L.eval('DurabilityFrame.alpha'), L.eval('AetherSkinsDB.armorFigure')), (False, 1, False))
L.execute('ALERT = { [1] = 2 }; AetherSkins_ArmorFigure(true)')
expect("on again (nil = on)", (L.eval(A + '.shown'), L.eval('AetherSkinsDB.armorFigure')), (True, None))
# placed left of both pills, clear of the minimap's ring and glow (user Dec 3 02:50)
L.execute('ITEMS = {}; AetherSkins_ArmorUpdate()')
pt = L.eval('AetherSkinsArmor.points[1]')
F = L.eval('AetherSkinsArmor.w'); fd = L.eval('AetherSkins_ArmorData.figures.trollmale')
left, top = pt[4], pt[5]
bright, btop, bbot = left + fd['right'] * F, top - fd['top'] * F, top - fd['bottom'] * F
import math
expect("body height 1.05 minimap radii (size B)", round((btop - bbot) / 140, 2), 1.05)
expect("right edge at least 8 px left of both pills", bright <= 2145 - 8 + 0.01, True)
expect("feet at or below the zone pill's bottom, never above", bbot <= 1000 + 0.01, True)
expect("its top-right corner clear of the ring and glow", math.hypot(2240 - bright, 1220 - btop) >= 1.12 * 140 - 0.01, True)
L.execute('ITEMS = { [16] = { class = 2, sub = 6 } }; AetherSkins_ArmorUpdate()')
pt2 = L.eval('AetherSkinsArmor.points[1]')
expect("a tall polearm pushes it further left if it must", pt2[4] <= pt[4], True)

expect("only the body takes the mouse", (L.eval(A + '.mouse'), L.eval(A + '.hit.mouse'), L.eval(A + '.hit.w') < L.eval(A + '.w')), (False, True, True))
# every art file the data names exists
import re
data = open('../AetherSkins/AetherSkins_ArmorData.lua').read()
missing = []
P8 = ['head', 'shoulders', 'chest', 'waist', 'legs', 'feet', 'wrists', 'hands']
for k in re.findall(r'^  (\w+) = \{ top', data, re.M):
    for f in ['fig_' + k] + ['fb_%s_%s%s' % (k, p, s) for p in P8 for s in ('', '_b', '_f')]:
        if not os.path.exists('../AetherHub/Media/armor/' + f + '.tga'): missing.append(f)
for k in re.findall(r'^  (\w+) = \{ kind', data, re.M):
    for f in ('wp_' + k, 'fb_w_' + k, 'fb_w_' + k + '_b', 'fb_w_' + k + '_f'):
        if not os.path.exists('../AetherHub/Media/armor/' + f + '.tga'): missing.append(f)
expect("18 figures in the data, each with books and flares for 8 pieces", (len(re.findall(r'^  (\w+) = \{ top', data, re.M)), data.count('flares = {')), (18, 18))
expect("every art file is there", missing, [])
print("PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
