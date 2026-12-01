-- ==========================================
-- AetherLedger: a quest's rewards when you point at it in the quest tracker
-- (user, Dec 1 03:38, mockup mock/tracker_rewards.py option A): a card left
-- of the tracker with the quest's name and level, its experience and money,
-- the items you get or choose from (names in their quality color), and how
-- far its chain goes ("Leads to 2 more quests, up to level 23", from our quest
-- data). Only for quests in your log: the game gives their rewards. Switch:
-- AetherLedgerDB.rewardCard (nil = on), /ledger rewards, Hub > Quests & Mobs.
-- Nothing runs on its own: it shows on the tracker's own hover and hides when
-- the mouse leaves.
-- ==========================================

local GOLD, BLUE, GRAY = { 1, 0.69, 0 }, { 0.3, 0.65, 1 }, { 0.63, 0.65, 0.7 }
local W = 290
local ICON, ROW = 26, 32

local function On() return not AetherLedgerDB or AetherLedgerDB.rewardCard ~= false end

local card
local function Font(fs, weight, size)
    local dir = AETHER_FONT_DIR or "Interface\\AddOns\\AetherHub\\Media\\Fonts\\FiraSans-"
    pcall(fs.SetFont, fs, dir .. weight .. ".ttf", size, "")
end
local function FS(parent, weight, size)
    local fs = parent:CreateFontString(nil, "OVERLAY", "GameFontNormal")
    Font(fs, weight, size)
    return fs
end

local function Build()
    card = CreateFrame("Frame", "AetherLedgerRewardCard", UIParent, "BackdropTemplate")
    card:SetFrameStrata("TOOLTIP")
    card:SetWidth(W)
    card:EnableMouse(false)
    if card.SetBackdrop then
        card:SetBackdrop({ bgFile = "Interface\\Buttons\\WHITE8x8", edgeFile = "Interface\\Buttons\\WHITE8x8", edgeSize = 1 })
        card:SetBackdropColor(0.055, 0.1, 0.19, 0.95)
        card:SetBackdropBorderColor(BLUE[1], BLUE[2], BLUE[3], 0.9)
    end
    if AetherHub_Decorate then pcall(AetherHub_Decorate, card, 0) end
    card.title = FS(card, "SemiBold", 15); card.title:SetPoint("TOPLEFT", 14, -12)
    card.title:SetPoint("RIGHT", card, "RIGHT", -70, 0); card.title:SetJustifyH("LEFT"); card.title:SetWordWrap(false)
    card.title:SetTextColor(GOLD[1], GOLD[2], GOLD[3])
    card.level = FS(card, "Regular", 11); card.level:SetPoint("TOPRIGHT", -14, -14); card.level:SetTextColor(GRAY[1], GRAY[2], GRAY[3])
    card.line = card:CreateTexture(nil, "ARTWORK"); card.line:SetColorTexture(GOLD[1], GOLD[2], GOLD[3], 0.55)
    card.line:SetHeight(1); card.line:SetPoint("TOPLEFT", 14, -34); card.line:SetPoint("TOPRIGHT", -14, -34)
    card.lines, card.rows = {}, {}
    card:Hide()
end

-- a label on the left, a value on the right
local function Line(i)
    local l = card.lines[i]
    if not l then
        l = { left = FS(card, "Regular", 12), right = FS(card, "Regular", 12) }
        l.left:SetTextColor(GRAY[1], GRAY[2], GRAY[3]); l.left:SetJustifyH("LEFT"); l.right:SetJustifyH("RIGHT")
        card.lines[i] = l
    end
    return l
end
-- an item: icon and name (quality color); also used for headings (no icon)
local function Row(i)
    local r = card.rows[i]
    if not r then
        r = { icon = card:CreateTexture(nil, "ARTWORK"), name = FS(card, "Regular", 12) }
        r.icon:SetSize(ICON, ICON); r.name:SetJustifyH("LEFT"); r.name:SetWordWrap(false)
        card.rows[i] = r
    end
    return r
end

local function Call(f, ...)
    if type(f) ~= "function" then return end
    local ok, a, b, c, d, e, g = pcall(f, ...)
    if ok then return a, b, c, d, e, g end
end

-- The rewards the game gives for a quest in your log.
local function Rewards(id)
    local Q = C_QuestLog or {}
    if Q.SetSelectedQuest then Call(Q.SetSelectedQuest, id) end      -- older calls read the selected quest
    local r = { xp = Call(GetQuestLogRewardXP, id) or 0, money = Call(GetQuestLogRewardMoney, id) or 0,
                items = {}, choices = {} }
    for i = 1, Call(GetNumQuestLogRewards, id) or 0 do
        local name, tex, count, quality = Call(GetQuestLogRewardInfo, i, id)
        if name then r.items[#r.items + 1] = { name = name, tex = tex, count = count, quality = quality } end
    end
    for i = 1, Call(GetNumQuestLogChoices, id, true) or Call(GetNumQuestLogChoices, id) or 0 do
        local name, tex, count, quality = Call(GetQuestLogChoiceInfo, i, id)
        if name then r.choices[#r.choices + 1] = { name = name, tex = tex, count = count, quality = quality } end
    end
    return r
end

local function QualityColor(q)
    local c = ITEM_QUALITY_COLORS and q and ITEM_QUALITY_COLORS[q]
    if c then return c.r, c.g, c.b end
    return 1, 1, 1
end

local function Chain(id)
    local d = AetherLedger_Data and AetherLedger_Data[id]
    local len, top = d and d[12], d and d[11]
    if type(len) == "number" and len > 1 then
        local s = "Leads to " .. (len - 1) .. " more quest" .. (len > 2 and "s" or "")
        if type(top) == "number" then s = s .. ", up to level " .. top end
        return s
    end
end

local function Fill(id)
    local Q = C_QuestLog or {}
    local title = Call(Q.GetTitleForQuestID, id) or (AetherLedger_Data and AetherLedger_Data[id] and AetherLedger_Data[id][1]) or "Quest"
    local idx = Call(Q.GetLogIndexForQuestID, id)
    local info = idx and Call(Q.GetInfo, idx)
    local level = info and info.level or (AetherLedger_Data and AetherLedger_Data[id] and AetherLedger_Data[id][3])
    local r = Rewards(id)
    card.title:SetText(title)
    card.level:SetText(level and ("Level " .. level) or "")
    local y, nl, nr = -44, 0, 0
    local function Pair(left, right, color)
        nl = nl + 1; local l = Line(nl)
        l.left:ClearAllPoints(); l.left:SetPoint("TOPLEFT", 14, y); l.left:SetText(left); l.left:Show()
        l.right:ClearAllPoints(); l.right:SetPoint("TOPRIGHT", -14, y); l.right:SetText(right); l.right:Show()
        if color then l.right:SetTextColor(color[1], color[2], color[3]) else l.right:SetTextColor(1, 1, 1) end
        y = y - 20
    end
    if r.xp > 0 then Pair("Experience", (BreakUpLargeNumbers and BreakUpLargeNumbers(r.xp) or r.xp) .. " XP", BLUE) end
    if r.money > 0 then Pair("Money", GetCoinTextureString and GetCoinTextureString(r.money) or tostring(r.money)) end
    local function Heading(text)
        nr = nr + 1; local row = Row(nr)
        row.icon:Hide()
        row.name:ClearAllPoints(); row.name:SetPoint("TOPLEFT", 14, y - 4); row.name:SetPoint("RIGHT", card, "RIGHT", -14, 0)
        row.name:SetText(text); row.name:SetTextColor(GOLD[1], GOLD[2], GOLD[3]); row.name:Show()
        y = y - 22
    end
    local function Items(list)
        for _, it in ipairs(list) do
            nr = nr + 1; local row = Row(nr)
            row.icon:ClearAllPoints(); row.icon:SetPoint("TOPLEFT", 14, y); row.icon:SetTexture(it.tex); row.icon:Show()
            row.name:ClearAllPoints(); row.name:SetPoint("LEFT", row.icon, "RIGHT", 8, 0); row.name:SetPoint("RIGHT", card, "RIGHT", -14, 0)
            row.name:SetText(it.name .. ((it.count and it.count > 1) and (" x" .. it.count) or ""))
            row.name:SetTextColor(QualityColor(it.quality)); row.name:Show()
            y = y - ROW
        end
    end
    if #r.choices > 0 then Heading(#r.choices > 1 and "Choose one:" or "You'll get:"); Items(r.choices) end
    if #r.items > 0 then Heading(#r.choices > 0 and "You'll also get:" or "You'll get:"); Items(r.items) end
    if r.xp == 0 and r.money == 0 and #r.items == 0 and #r.choices == 0 then Pair("Rewards", "none listed") end
    local chain = Chain(id)
    nr = nr + 1; local foot = Row(nr); foot.icon:Hide()
    if chain then
        foot.name:ClearAllPoints(); foot.name:SetPoint("TOPLEFT", 14, y - 6); foot.name:SetPoint("RIGHT", card, "RIGHT", -14, 0)
        foot.name:SetText(chain); foot.name:SetTextColor(BLUE[1], BLUE[2], BLUE[3]); foot.name:Show()
        y = y - 26
    else
        foot.name:Hide()
    end
    for i = nl + 1, #card.lines do card.lines[i].left:Hide(); card.lines[i].right:Hide() end
    for i = nr + 1, #card.rows do card.rows[i].icon:Hide(); card.rows[i].name:Hide() end
    card:SetHeight(-y + 8)
end

local function ShowFor(block)
    local id = tonumber(block.id)
    if not (On() and id) then return end
    if C_QuestLog and C_QuestLog.GetLogIndexForQuestID and not Call(C_QuestLog.GetLogIndexForQuestID, id) then return end
    if not card then Build() end
    Fill(id)
    card:ClearAllPoints()
    -- beside the game's own tooltip when it's showing for this quest, else beside the tracker
    if GameTooltip and GameTooltip:IsShown() and GameTooltip:GetOwner() == block then
        card:SetPoint("TOPRIGHT", GameTooltip, "TOPLEFT", -6, 0)
    else
        card:SetPoint("TOPRIGHT", block, "TOPLEFT", -40, 4)
    end
    card:Show()
end
local function Hide() if card then card:Hide() end end

local hooked = setmetatable({}, { __mode = "k" })
local function Hook(block)
    if hooked[block] or not block.UpdateHighlight then return end
    hooked[block] = true
    hooksecurefunc(block, "UpdateHighlight", function(self)
        if self.isHighlighted then pcall(ShowFor, self) else Hide() end
    end)
    if block.HookScript then block:HookScript("OnHide", Hide) end
end
local function HookModule(module)
    local blocks = module and module.usedBlocks
    if type(blocks) ~= "table" then return end
    for _, v in pairs(blocks) do
        if type(v) == "table" and v.HeaderText then Hook(v)
        elseif type(v) == "table" then
            for _, b in pairs(v) do if type(b) == "table" and b.HeaderText then Hook(b) end end
        end
    end
end

local MODULES = { "QuestObjectiveTracker", "CampaignQuestObjectiveTracker" }
local installed
local function Install()
    if installed then return end
    local any
    for _, name in ipairs(MODULES) do
        local m = _G[name]
        if m and m.Update then
            any = true
            hooksecurefunc(m, "Update", function(self) pcall(HookModule, self) end)
            pcall(HookModule, m)
        end
    end
    installed = any
end
local ev = CreateFrame("Frame")
ev:RegisterEvent("PLAYER_LOGIN"); ev:RegisterEvent("ADDON_LOADED")
ev:SetScript("OnEvent", function(_, event, name)
    if event == "PLAYER_LOGIN" or name == "Blizzard_ObjectiveTracker" then pcall(Install) end
end)

AetherLedger_Rewards = { ShowFor = ShowFor, Hide = Hide, Install = Install,
    Toggle = function(on)
        AetherLedgerDB = AetherLedgerDB or {}
        if on == nil then on = not On() end
        if on then AetherLedgerDB.rewardCard = nil else AetherLedgerDB.rewardCard = false end
        if not on then Hide() end
        return on
    end, On = On }
