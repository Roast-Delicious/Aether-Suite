# Herbs and veins say what skill they need (user, Jan 2 05:32; AetherPathfinder_Find.lua).
import os, sys, lupa.lua51 as l
s = open(os.path.join(os.path.dirname(os.path.realpath(__file__)), '..', 'AetherPathfinder', 'AetherPathfinder_Find.lua')).read()
L = l.LuaRuntime(unpack_returned_tuples=True); x = L.execute; g = L.eval; ok = True
def expect(name, got, want):
    global ok; good = got == want; ok &= good; print(("ok   " if good else "FAIL ") + name + ("" if good else "   got %r, want %r" % (got, want)))
x("""SK = { { "Professions", true }, { "Herbalism", nil, nil, 155, 0, 0 }, { "Fishing", nil, nil, 204, 0, 0 } }
GetNumSkillLines = function() return #SK end; GetSkillLineInfo = function(i) return unpack(SK[i]) end
Minimap, WORLD, BAG = {}, {}, {}; AetherPathfinder_FindTest = {}; AetherPathfinderDB = {}; POST = {}
Enum = { TooltipDataType = { MinimapMouseover = 21, Object = 6 } }; TooltipDataProcessor = { AddTooltipPostCall = function(k, f) POST[k] = f end }
AetherPathfinder_OverTheWorld = function(t) return t.owner == WORLD end
LINES, H = {}, {}; GameTooltip = { GetName = function() return "GT" end, NumLines = function() return #LINES end, GetOwner = function(t) return t.owner end, Show = function() SHOWN = (SHOWN or 0) + 1 end,
  GetItem = function() return ITEM end, GetUnit = function() end, HookScript = function(_, k, f) H[k] = f end,
  AddLine = function(_, t, r, gg, b) LINES[#LINES + 1] = t; COL = ("%.2f %.2f %.2f"):format(r, gg, b); _G["GTTextLeft" .. #LINES] = { GetText = function() return t end } end }
function TIP(owner, ...) LINES = {}; GameTooltip.owner = owner; COL = nil; for _, t in ipairs({ ... }) do GameTooltip:AddLine(t, 1, 1, 1) end; COL = nil end
function SHOW(owner, ...) TIP(owner, ...); H.OnShow(GameTooltip); return table.concat(LINES, " / ") end""")
x(s[s.index("-- ---------- what a herb or an ore vein needs"):])
expect("his shot: Bruiseweed on the minimap", (g('SHOW(Minimap, "Bruiseweed")'), g('COL')), ("Bruiseweed / Herbalism 100 (you: 155)", "1.00 0.69 0.00"))
n = g('#LINES'); x('for i = 1, 20 do H.OnUpdate(GameTooltip, .1) end'); expect("...once, however long it's up", g('#LINES'), n)
x('TIP(Minimap, "Kingsblood"); H.OnUpdate(GameTooltip, .2)'); expect("...the mouse on the next dot, the tooltip never hidden: that one's", g('table.concat(LINES, " / ")'), "Kingsblood / Herbalism 125 (you: 155)")
for herb, need, c, what in (("Fadeleaf", 160, "1.00 0.33 0.33", "red: not yet"), ("Liferoot", 150, "1.00 0.50 0.25", "orange"), ("Briarthorn", 70, "0.25 0.75 0.25", "green"), ("Mageroyal", 50, "0.60 0.62 0.68", "gray")):
    expect(what, (g('SHOW(WORLD, "%s")' % herb), g('COL')), ("%s / Herbalism %d (you: 155)" % (herb, need), c))
expect("icons and colors in the name, two dots at once", g(r'SHOW(Minimap, "|TInterface\\x:0|t |cffffffffBruiseweed|r\nBriarthorn")').split(" / ")[1:], ["Bruiseweed: Herbalism 100 (you: 155)", "Briarthorn: Herbalism 70 (you: 155)"])
expect("the herb in your bags: an item, left alone", g('SHOW(BAG, "Bruiseweed")'), "Bruiseweed")
expect("a vein without Mining: left alone", g('SHOW(Minimap, "Tin Vein")'), "Tin Vein")
x('SK[4] = { "Mining", nil, nil, 120, 0, 5 }'); expect("with Mining, gear counted", (g('SHOW(WORLD, "Iron Deposit")'), g('COL')), ("Iron Deposit / Mining 125 (you: 125)", "1.00 0.50 0.25"))
expect("ooze on it: the same vein", g('SHOW(WORLD, "Ooze Covered Silver Vein")').split(" / ")[1], "Mining 75 (you: 125)")
x('TIP(Minimap, "Tin Vein"); POST[21](GameTooltip)'); expect("the game's own tooltip call adds it too", g('#LINES'), 2)
x('AetherPathfinderDB.nodeSkill = false'); expect("switched off", g('SHOW(Minimap, "Bruiseweed")'), "Bruiseweed"); x('AetherPathfinderDB = {}')
x('issecretvalue = function() return true end'); expect("text the game hides: left alone", g('SHOW(Minimap, "Bruiseweed")'), "Bruiseweed")
print("PASS" if ok else "FAILED"); sys.exit(0 if ok else 1)
