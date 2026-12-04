# Flat bag-button art (AetherBars_Bags.lua, Dec 3 2026): which image each bag
# slot gets, the tiers, the reagent slot, on/off, and that every image exists.
# Also: AetherPack hides Blizzard's backpack count while its own is on.
import os, re, sys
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
M.__index = function(t,k) return M[k] or (type(k)=="string" and k:match("^%u") and function() end or nil) end
function New(kind, name) return setmetatable({kind=kind, name=name, shown=true, alpha=1}, M) end
function M.CreateTexture(s, n, layer, tmpl, sub) local t = New("Texture"); t.layer = layer; t.sub = sub; return t end
function M.SetTexture(s, f) s.file = f end
function M.Show(s) s.shown = true end
function M.Hide(s) s.shown = false end
function M.SetAllPoints(s, o) s.anchor = o end
function M.SetColorTexture(s, r, g, b, a) s.color = {r, g, b, a} end
function M.SetShown(s, v) s.shown = v and true or false end
function M.GetEffectiveScale() return 1 end
function M.GetName(s) return s.name end
function M.RegisterEvent(s, e) end
function M.SetScript(s, k, f) s[k] = f end
CreateFrame = function(kind, name) local f = New(kind, name); if name then _G[name] = f end; return f end
C_Timer = { After = function(t, f) f() end }
Enum = { BagIndex = { ReagentBag = 5 } }
BAGS = {}   -- bag id -> { id, slots, family, class, sub }
C_Container = {
  ContainerIDToInventoryID = function(bag) return 30 + bag end,
  GetContainerNumSlots = function(bag) if bag == 0 then return 16 end; return BAGS[bag] and BAGS[bag].slots or 0 end,
  GetContainerNumFreeSlots = function(bag) return 3, BAGS[bag] and BAGS[bag].family or 0 end,
}
GetInventoryItemID = function(unit, inv) local b = BAGS[inv - 30]; return b and b.id end
C_Item = { GetItemInfoInstant = function(id)
  for _, b in pairs(BAGS) do if b.id == id then return id, "", "", "", 0, b.class, b.sub end end end }
for _, n in ipairs({ "MainMenuBarBackpackButton", "CharacterBag0Slot", "CharacterBag1Slot",
    "CharacterBag2Slot", "CharacterBag3Slot", "CharacterReagentBag0Slot" }) do
  local b = New("Button", n); _G[n] = b; b.cleanIcon = New("Texture")
end
AetherBarsDB = {}
'''

L = LuaRuntime(unpack_returned_tuples=True)
L.execute(MOCK)
L.execute(src('AetherBars/AetherBars_Bags.lua'))
G = L.globals()

def art(bag):
    r = G.AetherBars_BagArtFor(bag)
    return r[0] if isinstance(r, tuple) else r

def setbag(bag, id, slots, family=0, cls=1, sub=0):
    L.execute('BAGS[%d] = { id = %d, slots = %d, family = %d, class = %d, sub = %d }' % (bag, id, slots, family, cls, sub))

# tiers
for slots, t in ((6, 1), (7, 1), (8, 2), (10, 2), (12, 3), (14, 3), (18, 3), (20, 4), (28, 4)):
    check('tier %d slots -> %d bags' % (slots, t), G.AetherBars_BagTier(slots) == t)
check('backpack is always the backpack', art(0) == 'backpack')
check('empty slot -> nothing', art(1) is None)
setbag(1, 4500, 16)
check('16-slot plain bag -> bag_3', art(1) == 'bag_3')
setbag(2, 4501, 6)
check('6-slot bag -> bag_1', art(2) == 'bag_1')
setbag(3, 4502, 12, family=32)
check('herb family -> herb_3', art(3) == 'herb_3')
setbag(3, 4502, 20, family=0, cls=1, sub=3)
check('enchanting by subclass (no family) -> enchant_4', art(3) == 'enchant_4')
setbag(4, 4503, 16, family=1, cls=11, sub=2)
check('quiver family -> quiver_3', art(4) == 'quiver_3')
setbag(4, 4503, 8, family=2, cls=11, sub=3)
check('ammo pouch -> ammo_2', art(4) == 'ammo_2')
setbag(4, 4503, 10, family=4)
check('soul bag -> soul_2', art(4) == 'soul_2')
setbag(4, 4503, 14, family=128)
check('engineering -> engineer_3', art(4) == 'engineer_3')
setbag(4, 4503, 14, family=1024)
check('mining -> mining_3', art(4) == 'mining_3')
setbag(4, 4503, 14, family=8)
check('leatherworking (no art of its own) -> plain bag_3', art(4) == 'bag_3')
setbag(5, 4504, 12)
check('reagent slot -> reagent_3', art(5) == 'reagent_3')
setbag(5, 4504, 12, family=4)
check('soul bag in the reagent slot stays soul_3', art(5) == 'soul_3')
setbag(2, 4505, 10)
L.execute('AetherBars_AlchemyBags[4505] = true')
check('listed alchemy bag -> alchemy_2', art(2) == 'alchemy_2')

# the textures on the buttons
L.execute('BAGS[5] = nil')
G.AetherBars_UpdateBagArt()
b1 = G.CharacterBag0Slot.aetherBagArt
check('bag 1 art shown, path in AetherHub/Media/bags',
      b1 is not None and b1.shown and b1.file == 'Interface\\AddOns\\AetherHub\\Media\\bags\\bag_3')
check('art drawn over the icon (ARTWORK 6, on the cropped icon)',
      b1.layer == 'ARTWORK' and b1.sub == 6 and L.eval('CharacterBag0Slot.aetherBagArt.anchor == CharacterBag0Slot.cleanIcon'))
check('blue outline: 4 lines, Aether blue, above the art, shown with it',
      L.eval('#CharacterBag0Slot.aetherBagLines') == 4 and L.eval('CharacterBag0Slot.aetherBagLines[1].shown')
      and L.eval('CharacterBag0Slot.aetherBagLines[1].sub') == 7 and L.eval('CharacterBag0Slot.aetherBagLines[1].color[3]') == 1)
check('backpack art shown', G.MainMenuBarBackpackButton.aetherBagArt.file.endswith('backpack'))
check('empty reagent slot: no art made', G.CharacterReagentBag0Slot.aetherBagArt is None)
L.execute('BAGS[1] = nil'); G.AetherBars_UpdateBagArt()
check('bag removed -> art and outline hidden', not G.CharacterBag0Slot.aetherBagArt.shown
      and not L.eval('CharacterBag0Slot.aetherBagLines[1].shown'))
out = []
G.AetherBars_BagArtCommand('off', lambda s: out.append(s))
check('/cb bags off -> saved false, all art hidden', G.AetherBarsDB.bagArt is False and
      not G.MainMenuBarBackpackButton.aetherBagArt.shown and not G.CharacterBag1Slot.aetherBagArt.shown)
G.AetherBars_BagArtCommand('on', lambda s: out.append(s))
check('/cb bags on -> setting cleared (nil = on), art back', G.AetherBarsDB.bagArt is None and
      G.CharacterBag1Slot.aetherBagArt.shown)
out.clear(); G.AetherBars_BagArtCommand('probe', lambda s: out.append(s))
check('probe prints one line per slot', len(out) == 6 and any('-> alchemy_2' in s for s in out))

# every image the Lua can ask for exists
media = os.path.join(ROOT, 'AetherHub', 'Media', 'bags')
names = ['backpack'] + ['%s_%d' % (k, t) for k in ('bag', 'reagent', 'alchemy', 'herb', 'enchant', 'engineer',
                                                   'mining', 'soul', 'quiver', 'ammo') for t in (1, 2, 3, 4)]
missing = [n for n in names if not os.path.exists(os.path.join(media, n + '.tga'))]
check('all %d bag images exist' % len(names), not missing)

# wiring
check('toc loads AetherBars_Bags.lua', 'AetherBars_Bags.lua' in src('AetherBars/AetherBars.toc'))
check('/cb bags routed', 'AetherBars_BagArtCommand(val, Print)' in src('AetherBars/AetherBars.lua'))
check('Hub switch', 'Flat Aether art on the bag buttons' in src('AetherHub/AetherHub_Pages.lua')
      and '"bags " .. (v and "on" or "off")' in src('AetherHub/AetherHub_Pages.lua'))
pk = src('AetherPack/AetherPack.lua')
# Dec 3 (1.6.10): every other text on the backpack button hides (and stays
# hidden) while our count shows. Run the real UpdateBackpackCount on a mock.
fn = pk[pk.index('local backpackText'):pk.index('-- ==========================================', pk.index('local backpackText'))]
P = LuaRuntime(unpack_returned_tuples=True)
P.execute(r"""
local M = {}; M.__index = M
function New(k) return setmetatable({kind = k, alpha = 1, regions = {}}, M) end
function M.CreateFontString(s) local f = New("FontString"); s.regions[#s.regions + 1] = f; return f end
function M.GetRegions(s) return unpack(s.regions) end
function M.IsObjectType(s, k) return s.kind == k end
function M.SetAlpha(s, a) s.alpha = a end
function M.SetPoint() end
function M.SetText(s, t) s.text = t end
function M.SetTextColor() end
function M.Show(s) s.shown = true end
function M.Hide(s) s.shown = false end
function hooksecurefunc(t, k, f) local o = t[k]; t[k] = function(...) local r = o(...); f(...); return r end end
MainMenuBarBackpackButton = New("Button")
BLIZZ = MainMenuBarBackpackButton:CreateFontString()     -- Forever's "(18)", whatever its name
ICON = New("Texture"); table.insert(MainMenuBarBackpackButton.regions, ICON)
db = { backpackCount = true }
function Stats() return { bagTotal = 20, bagUsed = 5 } end
function FillColor() return 1, 1, 1 end
""")
P.execute(fn + "\nUpdate = UpdateBackpackCount\nfunction BT() return backpackText end")
P.execute('Update()')
check("backpack: Blizzard's count hidden while ours shows", P.eval('BLIZZ.alpha') == 0 and P.eval('BT().shown') and P.eval('BT().text') == 15)
P.execute('BLIZZ:SetAlpha(1)')
check("backpack: Blizzard setting its count's alpha again is undone at once", P.eval('BLIZZ.alpha') == 0)
check("backpack: our own count and the icon untouched", P.eval('BT().alpha') == 1 and P.eval('ICON.alpha') == 1)
P.execute('db.backpackCount = false; Update()')
check("backpack: ours off -> Blizzard's count back (and stays settable)", P.eval('BLIZZ.alpha') == 1 and not P.eval('BT().shown')
      and (P.execute('BLIZZ:SetAlpha(0.5)') or P.eval('BLIZZ.alpha') == 0.5))

print('%d failed' % fails)
sys.exit(1 if fails else 0)
