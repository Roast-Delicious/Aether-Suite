-- ==========================================
-- AetherLedger: a quest's rewards when you point at it in the quest tracker
-- (user, Dec 1 03:38, mockup mock/tracker_rewards.py option A): a card left
-- of the tracker with the quest's name and level, its experience and money,
-- the items you get or choose from (names in their quality color), and how
-- far its chain goes ("Leads to 2 more quests, up to level 23", from our quest
-- data). Only for quests in your log: the game gives their rewards. Switch:
-- AetherLedgerDB.rewardCard (nil = on), /ledger rewards, Hub > Quests & Mobs.
-- Dec 2 15:19 (user): it opens after the mouse rests on a quest for 0.4 s, so
-- swiping past the tracker doesn't open it; once open, it follows at once.
-- Dec 20 (user): 0.7 s; the next quest after 0.3 s; gone as soon as the mouse
-- is off the quest and the card (a moment to cross onto the card).
-- Dec 1 06:21 (user, option B + key stats, mockup mock/reward_keystats.py):
--   * it stays open while you move onto it: it closes once the mouse is off
--     both the quest and the card (Dec 20: at once, not after half a
--     second); hold Alt to keep it open
--   * point at a reward for its item tooltip (Shift: compare with yours;
--     Ctrl-click: try it on; Shift-click: link it)
--   * each item is judged against what you wear by your key stats and their
--     weights (AetherItemID, Hub > Bags & Items): "12% better" / "71% worse",
--     "can't use" with the reason, the best choice tagged BEST FOR YOU, and
--     when nothing beats your gear, the one that sells best
-- ==========================================

local GOLD, BLUE, GRAY = { 1, 0.69, 0 }, { 0.3, 0.65, 1 }, { 0.63, 0.65, 0.7 }
local W = 330
local ICON, ROW = 28, 42
-- Dec 20 07:28 (user, clip 07-26-59: "the tracker tooltip still shows up a
-- bit too early, and it lingers too long. It should stay if the mouse hovers
-- over the quest, or the user points to rewards. otherwise, it should
-- disappear"): it opened after 0.4 s, switched at once to any quest the mouse
-- crossed on its way out, and always waited half a second after the mouse left.
local OPEN_DELAY = 0.7      -- seconds on a quest before the card opens (was 0.4; Dec 2: 0 -> 0.4)
local SWITCH_DELAY = 0.3    -- just after a card was open: seconds on the next quest before it opens
                            -- (was at once: sweeping down the tracker flashed each quest's card)
local RECENT = 0.6          -- "just after": a card shown or closed this many seconds ago
local HEAD_GRACE = 0.25     -- leaving the quest across the gap onto the card: time to reach it
local GRACE = 0.1           -- off the card (or Alt let go): gone almost at once (was 0.5)
local UP, DOWN, DIM = { 0.35, 0.86, 0.43 }, { 0.92, 0.35, 0.35 }, { 0.43, 0.45, 0.51 }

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
    card:EnableMouse(true)          -- you can move onto it (Dec 1 06:21)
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
-- an item: icon, name (quality color), a second line (slot, type, stats),
-- the verdict on the right, and a button over it all for the item tooltip;
-- also used for headings and the footer (no icon)
local OnRowEnter, OnRowClick
local function Row(i)
    local r = card.rows[i]
    if not r then
        r = { icon = card:CreateTexture(nil, "ARTWORK"), name = FS(card, "Regular", 12),
              sub = FS(card, "Regular", 11), verdict = FS(card, "Regular", 11) }
        r.icon:SetSize(ICON, ICON); r.name:SetJustifyH("LEFT"); r.name:SetWordWrap(false)
        r.sub:SetJustifyH("LEFT"); r.sub:SetWordWrap(false); r.verdict:SetJustifyH("RIGHT")
        local b = CreateFrame("Button", nil, card, "BackdropTemplate")
        b:SetScript("OnEnter", function(self) if OnRowEnter then OnRowEnter(self) end end)
        b:SetScript("OnLeave", function() if GameTooltip then GameTooltip:Hide() end end)
        b:SetScript("OnClick", function(self) if OnRowClick then OnRowClick(self) end end)
        if b.SetBackdrop then
            b:SetBackdrop({ edgeFile = "Interface\\Buttons\\WHITE8x8", edgeSize = 1 })
            b:SetBackdropBorderColor(GOLD[1], GOLD[2], GOLD[3], 0)
        end
        b:Hide()
        r.button = b
        -- BEST FOR YOU: a small gold tag on the row's top-right
        r.tag = card:CreateTexture(nil, "OVERLAY"); r.tag:SetColorTexture(GOLD[1], GOLD[2], GOLD[3], 1)
        r.tagText = FS(card, "SemiBold", 9); r.tagText:SetTextColor(0.055, 0.1, 0.19)
        r.tag:Hide(); r.tagText:Hide()
        card.rows[i] = r
    end
    return r
end
local function HideRow(r)
    for _, k in ipairs({ "icon", "name", "sub", "verdict", "tag", "tagText" }) do r[k]:Hide() end
    r.button:Hide()
end

local function Call(f, ...)
    if type(f) ~= "function" then return end
    local ok, a, b, c, d, e, g = pcall(f, ...)
    if ok then return a, b, c, d, e, g end
end

-- The rewards the game gives for a quest in your log. Older game calls read
-- the quest selected in the log: select it, read, and put the selection back.
-- Not in combat: selecting a quest refreshes the game's open quest log from
-- our code, which is blocked then (Dec 14, Blocked action x138). The last
-- rewards read for the quest are used instead (nil if none yet).
local lastRead = {}
local function Selected(id, fn)
    if InCombatLockdown and InCombatLockdown() then return lastRead[id] end
    local Q = C_QuestLog or {}
    local r
    if Q.SetSelectedQuest then
        Call(Q.SetSelectedQuest, id); r = fn()
    else
        local idx = Call(GetQuestLogIndexByID, id)
        local prev = Call(GetQuestLogSelection)
        if idx and SelectQuestLogEntry then Call(SelectQuestLogEntry, idx) end
        r = fn()
        if prev and SelectQuestLogEntry then Call(SelectQuestLogEntry, prev) end
    end
    lastRead[id] = r
    return r
end
local function Rewards(id)
    return Selected(id, function()
        local r = { xp = Call(GetQuestLogRewardXP, id) or 0, money = Call(GetQuestLogRewardMoney, id) or 0,
                    items = {}, choices = {} }
        for i = 1, Call(GetNumQuestLogRewards, id) or 0 do
            local name, tex, count, quality = Call(GetQuestLogRewardInfo, i, id)
            if name then r.items[#r.items + 1] = { name = name, tex = tex, count = count, quality = quality,
                link = Call(GetQuestLogItemLink, "reward", i) } end
        end
        for i = 1, Call(GetNumQuestLogChoices, id, true) or Call(GetNumQuestLogChoices, id) or 0 do
            local name, tex, count, quality = Call(GetQuestLogChoiceInfo, i, id)
            if name then r.choices[#r.choices + 1] = { name = name, tex = tex, count = count, quality = quality,
                link = Call(GetQuestLogItemLink, "choice", i) } end
        end
        return r
    end)
end

-- How an item compares with your gear (AetherItemID's key stats), or nil
-- while the game hasn't sent the item yet.
local pending
local function Judge(it)
    local KS = AetherItemID_Stats
    if not (it.link and KS and KS.Judge) then return false end     -- false: nothing to judge
    local ok, j = pcall(KS.Judge, it.link)
    if not ok then return false end
    if j == nil then pending = true end
    return j
end
local function Verdict(j)
    if j == nil then return "checking...", DIM end
    if not j then return "", DIM end
    if not j.usable then return "can't use", DIM end
    if not j.change or not j.mine then return "", DIM end
    local pct = math.floor(math.abs(j.change) * 100 + 0.5)
    if pct == 0 then return "same as yours", GRAY end
    if j.change > 0 then return pct .. "% better", UP end
    return pct .. "% worse", DOWN
end

-- Money with coin icons (user, Dec 1 06:43: the card said "1100", raw
-- copper: Forever has no GetCoinTextureString). Same as AetherItemID's:
-- the game's function if there is one, else built here.
local function Coins(amount)
    amount = math.floor(tonumber(amount) or 0)
    local fns = { C_CurrencyInfo and C_CurrencyInfo.GetCoinTextureString, GetCoinTextureString, GetMoneyString }
    for i = 1, 3 do
        local f = fns[i]
        if f then
            local ok, s = pcall(f, amount)
            if ok and type(s) == "string" and s ~= "" then return s end
        end
    end
    local g, sv, c = math.floor(amount / 10000), math.floor(amount / 100) % 100, amount % 100
    local parts = {}
    if g > 0 then parts[#parts + 1] = g .. "|TInterface\\MoneyFrame\\UI-GoldIcon:0:0:2:0|t" end
    if sv > 0 then parts[#parts + 1] = sv .. "|TInterface\\MoneyFrame\\UI-SilverIcon:0:0:2:0|t" end
    if c > 0 or #parts == 0 then parts[#parts + 1] = c .. "|TInterface\\MoneyFrame\\UI-CopperIcon:0:0:2:0|t" end
    return table.concat(parts, " ")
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

local currentId, currentBlock, hideAt

local function Fill(id)
    pending = nil
    local Q = C_QuestLog or {}
    local title = Call(Q.GetTitleForQuestID, id) or (AetherLedger_Data and AetherLedger_Data[id] and AetherLedger_Data[id][1]) or "Quest"
    local idx = Call(Q.GetLogIndexForQuestID, id)
    local info = idx and Call(Q.GetInfo, idx)
    local level = info and info.level or (AetherLedger_Data and AetherLedger_Data[id] and AetherLedger_Data[id][3])
    local r = Rewards(id)
    local later = not r                   -- in a fight, never read before: shown once it ends
    r = r or { xp = 0, money = 0, items = {}, choices = {} }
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
    if later then Pair("Rewards", "after the fight") end
    if r.xp > 0 then Pair("Experience", (BreakUpLargeNumbers and BreakUpLargeNumbers(r.xp) or r.xp) .. " XP", BLUE) end
    if r.money > 0 then Pair("Money", Coins(r.money)) end
    local function Text(text, color, gap)
        nr = nr + 1; local row = Row(nr); HideRow(row)
        row.name:ClearAllPoints(); row.name:SetPoint("TOPLEFT", 14, y - (gap or 4)); row.name:SetPoint("RIGHT", card, "RIGHT", -14, 0)
        row.name:SetText(text); row.name:SetTextColor(color[1], color[2], color[3]); row.name:Show()
        y = y - 22 - (gap or 4) + 4
    end
    -- judge the choices: the best upgrade you can use, else the one that sells best
    for _, it in ipairs(r.choices) do it.j = Judge(it) end
    for _, it in ipairs(r.items) do it.j = Judge(it) end
    local best, sells
    if #r.choices > 1 then
        for _, it in ipairs(r.choices) do
            local j = it.j
            if j and j.usable and j.change and j.change > 0.005 and (not best or j.score > best.j.score) then best = it end
        end
        if not best then
            local all = true
            for _, it in ipairs(r.choices) do
                if it.j == nil then all = false end
                if it.j and (not sells or (it.j.sell or 0) > (sells.j.sell or 0)) then sells = it end
            end
            if not all or not sells or (sells.j.sell or 0) == 0 then sells = nil end
        end
    end
    local function Items(list)
        for _, it in ipairs(list) do
            nr = nr + 1; local row = Row(nr); HideRow(row)
            local j = it.j
            local dim = j and not j.usable
            row.icon:ClearAllPoints(); row.icon:SetPoint("TOPLEFT", 14, y - 2); row.icon:SetTexture(it.tex); row.icon:Show()
            if row.icon.SetDesaturated then row.icon:SetDesaturated(dim and true or false) end
            row.icon:SetAlpha(dim and 0.5 or 1)
            row.name:ClearAllPoints(); row.name:SetPoint("TOPLEFT", row.icon, "TOPRIGHT", 8, 1); row.name:SetPoint("RIGHT", card, "RIGHT", -14, 0)
            row.name:SetText(it.name .. ((it.count and it.count > 1) and (" x" .. it.count) or ""))
            local qr, qg, qb = QualityColor(it.quality)
            if dim then qr, qg, qb = qr * 0.5, qg * 0.5, qb * 0.5 end
            row.name:SetTextColor(qr, qg, qb); row.name:Show()
            -- second line: slot, type and stats, or why you can't use it
            local parts = {}
            if j then
                if j.slot then parts[#parts + 1] = j.slot end
                if j.kind and j.kind ~= j.slot then parts[#parts + 1] = j.kind end
                if j.statsText and j.statsText ~= "" then parts[#parts + 1] = j.statsText end
                if not j.usable and j.reason then parts = { "Can't use yet: " .. j.reason } end
            elseif j == nil then parts[1] = "stats not seen yet"
            end
            row.sub:ClearAllPoints(); row.sub:SetPoint("TOPLEFT", row.icon, "TOPRIGHT", 8, -15); row.sub:SetPoint("RIGHT", card, "RIGHT", -96, 0)
            row.sub:SetText(table.concat(parts, "  ·  ")); row.sub:SetTextColor(dim and DIM[1] or GRAY[1], dim and DIM[2] or GRAY[2], dim and DIM[3] or GRAY[3])
            row.sub:SetShown(#parts > 0)
            local vt, vc = Verdict(j)
            if it == sells then vt, vc = "sells best", BLUE end
            row.verdict:ClearAllPoints(); row.verdict:SetPoint("TOPRIGHT", card, "TOPLEFT", W - 14, y - 17)
            row.verdict:SetText(vt); row.verdict:SetTextColor(vc[1], vc[2], vc[3]); row.verdict:SetShown(vt ~= "")
            -- the hover button over the row, gold-edged for the best choice
            local b = row.button
            b:ClearAllPoints(); b:SetPoint("TOPLEFT", card, "TOPLEFT", 8, y + 3); b:SetPoint("RIGHT", card, "RIGHT", -8, 0)
            b:SetHeight(ROW - 2); b.link = it.link; b:Show()
            if b.SetBackdropBorderColor then b:SetBackdropBorderColor(GOLD[1], GOLD[2], GOLD[3], it == best and 1 or 0) end
            if it == best then
                row.tagText:SetText("BEST FOR YOU")
                local tw = (row.tagText.GetStringWidth and row.tagText:GetStringWidth()) or 64
                row.tag:ClearAllPoints(); row.tag:SetPoint("TOPRIGHT", card, "TOPLEFT", W - 12, y + 1); row.tag:SetSize(tw + 10, 13)
                row.tagText:ClearAllPoints(); row.tagText:SetPoint("CENTER", row.tag, "CENTER", 0, 0)
                row.tag:Show(); row.tagText:Show()
            end
            y = y - ROW
        end
    end
    if #r.choices > 0 then Text(#r.choices > 1 and "Choose one:" or "You'll get:", GOLD); Items(r.choices) end
    if #r.items > 0 then Text(#r.choices > 0 and "You'll also get:" or "You'll get:", GOLD); Items(r.items) end
    if r.xp == 0 and r.money == 0 and #r.items == 0 and #r.choices == 0 then Pair("Rewards", "none listed") end
    if sells then Text("Nothing here beats your gear: take the one that sells best.", BLUE, 6) end
    local chain = Chain(id)
    if chain then Text(chain, BLUE, 6) end
    for i = nl + 1, #card.lines do card.lines[i].left:Hide(); card.lines[i].right:Hide() end
    for i = nr + 1, #card.rows do HideRow(card.rows[i]) end
    card:SetHeight(-y + 10)
end

-- point at a reward: its tooltip; Shift compares with yours
OnRowEnter = function(b)
    if not (b.link and GameTooltip) then return end
    GameTooltip:SetOwner(b, "ANCHOR_LEFT")
    pcall(GameTooltip.SetHyperlink, GameTooltip, b.link)
    if IsShiftKeyDown and IsShiftKeyDown() and GameTooltip_ShowCompareItem then pcall(GameTooltip_ShowCompareItem, GameTooltip) end
    GameTooltip:Show()
end
-- Ctrl-click tries it on, Shift-click links it (the game's own handling)
OnRowClick = function(b)
    if b.link and HandleModifiedItemClick then pcall(HandleModifiedItemClick, b.link) end
end

local closedAt
local function Hide()
    if card and card:IsShown() then closedAt = GetTime and GetTime() or 0 end
    if card then card:Hide() end
    currentId, currentBlock, hideAt = nil, nil, nil
end
-- the mouse left the quest: is it crossing the gap onto the card (left of the
-- quest, level with the card)? Without the game's positions, assume so.
local function HeadingToCard(block)
    if not (card and GetCursorPosition and block.GetLeft and card.GetTop) then return true end
    local ok, yes = pcall(function()
        local x, y = GetCursorPosition()
        local sc = (card.GetEffectiveScale and card:GetEffectiveScale()) or 1
        x, y = x / sc, y / sc
        local left, top, bottom = block:GetLeft(), card:GetTop(), card:GetBottom()
        if not (left and top and bottom) then return true end
        return x <= left + 2 and y <= top + 4 and y >= bottom - 4
    end)
    return (not ok) or yes
end

-- open while the mouse is on the quest or the card, or Alt is held
local function KeepOpen()
    if IsAltKeyDown and IsAltKeyDown() then return true end
    if card.IsMouseOver and card:IsMouseOver() then return true end
    return currentBlock ~= nil and currentBlock.isHighlighted == true
end
local function Tick()
    if not (card and card:IsShown()) then return end
    if KeepOpen() then hideAt = nil; return end
    local now = GetTime and GetTime() or 0
    hideAt = hideAt or (now + GRACE)
    if now >= hideAt then Hide() end
end

local function ShowFor(block)
    local id = tonumber(block.id)
    local inLog = id and not (C_QuestLog and C_QuestLog.GetLogIndexForQuestID and not Call(C_QuestLog.GetLogIndexForQuestID, id))
    if not (On() and inLog) then Hide(); return end
    if not card then Build(); card:SetScript("OnUpdate", function() pcall(Tick) end) end
    currentId, currentBlock, hideAt = id, block, nil
    Fill(id)
    card:ClearAllPoints()
    -- right against the quest line, so the mouse crosses straight onto it
    card:SetPoint("TOPRIGHT", block, "TOPLEFT", -4, 4)
    card:Show()
end

-- the mouse came onto a quest: open after OPEN_DELAY if it's still there
local waitFor, waitToken = nil, 0
local function Hover(block)
    local now = GetTime and GetTime() or 0
    local recent = (card and card:IsShown()) or (closedAt and now - closedAt < RECENT)
    waitToken = waitToken + 1
    local token = waitToken
    waitFor = block
    local function Open()
        if token ~= waitToken or waitFor ~= block then return end
        waitFor = nil
        if block.isHighlighted then pcall(ShowFor, block) end
    end
    if C_Timer and C_Timer.After then C_Timer.After(recent and SWITCH_DELAY or OPEN_DELAY, Open) else Open() end
end

local hooked = setmetatable({}, { __mode = "k" })
local function Hook(block)
    if hooked[block] or not block.UpdateHighlight then return end
    hooked[block] = true
    hooksecurefunc(block, "UpdateHighlight", function(self)
        if self.isHighlighted then Hover(self)
        elseif self == waitFor then waitFor = nil          -- swiped past: never opens
        elseif self == currentBlock and card and card:IsShown() then
            -- off the quest: gone at once, unless you're crossing onto the card
            hideAt = (GetTime and GetTime() or 0) + (HeadingToCard(self) and HEAD_GRACE or 0)
        end
    end)
    if block.HookScript then block:HookScript("OnHide", function(self) if self == currentBlock then Hide() end end) end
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
ev:RegisterEvent("GET_ITEM_INFO_RECEIVED"); ev:RegisterEvent("MODIFIER_STATE_CHANGED")
ev:SetScript("OnEvent", function(_, event, name)
    if event == "GET_ITEM_INFO_RECEIVED" then
        -- an item the card was waiting for: fill its stats in
        if pending and card and card:IsShown() and currentId then pcall(Fill, currentId) end
    elseif event == "MODIFIER_STATE_CHANGED" then
        -- Shift pressed or let go over a reward: show or drop the comparison
        local owner = GameTooltip and GameTooltip.GetOwner and GameTooltip:GetOwner()
        if owner and owner.link and card and owner:GetParent() == card then pcall(OnRowEnter, owner) end
    elseif event == "PLAYER_LOGIN" or name == "Blizzard_ObjectiveTracker" then pcall(Install) end
end)

AetherLedger_Rewards = { ShowFor = ShowFor, Hide = Hide, Install = Install,
    Get = function(id) local ok, r = pcall(Rewards, id); return ok and r or nil end,     -- xp, items, choices (cleanup window)
    Toggle = function(on)
        AetherLedgerDB = AetherLedgerDB or {}
        if on == nil then on = not On() end
        if on then AetherLedgerDB.rewardCard = nil else AetherLedgerDB.rewardCard = false end
        if not on then Hide() end
        return on
    end, On = On }
