-- ==========================================
-- AetherLedger - quest log export for WoW Forever
-- Records each character's current quest log (with objectives and progress)
-- and the IDs of the quests they've completed into
-- WTF\Account\<ACCOUNT>\SavedVariables\AetherLedger.lua.
-- WoW writes that file when you log out or type /reload.
-- Read-only: it never accepts, abandons or changes quests.
--
-- Zone suggestions: using quest data from QuestieDB (AetherLedger_Data.lua),
-- it works out which quests you could pick up right now (your level, race,
-- class and faction, prerequisites done, not already done or in your log),
-- scores each zone by how many of them suit your level (chains that keep
-- going past your level count extra), and suggests moving when another zone
-- is clearly better than the one you're in. It rechecks only when something
-- changes: you level up, accept or turn in a quest, or change zones.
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

local PREFIX = "|cff4da6ffAetherLedger:|r "

local function CharKey()
    local name = UnitName("player") or "Unknown"
    local realm = (GetRealmName and GetRealmName()) or ""
    if realm ~= "" then
        return name .. "-" .. realm
    end
    return name
end

local function TitleForID(id)
    if C_QuestLog and C_QuestLog.GetTitleForQuestID then
        local ok, title = pcall(C_QuestLog.GetTitleForQuestID, id)
        if ok then return title end
    end
    return nil
end

-- ==========================================
-- COMPLETED QUESTS
-- ==========================================

local function CollectCompleted()
    local ids = {}
    if C_QuestLog and C_QuestLog.GetAllCompletedQuestIDs then
        local ok, list = pcall(C_QuestLog.GetAllCompletedQuestIDs)
        if ok and type(list) == "table" then
            for _, id in ipairs(list) do ids[#ids + 1] = id end
        end
    end
    if #ids == 0 and GetQuestsCompleted then
        local ok, t = pcall(GetQuestsCompleted)
        if ok and type(t) == "table" then
            for id in pairs(t) do ids[#ids + 1] = id end
        end
    end
    table.sort(ids)

    local out = {}
    for _, id in ipairs(ids) do
        out[#out + 1] = { id = id, title = TitleForID(id) }
    end
    return out
end

-- ==========================================
-- QUEST LOG
-- ==========================================

-- In combat Ledger leaves the quest log alone: opening or closing a header,
-- or selecting a quest, makes the game refresh its open Map & Quest Log from
-- our code, and that is blocked in combat ("Blocked action x138 ...
-- AetherLedger: Button:SetPassThroughButtons()", Roast in Hillsbrad, in
-- combat, Dec 14 03:56). Reads wait for the fight to end or use the last ones.
local function Fighting() return InCombatLockdown and InCombatLockdown() and true or false end
AetherLedger_Fighting = Fighting
-- Collapsed zone headers hide their quests from addons, so open them all.
local function ExpandAllHeaders()
    if Fighting() then return end
    if ExpandQuestHeader then
        pcall(ExpandQuestHeader, 0)
    end
end

local function GetObjectives(logIndex, questID)
    local objs = {}
    if questID and C_QuestLog and C_QuestLog.GetQuestObjectives then
        local ok, list = pcall(C_QuestLog.GetQuestObjectives, questID)
        if ok and type(list) == "table" and #list > 0 then
            for _, o in ipairs(list) do
                objs[#objs + 1] = { text = o.text, done = o.finished and true or false }
            end
            return objs
        end
    end
    if GetNumQuestLeaderBoards and GetQuestLogLeaderBoard then
        local ok, n = pcall(GetNumQuestLeaderBoards, logIndex)
        if ok and n then
            for j = 1, n do
                local ok2, text, _, finished = pcall(GetQuestLogLeaderBoard, j, logIndex)
                if ok2 and text then
                    objs[#objs + 1] = { text = text, done = finished and true or false }
                end
            end
        end
    end
    return objs
end

local function CollectQuestLog(keepHeaders)
    if not keepHeaders then ExpandAllHeaders() end
    local quests = {}
    local currentHeader = nil

    local n = 0
    if C_QuestLog and C_QuestLog.GetNumQuestLogEntries then
        n = C_QuestLog.GetNumQuestLogEntries() or 0
    elseif GetNumQuestLogEntries then
        n = GetNumQuestLogEntries() or 0
    end

    for i = 1, n do
        local title, level, isHeader, isComplete, questID, suggestedGroup

        if C_QuestLog and C_QuestLog.GetInfo then
            local info = C_QuestLog.GetInfo(i)
            if info then
                title = info.title
                level = info.level
                isHeader = info.isHeader
                questID = info.questID
                suggestedGroup = info.suggestedGroup
                if questID and C_QuestLog.IsComplete then
                    isComplete = C_QuestLog.IsComplete(questID)
                end
            end
        elseif GetQuestLogTitle then
            local t, lvl, grp, hdr, _, complete, _, id = GetQuestLogTitle(i)
            title, level, suggestedGroup, isHeader, isComplete, questID = t, lvl, grp, hdr, complete, id
        end

        if title then
            if isHeader then
                currentHeader = title
            else
                quests[#quests + 1] = {
                    title = title,
                    id = questID,
                    level = level,
                    zone = currentHeader,
                    group = (suggestedGroup and suggestedGroup > 0) and suggestedGroup or nil,
                    -- true = ready to turn in, "failed" = failed
                    complete = (isComplete == 1 or isComplete == true) and true
                        or (isComplete == -1 and "failed") or false,
                    objectives = GetObjectives(i, questID),
                    index = i,
                }
            end
        end
    end
    return quests
end


-- ==========================================
-- SNAPSHOT
-- ==========================================

-- atLogout: while you log out the game has already let go of your quest data
-- (the user's file, Nov 30 20:17: no finished quests, every quest level 0,
-- no objectives; the same character's /ledger at 03:45 had 200 finished and
-- real levels). Then keep the last good recording instead of overwriting it.
local function Snapshot(atLogout)
    AetherLedgerDB = AetherLedgerDB or {}
    AetherLedgerDB.characters = AetherLedgerDB.characters or {}
    local _, class = UnitClass("player")
    local _, race = UnitRace("player")
    local entry = {
        exported = date("%Y-%m-%d %H:%M"),
        level = UnitLevel("player"),
        class = class,
        race = race,
        faction = UnitFactionGroup("player"),
        zone = GetRealZoneText and GetRealZoneText() or nil,
        questLog = CollectQuestLog(),
        completed = CollectCompleted(),
    }
    local old = AetherLedgerDB.characters[CharKey()]
    if atLogout and old then
        local levels = false
        for _, q in ipairs(entry.questLog) do if (q.level or 0) > 0 then levels = true; break end end
        if (#entry.completed == 0 and #(old.completed or {}) > 0) or (#entry.questLog > 0 and not levels) then
            return old
        end
    end
    AetherLedgerDB.characters[CharKey()] = entry
    return entry
end

-- One line about this character's last recording (used by AetherHub too).
local function Status()
    local entry = AetherLedgerDB and AetherLedgerDB.characters and AetherLedgerDB.characters[CharKey()]
    if not entry then return "Nothing recorded yet for this character." end
    local s = string.format("Last recorded %s: %d quests in your log, %d completed.",
        entry.exported or "?", #(entry.questLog or {}), #(entry.completed or {}))
    -- the game's list of finished quests can come back empty (Dec 1); say so
    if #(entry.completed or {}) == 0 then s = s .. " (The game's list of finished quests was empty: Ledger asks about each quest instead.)" end
    return s
end

-- ==========================================
-- ZONE SUGGESTIONS
-- ==========================================

local DATA = AetherLedger_Data or {}

-- Field positions in AetherLedger_Data entries.
local NAME, REQ, LEVEL, MAP, X, Y, GIVER, SIDE, RACES, CLASSES, TOP, LEN, PRE_ANY, PRE_ALL, NOT_WITH =
    1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15
local KIND, SKILL, SKILL_MIN = 16, 17, 18      -- "c" class quest / "p" profession quest
local SPECIAL_LOW = 10                         -- class/profession quests up to 10 levels below you still count
local SPECIAL_HIGH = 10                        -- ...and up to 10 above, once they're open to you (Dec 28: was 5, so
                                               -- Whirlwind Weapon, open at 30, was only listed at 35)
-- Artisan fishing, cooking and first aid come from a quest (level 45, open
-- from 35). The reminder at 220 named no quest and its button opened the
-- leveling route; the Hub said "None open" (user Dec 23 05:53).
local RANK_QUESTS = { [6607] = true, [6610] = true, [6622] = true, [6624] = true }
local rankSoon = {}                            -- quest -> "opens at Fishing 225 (you're at 221)"

-- Quest givers who walk a route (AetherLedger_Routes, from QuestieDB): their
-- one spot in DATA is only somewhere on the way, so say they're on the move.
-- (Below the field names: above them GIVER was still nil, Nov 25 error.)
local function Moving(id) return AetherLedger_Routes and id and AetherLedger_Routes[id] ~= nil end
local function GiverText(id)
    local d = DATA[id]
    return tostring(d and d[GIVER] or "?") .. (Moving(id) and " (on the move)" or "")
end
AetherLedger_Moving = Moving


local BAND_LOW, BAND_HIGH = 2, 3      -- quests from your level -2 to +3 count
local MIN_SCORE = 4                   -- a zone needs at least this much to be suggested

local completed      -- set of completed quest IDs
local lastReport     -- result of the last check, for /ledger zones and AetherHub
local lastRoute      -- the quest route (AetherLedger_Planner), worked out with each check
local replanAsked = false   -- Plan Again: build the stop list from scratch on the next check
local routeError
local RankUpText     -- below

local function Settings()
    AetherLedgerDB = AetherLedgerDB or {}
    if AetherLedgerDB.suggest == nil then AetherLedgerDB.suggest = true end
    AetherLedgerDB.shown = AetherLedgerDB.shown or {}
    return AetherLedgerDB
end

-- Is bit number id (1 = first) set in mask? 0 or nil means "anyone".
-- (Masks go past 32 bits, so plain arithmetic instead of bit.band.)
local function HasBit(mask, id)
    if not mask or mask == 0 or not id then return true end
    return math.floor(mask / 2 ^ (id - 1)) % 2 == 1
end

local function LoadCompleted()
    completed = {}
    for _, q in ipairs(CollectCompleted()) do completed[q.id] = true end
end

local function MapName(map)
    local info = C_Map and C_Map.GetMapInfo and C_Map.GetMapInfo(map)
    return info and info.name or ("map " .. tostring(map))
end

-- Class and profession quests, for the Hub's "Class & profession quests"
-- band and the popup (Nov 29: they could only be seen once).
local SKILL_NAMES = { [129] = "First Aid", [164] = "Blacksmithing", [165] = "Leatherworking", [171] = "Alchemy",
    [182] = "Herbalism", [185] = "Cooking", [186] = "Mining", [197] = "Tailoring", [202] = "Engineering",
    [333] = "Enchanting", [356] = "Fishing", [393] = "Skinning", [755] = "Jewelcrafting" }
local function SpecialInfo(id)
    local d = DATA[id]
    if not d then return nil end
    local what
    if d[KIND] == "p" then
        what = SKILL_NAMES[d[SKILL]] or "Profession"
    else
        what = (UnitClass and UnitClass("player")) or "Class"
    end
    local zone = MapName(d[MAP])
    local place = AetherLedger_Travel and AetherLedger_Travel.PlaceName and AetherLedger_Travel.PlaceName(d[MAP], d[X] / 100, d[Y] / 100, zone)
    if place and place ~= zone then place = place .. ", " .. zone else place = zone end
    if AetherLedger_DungeonQuests and AetherLedger_DungeonQuests[id] then place = place .. "; done in a dungeon" end
    return { id = id, level = d[LEVEL], name = d[NAME], kind = d[KIND], what = what, giver = GiverText(id), place = place,
             soon = rankSoon[id],
             dungeon = (AetherLedger_DungeonQuests and AetherLedger_DungeonQuests[id]) or nil }
end

-- The zone you're in (towns, caves and buildings roll up to their zone).
local function CurrentZone()
    if not (C_Map and C_Map.GetBestMapForUnit) then return nil end
    local map = C_Map.GetBestMapForUnit("player")
    for _ = 1, 5 do
        local info = map and C_Map.GetMapInfo(map)
        if not info or not info.mapType or info.mapType <= 3 or not info.parentMapID or info.parentMapID == 0 then break end
        map = info.parentMapID
    end
    return map
end

local zoneByName   -- zone name -> map, for quest log headers
local function ZoneByName(name)
    if not zoneByName then
        zoneByName = {}
        for _, d in pairs(DATA) do
            if not zoneByName[d[MAP]] then zoneByName[MapName(d[MAP])] = d[MAP] end
        end
    end
    return name and zoneByName[name]
end

-- ==========================================
-- JOURNAL BY ZONE (user, Dec 4: counts on the continent map)
-- ==========================================
-- Your journal's quests grouped by its zone headers: { map, name, ready =
-- { titles }, open = { titles } }. Collapsed zones hide their quests from
-- addons, so they're opened for a moment and closed again right away (your
-- journal looks the same). Dungeon headers count on the zone with the
-- dungeon's entrance.
local DUNGEON_ZONE = {
    ["Ragefire Chasm"] = "Orgrimmar", ["Wailing Caverns"] = "The Barrens", ["The Deadmines"] = "Westfall",
    ["Deadmines"] = "Westfall", ["Shadowfang Keep"] = "Silverpine Forest", ["Blackfathom Deeps"] = "Ashenvale",
    ["The Stockade"] = "Stormwind City", ["Stormwind Stockade"] = "Stormwind City", ["Gnomeregan"] = "Dun Morogh",
    ["Razorfen Kraul"] = "The Barrens", ["Scarlet Monastery"] = "Tirisfal Glades", ["Razorfen Downs"] = "The Barrens",
    ["Uldaman"] = "Badlands", ["Zul'Farrak"] = "Tanaris", ["Maraudon"] = "Desolace",
    ["The Temple of Atal'Hakkar"] = "Swamp of Sorrows", ["Sunken Temple"] = "Swamp of Sorrows",
    ["Blackrock Depths"] = "Searing Gorge", ["Blackrock Spire"] = "Burning Steppes", ["Dire Maul"] = "Feralas",
    ["Scholomance"] = "Western Plaguelands", ["Stratholme"] = "Eastern Plaguelands",
    ["Onyxia's Lair"] = "Dustwallow Marsh", ["Molten Core"] = "Burning Steppes", ["Zul'Gurub"] = "Stranglethorn Vale",
    -- Forever's own (Dec 14: Songblade Search, filed under Excavation Site: Wetlands, sat on the
    -- tracker). The zone is the one its entrance is in (AetherLedger_DungeonEntrances); where we
    -- don't know it yet, the dungeon's own name, which places the quest as before.
    ["Excavation Site: Wetlands"] = "Wetlands", ["City of Dalaran"] = "Alterac Mountains",
    ["Hall of Thanes"] = "Ironforge", ["Ruins of Lordaeron"] = "Tirisfal Glades",
    ["The Drowned City"] = "The Drowned City", ["Alcaz Prison"] = "Alcaz Prison",
    ["Blackmaw Hold"] = "Blackmaw Hold", ["Krol'dok Stronghold"] = "Krol'dok Stronghold",
    ["The Shaper's Terrace"] = "The Shaper's Terrace",
}
AetherLedger_DungeonZone = DUNGEON_ZONE

local function LogEntry(i)
    if C_QuestLog and C_QuestLog.GetInfo then
        local info = C_QuestLog.GetInfo(i)
        if info then return info.title, info.isHeader, info.isCollapsed end
    elseif GetQuestLogTitle then
        local t, _, _, hdr, collapsed = GetQuestLogTitle(i)
        return t, hdr, collapsed
    end
end
local function LogCount()
    if C_QuestLog and C_QuestLog.GetNumQuestLogEntries then return C_QuestLog.GetNumQuestLogEntries() or 0 end
    return GetNumQuestLogEntries and (GetNumQuestLogEntries()) or 0
end

-- The game's tag on a quest in your journal: "dungeon", "elite" or nil.
local function QuestTag(id)
    local fn = (C_QuestLog and C_QuestLog.GetQuestTagInfo) or GetQuestTagInfo
    if not fn then return nil end
    local ok, a, b = pcall(fn, id)
    if not ok or not a then return nil end
    local tagID, name = a, b
    if type(a) == "table" then tagID, name = a.tagID, a.tagName end
    if tagID == 81 or name == "Dungeon" then return "dungeon" end
    if type(a) == "table" and a.isElite == true then return "elite" end   -- the modern tag table (Dec 14)
    if tagID == 1 or name == "Elite" or name == "Group" then return "elite" end
    return nil
end
local AvailableByZone      -- below Available

local lastJournal                -- the last full count: shown again during a fight
local function JournalZones()
    local fighting = Fighting()
    if fighting and lastJournal then return lastJournal end
    local closed = {}
    for i = 1, LogCount() do
        local title, isHeader, isCollapsed = LogEntry(i)
        if isHeader and isCollapsed and title then closed[title] = true end
    end
    local any = next(closed) ~= nil and not fighting   -- in a fight: only the zones already open
    if any then ExpandAllHeaders() end
    local ok, quests = pcall(CollectQuestLog, true)
    if any and CollapseQuestHeader then       -- close them again, from the bottom up (indexes stay put)
        for i = LogCount(), 1, -1 do
            local title, isHeader = LogEntry(i)
            if isHeader and title and closed[title] then pcall(CollapseQuestHeader, i) end
        end
    end
    local byMap, list = {}, {}
    for _, q in ipairs(ok and quests or {}) do
        if q.zone and q.complete ~= "failed" then
            local map = ZoneByName(DUNGEON_ZONE[q.zone] or q.zone)
            if map then
                local z = byMap[map]
                if not z then
                    z = { map = map, name = q.zone, ready = {}, open = {}, avail = {} }
                    byMap[map] = z; list[#list + 1] = z
                elseif z.name ~= q.zone and not z.name:find(q.zone, 1, true) then
                    z.name = z.name .. ", " .. q.zone          -- a zone and its dungeon on one badge
                end
                -- Dec 4: level (ours when Forever says 0), Elite and Dungeon for the map's tooltip
                local d = q.id and DATA[q.id]
                local lvl = (type(q.level) == "number" and q.level > 0) and q.level or (d and d[LEVEL]) or nil
                local elite, dungeon = q.group ~= nil, DUNGEON_ZONE[q.zone] and q.zone or nil
                local tag = q.id and QuestTag(q.id)
                if tag == "dungeon" then dungeon = dungeon or q.zone elseif tag == "elite" then elite = true end
                if dungeon then elite = false end
                local line = { level = lvl, title = q.title, elite = elite or nil, dungeon = dungeon, id = q.id }
                if q.complete == true then z.ready[#z.ready + 1] = line else z.open[#z.open + 1] = line end
            end
        end
    end
    -- quests you could pick up in each zone, within 2 levels of yours (white number)
    local okA, avail = pcall(AvailableByZone)
    for map, items in pairs(okA and avail or {}) do
        local z = byMap[map]
        if not z then
            z = { map = map, name = MapName(map), ready = {}, open = {}, avail = {} }
            byMap[map] = z; list[#list + 1] = z
        end
        z.avail = items
    end
    if not fighting then lastJournal = list end
    return list
end

-- Quests in your log right now: id -> zone map (if known).
local function LogQuests()
    local log = {}
    pcall(function()
        for _, q in ipairs(CollectQuestLog(true)) do   -- leave your collapsed zones alone
            if q.id then
                local d = DATA[q.id]
                -- Forever reports level 0 for quests in the log (user's saved data, Dec 1):
                -- read as-is, every quest you carry was worth almost no XP to the planner,
                -- so hubs where you'd hand them in scored next to nothing. Use our data's level.
                local lvl = (type(q.level) == "number" and q.level > 0) and q.level or (d and d[LEVEL]) or nil
                -- a dungeon quest (Dec 8): filed under a dungeon, tagged Dungeon by
                -- the game, or its objectives are inside one (our data)
                -- Class quests never count as dungeon quests here (user, Dec 8
                -- 18:45: "I want them in the journal"): they stay stops.
                local dungeon = not (d and d[KIND] == "c") and ((q.zone and DUNGEON_ZONE[q.zone] ~= nil)
                    or QuestTag(q.id) == "dungeon" or (AetherLedger_DungeonQuests and AetherLedger_DungeonQuests[q.id])) or nil
                log[q.id] = { map = (d and d[MAP]) or ZoneByName(q.zone), level = lvl, done = q.complete == true,
                                 title = q.title, group = q.group, index = q.index, dungeon = dungeon and true or nil }
            end
        end
    end)
    return log
end

-- The quest data's race bits: Skyborne are bit 33 (Alliance) and 34 (Horde),
-- but the game's race number for them is far higher (Soup, "High Order
-- Skyborne", is race 95: user, Nov 30 13:15). Read as-is, no Alliance quest
-- was ever open to Soup, so the route only found neutral goblin quests.
local function DataRace(raceID, faction)
    if type(raceID) == "number" and raceID > 34 then
        if faction == "Alliance" then return 33 elseif faction == "Horde" then return 34 end
    end
    return raceID
end

local function Me()
    local _, _, raceID = UnitRace("player")
    local _, _, classID = UnitClass("player")
    local faction = UnitFactionGroup("player")
    return DataRace(raceID, faction), classID, faction == "Horde" and "H" or (faction == "Alliance" and "A" or nil)
end

-- extra: quests the route planner pretends you've done (later stops).
-- Have you finished this quest? The game's full list first; when that's empty
-- (both characters' saved data showed no finished quests at all, user's
-- files Dec 1 03:44, so the planner offered quests long done), ask the game
-- about this one quest. A yes is kept; a no is asked again next time.
local flagged = {}
local IsFlagged = C_QuestLog and C_QuestLog.IsQuestFlaggedCompleted or IsQuestFlaggedCompleted
local function Done(id)
    if (completed and completed[id]) or flagged[id] then return true end
    if IsFlagged then
        local ok, yes = pcall(IsFlagged, id)
        if ok and yes == true then flagged[id] = true; return true end
    end
    return false
end

local function AnyDone(list, extra)
    for _, id in ipairs(list) do if Done(id) or (extra and extra[id]) then return true end end
    return false
end

local function AllDone(list, extra)
    for _, id in ipairs(list) do if not (Done(id) or (extra and extra[id])) then return false end end
    return true
end

local IsOnQuest = C_QuestLog and C_QuestLog.IsOnQuest

-- Can you pick this quest up right now? low/high: quest level window around yours.
local function Available(id, d, level, raceID, classID, side, log, low, high, extra)
    if log[id] or (extra and extra[id]) then return false end
    if d[REQ] > level or d[LEVEL] < level - (low or BAND_LOW) or d[LEVEL] > level + (high or BAND_HIGH) then return false end
    if side and d[SIDE] ~= "" and not d[SIDE]:find(side, 1, true) then return false end
    if not HasBit(d[RACES], raceID) or not HasBit(d[CLASSES], classID) then return false end
    if Done(id) then return false end      -- after the cheap checks: it may ask the game
    if d[PRE_ANY] and not AnyDone(d[PRE_ANY], extra) then return false end
    if d[PRE_ALL] and not AllDone(d[PRE_ALL], extra) then return false end
    if d[NOT_WITH] then
        for _, other in ipairs(d[NOT_WITH]) do
            if Done(other) or log[other] or (extra and extra[other]) then return false end
        end
    end
    -- Quests under a collapsed zone header aren't listed, so ask directly.
    if IsOnQuest then
        local ok, on = pcall(IsOnQuest, id)
        if ok and on then return false end
    end
    return true
end

-- Quests you could pick up, by zone, within AVAIL_BAND levels of yours
-- (continent map, white number; Dec 4). Class and profession quests aren't
-- counted. Kept for a few seconds: the map asks again on every redraw.
local AVAIL_BAND = 2
local availCache, availAt, availLevel
AvailableByZone = function()
    local level = UnitLevel("player")
    local now = GetTime and GetTime() or 0
    if availCache and availLevel == level and now - availAt < 5 then return availCache end
    if not completed then LoadCompleted() end
    local raceID, classID, side = Me()
    local log = LogQuests()
    local by = {}
    for id, d in pairs(DATA) do
        if not d[KIND] and d[MAP] and Available(id, d, level, raceID, classID, side, log, AVAIL_BAND, AVAIL_BAND) then
            local t = by[d[MAP]]
            if not t then t = {}; by[d[MAP]] = t end
            t[#t + 1] = { level = d[LEVEL], title = d[NAME], id = id }
        end
    end
    for _, t in pairs(by) do
        table.sort(t, function(a, b)
            if a.level ~= b.level then return a.level < b.level end
            return a.title < b.title
        end)
    end
    availCache, availAt, availLevel = by, now, level
    return by
end
local function ForgetAvailable() availCache = nil end
-- A zone with nothing for you yet: the level when it has something, and how
-- many (the map's hover, Dec 23: Riverglades at 35, "16 open at level 36").
-- By the same rule as the map's numbers. nil: nothing coming.
local TOP_LEVEL = 60
local function ComingQuests(map)
    local level = UnitLevel("player")
    if not completed then LoadCompleted() end
    local raceID, classID, side = Me()
    local log = LogQuests()
    local there = {}
    for id, d in pairs(DATA) do if d[MAP] == map and not d[KIND] then there[id] = d end end
    for at = level + 1, TOP_LEVEL do
        local n = 0
        for id, d in pairs(there) do
            if Available(id, d, at, raceID, classID, side, log, AVAIL_BAND, AVAIL_BAND) then n = n + 1 end
        end
        if n > 0 then return at, n end
    end
end

local function Profile()
    return AetherHub_Profile and AetherHub_Profile.Get and AetherHub_Profile.Get()
end

local function Wants(key)
    return not (AetherHub_Profile and AetherHub_Profile.Interest) or AetherHub_Profile.Interest(key)
end

-- Skill by profession skill ID, from AetherHub's profile.
local function SkillRanks(profile)
    local ranks = {}
    for _, prof in ipairs(profile and profile.professions or {}) do ranks[prof.id] = prof.rank end
    return ranks
end

-- Profession rank-ups due: { prof, next } for each profession near its cap.
local function RankUps(profile)
    local list = {}
    if not (profile and AetherHub_Profile.NextRank) or not Wants("rankUps") then return list end
    for _, prof in ipairs(profile.professions) do
        local nextRank = AetherHub_Profile.NextRank(prof)
        if nextRank then list[#list + 1] = { prof = prof, next = nextRank } end
    end
    return list
end

-- Where to skin for skill-ups. Mobs you can skin go up to level skill/10+10
-- (below 100 skill) or skill/5; the ones near that limit give skill-ups.
local function SkinningSpots(profile, level)
    if not (AetherLedger_Skinning and Wants("skinning")) then return nil end
    local skinning
    for _, prof in ipairs(profile and profile.professions or {}) do
        if prof.key == "skinning" then skinning = prof end
    end
    if not skinning or skinning.rank >= 300 then return nil end
    local maxMob = skinning.rank < 100 and (math.floor(skinning.rank / 10) + 10) or math.floor(skinning.rank / 5)
    local low, high = maxMob - 5, math.min(maxMob, level + 2)
    local zones = {}
    for map, mobs in pairs(AetherLedger_Skinning) do
        local hits = {}
        for _, mob in ipairs(mobs) do
            if mob[2] >= low and mob[1] <= high then hits[#hits + 1] = mob end
        end
        if #hits > 0 then zones[#zones + 1] = { map = map, mobs = hits } end
    end
    table.sort(zones, function(a, b) return #a.mobs > #b.mobs end)
    return { rank = skinning.rank, max = skinning.max, maxMob = maxMob, zones = zones }
end

-- Scores every zone. Returns a report: { level, current, zones = { sorted by score } }.
-- Numbered markers on the route's hubs (user, Nov 30 17:18, option A): drawn
-- by AetherCoords (world map: 1-3; minimap: hub 1). Click one: Go. On unless
-- AetherLedgerDB.routeMarkers is false (/ledger markers, Hub: Quests & Mobs).
-- Not now on the suggestion (Dec 4): its numbered stop markers leave the map
-- until you Plan Again, pick a stop, or reach another zone.
local markersHiddenIn
-- New quest directions (user, Dec 8 16:34: "Selecting a new quest and
-- obtaining directions should remove previous markers"): the numbered stops
-- leave the map until you pick a stop, a plan, or Plan Again.
local markersOff = false
local function MarkersHidden()
    if markersOff then return true end
    if not markersHiddenIn then return false end
    if markersHiddenIn ~= (CurrentZone() or true) then markersHiddenIn = nil; return false end
    return true
end
local function PushMarkers()
    if not AetherCoords_API or not AetherCoords_API.SetRoute then return end
    local list = {}
    if lastRoute and (AetherLedgerDB or {}).routeMarkers ~= false and not MarkersHidden() then
        for i, stop in ipairs(lastRoute) do
            if stop.map and stop.spot then
                -- route info for the marker's tooltip (user, Dec 1 04:41)
                local P, nextStop = AetherLedger_Planner, lastRoute[i + 1]
                local summary, after
                if P and P.Summary then pcall(function() summary = P.Summary(stop) end) end
                if nextStop and P and P.MinutesText then
                    pcall(function()
                        after = "Then: " .. (nextStop.words or "Walk") .. " to " .. tostring(nextStop.name or "?")
                            .. ", " .. P.MinutesText(nextStop.travel or 0)
                    end)
                end
                list[#list + 1] = { map = stop.map, x = stop.spot.x, y = stop.spot.y, name = stop.name, npc = stop.giver,
                    summary = summary, after = after,
                    go = function() if AetherLedger_API and AetherLedger_API.GoStop then AetherLedger_API.GoStop(i) end end }
            end
        end
    end
    AetherCoords_API.SetRoute(list)
end

-- The plan you picked (Dec 8), per character: a zone's map ID.
local function ChosenPlan()
    local db = Settings()
    db.plan = db.plan or {}
    return db.plan[CharKey()]
end
local function SetPlan(map)
    local db = Settings()
    db.plan = db.plan or {}
    db.plan[CharKey()] = map
    db.planArrived = db.planArrived or {}
    db.planArrived[CharKey()] = nil      -- not there yet
end
-- You've reached your plan's zone (since you picked it).
local function PlanArrived(current)
    local db = Settings()
    local plan = ChosenPlan()
    db.planArrived = db.planArrived or {}
    if plan and current == plan then db.planArrived[CharKey()] = true end
    return db.planArrived[CharKey()] == true
end

local function Check(level)
    level = level or UnitLevel("player")
    if not completed then LoadCompleted() end
    local raceID, classID, side = Me()
    local log = LogQuests()
    local profile = Profile()
    local skills = SkillRanks(profile)
    local wantClass, wantProf = Wants("classQuests"), Wants("profQuests")
    local special = {}
    local rankUps, nearRank = RankUps(profile), {}      -- skill -> its reminder, for the ranks a quest teaches
    for _, item in ipairs(rankUps) do
        if item.next.fromBook and item.prof.max == 225 then nearRank[item.prof.id] = item end
    end
    rankSoon = {}
    local zones = {}
    local function Zone(map)
        local z = zones[map]
        if not z then
            z = { map = map, score = 0, quests = {}, inLog = 0, chains = 0 }
            zones[map] = z
        end
        return z
    end

    for id, d in pairs(DATA) do
        local kind = d[KIND]
        if kind then
            -- Class and profession quests: listed on their own, not counted toward zones.
            local wanted = (kind == "c" and wantClass and d[CLASSES] ~= 0)
                or (kind == "p" and wantProf and skills[d[SKILL]] and skills[d[SKILL]] >= (d[SKILL_MIN] or 0))
            local near = RANK_QUESTS[id] and nearRank[d[SKILL]]
            if (wanted or near) and Available(id, d, level, raceID, classID, side, log, SPECIAL_LOW, SPECIAL_HIGH) then
                if wantProf or kind == "c" then special[#special + 1] = id end
                if near then
                    near.quest = id
                    if near.prof.rank < d[SKILL_MIN] then
                        rankSoon[id] = string.format("opens at %s %d (you're at %d)", near.prof.name, d[SKILL_MIN], near.prof.rank)
                    end
                end
            end
        elseif not (AetherLedger_DungeonQuests and AetherLedger_DungeonQuests[id])     -- Dec 8: no dungeon quests
                and Available(id, d, level, raceID, classID, side, log) then
            local z = Zone(d[MAP])
            local weight = (d[LEVEL] >= level - 1 and d[LEVEL] <= level + 2) and 1 or 0.6
            local chain = d[LEN] > 1 and d[TOP] >= level + 4
            if chain then
                weight = weight + 0.5
                z.chains = z.chains + 1
            end
            z.score = z.score + weight
            z.quests[#z.quests + 1] = id
            z.lo = math.min(z.lo or 99, d[LEVEL])
            z.hi = math.max(z.hi or 0, d[LEVEL])
        end
    end
    -- Unfinished quests already in your log that suit your level pull toward their zone too.
    for _, q in pairs(log) do
        if q.map and not q.done and (q.level or 0) <= level + BAND_HIGH then
            local z = Zone(q.map)
            z.score = z.score + 0.5
            z.inLog = z.inLog + 1
        end
    end

    local list = {}
    for _, z in pairs(zones) do
        table.sort(z.quests, function(a, b)
            if DATA[a][LEVEL] ~= DATA[b][LEVEL] then return DATA[a][LEVEL] < DATA[b][LEVEL] end
            return DATA[a][NAME] < DATA[b][NAME]
        end)
        list[#list + 1] = z
    end
    table.sort(list, function(a, b) return a.score > b.score end)

    table.sort(special, function(a, b) return DATA[a][LEVEL] < DATA[b][LEVEL] end)
    local current = CurrentZone()
    local report = { level = level, current = current, zones = list, here = zones[current], special = special,
                     rankUps = rankUps, skinning = SkinningSpots(profile, level) }
    local best = list[1]
    local hereScore = report.here and report.here.score or 0
    if best and best.map ~= current and best.score >= MIN_SCORE and best.score >= hereScore * 1.5 + 2 then
        report.suggest = best
    end
    lastReport = report
    if AetherLedger_Planner then
        local ok, route = pcall(AetherLedger_Planner.Route, ChosenPlan(), PlanArrived(current))
        if ok and route and route.chosenGone then SetPlan(nil) end         -- your plan ran out
        local fresh = ok and route or nil
        routeError = (not ok) and route or nil
        -- Dec 4: the list stays put unless you ask (Plan Again): checks only
        -- trim it (fresh counts, emptied stops drop out), keeping your order
        -- and your chosen stop.
        if fresh and lastRoute and not replanAsked and AetherLedger_Planner.Prune then
            local chosen
            for _, st in ipairs(lastRoute) do if st.chosen then chosen = st.key end end
            fresh = AetherLedger_Planner.Prune(lastRoute, fresh)
            for _, st in ipairs(fresh) do st.chosen = (chosen ~= nil and st.key == chosen) or nil end
        end
        replanAsked = false
        if fresh or not ok then lastRoute = fresh end
        if lastRoute then lastRoute.level, lastRoute.zone = level, current end
        PushMarkers()
    end
    return report
end

local function ZoneLine(z)
    local parts = { #z.quests .. " quest" .. (#z.quests == 1 and "" or "s") }
    if z.lo then parts[1] = parts[1] .. " (" .. (z.lo == z.hi and z.lo or (z.lo .. "-" .. z.hi)) .. ")" end
    if z.chains > 0 then parts[#parts + 1] = z.chains .. (z.chains == 1 and " chain that grows" or " chains that grow") .. " with you" end
    if z.inLog > 0 then parts[#parts + 1] = z.inLog .. " already in your log" end
    return MapName(z.map) .. ": " .. table.concat(parts, ", ")
end

-- Short version for buttons: "Desolace: 7 quests (33-35), 2 chains, 2 in your log"
local function ZoneShort(z)
    local text = MapName(z.map) .. ": " .. #z.quests .. (#z.quests == 1 and " quest" or " quests")
    if z.lo then text = text .. " (" .. (z.lo == z.hi and z.lo or (z.lo .. "-" .. z.hi)) .. ")" end
    if z.chains > 0 then text = text .. ", " .. z.chains .. (z.chains == 1 and " chain" or " chains") end
    if z.inLog > 0 then text = text .. ", " .. z.inLog .. " in your log" end
    return text
end

local function QuestLine(id)
    local d = DATA[id]
    local line = string.format("[%d] %s - %s (%.0f, %.0f)", d[LEVEL], d[NAME], GiverText(id), d[X], d[Y])
    if d[LEN] > 1 and d[TOP] > d[LEVEL] then line = line .. ", chain to " .. d[TOP] end
    return line
end

-- Nearest trainer that teaches the next rank (from AetherPathfinder's NPC data).
local function NearestTrainer(nextRank)
    if not (AetherPathfinder_API and AetherPathfinder_API.Trainers and nextRank.trainerWords) then return nil end
    local list = AetherPathfinder_API.Trainers(nextRank.trainerWords, nextRank.titleWords)
    local here = CurrentZone()
    local hereInfo = here and C_Map.GetMapInfo(here)
    local best, bestScore
    for _, t in ipairs(list) do
        -- Same zone first, then same continent, then anything.
        local info = C_Map.GetMapInfo(t.map)
        local score = (t.map == here and 0) or ((info and hereInfo and info.parentMapID == hereInfo.parentMapID) and 1) or 2
        if not bestScore or score < bestScore then best, bestScore = t, score end
    end
    return best
end

RankUpText = function(item, level)
    local prof, nextRank = item.prof, item.next
    local text = string.format("%s %d/%d: train %s", prof.name, prof.rank, prof.max, nextRank.name)
    if level < nextRank.level then text = text .. " once you're level " .. nextRank.level end
    local q = item.quest and DATA[item.quest]
    if q then
        return text .. string.format(". It comes from a quest: \"%s\", from %s in %s (%.0f, %.0f)%s.", q[NAME], q[GIVER], MapName(q[MAP]), q[X], q[Y],
            rankSoon[item.quest] and (", which " .. rankSoon[item.quest]) or "")
    end
    if nextRank.fromBook then
        return text .. ". For " .. prof.name .. ", " .. nextRank.name .. " comes from a book or quest, not a trainer."
    end
    local trainer = NearestTrainer(nextRank)
    if trainer then
        text = text .. string.format(". Nearest: %s, %s in %s (%.0f, %.0f)", trainer.name, trainer.sub or "trainer",
            MapName(trainer.map), trainer.x * 100, trainer.y * 100)
    elseif nextRank.titleWords then
        text = text .. " (only some trainers teach it)"
    end
    return text .. "."
end

-- Text for AetherHub and /ledger zones.
-- The zones to choose from: the best three for you.
local selected = 1
local function Options()
    local list = {}
    local r = lastReport
    for i = 1, math.min(3, r and #r.zones or 0) do list[i] = r.zones[i] end
    if selected > #list then selected = 1 end
    return list
end

-- hub: leave out the zone list (AetherHub shows it as buttons).
local function Report(hub)
    if not lastReport or lastReport.level ~= UnitLevel("player") or lastReport.current ~= CurrentZone() then
        pcall(Check)
    end
    local r = lastReport
    if not r then return "Not checked yet." end
    local lines = {}
    local here = r.here
    -- hub: only what the Quests & Mobs page doesn't show elsewhere (your
    -- route and the class & profession quests have their own bands, Nov 29)
    if hub then
        for _, item in ipairs(r.rankUps or {}) do
            if #lines > 0 then lines[#lines + 1] = " " end
            lines[#lines + 1] = RankUpText(item, r.level)
        end
        local sk = r.skinning
        if sk then
            if #lines > 0 then lines[#lines + 1] = " " end
            lines[#lines + 1] = string.format("Skinning %d/%d: you can skin mobs up to level %d.", sk.rank, sk.max, sk.maxMob)
            if #sk.zones == 0 then
                lines[#lines + 1] = "  No known spot near your level; beasts close to level " .. sk.maxMob .. " give skill-ups."
            end
            for i = 1, math.min(3, #sk.zones) do
                local z, names = sk.zones[i], {}
                for j = 1, math.min(3, #z.mobs) do
                    local mob = z.mobs[j]
                    names[#names + 1] = mob[3] .. " (" .. (mob[1] == mob[2] and mob[1] or (mob[1] .. "-" .. mob[2])) .. ")"
                end
                lines[#lines + 1] = "  " .. MapName(z.map) .. ": " .. table.concat(names, ", ")
            end
        end
        if #lines == 0 then return "No training or skinning reminders right now." end
        return table.concat(lines, "\n")
    end
    lines[#lines + 1] = string.format("Level %d in %s: %s.", r.level, r.current and MapName(r.current) or "?",
        here and (#here.quests .. (#here.quests == 1 and " quest" or " quests") .. " to pick up here") or "nothing to pick up here")
    if not hub then
        lines[#lines + 1] = " "
        lines[#lines + 1] = "Best zones for you now:"
        for i = 1, math.min(3, #r.zones) do
            lines[#lines + 1] = "  " .. i .. ". " .. ZoneLine(r.zones[i])
        end
    end
    local top = Options()[selected] or r.zones[1]
    if top and #top.quests > 0 then
        lines[#lines + 1] = " "
        lines[#lines + 1] = "To pick up in " .. MapName(top.map) .. ":"
        for i = 1, math.min(10, #top.quests) do
            lines[#lines + 1] = "  " .. QuestLine(top.quests[i])
        end
        if #top.quests > 10 then lines[#lines + 1] = "  ...and " .. (#top.quests - 10) .. " more" end
    end
    for _, item in ipairs(r.rankUps or {}) do
        if #lines > 0 then lines[#lines + 1] = " " end
        lines[#lines + 1] = RankUpText(item, r.level)
    end
    if r.special and #r.special > 0 then
        lines[#lines + 1] = " "
        lines[#lines + 1] = "Class and profession quests:"
        for i = 1, math.min(8, #r.special) do
            local d = DATA[r.special[i]]
            lines[#lines + 1] = "  " .. QuestLine(r.special[i]) .. " in " .. MapName(d[MAP])
        end
        if #r.special > 8 then lines[#lines + 1] = "  ...and " .. (#r.special - 8) .. " more" end
    end
    local sk = r.skinning
    if sk then
        lines[#lines + 1] = " "
        lines[#lines + 1] = string.format("Skinning %d/%d: you can skin mobs up to level %d.", sk.rank, sk.max, sk.maxMob)
        if #sk.zones == 0 then
            lines[#lines + 1] = "  No known spot near your level; beasts close to level " .. sk.maxMob .. " give skill-ups."
        end
        for i = 1, math.min(3, #sk.zones) do
            local z, names = sk.zones[i], {}
            for j = 1, math.min(3, #z.mobs) do
                local mob = z.mobs[j]
                names[#names + 1] = mob[3] .. " (" .. (mob[1] == mob[2] and mob[1] or (mob[1] .. "-" .. mob[2])) .. ")"
            end
            lines[#lines + 1] = "  " .. MapName(z.map) .. ": " .. table.concat(names, ", ")
        end
    end
    return table.concat(lines, "\n")
end

-- ==========================================
-- AETHER LOOK
-- ==========================================
-- Navy buttons with a blue edge, so Aether windows are easy to tell apart from
-- Blizzard's. Plain colored textures only: nothing to load, nothing running.
local function AetherFill(button, r, g, b, a)
    local t = button:CreateTexture(nil, "BACKGROUND")
    t:SetColorTexture(r, g, b, a)
    t:SetPoint("TOPLEFT", 1, -1)
    t:SetPoint("BOTTOMRIGHT", -1, 1)
    return t
end

-- A button (use SetText/SetSize/SetScript as usual). small: smaller text.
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

-- ==========================================
-- SUGGESTION WINDOW
-- ==========================================

local notice
-- Directions to a quest (not a stop of your route): the numbered stops
-- leave the map with the old waypoints (Dec 8).
local function QuestMarkersOff()
    if markersOff then return end
    markersOff = true
    PushMarkers()
end
local GoTo, GoToQuest   -- below
local function ShowQuests()
    if notice then notice:Hide() end
    if AetherHub_Toggle then
        AetherHub_Toggle("AetherLedger")      -- opens AetherHub on this tab (never closes it)
    else
        for line in Report():gmatch("[^\n]+") do print(line) end
    end
end

local function BuildNotice()
    notice = CreateFrame("Frame", "AetherLedgerNotice", UIParent, "BackdropTemplate")
    notice:SetSize(390, 110)
    notice:SetPoint("TOP", UIParent, "TOP", 0, -140)
    -- The normal window layer, not always on top (user, Dec 3: it stayed over
    -- everything until closed). Toplevel: a click brings it to the front, and
    -- clicking another window puts that one in front of it.
    notice:SetFrameStrata("MEDIUM")
    notice:SetToplevel(true)
    notice:SetMovable(true)
    notice:SetClampedToScreen(true)
    notice:EnableMouse(true)
    notice:RegisterForDrag("LeftButton")
    notice:SetScript("OnDragStart", notice.StartMoving)
    notice:SetScript("OnDragStop", function(self)
        self:StopMovingOrSizing()
        AetherLedger_SavePos(self, "notice")
    end)
    if notice.SetBackdrop then
        notice:SetBackdrop({ bgFile = "Interface\\Buttons\\WHITE8x8", edgeFile = "Interface\\Buttons\\WHITE8x8", edgeSize = 1 })
        notice:SetBackdropColor(0.05, 0.06, 0.09, 0.92)
        notice:SetBackdropBorderColor(0.3, 0.65, 1, 0.9)
    end
    AetherDecorate(notice, 28)
    if AetherHub_ReadingPane then AetherHub_ReadingPane(notice) end   -- text on a soft-edged pane, the mist around it (Dec 15)
    if AetherSkins_Grip then AetherSkins_Grip(notice) end   -- corner grip: drag to size it (AetherSkins)
    local title = notice:CreateFontString(nil, "OVERLAY", "AetherFontNormal")
    title:SetPoint("TOPLEFT", 12, -10)
    title:SetText("|cff4da6ffAetherLedger|r")
    notice.text = notice:CreateFontString(nil, "OVERLAY", "AetherFontHighlight")
    notice.text:SetPoint("TOPLEFT", title, "BOTTOMLEFT", 0, -8)
    notice.text:SetPoint("RIGHT", notice, "RIGHT", -12, 0)
    notice.text:SetJustifyH("LEFT")
    notice.text2 = notice:CreateFontString(nil, "OVERLAY", "AetherFontHighlight")
    notice.text2:SetJustifyH("LEFT")
    notice.text2:Hide()
    -- right: Go to <next hub>, Show Route; left: Not now, Clean up
    local goRoute = AetherButton(notice)
    goRoute:SetSize(150, 22)
    goRoute:SetPoint("BOTTOMRIGHT", notice, "BOTTOMRIGHT", -12, 10)
    goRoute:SetScript("OnClick", function()
        notice:Hide()
        if AetherLedger_API.GoStop then AetherLedger_API.GoStop(notice.goStop or 1) end
    end)
    notice.goRoute = goRoute
    local show = AetherButton(notice)
    show:SetSize(100, 22)
    show:SetPoint("BOTTOMRIGHT", notice, "BOTTOMRIGHT", -12, 10)
    show:SetText("Show Route")
    show:SetScript("OnClick", ShowQuests)
    notice.show = show
    local go = AetherButton(notice)
    go:SetSize(80, 22)
    go:SetPoint("BOTTOMLEFT", notice, "BOTTOMLEFT", 98, 10)
    go:SetText("Clean up")
    go:SetScript("OnClick", function()
        notice:Hide()
        if AetherLedger_Tracker then AetherLedger_Tracker.ShowCleanup() end
    end)
    notice.go = go
    -- One row per choice: plans (Pick) and class/profession quests (Go),
    -- each group with its own heading above its first row (Dec 8).
    notice.rows = {}
    for i = 1, 6 do
        local row = CreateFrame("Frame", nil, notice)
        row:SetHeight(24)
        row:SetPoint("LEFT", notice, "LEFT", 12, 0)
        row:SetPoint("RIGHT", notice, "RIGHT", -12, 0)
        row.go = AetherButton(row, nil, true)
        row.go:SetSize(46, 20)
        row.go:SetPoint("RIGHT", row, "RIGHT", 0, 0)
        row.go:SetText("Go")
        if row.go.RegisterForClicks then row.go:RegisterForClicks("LeftButtonUp", "RightButtonUp") end
        row.go:SetScript("OnClick", function(_, button)
            if button == "RightButton" then              -- a class quest: no more reminders
                if row.stop then notice:Hide(); row.stop() end
                return
            end
            notice:Hide()
            if row.action then row.action() end
        end)
        row.text = row:CreateFontString(nil, "OVERLAY", "AetherFontHighlightSmall")
        row.text:SetPoint("LEFT", row, "LEFT", 0, 0)
        row.text:SetPoint("RIGHT", row.go, "LEFT", -6, 0)
        row.text:SetJustifyH("LEFT")
        if row.text.SetWordWrap then row.text:SetWordWrap(true) end
        row.head = notice:CreateFontString(nil, "OVERLAY", "AetherFontHighlightSmall")
        row.head:SetJustifyH("LEFT")
        row.head:SetTextColor(0.59, 0.61, 0.67)
        row.head:Hide()
        row.go:SetScript("OnEnter", function(self)
            if not row.tip then return end
            GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
            GameTooltip:SetText(row.tip, 1, 1, 1, 1, true)
            GameTooltip:Show()
        end)
        row.go:SetScript("OnLeave", function() GameTooltip:Hide() end)
        notice.rows[i] = row
    end
    local later = AetherButton(notice)
    later:SetSize(80, 22)
    later:SetPoint("BOTTOMLEFT", notice, "BOTTOMLEFT", 12, 10)
    later:SetText("Not now")
    later:SetScript("OnClick", function()
        notice:Hide()
        markersHiddenIn = CurrentZone() or true     -- and its markers go too (Dec 4)
        PushMarkers()
    end)
    notice.later = later
    -- the route, as mini steps (popup P1, Nov 28)
    if AetherLedger_Planner then
        notice.steps = AetherLedger_Planner.NewSteps(notice, true)
        notice.steps:SetPoint("LEFT", notice, "LEFT", 12, 0)
        notice.steps:SetPoint("RIGHT", notice, "RIGHT", -12, 0)
        notice.steps:Hide()
    end
    notice:Hide()
end

-- The quest giver to head for in a zone: the one with the most of your quests.
local function Destination(z)
    local byGiver, best = {}, nil
    for _, id in ipairs(z.quests) do
        local d = DATA[id]
        local key = d[GIVER] .. "@" .. d[MAP]
        local g = byGiver[key]
        if not g then
            g = { name = d[GIVER], map = d[MAP], x = d[X] / 100, y = d[Y] / 100, count = 0, level = d[LEVEL], quests = {}, qid = id }
            byGiver[key] = g
        end
        g.count = g.count + 1
        g.quests[#g.quests + 1] = d[NAME]
        if not best or g.count > best.count or (g.count == best.count and g.level < best.level) then best = g end
    end
    return best
end

-- Ledger's waypoints (Dec 4, user: "markers persist on the map"). Each one
-- Ledger places is marked owner = "AetherLedger"; new directions clear all
-- of Ledger's first, so there's one destination star (plus the directions'
-- step star). Yours (/way, the map) are never touched. A waypoint that was
-- already on that spot (yours) is used but not taken over.
local OWNER = "AetherLedger"
function AetherLedger_ClearWaypoints()
    local db = Settings()
    if AetherCoords_API and AetherCoords_API.RemoveOwned then AetherCoords_API.RemoveOwned(OWNER) end
    db.waypoint = nil
end
local function PlaceWaypoint(map, x, y, note, npc)
    AetherLedger_LastWaypoint = { map, x, y, note, npc }          -- for the directions' recall
    if not AetherCoords_API then return end
    AetherLedger_ClearWaypoints()
    local w, isNew = AetherCoords_API.AddWaypoint(map, x, y, note, npc)
    if w and isNew ~= false then w.owner = OWNER end
    Settings().waypoint = w and isNew ~= false and w or nil
end
AetherLedger_PlaceWaypoint = PlaceWaypoint

-- Once per character: older versions' waypoints weren't marked; they're
-- known by their labels (or an NPC, which only Ledger gives). And at every
-- login: Ledger's own stars from the last session (no directions are open
-- after a reload, so they'd only linger).
local LEGACY = { "^Quests: ", "^Turn in: ", "^Quest: ", "^Exit to ", "^Flight master: " }
local function SweepAtLogin()
    local api = AetherCoords_API
    if not (api and api.List and api.Remove) then return end
    local db = Settings()
    db.swept = db.swept or {}
    local key = CharKey()
    local legacy = not db.swept[key]
    local n = 0
    for _, w in ipairs(api.List()) do
        local mine = w.owner == OWNER
        if not mine and legacy and not w.owner then
            if w.npc then mine = true end
            for _, pat in ipairs(LEGACY) do if tostring(w.note or ""):find(pat) then mine = true end end
        end
        if mine then api.Remove(w, true); n = n + 1 end
    end
    db.swept[key] = true
    db.waypoint = nil
    if legacy and n > 0 then print(PREFIX .. "cleared " .. n .. " old waypoint" .. (n == 1 and "" or "s") .. " left on your map by earlier directions.") end
    return n
end
AetherLedger_SweepAtLogin = SweepAtLogin       -- for tests

-- Sends you to the best zone: waypoint on its main quest giver, plus travel directions.
GoTo = function(z)
    local dest = z and Destination(z)
    if not dest then return end
    Settings()
    QuestMarkersOff()
    PlaceWaypoint(dest.map, dest.x, dest.y, "Quests: " .. dest.name, dest.name)
    if AetherLedger_Travel and AetherLedger_Travel.Start then
        AetherLedger_Travel.Start(dest)
    else
        print(PREFIX .. string.format("head to %s in %s (%.0f, %.0f).", dest.name, MapName(dest.map), dest.x * 100, dest.y * 100))
    end
end

-- lines: messages; rows: { text, action } choices, each with a Go button.
-- Directions to the giver of one quest (class and profession quests).
-- It, or its version from another town, already in your log?
local function InLog(id)
    if not IsOnQuest then return end
    local d = DATA[id]
    local ok, on = pcall(IsOnQuest, id)
    if ok and on then return id end
    for _, other in ipairs(d and d[KIND] == "c" and d[NOT_WITH] or {}) do
        ok, on = pcall(IsOnQuest, other)
        if ok and on then return other end
    end
end
GoToQuest = function(id)
    local d = DATA[id]
    if not d then return end
    -- taken since it was offered: on with the quest, not back to its giver
    -- (user, Dec 29 09:53: Call of Earth's next part)
    local have = InLog(id)
    if have then return AetherLedger_FollowQuest(have) end
    Settings()
    local dest = { name = d[GIVER], map = d[MAP], x = d[X] / 100, y = d[Y] / 100, qid = id }
    QuestMarkersOff()
    PlaceWaypoint(dest.map, dest.x, dest.y, d[NAME] .. ": " .. d[GIVER], d[GIVER])
    if AetherLedger_Travel and AetherLedger_Travel.Start then AetherLedger_Travel.Start(dest) end
end

-- Directions to any NPC (a trainer, AetherLedger_Trainers).
function AetherLedger_GoToSpot(name, map, x, y, note)
    Settings()
    QuestMarkersOff()
    PlaceWaypoint(map, x, y, note .. ": " .. name, name)
    if AetherLedger_Travel and AetherLedger_Travel.Start then AetherLedger_Travel.Start({ name = name, map = map, x = x, y = y }) end
end

-- Directions to where a finished quest is handed in (user, Nov 25: click a
-- ready quest's icon in the tracker). The game knows the turn-in spot (its
-- next waypoint); Ledger's travel window plans the trip there. On unless
-- turned off (AetherLedgerDB.turnInDirections = false; Hub switch later).
-- Where a finished quest is handed in. The game's "next waypoint" first
-- (given when the hand-in is in another zone); then the quest's "?" marker
-- on the map you're on and its parents, and on its hand-in zone from our
-- data (a hand-in in your own zone has no waypoint, only that marker:
-- "no turn-in location known", user Nov 25 16:27).
local function OnMap(qid, map)
    local Q = C_QuestLog
    if not (map and map > 0) then return end
    if Q.GetNextWaypointForMap then
        local ok, x, y = pcall(Q.GetNextWaypointForMap, qid, map)
        if ok and type(x) == "number" and type(y) == "number" and x > 0 then return map, x, y end
    end
    if Q.GetQuestsOnMap then
        local ok, list = pcall(Q.GetQuestsOnMap, map)
        if ok and type(list) == "table" then
            for _, info in ipairs(list) do
                if info.questID == qid and type(info.x) == "number" and type(info.y) == "number" then return map, info.x, info.y end
            end
        end
    end
end
-- Where an unfinished quest's objective is, from our data (AetherLedger_Plan).
local function PlanObjective(qid)
    local p = AetherLedger_Plan and AetherLedger_Plan[qid]
    if p and p[2] and p[2] ~= 0 then return p[2], p[3] / 100, p[4] / 100 end
end
-- Where our data (QuestieDB, Forever) says a quest is handed in.
local function PlanTurnIn(qid)
    local p = AetherLedger_Plan and AetherLedger_Plan[qid]
    if p and p[5] and p[5] ~= 0 and p[6] and p[7] then return p[5], p[6] / 100, p[7] / 100 end
end
-- Objectives in different places (AetherLedger_ObjectiveSpots): the spot of
-- one you haven't finished, once you've finished another (Ledger 1.27.2, user
-- Dec 14: with the Moldy Tome done in Hillsbrad, Tome of the Cabal's
-- directions still went there, not to the Tattered Manuscript in Thousand
-- Needles; the game keeps marking a quest's area there after that objective is
-- done). Returns map, x, y and the objective's name.
local function ObjectiveSpot(qid)
    local rows = AetherLedger_ObjectiveSpots and AetherLedger_ObjectiveSpots[qid]
    local Q = C_QuestLog
    if not (rows and Q and Q.GetQuestObjectives) then return nil end
    local ok, objs = pcall(Q.GetQuestObjectives, qid)
    if not ok or type(objs) ~= "table" then return nil end
    local anyDone, open, unknown = false, {}, {}
    for _, row in ipairs(rows) do
        local state
        for _, o in ipairs(objs) do
            local t = type(o) == "table" and o.text
            if type(t) == "string" and not (issecretvalue and issecretvalue(t)) and t:find(row[1], 1, true) then
                state = o.finished and "done" or "open"
            end
        end
        if state == "done" then anyDone = true
        elseif state == "open" then open[#open + 1] = row
        else unknown[#unknown + 1] = row end
    end
    if not anyDone then return nil end
    if #open == 0 then open = unknown end
    if #open == 0 then return nil end
    local here = C_Map and C_Map.GetBestMapForUnit and C_Map.GetBestMapForUnit("player")
    local pick = open[1]
    for _, r in ipairs(open) do if r[2] == here then pick = r; break end end
    return pick[2], pick[3] / 100, pick[4] / 100, pick[1]
end
AetherLedger_ObjectiveSpot = ObjectiveSpot

-- A spot on a continent's map, as a spot in the zone it's in (user's clip, Dec
-- 24 07:20: from the Riverglades, Nat Pagle's quest sent him to "Eastern
-- Kingdoms (57, 74)": one long walk, no zone exits, no flights, because
-- directions go zone by zone and a continent isn't one). The zones whose map
-- has the spot: one that shows the quest first, then the one the continent's
-- map names there, then the one it's deepest inside. Anything else comes
-- back as it was.
local function ZoneSpot(qid, map, x, y)
    local info = map and C_Map and C_Map.GetMapInfo and C_Map.GetMapInfo(map)
    if not (info and info.mapType and info.mapType <= 2 and C_Map.GetMapChildrenInfo
            and C_Map.GetWorldPosFromMapPos and C_Map.GetMapPosFromWorldPos and CreateVector2D) then return map, x, y end
    local ok, inst, world = pcall(C_Map.GetWorldPosFromMapPos, map, CreateVector2D(x, y))
    local okC, zones = pcall(C_Map.GetMapChildrenInfo, map, 3, true)
    if not (ok and inst and world and okC and type(zones) == "table") then return map, x, y end
    local okA, at = false, nil
    if C_Map.GetMapInfoAtPosition then okA, at = pcall(C_Map.GetMapInfoAtPosition, map, x, y) end
    local under = okA and type(at) == "table" and at.mapID
    local best, bx, by, score
    for _, z in ipairs(zones) do
        local okP, _, pos = pcall(C_Map.GetMapPosFromWorldPos, inst, world, z.mapID)
        if okP and pos then
            local zx, zy = pos:GetXY()
            local inside = zx and math.min(zx, 1 - zx, zy, 1 - zy) or -1
            if inside > 0 then
                local n = inside + (z.mapID == under and 1 or 0) + (OnMap(qid, z.mapID) and 2 or 0)
                if not best or n > score then best, bx, by, score = z.mapID, zx, zy, n end
            end
        end
    end
    if best then return best, bx, by end
    return map, x, y
end

local function FindSpot(qid, homeFirst)
    local Q = C_QuestLog
    if homeFirst then
        local m, x, y = ObjectiveSpot(qid)
        if m then return m, x, y end
    end
    local function Waypoint()
        if not Q.GetNextWaypoint then return end
        local ok, map, x, y = pcall(Q.GetNextWaypoint, qid)
        if ok and type(map) == "number" and map > 0 and type(x) == "number" and type(y) == "number" then return map, x, y end
    end
    if not homeFirst then
        local m, x, y = Waypoint()
        if m then return m, x, y end
    end
    local tried = {}
    local function Try(map)
        if not map or tried[map] then return end
        tried[map] = true
        return OnMap(qid, map)
    end
    local here = C_Map and C_Map.GetBestMapForUnit and C_Map.GetBestMapForUnit("player")
    local continent
    for _ = 1, 4 do
        local info = here and C_Map.GetMapInfo(here)
        if info and info.mapType and info.mapType <= 2 then
            -- a continent shows quests anywhere on it: for an objective our
            -- own spot (below) is better, so it waits until nothing else is known
            continent = info.mapType == 2 and here or nil
            if homeFirst then break end
        end
        local m, x, y = Try(here)
        if m then return m, x, y end
        here = info and info.parentMapID
        if not here or (info.mapType and info.mapType <= 2) then break end
    end
    if not homeFirst then
        -- the game gave no spot (user Dec 18 07:27, clip 07-27-01, in
        -- Menethil: "no exact turn-in spot known" for In Search of the
        -- Excavation Team, Ormer's Revenge and Reclaiming Goods, though our
        -- data has all three, matching classicdb, wowclassicdb, Warcraft
        -- Wiki and outof.games' Forever database): our own turn-in spot
        local m, x, y = PlanTurnIn(qid)
        if m then return m, x, y end
    end
    if homeFirst then
        -- not on your map: our own objective spot beats the game's quest
        -- area elsewhere, which can be the edge of a neighboring zone (user,
        -- Nov 29: Deepmoss Spider Eggs sent Soup to the Barrens' northwest
        -- corner and through the Horde checkpoints; the eggs are in
        -- Windshear Crag, Stonetalon)
        local m, x, y = PlanObjective(qid)
        if m then return m, x, y end
        m, x, y = Waypoint()
        if m then return m, x, y end
    end
    local z = AetherLedger_Zones and AetherLedger_Zones[qid]
    if z then
        -- unfinished quests look in their home zone first, finished ones
        -- where they're handed in
        local a, b = z[2], z[1]
        if homeFirst then a, b = z[1], z[2] end
        local m, x, y = Try(a ~= 0 and a or nil)
        if m then return m, x, y end
        m, x, y = Try(b ~= 0 and b or nil)
        if m then return m, x, y end
    end
    return Try(continent)
end
-- The game also gives spots in the next zone on the map you're looking at
-- (user Dec 30 12:49: Apothecary Zamah, in Thunder Bluff, came as "The Barrens
-- 23, 39", over the mountains; the directions took it for one long walk inside
-- the Barrens, so no exit). When our own spot for the quest is the same place
-- on another map, that's the map; or when the quest is known to be for another
-- zone and the spot is in there.
local SAME_PLACE = 100      -- yards
local function RealZone(qid, map, x, y, homeFirst)
    if not (C_Map and C_Map.GetWorldPosFromMapPos and C_Map.GetMapPosFromWorldPos and CreateVector2D) then return map, x, y end
    local ok, inst, at = pcall(C_Map.GetWorldPosFromMapPos, map, CreateVector2D(x, y))
    if not (ok and inst and at) then return map, x, y end
    local own = homeFirst and PlanObjective or PlanTurnIn
    local m, ox, oy = own(qid)
    if m == map then return map, x, y end
    if m then
        local okO, inst2, w = pcall(C_Map.GetWorldPosFromMapPos, m, CreateVector2D(ox, oy))
        if okO and inst2 == inst and w and (w.x - at.x) ^ 2 + (w.y - at.y) ^ 2 <= SAME_PLACE ^ 2 then return m, ox, oy end
    end
    local z = AetherLedger_Zones and AetherLedger_Zones[qid]
    local zone = m or (z and z[homeFirst and 1 or 2])
    if zone and zone ~= 0 and zone ~= map then
        local info, here = C_Map.GetMapInfo(zone), C_Map.GetMapInfo(map)
        local okP, _, pos = pcall(C_Map.GetMapPosFromWorldPos, inst, at, zone)
        if okP and pos and info and here and here.mapType == 3 then
            local zx, zy = pos:GetXY()
            -- two zones' maps overlap along their border: the continent's map says whose it is
            local under
            if zx and zx > 0 and zx < 1 and zy > 0 and zy < 1 and here.parentMapID and C_Map.GetMapInfoAtPosition then
                local okC, _, c = pcall(C_Map.GetMapPosFromWorldPos, inst, at, here.parentMapID)
                if okC and c then
                    local cx, cy = c:GetXY()
                    local okA, a = pcall(C_Map.GetMapInfoAtPosition, here.parentMapID, cx, cy)
                    under = okA and type(a) == "table" and a.mapID
                end
            end
            if under and (under == zone or under == info.parentMapID) then return zone, zx, zy end
        end
    end
    return map, x, y
end
local function TurnInSpot(qid, homeFirst)
    local m, x, y = FindSpot(qid, homeFirst)
    if not m then return end
    m, x, y = ZoneSpot(qid, m, x, y)
    return RealZone(qid, m, x, y, homeFirst)
end

-- Click an unfinished quest's tracker icon: a waypoint to the quest's area
-- on the map (the game's quest marker) and directions there; if no area is
-- known, which zone it's in (user Nov 27, approved as described).
function AetherLedger_GoToQuest(qid)
    qid = tonumber(qid)
    if not qid then return false end
    local db = Settings()
    if db.turnInDirections == false then return false end
    local Q = C_QuestLog
    if not Q then return false end
    local map, x, y = TurnInSpot(qid, true)
    local title = Q.GetTitleForQuestID and Q.GetTitleForQuestID(qid)
    if not map then
        local z = AetherLedger_Zones and AetherLedger_Zones[qid]
        local zone = z and z[1] ~= 0 and z[1]
        local info = zone and C_Map and C_Map.GetMapInfo and C_Map.GetMapInfo(zone)
        if info and info.name then
            print(PREFIX .. "no exact spot known for " .. (title or "this quest") .. "; it's in " .. info.name .. ".")
        else
            print(PREFIX .. "no location known for " .. (title or "this quest") .. ".")
        end
        return false
    end
    local label = "Quest: " .. (title or "quest")
    local dest = { name = label, map = map, x = x, y = y, qid = qid, objective = true }
    QuestMarkersOff()
    PlaceWaypoint(map, x, y, label)
    if AetherLedger_Travel and AetherLedger_Travel.Start then AetherLedger_Travel.Start(dest) end
    return true
end

-- On the way to a quest's objective and one gets done: if the next one is
-- somewhere else, the waypoint and directions go there (Ledger 1.27.2).
local reaim = CreateFrame("Frame")
pcall(reaim.RegisterEvent, reaim, "QUEST_LOG_UPDATE")
local reaimSoon
reaim:SetScript("OnEvent", function()
    if reaimSoon then return end
    reaimSoon = true
    C_Timer.After(1, function()
        reaimSoon = nil
        local T = AetherLedger_Travel
        local d = T and T.Current and T.Current()
        if not (d and d.objective and d.qid and d.map) then return end
        local m, x, y, what = ObjectiveSpot(d.qid)
        if not m then return end
        if m == d.map and math.abs(x - (d.x or 0)) < 0.03 and math.abs(y - (d.y or 0)) < 0.03 then return end
        local info = C_Map and C_Map.GetMapInfo and C_Map.GetMapInfo(m)
        print(PREFIX .. "next: " .. what .. (info and info.name and (" in " .. info.name) or "") .. ". Directions updated.")
        AetherLedger_GoToQuest(d.qid)
    end)
end)

function AetherLedger_GoToTurnIn(qid)
    qid = tonumber(qid)
    if not qid then return false end
    local db = Settings()
    if db.turnInDirections == false then return false end
    local Q = C_QuestLog
    if not Q then return false end
    local map, x, y = TurnInSpot(qid)
    if not map then
        local z = AetherLedger_Zones and AetherLedger_Zones[qid]
        local zone = z and z[2] ~= 0 and z[2]
        local info = zone and C_Map and C_Map.GetMapInfo and C_Map.GetMapInfo(zone)
        if info and info.name then
            print(PREFIX .. "no exact turn-in spot known; this quest is handed in in " .. info.name .. ".")
        else
            print(PREFIX .. "no turn-in location known for this quest.")
        end
        return false
    end
    local title = Q.GetTitleForQuestID and Q.GetTitleForQuestID(qid)
    local where = Q.GetNextWaypointText and select(2, pcall(Q.GetNextWaypointText, qid))
    if type(where) ~= "string" or where == "" or (issecretvalue and issecretvalue(where)) then where = nil end
    local dest = { name = where or ("Turn in: " .. (title or "quest")), map = map, x = x, y = y, qid = qid }
    QuestMarkersOff()
    PlaceWaypoint(map, x, y, "Turn in: " .. (title or "quest"))
    if AetherLedger_Travel and AetherLedger_Travel.Start then AetherLedger_Travel.Start(dest) end
    return true
end

-- Picking a quest does the same wherever you pick it (user Dec 18 04:30:
-- "selecting the quest in the world map should have the same effect as
-- selecting it in the tracker (directions)"): ready to hand in, directions
-- to the turn-in; otherwise to the quest's area. Once per pick: the
-- tracker's click and the follow hook below can both fire for one click.
local lastPick = {}
function AetherLedger_FollowQuest(qid)
    qid = tonumber(qid)
    if not qid or qid <= 0 then return false end
    local now = GetTime and GetTime() or 0
    if lastPick.id == qid and now - (lastPick.t or -9) < 0.5 then return false end
    lastPick.id, lastPick.t = qid, now
    -- your selected quest from now on: on the tracker in every zone (Dec 25)
    if AetherLedger_Tracker and AetherLedger_Tracker.Select then pcall(AetherLedger_Tracker.Select, qid) end
    local Q = C_QuestLog
    local ready = Q and ((Q.ReadyForTurnIn and Q.ReadyForTurnIn(qid)) or (Q.IsComplete and Q.IsComplete(qid)))
    if ready then return AetherLedger_GoToTurnIn(qid) end
    return AetherLedger_GoToQuest(qid)
end
-- The world map (its pins and its quest list) makes the quest you pick the
-- one you follow. Follow that too, but only while the map is open: the
-- game also picks a quest to follow on its own (when you accept one), and
-- that mustn't start directions.
local function MapPick(qid)
    local map = _G.WorldMapFrame
    if not (map and map.IsShown and map:IsShown()) then return end
    if type(qid) ~= "number" or (issecretvalue and issecretvalue(qid)) then return end
    pcall(AetherLedger_FollowQuest, qid)
end
AetherLedger_MapPick = MapPick     -- for tests
if hooksecurefunc and C_SuperTrack and C_SuperTrack.SetSuperTrackedQuestID then
    pcall(hooksecurefunc, C_SuperTrack, "SetSuperTrackedQuestID", MapPick)
end

-- Ledger's windows remember where you drag them (top-left corner, per window).
function AetherLedger_SavePos(frame, key)
    local db = Settings()
    db.windowPos = db.windowPos or {}
    local left, top = frame:GetLeft(), frame:GetTop()
    if left and top then db.windowPos[key] = { left, top } end
end

local function SavedPos(frame, key)
    local pos = key and Settings().windowPos and Settings().windowPos[key]
    if not pos then return false end
    frame:ClearAllPoints()
    frame:SetPoint("TOPLEFT", UIParent, "BOTTOMLEFT", pos[1], pos[2])
    return true
end
AetherLedger_SavedPos = SavedPos

-- Where you last dragged it; if you never have, beside AetherHub when that's
-- showing (so neither covers the other), or else its usual spot.
function AetherLedger_PlaceBeside(frame, defaultPoint, key)
    if SavedPos(frame, key) then return end
    frame:ClearAllPoints()
    local hubFrame = AetherHubFrame
    if hubFrame and hubFrame:IsShown() then
        local right = (UIParent:GetRight() or 0) - (hubFrame:GetRight() or 0)
        if right > frame:GetWidth() + 16 then
            frame:SetPoint("TOPLEFT", hubFrame, "TOPRIGHT", 8, 0)
        else
            frame:SetPoint("TOPRIGHT", hubFrame, "TOPLEFT", -8, 0)
        end
    else
        frame:SetPoint(unpack(defaultPoint))
    end
end

local function LayoutNotice()
    local y = -36 - (notice.text:GetText() ~= "" and (notice.text:GetStringHeight() + 10) or 0)
    if notice.steps and notice.steps:IsShown() then
        notice.steps:ClearAllPoints()
        notice.steps:SetPoint("TOPLEFT", notice, "TOPLEFT", 12, y - 2)
        notice.steps:SetPoint("RIGHT", notice, "RIGHT", -12, 0)
        y = y - 2 - (notice.stepsHeight or 0) - 8
    end
    if notice.text2:IsShown() then
        notice.text2:ClearAllPoints()
        notice.text2:SetPoint("TOPLEFT", notice, "TOPLEFT", 12, y)
        notice.text2:SetPoint("RIGHT", notice, "RIGHT", -12, 0)
        y = y - notice.text2:GetStringHeight() - 8
    end
    for _, row in ipairs(notice.rows) do
        if row.action then
            if row.headText then
                row.head:ClearAllPoints()
                row.head:SetPoint("TOPLEFT", notice, "TOPLEFT", 12, y)
                row.head:SetPoint("RIGHT", notice, "RIGHT", -12, 0)
                y = y - (row.head:GetStringHeight() or 12) - 6
            end
            local h = math.max(24, (row.text:GetStringHeight() or 12) + 6)    -- a long plan wraps to two lines
            row:SetHeight(h)
            row:ClearAllPoints()
            row:SetPoint("TOPLEFT", notice, "TOPLEFT", 12, y)
            row:SetPoint("RIGHT", notice, "RIGHT", -12, 0)
            y = y - h - 4
        end
    end
    notice:SetHeight(-y + 46)              -- room for the buttons at the bottom
end

-- The bottom row: Not now, Clean up (left), Show Route, Go to <hub> (right).
-- Each button is as wide as its words; if they don't all fit, the window
-- grows to fit them (user screenshot Nov 29 14:17: "Clean up" ran under
-- "Show Route" with a long hub name; four buttons need ~440 of the 390).
local NOTICE_W, BTN_GAP, BTN_PAD, BTN_MIN = 390, 6, 24, 80
function AetherLedger_LayoutNoticeButtons(n)
    local function Fit(b, minW, maxW)
        local fs = b.GetFontString and b:GetFontString()
        local w = fs and fs.GetStringWidth and fs:GetStringWidth() or 0
        w = math.min(math.max(w + BTN_PAD, minW), maxW or 260)
        b:SetWidth(w)
        b.aetherW = w
        return w
    end
    local left, right = { n.later }, {}
    if n.go:IsShown() then left[#left + 1] = n.go end
    right[#right + 1] = n.goRoute:IsShown() and n.goRoute or nil
    right[#right + 1] = n.show
    local total = 24
    for _, b in ipairs(left) do total = total + Fit(b, BTN_MIN) + BTN_GAP end
    for _, b in ipairs(right) do total = total + Fit(b, b == n.goRoute and 110 or BTN_MIN) + BTN_GAP end
    total = total - BTN_GAP + 12                   -- a little air between the two groups
    n:SetWidth(math.max(NOTICE_W, math.ceil(total)))
    local x = 12
    for _, b in ipairs(left) do
        b:ClearAllPoints(); b:SetPoint("BOTTOMLEFT", n, "BOTTOMLEFT", x, 10)
        x = x + b.aetherW + BTN_GAP
    end
    x = 12
    for _, b in ipairs(right) do
        b:ClearAllPoints(); b:SetPoint("BOTTOMRIGHT", n, "BOTTOMRIGHT", -x, 10)
        x = x + b.aetherW + BTN_GAP
    end
end

local function ShowNotice(lines, rows, cleanup, route, rowsHeader)
    if not notice then BuildNotice() end
    notice.go:SetShown(cleanup and true or false)
    notice.text:SetText(table.concat(lines, "\n\n"))
    notice.text2:SetText(rowsHeader or "")
    notice.text2:SetShown(rowsHeader ~= nil)
    for i, row in ipairs(notice.rows) do
        local z = rows and rows[i]
        row.action = z and z.action
        row.tip = z and z.tip
        row.stop = z and z.stop
        row.qid = z and z.qid
        row.headText = z and z.head
        row.head:SetText(row.headText or "")
        row.head:SetShown(row.headText ~= nil)
        if z then
            row.text:SetText(z.text)
            row.go:SetText(z.button or "Go")
            row:Show()
        else
            row:Hide()
        end
    end
    -- the route and its Go button (first stop away from you)
    local goStop
    for i, stop in ipairs(route or {}) do if not stop.here then goStop = i; break end end
    if notice.steps then
        notice.steps:SetShown(route ~= nil)
        if route then notice.stepsHeight = notice.steps:SetRoute(route) end
    end
    notice.goStop = goStop
    notice.goRoute:SetShown(goStop ~= nil)
    if goStop then notice.goRoute:SetText("Go to " .. route[goStop].name) end
    AetherLedger_LayoutNoticeButtons(notice)
    AetherLedger_PlaceBeside(notice, { "TOP", UIParent, "TOP", 0, -140 }, "notice")
    notice:Show()
    notice:Raise()                       -- new suggestions come to the front once
    LayoutNotice()
    C_Timer.After(0, LayoutNotice)       -- again once the text has wrapped to its real height
end

-- Runs a check and shows the window when there's something new to say:
-- your quest route (once per next hub and level), a profession ready for its next
-- rank, or class/profession quests you haven't been told about.
-- force: say it even if it was already said.
-- Class quests you haven't picked up come back now and then (user, Dec 29
-- 07:43: "let's have it repeat occasionally if the quest is not completed";
-- Mousse's Call of Earth popped up once at level 4, among the Camping 101
-- quests, and was never said again). At each new level, or after EVERY
-- seconds, until it's in your log, you're done with it, or you right-click Go.
-- db.again[character][quest] = { t = when, l = your level then, stop = true }
local REMIND = { EVERY = 2 * 60 * 60, ABOVE = 3 }
function REMIND.Now() return (GetServerTime and GetServerTime()) or (time and time()) or 0 end
-- A quest line's name and lowest level: Call of Fire is "go and see him" at
-- 10, his own quest at 11, and more at 12 and 13, all one name. (Gakin's
-- Summons at 10 and at 20 are two: a step is 3 levels at most.)
function REMIND.Key(d)
    if d[KIND] ~= "c" then return d[NAME] .. ":" .. tostring(d[LEVEL]) end
    if not REMIND.levels then
        REMIND.levels = {}
        for _, q in pairs(DATA) do
            if q[KIND] == "c" then
                local t = REMIND.levels[q[NAME]] or {}
                REMIND.levels[q[NAME]] = t
                t[q[LEVEL]] = true
            end
        end
    end
    local low, t = d[LEVEL], REMIND.levels[d[NAME]] or {}
    local step = 1
    while step <= 3 do
        if t[low - step] then low, step = low - step, 1 else step = step + 1 end
    end
    return d[NAME] .. ":" .. tostring(low)
end
function REMIND.Book()
    local db, key = Settings(), CharKey()
    db.again = db.again or {}
    db.again[key] = db.again[key] or {}
    return db.again[key]
end
-- How far its giver is, for picking between a quest's versions.
function REMIND.Far(d)
    local here = C_Map and C_Map.GetBestMapForUnit and C_Map.GetBestMapForUnit("player")
    if here == d[MAP] then return 0 end
    local pos = here and C_Map.GetPlayerMapPosition and C_Map.GetPlayerMapPosition(here, "player")
    if not (pos and C_Map.GetWorldPosFromMapPos and CreateVector2D) then return 1e9 end
    local x, y = pos:GetXY()
    local ok, land, a = pcall(C_Map.GetWorldPosFromMapPos, here, CreateVector2D(x, y))
    local ok2, land2, b = pcall(C_Map.GetWorldPosFromMapPos, d[MAP], CreateVector2D(d[X] / 100, d[Y] / 100))
    if not (ok and ok2 and a and b) then return 1e9 end
    return land == land2 and math.sqrt((a.x - b.x) ^ 2 + (a.y - b.y) ^ 2) or 1e8
end
-- One of each: the same quest from another town's giver is one quest.
function REMIND.OneEach(ids)
    local out, at = {}, {}
    for _, id in ipairs(ids) do
        local k = REMIND.Key(DATA[id])
        if not at[k] then out[#out + 1] = id; at[k] = #out
        elseif REMIND.Far(DATA[id]) < REMIND.Far(DATA[out[at[k]]]) then out[at[k]] = id end
    end
    return out
end
-- Told about it before, or about its version in another town?
function REMIND.Told(id, told)
    if told["q:" .. id] then return true end
    for _, other in ipairs(DATA[id][KIND] == "c" and DATA[id][NOT_WITH] or {}) do if told["q:" .. other] then return true end end
    return false
end
function REMIND.Due(id, level)
    local d = DATA[id]
    if d[KIND] ~= "c" or d[LEVEL] > level + REMIND.ABOVE then return false end
    local was = REMIND.Book()[REMIND.Key(d)]
    return not was or (not was.stop and not (was.t == REMIND.Now() and was.l == level) and (level > was.l or REMIND.Now() - was.t >= REMIND.EVERY))
end
function REMIND.Said(id, level, fresh)           -- fresh: its next part just opened
    if DATA[id][KIND] ~= "c" then return end
    local book, k = REMIND.Book(), REMIND.Key(DATA[id])
    book[k] = { t = REMIND.Now(), l = level, stop = not fresh and book[k] and book[k].stop or nil }
end
function REMIND.Stop(id)
    REMIND.Said(id, 0); REMIND.Book()[REMIND.Key(DATA[id])].stop = true
    REMIND.Lines()
end
-- You took a quest the window offers: its row goes, and the window with it
-- if that was all it had to say.
function REMIND.Taken()
    if not (notice and notice:IsShown()) then return end
    local gone, left, head = false, 0, nil
    for _, row in ipairs(notice.rows) do
        if row.qid and row.action and InLog(row.qid) then
            head = head or row.headText
            row.action, row.stop, row.qid, row.headText, gone = nil, nil, nil, nil, true
            row.head:SetText(""); row.head:Hide(); row:Hide()
        elseif row.action then
            left = left + 1
            if head and not row.headText then
                row.headText = head
                row.head:SetText(head); row.head:Show()
            end
            head = nil
        end
    end
    if not gone then return end
    if left == 0 and (notice.text:GetText() or "") == "" and not notice.goRoute:IsShown() then notice:Hide() else LayoutNotice() end
end
-- Talking to someone: the next part of a quest is often theirs, right there.
function REMIND.Talking()
    for _, name in ipairs({ "QuestFrame", "GossipFrame" }) do
        local w = _G[name]
        if w and w.IsShown and w:IsShown() then return true end
    end
    return false
end
-- The same quests for the lines under the tracker (user, Dec 29 07:46: "I see
-- fishing on the tracker, but not the class quest"). Worked out with each
-- check, not on every redraw.
REMIND.lines, REMIND.sig = {}, ""
function REMIND.Lines()
    local ids, out, sig = {}, {}, ""
    local book, level = REMIND.Book(), lastReport and lastReport.level or 0
    for _, id in ipairs(lastReport and lastReport.special or {}) do
        local d = DATA[id]
        local was = book[REMIND.Key(d)]
        if d[KIND] == "c" and d[LEVEL] <= level + REMIND.ABOVE and not (was and was.stop) then ids[#ids + 1] = id end
    end
    for _, id in ipairs(REMIND.OneEach(ids)) do
        local d = DATA[id]
        out[#out + 1] = { id = id, name = d[NAME], level = d[LEVEL], giver = d[GIVER], map = d[MAP], x = d[X] / 100, y = d[Y] / 100 }
        sig = sig .. id .. " "
    end
    REMIND.lines = out
    if sig ~= REMIND.sig then
        REMIND.sig = sig
        if AetherLedger_TrackerRepaint then pcall(AetherLedger_TrackerRepaint) end
    end
end

local checkErrorSaid = false
local suggestHeld        -- a suggestion waiting for your directions to end
local function Suggest(force, level, picked)
    local db = Settings()
    if not force and IsInInstance and IsInInstance() then return end
    -- The zone list is worked out every time, popup or not: it used to run
    -- only for the popup, so with suggestions off the Hub kept showing the
    -- same three zones (user Nov 27).
    local ok, report = pcall(Check, level)
    if not ok then
        if force or not checkErrorSaid then
            checkErrorSaid = true
            print(PREFIX .. "couldn't check zones: " .. tostring(report))
        end
        return
    end
    pcall(REMIND.Lines)
    if not force and db.suggest == false then return end
    -- Sticky (user, Dec 4 14:58): while you follow directions, no new
    -- suggestion pops up (passing through zones on the way used to bring
    -- one for a different zone). Held until you arrive or close them.
    if not force and AetherLedger_Travel and AetherLedger_Travel.DestMap and AetherLedger_Travel.DestMap() then
        suggestHeld = level or true
        return
    end
    local key = CharKey()
    db.told = db.told or {}
    local told = db.told[key] or {}
    db.told[key] = told
    local lines = {}

    local rows
    -- The quest route (hub to hub, Nov 28; it replaced "Pick a zone"): offered
    -- when the hub you're at is nearly done, once per next hub and level.
    local route = lastRoute
    local routeHeader
    local optionRows = {}
    local P = AetherLedger_Planner
    -- Plans (user, Dec 8 16:34): when your zone is used up you get a few to
    -- pick from, fastest leveling first (travel not counted), any continent.
    -- Once you pick one, passing through zones brings no route popup until
    -- that plan runs out. Show Route (force) lists them again to switch.
    local function AddOptions(head)
        for i, o in ipairs(route and route.options or {}) do
            optionRows[#optionRows + 1] = { head = (i == 1) and head or nil, button = "Pick",
                text = (P and P.OptionText and P.OptionText(o)) or o.name,
                tip = "Make " .. o.name .. " your plan: its quest stops, and no more zone suggestions until it runs out.",
                action = function() AetherLedger_API.PickPlan(o.map) end }
        end
    end
    if route and route[1] then
        local last = db.shown[key]
        local planName = MapName(route.planZone or route.zone)
        if force then
            -- "Your plan" only when the planner took it (Dec 17: a pick it
            -- dropped still said "Your plan: Ashenvale", your own zone)
            picked = picked and route.planned
            routeHeader = route.planned and ("Your plan: " .. planName .. ". Quest stops:") or "Your quest stops:"
            if not picked and route.options and #route.options > 1 then
                AddOptions(route.planned and "Switch to another plan:" or "Plans you can pick:")
            end
        elseif route.needsPick then
            local tag = tostring(report.current) .. ":" .. tostring(report.level)
            if not (last and last.pick == tag) then
                db.shown[key] = { pick = tag, level = report.level }
                routeHeader = (route.hereName and ("No suitable quests found in " .. route.hereName .. ". ") or "")
                    .. "Pick a plan (fastest leveling first, not counting the trip there). Until you do, the first one's stops are below."
                AddOptions("Plans:")
            end
        end
        -- a plan you picked (route.planned), or quests still in your zone:
        -- nothing pops up on a zone change
    elseif force then
        routeHeader = "No quests for your level nearby right now."
    end
    for _, item in ipairs(report.rankUps or {}) do
        -- too low a level to train it yet: only said when the cap is near, and
        -- again once you can
        local early = report.level < item.next.level
        local tag = "rank:" .. item.prof.key .. ":" .. item.prof.max .. (early and ":early" or "")
        if force or not told[tag] and (not early or item.next.full) then
            told[tag] = true
            lines[#lines + 1] = RankUpText(item, report.level)
        end
    end
    -- Class and profession quests: new ones once by themselves; all of them
    -- when you ask (Show Route Now, /ledger check), each with a Go button.
    local new, list, again = {}, nil, true
    -- Class quests always pop up, dungeon or not (user, Dec 8 18:45: "I
    -- still want a pop up for all class quests"); a dungeon one is marked.
    local before = {}
    for k in pairs(told) do before[k] = true end
    for _, id in ipairs(report.special or {}) do
        local tag = "q:" .. id .. (rankSoon[id] and ":soon" or "")      -- (told again once it opens)
        if not told[tag] and (rankSoon[id] or not REMIND.Told(id, before)) then new[#new + 1] = id; again = false; REMIND.Said(id, report.level, true)
        elseif REMIND.Due(id, report.level) then new[#new + 1] = id end
        told[tag] = true
    end
    list = REMIND.OneEach(force and report.special or new)
    for _, id in ipairs(list) do REMIND.Said(id, report.level) end
    pcall(REMIND.Lines)
    local specialRows, rowsHeader = {}, nil
    for i = 1, math.min(3, #list) do
        local q = SpecialInfo(list[i])
        if q then
            specialRows[#specialRows + 1] = { qid = q.id, text = string.format("[%d] %s (%s, %s)%s", q.level, q.name, q.what, q.place, q.soon and ("; " .. q.soon)
                or (q.level > report.level + 5) and string.format("; open now, but %d levels above you", q.level - report.level) or ""),
                tip = q.kind == "c" and "Click for directions. This comes back now and then until you pick the quest up; right-click to stop that." or nil,
                stop = q.kind == "c" and function() REMIND.Stop(q.id) end or nil,
                action = function() GoToQuest(q.id) end }
        end
    end
    if #list > 0 then
        local head = force and "Class and profession quests:" or again and (#list == 1 and "A class quest you haven't picked up yet:"
            or "Class quests you haven't picked up yet:") or (#list == 1 and "New class or profession quest:"
            or "New class and profession quests:")
        if #list > 3 then head = head:gsub(":$", "") .. " (" .. (#list - 3) .. " more on AetherHub's Quests & Mobs page):" end
        rowsHeader = head
    end

    -- Quests in your log that turned gray: mention each one once.
    local gray = {}
    if AetherLedger_Tracker and Wants("manageTracker") then
        for _, q in ipairs(AetherLedger_Tracker.Gray()) do
            if force or not told["gray:" .. tostring(q.id)] then gray[#gray + 1] = q.title end
            told["gray:" .. tostring(q.id)] = true
        end
    end
    if #gray > 0 then
        lines[#lines + 1] = (#gray == 1 and ("\"" .. gray[1] .. "\" has turned gray")
            or (#gray .. " quests have turned gray")) .. " (little XP now). Clean up lets you drop them."
    end

    if routeHeader then lines[#lines + 1] = routeHeader end
    rows = {}
    for _, r in ipairs(optionRows) do rows[#rows + 1] = r end
    for i, r in ipairs(specialRows) do
        if i == 1 then r.head = rowsHeader end
        rows[#rows + 1] = r
    end
    if #lines == 0 and #rows == 0 then return end
    ShowNotice(lines, #rows > 0 and rows or nil, #gray > 0, routeHeader and route and route[1] and route or nil, nil)
end

-- ==========================================
-- EVENTS
-- ==========================================

local f = CreateFrame("Frame")
local checkPending, checkLevel = false, nil
local waitingForCombat = false

local CheckSoon
CheckSoon = function(delay, level)
    if level then checkLevel = level end
    if checkPending then return end
    checkPending = true
    C_Timer.After(delay or 3, function()
        checkPending = false
        if InCombatLockdown() then waitingForCombat = true; return end
        if REMIND.Talking() then return CheckSoon(2) end
        local lvl = checkLevel
        checkLevel = nil
        Suggest(false, lvl)
    end)
end

AetherLedger_Suggest = function(force, level) return Suggest(force, level) end    -- for tests
AetherLedger_SuggestHeld = function() return suggestHeld ~= nil end
-- Directions ended (arrived, closed, or stopped): a held suggestion comes now.
AetherLedger_Travel = AetherLedger_Travel or {}       -- AetherLedger_Travel.lua loads after this file
do
    AetherLedger_Travel.OnEnd = function()
        if not suggestHeld then return end
        local level = suggestHeld ~= true and suggestHeld or nil
        suggestHeld = nil
        CheckSoon(4, level)
    end
end

for _, event in ipairs({ "PLAYER_LOGIN", "PLAYER_LOGOUT", "PLAYER_LEVEL_UP", "QUEST_TURNED_IN",
    "QUEST_ACCEPTED", "ZONE_CHANGED_NEW_AREA", "PLAYER_REGEN_ENABLED", "SKILL_LINES_CHANGED" }) do
    pcall(f.RegisterEvent, f, event)   -- an event this version doesn't know is skipped, not an error
end

f:SetScript("OnEvent", function(_, event, arg1)
    if event == "QUEST_ACCEPTED" or event == "QUEST_TURNED_IN" or event == "PLAYER_LEVEL_UP" then
        ForgetAvailable()               -- the continent map's white numbers count again
    end
    if event == "QUEST_ACCEPTED" then C_Timer.After(0.5, function() pcall(REMIND.Taken) end) end
    if event == "PLAYER_LOGIN" then
        Settings()
        C_Timer.After(3, function() pcall(SweepAtLogin) end)      -- Ledger's leftover stars (Dec 4)
        -- Give the server a moment to send quest data, then take a snapshot.
        C_Timer.After(10, function()
            pcall(Snapshot)
            LoadCompleted()
            CheckSoon(1)
        end)
    elseif event == "PLAYER_LOGOUT" then
        pcall(Snapshot, true)
    elseif event == "QUEST_TURNED_IN" then
        if completed and arg1 then completed[arg1] = true end
        CheckSoon(3)
    elseif event == "PLAYER_LEVEL_UP" then
        CheckSoon(3, arg1)   -- UnitLevel can lag behind the event
    elseif event == "PLAYER_REGEN_ENABLED" then
        if waitingForCombat then
            waitingForCombat = false
            CheckSoon(2)
        end
    elseif completed then   -- quest accepted, new zone
        CheckSoon(3)
    end
end)

-- ==========================================
-- SLASH COMMANDS
-- ==========================================

SLASH_AETHERLEDGER1 = "/ledger"
SLASH_AETHERLEDGER2 = "/aetherledger"
SlashCmdList["AETHERLEDGER"] = function(msg)
    local cmd = strlower(strtrim(msg or ""))
    if cmd == "" or cmd == "export" then
        local ok, data = pcall(Snapshot)
        if ok and data then
            print(PREFIX .. string.format("%d quests in your log, %d completed quests recorded.",
                #data.questLog, #data.completed))
            print("  Type /reload or log out to write the file:")
            print("  WTF\\Account\\<account>\\SavedVariables\\AetherLedger.lua")
        else
            print(PREFIX .. "export failed: " .. tostring(data))
        end
    elseif cmd == "pick" then
        if AetherLedger_ZonePick then AetherLedger_ZonePick() end
    elseif cmd == "turnin" or cmd == "turnin on" or cmd == "turnin off" then
        local on = AetherLedgerDB.turnInDirections ~= false
        if cmd == "turnin" then on = not on else on = (cmd == "turnin on") end
        AetherLedgerDB.turnInDirections = on
        print(PREFIX .. "click a finished quest's tracker icon for directions to turn in: " .. (on and "on" or "off"))
    elseif cmd == "hearth" or cmd == "hearth on" or cmd == "hearth off" then
        local on = AetherLedgerDB.hearth ~= false
        if cmd == "hearth" then on = not on else on = (cmd == "hearth on") end
        AetherLedgerDB.hearth = on
        print(PREFIX .. "suggest your Hearthstone in directions: " .. (on and "on" or "off"))
    elseif cmd == "solo" or cmd:match("^solo ") then
        -- Soloable dungeons (1.26.0): /ledger solo [on|off|margin <5-25>|show]
        local arg = strtrim(cmd:sub(5))
        local T, S = AetherLedger_Tracker, AetherLedger_Solo
        if arg == "on" or arg == "off" then
            AetherLedgerDB.soloDungeons = (arg == "on")
            if T and T.Refresh then T.Refresh() end
            if S and arg == "on" then S.Check(nil, false) end
            print(PREFIX .. "tell me when a dungeon gets soloable (and \"solo\" quests back on the tracker): " .. arg)
        elseif arg:match("^margin") then
            local n = tonumber(arg:match("(%d+)"))
            if n then
                AetherLedgerDB.soloMargin = math.max(5, math.min(25, math.floor(n)))
                if T and T.Refresh then T.Refresh() end
                if S then S.Check(nil, false) end
            end
            print(PREFIX .. "a dungeon counts as soloable " .. (T and T.SoloMargin and T.SoloMargin() or 15)
                .. " levels above its top level.")
        elseif arg == "show" then
            if not (S and S.ShowAgain()) then print(PREFIX .. "no dungeon is soloable for you yet.") end
        else
            print(PREFIX .. "dungeons you can solo now (" .. (T and T.SoloMargin and T.SoloMargin() or 15)
                .. " levels above their top level): " .. (S and S.ListText() or ""))
            print("  /ledger solo on | off | margin <5-25> | show")
        end
    elseif cmd == "dungeon" or cmd:match("^dungeon ") then
        -- Dungeon maps (1.27.0): /ledger dungeon [map|list|learn on|off | forget | show]
        local D = AetherLedger_Dungeon
        local what, onoff = cmd:match("^dungeon (%a+) (%a+)$")
        local KEYS = { map = "dungeonMap", list = "bossList", learn = "dungeonLearn" }
        local SAY = { map = "the dungeon map when you open the map in a dungeon",
                      list = "the boss checklist under the quest tracker",
                      learn = "learning where bosses are and which areas connect" }
        if what and KEYS[what] and (onoff == "on" or onoff == "off") then
            AetherLedgerDB[KEYS[what]] = (onoff == "on")
            if D then D.Refresh(); if what == "map" and WorldMapFrame and WorldMapFrame:IsShown() then D.Show(onoff == "on") end end
            print(PREFIX .. SAY[what] .. ": " .. onoff)
        elseif cmd == "dungeon forget" then
            if D then D.Forget() end
            print(PREFIX .. "forgot what your dungeon runs taught (boss areas, connections, kill order).")
        elseif cmd == "dungeon show" then
            if D and D.Current() then D.OpenMap() else print(PREFIX .. "no dungeon map here.") end
        else
            print(PREFIX .. "dungeon maps: map " .. ((AetherLedgerDB.dungeonMap ~= false) and "on" or "off")
                .. ", checklist " .. ((AetherLedgerDB.bossList ~= false) and "on" or "off")
                .. ", learning " .. ((AetherLedgerDB.dungeonLearn ~= false) and "on" or "off"))
            print("  /ledger dungeon map on|off | list on|off | learn on|off | forget | show")
        end
    elseif cmd == "rewards" or cmd == "rewards on" or cmd == "rewards off" then
        if AetherLedger_Rewards then
            local on = AetherLedger_Rewards.Toggle(cmd == "rewards on" or (cmd == "rewards" and not AetherLedger_Rewards.On()))
            print(PREFIX .. "a quest's rewards when you point at it in the tracker: " .. (on and "on" or "off"))
        end
    elseif cmd == "markers" or cmd == "markers on" or cmd == "markers off" then
        local on = AetherLedgerDB.routeMarkers ~= false
        if cmd == "markers" then on = not on else on = (cmd == "markers on") end
        AetherLedgerDB.routeMarkers = on
        PushMarkers()
        print(PREFIX .. "numbered markers on your next quest hubs: " .. (on and "on" or "off"))
    elseif cmd == "gates" or cmd == "gates on" or cmd == "gates off" then
        local on = AetherLedgerDB.gates ~= false
        if cmd == "gates" then on = not on else on = (cmd == "gates on") end
        AetherLedgerDB.gates = on
        print(PREFIX .. "gates on the map where your trip enters and leaves a zone: " .. (on and "on" or "off"))
    elseif cmd == "exits" or cmd == "exits on" or cmd == "exits off" then
        local on = AetherLedgerDB.exits ~= false
        if cmd == "exits" then on = not on else on = (cmd == "exits on") end
        AetherLedgerDB.exits = on
        print(PREFIX .. "small gates at every way out of a zone: " .. (on and "on" or "off"))
    elseif cmd == "crossings" or cmd == "crossings forget" then
        -- zone crossings you've walked (Dec 4): the directions use them first
        local T = AetherLedger_Travel
        if not (T and T.CrossingsInfo) then return end
        if cmd == "crossings forget" then
            T.ForgetCrossings()
            print(PREFIX .. "forgot the zone crossings you've walked; the directions use the built-in ones again.")
            return
        end
        local n, list = T.CrossingsInfo()
        print(PREFIX .. n .. " zone crossings recorded as you walked (the directions use these first).")
        local function Name(m) local i = C_Map.GetMapInfo and C_Map.GetMapInfo(m); return i and i.name or tostring(m) end
        for i = math.max(1, n - 9), n do
            local c = list[i]
            print(string.format("  %s %.1f, %.1f  <->  %s %.1f, %.1f%s", Name(c[1]), c[2], c[3], Name(c[4]), c[5], c[6],
                (c[7] or 1) > 1 and ("  (" .. c[7] .. " times)") or ""))
        end
        if n > 10 then print("  (the last 10 shown)") end
        print("  /ledger crossings forget  clears them.")
    elseif cmd == "defaults" then
        -- Ledger's own switches (the suggestion interests live in AetherHub)
        AetherLedgerDB.suggest = true
        AetherLedgerDB.routeMarkers = nil
        AetherLedgerDB.gates = nil
        AetherLedgerDB.exits = nil
        AetherLedgerDB.routeOrder = nil
        AetherLedgerDB.rewardCard = nil
        AetherLedgerDB.turnInDirections = nil
        AetherLedgerDB.hearth = nil
        AetherLedgerDB.cleanupNearFull = nil
        AetherLedgerDB.tooltipSpot = nil
        AetherLedgerDB.learnNotice = nil
        AetherLedgerDB.dungeonMap = nil
        AetherLedgerDB.bossList = nil
        AetherLedgerDB.dungeonLearn = nil
        print(PREFIX .. "settings back to their defaults.")
    elseif cmd == "order nearest" or cmd == "order most" then
        AetherLedger_API.SetOrder(cmd == "order most" and "most" or "nearest")
        print(PREFIX .. "quest stops: " .. (cmd == "order most" and "most quests first" or "nearest first"))
    elseif cmd == "status" then
        print(PREFIX .. Status())
    elseif cmd == "zones" then
        pcall(Check)
        for line in Report():gmatch("[^\n]+") do print(line) end
    elseif cmd == "check" or cmd == "plan" then
        Suggest(true)
    elseif cmd == "plan clear" then
        SetPlan(nil); replanAsked = true; pcall(Check)
        print(PREFIX .. "no plan picked: your quest stops follow your zone again.")
    elseif cmd == "dir" or cmd == "directions" then
        AetherLedger_API.Directions()
    elseif cmd == "cleanup auto on" or cmd == "cleanup auto off" or cmd == "cleanup auto" then
        local on = AetherLedgerDB.cleanupNearFull ~= false
        if cmd == "cleanup auto" then on = not on else on = (cmd == "cleanup auto on") end
        if on then AetherLedgerDB.cleanupNearFull = nil else AetherLedgerDB.cleanupNearFull = false end
        print(PREFIX .. "open the cleanup window by itself when your quest log is nearly full: " .. (on and "on" or "off"))
    elseif cmd == "cleanup" then
        if AetherLedger_Tracker then AetherLedger_Tracker.ShowCleanup() end
    elseif cmd == "tracker" then
        if AetherLedger_Tracker then AetherLedger_Tracker.Explain() end
    elseif cmd == "sort" then
        if AetherLedger_Tracker then AetherLedger_Tracker.Apply() end
    elseif cmd == "tooltip" then
        if AetherLedger_TooltipSpot then
            local on = AetherLedger_TooltipSpot.Toggle()
            print(PREFIX .. (on and "tooltips go left of the meter |cff33dd66on|r"
                or "tooltips go left of the meter |cffff5555off|r (the game's usual spot)"))
        end
    elseif cmd == "trainers" or cmd == "trainers show" or cmd == "trainers test" then
        local TR = AetherLedger_Trainers
        if not TR then return end
        if cmd == "trainers show" then
            local n = TR.Unhide()
            print(PREFIX .. (n > 0 and "the trainer reminders you hid are back." or "you haven't hidden any trainer reminders."))
        elseif cmd == "trainers test" then
            TR.Test(); print(PREFIX .. "an example under your quest tracker for 30 seconds.")
        else for _, line in ipairs(TR.Report()) do print(PREFIX .. line) end end
    elseif cmd == "learned" then
        if AetherLedger_Learn then for _, line in ipairs(AetherLedger_Learn.Lines()) do print(line) end end
    elseif cmd == "learnchat" or cmd == "learnchat on" or cmd == "learnchat off" then
        local db = Settings()
        local on = db.learnNotice ~= false
        if cmd == "learnchat" then on = not on else on = (cmd == "learnchat on") end
        if on then db.learnNotice = nil else db.learnNotice = false end   -- ("x and false or nil" is always nil)
        print(PREFIX .. "a chat line for each newly learned quest " .. (on and "|cff33dd66on|r" or "|cffff5555off|r"))
    elseif cmd == "clearlearned" then
        if AetherLedger_Learn then
            AetherLedger_Learn.Clear()
            print(PREFIX .. "learned quests forgotten (built-in quest data stays).")
        end
    elseif cmd == "resetwindows" then
        Settings().windowPos = nil
        print(PREFIX .. "Ledger's windows will open in their usual spots again.")
    elseif cmd == "go" then
        local route = AetherLedger_API.Route()
        local goStop
        for i, stop in ipairs(route or {}) do if not stop.here then goStop = i; break end end
        if goStop then AetherLedger_API.GoStop(goStop) else AetherLedger_API.GoBest() end
    elseif cmd == "route" then
        local route, err = AetherLedger_API.PlanAgain()
        if err then print(PREFIX .. "couldn't plan a route: " .. tostring(err)) end
        if not route or not route[1] then print(PREFIX .. "no quests for your level nearby right now.") end
        for i, stop in ipairs(route or {}) do
            local P = AetherLedger_Planner
            print(string.format("  %d. %s: %s (%s)%s - %d quests, %d elite, %d to turn in, %s; %s %s", i, P.Tag(route, i),
                stop.name, stop.zone or "?", stop.here and ", you're here" or "", stop.quests, stop.elite, stop.ready,
                P.LevelsText(stop.levels), stop.words or "here", stop.here and "" or P.MinutesText(stop.travel or 0)))
        end
    elseif cmd == "stop" then
        if AetherLedger_Travel then AetherLedger_Travel.Stop() end
    elseif cmd == "suggest" or cmd == "suggest on" or cmd == "suggest off" then
        local db = Settings()
        if cmd == "suggest" then db.suggest = not db.suggest else db.suggest = (cmd == "suggest on") end
        print(PREFIX .. "zone suggestions " .. (db.suggest and "|cff33dd66on|r" or "|cffff5555off|r"))
    else
        print(PREFIX .. "records your quest log and completed quests.")
        print("  /ledger           record now (then /reload or log out to save the file)")
        print("  /ledger status    when this character was last recorded")
        print("  /ledger zones     the best zones for you right now, and their quests")
        print("  /ledger check     check now and show the suggestion window")
        print("  /ledger plan      your plan and the plans you can pick (plan clear: none)")
        print("  /ledger dir       bring back the directions window")
        print("  /ledger route     your quest route: the next three hubs")
        print("  /ledger go        directions to the next hub on your route (/ledger stop ends them)")
        print("  /ledger crossings zone crossings you've walked (/ledger crossings forget clears them)")
        print("  /ledger suggest   turn zone suggestions on or off")
        print("  /ledger cleanup   gray quests, and green ones that lead nowhere, you could drop; /ledger sort re-sorts the quest tracker")
        print("  /ledger cleanup auto   open it by itself when your quest log is nearly full, on or off")
        print("  /ledger tracker   why each quest is or isn't on the tracker")
        print("  /ledger tooltip   tooltips left of the meter, or back in the corner")
        print("  /ledger turnin    click a finished quest's tracker icon for directions to turn in, on or off")
        print("  /ledger hearth    suggest your Hearthstone in directions (a second route to pick), on or off")
        print("  /ledger markers   numbered markers on your next three quest hubs (map and minimap), on or off")
        print("  /ledger gates     gates on the map where your trip enters and leaves a zone, on or off")
        print("  /ledger exits     small gates at every way out of a zone, trip or not, on or off")
        print("  /ledger rewards   a quest's rewards when you point at it in the tracker, on or off")
        print("  /ledger dungeon   dungeon maps and the boss checklist: map, list, learn on|off, forget, show")
        print("  /ledger learned   quests learned by your characters (missing from Ledger's data)")
        print("  /ledger clearlearned   forget the learned quests")
        print("  /ledger learnchat a chat line for each newly learned quest, on or off")
        print("  /ledger defaults  Ledger's switches back to their defaults")
        print("  /ledger resetwindows   put Ledger's windows back in their usual spots")
    end
end

-- Does a quest's objective line name a zone other than the one it came from?
-- ("Find Raene Wolfrunner in Ashenvale." for a quest from Auberdine.) Then
-- it's handed in there, not back at its giver. User, Dec 1 05:01: the route
-- said Auberdine had "2 to turn in" for two such quests. Cached per quest.
local elsewhere = {}
local zoneNames
local function ZoneNames()
    if zoneNames then return zoneNames end
    zoneNames = {}
    pcall(function()
        for _, cont in ipairs({ 1414, 1415 }) do       -- Kalimdor, Eastern Kingdoms
            for _, z in ipairs(C_Map.GetMapChildrenInfo(cont, 3) or {}) do
                if z.name and #z.name > 3 then zoneNames[#zoneNames + 1] = { z.mapID, z.name } end
            end
        end
    end)
    return zoneNames
end
local function ObjectiveText(index)
    local text
    pcall(function()
        if not (index and SelectQuestLogEntry and GetQuestLogQuestText) or Fighting() then return end
        local prev = GetQuestLogSelection and GetQuestLogSelection()
        SelectQuestLogEntry(index)
        local _, obj = GetQuestLogQuestText()
        text = obj
        if prev then SelectQuestLogEntry(prev) end
    end)
    return text
end
local function TurnElsewhere(id, fromMap, index)
    if elsewhere[id] ~= nil then return elsewhere[id] end
    local text = ObjectiveText(index)
    if not text or text == "" then return false end   -- not read yet: ask again next time
    local from = fromMap and MapName(fromMap)
    local found = false
    for _, z in ipairs(ZoneNames()) do
        if z[1] ~= fromMap and z[2] ~= from and text:find(z[2], 1, true) then found = z[1]; break end
    end
    elsewhere[id] = found
    return found
end

-- For the quest route planner (AetherLedger_Planner.lua).
AetherLedger_Internal = {
    DATA = DATA, F = { NAME = NAME, REQ = REQ, LEVEL = LEVEL, MAP = MAP, X = X, Y = Y, GIVER = GIVER, KIND = KIND,
                       TOP = TOP, LEN = LEN, PRE_ANY = PRE_ANY, PRE_ALL = PRE_ALL },
    BAND_LOW = BAND_LOW, BAND_HIGH = BAND_HIGH,
    Available = Available, LogQuests = LogQuests, Me = Me, CurrentZone = CurrentZone, MapName = MapName,
    TurnElsewhere = TurnElsewhere,
    Ready = function() if not completed then LoadCompleted() end end,
    PREFIX = PREFIX,
}

-- Where quest markers sit on a map: givers with a quest you can take (the
-- "!"), hand-ins of finished quests (the "?"), and the log's own map
-- markers. For AetherPathfinder, which moves its NPC icons off them (user,
-- Dec 9 08:33) and marks the NPC with your quest in a pile's list.
-- { x, y, kind } 0-1 on mapID, kind "!" (a quest to take), "?" (one to hand
-- in), or nil (the log's markers); kept a few seconds per map.
local markCache = {}
local function QuestMarks(mapID)
    if not mapID then return {} end
    local now = GetTime and GetTime() or 0
    local c = markCache[mapID]
    if c and now - c.at < 5 then return c.list end
    local list = {}
    pcall(function()
        if not completed then LoadCompleted() end
        local level = UnitLevel("player")
        local raceID, classID, side = Me()
        local log = LogQuests()
        local green = 5                 -- gray ("trivial") quests show no "!" by default
        for _, f in ipairs({ UnitQuestTrivialLevelRange, GetQuestGreenRange }) do
            local ok, n = pcall(f, "player")
            if ok and type(n) == "number" and n > 0 then green = n; break end
        end
        for id, d in pairs(DATA) do
            if d[MAP] == mapID and Available(id, d, level, raceID, classID, side, log, green, 99) then
                list[#list + 1] = { x = d[X] / 100, y = d[Y] / 100, kind = "!" }
            end
        end
        for id, q in pairs(log) do
            local p = q.complete and AetherLedger_Plan and AetherLedger_Plan[id]
            if p and p[5] == mapID and p[6] then list[#list + 1] = { x = p[6] / 100, y = p[7] / 100, kind = "?" } end
        end
        local Q = C_QuestLog
        if Q and Q.GetQuestsOnMap then
            local ok, on = pcall(Q.GetQuestsOnMap, mapID)
            if ok and type(on) == "table" then
                for _, m in ipairs(on) do
                    if type(m.x) == "number" and type(m.y) == "number" and not (issecretvalue and issecretvalue(m.x)) then
                        list[#list + 1] = { x = m.x, y = m.y }
                    end
                end
            end
        end
    end)
    markCache[mapID] = { at = now, list = list }
    return list
end

AetherLedger_API = {
    QuestMarks = function(mapID) return QuestMarks(mapID) end,
    Snapshot = function() return Snapshot() end,
    SnapshotAtLogout = function() return Snapshot(true) end,
    Status = Status,
    Report = Report,
    HubReport = function() return Report(true) end,
    Cleanup = function() if AetherLedger_Tracker then AetherLedger_Tracker.ShowCleanup() end end,
    SortTracker = function() if AetherLedger_Tracker then AetherLedger_Tracker.Apply() end end,
    Check = function() Suggest(true) end,
    Refresh = function() pcall(Check) end,
    Options = function()
        -- fresh when the Hub opens after a level-up or a new zone
        if not lastReport or lastReport.level ~= UnitLevel("player") or lastReport.current ~= CurrentZone() then
            pcall(Check)
        end
        local list = {}
        for i, z in ipairs(Options()) do
            list[i] = { label = ZoneShort(z), here = (lastReport and z.map == lastReport.current) }
        end
        return list
    end,
    Selected = function() return selected end,
    Select = function(i) selected = i end,
    GoOption = function(i)
        local z = Options()[i]
        if z then GoTo(z) end
    end,
    GoBest = function()
        if not lastReport then pcall(Check) end
        local z = lastReport and (lastReport.suggest or lastReport.zones[1])
        if z then GoTo(z) else print(PREFIX .. "no zone to go to right now.") end
    end,
    Suggesting = function() return Settings().suggest ~= false end,
    -- The quest route (Hub "Your route"): up to three stops.
    Route = function()
        if not lastRoute or lastRoute.level ~= UnitLevel("player") or lastRoute.zone ~= CurrentZone() then
            pcall(Check)
        end
        return lastRoute, routeError
    end,
    PlanAgain = function() replanAsked = true; markersHiddenIn = nil; markersOff = false; pcall(Check); return lastRoute end,
    -- Plans (Dec 8): pick one (its stops, no zone popups until it runs out).
    PickPlan = function(map)
        SetPlan(map)
        replanAsked = true; markersHiddenIn = nil; markersOff = false
        Suggest(true, nil, true)
        if ChosenPlan() ~= map then         -- the planner dropped it: say so
            print(PREFIX .. MapName(map) .. " has no quests for you right now, so it can't be your plan.")
        end
        return lastRoute
    end,
    Plan = function() return ChosenPlan() end,
    -- No plan: the stops follow your zone again (Hub "No plan", Dec 10).
    ClearPlan = function()
        SetPlan(nil); replanAsked = true; pcall(Check)
        return lastRoute
    end,
    -- Waypoint and directions to a zone's main quest giver, without making
    -- it your plan (the tracker's "which zone?" window, Dec 10).
    GoZone = function(map)
        if not lastReport then pcall(Check) end
        for _, z in ipairs(lastReport and lastReport.zones or {}) do
            if z.map == map then GoTo(z); return true end
        end
        return false
    end,
    Plans = function()
        if not lastRoute then pcall(Check) end
        return lastRoute and lastRoute.options or {}
    end,
    -- The directions window again (Dec 8: "If closed, or when it disappears,
    -- there needs to be a way to recall the directions window").
    Directions = function()
        if AetherLedger_Travel and AetherLedger_Travel.Reopen then return AetherLedger_Travel.Reopen() end
    end,
    MarkersHidden = function() return MarkersHidden() end,
    -- The continent map's quest counts (AetherCoords draws them, Dec 4).
    JournalZones = function() local ok, list = pcall(JournalZones); return ok and list or {} end,
    ComingQuests = function(map)
        local ok, at, n = pcall(ComingQuests, map)
        if ok then return at, n end
    end,
    -- Nearest / Most quests (Dec 4): re-sorts the stops you have, no re-plan.
    Order = function() return AetherLedger_Planner and AetherLedger_Planner.OrderMode() or "nearest" end,
    SetOrder = function(mode)
        Settings().routeOrder = (mode == "most") and "most" or nil
        if lastRoute and AetherLedger_Planner then AetherLedger_Planner.Sort(lastRoute, Settings().routeOrder or "nearest") end
        PushMarkers()
        return lastRoute
    end,
    -- Class and profession quests you can pick up now (Hub band, Nov 29).
    Special = function()
        if not lastReport or lastReport.level ~= UnitLevel("player") then pcall(Check) end
        local list = {}
        for _, id in ipairs(lastReport and lastReport.special or {}) do
            local q = SpecialInfo(id)
            if q then
                -- Two quests can share a name: Gakin's Summons is a level 10
                -- warlock quest and a level 20 one (user, Dec 10: "I'm fairly
                -- certain I completed" it). Say which one this is.
                local d = DATA[id]
                for other, od in pairs(completed and DATA or {}) do
                    if other ~= id and completed[other] and od[1] == d[1] then
                        q.name = q.name .. " (the level " .. tostring(d[2]) .. " one; you did the level " .. tostring(od[2]) .. " one)"
                        break
                    end
                end
                list[#list + 1] = q
            end
        end
        return list
    end,
    GoQuest = function(id) GoToQuest(id) end,
    -- Class quests you haven't picked up: the lines under the tracker.
    ClassQuests = function() return REMIND.lines end,
    StopQuest = function(id) REMIND.Stop(id) end,
    -- Waypoint and directions to a stop's busiest quest giver.
    GoStop = function(i)
        local stop = lastRoute and lastRoute[i]
        if not stop then print(PREFIX .. "no route right now."); return end
        for _, st in ipairs(lastRoute) do st.chosen = nil end
        stop.chosen = true                          -- your pick (Dec 4): gold in the list
        if markersHiddenIn or markersOff then markersHiddenIn = nil; markersOff = false; PushMarkers() end
        Settings()
        local dest = { name = stop.giver or stop.name, map = stop.map, x = stop.spot.x, y = stop.spot.y }
        PlaceWaypoint(dest.map, dest.x, dest.y, "Quests: " .. stop.name, stop.giver)
        if AetherLedger_Travel and AetherLedger_Travel.Start then
            AetherLedger_Travel.Start(dest)
        else
            print(PREFIX .. string.format("head to %s in %s (%.0f, %.0f).", dest.name, MapName(dest.map), dest.x * 100, dest.y * 100))
        end
    end,
}
