-- ==========================================
-- AetherPack - sectioned bags for WoW Forever
-- Everything in your carried bags in one compact window, sorted into
-- sections: Ammo, Quest items, Gear, Consumables, Trade goods, Recipes &
-- books, Other and Junk (with its vendor value). Click a section's title to fold it. Search
-- dims what doesn't match. At a vendor, Sell junk sells every gray item.
-- Item buttons are Blizzard's own bag buttons, so right-click to use, equip,
-- drink or sell works as usual. Click one bag on the bag bar to open a
-- small window with just that bag. WoW doesn't let addons move bag buttons in
-- combat, so the layout catches up when the fight ends.
-- ==========================================

-- ==========================================
-- AETHER TEXT
-- ==========================================
-- The Aether text style, in Fira Sans (the unit frames' font; SIL Open Font
-- License, see AetherHub\Media\Fonts\FiraSans-OFL.txt). In windows: Regular
-- for text, SemiBold for the gold headings, with a soft shadow. Over the game
-- world (AetherFontWorld...): Bold with a thin black outline and a shadow, so
-- it reads on any background, faded or not. Each copies the Blizzard font it
-- stands in for (size, color), so layouts stay the same, except that the gold
-- ones use the Aether gold (a warm amber, 1, 0.69, 0) instead of Blizzard's
-- yellow. The files live in AetherHub\Media\Fonts; if one can't load,
-- Blizzard's font stays.
AETHER_FONT_DIR = AETHER_FONT_DIR or "Interface\\AddOns\\AetherHub\\Media\\Fonts\\FiraSans-"
local function AetherFontFile(weight) return AETHER_FONT_DIR .. weight .. ".ttf" end

-- Sets a Fira font on a font object or font string; false if it didn't load.
local function AetherSetFont(obj, weight, size, outline)
    local ok, set = pcall(obj.SetFont, obj, AetherFontFile(weight), size, outline and "OUTLINE" or "")
    return ok and set ~= false
end

if CreateFont and not AetherFontHighlight then
    -- Fira's capitals are a little shorter than Friz Quadrata's at the same size.
    local SCALE = 1.05
    local function Make(name, base, weight, world, gold)
        local f = CreateFont(name)
        local src = _G[base]
        if src then f:CopyFontObject(src) end
        local file, size, flags = f:GetFont()
        size = size or 12
        if not AetherSetFont(f, weight, size * SCALE, world) and file then
            f:SetFont(file, size, flags or "")
        end
        f:SetShadowColor(0, 0, 0, world and 1 or 0.8)
        f:SetShadowOffset(1, -1)
        if gold then f:SetTextColor(1, 0.69, 0) end
    end
    for _, d in ipairs({
        { "AetherFontNormal",           "GameFontNormal",         "SemiBold", false, true },
        { "AetherFontNormalSmall",      "GameFontNormalSmall",    "SemiBold", false, true },
        { "AetherFontNormalLarge",      "GameFontNormalLarge",    "SemiBold", false, true },
        { "AetherFontNormalHuge",       "GameFontNormalHuge",     "SemiBold", false, true },
        { "AetherFontHighlight",        "GameFontHighlight",      "Regular" },
        { "AetherFontHighlightSmall",   "GameFontHighlightSmall", "Regular" },
        { "AetherFontDisable",          "GameFontDisable",        "Regular" },
        { "AetherFontDisableSmall",     "GameFontDisableSmall",   "Regular" },
        { "AetherFontWorldNormal",      "GameFontNormal",         "Bold", true, true },
        { "AetherFontWorldNormalSmall", "GameFontNormalSmall",    "Bold", true, true },
        { "AetherFontWorld",            "GameFontHighlight",      "Bold", true },
        { "AetherFontWorldSmall",       "GameFontHighlightSmall", "Bold", true },
    }) do Make(d[1], d[2], d[3], d[4], d[5]) end
end
-- The gold capsule's numbers: SemiBold, a step bigger than window text.
if CreateFont and not AetherFontMoney then
    local f = CreateFont("AetherFontMoney")
    if GameFontHighlight then f:CopyFontObject(GameFontHighlight) end
    if not AetherSetFont(f, "SemiBold", 14.5) and GameFontHighlightLarge then f:CopyFontObject(GameFontHighlightLarge) end
    f:SetShadowColor(0, 0, 0, 1)
    f:SetShadowOffset(1, -1)
end

local PREFIX = "|cff4da6ffAetherPack:|r "

local DEFAULTS = {
    replace = true,     -- opens instead of Blizzard's bags
    backpackCount = true,   -- free bag slots shown on the backpack button
    columns = 10,
    scale = 1,
    collapsed = { empty = true },
    bagPos = {},        -- one-bag windows you've dragged (line-up off): bag -> { left, top }
    bagLineup = true,   -- one-bag windows line up beside the pack (Dec 8)
    bagCols = 5,        -- icons per row in one-bag windows: 4, 5 or 6 (Dec 8)
    bagStack = nil,     -- where you dragged the lined-up stack: { right, bottom }; nil = beside the pack
    deposit = true,     -- the "No swaps. Just drops." slot
    depositPulse = "item",   -- its number pulses: "item" (while you hold one), "always" or "off"
    locks = true,       -- Alt-click locks an item so it can't be sold (Dec 7)
    marks = true,       -- soulbound band, can't-use tint, locked wash (Dec 8)
    markTips = true,    -- what each mark means, in the item's tooltip (Dec 8)
    locked = {},        -- item ID -> true (account-wide)
}

local db

local function IsSecret(v) return issecretvalue and issecretvalue(v) or false end

-- ==========================================
-- AETHER LOOK
-- ==========================================
local function AetherFill(button, r, g, b, a)
    local t = button:CreateTexture(nil, "BACKGROUND")
    t:SetColorTexture(r, g, b, a)
    t:SetPoint("TOPLEFT", 1, -1)
    t:SetPoint("BOTTOMRIGHT", -1, 1)
    return t
end

local function AetherButton(parent, name, small)
    local b = CreateFrame("Button", name, parent, "BackdropTemplate")
    b:SetSize(100, 22)
    if b.SetBackdrop then
        b:SetBackdrop({ edgeFile = "Interface\\Buttons\\WHITE8x8", edgeSize = 1 })
        b:SetBackdropBorderColor(0.3, 0.65, 1, 0.9)
    end
    b:SetNormalTexture(AetherFill(b, 0.07, 0.17, 0.32, 0.95))
    b:SetPushedTexture(AetherFill(b, 0.03, 0.09, 0.19, 0.95))
    b:SetDisabledTexture(AetherFill(b, 0.13, 0.13, 0.15, 0.9))
    local hl = AetherFill(b, 0.3, 0.65, 1, 0.3)
    hl:SetBlendMode("ADD")
    b:SetHighlightTexture(hl)
    -- button text in Aether gold, in every window (user, Dec 15 16:59)
    b:SetNormalFontObject(small and "AetherFontNormalSmall" or "AetherFontNormal")
    b:SetHighlightFontObject(small and "AetherFontNormalSmall" or "AetherFontNormal")
    b:SetDisabledFontObject(small and "AetherFontDisableSmall" or "AetherFontDisable")
    b:SetText(" ")
    -- soft rounded corners (AetherHub, Release C)
    b.aetherButton = true
    if AetherHub_Round then AetherHub_Round(b, 5) end
    return b
end

-- Aether window trim: a double blue frame with a soft halo, gold corner
-- brackets, a title strip with a gold underline, and a small gold gem at the
-- top center. Plain colored textures only. titleHeight 0 = no title strip.
local AetherDecorate = AetherHub_Decorate or function() end   -- the one Aether window frame (AetherHub)
local AetherCloseButton = AetherHub_CloseButton or function(p)   -- the one Aether close button (AetherHub)
    local b = CreateFrame("Button", nil, p); b:SetSize(18, 18); b:SetPoint("TOPRIGHT", p, "TOPRIGHT", -6, -6)
    b:SetScript("OnClick", function() p:Hide() end); return b
end

-- ==========================================
-- BAGS AND ITEMS
-- ==========================================
local C = C_Container or {}
-- Backpack, the four bag slots, and WoW Forever's fifth slot for a reagent bag
-- (crafting materials and reagents only; warlocks can put a soul bag there).
local REAGENT_BAG = Enum and Enum.BagIndex and Enum.BagIndex.ReagentBag
local BAGS = { 0, 1, 2, 3, 4 }
if REAGENT_BAG then BAGS[#BAGS + 1] = REAGENT_BAG end

local function NumSlots(bag)
    if C.GetContainerNumSlots then return C.GetContainerNumSlots(bag) or 0 end
    return GetContainerNumSlots and GetContainerNumSlots(bag) or 0
end

-- Special bags: quivers and ammo pouches (only ammo), soul bags (only shards).
local function BagType(bag)
    if bag == 0 then return 0 end
    local _, bagType
    if C.GetContainerNumFreeSlots then _, bagType = C.GetContainerNumFreeSlots(bag)
    elseif GetContainerNumFreeSlots then _, bagType = GetContainerNumFreeSlots(bag) end
    if bagType and not IsSecret(bagType) and bagType ~= 0 then return bagType end
    -- The game can call a special bag plain (user, Dec 8 14:20 video: a
    -- just-equipped Small Soul Pouch read as an ordinary bag, so a bag swap
    -- tried to put cloth in it: "Only Soul Shards can be placed in that").
    -- Ask the bag item itself: its family says what it holds.
    local inv = C.ContainerIDToInventoryID or ContainerIDToInventoryID
    local okI, invSlot = pcall(inv, bag)
    local id = okI and invSlot and GetInventoryItemID and GetInventoryItemID("player", invSlot)
    if not id or IsSecret(id) then return 0 end
    local family = (C_Item and C_Item.GetItemFamily) or GetItemFamily
    local okF, f = pcall(family, id)
    if okF and type(f) == "number" and not IsSecret(f) and f ~= 0 then return f end
    return 0
end

local function IsAmmoBag(bag)
    local t = BagType(bag)
    return t ~= 0 and (t % 4) ~= 0          -- 1 quiver, 2 ammo pouch
end

local function IsSoulBag(bag)
    local t = BagType(bag)
    return t ~= 0 and math.floor(t / 4) % 2 == 1   -- 4 soul bag
end

-- The reagent bag slot (unless a soul bag sits there): its space is counted on its own.
local function IsReagentBag(bag)
    return REAGENT_BAG ~= nil and bag == REAGENT_BAG and not IsSoulBag(bag)
end

-- Which special bag an item sits in, for its badge (Dec 8 16:16, look A):
-- a letter per bag family. Families the game reports as bit flags.
local BAG_KINDS = {
    reagent = { letter = "R", tex = "pack_rbadge",  what = "in your reagent bag" },
    soul    = { letter = "S", tex = "pack_badge_s", what = "in your soul bag" },
    ammo    = { letter = "A", tex = "pack_badge_a", what = "in your quiver or ammo pouch" },
    herb    = { letter = "H", tex = "pack_badge_h", what = "in your herb bag" },
    enchant = { letter = "E", tex = "pack_badge_e", what = "in your enchanting bag" },
    tool    = { letter = "T", tex = "pack_badge_t", what = "in your engineering toolbox" },
    leather = { letter = "L", tex = "pack_badge_l", what = "in your leatherworking bag" },
    mining  = { letter = "M", tex = "pack_badge_m", what = "in your mining bag" },
    gem     = { letter = "J", tex = "pack_badge_j", what = "in your gem (jewel) bag" },
    inscr   = { letter = "I", tex = "pack_badge_i", what = "in your inscription bag" },
}
AetherPack_BagKinds = BAG_KINDS
local FAMILY_KINDS = { { 1, "ammo" }, { 2, "ammo" }, { 4, "soul" }, { 8, "leather" }, { 16, "inscr" },
                       { 32, "herb" }, { 64, "enchant" }, { 128, "tool" }, { 512, "gem" }, { 1024, "mining" } }
local function BagKind(bag)
    if IsReagentBag(bag) then return "reagent" end
    local t = BagType(bag)
    if not t or t == 0 then return nil end
    for _, fk in ipairs(FAMILY_KINDS) do
        if math.floor(t / fk[1]) % 2 == 1 then return fk[2] end
    end
    return nil
end

-- ==========================================
-- CLASS SUPPLIES
-- ==========================================
-- Each class's "ammo": the reagents its spells use up. Hunters (and anyone
-- with a bow, gun or crossbow equipped) get the ammo bar; warlocks get a soul
-- shard bar. These items also go in the first section, named for your class.
local SOUL_SHARD = 6265
local CLASS_REAGENTS = {
    WARLOCK = { 6265, 5565, 16583 },                         -- Soul Shard, Infernal Stone, Demonic Figurine
    MAGE    = { 17031, 17032, 17020, 17056 },                -- runes of Teleportation/Portals, Arcane Powder, Light Feather
    PRIEST  = { 17056, 17028, 17029 },                       -- Light Feather, Holy Candle, Sacred Candle
    SHAMAN  = { 17030, 17058, 17057 },                       -- Ankh, Fish Oil, Shiny Fish Scales
    PALADIN = { 17033, 21177 },                              -- Symbol of Divinity, Symbol of Kings
    DRUID   = { 17034, 17035, 17036, 17037, 17038, 17021, 17026 },   -- Rebirth seeds, Wild Berries, Wild Thornroot
    ROGUE   = { 5140, 5530 },                                -- Flash Powder, Blinding Powder
}
local REAGENT_NAMES = {
    [6265] = "Soul Shard", [5565] = "Infernal Stone", [16583] = "Demonic Figurine",
    [17031] = "Rune of Teleportation", [17032] = "Rune of Portals", [17020] = "Arcane Powder",
    [17056] = "Light Feather", [17028] = "Holy Candle", [17029] = "Sacred Candle",
    [17030] = "Ankh", [17058] = "Fish Oil", [17057] = "Shiny Fish Scales",
    [17033] = "Symbol of Divinity", [21177] = "Symbol of Kings",
    [17034] = "Maple Seed", [17035] = "Stranglethorn Seed", [17036] = "Ashwood Seed",
    [17037] = "Hornbeam Seed", [17038] = "Ironwood Seed", [17021] = "Wild Berries", [17026] = "Wild Thornroot",
    [5140] = "Flash Powder", [5530] = "Blinding Powder",
}

local function MyClass()
    local _, token = UnitClass("player")
    return token
end

local myReagents   -- set of item IDs for your class
local function ClassReagent(itemID)
    if not myReagents then
        myReagents = {}
        for _, id in ipairs(CLASS_REAGENTS[MyClass()] or {}) do myReagents[id] = true end
    end
    return itemID and myReagents[itemID] or false
end

-- Hunters, or anyone with a bow, gun or crossbow in the ranged slot.
local function UsesAmmo()
    if MyClass() == "HUNTER" then return true end
    local id = GetInventoryItemID and GetInventoryItemID("player", 18)
    if not id then return false end
    local instant = (C_Item and C_Item.GetItemInfoInstant) or GetItemInfoInstant
    local _, _, _, _, _, classID, subClassID = instant(id)
    return classID == 2 and (subClassID == 2 or subClassID == 3 or subClassID == 18)
end

local function FirstSectionTitle()
    if UsesAmmo() then return "Ammo" end
    if MyClass() == "WARLOCK" then return "Soul shards" end
    if CLASS_REAGENTS[MyClass()] then return "Class reagents" end
    return "Ammo"
end

local function SlotInfo(bag, slot)
    if C.GetContainerItemInfo then
        local info = C.GetContainerItemInfo(bag, slot)
        if not info then return nil end
        return info.iconFileID, info.stackCount, info.isLocked, info.quality, info.hyperlink, info.itemID
    end
    local icon, count, locked, quality, _, _, link, _, _, itemID = GetContainerItemInfo(bag, slot)
    if not icon then return nil end
    return icon, count, locked, quality, link, itemID
end

local function IsQuestItem(bag, slot)
    local get = C.GetContainerItemQuestInfo or GetContainerItemQuestInfo
    if not get then return false end
    local ok, a, b = pcall(get, bag, slot)
    if not ok then return false end
    if type(a) == "table" then return a.isQuestItem or a.questID ~= nil end
    return a or b ~= nil
end

local function ItemClass(itemID)
    local instant = (C_Item and C_Item.GetItemInfoInstant) or GetItemInfoInstant
    if not instant or not itemID then return nil end
    local _, _, _, _, _, classID, subClassID = instant(itemID)
    return classID, subClassID
end

local function SellPrice(link)
    if not link then return 0 end
    local get = (C_Item and C_Item.GetItemInfo) or GetItemInfo
    local price = select(11, get(link))
    return price or 0
end

local function ItemName(link)
    if not link then return "" end
    return link:match("%[(.-)%]") or ""
end

-- ==========================================
-- SECTIONS
-- ==========================================
local SECTIONS = {
    { key = "ammo",       title = "Ammo" },
    { key = "quest",      title = "Quest items" },
    { key = "gear",       title = "Gear" },
    { key = "consumable", title = "Consumables" },
    { key = "trade",      title = "Trade goods" },
    { key = "recipe",     title = "Recipes & books" },   -- Dec 8 (user: they were mixed in with trade goods)
    { key = "other",      title = "Other" },
    { key = "junk",       title = "Junk" },
    { key = "empty",      title = "Free slots" },
}

-- Item class IDs: 0 consumable, 2 weapon, 4 armor, 5 reagent, 6 projectile,
-- 7 trade goods, 9 recipe, 11 quiver, 12 quest.
local function SectionFor(bag, slot, quality, itemID)
    if IsAmmoBag(bag) or IsSoulBag(bag) or ClassReagent(itemID) then return "ammo" end
    local classID = ItemClass(itemID)
    if classID == 6 then return "ammo" end
    if classID == 12 or IsQuestItem(bag, slot) then return "quest" end
    if quality == 0 then return "junk" end
    if classID == 2 or classID == 4 then return "gear" end
    if classID == 0 then return "consumable" end
    if classID == 9 then return "recipe" end                  -- recipes, patterns, manuals, class books
    if classID == 5 or classID == 7 then return "trade" end
    return "other"
end

-- ==========================================
-- SPACE AND SUPPLY COUNTS
-- ==========================================
-- bags: regular slots; ammo: count and quiver capacity; shards: count and
-- soul bag space; reagents: your class reagents you carry.
local function Stats()
    local st = { bagUsed = 0, bagTotal = 0, ammo = 0, quiverSlots = 0, quiverFree = 0, quiverAmmo = 0, ammoStack = 200,
                 pouch = false,
                 shards = 0, soulSlots = 0, soulFree = 0, reagents = {}, rbSlots = 0, rbUsed = 0 }
    for _, bag in ipairs(BAGS) do
        local ammoBag, soulBag, reagentBag = IsAmmoBag(bag), IsSoulBag(bag), IsReagentBag(bag)
        for slot = 1, NumSlots(bag) do
            local icon, count, _, _, link, itemID = SlotInfo(bag, slot)
            if reagentBag then
                st.rbSlots = st.rbSlots + 1
                if icon then st.rbUsed = st.rbUsed + 1 end
            elseif ammoBag then
                st.quiverSlots = st.quiverSlots + 1
                if not icon then st.quiverFree = st.quiverFree + 1 end
                if icon and ItemClass(itemID) == 6 then st.quiverAmmo = st.quiverAmmo + (count or 1) end
                if BagType(bag) % 4 == 2 then st.pouch = true end
            elseif soulBag then
                st.soulSlots = st.soulSlots + 1
                if not icon then st.soulFree = st.soulFree + 1 end
            else
                st.bagTotal = st.bagTotal + 1
                if icon then st.bagUsed = st.bagUsed + 1 end
            end
            if icon then
                if ItemClass(itemID) == 6 then
                    st.ammo = st.ammo + (count or 1)
                    local get = (C_Item and C_Item.GetItemInfo) or GetItemInfo
                    local maxStack = link and select(8, get(link))
                    if maxStack and maxStack > 1 then st.ammoStack = maxStack end
                end
                if itemID == SOUL_SHARD then st.shards = st.shards + (count or 1) end
                if ClassReagent(itemID) and itemID ~= SOUL_SHARD then
                    st.reagents[itemID] = (st.reagents[itemID] or 0) + (count or 1)
                end
            end
        end
    end
    return st
end

-- Soft green with room to spare, gold in the last 25%, soft red in the last 10%.
local function FillColor(used, total)
    local left = total > 0 and (total - used) / total or 1
    if left <= 0.10 then return 0.9, 0.35, 0.3 end
    if left <= 0.25 then return 1, 0.69, 0 end   -- Aether gold: the suite's only yellow
    return 0.133, 0.902, 0.314   -- the vivid green (#22e650)
end

-- Free bag slots on the backpack button, so you can check without opening.
local backpackText
local function UpdateBackpackCount(st)
    local button = MainMenuBarBackpackButton
    if not button then return end
    if not backpackText then
        backpackText = button:CreateFontString(nil, "OVERLAY", "NumberFontNormal")
        backpackText:SetPoint("BOTTOMRIGHT", button, "BOTTOMRIGHT", -3, 3)
    end
    -- Blizzard's own "(16)" free-slot count sits in the same corner (user's
    -- Dec 3 screenshots: both drawn on top of each other, still in 1.6.9,
    -- where only button.Count was hidden). While ours is on, EVERY other text
    -- on the backpack button is hidden and locked: if Blizzard sets its alpha
    -- again, it goes straight back to 0. Turning ours off gives Blizzard's back.
    local hideOthers = db.backpackCount and true or false
    for _, r in ipairs({ button:GetRegions() }) do
        if r ~= backpackText and r.IsObjectType and r:IsObjectType("FontString") then
            if not r.aetherPackHooked then
                r.aetherPackHooked = true
                hooksecurefunc(r, "SetAlpha", function(fs, a)
                    if fs.aetherPackHide and not fs.aetherPackSetting and a and a > 0 then
                        fs.aetherPackSetting = true; fs:SetAlpha(0); fs.aetherPackSetting = nil
                    end
                end)
            end
            r.aetherPackHide = hideOthers
            r.aetherPackSetting = true; r:SetAlpha(hideOthers and 0 or 1); r.aetherPackSetting = nil
        end
    end
    if not db.backpackCount then backpackText:Hide(); return end
    st = st or Stats()
    local free = st.bagTotal - st.bagUsed
    backpackText:SetText(free)
    backpackText:SetTextColor(FillColor(st.bagUsed, st.bagTotal))
    backpackText:Show()
end

-- ==========================================
-- WINDOW
-- ==========================================
local BUTTON = 37      -- Blizzard's bag button size

-- Money as text with coin icons. The game's function for this moved
-- (C_CurrencyInfo.GetCoinTextureString since 10.2.6; the old global may be gone),
-- so try the new one, then the old ones, then build it ourselves.
local function AetherCoins(amount)
    amount = math.floor(tonumber(amount) or 0)
    local fns = { C_CurrencyInfo and C_CurrencyInfo.GetCoinTextureString, GetCoinTextureString, GetMoneyString }
    for i = 1, 3 do                       -- (not ipairs: it would stop at the first missing one)
        local f = fns[i]
        if f then
            local ok, s = pcall(f, amount)
            if ok and type(s) == "string" and s ~= "" then return s end
        end
    end
    local g, s, c = math.floor(amount / 10000), math.floor(amount / 100) % 100, amount % 100
    local parts = {}
    if g > 0 then parts[#parts + 1] = g .. "|TInterface\\MoneyFrame\\UI-GoldIcon:0:0:2:0|t" end
    if s > 0 then parts[#parts + 1] = s .. "|TInterface\\MoneyFrame\\UI-SilverIcon:0:0:2:0|t" end
    if c > 0 or #parts == 0 then parts[#parts + 1] = c .. "|TInterface\\MoneyFrame\\UI-CopperIcon:0:0:2:0|t" end
    return table.concat(parts, " ")
end

local DEP_W, DEP_H = 256, 46  -- the deposit row (see DEPOSIT SLOT)
local GAP = 2
local PAD = 10

local win, holders, buttons, headers = nil, {}, {}, {}
local SpaceColor, SpaceRow

-- The gold capsule in the title strip: bigger numbers, each in its coin's
-- color, in a dark navy pill with a thin gold edge. Hovering it shows what
-- you've gained or lost since you logged in (or last reloaded).
local COIN_COLORS = { "ffce3c", "d6dce6", "e8925a" }   -- gold, silver, copper
local COIN_ICONS = { "UI-GoldIcon", "UI-SilverIcon", "UI-CopperIcon" }
local COIN_ICON = 13
local session = { money = nil, start = nil }

local function CapsuleCoins(amount)
    amount = math.max(0, math.floor(tonumber(amount) or 0))
    local v = { math.floor(amount / 10000), math.floor(amount / 100) % 100, amount % 100 }
    local parts = {}
    for i = 1, 3 do
        if v[i] > 0 or (i == 3 and #parts == 0) then
            parts[#parts + 1] = "|cff" .. COIN_COLORS[i] .. v[i] .. "|r|TInterface\\MoneyFrame\\"
                .. COIN_ICONS[i] .. ":" .. COIN_ICON .. ":" .. COIN_ICON .. ":2:0|t"
        end
    end
    return table.concat(parts, "  ")
end

local function UpdateMoney()
    if not (win and win.coins) then return end
    local money = GetMoney()
    if not session.money then session.money, session.start = money, GetTime() end
    win.coins.text:SetText(CapsuleCoins(money))
    win.coins:SetWidth(math.floor((win.coins.text:GetStringWidth() or 60) + 22 + 0.5))
end

local function ShowMoneyTooltip(self)
    GameTooltip:SetOwner(self, "ANCHOR_BOTTOMLEFT", self:GetWidth(), -4)
    GameTooltip:SetText("Gold", 1, 0.69, 0)
    local money = GetMoney()
    GameTooltip:AddDoubleLine("On hand", AetherCoins(money), 0.6, 0.62, 0.67, 1, 1, 1)
    local diff = money - (session.money or money)
    local r, g, b = 1, 1, 1
    if diff > 0 then r, g, b = 0.133, 0.902, 0.314 elseif diff < 0 then r, g, b = 1, 0.38, 0.35 end
    local sign = diff > 0 and "+" or (diff < 0 and "-" or "")
    GameTooltip:AddDoubleLine("This session", sign .. AetherCoins(math.abs(diff)), 0.6, 0.62, 0.67, r, g, b)
    local mins = (GetTime() - (session.start or GetTime())) / 60
    if mins >= 10 then
        local raw = diff / mins * 60
        local per = raw >= 0 and math.floor(raw + 0.5) or -math.floor(-raw + 0.5)
        GameTooltip:AddDoubleLine("Per hour", (per > 0 and "+" or (per < 0 and "-" or "")) .. AetherCoins(math.abs(per)),
            0.6, 0.62, 0.67, r, g, b)
    else
        GameTooltip:AddDoubleLine("Per hour", "after 10 min", 0.6, 0.62, 0.67, 0.5, 0.52, 0.57)
    end
    GameTooltip:AddLine("Counts from when you logged in or last reloaded.", 0.5, 0.52, 0.57, true)
    GameTooltip:Show()
end

local function BuildCoinCapsule(parent, anchor)
    local MEDIA, WHITE = "Interface\\AddOns\\AetherHub\\Media\\", "Interface\\Buttons\\WHITE8X8"
    local H, CAP = 22, 11
    local c = CreateFrame("Frame", nil, parent)
    c:SetSize(80, H)
    c:SetPoint("RIGHT", anchor, "LEFT", -6, 0)
    c:EnableMouse(true)
    local function Piece(file, layer, sub, r, g, b, a)
        local t = c:CreateTexture(nil, layer, nil, sub)
        t:SetTexture(file); t:SetVertexColor(r, g, b, a)
        return t
    end
    -- Fill (navy) and edge (gold): round caps from a circle, a stretched middle.
    for _, spec in ipairs({ { "pack_pill_fill", "BACKGROUND", 1, 0.03, 0.063, 0.125, 1 },
                            { "pack_pill_ring", "BORDER", 2, 1, 0.69, 0, 0.67 } }) do
        local file, layer, sub, r, g, b, a = unpack(spec)
        local l = Piece(MEDIA .. file, layer, sub, r, g, b, a)
        l:SetTexCoord(0, 0.5, 0, 1); l:SetSize(CAP, H); l:SetPoint("LEFT")
        local rt = Piece(MEDIA .. file, layer, sub, r, g, b, a)
        rt:SetTexCoord(0.5, 1, 0, 1); rt:SetSize(CAP, H); rt:SetPoint("RIGHT")
        if file == "pack_pill_fill" then
            local m = Piece(WHITE, layer, sub, r, g, b, a)
            m:SetPoint("TOPLEFT", l, "TOPRIGHT"); m:SetPoint("BOTTOMRIGHT", rt, "BOTTOMLEFT")
        else
            for _, edge in ipairs({ "TOP", "BOTTOM" }) do
                local m = Piece(WHITE, layer, sub, r, g, b, a)
                m:SetHeight(1)
                m:SetPoint(edge .. "LEFT", l, edge .. "RIGHT"); m:SetPoint(edge .. "RIGHT", rt, edge .. "LEFT")
            end
        end
    end
    c.text = c:CreateFontString(nil, "OVERLAY", "AetherFontMoney")
    c.text:SetPoint("CENTER", 1, 0)
    c:SetScript("OnEnter", ShowMoneyTooltip)
    c:SetScript("OnLeave", function() GameTooltip:Hide() end)
    return c
end
local layoutPending, searchText = false, ""

-- Blizzard's old quickslot frame (the light-gray rounded edge around each
-- slot) fades out; a thin Aether-blue frame takes its place, under the
-- quality border, which stays on top (user, Nov 25 07:26).
local function SlotFrame(b)
    local nt = b.GetNormalTexture and b:GetNormalTexture()
    if nt then nt:SetAlpha(0) end
    if b.aetherFrame then return end
    b.aetherFrame = {}
    for i, a in ipairs({ 1, 0.55 }) do
        local inset = i - 1
        for _, side in ipairs({ "TOP", "BOTTOM", "LEFT", "RIGHT" }) do
            local t = b:CreateTexture(nil, "ARTWORK", nil, 7)
            t:SetColorTexture(0.3, 0.65, 1, a)
            b.aetherFrame[#b.aetherFrame + 1] = { t, a }
            if side == "TOP" or side == "BOTTOM" then
                local dy = side == "TOP" and -inset or inset
                t:SetPoint(side .. "LEFT", b, side .. "LEFT", inset, dy); t:SetPoint(side .. "RIGHT", b, side .. "RIGHT", -inset, dy); t:SetHeight(1)
            else
                local dx = side == "LEFT" and inset or -inset
                t:SetPoint("TOP" .. side, b, "TOP" .. side, dx, -inset); t:SetPoint("BOTTOM" .. side, b, "BOTTOM" .. side, dx, inset); t:SetWidth(1)
            end
        end
    end
end

-- The frame takes the item's quality color for uncommon and up, Aether blue
-- otherwise; Blizzard's own quality border (under ours) is hidden (user,
-- Nov 25: "All frames are blue").
local function SlotQuality(b, quality, hasItem)
    local parts = type(b.aetherFrame) == "table" and b.aetherFrame
    if not parts then return end
    -- plain items silver, empty slots dim (Nov 25: plain blue looked like rare)
    local r, g, bl = 0.78, 0.8, 0.84
    if not hasItem then r, g, bl = 0.2, 0.25, 0.33 end
    if type(quality) == "number" and quality >= 2 then
        local c = (ITEM_QUALITY_COLORS and ITEM_QUALITY_COLORS[quality])
        if c and c.r then r, g, bl = c.r, c.g, c.b
        elseif C_Item and C_Item.GetItemQualityColor then
            local ok, cr, cg, cb = pcall(C_Item.GetItemQualityColor, quality)
            if ok and type(cr) == "number" then r, g, bl = cr, cg, cb end
        end
    end
    for _, p in ipairs(parts) do p[1]:SetColorTexture(r, g, bl, p[2]) end
    local ib = b.IconBorder
    if type(ib) == "table" and ib.SetAlpha then ib:SetAlpha(0) end
end

local function ButtonFor(bag, slot)
    buttons[bag] = buttons[bag] or {}
    local b = buttons[bag][slot]
    if b then return b end
    local holder = holders[bag]
    if not holder then
        holder = CreateFrame("Frame", nil, win)
        holder:SetID(bag)
        holder:SetSize(1, 1)
        holder:SetPoint("TOPLEFT")
        holders[bag] = holder
    end
    b = CreateFrame("ItemButton", "AetherPackItem" .. (bag + 1) .. "_" .. slot, holder, "ContainerFrameItemButtonTemplate")
    b:SetID(slot)
    if b.SetBagID then b:SetBagID(bag) end
    b:SetSize(BUTTON, BUTTON)
    SlotFrame(b)
    buttons[bag][slot] = b
    return b
end

-- ==========================================
-- LOCKED ITEMS (user, Dec 7 18:01: "is there a way to lock items in
-- inventory to prevent accidentally selling them?")
-- ==========================================
-- Alt-click an item to lock or unlock it (by kind: locking your Hearthstone
-- covers it on every character). Locked items wear a small gold padlock
-- (top left). At a vendor a guard sits over each locked item: right-click
-- or picking it up does nothing but say it's locked, so it can't be sold by
-- a click or a drag; the guard still shows the tooltip, and Alt-click
-- unlocks. Sell junk skips locked items. The guard is our own frame over
-- Blizzard's button, so Blizzard's click code is never touched (no taint).
local function Locked(itemID)
    return db and db.locks ~= false and itemID ~= nil and type(db.locked) == "table" and db.locked[itemID] == true
end
AetherPack_IsLocked = Locked
local function ItemNameOf(link) return link and link:match("%[(.-)%]") or "that item" end
local RefreshAll                                     -- set below

local function ToggleLock(bag, slot)
    if not db or db.locks == false then return end
    local icon, _, _, _, link, itemID = SlotInfo(bag, slot)
    if not (icon and itemID) then return end
    db.locked = type(db.locked) == "table" and db.locked or {}
    if db.locked[itemID] then
        db.locked[itemID] = nil
        print(PREFIX .. ItemNameOf(link) .. " unlocked.")
    else
        db.locked[itemID] = true
        print(PREFIX .. ItemNameOf(link) .. " locked: it can't be sold. Alt-click it again to unlock.")
    end
    if RefreshAll then RefreshAll() end
end
AetherPack_ToggleLock = ToggleLock

local function LockBits(b)
    if b.aetherLock then return end
    local f = CreateFrame("Frame", nil, b)
    f:SetSize(13, 13)
    f:SetPoint("TOPLEFT", b, "TOPLEFT", 2, -2)
    f:SetFrameLevel((b:GetFrameLevel() or 1) + 4)
    local t = f:CreateTexture(nil, "OVERLAY")
    t:SetAllPoints()
    t:SetTexture("Interface\\AddOns\\AetherHub\\Media\\pack_lockbadge")
    f.tex = t
    b.aetherLock = f
    -- the vendor guard
    local g = CreateFrame("Button", nil, b)
    g:SetAllPoints(b)
    g:SetFrameLevel((b:GetFrameLevel() or 1) + 6)
    g:RegisterForClicks("AnyUp")
    if g.RegisterForDrag then g:RegisterForDrag("LeftButton") end
    g:SetScript("OnClick", function(_, mouse)
        if mouse == "LeftButton" and IsAltKeyDown and IsAltKeyDown() then ToggleLock(b.aetherBag, b.aetherSlot); return end
        local _, _, _, _, link = SlotInfo(b.aetherBag, b.aetherSlot)
        if UIErrorsFrame then UIErrorsFrame:AddMessage(ItemNameOf(link) .. " is locked. Alt-click it to unlock.", 1, 0.69, 0) end
    end)
    g:SetScript("OnDragStart", function() end)
    g:SetScript("OnEnter", function()
        GameTooltip:SetOwner(b, "ANCHOR_RIGHT")
        pcall(GameTooltip.SetBagItem, GameTooltip, b.aetherBag, b.aetherSlot)
        if db and db.markTips == false then GameTooltip:AddLine("Locked: can't be sold. Alt-click to unlock.", 1, 0.69, 0) end
        GameTooltip:Show()
    end)
    g:SetScript("OnLeave", function() GameTooltip:Hide() end)
    g:Hide()
    b.aetherGuard = g
end

local function UpdateLock(b, bag, slot, icon, itemID)
    b.aetherBag, b.aetherSlot = bag, slot
    if not b.aetherAltHook then
        -- Alt-click locks or unlocks (after Blizzard's own click, which does
        -- nothing on an Alt-click)
        b.aetherAltHook = true
        b:HookScript("OnClick", function(_, mouse)
            if mouse == "LeftButton" and IsAltKeyDown and IsAltKeyDown()
                and not (IsShiftKeyDown and IsShiftKeyDown()) and not (IsControlKeyDown and IsControlKeyDown()) then
                ToggleLock(b.aetherBag, b.aetherSlot)
            elseif mouse == "RightButton" and not (IsModifierKeyDown and IsModifierKeyDown()) and AetherPack_OfferSwap then
                AetherPack_OfferSwap(b.aetherBag, b.aetherSlot)   -- a bag right-clicked while every bag slot is full (Dec 8)
            end
        end)
    end
    local locked = icon ~= nil and Locked(itemID)
    if locked or b.aetherLock then LockBits(b) end
    if not b.aetherLock then return end
    b.aetherLock:SetShown(locked)
    local guard = locked and win and win.atMerchant or false
    if not (InCombatLockdown and InCombatLockdown()) then b.aetherGuard:SetShown(guard) end
end

-- ==========================================
-- RECIPES: ALREADY KNOWN / NEEDS MORE SKILL (user, Dec 8 04:17 "go")
-- ==========================================
-- Read from the item's own tooltip (the game says "Already known", or a red
-- "Requires Cooking (125)"): known -> a gray check (top right) and a dimmed
-- icon; needs more skill -> the skill it needs in small red at the bottom
-- ("125"); ready to learn -> shown as usual.
local scanTip
local function TipLines(bag, slot)
    local lines = {}
    if C_TooltipInfo and C_TooltipInfo.GetBagItem then
        local ok, data = pcall(C_TooltipInfo.GetBagItem, bag, slot)
        if ok and type(data) == "table" and type(data.lines) == "table" then
            for _, l in ipairs(data.lines) do
                local c = l.leftColor
                lines[#lines + 1] = { text = l.leftText, r = c and c.r, g = c and c.g, b = c and c.b }
                local rc = l.rightColor
                if l.rightText then lines[#lines + 1] = { text = l.rightText, r = rc and rc.r, g = rc and rc.g, b = rc and rc.b, right = true } end
            end
            return lines
        end
    end
    if not scanTip then
        scanTip = CreateFrame("GameTooltip", "AetherPackScanTip", nil, "GameTooltipTemplate")
    end
    scanTip:SetOwner(WorldFrame, "ANCHOR_NONE")
    scanTip:ClearLines()
    pcall(scanTip.SetBagItem, scanTip, bag, slot)
    for i = 1, (scanTip:NumLines() or 0) do
        local fs = _G["AetherPackScanTipTextLeft" .. i]
        if fs then
            local r, g, b = fs:GetTextColor()
            lines[#lines + 1] = { text = fs:GetText(), r = r, g = g, b = b }
        end
        local rs = _G["AetherPackScanTipTextRight" .. i]
        if rs and rs:IsShown() then
            local r, g, b = rs:GetTextColor()
            lines[#lines + 1] = { text = rs:GetText(), r = r, g = g, b = b, right = true }
        end
    end
    scanTip:Hide()
    return lines
end
local function IsRed(l) return l.r and l.r > 0.9 and (l.g or 1) < 0.3 and (l.b or 1) < 0.3 end
local function Plain(v) return type(v) == "string" and not IsSecret(v) end
-- What an item's tooltip says (Dec 8): recipe = "known" / the skill it
-- needs ("125") / nil; bound = Soulbound; unusable = any red requirement
-- line (level, class, armor or weapon type, skill) on an item that isn't a
-- recipe. Kept per slot and item until the bags, your level or skills change
-- (tooltips aren't read on every refresh).
local factCache = {}
local function ClearFacts() factCache = {} end
local function ItemFacts(bag, slot, link)
    local key = bag .. ":" .. slot .. ":" .. tostring(link)
    local f = factCache[key]
    if f then return f end
    f = {}
    local known = ITEM_SPELL_KNOWN or "Already known"
    local bound = ITEM_SOULBOUND or "Soulbound"
    for _, l in ipairs(TipLines(bag, slot)) do
        local t = l.text
        if Plain(t) then
            if t == known then f.recipe = "known"
            elseif t == bound then f.bound = true
            elseif IsRed(l) then
                f.red = true
                local level = t:match("%((%d+)%)")
                if level and t:find("^" .. (REQUIRES_LABEL or "Requires")) and not f.recipe then f.recipe = level end
            end
        end
    end
    -- the game's own answer, where it has one
    if C_Item and C_Item.IsBound and ItemLocation and ItemLocation.CreateFromBagAndSlot then
        local ok, v = pcall(function() return C_Item.IsBound(ItemLocation:CreateFromBagAndSlot(bag, slot)) end)
        if ok and type(v) == "boolean" and not IsSecret(v) then f.bound = v end
    end
    factCache[key] = f
    return f
end
-- "known", or the skill it needs ("125"), or nil.
local function RecipeState(bag, slot)
    local _, _, _, _, link = SlotInfo(bag, slot)
    return ItemFacts(bag, slot, link).recipe
end
AetherPack_RecipeState = RecipeState
AetherPack_ClearFacts = ClearFacts

local function UpdateRecipe(b, bag, slot, icon, itemID)
    local isRecipe = icon ~= nil and ItemClass(itemID) == 9
    local state = isRecipe and RecipeState(bag, slot) or nil
    if state and not b.aetherKnown then
        local f = CreateFrame("Frame", nil, b)
        f:SetSize(13, 13)
        f:SetPoint("TOPRIGHT", b, "TOPRIGHT", -2, -2)
        f:SetFrameLevel((b:GetFrameLevel() or 1) + 4)
        local t = f:CreateTexture(nil, "OVERLAY")
        t:SetAllPoints()
        t:SetTexture("Interface\\AddOns\\AetherHub\\Media\\pack_knownbadge")
        f.tex = t
        b.aetherKnown = f
        local fs = b:CreateFontString(nil, "OVERLAY", "AetherFontHighlightSmall")
        fs:SetPoint("BOTTOMLEFT", b, "BOTTOMLEFT", 2, 2)
        fs:SetTextColor(1, 0.3, 0.3)
        b.aetherSkill = fs
    end
    if b.aetherKnown then
        b.aetherKnown:SetShown(state == "known")
        -- a bag badge holds the top right: the check moves to the bottom left
        b.aetherKnown:ClearAllPoints()
        if b.aetherBagKind then b.aetherKnown:SetPoint("BOTTOMLEFT", b, "BOTTOMLEFT", 2, 2)
        else b.aetherKnown:SetPoint("TOPRIGHT", b, "TOPRIGHT", -2, -2) end
        b.aetherSkill:SetText((state and state ~= "known") and state or "")
        b.aetherSkill:SetShown(state ~= nil and state ~= "known")
    end
    local tex = b.icon or b.Icon
    if type(tex) == "table" and tex.SetAlpha then tex:SetAlpha(state == "known" and 0.45 or 1) end
end

-- ==========================================
-- SOULBOUND, CAN'T USE, LOCKED (user, Dec 8 04:30-04:46: mockups
-- mock/pack_bound.py A and mock/pack_lockshade.py L1)
-- ==========================================
-- Soulbound (Dec 8 08:02, mock/pack_bound_blue.py B3; the navy band was
-- hard to see on dark art): a dark 1-unit gap, then a thin Aether-blue line,
-- inside the quality frame. Drawn UNDER the frame's lines (ARTWORK 6 vs 7)
-- so the outer quality line always stays on top, and the frame's faint inner
-- line steps aside while it shows. Can't use: the art tinted red.
-- Locked (Alt-click): a soft gold wash over the art, under the padlock.
-- Switch: db.marks (Hub, Bags & Items; /pack marks on|off).
local BAND_PARTS = {                 -- inset, width, color
    { 1, 1,   { 0.03, 0.04, 0.06 } },   -- the dark gap
    { 2, 1.5, { 0.3, 0.65, 1 } },       -- the Aether-blue line
}
local function MarkBits(b)
    if b.aetherBand then return end
    b.aetherBand = {}
    for _, part in ipairs(BAND_PARTS) do
        local inset, w, c = part[1], part[2], part[3]
        for _, side in ipairs({ "TOP", "BOTTOM", "LEFT", "RIGHT" }) do
            local t = b:CreateTexture(nil, "ARTWORK", nil, 6)
            t:SetColorTexture(c[1], c[2], c[3], 1)
            if side == "TOP" or side == "BOTTOM" then
                local dy = side == "TOP" and -inset or inset
                t:SetPoint(side .. "LEFT", b, side .. "LEFT", inset, dy); t:SetPoint(side .. "RIGHT", b, side .. "RIGHT", -inset, dy); t:SetHeight(w)
            else
                local dx = side == "LEFT" and inset or -inset
                t:SetPoint("TOP" .. side, b, "TOP" .. side, dx, -inset); t:SetPoint("BOTTOM" .. side, b, "BOTTOM" .. side, dx, inset); t:SetWidth(w)
            end
            t:Hide()
            b.aetherBand[#b.aetherBand + 1] = t
        end
    end
    local w = b:CreateTexture(nil, "ARTWORK", nil, 1)       -- over the art, under the count and the frame
    w:SetColorTexture(1, 0.69, 0, 0.22)                     -- Aether gold, soft
    w:SetPoint("TOPLEFT", b, "TOPLEFT", 1, -1); w:SetPoint("BOTTOMRIGHT", b, "BOTTOMRIGHT", -1, 1)
    w:Hide()
    b.aetherWash = w
end

local function UpdateMarks(b, bag, slot, icon, itemID, link)
    local on = db and db.marks ~= false
    local facts = (on and icon) and ItemFacts(bag, slot, link) or {}
    local isRecipe = icon ~= nil and ItemClass(itemID) == 9
    local bound = facts.bound and true or false
    local unusable = (facts.red and not isRecipe) and true or false
    local lockedByYou = on and icon ~= nil and Locked(itemID)
    if bound or lockedByYou or b.aetherBand then MarkBits(b) end
    if b.aetherBand then
        for _, t in ipairs(b.aetherBand) do t:SetShown(bound) end
        -- the frame's faint inner line (parts 5-8) steps aside for the gap
        if type(b.aetherFrame) == "table" then
            for i = 5, 8 do local p = b.aetherFrame[i]; if p and p[1].SetAlpha then p[1]:SetAlpha(bound and 0 or 1) end end
        end
        b.aetherWash:SetShown(lockedByYou)
    end
    local tex = b.icon or b.Icon
    if type(tex) == "table" and tex.SetVertexColor then
        if unusable then tex:SetVertexColor(1, 0.35, 0.35) else tex:SetVertexColor(1, 1, 1) end
    end
end

-- ==========================================
-- WHAT THE MARKS MEAN, IN THE TOOLTIP (user, Dec 8 04:54-04:56: "users not
-- intimately familiar with our addons may not be able to intuit the meaning
-- behind the various glows or highlights" - option 1)
-- ==========================================
-- Hover an item in AetherPack: a short line for each mark it wears, the
-- mark's name in its own color. Switch: db.markTips (Hub, /pack marktips).
local MARK_LINES = {
    bound    = { "|cff4da6ffBlue inner line:|r ", "soulbound" },
    red      = { "|cffff5959Red tint:|r ", "you can't use this yet" },
    locked   = { "|cffffb000Gold padlock:|r ", "locked, can't be sold. Alt-click to unlock." },
    known    = { "|cffaab0bbGray check:|r ", "you already know this" },
    skill    = { "|cffff5959Red number:|r ", "the skill you need to learn it" },
}
local function MarkLines(b)
    if not (db and db.markTips ~= false) then return nil end
    local bag, slot = b.aetherBag, b.aetherSlot
    if not (bag and slot) then return nil end
    local icon, _, _, _, link, itemID = SlotInfo(bag, slot)
    if not icon then return nil end
    local out = {}
    local function Add(k) local m = MARK_LINES[k]; out[#out + 1] = m[1] .. m[2] end
    local isRecipe = ItemClass(itemID) == 9
    if db.marks ~= false then
        local f = ItemFacts(bag, slot, link)
        if f.bound then Add("bound") end
        if f.red and not isRecipe then Add("red") end
    end
    if Locked(itemID) then Add("locked") end
    if isRecipe then
        local st = RecipeState(bag, slot)
        if st == "known" then Add("known") elseif st then Add("skill") end
    end
    local kind = db.marks ~= false and BagKind(bag)
    if kind then local k = BAG_KINDS[kind]; out[#out + 1] = "|cffffb000" .. k.letter .. ":|r " .. k.what end
    return #out > 0 and out or nil
end
AetherPack_MarkLines = MarkLines

local function AddMarkLines(tip)
    if tip ~= GameTooltip then return end
    local owner = tip.GetOwner and tip:GetOwner()
    if type(owner) ~= "table" or not owner.aetherBag or not owner.aetherSlot then return end
    if owner.aetherTipAt == tip.aetherBuild then return end          -- once per tooltip
    local lines = MarkLines(owner)
    if not lines then return end
    owner.aetherTipAt = tip.aetherBuild
    tip:AddLine(" ")
    for _, l in ipairs(lines) do tip:AddLine(l, 0.85, 0.87, 0.9, true) end
    tip:Show()
end
AetherPack_TestAddMarkLines = AddMarkLines
do
    local function Built(tip) tip.aetherBuild = (tip.aetherBuild or 0) + 1; pcall(AddMarkLines, tip) end
    if TooltipDataProcessor and TooltipDataProcessor.AddTooltipPostCall and Enum and Enum.TooltipDataType then
        TooltipDataProcessor.AddTooltipPostCall(Enum.TooltipDataType.Item, Built)
    elseif GameTooltip and GameTooltip.HookScript then
        GameTooltip:HookScript("OnTooltipSetItem", Built)
    end
end

local function UpdateButton(b, bag, slot, noSearch)
    local icon, count, locked, quality, link, itemID = SlotInfo(bag, slot)
    b.aetherLink = link
    pcall(SetItemButtonTexture, b, icon)
    -- Empty: the pack's dim navy, not the game's empty-slot art (Dec 8, look A)
    local art = b.icon or b.Icon or (b.GetName and b:GetName() and _G[b:GetName() .. "IconTexture"])
    if type(art) == "table" and art.SetAlpha then art:SetAlpha(icon and 1 or 0) end
    if not icon and not b.aetherEmpty and b.CreateTexture then
        local t = b:CreateTexture(nil, "BACKGROUND", nil, 1)
        t:SetAllPoints()
        t:SetColorTexture(0.063, 0.078, 0.125, 1)
        b.aetherEmpty = t
    end
    if b.aetherEmpty then b.aetherEmpty:SetShown(not icon) end
    pcall(SetItemButtonCount, b, count or 0)
    pcall(SetItemButtonDesaturated, b, locked and true or false)
    if SetItemButtonQuality then pcall(SetItemButtonQuality, b, quality, itemID) end
    SlotQuality(b, icon and quality or nil, icon ~= nil)
    if b.UpdateCooldown then pcall(b.UpdateCooldown, b, icon)
    elseif ContainerFrame_UpdateCooldown then pcall(ContainerFrame_UpdateCooldown, bag, b) end
    -- "New item" glow: only for items the game says are new (it clears
    -- when you hover them), never for everything after a reload.
    local isNew = false
    if icon and C_NewItems and C_NewItems.IsNewItem then
        local ok, v = pcall(C_NewItems.IsNewItem, bag, slot)
        isNew = ok and v and not IsSecret(v) or false
    end
    if type(b.NewItemTexture) == "table" then
        if isNew then
            local atlas = NEW_ITEM_ATLAS_BY_QUALITY and quality and NEW_ITEM_ATLAS_BY_QUALITY[quality]
            if atlas then b.NewItemTexture:SetAtlas(atlas) else b.NewItemTexture:SetAtlas("bags-glow-white") end
            b.NewItemTexture:Show()
        else
            b.NewItemTexture:Hide()
        end
    end
    if type(b.BattlepayItemTexture) == "table" then b.BattlepayItemTexture:Hide() end
    for _, anim in ipairs({ b.flashAnim, b.newitemglowAnim }) do
        if type(anim) == "table" then
            if isNew then
                if not anim:IsPlaying() then anim:Play() end
            elseif anim:IsPlaying() then
                anim:Stop()
            end
        end
    end
    -- Special-bag badge (user, Nov 30 07:51, look B1; Dec 8 16:16, every
    -- special bag, mock/bag_badges.py A): a small gold letter in a navy disc,
    -- top right, so you can tell what throwing out won't free a regular slot.
    -- The items stay in their own sections. Under the marks switch.
    local kind = icon ~= nil and db and db.marks ~= false and BagKind(bag) or nil
    if kind and not b.aetherR then
        local f = CreateFrame("Frame", nil, b)
        f:SetSize(13, 13)
        f:SetPoint("TOPRIGHT", b, "TOPRIGHT", -2, -2)
        f:SetFrameLevel((b:GetFrameLevel() or 1) + 4)
        local t = f:CreateTexture(nil, "OVERLAY")
        t:SetAllPoints()
        f.tex = t
        b.aetherR = f
    end
    if b.aetherR then
        if kind and b.aetherR.kind ~= kind then
            b.aetherR.tex:SetTexture("Interface\\AddOns\\AetherHub\\Media\\" .. BAG_KINDS[kind].tex)
            b.aetherR.kind = kind
        end
        b.aetherR:SetShown(kind ~= nil)
    end
    b.aetherBagKind = kind
    UpdateLock(b, bag, slot, icon, itemID)
    UpdateRecipe(b, bag, slot, icon, itemID)
    UpdateMarks(b, bag, slot, icon, itemID, link)
    -- Search: dim what doesn't match.
    local match = noSearch or searchText == "" or (link and ItemName(link):lower():find(searchText, 1, true))
    b:SetAlpha(match and 1 or 0.25)
end

-- Space colors: one green (SPACE_GREEN, easy to swap), the Aether gold and a
-- soft red. Gold is the suite's only yellow.
local SPACE_GREEN = { 0.133, 0.902, 0.314 }   -- #22e650, "vivid green"
local SPACE_GOLD  = { 1, 0.69, 0 }
local SPACE_RED   = { 0.94, 0.37, 0.33 }
local SPACE_WHITE = { 1, 1, 1 }
local AMMO_WARN = 0.5      -- Warning at half a full quiver or ammo pouch, or less
local AMMO_LOW  = 300      -- Low (pulsing) at this much ammo or less
local SHARDS_LOW = 3
-- Soul Shards are Unique (32) in Forever, as in Classic since 3.1: the most a
-- warlock can carry (shards in the bank count too), soul bag or not.
local SHARD_CAP = 32
local DEP_INK_W = 227      -- where the "No swaps. Just drops." ink ends in the deposit row
local SIDE_MIN_W = 135     -- room the space rows need beside the ink
local ROW_H = 15

-- Green with room to spare, gold in the last 25%, red in the last 10% (and full).
SpaceColor = function(used, total)
    local left = total > 0 and (total - used) / total or 1
    if left <= 0.10 then return SPACE_RED end
    if left <= 0.25 then return SPACE_GOLD end
    return SPACE_GREEN
end

-- One space row: a label on the left; on the right the value, with an
-- optional word in front of it ("Warning", or "Low", which pulses).
SpaceRow = function(i)
    local r = win.bars[i]
    if r then return r end
    r = CreateFrame("Frame", nil, win)
    r:SetHeight(ROW_H)
    r:EnableMouse(true)
    r.label = r:CreateFontString(nil, "OVERLAY", "AetherFontHighlightSmall")
    r.label:SetPoint("LEFT", 0, 0)
    r.label:SetTextColor(0.78, 0.8, 0.84)
    r.value = r:CreateFontString(nil, "OVERLAY", "AetherFontNormalSmall")
    r.value:SetPoint("RIGHT", 0, 0)
    r.word = r:CreateFontString(nil, "OVERLAY", "AetherFontNormalSmall")
    r.word:SetPoint("RIGHT", r.value, "LEFT", -4, 0)
    -- The Low pulse: fades to 35% and back, about once a second.
    r.pulse = r.word:CreateAnimationGroup()
    r.pulse:SetLooping("BOUNCE")
    local fade = r.pulse:CreateAnimation("Alpha")
    fade:SetFromAlpha(1); fade:SetToAlpha(0.35); fade:SetDuration(0.5)
    if fade.SetSmoothing then fade:SetSmoothing("IN_OUT") end
    r:SetScript("OnEnter", function(self)
        if not self.tip then return end
        GameTooltip:SetOwner(self, "ANCHOR_TOP")
        GameTooltip:SetText(self.label:GetText() or "", 1, 0.69, 0)
        for _, line in ipairs(self.tip) do GameTooltip:AddLine(line, 1, 1, 1, true) end
        GameTooltip:Show()
    end)
    r:SetScript("OnLeave", function() GameTooltip:Hide() end)
    win.bars[i] = r
    return r
end

local function Header(key, title)
    local h = headers[key]
    if not h then
        h = CreateFrame("Button", nil, win)
        h:SetHeight(18)
        h.text = h:CreateFontString(nil, "OVERLAY", "AetherFontNormal")
        h.text:SetPoint("LEFT", 2, 0)
        h.line = h:CreateTexture(nil, "ARTWORK")
        h.line:SetColorTexture(0.3, 0.65, 1, 0.35)
        h.line:SetHeight(1)
        h.line:SetPoint("LEFT", h.text, "RIGHT", 8, 0)
        h.line:SetPoint("RIGHT", h, "RIGHT", 0, 0)
        h.hint = h:CreateFontString(nil, "OVERLAY", "AetherFontHighlightSmall")   -- what to buy (ammo heading)
        h.hint:SetPoint("RIGHT", h, "RIGHT", 0, 0)
        h.hint:Hide()
        h.show = h:CreateFontString(nil, "OVERLAY", "AetherFontHighlightSmall")   -- "Show" when folded
        h.show:SetPoint("RIGHT", h, "RIGHT", 0, 0)
        h.show:SetTextColor(0.43, 0.67, 1)
        h:SetScript("OnClick", function()
            db.collapsed[key] = not db.collapsed[key]
            AetherPack_Layout()
        end)
        h:SetScript("OnEnter", function(self)
            GameTooltip:SetOwner(self, "ANCHOR_TOP")
            GameTooltip:SetText("Click to " .. (db.collapsed[key] and "open" or "fold") .. " this section", 1, 1, 1)
            GameTooltip:Show()
        end)
        h:SetScript("OnLeave", function() GameTooltip:Hide() end)
        headers[key] = h
    end
    return h
end

-- The Ammo heading (user idea, Nov 25): what you shoot, how many you carry,
-- and what to buy, e.g. "Arrows: 1,240" ... "buy 9 stacks to fill".
-- Arrows with a bow or crossbow (or a quiver), bullets with a gun (or an
-- ammo pouch); warlocks see their soul shards and the room left for them.
-- Returns name, count text, hint, hint color (or nil for other classes).
local function AmmoHeading(st)
    local function Num(n) return FormatLargeNumber and FormatLargeNumber(n) or tostring(n) end
    if UsesAmmo() then
        local word = "Arrows"
        local id = GetInventoryItemID and GetInventoryItemID("player", 18)
        local instant = (C_Item and C_Item.GetItemInfoInstant) or GetItemInfoInstant
        if id and instant then
            local _, _, _, _, _, classID, subClassID = instant(id)
            if classID == 2 and subClassID == 3 then word = "Bullets" end
        elseif st.pouch then word = "Bullets" end
        if not id and st.pouch then word = "Bullets" end
        local hint, col
        local cap = st.quiverSlots * (st.ammoStack or 200)
        if cap > 0 then
            local room = math.max(0, cap - (st.quiverAmmo or 0))
            local stacks = math.floor(room / (st.ammoStack or 200))
            if stacks >= 1 then
                hint = "buy " .. stacks .. (stacks == 1 and " stack" or " stacks") .. " to fill"
                col = (st.ammo <= AMMO_LOW) and SPACE_RED or { 0.92, 0.93, 0.96 }
            else
                hint = (st.pouch and "pouch" or "quiver") .. " full"
                col = SPACE_GREEN
            end
        end
        return word, Num(st.ammo), hint, col
    end
    if MyClass() == "WARLOCK" then
        -- like a quiver: your shards against the cap, and the room left
        -- (the soul bag's or the cap's, whichever runs out first)
        local hint, col
        local toCap = math.max(0, SHARD_CAP - st.shards)
        if toCap == 0 then
            hint, col = "at the " .. SHARD_CAP .. " cap", SPACE_GREEN
        elseif st.soulSlots > 0 and st.soulFree < toCap then
            if st.soulFree > 0 then hint, col = "room for " .. st.soulFree .. " more", { 0.92, 0.93, 0.96 }
            else hint, col = "soul bag full", SPACE_GREEN end
        else
            hint, col = "room for " .. toCap .. " more", { 0.92, 0.93, 0.96 }
        end
        return "Soul shards", Num(st.shards) .. " / " .. SHARD_CAP, hint, col
    end
    return nil
end

-- Sorts the bags into sections and lays the window out.
local function AfterPackLayout()
    if AetherPack_PlaceBagWindows and win and win:IsShown() and not db.bagStack then AetherPack_PlaceBagWindows() end
end
-- packDirty: the bags changed since the last layout while the pack was
-- closed. Item buttons can't be made or moved in a fight, so the pack lays
-- itself out (hidden) shortly after login and again the moment a fight
-- starts (PLAYER_REGEN_DISABLED comes just before the lockdown): opening it
-- in combat then shows your items, not an empty frame (user Dec 21 12:43,
-- "pack only opened the top panel"; tools/soak_pack_test.py).
local packDirty = true
local function PreLayout()
    if win and packDirty and not win:IsShown() and not InCombatLockdown() then AetherPack_Layout() end
end
function AetherPack_Layout()
    if not win then return end
    if InCombatLockdown() then layoutPending = true; return end
    layoutPending = false
    packDirty = false
    local groups = {}
    for _, s in ipairs(SECTIONS) do groups[s.key] = {} end
    local free, ammoFree, soulFree, junkValue = 0, 0, 0, 0
    for _, bag in ipairs(BAGS) do
        local ammoBag, soulBag, reagentBag = IsAmmoBag(bag), IsSoulBag(bag), IsReagentBag(bag)
        for slot = 1, NumSlots(bag) do
            local b = ButtonFor(bag, slot)
            local icon, count, _, quality, link, itemID = SlotInfo(bag, slot)
            local entry = { b = b, bag = bag, slot = slot, quality = quality or -1, name = ItemName(link) }
            if icon then
                local key = SectionFor(bag, slot, quality, itemID)
                if key == "junk" and not Locked(itemID) then junkValue = junkValue + SellPrice(link) * (count or 1) end
                table.insert(groups[key], entry)
            else
                if reagentBag then -- reagent-only space: not counted as free bag space
                elseif ammoBag then ammoFree = ammoFree + 1
                elseif soulBag then soulFree = soulFree + 1
                else free = free + 1 end
                table.insert(groups.empty, entry)
            end
        end
    end
    -- Hide buttons for bags that got smaller or removed.
    for bag, list in pairs(buttons) do
        for slot, b in pairs(list) do
            if slot > NumSlots(bag) then b:Hide() end
        end
    end

    local cols = db.columns
    local width = PAD * 2 + cols * BUTTON + (cols - 1) * GAP
    local y = -62     -- below the title and search box
    local st0 = Stats()
    for _, s in ipairs(SECTIONS) do
        local list = groups[s.key]
        local title = s.key == "ammo" and FirstSectionTitle() or s.title
        local h = Header(s.key, title)
        -- Out of arrows (user, Nov 30 07:48): keep the Ammo heading, so
        -- "Arrows: 0 ... buy N stacks to fill" still says what to buy.
        local keepAmmo = s.key == "ammo" and UsesAmmo()
        if #list == 0 and not keepAmmo then
            h:Hide()
            for _, e in ipairs(list) do e.b:Hide() end
        else
            table.sort(list, function(a, b)
                if a.quality ~= b.quality then return a.quality > b.quality end
                if a.name ~= b.name then return a.name < b.name end
                if a.bag ~= b.bag then return a.bag < b.bag end
                return a.slot < b.slot
            end)
            local label = title .. "  |cff9d9d9d" .. #list .. "|r"
            if s.key == "junk" and junkValue > 0 then
                label = label .. "  " .. AetherCoins(junkValue)
            end
            if s.key == "empty" and (ammoFree > 0 or soulFree > 0) then
                label = s.title .. "  |cff9d9d9d" .. free
                    .. (ammoFree > 0 and (" (+" .. ammoFree .. " ammo)") or "")
                    .. (soulFree > 0 and (" (+" .. soulFree .. " soul bag)") or "") .. "|r"
            end
            local hint
            if s.key == "ammo" then
                local name, count, hintText, hintColor = AmmoHeading(st0)
                if name then
                    label = name .. ":  |cff9d9d9d" .. count .. "|r"
                    hint, hintColor = hintText, hintColor
                    if hint then h.hint:SetText(hint); h.hint:SetTextColor(hintColor[1], hintColor[2], hintColor[3]) end
                end
            end
            h.hint:SetShown(hint ~= nil and not db.collapsed[s.key])
            h.text:SetText(label)
            h.line:ClearAllPoints()
            h.line:SetPoint("LEFT", h.text, "RIGHT", 8, 0)
            if hint and not db.collapsed[s.key] then
                h.line:SetPoint("RIGHT", h.hint, "LEFT", -8, 0)
            elseif db.collapsed[s.key] then
                h.show:SetText(s.key == "empty" and "Show empty" or "Show")
                h.show:Show()
                h.line:SetPoint("RIGHT", h.show, "LEFT", -8, 0)
            else
                h.show:Hide()
                h.line:SetPoint("RIGHT", h, "RIGHT", 0, 0)
            end
            h:ClearAllPoints()
            h:SetPoint("TOPLEFT", win, "TOPLEFT", PAD, y)
            h:SetPoint("RIGHT", win, "RIGHT", -PAD, 0)
            h:Show()
            y = y - 20
            if db.collapsed[s.key] then
                for _, e in ipairs(list) do e.b:Hide() end
            else
                for i, e in ipairs(list) do
                    local col = (i - 1) % cols
                    local row = math.floor((i - 1) / cols)
                    e.b:ClearAllPoints()
                    e.b:SetPoint("TOPLEFT", win, "TOPLEFT", PAD + col * (BUTTON + GAP), y - row * (BUTTON + GAP))
                    UpdateButton(e.b, e.bag, e.slot)
                    e.b:Show()
                end
                y = y - math.ceil(#list / cols) * (BUTTON + GAP) - 6
            end
        end
    end
    -- Space and supply at the bottom: short colored values instead of bars
    -- (see SpaceColor), full numbers in each row's tooltip.
    local st = Stats()
    local rows = {}
    local function Num(n) return FormatLargeNumber and FormatLargeNumber(n) or tostring(n) end
    local bagFree = st.bagTotal - st.bagUsed
    rows[#rows + 1] = { label = "Bags", value = bagFree <= 0 and "Full" or (bagFree .. " free"),
        color = SpaceColor(st.bagUsed, st.bagTotal),
        tip = { st.bagUsed .. " of " .. st.bagTotal .. " slots used", bagFree .. " free" } }
    if st.rbSlots > 0 then
        local rbFree = st.rbSlots - st.rbUsed
        rows[#rows + 1] = { label = "Reagent", value = rbFree <= 0 and "Full" or (rbFree .. " free"),
            color = SpaceColor(st.rbUsed, st.rbSlots),
            tip = { "Reagent bag: " .. st.rbUsed .. " of " .. st.rbSlots .. " slots used", rbFree .. " free" } }
    end
    if UsesAmmo() then
        local cap = st.quiverSlots * st.ammoStack
        local word, wordColor, pulse
        if st.ammo <= AMMO_LOW then word, wordColor, pulse = "Low", SPACE_RED, true
        elseif cap > 0 and st.ammo <= cap * AMMO_WARN then word, wordColor = "Warning", SPACE_GOLD end
        local tip = { Num(st.ammo) .. " ammo" }
        if cap > 0 then
            tip[1] = Num(st.ammo) .. " of " .. Num(cap) .. " ammo"
            tip[2] = st.quiverFree .. " quiver slot" .. (st.quiverFree == 1 and "" or "s") .. " free"
        else
            tip[2] = "No quiver or ammo pouch"
        end
        tip[#tip + 1] = "|cff999999Warning at half a full quiver, Low at " .. AMMO_LOW .. " or less.|r"
        rows[#rows + 1] = { label = "Ammo", value = Num(st.ammo), color = SPACE_WHITE,
            word = word, wordColor = wordColor, pulse = pulse, tip = tip }
    end
    if MyClass() == "WARLOCK" then
        local low = st.shards < SHARDS_LOW
        rows[#rows + 1] = { label = "Shards", value = tostring(st.shards), color = SPACE_WHITE,
            word = low and "Low" or nil, wordColor = SPACE_RED, pulse = low,
            tip = { st.shards .. " of " .. SHARD_CAP .. " soul shards"
                .. (st.soulSlots > 0 and (" (soul bag: " .. st.soulSlots .. " slots, " .. st.soulFree .. " free)") or ""),
                "|cff999999You can carry " .. SHARD_CAP .. " at most, counting any in your bank.|r" } }
    end
    local reagents = {}
    for _, id in ipairs(CLASS_REAGENTS[MyClass()] or {}) do
        local n = st.reagents[id]
        if n then
            reagents[#reagents + 1] = (n <= 2 and "|cffe65a4d" or "|cffffffff") .. (REAGENT_NAMES[id] or id) .. " " .. n .. "|r"
        end
    end

    -- The deposit slot gets a row of its own under the last section (right
    -- under Free slots when that's folded), lined up with the item grid's
    -- first column. The space rows sit to the right of its hint when there's
    -- room; in a narrow window, under it. Class reagents go full width below.
    local depBox = win.depositBox
    local sideX = PAD + DEP_INK_W + 8
    local side = db.deposit and (width - PAD - sideX) >= SIDE_MIN_W
    local top = y
    if db.deposit then
        depBox:ClearAllPoints()
        depBox:SetPoint("TOPLEFT", win, "TOPLEFT", PAD, y + 2)
        depBox:Show()
    else
        depBox:Hide()
    end
    local x0, x1, ry
    if side then
        x0, x1 = sideX, width - PAD
        ry = top - math.max(0, math.floor((DEP_H - #rows * ROW_H) / 2))   -- centered beside the slot
    else
        if db.deposit then y = y - DEP_H end
        y = y - 4
        x0, x1 = PAD, math.min(width - PAD, PAD + 200)
        ry = y
    end
    for i, row in ipairs(rows) do
        local r = SpaceRow(i)
        r:ClearAllPoints()
        r:SetPoint("TOPLEFT", win, "TOPLEFT", x0, ry)
        r:SetWidth(x1 - x0)
        r.label:SetText(row.label)
        r.value:SetText(row.value)
        r.value:SetTextColor(row.color[1], row.color[2], row.color[3])
        r.word:SetText(row.word or "")
        if row.word then r.word:SetTextColor(row.wordColor[1], row.wordColor[2], row.wordColor[3]) end
        r.word:SetShown(row.word ~= nil)
        if row.pulse then
            if not r.pulse:IsPlaying() then r.pulse:Play() end
        else
            r.pulse:Stop(); r.word:SetAlpha(1)
        end
        r.tip = row.tip
        r:Show()
        ry = ry - ROW_H
    end
    for i = #rows + 1, #win.bars do
        local r = win.bars[i]; r.pulse:Stop(); r:Hide()
    end
    if side then
        y = math.min(top - DEP_H, ry) - 4
    else
        y = ry - 2
    end
    win.reagentLine:ClearAllPoints()
    if #reagents > 0 then
        win.reagentLine:SetPoint("TOPLEFT", win, "TOPLEFT", PAD, y)
        win.reagentLine:SetPoint("RIGHT", win, "RIGHT", -PAD, 0)
        win.reagentLine:SetText("|cffc8cdd7Reagents|r  " .. table.concat(reagents, "  "))
        win.reagentLine:Show()
        y = y - (win.reagentLine:GetStringHeight() or 12) - 4
    else
        win.reagentLine:Hide()
    end


    UpdateMoney()
    win.junkValue = junkValue
    win.sell:SetShown(win.atMerchant and junkValue > 0)
    -- Tidy shows when something could go in the bag made for it (Dec 8)
    local tidyN = (not InCombatLockdown() and AetherPack_TidyCount) and AetherPack_TidyCount() or 0
    win.tidy:SetShown(tidyN > 0)
    win.sell:ClearAllPoints(); win.tidy:ClearAllPoints()
    if win.sell:IsShown() and win.tidy:IsShown() then
        win.sell:SetPoint("BOTTOM", win, "BOTTOM", -42, 7)
        win.tidy:SetPoint("BOTTOM", win, "BOTTOM", 42, 7)
    else
        win.sell:SetPoint("BOTTOM", win, "BOTTOM", 0, 7)
        win.tidy:SetPoint("BOTTOM", win, "BOTTOM", 0, 7)
    end
    UpdateBackpackCount(st)
    AetherPack_UpdateDeposit(st)
    win:SetSize(width, -y + ((win.sell:IsShown() or win.tidy:IsShown()) and 34 or 10))
    AfterPackLayout()
end

-- Quick refresh of icons, counts and locks without moving anything (safe in combat).
local function RefreshButtons()
    for bag, list in pairs(buttons) do
        for slot, b in pairs(list) do
            if b:IsShown() then UpdateButton(b, bag, slot) end
        end
    end
end

-- ==========================================
-- DEPOSIT SLOT ("No swaps. Just drops.")
-- ==========================================
-- A drop target that never swaps: whatever you drop on it goes to a free
-- slot, through the game's own "put in bag" calls. Crafting reagents try the
-- reagent bag first; ammo, soul shards and the like try their special bag
-- first; everything else goes to your first regular bag with room.
local function FreeSlots(bag)
    local get = C.GetContainerNumFreeSlots or GetContainerNumFreeSlots
    if not get then return 0 end
    local ok, free = pcall(get, bag)
    if not ok or not free or IsSecret(free) then return 0 end
    return free
end

-- Does a quiver, ammo pouch or soul bag take this item? (bag type flags)
local function SpecialBagTakes(bag, itemID)
    local t = BagType(bag)
    if t == 0 or not itemID then return false end
    -- A bag never goes in a special bag: a soul bag's own family is "soul
    -- shards", so a spare Small Soul Pouch read as fitting a soul bag (user,
    -- Dec 8 14:20 video: "Only Soul Shards can be placed in that").
    local instant = (C_Item and C_Item.GetItemInfoInstant) or GetItemInfoInstant
    local okI, _, _, _, _, _, classID = pcall(instant, itemID)
    if okI and (classID == 1 or classID == 11) then return false end
    local family = (C_Item and C_Item.GetItemFamily or GetItemFamily)
    local ok, f = pcall(family, itemID)
    if not ok or type(f) ~= "number" or IsSecret(f) then return false end
    return bit and bit.band and bit.band(f, t) ~= 0 or false
end

local function IsCraftingReagent(itemID)
    local get = (C_Item and C_Item.GetItemInfo) or GetItemInfo
    if not get or not itemID then return false end
    local ok, r = pcall(function() return select(17, get(itemID)) end)
    if ok and r then return true end
    return false
end

-- The bag a dropped item should go to, or nil if there's no room for it.
local function DepositBag(itemID)
    if REAGENT_BAG and NumSlots(REAGENT_BAG) > 0 and FreeSlots(REAGENT_BAG) > 0 then
        if IsSoulBag(REAGENT_BAG) then
            if SpecialBagTakes(REAGENT_BAG, itemID) then return REAGENT_BAG end
        elseif IsCraftingReagent(itemID) then
            return REAGENT_BAG
        end
    end
    for bag = 1, 4 do      -- a quiver or soul bag that takes it
        if NumSlots(bag) > 0 and FreeSlots(bag) > 0 and SpecialBagTakes(bag, itemID) then return bag end
    end
    for bag = 0, 4 do      -- then the first regular bag with room
        if NumSlots(bag) > 0 and FreeSlots(bag) > 0 and BagType(bag) == 0 then return bag end
    end
end

local function Deposit()
    if not (CursorHasItem and CursorHasItem()) then return end
    local kind, itemID = GetCursorInfo()
    if kind ~= "item" then return end
    local bag = DepositBag(itemID)
    if not bag then
        if UIErrorsFrame then UIErrorsFrame:AddMessage("No room in your bags for that.", 1, 0.3, 0.3) end
        return
    end
    if bag == 0 then
        pcall(PutItemInBackpack)
    else
        local inv = (C.ContainerIDToInventoryID or ContainerIDToInventoryID)
        local ok, slot = pcall(inv, bag)
        if ok and slot then pcall(PutItemInBag, slot) end
    end
end

-- The deposit row (art: tools/gen_deposit_art.py for the slot, gen_deposit_ink.py
-- for the chalk lettering): 46 units tall. The slot (37) sits at its left, 3
-- units down; the ink (256 x 64 units: "NO SWAPS. JUST DROPS." and an arrow
-- curving back into the slot) has the slot's top-left at (0, 12) on it.
local DEP_SX, DEP_SY, DEP_SLOT = 0, 3, 37
local AMBER = { 1, 0.69, 0 }             -- the Aether gold
local FULL = { 0.9, 0.35, 0.3 }          -- the slot's rim and glow when your bags are full

-- Free regular slots in the slot; the rim and glow turn red when you're full.
function AetherPack_UpdateDeposit(st)
    if not win or not win.deposit then return end
    st = st or Stats()
    local free = st.bagTotal - st.bagUsed
    local d = win.deposit
    d.count:SetText(free)
    local c = free <= 0 and FULL or AMBER
    for _, t in ipairs(d.tint) do t:SetVertexColor(c[1], c[2], c[3], 1) end
    d.free = free
end

-- The number pulses (100% to 10% and back, 2.7 s): while you hold an item
-- (db.depositPulse "item", the default), all the time ("always"), or never ("off").
local function UpdatePulse()
    local d = win and win.deposit
    if not d or not d.pulse then return end
    local mode = db.depositPulse or "item"
    local want = d:IsVisible() and (mode == "always" or (mode == "item" and CursorHasItem and CursorHasItem() and true or false))
    if want and not d.pulse:IsPlaying() then d.pulse:Play()
    elseif not want and d.pulse:IsPlaying() then d.pulse:Stop() end
end
AetherPack_UpdatePulse = UpdatePulse

local function BuildDeposit()
    local MEDIA = "Interface\\AddOns\\AetherHub\\Media\\"
    local box = CreateFrame("Frame", nil, win)
    box:SetSize(DEP_W, DEP_H)
    local d = CreateFrame("Button", "AetherPackDeposit", box)
    d:SetSize(DEP_SLOT, DEP_SLOT)
    d:SetPoint("TOPLEFT", box, "TOPLEFT", DEP_SX, -DEP_SY)
    d:RegisterForClicks("LeftButtonUp")
    d.tint = {}
    local function Tex(parent, layer, sub, file, tinted, a)
        local t = parent:CreateTexture(nil, layer, nil, sub)
        t:SetTexture(MEDIA .. file)
        if tinted then
            t:SetVertexColor(AMBER[1], AMBER[2], AMBER[3], a or 1)
        end
        return t
    end
    -- the slot: dark well, soft glow and rays, darker middle, rim
    Tex(d, "BACKGROUND", 0, "dep_well"):SetAllPoints()
    local glow = Tex(d, "BORDER", 0, "dep_glow", true); glow:SetAllPoints()
    Tex(d, "BORDER", 1, "dep_dark"):SetAllPoints()
    local rim = Tex(d, "ARTWORK", 0, "dep_rim", true); rim:SetAllPoints()
    d.tint = { glow, rim }
    local hl = d:CreateTexture(nil, "HIGHLIGHT")
    hl:SetTexture("Interface\\Buttons\\WHITE8X8")
    hl:SetVertexColor(1, 0.69, 0, 0.12)
    hl:SetPoint("TOPLEFT", 3, -3); hl:SetPoint("BOTTOMRIGHT", -3, 3)

    -- the free count: Fira Sans Black in a light amber, with a soft amber glow; it pulses
    d.num = CreateFrame("Frame", nil, d)
    d.num:SetAllPoints()
    local ng = Tex(d.num, "ARTWORK", 1, "dep_numglow", true, 0.55)
    ng:SetSize(28, 18); ng:SetPoint("CENTER")
    d.count = d.num:CreateFontString(nil, "OVERLAY")
    -- Bold since Dec 9 (the Black weight was used only here: 0.5 MB for one number)
    if not AetherSetFont(d.count, "Bold", 11.5) then d.count:SetFontObject("NumberFontNormal") end
    d.count:SetPoint("CENTER", 0, 0)
    d.count:SetTextColor(1, 0.69, 0)
    d.count:SetShadowColor(0, 0, 0, 0.65)
    d.count:SetShadowOffset(1, -1)
    if d.num.CreateAnimationGroup then
        local ok, ag = pcall(d.num.CreateAnimationGroup, d.num)
        if ok and ag then
            ag:SetLooping("BOUNCE")
            local a = ag:CreateAnimation("Alpha")
            a:SetFromAlpha(1); a:SetToAlpha(0.1)
            a:SetDuration(1.35)                  -- down and back up: 2.7 s
            a:SetSmoothing("IN_OUT")
            d.pulse = ag
        end
    end

    -- the chalk lettering and arrow, drawn on top
    local inkF = CreateFrame("Frame", nil, box)
    inkF:SetAllPoints(box)
    inkF:SetFrameLevel((d:GetFrameLevel() or 1) + 3)
    local ink = Tex(inkF, "OVERLAY", 7, "dep_ink", true)
    ink:SetSize(256, 64); ink:SetPoint("TOPLEFT", d, "TOPLEFT", 0, 12)   -- chalk: no shadow

    d:SetScript("OnReceiveDrag", Deposit)
    d:SetScript("OnClick", Deposit)
    d:SetScript("OnEnter", function(self)
        GameTooltip:SetOwner(self, "ANCHOR_TOP")
        GameTooltip:SetText("No swaps. Just drops.", 1, 0.69, 0)
        GameTooltip:AddLine("Drop an item here and it goes into a free slot. Nothing already in your bags gets moved or swapped.", 1, 1, 1, true)
        GameTooltip:AddLine("Crafting reagents go to your reagent bag first, ammo to your quiver.", 0.75, 0.75, 0.75, true)
        GameTooltip:AddLine((self.free or 0) .. " free in your regular bags.", 0.75, 0.75, 0.75)
        GameTooltip:Show()
    end)
    d:SetScript("OnLeave", function() GameTooltip:Hide() end)
    d:SetScript("OnShow", UpdatePulse)
    d:SetScript("OnHide", function(self) if self.pulse then self.pulse:Stop() end end)
    win.deposit = d
    win.depositBox = box
end

-- ==========================================
-- SELL JUNK
-- ==========================================
local selling = false
local function SellJunk()
    if selling then return end
    local queue = {}
    for _, bag in ipairs(BAGS) do
        for slot = 1, NumSlots(bag) do
            local icon, _, locked, quality, link, itemID = SlotInfo(bag, slot)
            if icon and quality == 0 and not locked and not Locked(itemID) and SellPrice(link) > 0 then
                queue[#queue + 1] = { bag, slot }
            end
        end
    end
    if #queue == 0 then return end
    selling = true
    local total = win.junkValue or 0
    local i = 0
    local function Next()
        i = i + 1
        local item = queue[i]
        if not item or not win.atMerchant then
            selling = false
            if total > 0 then print(PREFIX .. "sold junk for " .. AetherCoins(total) .. ".") end
            return
        end
        local use = C.UseContainerItem or UseContainerItem
        pcall(use, item[1], item[2])
        C_Timer.After(0.2, Next)      -- one at a time, so the vendor keeps up
    end
    Next()
end

local function BuildWindow()
    win = CreateFrame("Frame", "AetherPackFrame", UIParent, "BackdropTemplate")
    win:SetSize(400, 200)
    win:SetPoint("BOTTOMRIGHT", UIParent, "BOTTOMRIGHT", -80, 120)
    win:SetFrameStrata("HIGH")
    win:SetToplevel(true)
    win:SetClampedToScreen(true)
    win:SetMovable(true)
    win:EnableMouse(true)
    win:RegisterForDrag("LeftButton")
    win:SetScript("OnDragStart", win.StartMoving)
    win:SetScript("OnDragStop", function(self)
        self:StopMovingOrSizing()
        local left, top = self:GetLeft(), self:GetTop()
        if left and top then db.pos = { left, top } end
    end)
    if win.SetBackdrop then
        win:SetBackdrop({ bgFile = "Interface\\Buttons\\WHITE8x8", edgeFile = "Interface\\Buttons\\WHITE8x8", edgeSize = 1 })
        win:SetBackdropColor(0.05, 0.06, 0.09, 0.94)
        win:SetBackdropBorderColor(0.3, 0.65, 1, 0.9)
    end
    AetherDecorate(win, 26)
    tinsert(UISpecialFrames, "AetherPackFrame")   -- Esc closes it

    local title = win:CreateFontString(nil, "OVERLAY", "AetherFontNormal")
    title:SetPoint("TOPLEFT", PAD, -9)
    title:SetText("|cff4da6ffAETHER PACK|r")
    -- the lined-up bag windows sit beside the pack (Dec 8)
    win:HookScript("OnShow", function() if AetherPack_PlaceBagWindows then AetherPack_PlaceBagWindows() end end)
    win:HookScript("OnHide", function() if AetherPack_PlaceBagWindows then AetherPack_PlaceBagWindows() end end)

    local close = AetherCloseButton(win)   -- the one Aether close button (Dec 15)

    -- Search box
    local search = CreateFrame("EditBox", "AetherPackSearch", win, "BackdropTemplate")
    search:SetHeight(20)
    search:SetPoint("TOPLEFT", PAD, -30)
    search:SetPoint("RIGHT", win, "RIGHT", -PAD, 0)
    search:SetAutoFocus(false)
    search:SetFontObject("AetherFontHighlightSmall")
    search:SetTextInsets(6, 6, 0, 0)
    if search.SetBackdrop then
        search:SetBackdrop({ bgFile = "Interface\\Buttons\\WHITE8x8", edgeFile = "Interface\\Buttons\\WHITE8x8", edgeSize = 1 })
        search:SetBackdropColor(0.07, 0.17, 0.32, 0.6)
        search:SetBackdropBorderColor(0.3, 0.65, 1, 0.6)
    end
    local hint = search:CreateFontString(nil, "OVERLAY", "AetherFontDisableSmall")
    hint:SetPoint("LEFT", 6, 0)
    hint:SetText("Search")
    search:SetScript("OnTextChanged", function(self)
        searchText = (self:GetText() or ""):lower()
        hint:SetShown(searchText == "")
        RefreshButtons()
    end)
    search:SetScript("OnEscapePressed", function(self) self:SetText(""); self:ClearFocus() end)
    search:SetScript("OnEnterPressed", function(self) self:ClearFocus() end)

    -- Gold next to the title; space bars and Sell junk at the bottom.
    win.bars = {}
    win.reagentLine = win:CreateFontString(nil, "OVERLAY", "AetherFontHighlightSmall")
    win.reagentLine:SetJustifyH("LEFT")
    win.reagentLine:Hide()
    win.coins = BuildCoinCapsule(win, close)
    win.sell = AetherButton(win, nil, true)
    win.sell:SetSize(76, 18)
    win.sell:SetPoint("BOTTOM", win, "BOTTOM", 0, 7)
    win.sell:SetText("Sell junk")
    win.sell:SetScript("OnClick", SellJunk)
    win.sell:SetScript("OnEnter", function(self)
        GameTooltip:SetOwner(self, "ANCHOR_TOP")
        GameTooltip:SetText("Sells every gray item to this vendor (nothing else).", 1, 1, 1, 1, true)
        GameTooltip:Show()
    end)
    win.sell:SetScript("OnLeave", function() GameTooltip:Hide() end)
    win.sell:Hide()
    win.tidy = AetherButton(win, nil, true)
    win.tidy:SetSize(76, 18)
    win.tidy:SetPoint("BOTTOM", win, "BOTTOM", 0, 7)
    win.tidy:SetText("Tidy")
    win.tidy:SetScript("OnClick", function() if AetherPack_Tidy then AetherPack_Tidy() end end)
    win.tidy:SetScript("OnEnter", function(self)
        GameTooltip:SetOwner(self, "ANCHOR_TOP")
        local n = AetherPack_TidyCount and AetherPack_TidyCount() or 0
        GameTooltip:SetText("Tidy: " .. n .. (n == 1 and " item" or " items"), 1, 0.69, 0)
        GameTooltip:AddLine("Moves things into free slots of the bags made for them: soul shards into soul bags, ammo into quivers and ammo pouches, crafting reagents into your reagent bag. Nothing else moves.", 1, 1, 1, true)
        GameTooltip:Show()
    end)
    win.tidy:SetScript("OnLeave", function() GameTooltip:Hide() end)
    win.tidy:Hide()
    BuildDeposit()

    win:SetScript("OnShow", function() AetherPack_Layout() end)
    win:SetScale(db.scale or 1)
    if db.pos then
        win:ClearAllPoints()
        win:SetPoint("TOPLEFT", UIParent, "BOTTOMLEFT", db.pos[1], db.pos[2])
    end
    win:Hide()
end

-- ==========================================
-- ONE-BAG WINDOWS
-- ==========================================
-- Clicking one of your bags on the bag bar (the four bag slots or the reagent
-- bag) opens a small window with just that bag, in slot order. The backpack
-- button and the bag key still open the combined window. Open windows stack
-- up from the lower right; drag one and it stays where you put it.
local BAG_COLS = 5
local bagWins = {}
local bagLayoutPending = false

local function IsSingleBag(bag)
    return bag ~= nil and ((bag >= 1 and bag <= 4) or (REAGENT_BAG ~= nil and bag == REAGENT_BAG))
end

local function BagName(bag)
    local ok, name = pcall(C.GetBagName or GetBagName, bag)
    if ok and type(name) == "string" and name ~= "" and not IsSecret(name) then return name end
    return bag == REAGENT_BAG and "Reagent bag" or ("Bag " .. bag)
end

-- ==========================================
-- BAG SWAP (user, Dec 7 18:01: "it's very difficult to replace bags. I have
-- to open each individually and empty one before dragging another in its
-- place")
-- ==========================================
-- Drop a bag on a bag that still holds things (its button on the bag bar,
-- or its own AetherPack window): the old bag's items move to free slots in
-- your other bags (special bags only get what they take; the reagent bag is
-- left alone), then the new bag goes in and the old one lands where the new
-- one was. Not enough room: nothing moves and chat says how many slots are
-- missing. Not in combat (the game blocks moving items then). One item at a
-- time, each checked, so the game keeps up.
local SWAP_STEP = 0.15
local swapping = false

local function IsBagItem(itemID)
    local instant = (C_Item and C_Item.GetItemInfoInstant) or GetItemInfoInstant
    if not (instant and itemID) then return false end
    local ok, _, _, _, _, _, classID = pcall(instant, itemID)
    return ok and (classID == 1 or classID == 11)          -- containers, quivers and ammo pouches
end

-- The bag on your cursor and where it sits (a picked-up item stays locked in its slot).
local function CursorBag()
    if not (GetCursorInfo and CursorHasItem and CursorHasItem()) then return nil end
    local kind, itemID = GetCursorInfo()
    if kind ~= "item" or not IsBagItem(itemID) then return nil end
    for _, bag in ipairs(BAGS) do
        for slot = 1, NumSlots(bag) do
            local icon, _, locked, _, _, id = SlotInfo(bag, slot)
            if icon and locked and id == itemID then return bag, slot, itemID end
        end
    end
    -- nothing reads as locked: the only slot holding that bag, if there's one
    local fb, fs, n = nil, nil, 0
    for _, bag in ipairs(BAGS) do
        for slot = 1, NumSlots(bag) do
            local icon, _, _, _, _, id = SlotInfo(bag, slot)
            if icon and id == itemID then fb, fs, n = bag, slot, n + 1 end
        end
    end
    if n == 1 then return fb, fs, itemID end
    return nil, nil, itemID
end

local function UsedSlots(bag)
    local list = {}
    for slot = 1, NumSlots(bag) do
        local icon, _, _, _, _, id = SlotInfo(bag, slot)
        if icon then list[#list + 1] = { slot = slot, id = id } end
    end
    return list
end

local function SwapSay(msg, bad)
    print(PREFIX .. msg)
    if bad and UIErrorsFrame then UIErrorsFrame:AddMessage(msg, 1, 0.3, 0.3) end
end

local function InvSlot(bag)
    local inv = C.ContainerIDToInventoryID or ContainerIDToInventoryID
    local ok, slot = pcall(inv, bag)
    return ok and slot or nil
end

-- How to empty a bag: a list of moves, and how many free slots are missing.
-- Loose stacks of the same thing in it combine first (103 + 8 arrows), so
-- they need one slot, not two; then each thing goes to a free slot in
-- another bag that takes it.
local function EmptyPlan(target)
    local moves, items = {}, {}
    local get = (C_Item and C_Item.GetItemInfo) or GetItemInfo
    for _, it in ipairs(UsedSlots(target)) do
        local _, count = SlotInfo(target, it.slot)
        local okM, most = pcall(function() return (select(8, get(it.id))) end)      -- how many stack
        if not okM or type(most) ~= "number" or IsSecret(most) then most = nil end
        if type(count) ~= "number" or IsSecret(count) then count = nil end
        local onto
        if most and count and count < most then
            for _, o in ipairs(items) do
                if o.id == it.id and o.count and o.count + count <= most then onto = o; break end
            end
        end
        if onto then
            onto.count = onto.count + count
            moves[#moves + 1] = { from = it.slot, to = { bag = target, slot = onto.slot }, id = it.id }
        else
            items[#items + 1] = { slot = it.slot, id = it.id, count = count }
        end
    end
    local free = {}
    for _, bag in ipairs(BAGS) do
        if bag ~= target and not IsReagentBag(bag) and NumSlots(bag) > 0 then
            for slot = 1, NumSlots(bag) do
                if not SlotInfo(bag, slot) then free[#free + 1] = { bag = bag, slot = slot } end
            end
        end
    end
    local used, missing = {}, 0
    for _, it in ipairs(items) do
        local dest
        for i, f in ipairs(free) do
            if not used[i] and (BagType(f.bag) == 0 or SpecialBagTakes(f.bag, it.id)) then dest = i; break end
        end
        if dest then
            used[dest] = true
            moves[#moves + 1] = { from = it.slot, to = free[dest], id = it.id }
        else
            missing = missing + 1
        end
    end
    return moves, missing
end

-- Does the old bag need emptying first? (a bag on the cursor, an equipped
-- bag that still holds something). Returns true when the swap was started
-- (or refused with a message); false lets the game handle the drop.
-- from: the bag you were holding as you reached the slot (Dec 8, video:
-- when the game refuses a bag for a slot whose bag isn't empty, it puts the
-- new bag straight back in your bags, so by now the cursor is empty). Still
-- where it was: pick it up again and swap.
function AetherPack_SwapInto(target, from)
    if swapping or not target or NumSlots(target) == 0 then return false end
    local nb, ns, newID = CursorBag()
    if not newID and from and #UsedSlots(target) > 0 then
        local icon, _, locked, _, _, id = SlotInfo(from.bag, from.slot)
        if icon and id == from.id and not locked and not InCombatLockdown() then
            local pick = C.PickupContainerItem or PickupContainerItem
            pick(from.bag, from.slot)
            nb, ns, newID = CursorBag()
        end
    end
    if not newID then return false end
    local items = UsedSlots(target)
    if #items == 0 then return false end                     -- empty: the game swaps it itself
    if InCombatLockdown() then SwapSay("Bags can't be swapped in combat.", true); return true end
    if not nb then return false end
    local moves, missing = EmptyPlan(target)
    if missing > 0 then
        SwapSay(string.format("Need %d more free slot%s to empty %s.", missing, missing == 1 and "" or "s", BagName(target)), true)
        return true                                          -- the bag stays on your cursor
    end
    ClearCursor()
    swapping = true
    local oldName = BagName(target)
    local newAt = { bag = nb, slot = ns }
    for _, m in ipairs(moves) do
        if nb == target and m.from == ns then newAt = { bag = m.to.bag, slot = m.to.slot } end
    end
    local pick = C.PickupContainerItem or PickupContainerItem
    local i, tries = 0, 0
    local function Finish(ok, msg)
        swapping = false
        if CursorHasItem and CursorHasItem() then ClearCursor() end
        if msg then SwapSay(msg, not ok) end
    end
    local function PutIn()
        if #UsedSlots(target) > 0 then Finish(false, oldName .. " isn't empty yet; nothing was swapped."); return end
        local slot = InvSlot(target)
        if not slot then Finish(false, "Couldn't find that bag slot."); return end
        pick(newAt.bag, newAt.slot)
        pcall(PutItemInBag, slot)
        C_Timer.After(SWAP_STEP * 2, function()
            if CursorHasItem and CursorHasItem() then
                Finish(false, "That bag can't go in that slot. " .. oldName .. "'s things are in your other bags.")
            else
                Finish(true, "Swapped " .. oldName .. " for " .. BagName(target) .. ".")
                -- a new quiver, ammo pouch or soul bag: its ammo or shards go in
                C_Timer.After(SWAP_STEP * 2, function()      -- once the game has the new bag's slots
                    if BagType(target) ~= 0 and not IsReagentBag(target) and AetherPack_TidyCount(target) > 0 then
                        AetherPack_Tidy(target)
                    end
                end)
            end
        end)
    end
    local function Step()
        if InCombatLockdown() then Finish(false, "Combat started: the bag swap stopped. Your items are safe."); return end
        local m = moves[i]
        if m then                                            -- check the last move landed
            local _, _, locked = SlotInfo(m.to.bag, m.to.slot)
            local landed = SlotInfo(m.to.bag, m.to.slot) and not locked and not SlotInfo(target, m.from)
            if not landed then
                tries = tries + 1
                if tries > 10 then Finish(false, "The bag swap stopped: an item didn't move."); return end
                C_Timer.After(SWAP_STEP, Step); return
            end
        end
        i, tries = i + 1, 0
        m = moves[i]
        if not m then PutIn(); return end
        pick(target, m.from)
        pick(m.to.bag, m.to.slot)
        C_Timer.After(SWAP_STEP, Step)
    end
    Step()
    return true
end

-- Right-click a bag in AetherPack while all four bag slots are full (user,
-- Dec 8 13:47, video: the game only says "No equipment slot is available
-- for that item"): offer to replace your smallest bag (fewest things in it
-- on a tie) with it, the same swap as dropping it there. Not at a vendor,
-- the bank, the mailbox, a trade, or the auction house, where right-click
-- does something else.
local function BusyWindow()
    if win and win.atMerchant then return true end
    for _, n in ipairs({ "MerchantFrame", "BankFrame", "SendMailFrame", "TradeFrame", "GuildBankFrame", "AuctionHouseFrame", "AuctionFrame" }) do
        local f = _G[n]
        if f and f.IsShown and f:IsShown() then return true end
    end
    return false
end

local function OnlyHolds(itemID)
    local instant = (C_Item and C_Item.GetItemInfoInstant) or GetItemInfoInstant
    local ok, _, _, _, _, _, classID, subID = pcall(instant, itemID)
    if not ok then return nil end
    if classID == 11 then return "ammo" end
    if classID == 1 and subID == 1 then return "soul shards" end
    if classID == 1 and subID and subID > 0 then return "certain kinds of items" end
    return nil
end

-- What a bag item is, and how many slots it has (its tooltip says "14 Slot
-- Soul Bag", "6 Slot Reagent Bag").
local function BagItemFacts(bag, slot, itemID)
    local instant = (C_Item and C_Item.GetItemInfoInstant) or GetItemInfoInstant
    local ok, _, _, _, _, _, classID, subID = pcall(instant, itemID)
    local kind = "plain"
    if ok and classID == 11 then kind = "ammo"
    elseif ok and classID == 1 and subID == 1 then kind = "soul"
    elseif ok and classID == 1 and subID == 11 then kind = "reagent"
    elseif ok and classID == 1 and subID and subID > 0 then kind = "special" end
    local size
    local data = C_TooltipInfo and C_TooltipInfo.GetBagItem and select(2, pcall(C_TooltipInfo.GetBagItem, bag, slot))
    if type(data) == "table" and type(data.lines) == "table" then
        for _, line in ipairs(data.lines) do
            local t = line and line.leftText
            if type(t) == "string" and not IsSecret(t) then
                local n = t:match("^(%d+) Slot")
                if n then size = tonumber(n) end
                if t:find("Reagent Bag", 1, true) then kind = "reagent" end
            end
        end
    end
    return kind, size
end

-- The equipped bag the new one should replace (user, Dec 8 14:49 and the
-- 14:33 video): a reagent bag only fits the reagent slot; a soul bag goes
-- there first when a reagent bag or a smaller soul bag sits in it, so the
-- four regular slots stay for ordinary bags; otherwise a regular slot.
-- Never the same bag, and never one at least as big (a Woolen Bag for a
-- Woolen Bag was swapped before). Smallest first, fewest things on a tie.
-- A quiver or ammo pouch replaces the one you wear (user, Dec 23 02:37
-- video: a Heavy Quiver was offered the Small Silk Pack's slot), one as big
-- counts too (it can be faster); and no other bag is offered its slot.
local function SwapTarget(newID, kind, size)
    local function Equipped(bag)
        local inv = InvSlot(bag)
        return inv and GetInventoryItemID and GetInventoryItemID("player", inv) or nil
    end
    local ammoOn = false
    for bag = 1, 4 do if NumSlots(bag) > 0 and IsAmmoBag(bag) then ammoOn = true end end
    local function Better(bag)
        local n = NumSlots(bag)
        if n == 0 or Equipped(bag) == newID then return false end
        if ammoOn and bag >= 1 and bag <= 4 and IsAmmoBag(bag) ~= (kind == "ammo") then return false end
        return size == nil or n < size or (n == size and ammoOn and kind == "ammo")
    end
    if REAGENT_BAG and NumSlots(REAGENT_BAG) > 0 then
        if kind == "reagent" then
            if Better(REAGENT_BAG) or IsSoulBag(REAGENT_BAG) then return REAGENT_BAG, NumSlots(REAGENT_BAG), true end
            return nil
        end
        if kind == "soul" and (IsReagentBag(REAGENT_BAG) or (IsSoulBag(REAGENT_BAG) and Better(REAGENT_BAG))) then
            return REAGENT_BAG, NumSlots(REAGENT_BAG), true
        end
    elseif kind == "reagent" then
        return nil
    end
    local best, bestN, bestUsed
    for bag = 1, 4 do
        if Better(bag) then
            local n, used = NumSlots(bag), #UsedSlots(bag)
            if not best or n < bestN or (n == bestN and used < bestUsed) then best, bestN, bestUsed = bag, n, used end
        end
    end
    return best, bestN, false, ammoOn and kind == "ammo"
end

local function ItemNameAt(bag, slot)
    local _, _, _, _, _, id = SlotInfo(bag, slot)
    local info = C.GetContainerItemInfo and C.GetContainerItemInfo(bag, slot)
    local link = info and info.hyperlink
    local name = link and link:match("%[(.-)%]")
    return name or "the new bag", id
end

local function DoOfferedSwap(d)
    if swapping or InCombatLockdown() then return end
    local _, _, _, _, _, id = SlotInfo(d.bag, d.slot)
    if id ~= d.id or NumSlots(d.target) == 0 then return end   -- something changed meanwhile
    if CursorHasItem and CursorHasItem() then ClearCursor() end
    local pick = C.PickupContainerItem or PickupContainerItem
    pick(d.bag, d.slot)
    local started = AetherPack_SwapInto(d.target)
    if not started then                                    -- the old bag is empty: put the new one straight in
        local inv = InvSlot(d.target)
        if inv then pcall(PutItemInBag, inv) end
        C_Timer.After(SWAP_STEP * 2, function()
            if CursorHasItem and CursorHasItem() then ClearCursor(); SwapSay("That bag can't go in that slot.", true)
            else SwapSay("Swapped " .. d.oldName .. " for " .. d.newName .. ".") end
        end)
    elseif not swapping and CursorHasItem and CursorHasItem() then
        ClearCursor()                                      -- not enough room: the message is in chat; nothing moved
    end
end

local function SwapPopup()
    if not StaticPopupDialogs then return false end
    StaticPopupDialogs["AETHERPACK_SWAP_BAG"] = StaticPopupDialogs["AETHERPACK_SWAP_BAG"] or {
        text = "%s", button1 = "Replace", button2 = "Cancel",
        OnAccept = function(self, data) DoOfferedSwap(data or (self and self.data)) end,
        timeout = 0, whileDead = true, hideOnEscape = true, preferredIndex = 3,
    }
    return true
end

function AetherPack_OfferSwap(bag, slot)
    if swapping or InCombatLockdown() or BusyWindow() then return false end
    local name, id = ItemNameAt(bag, slot)
    if not id or not IsBagItem(id) then return false end
    local kind, size = BagItemFacts(bag, slot, id)
    -- only when the game couldn't put it on: its slot(s) are taken
    if kind == "reagent" then
        if not (REAGENT_BAG and NumSlots(REAGENT_BAG) > 0) then return false end
    else
        for b = 1, 4 do if NumSlots(b) == 0 then return false end end
        if kind == "soul" and REAGENT_BAG and NumSlots(REAGENT_BAG) == 0 then return false end
    end
    C_Timer.After(0.2, function()                         -- still in its slot = the game couldn't put it on
        local _, _, _, _, _, now = SlotInfo(bag, slot)
        if now ~= id or (CursorHasItem and CursorHasItem()) or swapping then return end
        local target, n, reagentSlot, forAmmo = SwapTarget(id, kind, size)
        if not target and forAmmo then
            SwapSay("The ammo bag you're wearing is as good as " .. name .. " or bigger. To replace a bag anyway, drag " .. name .. " onto it on the bag bar.", true)
            return
        end
        if not target then
            SwapSay("None of your bags is smaller than " .. name .. ". To replace one anyway, drag " .. name .. " onto it on the bag bar.", true)
            return
        end
        local _, missing = EmptyPlan(target)
        if missing > 0 then                                -- say so now, not after Replace
            SwapSay(string.format("Free up %d more bag slot%s to swap %s for %s: its things need somewhere to go first.",
                missing, missing == 1 and "" or "s", BagName(target), name), true)
            return
        end
        local d = { bag = bag, slot = slot, id = id, target = target, oldName = BagName(target), newName = name }
        local text = "Your bag slots are full.\n\nReplace " .. d.oldName .. " (" .. n .. " slots)"
            .. (reagentSlot and " in the reagent slot" or "") .. " with " .. name
            .. (size and (" (" .. size .. " slots)") or "") .. "?\nIts things move to your other bags first"
            .. ((forAmmo or kind == "soul") and ", then what fits goes in the new one." or ".")
        local only = OnlyHolds(id)
        if kind == "reagent" then only = "crafting reagents" end
        if only then text = text .. "\n\n" .. name .. " only holds " .. only .. "." end
        text = text .. "\n\nTo replace a different bag, drag " .. name .. " onto it on the bag bar."
        if SwapPopup() and StaticPopup_Show then StaticPopup_Show("AETHERPACK_SWAP_BAG", text, nil, d) end
    end)
    return true
end

-- ==========================================
-- TIDY (user, Dec 8 15:07: "the move shards option is great, but what about
-- arrows, or reagents?")
-- ==========================================
-- Moves things from your ordinary bags into free slots of the bags made for
-- them: soul shards into soul bags, ammo into quivers and ammo pouches,
-- crafting reagents into the reagent bag, herbs and the like into their
-- bags. Nothing comes out of those bags and nothing else moves. One item at
-- a time, each checked, like the bag swap.
-- only: just into this bag (after a swap put a new quiver on).
local function TidyPlan(only)
    local free = {}
    for _, bag in ipairs(BAGS) do
        if bag ~= 0 and (only == nil or bag == only) and NumSlots(bag) > 0 and (IsReagentBag(bag) or BagType(bag) ~= 0) then
            for slot = 1, NumSlots(bag) do
                if not SlotInfo(bag, slot) then free[#free + 1] = { bag = bag, slot = slot, reagent = IsReagentBag(bag) } end
            end
        end
    end
    local moves = {}
    if #free == 0 then return moves end
    local used = {}
    for _, bag in ipairs(BAGS) do
        if NumSlots(bag) > 0 and not (REAGENT_BAG and bag == REAGENT_BAG) and BagType(bag) == 0 then
            for slot = 1, NumSlots(bag) do
                local icon, _, locked, _, _, id = SlotInfo(bag, slot)
                if icon and id and not locked and not IsBagItem(id) then
                    for k, f in ipairs(free) do
                        if not used[k] then
                            local fits
                            if f.reagent then fits = IsCraftingReagent(id) else fits = SpecialBagTakes(f.bag, id) end
                            if fits then
                                used[k] = true
                                moves[#moves + 1] = { from = { bag = bag, slot = slot }, to = f, id = id }
                                break
                            end
                        end
                    end
                end
            end
        end
    end
    return moves
end
AetherPack_TidyCount = function(only) return #TidyPlan(only) end

function AetherPack_Tidy(only)
    if swapping then return false end
    if InCombatLockdown() then SwapSay("Bags can't be tidied in combat.", true); return false end
    local moves = TidyPlan(only)
    if #moves == 0 then SwapSay("Nothing to tidy: everything is already in the bag made for it."); return false end
    if CursorHasItem and CursorHasItem() then ClearCursor() end
    swapping = true
    local pick = C.PickupContainerItem or PickupContainerItem
    local i, tries, done = 0, 0, 0
    local function Finish(msg, bad)
        swapping = false
        if CursorHasItem and CursorHasItem() then ClearCursor() end
        SwapSay(msg, bad)
        if AetherPack_Layout then AetherPack_Layout() end
    end
    local function Step()
        if InCombatLockdown() then Finish("Combat started: tidying stopped. Your items are safe.", true); return end
        local m = moves[i]
        if m then
            local icon, _, locked, _, _, id = SlotInfo(m.to.bag, m.to.slot)
            local landed = icon and id == m.id and not locked and not SlotInfo(m.from.bag, m.from.slot)
            if not landed then
                tries = tries + 1
                if tries > 10 then
                    if CursorHasItem and CursorHasItem() then ClearCursor() end
                    tries = 0                                       -- skip it and go on
                else
                    C_Timer.After(SWAP_STEP, Step); return
                end
            else
                done = done + 1
            end
        end
        i, tries = i + 1, 0
        m = moves[i]
        if not m then
            Finish(done == 1 and "Tidied 1 item into the bag made for it." or ("Tidied " .. done .. " items into the bags made for them."))
            return
        end
        pick(m.from.bag, m.from.slot)
        pick(m.to.bag, m.to.slot)
        C_Timer.After(SWAP_STEP, Step)
    end
    Step()
    return true
end

local function BagCount(w)
    local n, used = NumSlots(w.bag), 0
    for slot = 1, n do if SlotInfo(w.bag, slot) then used = used + 1 end end
    w.count:SetText(used .. "/" .. n)
    w.count:SetTextColor(FillColor(used, n))
    if w.pill then
        local get = w.count.GetUnboundedStringWidth or w.count.GetStringWidth
        local ok, tw = pcall(get, w.count)
        w.pill:SetWidth(math.max(34, (ok and type(tw) == "number" and tw or 24) + 18))
    end
end

-- Quick refresh of icons, counts and locks (safe in combat).
local function RefreshBagWindow(w)
    for slot, b in pairs(w.buttons) do
        if b:IsShown() then UpdateButton(b, w.bag, slot, true) end
    end
    BagCount(w)
end

local function LayoutBagWindow(w)
    if InCombatLockdown() then bagLayoutPending = true; return end
    local n = NumSlots(w.bag)
    if n == 0 then w:Hide(); return end          -- the bag was taken off
    w.title:SetText(BagName(w.bag):upper())
    local cols = (db and (db.bagCols == 4 or db.bagCols == 6) and db.bagCols) or BAG_COLS
    for slot = 1, n do
        local b = w.buttons[slot]
        if not b then
            b = CreateFrame("ItemButton", "AetherPackBag" .. w.bag .. "_" .. slot, w.holder, "ContainerFrameItemButtonTemplate")
            b:SetID(slot)
            if b.SetBagID then b:SetBagID(w.bag) end
            b:SetSize(BUTTON, BUTTON)
            SlotFrame(b)
            w.buttons[slot] = b
        end
        local col, row = (slot - 1) % cols, math.floor((slot - 1) / cols)
        b:ClearAllPoints()
        b:SetPoint("TOPLEFT", w, "TOPLEFT", PAD + col * (BUTTON + GAP), -32 - row * (BUTTON + GAP))
        UpdateButton(b, w.bag, slot, true)
        b:Show()
    end
    for slot, b in pairs(w.buttons) do if slot > n then b:Hide() end end
    BagCount(w)
    local rows = math.ceil(n / cols)
    -- Every bag window the same width (user, Dec 8: "sizes are a bit all over
    -- the place"); a long name is shortened (...) instead of widening it.
    w.w = PAD * 2 + cols * BUTTON + (cols - 1) * GAP
    w.h = 32 + rows * (BUTTON + GAP) - GAP + PAD
    w:SetSize(w.w, w.h)
    w.laidOut = true
end

-- Line-up (user, Dec 8 15:00, look A): open bag windows stack beside the
-- pack in bag bar order, bottoms level with the pack's bottom, a new column
-- to the left when the next would pass the top of the screen. Every window
-- is the same width; a bigger bag is just a taller window, so the columns
-- re-fill by themselves. Dragging any of them moves the whole stack (saved
-- in db.bagStack until Line Up Bag Windows). With the pack closed they
-- stack from the lower right. Line-up off: the old one-by-one spots.
local STACK_GAP_X, STACK_GAP_Y = 8, 12
local stackRoot, draggingRoot
local function PlaceBagWindows()
    if InCombatLockdown() then bagLayoutPending = true; return end
    local open = {}
    for _, bag in ipairs(BAGS) do
        local w = bagWins[bag]
        if w and w:IsShown() and w.h then open[#open + 1] = w end
    end
    stackRoot = nil
    if db.bagLineup == false then
        local top = ((UIParent.GetHeight and UIParent:GetHeight()) or 768) - 60
        local x, y, colW = -20, 110, 0
        for _, w in ipairs(open) do
            if db.bagPos[w.bag] then
                w:ClearAllPoints()
                w:SetPoint("TOPLEFT", UIParent, "BOTTOMLEFT", db.bagPos[w.bag][1], db.bagPos[w.bag][2])
            else
                if y > 110 and y + w.h > top then x, y, colW = x - colW - 14, 110, 0 end
                w:ClearAllPoints()
                w:SetPoint("BOTTOMRIGHT", UIParent, "BOTTOMRIGHT", x, y)
                y = y + w.h + 16
                colW = math.max(colW, w.w)
            end
        end
        return
    end
    if #open == 0 then return end
    local scale = (db.scale and db.scale > 0) and db.scale or 1
    local screenTop = ((UIParent.GetHeight and UIParent:GetHeight()) or 768) / scale - 24
    local root, bottom = open[1], 110
    root:ClearAllPoints()
    if type(db.bagStack) == "table" and db.bagStack[1] and db.bagStack[2] then
        root:SetPoint("BOTTOMRIGHT", UIParent, "BOTTOMLEFT", db.bagStack[1], db.bagStack[2])
        bottom = db.bagStack[2]
    elseif win and win:IsShown() and win.GetBottom and win:GetBottom() then
        root:SetPoint("BOTTOMRIGHT", win, "BOTTOMLEFT", -STACK_GAP_X, 0)
        bottom = win:GetBottom()
    else
        root:SetPoint("BOTTOMRIGHT", UIParent, "BOTTOMRIGHT", -20, 110)
    end
    local colRoot, prev, y = root, root, bottom + root.h
    for i = 2, #open do
        local w = open[i]
        w:ClearAllPoints()
        if y + STACK_GAP_Y + w.h > screenTop then             -- a new column to the left
            w:SetPoint("BOTTOMRIGHT", colRoot, "BOTTOMLEFT", -STACK_GAP_X, 0)
            colRoot, y = w, bottom + w.h
        else
            w:SetPoint("BOTTOMRIGHT", prev, "TOPRIGHT", 0, STACK_GAP_Y)
            y = y + STACK_GAP_Y + w.h
        end
        prev = w
    end
    stackRoot = root
end
AetherPack_PlaceBagWindows = PlaceBagWindows

-- Back beside the pack (Hub: Line Up Bag Windows, /pack lineup).
function AetherPack_LineUpBagWindows()
    db.bagStack = nil
    db.bagPos = {}
    PlaceBagWindows()
end

-- The count in a small navy pill with a gold edge, like the pack's money.
local function CountPill(parent, anchor)
    local MEDIA, WHITE = "Interface\\AddOns\\AetherHub\\Media\\", "Interface\\Buttons\\WHITE8X8"
    local H, CAP = 18, 9
    local c = CreateFrame("Frame", nil, parent)
    c:SetSize(40, H)
    c:SetPoint("RIGHT", anchor, "LEFT", -6, 0)
    local function Piece(file, layer, sub, r, g, b, a)
        local t = c:CreateTexture(nil, layer, nil, sub)
        t:SetTexture(file); t:SetVertexColor(r, g, b, a)
        return t
    end
    for _, spec in ipairs({ { "pack_pill_fill", "BACKGROUND", 1, 0.03, 0.063, 0.125, 1 },
                            { "pack_pill_ring", "BORDER", 2, 1, 0.69, 0, 0.67 } }) do
        local file, layer, sub, r, g, b, a = unpack(spec)
        local l = Piece(MEDIA .. file, layer, sub, r, g, b, a)
        l:SetTexCoord(0, 0.5, 0, 1); l:SetSize(CAP, H); l:SetPoint("LEFT")
        local rt = Piece(MEDIA .. file, layer, sub, r, g, b, a)
        rt:SetTexCoord(0.5, 1, 0, 1); rt:SetSize(CAP, H); rt:SetPoint("RIGHT")
        if file == "pack_pill_fill" then
            local m = Piece(WHITE, layer, sub, r, g, b, a)
            m:SetPoint("TOPLEFT", l, "TOPRIGHT"); m:SetPoint("BOTTOMRIGHT", rt, "BOTTOMLEFT")
        else
            for _, edge in ipairs({ "TOP", "BOTTOM" }) do
                local m = Piece(WHITE, layer, sub, r, g, b, a)
                m:SetHeight(1)
                m:SetPoint(edge .. "LEFT", l, edge .. "RIGHT"); m:SetPoint(edge .. "RIGHT", rt, edge .. "LEFT")
            end
        end
    end
    return c
end

local function BuildBagWindow(bag)
    local name = "AetherPackBag" .. bag .. "Frame"
    local w = CreateFrame("Frame", name, UIParent, "BackdropTemplate")
    w.bag, w.buttons = bag, {}
    w:SetSize(174, 80)
    w:SetFrameStrata("HIGH")
    w:SetToplevel(true)
    w:SetClampedToScreen(true)
    w:SetMovable(true)
    w:EnableMouse(true)
    w:RegisterForDrag("LeftButton")
    -- Lined up: dragging any window moves the whole stack (its first window
    -- carries the others). Line-up off: each window on its own.
    w:SetScript("OnDragStart", function(self)
        if db.bagLineup ~= false and stackRoot and stackRoot:IsShown() then
            draggingRoot = stackRoot
            stackRoot:StartMoving()
        else
            draggingRoot = nil
            self:StartMoving()
        end
    end)
    w:SetScript("OnDragStop", function(self)
        if draggingRoot then
            draggingRoot:StopMovingOrSizing()
            local right, bottom = draggingRoot:GetRight(), draggingRoot:GetBottom()
            if right and bottom then db.bagStack = { right, bottom } end
            draggingRoot = nil
        else
            self:StopMovingOrSizing()
            local left, top = self:GetLeft(), self:GetTop()
            if left and top then db.bagPos[bag] = { left, top } end
        end
        PlaceBagWindows()
    end)
    if w.SetBackdrop then
        w:SetBackdrop({ bgFile = "Interface\\Buttons\\WHITE8x8", edgeFile = "Interface\\Buttons\\WHITE8x8", edgeSize = 1 })
        w:SetBackdropColor(0.05, 0.06, 0.09, 0.94)
        w:SetBackdropBorderColor(0.3, 0.65, 1, 0.9)
    end
    AetherDecorate(w, 26)
    tinsert(UISpecialFrames, name)                -- Esc closes it

    -- The item buttons find their bag through their parent's ID.
    w.holder = CreateFrame("Frame", nil, w)
    w.holder:SetID(bag)
    w.holder:SetSize(1, 1)
    w.holder:SetPoint("TOPLEFT")

    local close = AetherCloseButton(w)     -- the one Aether close button (Dec 15)
    -- Like the pack (look A): the name in Aether-blue capitals, the count in a pill.
    w.pill = CountPill(w, close)
    w.count = w.pill:CreateFontString(nil, "OVERLAY", "AetherFontHighlightSmall")
    w.count:SetPoint("CENTER", 0, 0)
    w.title = w:CreateFontString(nil, "OVERLAY", "AetherFontNormal")
    w.title:SetTextColor(0.3, 0.65, 1)
    w.title:SetPoint("TOPLEFT", PAD, -9)
    w.title:SetPoint("RIGHT", w.pill, "LEFT", -6, 0)
    w.title:SetJustifyH("LEFT")
    if w.title.SetWordWrap then w.title:SetWordWrap(false) end

    w:SetScript("OnShow", function(self) LayoutBagWindow(self); PlaceBagWindows() end)
    -- Dec 7: drop a bag on this window to swap it in for this bag
    w:SetScript("OnReceiveDrag", function() AetherPack_SwapInto(bag) end)
    w:SetScript("OnMouseUp", function() if CursorHasItem and CursorHasItem() then AetherPack_SwapInto(bag) end end)
    w:SetScript("OnHide", function() PlaceBagWindows() end)    -- the others close the gap
    w:SetScale(db.scale or 1)
    if db.bagLineup == false and db.bagPos[bag] then
        w:ClearAllPoints()
        w:SetPoint("TOPLEFT", UIParent, "BOTTOMLEFT", db.bagPos[bag][1], db.bagPos[bag][2])
    end
    w:Hide()
    bagWins[bag] = w
    return w
end

local function ToggleBagWindow(bag)
    if not IsSingleBag(bag) or NumSlots(bag) == 0 then return end
    local w = bagWins[bag] or BuildBagWindow(bag)
    if w:IsShown() then w:Hide(); return end
    if InCombatLockdown() and not w.laidOut then
        -- New item buttons can't be made in combat: it opens when the fight ends.
        w.openAfterCombat = true
        print(PREFIX .. BagName(bag) .. " opens when this fight ends.")
        return
    end
    w:Show()
end

local function ForEachBagWindow(fn)
    for _, w in pairs(bagWins) do fn(w) end
end
RefreshAll = function()
    if win and win:IsShown() then RefreshButtons() end
    ForEachBagWindow(function(w) if w:IsShown() then RefreshBagWindow(w) end end)
end

local function HideBagWindows()
    ForEachBagWindow(function(w) w.openAfterCombat = nil; if w:IsShown() then w:Hide() end end)
end

-- ==========================================
-- OPENING AND CLOSING (instead of Blizzard's bags)
-- ==========================================
local function Show() if not win then return end; win:Show() end
local function Hide() if win then win:Hide() end; HideBagWindows() end
-- The bag key: opens the combined window; if it's already open, closes it
-- and any one-bag windows too.
local function Toggle() if not win then return end; if win:IsShown() then Hide() else win:Show() end end

-- Several bag calls can arrive at once (B opens five bags): act once per
-- moment. source: "click" (a bag slot on the bag bar was clicked), "bag"
-- (ToggleBag for one bag: a click, or a Toggle Bag 1-4 key), "call" (any
-- other bag call: the bag key, the backpack, open/close all), or nil (one of
-- Blizzard's bag windows showed up). One bag asked for, and nothing else,
-- opens that bag's own window; anything else goes to the combined window.
local HideBlizzardBags   -- below
local pendingAction, clickBag, bagRequests, otherCall, timerSet
local openerAt           -- GetTime() when a vendor, bank, mailbox, auction house or trade window opened
local function Act(action, source, bag)
    if not db or not db.replace then return end
    if source == "click" then clickBag = bag
    elseif source == "bag" then bagRequests = bagRequests or {}; bagRequests[bag] = true
    elseif source == "call" then otherCall = true end
    if action and not (action == "toggle" and pendingAction == "toggle") then pendingAction = action end
    if timerSet then return end
    timerSet = true
    C_Timer.After(0, function()
        timerSet = false
        local a, click, reqs, other = pendingAction, clickBag, bagRequests, otherCall
        pendingAction, clickBag, bagRequests, otherCall = nil, nil, nil, nil
        HideBlizzardBags()        -- in case one opened after our hook ran
        local only = click
        if not only and reqs and not other then
            local n = 0
            for b in pairs(reqs) do n = n + 1; only = b end
            if n ~= 1 then only = nil end
        end
        -- A vendor opens Blizzard's bags while we open AetherPack ourselves:
        -- that bag-window "toggle" would shut it again a frame later (user
        -- video, Nov 30 08:00). The bank, mailbox, auction house and trade
        -- do the same: the bank closed an open AetherPack (user video, Dec
        -- 13 04:01: "inventory should remain open when opening bank,
        -- auction, trade windows, etc."). Right after one opens, it means open.
        if a == "toggle" and openerAt and GetTime and GetTime() - openerAt < 0.5 then a = "open" end
        if only then ToggleBagWindow(only)
        elseif a == "toggle" then Toggle()
        elseif a == "open" then Show()
        elseif a == "close" then Hide() end
    end)
end

-- Blizzard's bag windows stay closed while AetherPack is in charge: the
-- one-per-bag windows for your carried bags, and the newer combined backpack.
local function IsCarriedBagFrame(f)
    if f == ContainerFrameCombinedBags then return true end
    local id = f.GetID and f:GetID()
    return id and ((id >= 0 and id <= 4) or (REAGENT_BAG ~= nil and id == REAGENT_BAG))
end

HideBlizzardBags = function()
    if not db.replace then return end
    for i = 1, (NUM_CONTAINER_FRAMES or 13) do
        local f = _G["ContainerFrame" .. i]
        if f and f:IsShown() and IsCarriedBagFrame(f) then f:Hide() end
    end
    if ContainerFrameCombinedBags and ContainerFrameCombinedBags:IsShown() then ContainerFrameCombinedBags:Hide() end
end

-- WHERE BLIZZARD'S BAG WINDOWS WAIT (Dec 26; the bank opened empty with
-- "blocked from an action only available to the Blizzard UI"): hiding a visible
-- one from here ran its closing code (ContainerFrame_OnHide) as addon code, in
-- the middle of the bank opening. The rest of the bank then counted as ours,
-- and the game refuses what only its own code may do: a new character's free
-- first bank slot (C_Bank.PurchaseBankTab), and using items afterwards. Kept
-- under a hidden frame, they're never visible, so none of that code runs.
local Park = {}
local function ParkBags()
    if not db or (InCombatLockdown and InCombatLockdown()) then return end      -- (tried again after the fight)
    if not Park.holder then
        Park.holder = CreateFrame("Frame", "AetherPackBagHolder", UIParent)
        Park.holder:SetAllPoints(UIParent)
        Park.holder:Hide()
        Park.home = {}
    end
    -- With one combined backpack, the single windows only show your keyring:
    -- those stay where they are.
    local combined = ContainerFrameCombinedBags ~= nil and GetCVarBool ~= nil and GetCVarBool("combinedBags") and true or false
    local function Move(f, park)
        if not f or not f.SetParent or not f.GetParent then return end
        local held = f:GetParent() == Park.holder
        if park and not held then
            Park.home[f] = { f:GetParent(), f.GetFrameStrata and f:GetFrameStrata() }
            f:SetParent(Park.holder)
        elseif not park and held and Park.home[f] then
            f:Hide()                             -- (not visible: runs nothing)
            f:SetParent(Park.home[f][1])
            if Park.home[f][2] and f.SetFrameStrata then f:SetFrameStrata(Park.home[f][2]) end
        end
    end
    Move(ContainerFrameCombinedBags, db.replace)
    for i = 1, (NUM_CONTAINER_FRAMES or 13) do
        local f = _G["ContainerFrame" .. i]
        if f and not (Park.out == f and f:IsShown()) then Move(f, db.replace and not combined) end
    end
end
-- The keyring uses one of the single windows: let that one out while it's open.
local function LetOut(id)
    if not Park.holder or not db.replace or (InCombatLockdown and InCombatLockdown()) then return end
    for i = 1, (NUM_CONTAINER_FRAMES or 13) do
        local f = _G["ContainerFrame" .. i]
        if f and f:IsShown() and f:GetID() == id and f:GetParent() == Park.holder and Park.home[f] then
            Park.out = f
            f:SetParent(Park.home[f][1])
            return
        end
    end
end

-- Blizzard's "You've obtained a reagent bag! Open your bag." box (user Dec 29
-- 03:05: "not sure how to close the reagent notifications"). It has no X and
-- waits for Blizzard's own bag window, which stays hidden while AetherPack
-- stands in, so it never left. Marked as seen for this character (the same
-- flag its X would set on the next step), and it stops listening now; only a
-- box that's already up is touched. (BagTutorialUtil.lua, 1.60.1)
function AetherPack_QuietBagTip()
    local flag = LE_FRAME_TUTORIAL_EQUIP_REAGENT_BAG
    if not (db and db.replace and flag and SetCVarBitfield) then return end
    SetCVarBitfield("closedInfoFrames", flag, true)
    local system = "TutorialReagentBag"
    for _, tip in ipairs(BagTutorialQueue and BagTutorialQueue.queue or {}) do
        if tip.GetSystem and tip:GetSystem() == system and EventRegistry then
            EventRegistry:UnregisterCallback("BAG_UPDATE_DELAYED", tip)
            EventRegistry:UnregisterCallback("ContainerFrame.OpenBag", tip)
        end
    end
    if HelpTip and HelpTip.IsShowingAnyInSystem and HelpTip:IsShowingAnyInSystem(system) then
        HelpTip:HideAllSystem(system)
    end
end

local function HookBags()
    ParkBags()
    -- What the windows' own OnShow told us before they were kept hidden: a bag
    -- opened by something that isn't in the list below.
    if OpenBag then
        hooksecurefunc("OpenBag", function(id)
            if not db.replace then return end
            if id and (id < 0 or id > 4) and id ~= REAGENT_BAG then return end
            HideBlizzardBags()
            Act("open")
        end)
    end
    for name, action in pairs({ ToggleAllBags = "toggle", ToggleBackpack = "toggle", ToggleBag = "toggle",
                                OpenAllBags = "open", OpenBackpack = "open",
                                CloseAllBags = "close", CloseBackpack = "close" }) do
        if _G[name] then
            hooksecurefunc(name, function(id)
                HideBlizzardBags()
                if name == "ToggleBag" then
                    -- Your bags only (0-4 and the reagent bag); the bank and keyring stay Blizzard's.
                    if id and (id < 0 or id > 4) and id ~= REAGENT_BAG then LetOut(id); return end
                    if IsSingleBag(id) then Act(action, "bag", id); return end
                end
                Act(action, "call")
            end)
        end
    end
    -- The bag slots on the bag bar: a plain click opens that bag's own window.
    -- (Dropping an item on a slot puts it in the bag, as before.)
    local slots = {}
    for i = 0, 3 do slots[#slots + 1] = { _G["CharacterBag" .. i .. "Slot"], i + 1 } end
    if REAGENT_BAG then slots[#slots + 1] = { _G["CharacterReagentBag0Slot"], REAGENT_BAG } end
    for _, s in ipairs(slots) do
        local button, bag = s[1], s[2]
        if button and button.HookScript then
            local wanted, held
            local function Hold()               -- the bag on your cursor, and where it came from
                local b, sl, id = CursorBag()
                held = (b and id) and { bag = b, slot = sl, id = id } or nil
            end
            button:HookScript("OnEnter", Hold)
            button:HookScript("OnLeave", function() held = nil end)
            button:HookScript("PreClick", function(_, mouse)
                wanted = db.replace and (mouse == nil or mouse == "LeftButton")
                    and not (CursorHasItem and CursorHasItem()) and not (IsModifierKeyDown and IsModifierKeyDown())
                Hold()
            end)
            button:HookScript("PostClick", function()
                if wanted then HideBlizzardBags(); Act(nil, "click", bag) end
                wanted = nil
                local h = held; held = nil
                AetherPack_SwapInto(bag, h)     -- a bag dropped on a bag that isn't empty (Dec 7, 8)
            end)
            button:HookScript("OnReceiveDrag", function()
                local h = held; held = nil
                AetherPack_SwapInto(bag, h)
            end)
        end
    end
    local frames = {}
    for i = 1, (NUM_CONTAINER_FRAMES or 13) do frames[#frames + 1] = _G["ContainerFrame" .. i] end
    frames[#frames + 1] = ContainerFrameCombinedBags
    for _, f in ipairs(frames) do
        f:HookScript("OnShow", function(self)
            if db.replace and IsCarriedBagFrame(self) then
                self:Hide()
                Act("toggle")     -- (only while it isn't parked: a login in a fight) whatever opened it (a key, a bag button): AetherPack opens or closes instead
            end
        end)
        f:HookScript("OnHide", function(self)
            if Park.out == self then Park.out = nil; ParkBags() end
        end)
    end
end

-- ==========================================
-- EVENTS
-- ==========================================
local events = CreateFrame("Frame")
for _, event in ipairs({ "ADDON_LOADED", "PLAYER_LOGIN", "BAG_UPDATE_DELAYED", "ITEM_LOCK_CHANGED",
    "BAG_UPDATE_COOLDOWN", "PLAYER_MONEY", "MERCHANT_SHOW", "MERCHANT_CLOSED", "PLAYER_REGEN_ENABLED", "PLAYER_REGEN_DISABLED",
    "QUEST_LOG_UPDATE", "GET_ITEM_INFO_RECEIVED", "PLAYER_EQUIPMENT_CHANGED",
    -- Dec 8: a recipe learned or a skill raised changes the recipe marks
    "SKILL_LINES_CHANGED", "LEARNED_SPELL_IN_TAB", "NEW_RECIPE_LEARNED", "PLAYER_LEVEL_UP",
    -- Dec 13: windows that open your bags; AetherPack opens and stays open
    "BANKFRAME_OPENED", "GUILDBANKFRAME_OPENED", "MAIL_SHOW", "AUCTION_HOUSE_SHOW", "TRADE_SHOW" }) do
    pcall(events.RegisterEvent, events, event)
end
-- Picking up or putting down an item starts or stops the deposit slot's pulse
-- (CURSOR_CHANGED in newer clients, CURSOR_UPDATE in older ones).
for _, event in ipairs({ "CURSOR_CHANGED", "CURSOR_UPDATE", "USE_COMBINED_BAGS_CHANGED" }) do pcall(events.RegisterEvent, events, event) end

local refreshSoon = false
local function LayoutSoon()
    if refreshSoon then return end
    refreshSoon = true
    C_Timer.After(0.1, function()
        refreshSoon = false
        if win and win:IsShown() then AetherPack_Layout() else packDirty = true end
        local moved = false
        ForEachBagWindow(function(w)
            if w:IsShown() then
                local h = w.h
                LayoutBagWindow(w)                -- a bag swapped for a bigger one, or taken off
                if w.h ~= h or not w:IsShown() then moved = true end
            end
        end)
        if moved then PlaceBagWindows() end
    end)
end

events:SetScript("OnEvent", function(_, event, arg1)
    if event == "CURSOR_CHANGED" or event == "CURSOR_UPDATE" then
        if win then UpdatePulse() end
        return
    end
    if event == "ADDON_LOADED" and arg1 == "AetherPack" then
        AetherPackDB = AetherPackDB or {}
        db = AetherPackDB
        for k, v in pairs(DEFAULTS) do
            if db[k] == nil then db[k] = type(v) == "table" and CopyTable and CopyTable(v) or v end
        end
        if type(db.collapsed) ~= "table" then db.collapsed = { empty = true } end
        if type(db.bagPos) ~= "table" then db.bagPos = {} end
        -- 1.11.0: the windows line up now; old one-by-one spots are cleared once
        if not db.bagLineupV1 then db.bagPos = {}; db.bagStack = nil; db.bagLineupV1 = true end
        if db.bagCols ~= 4 and db.bagCols ~= 6 then db.bagCols = 5 end
    elseif event == "PLAYER_LOGIN" then
        BuildWindow()
        UpdateMoney()          -- also notes the gold you logged in with
        HookBags()
        -- after Blizzard's own check, which waits for the saved settings too
        if EventUtil and EventUtil.ContinueOnVariablesLoaded then
            EventUtil.ContinueOnVariablesLoaded(AetherPack_QuietBagTip)
        else
            AetherPack_QuietBagTip()
        end
        C_Timer.After(2, function() UpdateBackpackCount() end)
        C_Timer.After(1, PreLayout)        -- ready before any fight (see packDirty)
    elseif not win then
        return
    elseif event == "BANKFRAME_OPENED" or event == "GUILDBANKFRAME_OPENED" or event == "MAIL_SHOW"
            or event == "AUCTION_HOUSE_SHOW" or event == "TRADE_SHOW" then
        openerAt = GetTime and GetTime()
        if db.replace then win:Show() end
    elseif event == "MERCHANT_SHOW" then
        win.atMerchant = true
        openerAt = GetTime and GetTime()
        if db.replace then win:Show() end
        LayoutSoon()
    elseif event == "MERCHANT_CLOSED" then
        win.atMerchant = false
        if win.sell then win.sell:Hide() end
        RefreshAll()                     -- the lock guards go away (Dec 7)
    elseif event == "PLAYER_REGEN_DISABLED" then
        PreLayout()                      -- the last moment before the lockdown
    elseif event == "USE_COMBINED_BAGS_CHANGED" then
        C_Timer.After(0, ParkBags)
    elseif event == "PLAYER_REGEN_ENABLED" then
        ParkBags()                       -- (nothing to do unless you logged in or switched in a fight)
        if layoutPending and win:IsShown() then AetherPack_Layout() end
        if bagLayoutPending then
            bagLayoutPending = false
            ForEachBagWindow(function(w) if w:IsShown() then LayoutBagWindow(w) end end)
            PlaceBagWindows()
        end
        ForEachBagWindow(function(w)
            if w.openAfterCombat then w.openAfterCombat = nil; w:Show() end
        end)
    elseif event == "ITEM_LOCK_CHANGED" or event == "BAG_UPDATE_COOLDOWN" then
        -- (tooltips aren't read again for these: see ItemFacts)
        if win:IsShown() then RefreshButtons() end
        ForEachBagWindow(function(w) if w:IsShown() then RefreshBagWindow(w) end end)
    elseif event == "PLAYER_MONEY" then
        UpdateMoney()
    else
        if event == "BAG_UPDATE_DELAYED" then UpdateBackpackCount() end   -- even with the window closed
        if event ~= "QUEST_LOG_UPDATE" then ClearFacts() end           -- bags, level, skills or gear changed
        LayoutSoon()
    end
end)

-- ==========================================
-- SLASH COMMANDS AND API
-- ==========================================
SLASH_AETHERPACK1 = "/pack"
SLASH_AETHERPACK2 = "/aetherpack"
SlashCmdList["AETHERPACK"] = function(msg)
    local cmd, arg = strlower(strtrim(msg or "")):match("^(%S*)%s*(.-)$")
    if cmd == "" then
        Toggle()
    elseif cmd == "open" then            -- for macros (/run OpenAllBags() makes the game block the bank)
        Show()
    elseif cmd == "marktips" then
        db.markTips = (arg == "on") or (arg ~= "off" and db.markTips == false)
        print(PREFIX .. "what the marks mean, in item tooltips: " .. (db.markTips and "|cff33dd66on|r" or "|cffff5555off|r"))
    elseif cmd == "marks" then
        db.marks = (arg == "on") or (arg ~= "off" and db.marks == false)
        print(PREFIX .. "soulbound, can't-use, locked, and special-bag marks: " .. (db.marks and "|cff33dd66on|r" or "|cffff5555off|r"))
        ClearFacts(); RefreshAll(); LayoutSoon()
    elseif cmd == "lock" or cmd == "locks" or cmd == "unlockall" then
        -- Dec 7: locked items
        if cmd == "unlockall" then
            db.locked = {}
            print(PREFIX .. "every item unlocked.")
        elseif arg == "on" or arg == "off" then
            db.locks = (arg == "on")
            print(PREFIX .. "Alt-click locks items so they can't be sold: " .. (db.locks and "|cff33dd66on|r" or "|cffff5555off|r"))
        else
            local names = {}
            for id in pairs(db.locked or {}) do
                local get = (C_Item and C_Item.GetItemInfo) or GetItemInfo
                local ok, name = pcall(get, id)
                names[#names + 1] = (ok and name) or ("item " .. id)
            end
            table.sort(names)
            print(PREFIX .. (#names == 0 and "nothing locked. Alt-click an item to lock it."
                or ("locked (" .. #names .. "): " .. table.concat(names, ", "))))
        end
        RefreshAll()
        LayoutSoon()
    elseif cmd == "replace" then
        db.replace = (arg == "on") or (arg ~= "off" and not db.replace)
        AetherPack_QuietBagTip()
        ParkBags()
        print(PREFIX .. "opens instead of Blizzard's bags: " .. (db.replace and "|cff33dd66on|r" or "|cffff5555off|r"))
    elseif cmd == "columns" and tonumber(arg) then
        db.columns = math.max(6, math.min(16, math.floor(tonumber(arg))))
        AetherPack_Layout()
    elseif cmd == "scale" and tonumber(arg) then
        db.scale = math.max(0.6, math.min(1.5, tonumber(arg)))
        if win then win:SetScale(db.scale) end
        ForEachBagWindow(function(w) w:SetScale(db.scale) end)
        PlaceBagWindows()
    elseif cmd == "deposit" then
        db.deposit = (arg == "on") or (arg ~= "off" and not db.deposit)
        AetherPack_Layout()
        print(PREFIX .. "No swaps. Just drops. slot: " .. (db.deposit and "|cff33dd66on|r" or "|cffff5555off|r"))
    elseif cmd == "pulse" and (arg == "item" or arg == "always" or arg == "off") then
        db.depositPulse = arg
        if AetherPack_UpdatePulse then AetherPack_UpdatePulse() end
        print(PREFIX .. "the deposit slot's number pulses: " .. ({ item = "while you hold an item", always = "all the time", off = "never" })[arg] .. ".")
    elseif cmd == "count" then
        db.backpackCount = (arg == "on") or (arg ~= "off" and not db.backpackCount)
        UpdateBackpackCount()
        print(PREFIX .. "free slots on the backpack button: " .. (db.backpackCount and "|cff33dd66on|r" or "|cffff5555off|r"))
    elseif cmd == "defaults" then
        -- settings back to how they started; where the windows sit and folded sections are kept
        for _, k in ipairs({ "replace", "backpackCount", "columns", "scale", "deposit", "depositPulse", "locks", "marks", "markTips", "bagLineup", "bagCols" }) do db[k] = DEFAULTS[k] end
        ParkBags()
        ForEachBagWindow(function(w) if w:IsShown() then LayoutBagWindow(w) end end)
        PlaceBagWindows()
        -- (your locked items stay locked)
        if win then win:SetScale(db.scale) end
        ForEachBagWindow(function(w) w:SetScale(db.scale) end)
        UpdateBackpackCount()
        if AetherPack_UpdatePulse then AetherPack_UpdatePulse() end
        AetherPack_Layout()
        print(PREFIX .. "settings back to their defaults (window spots kept).")
    elseif cmd == "tidy" then
        AetherPack_Tidy()
    elseif cmd == "lineup" then
        if arg == "on" or arg == "off" then
            db.bagLineup = (arg == "on")
            ForEachBagWindow(function(w) if w:IsShown() then LayoutBagWindow(w) end end)
            PlaceBagWindows()
            print(PREFIX .. "bag windows line up beside the pack: " .. (db.bagLineup and "|cff33dd66on|r" or "|cffff5555off|r"))
        else
            AetherPack_LineUpBagWindows()
            print(PREFIX .. "bag windows lined up beside the pack.")
        end
    elseif cmd == "bagcols" then
        local n = tonumber(arg)
        if n == 4 or n == 5 or n == 6 then
            db.bagCols = n
            ForEachBagWindow(function(w) if w:IsShown() then LayoutBagWindow(w) end end)
            PlaceBagWindows()
            print(PREFIX .. "bag windows: " .. n .. " icons per row.")
        else
            print(PREFIX .. "/pack bagcols 4, 5 or 6 (now " .. (db.bagCols or 5) .. ")")
        end
    elseif cmd == "reset" then
        db.pos = nil
        if win then win:ClearAllPoints(); win:SetPoint("BOTTOMRIGHT", UIParent, "BOTTOMRIGHT", -80, 120) end
        db.bagPos = {}
        db.bagStack = nil
        PlaceBagWindows()
        print(PREFIX .. "windows back in their starting spots.")
    else
        print(PREFIX .. "your bags, sorted into sections.")
        print("  /pack                 open or close (B opens it too)")
        print("  /pack open            open it, for macros (don't use /run OpenAllBags(): it can block your bank)")
        print("  Click a bag on the bag bar to open just that bag.")
        print("  /pack replace on|off  open instead of Blizzard's bags")
        print("  /pack columns 6-16    icons per row")
        print("  /pack bagcols 4|5|6   icons per row in the one-bag windows")
        print("  /pack tidy            move shards, ammo and reagents into the bags made for them")
        print("  /pack lineup          line the bag windows up beside the pack again")
        print("  /pack lineup on|off   bag windows line up by themselves, or stay where you drag each")
        print("  /pack count on|off    free bag slots on the backpack button")
        print("  /pack deposit on|off  the No swaps. Just drops. slot")
        print("  /pack marks on|off    soulbound band, can't-use red, locked gold wash, special-bag letters")
        print("  /pack marktips on|off what each mark means, in the item's tooltip")
        print("  /pack locks           list locked items (Alt-click an item to lock or unlock it)")
        print("  /pack lock on|off     Alt-click locks items so they can't be sold")
        print("  /pack unlockall       unlock every item")
        print("  /pack pulse item|always|off  when its number pulses")
        print("  /pack scale 0.6-1.5   window size")
        print("  /pack reset           windows back to their starting spots")
        print("  /pack defaults        settings back to their defaults")
    end
end

AetherPack_API = {
    Toggle = Toggle,
    Layout = function() AetherPack_Layout() end,
}
