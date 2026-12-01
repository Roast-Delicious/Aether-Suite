# Tooltips in the Aether look (user, Dec 1 04:04, mock/tooltip_style.py A).
import lupa.lua51 as lupa, sys
L = lupa.LuaRuntime(unpack_returned_tuples=True)
src = open('rewards_cursor_test.py').read()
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
L.execute('AetherSkins_TooltipLook(false)')
check(gt.NineSlice.alpha == 1 and L.eval('AetherSkinsDB.tooltipLook') is False, "switched off: Blizzard's border back")
check(all(not k.shown for k in gt.kids.values() if k.tex and 'win_' in k.tex), "switched off: our panel hidden")
L.execute('AetherSkins_TooltipLook(true)')
check(gt.NineSlice.alpha == 0 and L.eval('AetherSkinsDB.tooltipLook') is None, "back on (nil = on)")
print("ALL OK" if ok else "FAILED"); sys.exit(0 if ok else 1)
