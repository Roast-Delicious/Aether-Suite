-- ==========================================
-- AetherItemID: key stats in item tooltips
-- The stats that matter to your class show in Aether gold, and so do Equip
-- and Use lines that mention one (user Nov 27, evening: no chevrons, Equip
-- lines gold too). Item tooltips only. Each class starts with a list;
-- tick stats on or off per character on AetherHub's Bags & Items page.
-- ==========================================

local MEDIA = "Interface\\AddOns\\AetherHub\\Media\\"
local GOLD = { 1, 0.69, 0 }

-- key, label, words to find (lowercase, plain text)
local STATS = {
    { "str",  "Strength",        { "strength" } },
    { "agi",  "Agility",         { "agility" } },
    { "sta",  "Stamina",         { "stamina" } },
    { "int",  "Intellect",       { "intellect" } },
    { "spi",  "Spirit",          { "spirit" } },
    { "ap",   "Attack Power",    { "attack power" } },
    { "crit", "Critical strike", { "critical strike" } },
    { "hit",  "Hit chance",      { "chance to hit", "hit rating" } },
    { "sp",   "Spell power",     { "spell power", "damage and healing done by magical spells", "damage done by" } },
    { "heal", "Healing",         { "healing done by", "increases healing" } },
    { "mp5",  "Mana per 5 sec",  { "mana per 5", "mana every 5" } },
    { "def",  "Defense",         { "defense" } },
}
local BY_KEY = {}
for _, s in ipairs(STATS) do BY_KEY[s[1]] = s end

local CLASS = {
    HUNTER  = { agi = true, sta = true, ap = true, crit = true, hit = true },
    ROGUE   = { agi = true, sta = true, ap = true, crit = true, hit = true },
    WARRIOR = { str = true, sta = true, agi = true, ap = true, crit = true, hit = true, def = true },
    PALADIN = { str = true, sta = true, int = true, crit = true, heal = true },
    SHAMAN  = { int = true, sta = true, agi = true, str = true, sp = true, heal = true, mp5 = true },
    DRUID   = { int = true, sta = true, agi = true, spi = true, heal = true, sp = true },
    PRIEST  = { int = true, spi = true, sta = true, heal = true, sp = true, mp5 = true },
    MAGE    = { int = true, sta = true, spi = true, sp = true, crit = true, hit = true },
    WARLOCK = { int = true, sta = true, sp = true, crit = true, hit = true },
}

local function DB() AetherItemIDDB = AetherItemIDDB or {}; return AetherItemIDDB end
local function CharKey() return (UnitName("player") or "?") .. "-" .. ((GetRealmName and GetRealmName()) or "?") end
local function Picks()
    local db = DB()
    db.statPicks = db.statPicks or {}
    db.statPicks[CharKey()] = db.statPicks[CharKey()] or {}
    return db.statPicks[CharKey()]
end
local function ClassDefault(key)
    local _, cls = UnitClass("player")
    local d = CLASS[cls or ""]
    return d and d[key] or false
end
local function IsOn(key)
    local v = Picks()[key]
    if v == nil then return ClassDefault(key) end
    return v
end
local function Enabled() return DB().keyStats ~= false end

-- Which picked stat a tooltip line names, if any.
local function Match(text)
    local low = text:lower()
    for _, s in ipairs(STATS) do
        if IsOn(s[1]) then
            for _, w in ipairs(s[3]) do
                if low:find(w, 1, true) then return s[1] end
            end
        end
    end
end

-- Chevrons: a pool per tooltip, hidden before each tooltip is filled.
local pools = setmetatable({}, { __mode = "k" })
local function Chevrons(tip, i)
    local pool = pools[tip]
    if not pool then pool = {}; pools[tip] = pool end
    local c = pool[i]
    if not c then
        c = {}
        for k = 1, 2 do
            local dark = tip:CreateTexture(nil, "ARTWORK", nil, 6)
            dark:SetTexture(MEDIA .. "chev58_left_dark"); dark:SetVertexColor(0, 0, 0, 1)
            local gold = tip:CreateTexture(nil, "ARTWORK", nil, 7)
            -- the 3D bevel art, already gold, untinted (the suite's chevrons
            -- are all the 3D kind; tools/chev3d_test.py)
            gold:SetTexture(MEDIA .. "chev58_left_gold3d"); gold:SetVertexColor(1, 1, 1, 1)
            c[#c + 1] = dark; c[#c + 1] = gold
        end
        pool[i] = c
    end
    return c
end
local function HideAll(tip)
    for _, c in pairs(pools[tip] or {}) do for _, t in ipairs(c) do t:Hide() end end
end

local function Mark(tip)
    HideAll(tip)
    if not Enabled() then return end
    local name = tip.GetName and tip:GetName()
    if not name or not tip.NumLines then return end
    for i = 2, tip:NumLines() do
        local fs = _G[name .. "TextLeft" .. i]
        local ok, text = pcall(function() return fs and fs:IsShown() and fs:GetText() end)
        local plain = ok and type(text) == "string" and not (issecretvalue and issecretvalue(text))
            and text:gsub("|c%x%x%x%x%x%x%x%x", ""):gsub("|r", "") or nil
        -- only real stat lines ("+8 Agility") and Equip/Use lines; flavor
        -- text that mentions a stat is left alone
        local statLine = plain and plain:find("^[%+%-]%d")
        local equip = plain and (plain:find("^Equip:") or plain:find("^Use:") or plain:find("^Chance on hit:"))
        if (statLine or equip) and Match(plain) then
            -- stat lines and matching Equip/Use lines both turn gold (user Nov 27)
            if fs.SetTextColor then fs:SetTextColor(GOLD[1], GOLD[2], GOLD[3]) end
            -- no chevrons since Nov 27 (user: fewer chevrons); the gold text is the mark
        end
    end
end
AetherItemID_MarkStats = Mark      -- for tests

if TooltipDataProcessor and TooltipDataProcessor.AddTooltipPostCall and Enum and Enum.TooltipDataType then
    TooltipDataProcessor.AddTooltipPostCall(Enum.TooltipDataType.Item, function(tip) pcall(Mark, tip) end)
else
    for _, n in ipairs({ "GameTooltip", "ItemRefTooltip", "ShoppingTooltip1", "ShoppingTooltip2" }) do
        local t = _G[n]
        if t and t.HookScript then pcall(t.HookScript, t, "OnTooltipSetItem", function(self) pcall(Mark, self) end) end
    end
end
for _, n in ipairs({ "GameTooltip", "ItemRefTooltip", "ShoppingTooltip1", "ShoppingTooltip2" }) do
    local t = _G[n]
    if t and t.HookScript then pcall(t.HookScript, t, "OnTooltipCleared", function(self) HideAll(self) end) end
end

-- ==========================================
-- WEIGHTS AND SCORES (user, Dec 1 04:55-06:21: the reward card judges items
-- by your key stats; mockup mock/reward_keystats.py)
-- Each ticked stat counts High (1), Medium (0.5) or Low (0.2); unticked
-- stats count nothing. Armor counts a little for everyone (0.02 a point).
-- Crit and hit are percent lines ("by 1%"): one percent counts like 10
-- points of a stat. An item's score is read from its tooltip, so enchants on
-- your own gear count too (you'd lose them).
-- ==========================================
local WEIGHT = { high = 1, med = 0.5, low = 0.2 }
local CLASS_HIGH = {      -- the stats that count most for each class; the other ticked ones are Medium
    HUNTER = { agi = true, crit = true, hit = true }, ROGUE = { agi = true, crit = true, hit = true },
    WARRIOR = { str = true, crit = true, hit = true }, PALADIN = { str = true, int = true },
    SHAMAN = { int = true, sp = true }, DRUID = { int = true, heal = true }, PRIEST = { int = true, heal = true },
    MAGE = { int = true, sp = true }, WARLOCK = { int = true, sp = true },
}
local function Weights()
    local db = DB()
    db.statWeights = db.statWeights or {}
    db.statWeights[CharKey()] = db.statWeights[CharKey()] or {}
    return db.statWeights[CharKey()]
end
local function WeightOf(key)
    local w = Weights()[key]
    if w then return w end
    local _, cls = UnitClass("player")
    if CLASS_HIGH[cls or ""] and CLASS_HIGH[cls][key] then return "high" end
    if key == "str" or key == "int" or key == "spi" then return "low" end
    return "med"
end
local function Value(key) return IsOn(key) and WEIGHT[WeightOf(key)] or 0 end

-- A hidden tooltip to read items with.
local scan
local function ScanTip()
    if not scan then
        scan = CreateFrame("GameTooltip", "AetherItemIDScanTip", nil, "GameTooltipTemplate")
    end
    scan:SetOwner(WorldFrame or UIParent, "ANCHOR_NONE")
    scan:ClearLines()
    return scan
end
local function Plain(t)
    if type(t) ~= "string" or (issecretvalue and issecretvalue(t)) then return nil end
    return (t:gsub("|c%x%x%x%x%x%x%x%x", ""):gsub("|r", ""))
end

-- Read a filled tooltip: stats { key = amount, armor = n }, lines that are
-- red (things you can't use yet: "Mail", "Requires Level 22"), and the
-- item's slot and type text from its second column.
local function Read(tip)
    local name = tip:GetName()
    local out = { stats = {}, armor = 0, red = nil, lines = 0 }
    for i = 2, tip:NumLines() do
        local L, R = _G[name .. "TextLeft" .. i], _G[name .. "TextRight" .. i]
        local text = L and L:IsShown() and Plain(L:GetText())
        if text then
            out.lines = out.lines + 1
            local r, g, b = L:GetTextColor()
            if r and r > 0.9 and g < 0.25 and b < 0.25 and not out.red then out.red = text end
            local armor = text:match("^(%d+) Armor$")
            if armor then out.armor = out.armor + tonumber(armor) end
            local low = text:lower()
            -- set bonuses you may not have, and Use: effects, don't count
            local skip = low:find("^%(%d") or low:find("^set:") or low:find("^use:") or low:find("^chance on hit:")
            local n = not skip and (low:match("^%+(%d+) ") or low:match("by (%d+)") or low:match("%+(%d+)"))
            local pct = low:match("by (%d+)%%")
            if n then
                for _, s in ipairs(STATS) do
                    for _, w in ipairs(s[3]) do
                        if low:find(w, 1, true) then
                            local amount = tonumber(pct or n) * (pct and 10 or 1)
                            out.stats[s[1]] = (out.stats[s[1]] or 0) + amount
                            break
                        end
                    end
                end
                -- "Enchanted: Attack Power +4 and Armor +16"
                local ea = low:match("armor %+(%d+)")
                if ea then out.armor = out.armor + tonumber(ea) end
            end
        end
        if R and R:IsShown() then
            local rt = Plain(R:GetText())
            if rt then
                local r, g, b = R:GetTextColor()
                if r and r > 0.9 and g < 0.25 and b < 0.25 and not out.red then out.red = rt end
                out.kind = out.kind or rt        -- "Leather", "Mail", "Axe"
            end
        end
    end
    return out
end

local function ScoreOf(info)
    local s = info.armor * 0.02
    for key, amount in pairs(info.stats) do s = s + amount * Value(key) end
    return s
end

local SLOTS = {
    INVTYPE_HEAD = { 1 }, INVTYPE_NECK = { 2 }, INVTYPE_SHOULDER = { 3 }, INVTYPE_BODY = { 4 },
    INVTYPE_CHEST = { 5 }, INVTYPE_ROBE = { 5 }, INVTYPE_WAIST = { 6 }, INVTYPE_LEGS = { 7 },
    INVTYPE_FEET = { 8 }, INVTYPE_WRIST = { 9 }, INVTYPE_HAND = { 10 }, INVTYPE_FINGER = { 11, 12 },
    INVTYPE_TRINKET = { 13, 14 }, INVTYPE_CLOAK = { 15 }, INVTYPE_WEAPON = { 16 }, INVTYPE_2HWEAPON = { 16, 17, both = true },
    INVTYPE_WEAPONMAINHAND = { 16 }, INVTYPE_WEAPONOFFHAND = { 17 }, INVTYPE_SHIELD = { 17 }, INVTYPE_HOLDABLE = { 17 },
    INVTYPE_RANGED = { 18 }, INVTYPE_RANGEDRIGHT = { 18 }, INVTYPE_THROWN = { 18 }, INVTYPE_RELIC = { 18 },
}
local SLOT_NAME = { [1] = "Head", [2] = "Neck", [3] = "Shoulder", [4] = "Shirt", [5] = "Chest", [6] = "Waist",
    [7] = "Legs", [8] = "Feet", [9] = "Wrist", [10] = "Hands", [11] = "Finger", [13] = "Trinket", [15] = "Back",
    [16] = "Weapon", [17] = "Off hand", [18] = "Ranged" }
local SHORT = { str = "Str", agi = "Agi", sta = "Sta", int = "Int", spi = "Spi", ap = "AP", crit = "Crit",
    hit = "Hit", sp = "Spell", heal = "Heal", mp5 = "Mp5", def = "Def" }

local function Equipped(slot)
    local link = GetInventoryItemLink and GetInventoryItemLink("player", slot)
    if not link then return nil end
    local tip = ScanTip()
    if not pcall(tip.SetInventoryItem, tip, "player", slot) then return nil end
    local info = Read(tip); info.link = link
    return info
end

-- Judge an item against what you wear in its slot.
-- Returns nil while the game hasn't sent the item yet ("checking"), else
--   { usable, reason, slot, kind, statsText, score, mine, change (fraction,
--     nil when you wear nothing there), lostEnchant, sell }
local function Judge(link)
    if type(link) ~= "string" then return nil end
    local _, _, _, _, _, _, _, _, equipLoc, _, sell = GetItemInfo(link)
    if not equipLoc then return nil end
    local tip = ScanTip()
    if not pcall(tip.SetHyperlink, tip, link) then return nil end
    local info = Read(tip)
    if info.lines == 0 then return nil end
    local j = { sell = sell or 0, kind = info.kind, score = ScoreOf(info), usable = info.red == nil, reason = info.red }
    local parts = {}
    for _, s in ipairs(STATS) do
        local v = info.stats[s[1]]
        if v and v > 0 then parts[#parts + 1] = "+" .. ((s[1] == "crit" or s[1] == "hit") and (v / 10 .. "%") or v) .. " " .. SHORT[s[1]] end
    end
    j.statsText = table.concat(parts, ", ")
    local slots = SLOTS[equipLoc]
    if not slots then return j end                          -- not gear: nothing to compare
    j.slot = SLOT_NAME[slots[1]]
    local mine
    if slots.both then
        local a, b = Equipped(16), Equipped(17)
        if a or b then mine = (a and ScoreOf(a) or 0) + (b and ScoreOf(b) or 0) end
    else
        for _, sl in ipairs(slots) do                       -- rings, trinkets: against the weaker one
            local e = Equipped(sl)
            local v = e and ScoreOf(e) or 0
            if not e then mine = 0; break end
            if not mine or v < mine then mine = v end
        end
    end
    j.mine = mine
    if mine and mine > 0 then j.change = (j.score - mine) / mine
    elseif mine == 0 then j.change = j.score > 0 and 1 or 0 end
    return j
end

-- For AetherHub's Bags & Items page.
AetherItemID_Stats = {
    Weight = WeightOf,
    SetWeight = function(key, w) if BY_KEY[key] and WEIGHT[w] then Weights()[key] = w end end,
    Judge = Judge,
    Read = Read,
    List = function() local l = {}; for i, s in ipairs(STATS) do l[i] = { key = s[1], label = s[2] } end; return l end,
    IsOn = IsOn,
    Set = function(key, on) if BY_KEY[key] then Picks()[key] = on and true or false end end,
    Enabled = Enabled,
    SetEnabled = function(on) DB().keyStats = on and true or false end,
    ClassDefaults = function() wipe(Picks()); wipe(Weights()) end,
}
