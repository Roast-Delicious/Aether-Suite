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
function M.EnableMouse(s, v) s.mouse = v end
function M.RegisterEvent() end
function M.GetEffectiveScale(s) return s.scale or 1 end
function M.GetFrameLevel(s) return s.level or 1 end
function M.SetFrameLevel(s, v) s.level = v end
function M.GetLeft(s) return s.l end
function M.GetBottom(s) return s.b end
function M.GetCenter(s) return s.cx, s.cy end
function CreateFrame(kind, name, parent) local f = new(kind, name); f.parent = parent; if parent then parent.kids[#parent.kids+1] = f end; return f end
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
fig = L.eval('(function() for _, r in ipairs(' + A + '.regs) do end; local art; for k, v in pairs(' + A + ') do end; return nil end)()')
# the figure texture: find it among the art frame's regions
L.execute('''function FIND(pat) local out = {}
  local function walk(o, seen) if type(o) ~= "table" or seen[o] then return end; seen[o] = true
    if o.kind == "Texture" and o.texture and tostring(o.texture):find(pat) then out[#out+1] = o end
    if o.kind == "MaskTexture" and o.texture and tostring(o.texture):find(pat) then out[#out+1] = o end
    for k, v in pairs(o) do if type(v) == "table" and k ~= "parent" then walk(v, seen) end end end
  walk(AetherSkinsArmor, {}); return out end''')
expect("male troll figure", L.eval('#FIND("fig_trollmale$")'), 1)
expect("eight flame masks for it", L.eval('#FIND("fz_trollmale_")'), 8)
L.execute('ALERT = {}; AetherSkins_ArmorUpdate()')
expect("nothing burns (and nothing shows) when all is fine", (L.eval('AetherSkinsArmor.burning'), L.eval(A + '.shown')), (None, False))
L.execute('RACE, SEX = "Scourge", 3; AetherSkins_ArmorUpdate()')
expect("female undead figure (Scourge)", L.eval('#FIND("fig_scourgefemale$")'), 1)
L.execute('RACE = "SkyborneHighOrder"; AetherSkins_ArmorUpdate()')
expect("a Skyborne race file finds the Skyborne figure", L.eval('#FIND("fig_skybornefemale$")'), 1)
L.execute('RACE = "Pandaren"; AetherSkins_ArmorUpdate()')
expect("an unknown race falls back to human", L.eval('#FIND("fig_humanfemale$")'), 1)
# damaged helmet + boots (gold), broken gloves (red)
L.execute('RACE, SEX = "Troll", 2; ALERT = { [1] = 1, [6] = 1, [8] = 2 }; AetherSkins_ArmorUpdate()')
L.execute('''function LIT() local out = {}
  for _, m in ipairs(FIND("fz_trollmale_")) do
    local key = m.texture:match("_(%a+)$")
    for _, t in ipairs(FIND("\\\\flame$")) do
      if t.masks[1] == m and t.shown then out[key] = t.vc; break end
    end
  end; return out end''')
lit = L.eval('LIT()')
keys = sorted(lit.keys())
expect("head, feet and hands burn", keys, ['feet', 'hands', 'head'])
expect("damaged burns gold, broken red", ([round(v, 2) for v in lit['head'].values()], [round(v, 2) for v in lit['hands'].values()]), ([1, 0.69, 0], [0.86, 0.06, 0.08]))
expect("flames rise while something burns", L.eval('AetherSkinsArmor.burning ~= nil'), True)
L.execute('AetherSkinsArmor.scripts.OnUpdate(AetherSkinsArmor, 2)')
expect("the noise scrolls on the burning pieces", L.eval('(function() for _, t in ipairs(FIND("\\\\flame$")) do if t.shown and t.tc then return true end end end)()'), True)
# weapons by type
L.execute('ITEMS = { [16] = { class = 2, sub = 10 }, [17] = { class = 4, sub = 6, loc = "INVTYPE_SHIELD" }, [18] = { class = 2, sub = 18 } }; AetherSkins_ArmorUpdate()')
expect("staff beside, shield in hand, crossbow on the back", (L.eval('#FIND("wp_staff$")'), L.eval('#FIND("wp_shield$")'), L.eval('#FIND("wp_crossbow$")')), (1, 1, 1))
expect("the crossbow's frame is under the figure's", L.eval('FIND("wp_crossbow$")[1].parent.level') < L.eval('FIND("fig_")[1].parent.level'), True)
L.execute('ITEMS = { [16] = { class = 2, sub = 7 }, [17] = { class = 2, sub = 15 }, [18] = { class = 2, sub = 19 } }; AetherSkins_ArmorUpdate()')
expect("one-hand sword, off hand dagger, wand", (L.eval('#FIND("wp_sword$")'), L.eval('#FIND("wp_offdagger$")'), L.eval('#FIND("wp_wand$")')), (1, 1, 1))
expect("the wand's frame is over the figure's (at the hip)", L.eval('FIND("wp_wand$")[1].parent.level') > L.eval('FIND("fig_")[1].parent.level'), True)
L.execute('ALERT = { [9] = 2 }; AetherSkins_ArmorUpdate()')
expect("a broken main hand burns red", L.eval('(function() for _, t in ipairs(FIND("\\\\flame$")) do if t.shown then return t.vc[1] end end end)()'), 0.86)
# by default only while something needs repair (user Dec 3 02:55)
L.execute('ALERT = {}; AetherSkins_ArmorUpdate()')
expect("default: hidden while all is fine", (L.eval(A + '.shown'), L.eval('AetherSkinsDB and AetherSkinsDB.armorAlways')), (False, None))
L.execute('ALERT = { [5] = 1 }; AetherSkins_ArmorUpdate()')
expect("... and up when the chest is damaged", L.eval(A + '.shown'), True)
L.execute('ALERT = {}; AetherSkins_ArmorFigure(nil, true)')
expect("'keep it up': shown with nothing to repair", (L.eval(A + '.shown'), L.eval('AetherSkinsDB.armorAlways')), (True, True))
L.execute('AetherSkins_ArmorFigure(nil, false)')
expect("back to the default (nil)", (L.eval(A + '.shown'), L.eval('AetherSkinsDB.armorAlways')), (False, None))
# hover
L.execute('LINES = {}; AetherSkinsArmor.hit.scripts.OnEnter(AetherSkinsArmor.hit)')
expect("hover lists the pieces", L.eval('LINES[1]') == "Armor" and L.eval('LINES[2]') == "Head=50%", True)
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
expect("body height 0.78 minimap radii", round((btop - bbot) / 140, 2), 0.78)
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
for k in re.findall(r'^  (\w+) = \{ top', data, re.M):
    for f in ['fig_' + k] + ['fz_%s_%s' % (k, p) for p in ['head', 'shoulders', 'chest', 'waist', 'legs', 'feet', 'wrists', 'hands']]:
        if not os.path.exists('../AetherHub/Media/armor/' + f + '.tga'): missing.append(f)
for k in re.findall(r'^  (\w+) = \{ kind', data, re.M):
    for f in ('wp_' + k, 'wz_' + k):
        if not os.path.exists('../AetherHub/Media/armor/' + f + '.tga'): missing.append(f)
expect("18 figures in the data", len(re.findall(r'^  (\w+) = \{ top', data, re.M)), 18)
expect("every art file is there", missing, [])
print("PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
