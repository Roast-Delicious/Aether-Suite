-- ==========================================
-- AetherLedger: soloable dungeons (Ledger 1.26.0, user Dec 13 07:26: "would
-- be cool if there was a notification that based on my level a dungeon has
-- become soloable"; design B + C picked 07:27, mock/solo_dungeons.py).
--  * A dungeon counts as soloable once you're its top level + a margin
--    (Hub > Quests & Mobs, 5-25, 15 by default). Levels: AetherLedger_Plan's
--    AetherLedger_DungeonLevels (DonData, checked against the Group Finder).
--  * When you level up into one, a notice opens left of the quest tracker,
--    once per dungeon and character: the dungeon, its levels, your quests
--    there, Track Quests (keeps them on the tracker) and Show on Map (a
--    waypoint at the entrance). Several at once: the one with most of your
--    quests, the rest named under it.
--  * Close it with x; Hub > Show Again (or /ledger solo show) brings it back.
--  * The tracker side (quests back on the tracker with a "solo" tag, out of
--    the Dungeon counter) is in AetherLedger_Tracker / _TrackerLook.
-- AetherLedgerDB.soloDungeons (nil = on), .soloMargin, .soloSeen[character]
-- = { [dungeon] = true }, .soloLast[character] = the last dungeon shown.
-- ==========================================

local GOLD = { 1, 0.69, 0 }
local BLUE = { 0.3, 0.65, 1 }
local TXT  = { 0.9, 0.93, 0.96 }
local GRAY = { 0.6, 0.64, 0.71 }
local W = 300
local PREFIX = "|cff4da6ffAetherLedger:|r "

local function T() return AetherLedger_Tracker end
local function DB()
    AetherLedgerDB = AetherLedgerDB or {}
    return AetherLedgerDB
end
local function CharKey()
    local name = UnitName and UnitName("player") or "?"
    local realm = GetRealmName and GetRealmName() or "?"
    return tostring(name) .. "-" .. tostring(realm)
end

local function Font(fs, weight, size)
    local dir = AETHER_FONT_DIR or "Interface\\AddOns\\AetherHub\\Media\\Fonts\\FiraSans-"
    if not pcall(fs.SetFont, fs, dir .. weight .. ".ttf", size, "") then fs:SetFontObject("GameFontNormal") end
end
local function FS(parent, weight, size, color)
    local fs = parent:CreateFontString(nil, "OVERLAY", "GameFontNormal")
    Font(fs, weight, size)
    fs:SetJustifyH("LEFT")
    if color then fs:SetTextColor(color[1], color[2], color[3]) end
    return fs
end
local function Button(parent, text, edge, color)
    local b = CreateFrame("Button", nil, parent, "BackdropTemplate")
    b:SetSize(128, 24)
    if b.SetBackdrop then
        b:SetBackdrop({ bgFile = "Interface\\Buttons\\WHITE8x8", edgeFile = "Interface\\Buttons\\WHITE8x8", edgeSize = 1 })
        b:SetBackdropColor(0.086, 0.133, 0.22, 1)
        b:SetBackdropBorderColor(edge[1], edge[2], edge[3], 1)
    end
    b.text = FS(b, "SemiBold", 12, color)
    b.text:SetPoint("CENTER", 0, 0)
    b.text:SetText(text)
    b:SetScript("OnEnter", function(self) if self.SetBackdropColor then self:SetBackdropColor(0.13, 0.2, 0.32, 1) end end)
    b:SetScript("OnLeave", function(self) if self.SetBackdropColor then self:SetBackdropColor(0.086, 0.133, 0.22, 1) end end)
    return b
end

local card
local function Build()
    card = CreateFrame("Frame", "AetherLedgerSoloCard", UIParent, "BackdropTemplate")
    card:SetFrameStrata("MEDIUM")
    card:SetWidth(W)
    card:EnableMouse(true)
    if card.SetBackdrop then
        card:SetBackdrop({ bgFile = "Interface\\Buttons\\WHITE8x8", edgeFile = "Interface\\Buttons\\WHITE8x8", edgeSize = 1 })
        card:SetBackdropColor(0.063, 0.094, 0.157, 0.94)
        card:SetBackdropBorderColor(BLUE[1], BLUE[2], BLUE[3], 1)
    end
    -- one flat sword (crossed swords read as a second close button, mockup)
    if card.CreateLine then
        local function L(x1, y1, x2, y2)
            local l = card:CreateLine(nil, "OVERLAY")
            if not l then return end
            l:SetColorTexture(BLUE[1], BLUE[2], BLUE[3], 1)
            l:SetThickness(2)
            l:SetStartPoint("TOPLEFT", x1, y1); l:SetEndPoint("TOPLEFT", x2, y2)
        end
        L(15, -25, 28, -12)       -- blade
        L(13, -21, 19, -27)       -- guard
        L(15, -25, 12, -28)       -- grip
    end
    card.kicker = FS(card, "SemiBold", 13, BLUE)
    card.kicker:SetPoint("TOPLEFT", 34, -12)
    card.kicker:SetText("Soloable now")
    card.close = CreateFrame("Button", nil, card)
    card.close:SetSize(18, 18)
    card.close:SetPoint("TOPRIGHT", -8, -8)
    card.close:SetScript("OnClick", function() card:Hide() end)
    card.close:SetScript("OnEnter", function(self)
        GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
        GameTooltip:AddLine("Close", 1, 1, 1)
        GameTooltip:AddLine("Hub > Quests & Mobs > Show Again brings it back.", GRAY[1], GRAY[2], GRAY[3], true)
        GameTooltip:Show()
    end)
    card.close:SetScript("OnLeave", function(self) GameTooltip:Hide() end)
    -- the one Aether close button look (Dec 15); after the scripts, which it hooks
    if AetherHub_B3Button then AetherHub_B3Button(card.close, "x", 16) end
    card.name = FS(card, "SemiBold", 17, TXT)
    card.name:SetPoint("TOPLEFT", 12, -34)
    card.name:SetWidth(W - 24)                       -- (as the body: a long dungeon name wraps, not cut)
    card.name:SetWordWrap(true)
    card.levels = FS(card, "Regular", 12, GRAY)
    card.levels:SetPoint("TOPLEFT", card.name, "BOTTOMLEFT", 0, -4)
    card.body = FS(card, "Regular", 12, TXT)
    card.body:SetPoint("TOPLEFT", card.levels, "BOTTOMLEFT", 0, -10)
    -- a width of its own and wrapping on: the card is sized before it has a
    -- place on screen, when a width taken from anchors isn't known yet, so a
    -- long line was measured as one and cut short with "..." (Dec 22 17:18)
    card.body:SetWidth(W - 24)
    card.body:SetWordWrap(true)
    if card.body.SetNonSpaceWrap then card.body:SetNonSpaceWrap(true) end
    if card.body.SetMaxLines then card.body:SetMaxLines(0) end
    card.body:SetSpacing(3)
    card.track = Button(card, "Track Quests", GOLD, GOLD)
    card.map = Button(card, "Show on Map", { 0.29, 0.34, 0.44 }, { 0.79, 0.82, 0.88 })
    card.track:SetScript("OnClick", function()
        local ids = {}
        for _, q in ipairs(T().SoloQuests(card.dungeon)) do ids[#ids + 1] = q.id end
        if #ids > 0 and T().Keep then
            T().Keep(ids)
            print(PREFIX .. #ids .. (#ids == 1 and " quest" or " quests") .. " from " .. card.dungeon .. " kept on your tracker.")
        end
        card:Hide()
    end)
    card.map:SetScript("OnClick", function()
        local e = AetherLedger_DungeonEntrances and AetherLedger_DungeonEntrances[card.dungeon]
        if not e then return end
        local map, x, y = e[1], e[2] / 100, e[3] / 100
        if C_Map and C_Map.SetUserWaypoint and UiMapPoint and UiMapPoint.CreateFromCoordinates then
            pcall(C_Map.SetUserWaypoint, UiMapPoint.CreateFromCoordinates(map, x, y))
            if C_SuperTrack and C_SuperTrack.SetSuperTrackedUserWaypoint then pcall(C_SuperTrack.SetSuperTrackedUserWaypoint, true) end
        end
        if OpenWorldMap then pcall(OpenWorldMap, map)
        elseif WorldMapFrame then pcall(WorldMapFrame.Show, WorldMapFrame); pcall(WorldMapFrame.SetMapID, WorldMapFrame, map) end
        print(PREFIX .. card.dungeon .. "'s entrance is marked on your map.")
    end)
    card.track:SetScript("OnEnter", function(self)
        self:SetBackdropColor(0.13, 0.2, 0.32, 1)
        GameTooltip:SetOwner(self, "ANCHOR_BOTTOM")
        GameTooltip:AddLine("Keeps these quests on the quest tracker, wherever you are.", 1, 1, 1, true)
        GameTooltip:Show()
    end)
    card.track:SetScript("OnLeave", function(self) self:SetBackdropColor(0.086, 0.133, 0.22, 1); GameTooltip:Hide() end)
    card:Hide()
end

local function Place()
    card:ClearAllPoints()
    local tr = ObjectiveTrackerFrame or QuestWatchFrame or WatchFrame
    if tr and tr.IsShown and tr:IsShown() then
        card:SetPoint("TOPRIGHT", tr, "TOPLEFT", -14, 0)
    else
        card:SetPoint("RIGHT", UIParent, "RIGHT", -360, 120)
    end
end

-- The notice for one dungeon; also = other dungeons that turned soloable at the same time.
local function Show(name, also)
    local tr = T()
    if not (tr and tr.DungeonLevels and name) then return false end
    local n, low, top = tr.DungeonLevels(name)
    if not n then return false end
    if not card then Build() end
    card.dungeon = n
    card.name:SetText(n)
    card.levels:SetText(string.format("Levels %d-%d  ·  you're %d", low, top, UnitLevel and UnitLevel("player") or 0))
    local quests = tr.SoloQuests(n)
    local lines = {}
    if #quests > 0 then
        lines[1] = (#quests == 1 and "1 of your quests is there:" or (#quests .. " of your quests are there:"))
        for _, q in ipairs(quests) do
            local title = tostring(q.title):gsub("|c%x%x%x%x%x%x%x%x", ""):gsub("|r", "")
            lines[#lines + 1] = "|cff9aa3b5  ·  " .. title .. "|r"
        end
    else
        lines[1] = "|cff9aa3b5No quests from there in your log.|r"
    end
    if also and #also > 0 then
        lines[#lines + 1] = "|cff9aa3b5Also soloable now: " .. table.concat(also, ", ") .. " (Hub > Quests & Mobs)|r"
    end
    card.body:SetText(table.concat(lines, "\n"))
    local y = 34 + (card.name:GetStringHeight() or 21) + 4 + 18 + 10 + (card.body:GetStringHeight() or 40) + 12
    local hasMap = AetherLedger_DungeonEntrances and AetherLedger_DungeonEntrances[n] and true or false
    card.track:ClearAllPoints(); card.map:ClearAllPoints()
    card.track:SetShown(#quests > 0); card.map:SetShown(hasMap)
    local x = 12
    for _, b in ipairs({ card.track, card.map }) do
        if b:IsShown() then b:SetPoint("TOPLEFT", card, "TOPLEFT", x, -y); x = x + 138 end
    end
    if x > 12 then y = y + 24 + 12 end
    card:SetHeight(y)
    Place()
    card:Show()
    local db = DB(); db.soloLast = db.soloLast or {}; db.soloLast[CharKey()] = n
    return true
end

-- What's soloable at this level that this character hasn't been told about.
-- The first time (a new character, or this version's first run) nothing is
-- announced: you'd get every low dungeon at once. announce = false just notes.
local function Check(level, announce)
    local tr = T()
    if not (tr and tr.SoloOn and tr.SoloOn() and tr.SoloableDungeons) then return end
    local db = DB(); db.soloSeen = db.soloSeen or {}
    local key = CharKey()
    local first = db.soloSeen[key] == nil
    local seen = db.soloSeen[key] or {}
    db.soloSeen[key] = seen
    local fresh = {}
    for _, d in ipairs(tr.SoloableDungeons(level)) do
        if not seen[d.name] then seen[d.name] = true; fresh[#fresh + 1] = d end
    end
    if first or not announce or #fresh == 0 then return end
    table.sort(fresh, function(a, b)
        local qa, qb = #tr.SoloQuests(a.name), #tr.SoloQuests(b.name)
        if qa ~= qb then return qa > qb end
        return a.top > b.top
    end)
    local also = {}
    for i = 2, #fresh do also[#also + 1] = fresh[i].name end
    Show(fresh[1].name, also)
end

-- Every dungeon you can solo now, as one line (Hub, /ledger solo).
local function ListText()
    local tr = T()
    if not (tr and tr.SoloableDungeons) then return "" end
    local list = tr.SoloableDungeons()
    if #list == 0 then return "None yet at your level." end
    local parts = {}
    for _, d in ipairs(list) do parts[#parts + 1] = string.format("%s %d-%d", d.name, d.low, d.top) end
    return table.concat(parts, "  ·  ")
end

-- Show Again: the last notice, or else the highest dungeon you can solo.
local function ShowAgain()
    local db = DB()
    local last = db.soloLast and db.soloLast[CharKey()]
    if last and Show(last) then return true end
    local list = T() and T().SoloableDungeons and T().SoloableDungeons() or {}
    if #list > 0 then return Show(list[#list].name) end
    return false
end

AetherLedger_Solo = { Show = Show, Check = Check, ListText = ListText, ShowAgain = ShowAgain,
                      Card = function() return card end }

local events = CreateFrame("Frame")
events:RegisterEvent("PLAYER_LOGIN")
events:RegisterEvent("PLAYER_LEVEL_UP")
events:SetScript("OnEvent", function(_, event, level)
    if event == "PLAYER_LOGIN" then
        C_Timer.After(8, function() pcall(Check, nil, false) end)
    else
        -- after the tracker has sorted the new level's quests (it waits 1 s)
        local lv = tonumber(level)
        C_Timer.After(2.5, function() pcall(Check, lv, true) end)
    end
end)
