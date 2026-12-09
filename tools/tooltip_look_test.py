# Tooltips in the Aether look (user, Dec 1 04:04, mock/tooltip_style.py A).
import lupa.lua51 as lupa, sys
L = lupa.LuaRuntime(unpack_returned_tuples=True)
src = open('rewards_test.py').read()
L.execute(src[src.index("L.execute(r'''") + 14: src.index("''')")].replace("local M = {}", "M = {}", 1))
L.execute(r'''
function M.SetShown(s, v) s.shown = v and true or false end
function M.SetAlpha(s, a) s.alpha = a end
function M.SetTexCoord() end
function M.IsForbidden() return false end
function M.GetName(s) return s.name end
function M.GetUnit(s) return s.unitName, s.unit end
local function Tip(name)
  local t = New(UIParent); t.name = name; t.NineSlice = New(t); _G[name] = t
  _G[name .. "TextLeft1"] = New(t); return t
end
for _, n in ipairs({ "GameTooltip", "ItemRefTooltip", "ShoppingTooltip1", "ShoppingTooltip2" }) do Tip(n) end
REACT = 5; UnitReaction = function() return REACT end
''')
L.execute(open('/home/claude/brand/AetherSkins/AetherSkins_Tooltip.lua').read())
ok = True
def check(c, label):
    global ok; ok &= bool(c); print(("ok  " if c else "FAIL"), label)
gt = L.eval('GameTooltip')
check(gt.NineSlice.alpha == 0, "Blizzard's border faded out (alpha 0)")
check(len([k for k in gt.kids.values() if k.tex and 'win_round_fill' in k.tex]) == 4, "navy rounded panel built")
L.execute('GameTooltip.unitName, GameTooltip.unit = "Dotu Now", "mouseover"; GameTooltip.scripts.OnTooltipSetUnit(GameTooltip)')
c = L.eval('GameTooltipTextLeft1.color')
check(c and tuple(c.values()) == (1, 0.69, 0), "friendly name in Aether gold")
div = [k for k in gt.kids.values() if k.vc and tuple(round(v, 2) for v in k.vc.values()) == (1, 0.69, 0, 0.55)]
check(len(div) == 1 and div[0].shown, "gold line under the name")
L.execute('GameTooltip.scripts.OnTooltipCleared(GameTooltip)')
check(not div[0].shown, "line hidden when the tooltip is cleared (items next)")
L.execute('GameTooltipTextLeft1.color = {1,0,0}; REACT = 2; GameTooltip.scripts.OnTooltipSetUnit(GameTooltip)')
check(tuple(L.eval('GameTooltipTextLeft1.color').values()) == (1, 0, 0), "hostile name stays red")
# Dec 7 (option A): level in its difficulty color, players by faction
L.execute(r"""
function M.GetText(s) return s.text end
function M.NumLines(s) return s.lines or 1 end
for i = 2, 5 do _G["GameTooltipTextLeft" .. i] = New(GameTooltip) end
LEVEL = "Level"; FACTION_HORDE = "Horde"; FACTION_ALLIANCE = "Alliance"
LV = { player = 18 }; UnitLevel = function(u) return LV[u] end
ISPL = {}; UnitIsPlayer = function(u) return ISPL[u] or false end
FAC = {}; UnitFactionGroup = function(u) return FAC[u] end
function SHOW(u, lines)
  for i = 2, 5 do _G["GameTooltipTextLeft" .. i].text = nil; _G["GameTooltipTextLeft" .. i].color = nil end
  for i, t in ipairs(lines) do _G["GameTooltipTextLeft" .. (i + 1)].text = t end
  GameTooltip.lines = #lines + 1; GameTooltip.unit = u
  GameTooltip.scripts.OnTooltipSetUnit(GameTooltip)
end
""")
def col(i): c = L.eval('GameTooltipTextLeft%d.color' % i); return c and tuple(round(v, 2) for v in c.values())
def txt(i): return L.eval('GameTooltipTextLeft%d.text' % i)
cases = [(10, "ff8c8c8c", "gray: no experience (you 18, it 10)"), (14, "ff40bf40", "green: lower, still experience"),
         (17, "ffffb000", "Aether gold: within 2"), (21, "ffff8021", "orange: 3-4 above"),
         (23, "ffff2121", "red: 5+ above"), (-1, "ffff2121", "red: ?? level")]
for lvl, hexc, label in cases:
    L.execute('REACT = 2; LV.mouseover = %d; SHOW("mouseover", { "Level %s", "Humanoid" })' % (lvl, "??" if lvl < 0 else lvl))
    want = "|c%sLevel %s|r" % (hexc, "??" if lvl < 0 else lvl)
    check(txt(2) == want, "level " + label + "  (" + str(txt(2)) + ")")
check(txt(3) == "Humanoid" and col(3) is None, "the rest of the tooltip untouched")
L.execute('GameTooltip.scripts.OnTooltipSetUnit(GameTooltip)')
check(txt(2) == "|cffff2121Level ??|r", "applied twice: not colored twice")
L.execute('REACT = 2; LV.mouseover = 21; ISPL.mouseover = true; FAC.mouseover = "Horde"; SHOW("mouseover", { "<Blood of the Mountain>", "Level 21 Orc Warrior (Player)", "Horde" })')
check(col(1) == (0.88, 0.28, 0.28), "Horde player's name in Horde red")
check(txt(3) == "|cffff8021Level 21|r Orc Warrior (Player)", "only 'Level 21' colored on a one-line race/class")
check(col(4) == (0.88, 0.28, 0.28), "'Horde' line in Horde red")
check(txt(2) == "<Blood of the Mountain>" and col(2) is None, "guild line untouched")
L.execute('REACT = 5; LV.mouseover = 18; FAC.mouseover = "Alliance"; SHOW("mouseover", { "Level 18", "Night Elf Druid (Player)", "Alliance" })')
check(col(1) == (0.3, 0.65, 1) and col(4) == (0.3, 0.65, 1), "Alliance player: name and 'Alliance' in Aether blue")
L.execute('ISPL.mouseover = false; FAC.mouseover = nil; REACT = 5; SHOW("mouseover", { "Level 18", "Alliance" })')
check(tuple(L.eval('GameTooltipTextLeft1.color').values()) == (1, 0.69, 0) and col(3) is None, "an NPC: gold name, no faction coloring")
# Dec 9 (user 14:55-14:57): a player's class in the game's class color
L.execute('''
CLS = {}; UnitClass = function(u) local c = CLS[u]; if c then return c[1], c[2] end end
RAID_CLASS_COLORS = { MAGE = { r = 0.25, g = 0.78, b = 0.92 }, WARRIOR = { r = 0.78, g = 0.61, b = 0.43 },
                      DRUID = { r = 1, g = 0.49, b = 0.04 } }
''')
L.execute('REACT = 5; LV.mouseover = 60; ISPL.mouseover = true; FAC.mouseover = "Alliance"; CLS.mouseover = { "Mage", "MAGE" }; SHOW("mouseover", { "Nervous Energy", "Level 60 Gnome (Player)", "Mage", "Alliance" })')
check(col(4) == (0.25, 0.78, 0.92), "class on its own line ('Mage') in the mage color")
check(txt(2) == "Nervous Energy" and col(2) is None and col(5) == (0.3, 0.65, 1), "guild line untouched, 'Alliance' still blue")
L.execute('REACT = 2; LV.mouseover = 21; FAC.mouseover = "Horde"; CLS.mouseover = { "Warrior", "WARRIOR" }; SHOW("mouseover", { "<Blood of the Mountain>", "Level 21 Orc Warrior (Player)", "Horde" })')
check(txt(3) == "|cffff8021Level 21|r Orc |cffc79c6eWarrior|r (Player)", "class word on the level line colored too (" + str(txt(3)) + ")")
L.execute('REACT = 5; LV.mouseover = 18; FAC.mouseover = "Alliance"; CLS.mouseover = { "Druid", "DRUID" }; SHOW("mouseover", { "Level 18", "Night Elf Druid (Player)", "Alliance" })')
check(txt(3) == "Night Elf |cffff7d0aDruid|r (Player)", "class word on the race line colored (" + str(txt(3)) + ")")
L.execute('CLS.mouseover = { "Mage", "MAGE" }; SHOW("mouseover", { "<Mage Guild>", "Level 18 Gnome (Player)", "Alliance" })')
check(txt(2) == "<Mage Guild>", "a guild named after a class stays untouched")
L.execute('ISPL.mouseover = false; CLS.mouseover = { "Mage", "MAGE" }; SHOW("mouseover", { "Level 18", "Mage", "Alliance" })')
check(col(3) is None, "NPCs: no class color")
L.execute('ISPL.mouseover = true; RAID_CLASS_COLORS = nil; SHOW("mouseover", { "Level 18", "Mage", "Alliance" })')
check(col(3) is None, "no class colors known: left as is")
L.execute('AetherSkins_TooltipLook(false)')
check(gt.NineSlice.alpha == 1 and L.eval('AetherSkinsDB.tooltipLook') is False, "switched off: Blizzard's border back")
check(all(not k.shown for k in gt.kids.values() if k.tex and 'win_' in k.tex), "switched off: our panel hidden")
L.execute('AetherSkins_TooltipLook(true)')
check(gt.NineSlice.alpha == 0 and L.eval('AetherSkinsDB.tooltipLook') is None, "back on (nil = on)")
print("ALL OK" if ok else "FAILED"); sys.exit(0 if ok else 1)
