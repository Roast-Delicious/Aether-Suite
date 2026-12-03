-- AetherBars: flat Aether art on the bag bar (user, Dec 3 2026).
-- Each bag button shows gold bags on navy. How many bags = how big the bag is
-- (1: up to 7 slots, 2: 8-11, 3: 12-19, 4: 20 or more); the colored mark on
-- the front bag = what kind it is (reagent, alchemy, herb, enchanting,
-- engineering, mining, soul). Quivers show more arrows and ammo pouches more
-- bullets as they get bigger. The backpack is always the backpack.
-- Only the picture changes: our art sits over Blizzard's icon, which stays
-- underneath, so clicks, drags, tooltips and the equipped outline still work.
-- Art: AetherHub/Media/bags (tools/gen_bag_art.py).

local MEDIA = "Interface\\AddOns\\AetherHub\\Media\\bags\\"
local C = C_Container or {}
local REAGENT = Enum and Enum.BagIndex and Enum.BagIndex.ReagentBag

local SLOTS = {
    { "MainMenuBarBackpackButton", 0 },
    { "CharacterBag0Slot", 1 }, { "CharacterBag1Slot", 2 },
    { "CharacterBag2Slot", 3 }, { "CharacterBag3Slot", 4 },
}
if REAGENT then SLOTS[#SLOTS + 1] = { "CharacterReagentBag0Slot", REAGENT } end

-- Bag family flags (GetContainerNumFreeSlots' second value), first match wins.
local FAMILY = {
    { 1, "quiver" }, { 2, "ammo" }, { 4, "soul" }, { 32, "herb" },
    { 64, "enchant" }, { 128, "engineer" }, { 1024, "mining" },
}
-- Item class 1 (Container) subclasses, if the family says nothing.
local CONTAINER = { [1] = "soul", [2] = "herb", [3] = "enchant", [4] = "engineer", [6] = "mining" }
-- Item class 11 (Quiver) subclasses.
local QUIVER = { [2] = "quiver", [3] = "ammo" }
-- Alchemy bags: the game has no alchemy bag type, so they're listed by item
-- ID (add any that /cb bags probe shows). Empty until one turns up.
AetherBars_AlchemyBags = AetherBars_AlchemyBags or {}

local function Has(flags, bit) return math.floor(flags / bit) % 2 == 1 end

local function NumSlots(bag)
    local f = C.GetContainerNumSlots or GetContainerNumSlots
    local ok, n = pcall(f, bag)
    return (ok and type(n) == "number") and n or 0
end

local function Family(bag)
    local f = C.GetContainerNumFreeSlots or GetContainerNumFreeSlots
    if not f then return 0 end
    local ok, _, fam = pcall(f, bag)
    return (ok and type(fam) == "number") and fam or 0
end

local function ItemID(bag)
    local toInv = C.ContainerIDToInventoryID or ContainerIDToInventoryID
    if not toInv then return nil end
    local ok, inv = pcall(toInv, bag)
    if not ok or not inv then return nil end
    return GetInventoryItemID("player", inv)
end

local function ClassOf(id)
    local info = (C_Item and C_Item.GetItemInfoInstant) or GetItemInfoInstant
    if not (info and id) then return nil end
    local _, _, _, _, _, classID, subID = info(id)
    return classID, subID
end

-- 1-4 bags for the slot count.
function AetherBars_BagTier(slots)
    if slots <= 7 then return 1 elseif slots <= 11 then return 2
    elseif slots <= 19 then return 3 else return 4 end
end

-- What a bag slot shows: (image name, kind, slots, item ID), or nil when empty.
function AetherBars_BagArtFor(bag)
    if bag == 0 then return "backpack", "backpack", NumSlots(0) end
    local id = ItemID(bag)
    if not id then return nil end
    local slots = NumSlots(bag)
    local kind
    local fam = Family(bag)
    for _, f in ipairs(FAMILY) do
        if Has(fam, f[1]) then kind = f[2]; break end
    end
    if not kind then
        local classID, subID = ClassOf(id)
        if classID == 11 then kind = QUIVER[subID]
        elseif classID == 1 then kind = CONTAINER[subID] end
    end
    if not kind and AetherBars_AlchemyBags[id] then kind = "alchemy" end
    -- The reagent slot holds reagent bags; a warlock's soul bag there stays a soul bag.
    if bag == REAGENT and kind ~= "soul" then kind = "reagent" end
    kind = kind or "bag"
    return kind .. "_" .. AetherBars_BagTier(slots), kind, slots, id
end

local function On()
    return not (AetherBarsDB and AetherBarsDB.bagArt == false)
end

-- A 1px Aether-blue outline around a region (pixel-snapped where possible).
-- Shared with AetherBars_Micro.lua.
function AetherBars_Outline(owner, region, layer, sub)
    local lines = {}
    local function L() local t = owner:CreateTexture(nil, layer or "ARTWORK", nil, sub or 7)
        t:SetColorTexture(0.3, 0.7, 1, 1); lines[#lines + 1] = t; return t end
    local px = (PixelUtil and PixelUtil.GetNearestPixelSize) and PixelUtil.GetNearestPixelSize(1, owner:GetEffectiveScale(), 1) or 1
    local top, bot, lef, rig = L(), L(), L(), L()
    top:SetPoint("TOPLEFT", region, "TOPLEFT"); top:SetPoint("TOPRIGHT", region, "TOPRIGHT"); top:SetHeight(px)
    bot:SetPoint("BOTTOMLEFT", region, "BOTTOMLEFT"); bot:SetPoint("BOTTOMRIGHT", region, "BOTTOMRIGHT"); bot:SetHeight(px)
    lef:SetPoint("TOPLEFT", region, "TOPLEFT"); lef:SetPoint("BOTTOMLEFT", region, "BOTTOMLEFT"); lef:SetWidth(px)
    rig:SetPoint("TOPRIGHT", region, "TOPRIGHT"); rig:SetPoint("BOTTOMRIGHT", region, "BOTTOMRIGHT"); rig:SetWidth(px)
    return lines
end

local function Art(button)
    if button.aetherBagArt then return button.aetherBagArt end
    local icon = button.cleanIcon or button.icon or _G[(button:GetName() or "") .. "IconTexture"]
    local t = button:CreateTexture(nil, "ARTWORK", nil, 6)
    if icon then t:SetAllPoints(icon) else t:SetAllPoints(button) end
    t:Hide()
    -- Blue outline round the whole button, like the micro menu (user Dec 3 11:42).
    button.aetherBagLines = AetherBars_Outline(button, button, "ARTWORK", 7)
    for _, l in ipairs(button.aetherBagLines) do l:Hide() end
    button.aetherBagArt = t
    return t
end

local function Lines(button, show)
    for _, l in ipairs(button.aetherBagLines or {}) do l:SetShown(show) end
end

function AetherBars_UpdateBagArt()
    for _, s in ipairs(SLOTS) do
        local button = _G[s[1]]
        if button then
            local name = On() and AetherBars_BagArtFor(s[2])
            if name then
                local t = Art(button)
                t:SetTexture(MEDIA .. name)
                t:Show(); Lines(button, true)
            elseif button.aetherBagArt then
                button.aetherBagArt:Hide(); Lines(button, false)
            end
        end
    end
end

-- Several bag events come at once: one update a moment later.
local pending
local function Soon()
    if pending then return end
    pending = true
    C_Timer.After(0.1, function() pending = nil; AetherBars_UpdateBagArt() end)
end

local ev = CreateFrame("Frame")
for _, e in ipairs({ "PLAYER_ENTERING_WORLD", "BAG_UPDATE", "BAG_CONTAINER_UPDATE",
        "PLAYER_EQUIPMENT_CHANGED", "UNIT_INVENTORY_CHANGED", "BAG_SLOT_FLAGS_UPDATED" }) do
    pcall(ev.RegisterEvent, ev, e)
end
ev:SetScript("OnEvent", function(_, e, unit)
    if e == "UNIT_INVENTORY_CHANGED" and unit ~= "player" then return end
    Soon()
end)

-- /cb bags on|off|probe
function AetherBars_BagArtCommand(val, Print)
    Print = Print or print
    if val == "on" or val == "off" then
        AetherBarsDB = AetherBarsDB or {}
        if val == "on" then AetherBarsDB.bagArt = nil else AetherBarsDB.bagArt = false end
        AetherBars_UpdateBagArt()
        Print("Flat bag art: " .. val)
    elseif val == "probe" then
        for _, s in ipairs(SLOTS) do
            local name, kind, slots, id = AetherBars_BagArtFor(s[2])
            if name then
                local classID, subID = ClassOf(id)
                Print(("bag %d: %s, %d slots, family %d, class %s/%s, item %s -> %s"):format(
                    s[2], tostring(id and (GetItemInfo and GetItemInfo(id)) or kind), slots,
                    s[2] == 0 and 0 or Family(s[2]), tostring(classID), tostring(subID), tostring(id), name))
            else
                Print(("bag %d: empty"):format(s[2]))
            end
        end
    else
        Print("/cb bags on|off   flat Aether art on the bag buttons (now " .. (On() and "on" or "off") .. ")")
        Print("/cb bags probe    what each bag slot holds and which art it gets")
    end
end
