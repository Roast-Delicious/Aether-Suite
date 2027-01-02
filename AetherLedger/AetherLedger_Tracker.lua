-- ==========================================
-- AetherLedger quest tracker
-- Keeps the quest tracker (the objectives list on screen) on the zone you're
-- in: that zone's quests in level order, lowest at the top, plus quests ready to
-- hand in here. Red quests (too hard for now) are left out until a level-up
-- makes them orange. Somewhere with nothing for your level, it asks which
-- zone's quests to show. Quests you track or untrack yourself are left as you set
-- them. Gray quests (little XP now) are offered for dropping in a small
-- cleanup window; nothing is ever abandoned without your click.
-- Runs only when something changes (a quest accepted or turned in, a level-up,
-- logging in), never in combat.
-- ==========================================

local PREFIX = "|cff4da6ffAetherLedger:|r "

local function AetherFill(button, r, g, b, a)
    local t = button:CreateTexture(nil, "BACKGROUND")
    t:SetColorTexture(r, g, b, a)
    t:SetPoint("TOPLEFT", 1, -1)
    t:SetPoint("BOTTOMRIGHT", -1, 1)
    return t
end

-- Aether look: navy button with a blue edge.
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

local Q = C_QuestLog or {}
local MODERN = Q.GetInfo and Q.AddQuestWatch and Q.RemoveQuestWatch and true or false

local function Wants(key)
    return not (AetherHub_Profile and AetherHub_Profile.Interest) or AetherHub_Profile.Interest(key)
end

-- Per-character memory of quests you tracked or untracked yourself.
local function Manual()
    AetherLedgerDB = AetherLedgerDB or {}
    if AetherLedgerDB.manualWatchVersion ~= 2 then   -- 1.5.0 could mistake the game's own tracking for yours
        AetherLedgerDB.manualWatch = nil
        AetherLedgerDB.manualWatchVersion = 2
    end
    AetherLedgerDB.manualWatch = AetherLedgerDB.manualWatch or {}
    local key = (UnitName("player") or "?") .. "-" .. ((GetRealmName and GetRealmName()) or "")
    AetherLedgerDB.manualWatch[key] = AetherLedgerDB.manualWatch[key] or { keep = {}, hide = {} }
    local m = AetherLedgerDB.manualWatch[key]
    -- fresh = quests you just accepted: they stay on the tracker until you
    -- next open the world map, then the zone rules apply (user, Nov 28). Until
    -- 1.8.14 they went into keep for good, so every quest from every zone
    -- piled up; move those over once (they clear at the next map open).
    m.fresh = m.fresh or {}
    if not m.freshMoved then
        for id in pairs(m.keep) do m.fresh[id] = true; m.keep[id] = nil end
        m.freshMoved = true
    end
    return m
end

-- ==========================================
-- QUEST COLORS (the game's own)
-- ==========================================

-- Worked out from the levels, the same rule the quest log's colors use:
-- red from 5 levels above you, orange 3-4 above, gray below the game's
-- green range. (Comparing the game's color tables proved unreliable.)
local function Difficulty(level)
    local me = UnitLevel("player") or 1
    level = level or me
    if level - me >= 5 then return "red" end
    if level - me >= 3 then return "orange" end
    local range
    if UnitQuestTrivialLevelRange then range = UnitQuestTrivialLevelRange("player") end
    if not range and GetQuestGreenRange then range = GetQuestGreenRange() end
    range = range or (me <= 39 and 5 + math.floor(me / 10) or 9)
    if level < me - range then return "gray" end
    return "ok"
end

-- ==========================================
-- READING THE QUEST LOG
-- ==========================================

-- { id, title, level, index, watched, complete } for every quest in your log.
local function LogQuests()
    local list = {}
    local header
    if MODERN then
        for i = 1, Q.GetNumQuestLogEntries() or 0 do
            local info = Q.GetInfo(i)
            if info and info.isHeader then header = info.title end
            if info and not info.isHeader and not info.isHidden and info.questID then
                local id = info.questID
                list[#list + 1] = {
                    id = id, title = info.title, level = info.level or 0, index = i, header = header,
                    group = info.suggestedGroup,
                    watched = Q.GetQuestWatchType and Q.GetQuestWatchType(id) ~= nil,
                    complete = Q.IsComplete and Q.IsComplete(id) or false,
                }
            end
        end
    elseif GetNumQuestLogEntries and GetQuestLogTitle then
        for i = 1, GetNumQuestLogEntries() or 0 do
            local title, level, group, isHeader, _, isComplete, _, id = GetQuestLogTitle(i)
            if isHeader then header = title end
            if title and not isHeader then
                list[#list + 1] = {
                    id = id or title, title = title, level = level or 0, index = i, header = header, group = group,
                    watched = IsQuestWatched and IsQuestWatched(i) and true or false,
                    complete = isComplete == 1 or isComplete == true,
                }
            end
        end
    end
    return list
end

-- Tracked quests in the order the tracker shows them.
local function WatchOrder(byIndex)
    local order = {}
    if MODERN and Q.GetNumQuestWatches and Q.GetQuestIDForQuestWatchIndex then
        for i = 1, Q.GetNumQuestWatches() or 0 do order[#order + 1] = Q.GetQuestIDForQuestWatchIndex(i) end
    elseif GetNumQuestWatches and GetQuestIndexForWatch then
        for i = 1, GetNumQuestWatches() or 0 do
            local q = byIndex[GetQuestIndexForWatch(i)]
            if q then order[#order + 1] = q.id end
        end
    end
    return order
end

local function MaxWatches()
    if MODERN and Q.GetMaxNumQuestsCanWatch then return Q.GetMaxNumQuestsCanWatch() or 25 end
    return MAX_WATCHABLE_QUESTS or 25
end

-- ==========================================
-- WHERE QUESTS BELONG
-- ==========================================

local function MapName(map)
    local info = map and C_Map.GetMapInfo and C_Map.GetMapInfo(map)
    return info and info.name
end

-- Zone name -> map, for quests that aren't in the built-in data (the quest
-- log's zone heading is used for those).
local zoneByName
local function ZoneByName(name)
    if not name then return nil end
    if not zoneByName then
        zoneByName = {}
        local seen = {}
        for _, z in pairs(AetherLedger_Zones or {}) do
            for _, map in ipairs(z) do
                if map ~= 0 and not seen[map] then
                    seen[map] = true
                    local n = MapName(map)
                    if n and not zoneByName[n] then zoneByName[n] = map end
                end
            end
        end
    end
    return zoneByName[name]
end

-- The zone a map belongs to (a city or cave map counts as its zone).
local function ZoneLevel(map)
    for _ = 1, 6 do
        local info = map and C_Map.GetMapInfo(map)
        if not info then return nil end
        if not info.mapType or info.mapType <= 3 then return (info.mapType == 3 or not info.mapType) and map or nil end
        map = info.parentMapID
    end
    return nil
end

-- Where an unfinished quest's objectives are, as the game shows them on the
-- map (the quest area). A quest taken in one zone often sends you to another:
-- Deepmoss Spider Eggs comes from Ratchet but the eggs are in Stonetalon, and
-- the quest log and our data both file it under The Barrens (user, Nov 28).
-- Forever's GetQuestUiMapID gave nothing for Deepmoss Spider Eggs (user's
-- /ledger tracker, 23:21), so the map's own quest markers are asked too:
-- every zone's quests with objectives on it (GetQuestsOnMap, what the world
-- map draws its quest pins from). Built when the tracker is sorted.
-- Zone maps are rectangles that overlap, so one quest area is listed on
-- several maps (Deepmoss Spider Eggs, user's /run 23:32: Barrens 31,4,
-- Ashenvale 38,87, Stonetalon 77,49). The real zone is the one whose map
-- has the spot well inside: first ask the continent map which zone is
-- under that spot; else take the map where it's farthest from an edge.
local objIndex = {}
local function Inside(x, y)
    if type(x) ~= "number" or type(y) ~= "number" then return 0.5 end
    return math.min(x, 1 - x, y, 1 - y)
end
local function ZoneUnderSpot(zone, x, y)
    if not (C_Map.GetWorldPosFromMapPos and C_Map.GetMapPosFromWorldPos and C_Map.GetMapInfoAtPosition and CreateVector2D) then return end
    if type(x) ~= "number" or type(y) ~= "number" then return end
    local info = C_Map.GetMapInfo(zone)
    local cont = info and info.parentMapID
    if not cont then return end
    local ok, r = pcall(function()
        local continentID, world = C_Map.GetWorldPosFromMapPos(zone, CreateVector2D(x, y))
        if not world then return end
        local _, pos = C_Map.GetMapPosFromWorldPos(continentID, world, cont)
        if not pos then return end
        local cx, cy = pos:GetXY()
        local at = C_Map.GetMapInfoAtPosition(cont, cx, cy)
        return at and ZoneLevel(at.mapID)
    end)
    if ok then return r end
end
local function BestZone(spots, hereZone)
    for _, s in ipairs(spots) do                                       -- the continent's own answer
        local z = ZoneUnderSpot(s.zone, s.x, s.y)
        if z then for _, t in ipairs(spots) do if t.zone == z then return z end end end
    end
    local best, bestIn
    for _, s in ipairs(spots) do
        local d = Inside(s.x, s.y)
        if not best or d > bestIn + 0.001 or (math.abs(d - bestIn) <= 0.001 and s.zone == hereZone) then
            best, bestIn = s.zone, d
        end
    end
    return best
end
local function BuildObjectiveIndex(hereZone)
    local idx = {}
    if not (Q and Q.GetQuestsOnMap and C_Map.GetMapChildrenInfo) then objIndex = idx; return idx end
    local zones, seen = {}, {}
    local ok, list = pcall(C_Map.GetMapChildrenInfo, 947, 3, true)     -- every zone in Azeroth
    if hereZone then zones[1] = hereZone; seen[hereZone] = true end
    if ok and type(list) == "table" then
        for _, info in ipairs(list) do
            if info.mapID and not seen[info.mapID] then zones[#zones + 1] = info.mapID; seen[info.mapID] = true end
        end
    end
    local spots = {}                                                   -- questID -> { {zone,x,y}, ... }
    for _, zone in ipairs(zones) do
        local okq, quests = pcall(Q.GetQuestsOnMap, zone)
        if okq and type(quests) == "table" then
            for _, info in ipairs(quests) do
                local id = info.questID
                if id then
                    spots[id] = spots[id] or {}
                    table.insert(spots[id], { zone = zone, x = info.x, y = info.y })
                end
            end
        end
    end
    for id, list2 in pairs(spots) do idx[id] = BestZone(list2, hereZone) end
    objIndex = idx
    return idx
end

local function ObjectiveZone(q)
    if q.complete then return nil end
    if Q and Q.GetQuestUiMapID then
        local ok, map = pcall(Q.GetQuestUiMapID, q.id)
        if ok and type(map) == "number" and map > 0 then
            local z = ZoneLevel(map)
            if z then return z end
        end
    end
    return objIndex[q.id]
end

-- Home zone and turn-in zone of a quest. Home is where its objectives are
-- when the game knows, else where the quest log files it.
local function ZonesOf(q)
    local z = AetherLedger_Zones and AetherLedger_Zones[q.id]
    -- Forever's own quests are often missing from the zone list, though we
    -- know where they're done, given and handed in (Love Thy Neighbor, a
    -- Riverglades quest, counted as "no zone known": shown everywhere, Dec 25).
    -- Not for dungeon quests: theirs is the giver's zone, not where they're done.
    local known = not (AetherLedger_DungeonQuests and AetherLedger_DungeonQuests[q.id])
    local d = known and AetherLedger_Data and AetherLedger_Data[q.id]
    local p = known and AetherLedger_Plan and AetherLedger_Plan[q.id]
    local home = ObjectiveZone(q) or (z and z[1] ~= 0 and z[1]) or ZoneByName(q.header)
        or (p and p[2] and p[2] ~= 0 and p[2]) or (d and d[4] and d[4] ~= 0 and d[4]) or nil
    local turnIn = (z and z[2] ~= 0 and z[2]) or (p and p[5] and p[5] ~= 0 and p[5]) or home
    return home, turnIn
end

-- Where a finished quest is handed in. The game knows (the turn-in
-- waypoint): ask it first. Our data misses Forever's own quests and zones
-- (Lost Shipping Crate -> Powderfuse Port in the Riverglades: user, Nov 25).
local function TurnInOf(q)
    if q.complete and Q.GetNextWaypoint then
        local ok, wmap = pcall(Q.GetNextWaypoint, q.id)
        if ok and type(wmap) == "number" and wmap > 0 then return wmap end
    end
    local _, turnIn = ZonesOf(q)
    return turnIn
end

-- The maps you're in right now: the most detailed one and every one above it
-- up to the zone (a city, a dungeon and its zone all count).
local function Here()
    local set, zone = {}, nil
    local map = C_Map.GetBestMapForUnit and C_Map.GetBestMapForUnit("player")
    for _ = 1, 6 do
        local info = map and C_Map.GetMapInfo(map)
        if not info or (info.mapType and info.mapType <= 2) then break end
        set[map] = true
        zone = map
        map = info.parentMapID
    end
    return set, zone
end

-- ==========================================
-- KEEPING THE TRACKER IN ORDER
-- ==========================================

-- Class and profession quests stay on the tracker from the moment you take
-- them until you hand them in, whatever zone you're in and however high
-- their level (user, Dec 6: a warlock's class quest kept leaving it). Known
-- from Ledger's quest data, or, for Forever's own quests, from the quest
-- log filing them under your class or a profession.
local PROFESSION_HEADERS = {
    alchemy = true, blacksmithing = true, enchanting = true, engineering = true, herbalism = true,
    leatherworking = true, mining = true, skinning = true, tailoring = true, cooking = true,
    ["first aid"] = true, fishing = true, jewelcrafting = true, inscription = true,
}
-- "c" for a class quest, "p" for a profession quest, nil for the rest.
local function ClassOrProfession(q)
    local I = AetherLedger_Internal
    local d = I and I.DATA and I.F and type(q.id) == "number" and I.DATA[q.id]
    if d and (d[I.F.KIND] == "c" or d[I.F.KIND] == "p") then return d[I.F.KIND] end
    local h = type(q.header) == "string" and q.header:lower() or nil
    if not h then return nil end
    local className = UnitClass and UnitClass("player")
    if type(className) == "string" and h == className:lower() then return "c" end
    if PROFESSION_HEADERS[h] then return "p" end
    local me = AetherHub_Profile and AetherHub_Profile.Get and AetherHub_Profile.Get()
    for _, prof in ipairs((me and me.professions) or {}) do
        if type(prof.name) == "string" and h == prof.name:lower() then return "p" end
    end
    return nil
end
-- Elite and dungeon quests stay off the tracker (user, Dec 12: "don't we
-- have a ledger rule against dungeon quests on the tracker?", then design A:
-- a counter under the tracker, numbers in difficulty colors, hover lists
-- them, click shows them). Kept: class quests, ones you track yourself, ones
-- you just took (until the map opens), and ones ready to turn in.
local function IsDungeon(q)
    if AetherLedger_DungeonQuests and AetherLedger_DungeonQuests[q.id] then return true end
    if AetherLedger_DungeonZone and q.header and AetherLedger_DungeonZone[q.header] then return true end
    local fn = (Q and Q.GetQuestTagInfo) or GetQuestTagInfo
    if fn then
        local ok, a, b = pcall(fn, q.id)
        if ok and a then
            local tagID, name = a, b
            if type(a) == "table" then tagID, name = a.tagID, a.tagName end
            if tagID == 81 or name == "Dungeon" then return true end
        end
    end
    return false
end
local function IsElite(q)
    if (tonumber(q.group) or 0) > 0 then return true end
    local plan = AetherLedger_Plan and AetherLedger_Plan[q.id]
    if plan and plan[1] == 1 then return true end
    if type(q.title) == "string" and q.title:find("%(Elite%)") then return true end
    local fn = (Q and Q.GetQuestTagInfo) or GetQuestTagInfo
    if fn then
        local ok, a, b = pcall(fn, q.id)
        if ok and a then
            local tagID, name = a, b
            if type(a) == "table" then
                -- The modern tag table says elite in its own field (Dec 14: The Thandol Span showed
                -- "(Elite)" on the tracker but stayed on it; AetherLedger_Learn already read this).
                if a.isElite == true then return true end
                tagID, name = a.tagID, a.tagName
            end
            if tagID == 1 or tagID == 62 or name == "Elite" or name == "Group" then return true end
        end
    end
    return false
end
-- Soloable dungeons (Ledger 1.26.0, user Dec 13: design B + C, "dungeon's
-- top level + 15, adjustable in the Hub"). A dungeon quest whose dungeon you
-- now outlevel by the margin is an ordinary quest again: back on the
-- tracker with a blue "solo" tag, out of the Dungeon counter.
-- AetherLedgerDB.soloDungeons (nil = on), AetherLedgerDB.soloMargin (5-25, 15).
local DUNGEON_ALIAS = {
    ["Deadmines"] = "The Deadmines", ["Stockade"] = "The Stockade", ["Stormwind Stockade"] = "The Stockade",
    ["Sunken Temple"] = "The Temple of Atal'Hakkar", ["Temple of Atal'Hakkar"] = "The Temple of Atal'Hakkar",
    ["Shaper's Terrace"] = "The Shaper's Terrace", ["Drowned City"] = "The Drowned City",
}
local function SoloOn() return not (AetherLedgerDB and AetherLedgerDB.soloDungeons == false) end
local function SoloMargin()
    local m = math.floor(tonumber(AetherLedgerDB and AetherLedgerDB.soloMargin) or 15)
    return math.max(5, math.min(25, m))
end
-- "The Deadmines", 17, 26 for a dungeon name or quest log header we know.
local function DungeonLevels(name)
    local L = AetherLedger_DungeonLevels
    if not (L and type(name) == "string") then return nil end
    name = DUNGEON_ALIAS[name] or name
    local r = L[name]
    if r then return name, r[1], r[2] end
end
local function Soloable(name, level)
    local n, _, top = DungeonLevels(name)
    if not n then return false end
    return (level or (UnitLevel and UnitLevel("player")) or 1) >= top + SoloMargin()
end
-- The dungeon a dungeon quest belongs to: the quest log's header first, then our data.
local function DungeonOf(q)
    local n = DungeonLevels(q.header)
    if n then return n end
    n = AetherLedger_QuestDungeon and AetherLedger_QuestDungeon[q.id]
    return n and DungeonLevels(n) or nil
end
local function SoloDungeon(q)
    if not SoloOn() or not IsDungeon(q) then return nil end
    local name = DungeonOf(q)
    if name and Soloable(name) then return name end
end
-- A quest with nothing to do but find someone ("Look for Daewyn in
-- Whelgar's Excavation Site"): the game calls it complete from the start,
-- but the hand-in IS the trip. Dec 14 18:40 (/ledger tracker): Songblade
-- Search and The Thandol Span showed "ready" and so stayed on the tracker
-- past the elite/dungeon rule, though both are handed in inside the
-- dungeon or the elite area.
local function TalkOnly(q)
    if not q.complete then return false end
    if Q and Q.GetQuestObjectives then
        local ok, list = pcall(Q.GetQuestObjectives, q.id)
        if ok and type(list) == "table" then return #list == 0 end
    end
    if GetNumQuestLeaderBoards and q.index then
        local ok, n = pcall(GetNumQuestLeaderBoards, q.index)
        if ok and type(n) == "number" then return n == 0 end
    end
    return false
end
-- Finished for real: objectives done (a quest you only have to walk to
-- doesn't count, see TalkOnly).
local function Done(q) return q.complete and not TalkOnly(q) end
local function GroupKind(q)
    if IsDungeon(q) then
        if SoloDungeon(q) then return nil end
        return "dungeon"
    end
    if IsElite(q) then return "elite" end
end
-- Forever reports level 0 for quests in the log: read "[30+]" in the title,
-- then our data.
local function QuestLevel(q)
    if (tonumber(q.level) or 0) > 0 then return q.level end
    local n = type(q.title) == "string" and tonumber(q.title:match("%[(%d+)"))
    if n then return n end
    local d = AetherLedger_Data and AetherLedger_Data[q.id]
    return d and d[3] or 0
end
local showGroup = false                    -- you clicked the counter: they show for now
local groupHidden = { elite = {}, dungeon = {} }
local zoneTotal = { tiers = {}, total = 0, tracked = 0, hidden = 0 }
local soloOf, soloQuests = {}, {}          -- questID -> dungeon; dungeon -> { {id, title, level}, ... }
-- On the tracker: class quests first, then profession quests, then the rest
-- (user, Dec 6: "always want profession and class quests at the top").
local KIND_RANK = { c = 1, p = 2 }

-- ==========================================
-- YOUR SELECTED QUEST, AND WHERE PINS SHOW (user, Dec 25 07:12-07:21)
-- ==========================================
-- Selected: the quest you last clicked, on the tracker or the world map (the
-- same click that starts directions: AetherLedger_FollowQuest). One at a
-- time, saved per character. On top of the tracker in every zone until you
-- pick another, untrack it, drop it or hand it in; then the next quest of its
-- chain takes its place when you accept it ("it would be super confusing if
-- ... it continues to disappear between zones").
-- Pinned (shift-click or tick): "pinning should be persistent, but display
-- should still be zone specific": shown where you do it and, once it's ready,
-- where you hand it in, even red, elite and dungeon ones.
local SAME_NPC_SECONDS = 60
local Sel = { talk = nil, dropped = nil }  -- talk: who you're talking to; dropped: just off the tracker (may be a hand-in)
function Sel.Get() return Manual().selected end
function Sel.Set(id)
    local m = Manual()
    m.selected, m.after = id, nil
    if id then m.hide[id] = nil end
end
function Sel.Talk()
    for _, unit in ipairs({ "questnpc", "npc" }) do
        local ok, name = pcall(UnitName, unit)
        if ok and type(name) == "string" and not (issecretvalue and issecretvalue(name)) and name ~= "" then
            Sel.talk = { name = name, t = GetTime() }
            return
        end
    end
    Sel.talk = nil
end
function Sel.With()                        -- the NPC you're talking to, or just were
    return Sel.talk and GetTime() - Sel.talk.t < 5 * 60 and Sel.talk.name or nil
end
function Sel.TurnedIn(id)
    local m, d = Manual(), Sel.dropped
    -- the game may take it off the tracker a moment before it says so
    if m.selected ~= id and not (d and d.id == id and GetTime() - d.t < 5) then return end
    m.selected, m.after = nil, { id = id, npc = Sel.With() }
    Sel.after = GetTime()
end
-- Is this new quest the next one after the selected quest you handed in? Our
-- data says so; for a quest it doesn't know (Forever's own), the same NPC
-- offering it right after you handed one in.
function Sel.Accepted(id)
    local m = Manual()
    local a = m.after
    if not a or m.selected or type(id) ~= "number" then return end
    local I = AetherLedger_Internal
    local d = I and I.DATA and I.F and I.DATA[id]
    if d then
        for _, k in ipairs({ I.F.PRE_ANY, I.F.PRE_ALL }) do
            for _, pre in ipairs(k and type(d[k]) == "table" and d[k] or {}) do
                if pre == a.id then return Sel.Set(id) end
            end
        end
        -- a quest that came with our data: it isn't in this chain
        local L = AetherLedger_Learn and AetherLedger_Learn._internal
        if not (L and L.seed and not L.seed.data[id]) then return end
    end
    if a.npc and a.npc == Sel.With() and Sel.after and GetTime() - Sel.after <= SAME_NPC_SECONDS then Sel.Set(id) end
end
-- A quest you pin while its zone is elsewhere stays in sight until you leave
-- the zone you're in: you just asked for it.
function Sel.Pinned(id)
    local m = Manual()
    local _, zone = Here()
    m.pinnedIn = m.pinnedIn or {}
    m.pinnedIn[id] = zone
end
-- Does a pinned quest show in these maps? True too when we know no zone for it.
function Sel.PinFits(q, set)
    local known = false
    local function In(map)
        if type(map) ~= "number" or map == 0 then return false end
        known = true
        return set[map] or set[ZoneLevel(map) or 0] or false
    end
    local dungeon = IsDungeon(q) and (DungeonOf(q) or (AetherLedger_QuestDungeon and AetherLedger_QuestDungeon[q.id]))
    if dungeon then
        local ok, name, kind = pcall(GetInstanceInfo or function() end)
        if ok and kind and kind ~= "none" and (name == dungeon or DUNGEON_ALIAS[name or ""] == dungeon) then return true end
        local e = AetherLedger_DungeonEntrances and AetherLedger_DungeonEntrances[dungeon]
        if e and In(e[1]) then return true end
    end
    if q.complete and In(TurnInOf(q)) then return true end
    if q.complete and known then return false end
    -- Where you do it. Not where you got it (user, Dec 31: Deepmoss Spider
    -- Eggs, pinned, sat on the Barrens tracker; the eggs are in Stonetalon).
    if In(ObjectiveZone(q)) then return true end
    for _, s in ipairs(AetherLedger_ObjectiveSpots and AetherLedger_ObjectiveSpots[q.id] or {}) do
        if In(s[2]) then return true end
    end
    local plan = AetherLedger_Plan and AetherLedger_Plan[q.id]
    if plan and In(plan[2]) then return true end
    if known then return false end
    -- we don't know where: the zone it's filed under, or where you got it
    if In((ZonesOf(q))) then return true end
    local d = AetherLedger_Data and AetherLedger_Data[q.id]
    if d and In(d[4]) then return true end
    return not known
end

local applying = false     -- true while we change the tracker (so it isn't taken as you doing it)
local lastAccepted          -- the quest you just accepted (to say why a red one left the tracker)
local elsewhereZone = {}    -- questID -> name of the zone it's handed in, for finished quests from here
local pending, waitingForCombat = false, false
-- The tracker isn't changed while the map is open (Dec 24: "Blocked action
-- ... AetherLedger: Button:SetPassThroughButtons()"). QUEST_WATCH_LIST_CHANGED
-- is a synchronous event: with the map open, the game makes its quest pins
-- anew inside our AddQuestWatch call, and they stay marked as ours until a
-- reload; the next time the map refreshes in combat, they're blocked and
-- dropped. In combat or not makes no difference to that. (Game source, 1.60.1:
-- QuestLogDocumentation, QuestDataProvider:OnEvent, MapCanvas:AcquirePin.)
local waitingForMap = false
local function MapOpen()
    local map = _G.WorldMapFrame
    return map and map.IsShown and map:IsShown() and true or false
end

local function Watch(q, on)
    if MODERN then
        if on then Q.AddQuestWatch(q.id) else Q.RemoveQuestWatch(q.id) end
    elseif on then
        AddQuestWatch(q.index)
    else
        RemoveQuestWatch(q.index)
    end
end

-- Zone pick: at/level = where and at what level you answered, zone = your
-- pick (false for "Not now"), Show = the window.
local ZP = {}
local lastFocus
local lastWantKey, lastReadKey   -- what we last put on the tracker, and the order the game then reported
local function ByLevel(a, b)
    if a.level ~= b.level then return a.level < b.level end
    return tostring(a.title) < tostring(b.title)
end
local function Repaint()
    if AetherLedger_TrackerLook and AetherLedger_TrackerLook.Repaint then
        AetherLedger_TrackerLook.Repaint()
    end
end
local function Apply()
    if not Wants("manageTracker") then return end
    if InCombatLockdown() then waitingForCombat = true; return end
    if UnitOnTaxi and UnitOnTaxi("player") then return end   -- after landing (PLAYER_CONTROL_GAINED)
    local quests = LogQuests()
    zoneTotal = { tiers = {}, total = 0, tracked = 0, hidden = 0 }
    if #quests == 0 then
        groupHidden = { elite = {}, dungeon = {} }
        Repaint()
        return
    end
    do local _, hz = Here(); BuildObjectiveIndex(hz) end
    local manual = Manual()
    local inLog, byIndex = {}, {}
    for _, q in ipairs(quests) do inLog[q.id] = true; byIndex[q.index] = q end
    if manual.selected and not inLog[manual.selected] then manual.selected = nil end     -- dropped
    do
        local now, zone = Here()
        for id, z in pairs(manual.pinnedIn or {}) do
            if not manual.keep[id] or not inLog[id] or (zone and not now[z]) then manual.pinnedIn[id] = nil end
        end
    end
    for id in pairs(manual.keep) do if not inLog[id] then manual.keep[id] = nil end end
    for id in pairs(manual.hide) do if not inLog[id] then manual.hide[id] = nil end end
    for id in pairs(manual.fresh) do if not inLog[id] then manual.fresh[id] = nil end end
    -- Once per character: elite and dungeon quests "pinned by you" under the
    -- old rule (the map open counted as you) go back to the counter (Dec 14).
    if not manual.groupPinsCleared then
        for _, q in ipairs(quests) do
            if manual.keep[q.id] and GroupKind(q) then manual.keep[q.id] = nil end
        end
        manual.groupPinsCleared = true
    end

    -- Which zone to show: the one you're in, or (if it has nothing for you)
    -- the zone you're traveling to, or else the one with most of your quests.
    local here, hereZone = Here()
    -- A quest we can't place (no zone in our data, and its quest log header
    -- isn't a zone we can name) is SHOWN, not hidden: new quests vanished
    -- from the tracker on a new Alliance character (user, Nov 27).
    local function Fits(q, set)
        local home = ZonesOf(q)
        if q.complete then
            local turnIn = TurnInOf(q)
            if not turnIn then return true end
            return set[turnIn]                       -- ready: shown where you hand it in
        end
        if Difficulty(q.level) == "red" then return false end
        if not home then return true end
        return set[home]
    end
    local function Hideable(q)
        return not showGroup and not Done(q) and GroupKind(q) ~= nil and not ClassOrProfession(q)
            and not manual.keep[q.id] and not manual.fresh[q.id] and manual.selected ~= q.id
    end
    local count = 0
    -- Quests to hand in here don't count: with nothing else to do, you still
    -- get asked (they stay on the tracker either way).
    for _, q in ipairs(quests) do
        if not q.complete and not manual.hide[q.id] and manual.keep[q.id] and Sel.PinFits(q, here) then count = count + 1
        elseif not q.complete and Fits(q, here) and not Hideable(q) then count = count + 1 end
    end
    local focus, focusMap, why = here, hereZone, ""
    local function CountIn(map)
        local n, set = 0, { [map] = true }
        for _, q in ipairs(quests) do if Fits(q, set) and not Hideable(q) then n = n + 1 end end
        return n
    end
    -- Nothing here for your level: no jumping to another zone on its own
    -- (user, Dec 9: "there should not be fallback"). You're asked which zone
    -- to show; until you answer, only quests handed in here (and ones you
    -- track yourself) stay. Your answer holds until you change zone or level.
    local planner = AetherLedger_Planner
    local localWork = count == 0 and planner and planner.HasLocalWork and planner.HasLocalWork(hereZone)
    if (count > 0 or localWork) and ZP.frame and ZP.frame:IsShown() then ZP.frame:Hide() end
    -- Quests to pick up here but none in your log: the tracker is empty and
    -- no zone is offered, so say why, once per zone and level (Dec 12).
    if localWork then
        local hint = tostring(hereZone) .. ":" .. tostring(UnitLevel("player"))
        if ZP.hinted ~= hint then
            ZP.hinted = hint
            print(PREFIX .. "there are quests to pick up in " .. (MapName(hereZone) or "this zone")
                .. ". Right-click the minimap logo and pick Show Route Now to see where.")
        end
    end
    if count == 0 and not localWork then
        local lvl = UnitLevel("player")
        focus, focusMap = {}, nil
        -- A plan you picked (here or in Ledger's own window) is the answer:
        -- the tracker and the directions follow the same zone.
        local plan = AetherLedger_API and AetherLedger_API.Plan and AetherLedger_API.Plan()
        if plan and plan ~= hereZone and CountIn(plan) > 0 then
            focus, focusMap, why = { [plan] = true }, plan, " (your plan)"
            if ZP.frame and ZP.frame:IsShown() then ZP.frame:Hide() end
        elseif ZP.at == hereZone and ZP.level == lvl then
            if ZP.zone then focus, focusMap, why = { [ZP.zone] = true }, ZP.zone, " (your pick)" end
        else
            local tally = {}
            for _, q in ipairs(quests) do
                local home = ZonesOf(q)
                if home and not q.complete and Difficulty(q.level) ~= "red" and not Hideable(q) then tally[home] = (tally[home] or 0) + 1 end
            end
            local list = {}
            for z, n in pairs(tally) do list[#list + 1] = { zone = z, n = n, name = MapName(z) or "?" } end
            table.sort(list, function(a, b) if a.n ~= b.n then return a.n > b.n end return a.name < b.name end)
            -- not while you're on your way with a quest you selected
            if #list > 0 and ZP.Show and not manual.selected then C_Timer.After(0, function() ZP.Show(list, hereZone, lvl) end) end
        end
    end

    -- A quest you just took stays on the tracker even when it belongs to
    -- another zone (user, Nov 27: "new quests disappear from the tracker and
    -- have to be clicked on in the journal"), until you next open the world
    -- map (user, Nov 28). Red ones still go.
    if lastAccepted then
        for _, q in ipairs(quests) do
            if q.id == lastAccepted and not manual.hide[q.id] and Difficulty(q.level) ~= "red" then
                manual.fresh[q.id] = true
            end
        end
    end
    local want = {}
    for _, q in ipairs(quests) do
        if not manual.hide[q.id] and (manual.selected == q.id or manual.fresh[q.id] or ClassOrProfession(q)
            or (manual.keep[q.id] and ((manual.pinnedIn and manual.pinnedIn[q.id]) or Sel.PinFits(q, here) or Sel.PinFits(q, focus)))
            or (Fits(q, focus) and not Hideable(q)) or (q.complete and Fits(q, here) and not Hideable(q))) then
            want[#want + 1] = q
        end
    end
    -- The counter's list: elite and dungeon quests here (or in the zone
    -- shown), red ones too, whether hidden now or shown because you clicked.
    groupHidden = { elite = {}, dungeon = {} }
    local zoneIDs = {}
    for _, q in ipairs(quests) do
        local home = ZonesOf(q)
        local level = QuestLevel(q)
        if home and here[home] then
            local tier = AetherLedger_Tracker.Tier(level)
            zoneIDs[q.id] = true
            zoneTotal.tiers[tier] = (zoneTotal.tiers[tier] or 0) + 1
            zoneTotal.total = zoneTotal.total + 1
            if manual.hide[q.id] then zoneTotal.hidden = zoneTotal.hidden + 1 end
        end
        local kind = GroupKind(q)
        if kind and not Done(q) and not manual.hide[q.id] and not ClassOrProfession(q)
                and not manual.keep[q.id] and not manual.fresh[q.id] and manual.selected ~= q.id
                and (not home or focus[home] or here[home]) then
            local list = groupHidden[kind]
            list[#list + 1] = { id = q.id, title = q.title, level = level }
        end
    end
    -- Dungeon quests you can solo now, by dungeon (the tag and the notice).
    soloOf, soloQuests = {}, {}
    for _, q in ipairs(quests) do
        local d = not Done(q) and SoloDungeon(q)   -- finished ones are on the tracker anyway (ready)
        if d then
            soloOf[q.id] = d
            local list = soloQuests[d] or {}
            soloQuests[d] = list
            list[#list + 1] = { id = q.id, title = q.title, level = QuestLevel(q) }
        end
    end
    local rank = {}
    for _, q in ipairs(want) do rank[q] = q.id == manual.selected and 0 or KIND_RANK[ClassOrProfession(q) or ""] or 3 end
    table.sort(want, function(a, b)
        if rank[a] ~= rank[b] then return rank[a] < rank[b] end
        return ByLevel(a, b)
    end)
    -- Finished quests handed in somewhere else, from ANY zone: they stay, at
    -- the bottom, and the tracker says where (user, Nov 25: "hunting through
    -- the quest list" for completed quests; 06:41: Supply and Demand, a
    -- Stranglethorn quest, should show there while in Desolace).
    local inWant, elsewhere = {}, {}
    for _, q in ipairs(want) do inWant[q.id] = true end
    for k in pairs(elsewhereZone) do elsewhereZone[k] = nil end
    for _, q in ipairs(quests) do
        if q.complete and q.id == manual.selected then            -- on top, and it says where too
            local turnIn = TurnInOf(q)
            if turnIn and not here[turnIn] then elsewhereZone[q.id] = MapName(turnIn) end
        elseif q.complete and not inWant[q.id] and not manual.hide[q.id] and not Hideable(q)
                and not (manual.keep[q.id] and not showGroup and not Done(q) and GroupKind(q)) then
            local turnIn = TurnInOf(q)
            if turnIn and not here[turnIn] then
                elsewhere[#elsewhere + 1] = q
                elsewhereZone[q.id] = MapName(turnIn)
            end
        end
    end
    table.sort(elsewhere, ByLevel)
    local cap = MaxWatches()
    while #want + #elsewhere > cap and #elsewhere > 0 do table.remove(elsewhere) end
    while #want > cap do table.remove(want) end
    -- A red quest you just accepted: the game put it on the tracker, we take it
    -- off; say why, once (user's pick 2, Nov 25).
    if lastAccepted then
        for _, q in ipairs(quests) do
            if q.id == lastAccepted and not inWant[q.id] and manual.selected ~= q.id and not manual.keep[q.id] and not manual.fresh[q.id] and Difficulty(q.level) == "red" then
                print(PREFIX .. tostring(q.title) .. " is red for you right now (level " .. tostring(q.level)
                    .. "), so it's off the tracker until you level up. Shift-click it in your quest log to keep it on.")
            end
        end
        lastAccepted = nil
    end

    -- Nothing to do if the tracker already shows what we last set up and
    -- nothing has moved since. (The order the game reports isn't the order
    -- it shows, so compare with what it reported right after we set it.)
    local ids = {}
    for i, q in ipairs(want) do ids[i] = tostring(q.id) end
    for _, q in ipairs(elsewhere) do ids[#ids + 1] = "e" .. tostring(q.id) end
    local wantKey = table.concat(ids, ",")
    local function CountTracked(order)
        for _, id in ipairs(order) do
            if zoneIDs[id] then zoneTotal.tracked = zoneTotal.tracked + 1 end
        end
    end
    local currentOrder = WatchOrder(byIndex)
    if wantKey == lastWantKey and table.concat(currentOrder, ",") == lastReadKey then
        CountTracked(currentOrder)
        Repaint()
        return
    end

    if MapOpen() then            -- when it closes (HookMap)
        waitingForMap = true
        CountTracked(currentOrder)
        Repaint()
        return
    end

    -- Say which zone the list follows when that changes.
    if focusMap and focusMap ~= lastFocus then
        lastFocus = focusMap
        local name = MapName(focusMap)
        if name then
            print(PREFIX .. "quest tracker: " .. name .. why
                .. ", " .. #want .. (#want == 1 and " quest." or " quests."))
        end
    end

    applying = true
    local ok, err = pcall(function()
        for _, q in ipairs(quests) do if q.watched then Watch(q, false) end end
        -- In WoW Forever the tracker lists quests in the reverse of the order
        -- they were added (the newest on top), so add
        -- the highest level first and the lowest last: lowest ends up on top.
        for i = #elsewhere, 1, -1 do Watch(elsewhere[i], true) end   -- added first = shown last
        for i = #want, 1, -1 do Watch(want[i], true) end
    end)
    applying = false
    lastWantKey = wantKey
    local readOrder = WatchOrder(byIndex)
    lastReadKey = table.concat(readOrder, ",")
    CountTracked(readOrder)
    if QuestWatch_Update then pcall(QuestWatch_Update) end
    if C_Timer and C_Timer.After then C_Timer.After(0, Repaint) else Repaint() end
    if not ok then print(PREFIX .. "couldn't sort the quest tracker: " .. tostring(err)) end
end

local function ApplySoon(delay)
    if pending then return end
    pending = true
    C_Timer.After(delay or 1, function()
        pending = false
        Apply()
    end)
end

-- The "which zone?" window (user, Dec 9).
ZP.Show = function(list, at, lvl)
    local key = tostring(at) .. ":" .. tostring(lvl)
    local f = ZP.frame
    if ZP.asking == key and f and f:IsShown() then return end
    ZP.asking = key
    if not f then
        f = CreateFrame("Frame", "AetherLedgerZonePick", UIParent)
        ZP.frame = f
        f:SetFrameStrata("DIALOG")
        f:SetWidth(260)
        f:SetPoint("TOP", UIParent, "TOP", 0, -180)
        f:EnableMouse(true); f:SetMovable(true); f:RegisterForDrag("LeftButton")
        f:SetScript("OnDragStart", f.StartMoving)
        f:SetScript("OnDragStop", f.StopMovingOrSizing)
        local edge = f:CreateTexture(nil, "BACKGROUND")
        edge:SetAllPoints(); edge:SetColorTexture(0.30, 0.65, 1, 0.9)
        AetherFill(f, 0.04, 0.07, 0.16, 0.97)
        f.title = f:CreateFontString(nil, "OVERLAY", "GameFontNormal")
        f.title:SetPoint("TOP", 0, -10); f.title:SetWidth(240)
        f.title:SetText("No local quests in your log.\nShow quests for:")
        f.buttons = {}
    end
    local rows = {}
    for i = 1, math.min(#list, 6) do rows[i] = list[i] end
    rows[#rows + 1] = false
    for i, r in ipairs(rows) do
        local b = f.buttons[i]
        if not b then
            b = CreateFrame("Button", nil, f)
            b:SetSize(220, 22)
            AetherFill(b, 0.10, 0.18, 0.36, 0.95)
            local hl = b:CreateTexture(nil, "HIGHLIGHT")
            hl:SetAllPoints(); hl:SetColorTexture(0.30, 0.65, 1, 0.25)
            b.text = b:CreateFontString(nil, "OVERLAY", "GameFontHighlight")
            b.text:SetPoint("CENTER")
            f.buttons[i] = b
        end
        b:ClearAllPoints()
        b:SetPoint("TOP", f, "TOP", 0, -44 - (i - 1) * 26)
        b.text:SetText(r and (r.name .. " (" .. r.n .. ")") or "Not now")
        b:SetScript("OnClick", function()
            ZP.at, ZP.level, ZP.zone = at, lvl, r and r.zone or false
            f:Hide()
            -- Directions go there too, but it isn't made your plan (Dec 10: a
            -- tracker pick locked Redridge as the plan after it ran dry).
            if r and AetherLedger_API and AetherLedger_API.GoZone then pcall(AetherLedger_API.GoZone, r.zone) end
            if not r then print(PREFIX .. "no zone picked. Type /ledger pick to bring the window back.") end
            ApplySoon(0.1)
        end)
        b:Show()
    end
    for i = #rows + 1, #f.buttons do f.buttons[i]:Hide() end
    f:SetHeight(52 + #rows * 26)
    f:Show()
end

-- /ledger pick: bring the window back (user, Dec 9: in case it's closed by
-- accident, or you want a different zone).
function AetherLedger_ZonePick()
    ZP.at, ZP.level, ZP.zone, ZP.asking = nil, nil, nil, nil
    lastWantKey = nil
    ApplySoon(0.1)
end

-- You tracked or untracked a quest yourself: remember it so it's left that way.
-- The game's own tracking right after you accept a quest, or while logging
-- in, doesn't count.
local quietUntil = 0
local function LogOpen()
    for _, name in ipairs({ "QuestLogFrame", "QuestMapFrame", "WorldMapFrame", "QuestLogDetailFrame" }) do
        local f = _G[name]
        if f and f.IsVisible and f:IsVisible() then return true end
    end
    return false
end

-- Your clicks on a check box (the quest log's track boxes), from the
-- game's mouse events. Dec 14: Songblade Search was "pinned by you" on Roast
-- though the user never tracked it: the game tracks a quest by itself, e.g.
-- when you click its pin on the map, and the map being open was taken as
-- you doing it. Now only a shift-click or a click on a check box counts.
-- Shift counts only with a click on a quest (Dec 25: Shift is on the user's
-- key bindings, and the game tracks quests by itself in the middle of a fight).
local lastBoxClick, lastShiftClick, seesClicks = -100, -100, false
local BOX_SECONDS = 1
local function ClickedBox()
    local foci = GetMouseFoci and GetMouseFoci() or { GetMouseFocus and GetMouseFocus() }
    for _, f in ipairs(foci or {}) do
        -- a CheckButton, or the quest log row's own box (its parent's .Checkbox,
        -- which the newer quest log may build as a plain button)
        local ok, box = pcall(function()
            if f:GetObjectType() == "CheckButton" then return true end
            local parent = f.GetParent and f:GetParent()
            return parent ~= nil and rawget(parent, "Checkbox") == f
        end)
        if ok and box then return true end
    end
    return false
end
local QUEST_FRAMES = { "QuestMapFrame", "QuestLogFrame", "QuestLogDetailFrame", "WorldMapFrame", "ObjectiveTrackerFrame", "QuestWatchFrame" }
local function OnQuestFrame()
    local foci = GetMouseFoci and GetMouseFoci() or { GetMouseFocus and GetMouseFocus() }
    for _, f in ipairs(foci or {}) do
        local ok, on = pcall(function()
            for _ = 1, 15 do
                if not f then return false end
                for _, name in ipairs(QUEST_FRAMES) do if _G[name] == f then return true end end
                f = f.GetParent and f:GetParent()
            end
            return false
        end)
        if ok and on then return true end
    end
    return false
end
local function ShiftHeld()
    return (IsShiftKeyDown and IsShiftKeyDown()) or (IsModifiedClick and IsModifiedClick("QUESTWATCHTOGGLE")) or false
end
local function YourClick()
    if seesClicks then
        local now = GetTime()
        return now - lastBoxClick <= BOX_SECONDS or now - lastShiftClick <= BOX_SECONDS
    end
    if ShiftHeld() then return true end
    return LogOpen()   -- no mouse events in this client: the old rule (log or map open)
end
local function YouChanged(questID, added)
    if applying or not questID or GetTime() < quietUntil then return end
    -- The game also adds quests by itself (on accepting, when you make
    -- progress, or when you click a quest's pin on the map). Only count it as
    -- yours when you shift-click or tick its box. Taking a quest off the
    -- tracker counts from anywhere.
    if added and not YourClick() then
        ApplySoon(1)      -- the game added it: put the list back the way it should be
        return
    end
    local manual = Manual()
    manual.fresh[questID] = nil
    if added then
        manual.hide[questID] = nil
        manual.keep[questID] = true
        Sel.Pinned(questID)
    else
        manual.keep[questID] = nil
        manual.hide[questID] = true
        if manual.selected == questID then
            manual.selected = nil
            Sel.dropped = { id = questID, t = GetTime() }
        end
    end
end

-- ==========================================
-- GRAY QUESTS AND THE CLEANUP WINDOW
-- ==========================================

-- Gray quests worth dropping (not class/profession quests, not dungeon or
-- elite ones, not ones whose chain still leads to quests at your level), and
-- gray ones ready to turn in. (Jan 2: the dungeon ones were offered, though
-- the window says they aren't; he dropped two.)
local DungeonOrElite
local function Cleanup()
    local drop, turnIn = {}, {}
    local data = AetherLedger_Data or {}
    for _, q in ipairs(LogQuests()) do
        local d = data[q.id]
        -- the log sometimes says level 0: then our data's
        if Difficulty((q.level or 0) > 0 and q.level or d and d[3] or 0) == "gray" then
            local special = d and d[16]
            local chainLeadsOn = d and d[12] and d[12] > 1 and d[11] and Difficulty(d[11]) ~= "gray"
            if q.complete then
                turnIn[#turnIn + 1] = q
            elseif not special and not chainLeadsOn and not DungeonOrElite(q) then
                drop[#drop + 1] = q
            end
        end
    end
    return drop, turnIn
end

-- ==========================================
-- GREEN QUESTS THAT LEAD NOWHERE (user, Dec 4 14:52; layout A, 14:58)
-- ==========================================
-- Still some XP, so each is your call: offered (never ticked for you) when
-- nothing follows it, and it isn't ready to turn in, a dungeon or elite
-- quest, a class or profession quest, nearly done (3/4 of its objectives),
-- handed in at a stop on your quest route, or done in the zone you're in
-- (Jan 2: Valuable Vantages, just taken and done right there in Hillsbrad).
local NEARLY_DONE = 0.75
local function Level(q)
    if q.level and q.level > 0 then return q.level end
    local d = AetherLedger_Data and AetherLedger_Data[q.id]
    return d and d[3] or 0
end
local function IsGreen(level)
    local me = UnitLevel("player") or 1
    return level > 0 and level <= me - 3 and Difficulty(level) ~= "gray"
end
-- Objectives done / needed, summed (nil when the quest has no counts).
local function Progress(q)
    local done, need = 0, 0
    local list = Q.GetQuestObjectives and select(2, pcall(Q.GetQuestObjectives, q.id))
    if type(list) == "table" and #list > 0 then
        for _, o in ipairs(list) do
            if o.numRequired and o.numRequired > 0 then
                done = done + math.min(o.numFulfilled or 0, o.numRequired); need = need + o.numRequired
            elseif o.finished ~= nil then
                done = done + (o.finished and 1 or 0); need = need + 1
            end
        end
    elseif GetNumQuestLeaderBoards and GetQuestLogLeaderBoard and q.index then
        local ok, n = pcall(GetNumQuestLeaderBoards, q.index)
        for j = 1, (ok and n) or 0 do
            local ok2, text, _, finished = pcall(GetQuestLogLeaderBoard, j, q.index)
            if ok2 and text then
                local a, b = tostring(text):match("(%d+)%s*/%s*(%d+)")
                a, b = tonumber(a), tonumber(b)
                if a and b and b > 0 then done = done + math.min(a, b); need = need + b
                else done = done + (finished and 1 or 0); need = need + 1 end
            end
        end
    end
    if need == 0 then return nil end
    return done, need
end
function DungeonOrElite(q)
    if q.group and q.group > 0 then return true end
    if AetherLedger_DungeonQuests and AetherLedger_DungeonQuests[q.id] then return true end
    if AetherLedger_DungeonZone and q.header and AetherLedger_DungeonZone[q.header] then return true end
    local plan = AetherLedger_Plan and AetherLedger_Plan[q.id]
    if plan and plan[1] == 1 then return true end
    local fn = (Q.GetQuestTagInfo) or GetQuestTagInfo
    if fn then
        local ok, a, b = pcall(fn, q.id)
        if ok and a then
            local tagID, name = a, b
            if type(a) == "table" then
                if a.isElite == true then return true end
                tagID, name = a.tagID, a.tagName
            end
            if tagID == 1 or tagID == 81 or tagID == 62 or name == "Elite" or name == "Group" or name == "Dungeon" then return true end
        end
    end
    return false
end
-- Handed in at one of your route's stops?
local ROUTE_NEAR = 0.06              -- map units: a hub's givers sit closer than this
local function TurnInOnRoute(q)
    local plan = AetherLedger_Plan and AetherLedger_Plan[q.id]
    if not plan or not plan[5] or plan[5] == 0 then return false end
    local api = AetherLedger_API
    local ok, route = false, nil
    if api and api.Route then ok, route = pcall(api.Route) end
    if not ok or type(route) ~= "table" then return false end
    for _, stop in ipairs(route) do
        if stop.map == plan[5] and stop.spot and math.abs(stop.spot.x - plan[6] / 100) < ROUTE_NEAR
            and math.abs(stop.spot.y - plan[7] / 100) < ROUTE_NEAR then
            return true
        end
    end
    return false
end
local function DoneHere(q)
    local map = C_Map and C_Map.GetBestMapForUnit and C_Map.GetBestMapForUnit("player")
    local here = map and (ZoneLevel(map) or map)
    if not here then return false end
    local plan = AetherLedger_Plan and AetherLedger_Plan[q.id]
    return plan and plan[2] == here or ObjectiveZone(q) == here
end
local function GreenCleanup()
    local list = {}
    local data = AetherLedger_Data or {}
    for _, q in ipairs(LogQuests()) do
        local level = Level(q)
        local d = data[q.id]
        if not q.complete and d and IsGreen(level) and not d[16] and (d[12] or 1) <= 1
            and not DungeonOrElite(q) then
            local done, need = Progress(q)
            if not (need and done / need >= NEARLY_DONE) and not TurnInOnRoute(q) and not DoneHere(q) then
                local r = AetherLedger_Rewards and AetherLedger_Rewards.Get and AetherLedger_Rewards.Get(q.id)
                local plan = AetherLedger_Plan and AetherLedger_Plan[q.id]
                list[#list + 1] = { quest = q, level = level, xp = r and r.xp or 0,
                    reward = r and (#(r.items or {}) + #(r.choices or {}) > 0) or false,
                    turnIn = plan and plan[5] ~= 0 and MapName(plan[5]) or nil, done = done, need = need }
            end
        end
    end
    table.sort(list, function(a, b) return a.level < b.level end)
    return list
end
AetherLedger_Tracker_GreenCleanup = GreenCleanup      -- for tests

local function Abandon(q)
    local ok = pcall(function()
        if MODERN and Q.SetSelectedQuest and Q.SetAbandonQuest and Q.AbandonQuest then
            Q.SetSelectedQuest(q.id)
            Q.SetAbandonQuest()
            Q.AbandonQuest()
        else
            SelectQuestLogEntry(q.index)
            SetAbandonQuest()
            AbandonQuest()
        end
    end)
    if ok then print(PREFIX .. "dropped " .. tostring(q.title) .. ".")
    else print(PREFIX .. "WoW didn't let the addon drop " .. tostring(q.title) .. "; abandon it from your quest log.") end
end

local win
local ROWS = 8

local function BuildWindow()
    win = CreateFrame("Frame", "AetherLedgerCleanup", UIParent, "BackdropTemplate")
    win:SetSize(330, 120)
    win:SetPoint("CENTER", UIParent, "CENTER", 0, 80)
    -- The Hub's own layer (it is opened from there), not always on top
    -- (user, Dec 3); toplevel, so clicking a window brings it to the front.
    win:SetFrameStrata("DIALOG")
    win:SetToplevel(true)
    win:SetMovable(true)
    win:SetClampedToScreen(true)
    win:EnableMouse(true)
    win:RegisterForDrag("LeftButton")
    win:SetScript("OnDragStart", win.StartMoving)
    win:SetScript("OnDragStop", function(self)
        self:StopMovingOrSizing()
        if AetherLedger_SavePos then AetherLedger_SavePos(self, "cleanup") end
    end)
    if win.SetBackdrop then
        win:SetBackdrop({ bgFile = "Interface\\Buttons\\WHITE8x8", edgeFile = "Interface\\Buttons\\WHITE8x8", edgeSize = 1 })
        win:SetBackdropColor(0.05, 0.06, 0.09, 0.94)
        win:SetBackdropBorderColor(0.3, 0.65, 1, 0.9)
    end
    AetherDecorate(win, 28)
    if AetherHub_ReadingPane then AetherHub_ReadingPane(win) end   -- text on a soft-edged pane, the mist around it (Dec 15)
    if AetherSkins_Grip then AetherSkins_Grip(win) end   -- corner grip: drag to size it (AetherSkins)
    tinsert(UISpecialFrames, "AetherLedgerCleanup")   -- Esc closes it
    local title = win:CreateFontString(nil, "OVERLAY", "AetherFontNormal")
    title:SetPoint("TOPLEFT", 12, -10)
    title:SetText("|cff4da6ffAetherLedger|r  quest log cleanup")
    AetherCloseButton(win)   -- the one Aether close button (Dec 15)
    win.intro = win:CreateFontString(nil, "OVERLAY", "AetherFontHighlightSmall")
    win.intro:SetPoint("TOPLEFT", title, "BOTTOMLEFT", 0, -8)
    win.intro:SetPoint("RIGHT", win, "RIGHT", -12, 0)
    win.intro:SetJustifyH("LEFT")
    win.rows = {}
    for i = 1, ROWS do
        local row = CreateFrame("Frame", nil, win)
        row:SetHeight(22)
        row.drop = AetherButton(row, nil, true)
        row.drop:SetSize(70, 20)
        row.drop:SetPoint("RIGHT", row, "RIGHT", 0, 0)
        row.text = row:CreateFontString(nil, "OVERLAY", "AetherFontHighlightSmall")
        row.text:SetPoint("LEFT", row, "LEFT", 0, 0)
        row.text:SetPoint("RIGHT", row.drop, "LEFT", -6, 0)
        row.text:SetJustifyH("LEFT")
        -- First click asks "Sure?", a second click within 3 seconds drops the quest.
        row.drop:SetScript("OnClick", function(self)
            if not row.quest then return end
            if self.armed then
                self.armed = false
                Abandon(row.quest)
                C_Timer.After(0.5, function() if win:IsShown() then AetherLedger_Tracker.ShowCleanup() end end)
            else
                self.armed = true
                self:SetText("|cffffb000Sure?|r")
                C_Timer.After(3, function()
                    if self.armed then self.armed = false; self:SetText("Abandon") end
                end)
            end
        end)
        win.rows[i] = row
    end
    -- Layout A (Dec 4): the log count, gray quests, a line, then green ones
    -- with a second line: XP, where it's handed in, how far along.
    win.count = win:CreateFontString(nil, "OVERLAY", "AetherFontNormalSmall")
    win.count:SetJustifyH("LEFT")
    win.count:SetTextColor(1, 0.69, 0)
    win.grayHead = win:CreateFontString(nil, "OVERLAY", "AetherFontHighlightSmall")
    win.grayHead:SetJustifyH("LEFT")
    win.greenHead = win:CreateFontString(nil, "OVERLAY", "AetherFontHighlightSmall")
    win.greenHead:SetJustifyH("LEFT")
    win.rule = win:CreateTexture(nil, "ARTWORK")
    win.rule:SetColorTexture(0.16, 0.2, 0.29, 1)
    win.rule:SetHeight(1)
    win.greens = {}
    for i = 1, ROWS do
        local row = CreateFrame("Frame", nil, win)
        row:SetHeight(36)
        row.drop = AetherButton(row, nil, true)
        row.drop:SetSize(70, 20)
        row.drop:SetPoint("RIGHT", row, "RIGHT", 0, 0)
        row.text = row:CreateFontString(nil, "OVERLAY", "AetherFontHighlightSmall")
        row.text:SetPoint("TOPLEFT", row, "TOPLEFT", 0, -1)
        row.text:SetJustifyH("LEFT")
        row.tag = row:CreateFontString(nil, "OVERLAY", "AetherFontNormalSmall")
        row.tag:SetPoint("LEFT", row.text, "RIGHT", 6, 0)
        row.tag:SetTextColor(1, 0.69, 0)
        row.sub = row:CreateFontString(nil, "OVERLAY", "AetherFontHighlightSmall")
        row.sub:SetPoint("TOPLEFT", row.text, "BOTTOMLEFT", 0, -3)
        row.sub:SetPoint("RIGHT", row.drop, "LEFT", -6, 0)
        row.sub:SetJustifyH("LEFT")
        row.sub:SetTextColor(0.55, 0.57, 0.63)
        row.drop:SetScript("OnClick", function(self)
            if not row.quest then return end
            if self.armed then
                self.armed = false
                Abandon(row.quest)
                C_Timer.After(0.5, function() if win:IsShown() then AetherLedger_Tracker.ShowCleanup() end end)
            else
                self.armed = true
                self:SetText("|cffffb000Sure?|r")
                C_Timer.After(3, function()
                    if self.armed then self.armed = false; self:SetText("Abandon") end
                end)
            end
        end)
        win.greens[i] = row
    end
    win.footer = win:CreateFontString(nil, "OVERLAY", "AetherFontHighlightSmall")
    win.footer:SetJustifyH("LEFT")
    win:Hide()
end

local function GrayText(q)
    return string.format("|cff9d9d9d[%d]|r %s", q.level, tostring(q.title))
end

AetherLedger_Tracker = {}
-- For the counter under the tracker (AetherLedger_TrackerLook).
function AetherLedger_Tracker.GroupQuests() return groupHidden, showGroup end
function AetherLedger_Tracker.ZoneTotal() return zoneTotal end
-- Soloable dungeons (AetherLedger_Solo, AetherLedger_TrackerLook, the Hub).
function AetherLedger_Tracker.SoloOf(questID) return questID and soloOf[questID] end
function AetherLedger_Tracker.SoloQuests(name) return soloQuests[name] or {} end
AetherLedger_Tracker.DungeonLevels = DungeonLevels
AetherLedger_Tracker.Soloable = Soloable
AetherLedger_Tracker.SoloMargin = SoloMargin
AetherLedger_Tracker.SoloOn = SoloOn
-- Every dungeon you can solo at this level, lowest first: { name, low, top }.
function AetherLedger_Tracker.SoloableDungeons(level)
    local out = {}
    if not AetherLedger_DungeonLevels then return out end
    for name in pairs(AetherLedger_DungeonLevels) do
        if Soloable(name, level) then
            local n, low, top = DungeonLevels(name)
            out[#out + 1] = { name = n, low = low, top = top }
        end
    end
    table.sort(out, function(a, b) if a.top ~= b.top then return a.top < b.top end return a.name < b.name end)
    return out
end
-- The quest you clicked (nil: none), and picking one.
function AetherLedger_Tracker.Selected() return Sel.Get() end
function AetherLedger_Tracker.Select(id)
    id = tonumber(id)
    if not id or id <= 0 or Sel.Get() == id then return end
    Sel.Set(id)
    lastWantKey = nil
    ApplySoon(0)
end
-- Keep these quests on the tracker, as if you'd tracked them yourself (Track Quests).
function AetherLedger_Tracker.Keep(ids)
    local manual = Manual()
    for _, id in ipairs(ids or {}) do manual.hide[id] = nil; manual.keep[id] = true; Sel.Pinned(id) end
    lastWantKey = nil
    ApplySoon(0)
end
function AetherLedger_Tracker.Refresh() lastWantKey = nil; ApplySoon(0) end
function AetherLedger_Tracker.ToggleGroup()
    showGroup = not showGroup
    lastWantKey = nil
    ApplySoon(0)
end
-- Difficulty color names for the counter: red, orange, gold (your level),
-- green, gray. Forever's log level is 0, so the title's "[30+]" counts.
function AetherLedger_Tracker.Tier(level)
    local d = Difficulty(level)
    if d == "red" or d == "orange" or d == "gray" then return d end
    return (level >= (UnitLevel("player") or 1) - 2) and "gold" or "green"
end
AetherLedger_Tracker.Progress = function(id, index) return Progress({ id = id, index = index }) end
function AetherLedger_Tracker.IsClassQuest(id)
    if not id then return false end
    local q = { id = id }
    if MODERN and Q.GetLogIndexForQuestID then
        local index = Q.GetLogIndexForQuestID(id)
        if index and index > 0 then
            for i = index - 1, 1, -1 do
                local info = Q.GetInfo(i)
                if info and info.isHeader then q.header = info.title; break end
            end
        end
    else
        for _, entry in ipairs(LogQuests()) do
            if entry.id == id then q.header = entry.header; break end
        end
    end
    return ClassOrProfession(q) == "c"
end

-- The zone a finished quest from here is handed in (nil if it's handed in here),
-- for the tracker look's "Ready for turn-in: <zone>".
function AetherLedger_Tracker.ElsewhereZone(questID) return questID and elsewhereZone[questID] end

-- Quests in your log, and how many it can hold.
local function LogCount()
    local n = #LogQuests()
    local max = (Q.GetMaxNumQuestsCanAccept and select(2, pcall(Q.GetMaxNumQuestsCanAccept)))
    if type(max) ~= "number" then max = (type(MAX_QUESTS) == "number" and MAX_QUESTS) or 40 end
    return n, max
end
AetherLedger_Tracker_LogCount = LogCount      -- for tests

local function Number(n)
    n = math.floor((n or 0) + 0.5)
    local s = tostring(n)
    while true do
        local t, k = s:gsub("^(%d+)(%d%d%d)", "%1,%2")
        s = t
        if k == 0 then return s end
    end
end

function AetherLedger_Tracker.ShowCleanup()
    if not win then BuildWindow() end
    local drop, turnIn = Cleanup()
    local green = GreenCleanup()
    local n, max = LogCount()
    win.count:ClearAllPoints(); win.count:SetPoint("TOPLEFT", win, "TOPLEFT", 12, -36)
    win.count:SetText(string.format("Quest log %d / %d", n, max))
    win.intro:ClearAllPoints()
    win.intro:SetPoint("TOPLEFT", win.count, "BOTTOMLEFT", 0, -8)
    win.intro:SetPoint("RIGHT", win, "RIGHT", -12, 0)
    win.intro:SetText((#drop == 0 and #green == 0) and "Nothing to drop: no gray quests, and no green ones that lead nowhere." or "")
    local y = -36 - 14 - 8 - ((#drop == 0 and #green == 0) and (win.intro:GetStringHeight() + 8) or 0)
    -- gray
    win.grayHead:ClearAllPoints()
    if #drop > 0 then
        win.grayHead:SetPoint("TOPLEFT", win, "TOPLEFT", 12, y)
        win.grayHead:SetText("|cffffffffGray: almost no XP now|r")
        win.grayHead:Show()
        y = y - 20
    else
        win.grayHead:Hide()
    end
    for i, row in ipairs(win.rows) do
        local q = drop[i]
        row.quest = q
        if q then
            row:ClearAllPoints()
            row:SetPoint("TOPLEFT", win, "TOPLEFT", 12, y)
            row:SetPoint("RIGHT", win, "RIGHT", -12, 0)
            row.text:SetText(GrayText(q))
            row.drop.armed = false
            row.drop:SetText("Abandon")
            row:Show()
            y = y - 24
        else
            row:Hide()
        end
    end
    -- green
    win.rule:ClearAllPoints()
    if #green > 0 then
        if #drop > 0 then
            y = y - 6
            win.rule:SetPoint("TOPLEFT", win, "TOPLEFT", 12, y)
            win.rule:SetPoint("RIGHT", win, "RIGHT", -12, 0)
            win.rule:Show()
            y = y - 10
        else
            win.rule:Hide()
        end
        win.greenHead:SetPoint("TOPLEFT", win, "TOPLEFT", 12, y)
        win.greenHead:SetText("|cffffffffGreen, nothing follows it: still some XP|r")
        win.greenHead:Show()
        y = y - 20
    else
        win.rule:Hide(); win.greenHead:Hide()
    end
    for i, row in ipairs(win.greens) do
        local g = green[i]
        row.quest = g and g.quest
        if g then
            row:ClearAllPoints()
            row:SetPoint("TOPLEFT", win, "TOPLEFT", 12, y)
            row:SetPoint("RIGHT", win, "RIGHT", -12, 0)
            row.text:SetText(string.format("|cff40bf40[%d] %s|r", g.level, tostring(g.quest.title)))
            row.tag:SetText(g.reward and "reward" or "")
            local parts = {}
            if g.xp and g.xp > 0 then parts[#parts + 1] = "~" .. Number(g.xp) .. " XP" end
            if g.turnIn then parts[#parts + 1] = "turn in: " .. g.turnIn end
            if g.need then parts[#parts + 1] = g.done .. "/" .. g.need end
            row.sub:SetText(table.concat(parts, "   \194\183   "))
            row.drop.armed = false
            row.drop:SetText("Abandon")
            row:Show()
            y = y - 40
        else
            row:Hide()
        end
    end
    local notes = {}
    if #drop > ROWS then notes[#notes + 1] = "...and " .. (#drop - ROWS) .. " more gray quests after these." end
    if #green > ROWS then notes[#notes + 1] = "...and " .. (#green - ROWS) .. " more green quests after these." end
    if #turnIn > 0 then
        local names = {}
        for _, q in ipairs(turnIn) do names[#names + 1] = GrayText(q) end
        notes[#notes + 1] = "Ready to turn in (worth the XP): " .. table.concat(names, ", ")
    end
    notes[#notes + 1] = "|cff888888Not listed: ready to turn in, dungeon and elite, class and profession quests, quests nearly done, ones that lead on, ones you do in this zone, and ones handed in at a stop on your route.|r"
    win.footer:ClearAllPoints()
    win.footer:SetPoint("TOPLEFT", win, "TOPLEFT", 12, y - 6)
    win.footer:SetPoint("RIGHT", win, "RIGHT", -12, 0)
    win.footer:SetText(table.concat(notes, "\n"))
    win:SetWidth(380)
    win:SetHeight(-y + win.footer:GetStringHeight() + 22)
    if AetherLedger_PlaceBeside then AetherLedger_PlaceBeside(win, { "CENTER", UIParent, "CENTER", 0, 80 }, "cleanup") end
    win:Show(); win:Raise()
    C_Timer.After(0, function()          -- again once the text has wrapped to its real height
        if win:IsShown() then win:SetHeight(-y + win.footer:GetStringHeight() + 22) end
    end)
end

-- Gray quests to drop, for the suggestion window.
function AetherLedger_Tracker.Gray()
    local drop = Cleanup()
    return drop
end

AetherLedger_Tracker.Apply = Apply

-- /ledger tracker: every quest in your log and why it is or isn't tracked.
function AetherLedger_Tracker.Explain()
    local manual = Manual()
    local _, hereZone = Here()
    BuildObjectiveIndex(hereZone)
    print(PREFIX .. "quest tracker, you're level " .. (UnitLevel("player") or "?") .. " in " .. tostring(MapName(hereZone)) .. ":")
    for _, q in ipairs(LogQuests()) do
        local home = ZonesOf(q)
        local turnIn = TurnInOf(q)
        local why = {}
        why[#why + 1] = Difficulty(q.level)
        if q.complete then why[#why + 1] = "ready, hand in: " .. tostring(MapName(turnIn) or "?") end
        why[#why + 1] = (ObjectiveZone(q) and "objectives in: " or "zone: ") .. tostring(MapName(home) or "?")
        if not q.complete and not ObjectiveZone(q) then why[#why + 1] = "(the map shows no objective area)" end
        if manual.selected == q.id then why[#why + 1] = "selected by you (shown in every zone)" end
        if manual.keep[q.id] then why[#why + 1] = "pinned by you (shown in its own zones)" end
        if manual.fresh[q.id] then why[#why + 1] = "just accepted (until you open the map)" end
        if manual.hide[q.id] then why[#why + 1] = "hidden by you" end
        local kind = GroupKind(q)
        if kind then why[#why + 1] = kind end
        -- What the game says (Dec 14: to see whether Forever reports elite in isElite).
        local fn = (Q and Q.GetQuestTagInfo) or GetQuestTagInfo
        local ok, a, b = false, nil, nil
        if fn then ok, a, b = pcall(fn, q.id) end
        if ok and type(a) == "table" then
            why[#why + 1] = "tag " .. tostring(a.tagID) .. "/" .. tostring(a.tagName) .. (a.isElite and "/isElite" or "")
        elseif ok and a then
            why[#why + 1] = "tag " .. tostring(a) .. "/" .. tostring(b)
        end
        if (tonumber(q.group) or 0) > 0 then why[#why + 1] = "group " .. tostring(q.group) end
        print(string.format("  %s [%d] %s - %s", q.watched and "|cff33dd66tracked|r" or "|cff888888-|r",
            q.level, tostring(q.title), table.concat(why, ", ")))
    end
end

-- ==========================================
-- EVENTS
-- ==========================================

-- Older quest log: there's no event for your own tracking changes, so watch the calls.
if not MODERN and hooksecurefunc and AddQuestWatch and RemoveQuestWatch then
    local function Changed(index, added)
        if applying or not index then return end
        local title, _, _, _, _, _, _, id = GetQuestLogTitle(index)
        YouChanged(id or title, added)
    end
    hooksecurefunc("AddQuestWatch", function(index) Changed(index, true) end)
    hooksecurefunc("RemoveQuestWatch", function(index) Changed(index, false) end)
end

-- Opening the world map ends the "just accepted" stay: the tracker goes back
-- to your zone's quests (user, Nov 28), when you close it (Dec 24: not
-- while it's open, see MapOpen). The map loads on demand, so this hooks it
-- at login and again when Blizzard's map addon loads.
local mapHooked
local function HookMap()
    if mapHooked or not (WorldMapFrame and WorldMapFrame.HookScript) then return end
    mapHooked = true
    WorldMapFrame:HookScript("OnShow", function()
        local manual = Manual()
        if next(manual.fresh) then
            for id in pairs(manual.fresh) do manual.fresh[id] = nil end
            waitingForMap = true
        end
    end)
    WorldMapFrame:HookScript("OnHide", function()
        if waitingForMap then waitingForMap = false; ApplySoon(0) end
    end)
end

local events = CreateFrame("Frame")
for _, event in ipairs({ "ADDON_LOADED", "PLAYER_LOGIN", "PLAYER_ENTERING_WORLD", "QUEST_ACCEPTED", "QUEST_TURNED_IN", "QUEST_REMOVED", "PLAYER_LEVEL_UP",
    "PLAYER_REGEN_ENABLED", "QUEST_WATCH_LIST_CHANGED", "ZONE_CHANGED_NEW_AREA", "PLAYER_CONTROL_GAINED",
    "QUEST_DETAIL", "QUEST_PROGRESS", "QUEST_COMPLETE", "QUEST_GREETING", "GOSSIP_SHOW" }) do
    pcall(events.RegisterEvent, events, event)
end
seesClicks = pcall(events.RegisterEvent, events, "GLOBAL_MOUSE_DOWN") and true or false
events:SetScript("OnEvent", function(_, event, arg1, arg2)
    if event == "GLOBAL_MOUSE_DOWN" then
        if ClickedBox() then lastBoxClick = GetTime() end
        if ShiftHeld() and OnQuestFrame() then lastShiftClick = GetTime() end
        return
    end
    if event == "ADDON_LOADED" then
        HookMap()
        return
    end
    if event == "QUEST_DETAIL" or event == "QUEST_PROGRESS" or event == "QUEST_COMPLETE" or event == "QUEST_GREETING" or event == "GOSSIP_SHOW" then
        Sel.Talk()
        return
    end
    if event == "QUEST_TURNED_IN" then Sel.TurnedIn(tonumber(arg1)) end
    if event == "PLAYER_LOGIN" then
        HookMap()
        quietUntil = GetTime() + 10
        -- A first pass soon after a /reload (so the hand-in line shows right
        -- away), and the usual one at 6 s once the quest data has settled.
        ApplySoon(1.5)
        C_Timer.After(6, function() ApplySoon(0) end)
    elseif event == "PLAYER_ENTERING_WORLD" then
        -- While the loading screen is still up: the gold divider, the check
        -- marks and the turn-in zones are in place when it lifts (they came
        -- ~0.5 s after it, video Nov 25 17:06). The 1.5 s and 6 s passes stay
        -- for quest data that arrives late.
        pcall(Apply)
    elseif event == "PLAYER_REGEN_ENABLED" then
        if waitingForCombat then waitingForCombat = false; ApplySoon(1) end
    elseif event == "QUEST_WATCH_LIST_CHANGED" then
        YouChanged(arg1, arg2)                         -- newer tracker: (questID, added)
    elseif event == "ZONE_CHANGED_NEW_AREA" then
        -- Wait until you've been in the new zone for 5 seconds (no flicker along borders).
        local _, zone = Here()
        C_Timer.After(5, function()
            local _, now = Here()
            if now == zone then ApplySoon(0) end
        end)
    elseif event == "QUEST_ACCEPTED" then
        lastAccepted = tonumber(arg2) or tonumber(arg1)     -- (questID) newer, (logIndex, questID) older
        Sel.Accepted(lastAccepted)
        quietUntil = GetTime() + 2
        ApplySoon(1.5)   -- after the game's own auto-tracking of the new quest
        C_Timer.After(1, function() pcall(AetherLedger_Tracker.NearFull) end)
    else
        ApplySoon(1)
    end
end)

-- Your log nearly full (Dec 4): the cleanup window opens by itself, once
-- each time the log fills up to NEAR_FULL free slots or fewer, if there's
-- anything to drop. AetherLedgerDB.cleanupNearFull = false turns it off.
local NEAR_FULL = 5
local nearFullArmed = true
function AetherLedger_Tracker.NearFull()
    local n, max = LogCount()
    if n < max - NEAR_FULL then nearFullArmed = true; return false end
    if not nearFullArmed or (AetherLedgerDB and AetherLedgerDB.cleanupNearFull == false) then return false end
    if InCombatLockdown and InCombatLockdown() then return false end      -- next quest you accept
    local drop = Cleanup()
    if #drop == 0 and #GreenCleanup() == 0 then return false end
    nearFullArmed = false
    AetherLedger_Tracker.ShowCleanup()
    return true
end
