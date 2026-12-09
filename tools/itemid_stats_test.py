# Key stats in item tooltips (user Nov 27: B = Equip lines keep green;
# tooltips only; class list + per-character ticks in the Hub).
import lupa.lua51 as l
L = l.LuaRuntime(unpack_returned_tuples=True)
L.execute(r'''
function wipe(t) for k in pairs(t) do t[k] = nil end return t end
UnitName=function() return "Soup" end; GetRealmName=function() return "Delicious" end
UnitClass=function() return "Hunter","HUNTER",3 end
local function Tex() local t={shown=true}; t.SetTexture=function(s,x) s.tex=x end; t.SetVertexColor=function() end
  t.SetSize=function(s,w,h) s.w=w end; t.ClearAllPoints=function() end; t.SetPoint=function(s,a,b,c,x) s.x=x end
  t.Show=function(s) s.shown=true end; t.Hide=function(s) s.shown=false end; return t end
TIP={ texs={} }
TIP.GetName=function() return "GameTooltip" end
TIP.CreateTexture=function(s) local t=Tex(); s.texs[#s.texs+1]=t; return t end
TIP.HookScript=function() end
LINES={}
function SetLines(list)
  LINES=list; TIP.NumLines=function() return #LINES end
  for i,txt in ipairs(list) do
    local fs={text=txt, color={1,1,1}}
    fs.GetText=function(s) return s.text end; fs.IsShown=function() return true end
    fs.SetTextColor=function(s,r,g,b) s.color={r,g,b} end
    fs.GetFont=function() return "f", 12 end; fs.GetStringWidth=function() return 80 end
    _G["GameTooltipTextLeft"..i]=fs
  end
end
GameTooltip=TIP
''')
L.execute(open('/home/claude/brand/AetherItemID/AetherItemID_Stats.lua').read())
ok=True
def expect(name, got, want):
    global ok
    g = got == want; ok = ok and g
    print(("ok   " if g else "FAIL ") + name + ("" if g else "  got %r want %r" % (got, want)))
def col(i): return tuple(round(x, 2) for x in L.eval('GameTooltipTextLeft%d.color' % i).values())
def shown(): return L.eval('(function() local n=0 for _,t in ipairs(TIP.texs) do if t.shown then n=n+1 end end return n end)()')
L.execute('''SetLines({"Mottled Hide Leggings","Binds when equipped","112 Armor","+8 Agility","+6 Stamina","+3 Intellect",
  "Equip: +16 Attack Power.", '"A strength of spirit."'}); AetherItemID_MarkStats(TIP)''')
expect("hunter: +8 Agility gold", col(4), (1, 0.69, 0))
expect("hunter: +6 Stamina gold", col(5), (1, 0.69, 0))
expect("hunter: +3 Intellect left white (not a hunter stat)", col(6), (1, 1, 1))
expect("matching Equip line turns gold (Nov 27 evening)", col(7), (1, 0.69, 0))
expect("flavor text mentioning a stat: left alone", col(8), (1, 1, 1))
expect("no chevrons on marked lines (Nov 27, fewer chevrons)", shown(), 0)
L.execute('AetherItemID_Stats.Set("agi", false); SetLines({"X","+8 Agility","+6 Stamina"}); AetherItemID_MarkStats(TIP)')
expect("Agility unticked: not marked", col(2), (1, 1, 1))
expect("...Stamina still marked", col(3), (1, 0.69, 0))
expect("ticks are per character", L.eval('AetherItemIDDB.statPicks["Soup-Delicious"].agi'), False)
L.execute('AetherItemID_Stats.ClassDefaults(); SetLines({"X","+8 Agility"}); AetherItemID_MarkStats(TIP)')
expect("Reset to My Class's Stats: Agility back", col(2), (1, 0.69, 0))
L.execute('AetherItemID_Stats.SetEnabled(false); SetLines({"X","+8 Agility"}); AetherItemID_MarkStats(TIP)')
expect("switched off: nothing marked, no chevrons", (col(2), shown()), ((1, 1, 1), 0))
# ---- weights and judging (Dec 1 06:21), with the user's real items (05:32)
L.execute(r"""
AetherItemID_Stats.SetEnabled(true); AetherItemID_Stats.ClassDefaults()
ITEMS = {
  dusty = { left = {"Dusty Mining Gloves","Binds when picked up","Hands","46 Armor","+3 Strength","+2 Agility"}, right = {[3]="Leather"} },
  mine10 = { left = {"Toughened Leather Gloves","Soulbound","Hands","61 Armor","+6 Strength","+6 Agility","+3 Stamina",
             "Enchanted: Attack Power +4 and Armor +16","Durability 35 / 35","Requires Level 22"}, right = {[3]="Leather"} },
  boots = { left = {"Tunneler's Boots","Binds when picked up","Feet","111 Armor","+3 Stamina","+2 Spirit"}, right = {[3]="Mail"}, red = {right3 = true} },
  setbelt = { left = {"Belt","Waist","50 Armor","Equip: +18 Attack Power.","(3) Set: +15 Attack Power against Humanoids."}, right = {} },
}
INFO = { dusty = "INVTYPE_HAND", boots = "INVTYPE_FEET", setbelt = "INVTYPE_WAIST" }
GetItemInfo = function(link) if INFO[link] then return link,link,2,20,20,"Armor","Leather",1,INFO[link],0,77 end end
GetInventoryItemLink = function(u, slot) if slot == 10 then return "mine10" end end
local function FS(text, color) local f = { text = text, color = color or {1,1,1} }
  f.GetText = function(s) return s.text end; f.IsShown = function() return true end
  f.GetTextColor = function(s) return s.color[1], s.color[2], s.color[3] end; return f end
function Fill(key)
  local it = ITEMS[key]; SCAN.n = #it.left
  for i = 1, 30 do _G["AetherItemIDScanTipTextLeft"..i] = nil; _G["AetherItemIDScanTipTextRight"..i] = nil end
  for i, t in ipairs(it.left) do _G["AetherItemIDScanTipTextLeft"..i] = FS(t) end
  for i, t in pairs(it.right) do
    _G["AetherItemIDScanTipTextRight"..i] = FS(t, (it.red and it.red["right"..i]) and {1, 0.13, 0.13} or {1,1,1})
  end
end
SCAN = { n = 0 }
SCAN.GetName = function() return "AetherItemIDScanTip" end
SCAN.NumLines = function() return SCAN.n end
SCAN.SetOwner = function() end; SCAN.ClearLines = function() SCAN.n = 0 end
SCAN.SetHyperlink = function(s, link) Fill(link) end
SCAN.SetInventoryItem = function(s, u, slot) Fill(GetInventoryItemLink(u, slot)) end
CreateFrame = function() return SCAN end
WorldFrame = {}
""")
j = L.eval('AetherItemID_Stats.Judge("dusty")')
expect("Dusty Mining Gloves: Hands, Leather, +3 Str, +2 Agi", (j.slot, j.kind, j.statsText), ("Hands", "Leather", "+3 Str, +2 Agi"))
expect("... 74% worse than yours (Strength isn't a hunter stat; your enchant counts)", round(j.change * 100), -74)
j = L.eval('AetherItemID_Stats.Judge("boots")')
expect("Tunneler's Boots: can't use, Mail", (j.usable, j.reason), (False, "Mail"))
expect("an item the game hasn't sent: nil (checking)", L.eval('AetherItemID_Stats.Judge("unknown")'), None)
info = L.eval('(function() Fill("setbelt"); return AetherItemID_Stats.Read(SCAN) end)()')
expect("a set bonus you may not have doesn't count; Equip: does", info.stats.ap, 18)
expect("hunter weights: Agility High, Stamina Medium, Strength Low",
       (L.eval('AetherItemID_Stats.Weight("agi")'), L.eval('AetherItemID_Stats.Weight("sta")'), L.eval('AetherItemID_Stats.Weight("str")')), ("high", "med", "low"))
L.execute('AetherItemID_Stats.Set("str", true); AetherItemID_Stats.SetWeight("str", "high")')
j = L.eval('AetherItemID_Stats.Judge("dusty")')
expect("Strength ticked and set to High: the gloves look less bad", round(j.change * 100) > -74, True)
print("ALL OK" if ok else "FAILED")
