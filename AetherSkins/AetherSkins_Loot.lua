-- AetherSkins: quest items stand out in the loot window (user, Nov 29 09:03,
-- option B + "!"). Every quest item's row gets the quest blue edge (the
-- AetherMarks quest-mob color) with a soft glow, and its "Common"/"Uncommon"
-- label reads "Quest Item" in the same blue. An item that STARTS a quest also
-- gets a navy "!" badge on its icon's top-right corner (Blizzard's meaning of
-- "!": click it to get a quest).
-- What the game says about each slot: GetLootSlotInfo -> ..., isQuestItem,
-- questID, isActive (a questID you're not on yet = it starts a quest).
-- Rows are reused by the loot list, so they're marked again after each
-- refresh (the row's Init, and a frame after each loot event). Nothing is
-- written into Blizzard's frames: our pieces live in a weak table.

local W = AetherSkins_Windows
if not (W and W.H) then return end
local H = W.H
local Tex, RoundPieces, MEDIA, WHITE, NAVY = H.Tex, H.RoundPieces, H.MEDIA, H.WHITE, H.NAVY

local L = {}
W.Loot = L
local QBLUE = { 0.54, 0.81, 0.94 }       -- AetherMarks quest blue
local marks = setmetatable({}, { __mode = "k" })   -- row -> our pieces
local hooked = setmetatable({}, { __mode = "k" })

-- Which loot slot a row shows.
local function SlotOf(row)
    if row.GetSlotIndex then
        local ok, s = pcall(row.GetSlotIndex, row)
        if ok and type(s) == "number" then return s end
    end
    if row.GetElementData then
        local ok, d = pcall(row.GetElementData, row)
        if ok and type(d) == "table" and type(d.slotIndex) == "number" then return d.slotIndex end
    end
    return row.slotIndex
end

-- quest item?, starts a quest?, quality
function L.Info(slot)
    if not (slot and GetLootSlotInfo) then return false, false end
    local ok, _, _, _, _, quality, _, isQuestItem, questID, isActive = pcall(GetLootSlotInfo, slot)
    if not ok then return false, false end
    local starts = questID ~= nil and questID ~= 0 and not isActive
    return (isQuestItem or (questID ~= nil and questID ~= 0)) and true or false, starts and true or false, quality
end

-- The row's quality label ("Common"...): Blizzard's QualityText, or any of its
-- font strings that reads a quality name.
local QUALITY_WORDS = {}
for q = 0, 8 do
    local w = _G["ITEM_QUALITY" .. q .. "_DESC"]
    if w then QUALITY_WORDS[w] = true end
end
local function QualityLabel(row)
    if row.QualityText and row.QualityText.SetText then return row.QualityText end
    for _, r in ipairs({ row:GetRegions() }) do
        if r.GetObjectType and r:GetObjectType() == "FontString" then
            local ok, t = pcall(r.GetText, r)
            if ok and type(t) == "string" and QUALITY_WORDS[t] then return r end
        end
    end
end

local function IconOf(row)
    local item = row.Item or row.item
    return (item and (item.icon or item.Icon)) or item or row.Icon
end

local function Pieces(row)
    local m = marks[row]
    if m then return m end
    m = {}
    local o = CreateFrame("Frame", nil, row)
    o:SetAllPoints(row)
    o:SetFrameLevel((row:GetFrameLevel() or 1) + 3)
    o:EnableMouse(false)
    m.frame = o
    -- edge + two faint outer lines for the glow
    m.box = Tex(o, "OVERLAY", 0, WHITE, { 1, 1, 1, 0 })
    m.box:SetAllPoints(o)
    m.edge = RoundPieces(o, "OVERLAY", 2, m.box, "line", { QBLUE[1], QBLUE[2], QBLUE[3], 1 })
    m.glow = {}
    for i, a in ipairs({ 0.45, 0.2 }) do
        local g = Tex(o, "OVERLAY", 1, WHITE, { 1, 1, 1, 0 })
        g:SetPoint("TOPLEFT", o, "TOPLEFT", -i, i); g:SetPoint("BOTTOMRIGHT", o, "BOTTOMRIGHT", i, -i)
        for _, t in ipairs(RoundPieces(o, "OVERLAY", 1, g, "line", { QBLUE[1], QBLUE[2], QBLUE[3], a }, 5)) do
            m.glow[#m.glow + 1] = t
        end
    end
    -- the "!" badge
    local b = CreateFrame("Frame", nil, o)
    b:SetSize(13, 13)
    local disc = Tex(b, "ARTWORK", 0, MEDIA .. "disc_plain", { NAVY[1], NAVY[2], NAVY[3], 1 })
    disc:SetAllPoints(b)
    local ring = Tex(b, "ARTWORK", 1, MEDIA .. "ring_thin", { QBLUE[1], QBLUE[2], QBLUE[3], 1 })
    ring:SetAllPoints(b)
    local bang = b:CreateFontString(nil, "OVERLAY")
    if W.ours then W.ours[bang] = true end
    local font = H.FontFile and H.FontFile("Bold")
    if not (font and bang:SetFont(font, 10, "")) then bang:SetFontObject("GameFontHighlightSmall") end
    bang:SetPoint("CENTER", b, "CENTER", 0, 0)
    bang:SetText("!")
    bang:SetTextColor(1, 1, 1)
    m.badge = b
    marks[row] = m
    return m
end

local function Show(m, on)
    for _, t in ipairs(m.edge) do t:SetShown(on) end
    for _, t in ipairs(m.glow) do t:SetShown(on) end
end

function L.Mark(row)
    if not row or not row.GetRegions then return end
    local slot = SlotOf(row)
    local quest, starts = L.Info(slot)
    local m = marks[row]
    if not quest then
        if m then
            Show(m, false); m.badge:Hide()
            -- the label's own color back, if Blizzard didn't set it again
            if m.label and m.labelColor and m.label.GetText and m.label:GetText() ~= "Quest Item" then
                local c = m.labelColor
                m.label:SetTextColor(c[1], c[2], c[3])
            end
        end
        return
    end
    m = Pieces(row)
    Show(m, true)
    local label = QualityLabel(row)
    if label then
        if label.GetTextColor and label:GetText() ~= "Quest Item" then
            local r, g, bl = label:GetTextColor()
            if r then m.labelColor = { r, g, bl } end
        end
        m.label = label
        label:SetText("Quest Item")
        label:SetTextColor(QBLUE[1], QBLUE[2], QBLUE[3])
    end
    local icon = IconOf(row)
    if starts and icon then
        m.badge:ClearAllPoints()
        m.badge:SetPoint("CENTER", icon, "TOPRIGHT", -1, -1)
        m.badge:Show()
    else
        m.badge:Hide()
    end
end

local function Hook(row)
    if hooked[row] or not hooksecurefunc then return end
    hooked[row] = true
    for _, method in ipairs({ "Init", "Refresh" }) do
        if type(row[method]) == "function" then
            pcall(hooksecurefunc, row, method, function(self) pcall(L.Mark, self) end)
        end
    end
end

function L.Rows()
    local rows = {}
    local box = LootFrame and LootFrame.ScrollBox
    if box and box.ForEachFrame then
        pcall(box.ForEachFrame, box, function(row) rows[#rows + 1] = row end)
    end
    if #rows == 0 then   -- older loot window: LootButton1..n
        for i = 1, (LOOTFRAME_NUMBUTTONS or 4) do
            local b = _G["LootButton" .. i]
            if b then rows[#rows + 1] = b end
        end
    end
    return rows
end

function L.Refresh()
    if not W.started then return end
    for _, row in ipairs(L.Rows()) do
        Hook(row)
        pcall(L.Mark, row)
    end
end

local ev = CreateFrame("Frame")
for _, e in ipairs({ "LOOT_OPENED", "LOOT_SLOT_CHANGED", "LOOT_SLOT_CLEARED" }) do pcall(ev.RegisterEvent, ev, e) end
ev:SetScript("OnEvent", function()
    if C_Timer then C_Timer.After(0, function() pcall(L.Refresh) end) else pcall(L.Refresh) end
end)
