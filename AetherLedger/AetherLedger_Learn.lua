-- AetherLedger: learns quests our built-in data doesn't have (or has only in
-- part), from every character on the account (user, Nov 29: "any playing
-- character, info should be stored centrally to feed the addons for other
-- characters"). WoW Forever loads account-wide saved variables for every
-- character (checked in the user's WTF folder, Nov 27), so what Jay learns
-- Soup sees at once.
--
-- What it learns, per quest (AetherLedgerDB.learned.quests[questID]):
--   accept   name, quest level, the lowest level it was taken at, the giver
--            (NPC or object, or "item" for quests started from an item), the
--            giver's spot, faction, the quest log heading (a class or
--            profession heading makes it a class/profession quest), elite
--   in log   where its objectives are (the world map's quest area)
--   turn-in  who took it and where
--   chain    taken from the same NPC right after a turn-in = follow-up
-- Learned data only fills gaps: built-in entries are never overwritten. It
-- is merged into AetherLedger_Data (givers), AetherLedger_Plan (objective
-- and turn-in spots) and AetherLedger_Zones (tracker zones) when the addon
-- loads, and again each time something new is learned, so the tracker, the
-- route planner, zone suggestions and directions all use it.
-- This file loads before AetherLedger.lua: its ADDON_LOADED merge runs before
-- any other part of Ledger reads the data.

AetherLedger_Learn = {}
local L = AetherLedger_Learn

local DATA = AetherLedger_Data or {}
local PLAN = AetherLedger_Plan or {}
local ZONES = AetherLedger_Zones or {}
AetherLedger_Data, AetherLedger_Plan, AetherLedger_Zones = DATA, PLAN, ZONES

-- Which entries came with the addon (so a learned one can be updated later
-- and a cleared one taken out again).
local seedData, seedPlan, seedZones = {}, {}, {}
for id in pairs(DATA) do seedData[id] = true end
for id in pairs(PLAN) do seedPlan[id] = true end
for id in pairs(ZONES) do seedZones[id] = true end

local SKILL_BY_NAME = { ["First Aid"] = 129, ["Blacksmithing"] = 164, ["Leatherworking"] = 165, ["Alchemy"] = 171,
    ["Herbalism"] = 182, ["Cooking"] = 185, ["Mining"] = 186, ["Tailoring"] = 197, ["Engineering"] = 202,
    ["Enchanting"] = 333, ["Fishing"] = 356, ["Skinning"] = 393, ["Jewelcrafting"] = 755 }

local PENDING_SECONDS = 60     -- a quest dialog's giver counts for an accept this long
local CHAIN_SECONDS = 60       -- an accept this soon after a turn-in at the same NPC = follow-up
local SCAN_SECONDS = 5         -- objective areas: at most one map scan this often

local function DB()
    AetherLedgerDB = AetherLedgerDB or {}
    local l = AetherLedgerDB.learned
    if type(l) ~= "table" then l = { v = 1 }; AetherLedgerDB.learned = l end
    if type(l.quests) ~= "table" then l.quests = {} end
    return l
end

local function CharKey()
    local name = UnitName("player") or "Unknown"
    local realm = (GetRealmName and GetRealmName()) or ""
    return realm ~= "" and (name .. "-" .. realm) or name
end

local function Now() return (GetTime and GetTime()) or 0 end

-- Where you are: map, x, y (x, y in percent), or nil (instances).
local function Here()
    local map = C_Map and C_Map.GetBestMapForUnit and C_Map.GetBestMapForUnit("player")
    if not map then return nil end
    local pos = C_Map.GetPlayerMapPosition and C_Map.GetPlayerMapPosition(map, "player")
    if not pos then return nil end
    local x, y = pos:GetXY()
    if not (x and y) or (x == 0 and y == 0) then return nil end
    return map, math.floor(x * 1000 + 0.5) / 10, math.floor(y * 1000 + 0.5) / 10
end

local function Side()
    local f = UnitFactionGroup and UnitFactionGroup("player")
    return (f == "Alliance" and "A") or (f == "Horde" and "H") or nil
end

-- The NPC or object you're talking to: name, kind ("npc", "object"), or nil.
-- A quest a party member shares shows that player as the one you talk to:
-- then the kind is "shared" (no giver, no spot; objectives and the turn-in
-- are still learned).
local function Talker()
    for _, unit in ipairs({ "questnpc", "npc" }) do
        local ok, exists = pcall(UnitExists, unit)
        if ok and exists then
            local name = UnitName(unit)
            local guid = UnitGUID and UnitGUID(unit)
            local okp, isPlayer = pcall(UnitIsPlayer, unit)
            if (type(guid) == "string" and guid:find("^Player")) or (okp and isPlayer == true) then
                return nil, "shared"
            end
            local kind = (type(guid) == "string" and guid:find("^GameObject")) and "object" or "npc"
            if name and name ~= "" then return name, kind end
        end
    end
end

-- Quests in your log: { [id] = { title, level, header, complete, group } }.
local function LogQuests()
    local list, header = {}, nil
    local Q = C_QuestLog
    local n = (Q and Q.GetNumQuestLogEntries and Q.GetNumQuestLogEntries())
        or (GetNumQuestLogEntries and GetNumQuestLogEntries()) or 0
    for i = 1, n do
        local title, level, isHeader, complete, id, group
        if Q and Q.GetInfo then
            local info = Q.GetInfo(i)
            if info then
                title, level, isHeader, id, group = info.title, info.level, info.isHeader, info.questID, info.suggestedGroup
                if id and Q.IsComplete then complete = Q.IsComplete(id) end
            end
        elseif GetQuestLogTitle then
            local c
            title, level, group, isHeader, _, c, _, id = GetQuestLogTitle(i)
            complete = (c == 1 or c == true)
        end
        if title then
            if isHeader then
                header = title
            elseif id then
                list[id] = { title = title, level = level, header = header, complete = complete and true or false,
                    group = (group and group > 0) and group or nil }
            end
        end
    end
    return list
end

local function Elite(id, q)
    if q and q.group then return true end
    local Q = C_QuestLog
    if Q and Q.GetQuestTagInfo then
        local ok, tag = pcall(Q.GetQuestTagInfo, id)
        if ok and type(tag) == "table" and (tag.isElite or tag.tagID == 1) then return true end
    end
    return false
end

-- Does our data miss anything about this quest that we could learn?
local function Gap(id)
    if not seedData[id] then return true end
    local p = seedPlan[id] and PLAN[id]
    if not p or (p[2] or 0) == 0 or (p[5] or 0) == 0 then return true end
    local z = seedZones[id] and ZONES[id]
    if not z or (z[1] or 0) == 0 or (z[2] or 0) == 0 then return true end
    return false
end
L.Gap = Gap

local function Record(id)
    local db = DB()
    local r = db.quests[id]
    if not r then r = { by = {}, sides = {} }; db.quests[id] = r end
    r.by = r.by or {}; r.sides = r.sides or {}
    r.by[CharKey()] = true
    local s = Side()
    if s then r.sides[s] = true end
    r.t = time and time() or 0
    return r
end

-- What the log tells us about a quest: name, level, heading, class or
-- profession, elite.
local function FromLog(r, id, q)
    if not q then return end
    r.name = r.name or q.title
    r.level = q.level or r.level
    r.header = q.header or r.header
    if Elite(id, q) then r.elite = true end
    local className, _, classID = UnitClass("player")
    if q.header and className and q.header == className and classID then r.class = classID end
    if q.header and SKILL_BY_NAME[q.header] then r.skill = SKILL_BY_NAME[q.header] end
end

-- ==========================================
-- MERGE INTO THE DATA TABLES
-- ==========================================

local function SideText(sides)
    local t = ""
    if sides and sides.A then t = t .. "A" end
    if sides and sides.H then t = t .. "H" end
    return t
end

local function MergeOne(id, r)
    if type(r) ~= "table" then return end
    -- giver data (only for quests picked up from someone, not from items)
    if not seedData[id] and r.name and r.map and r.giver and r.kind ~= "item" then
        local classes = r.class and 2 ^ (r.class - 1) or 0
        local kind = (r.class and "c") or (r.skill and "p") or nil
        local lvl = r.level or r.req or 1
        DATA[id] = { r.name, r.req or lvl, lvl, r.map, r.x or 50, r.y or 50, r.giver, SideText(r.sides),
            0, classes, lvl, 1, r.pre and { r.pre } or nil, nil, nil, kind, r.skill, nil }
    end
    -- objective and turn-in spots: fill what's missing
    local p = PLAN[id]
    if not p then
        if r.obj or r.turn or r.elite then
            p = { r.elite and 1 or 0, 0, 0, 0, 0, 0, 0 }
            PLAN[id] = p
        end
    end
    if p then
        if not seedPlan[id] and r.elite then p[1] = 1 end
        if (p[2] or 0) == 0 and r.obj then p[2], p[3], p[4] = r.obj[1], r.obj[2], r.obj[3] end
        if (p[5] or 0) == 0 and r.turn then p[5], p[6], p[7] = r.turn[1], r.turn[2], r.turn[3] end
    end
    -- tracker zones: home (objectives, else giver), turn-in
    local home = (r.obj and r.obj[1]) or r.map
    local turn = r.turn and r.turn[1]
    if home or turn then
        local z = ZONES[id]
        if not z then z = { 0, 0 }; ZONES[id] = z end
        if (z[1] or 0) == 0 and home then z[1] = home end
        if (z[2] or 0) == 0 and turn then z[2] = turn end
    end
end

function L.Merge()
    for id, r in pairs(DB().quests) do pcall(MergeOne, id, r) end
end

local function Changed(id)
    pcall(MergeOne, id, DB().quests[id])
    if AetherLedger_API and AetherLedger_API.Refresh then pcall(AetherLedger_API.Refresh) end
end

-- ==========================================
-- LEARNING
-- ==========================================

local pending      -- the quest dialog you're looking at: { giver, kind, map, x, y, t }
local turning      -- the reward dialog: { giver, map, x, y, t }
local lastTurnIn   -- { id, giver, t }
local lastScan = -100

local function OnDetail()
    local name, kind = Talker()
    local map, x, y = Here()
    if kind == "shared" then map, x, y = nil, nil, nil end
    pending = { giver = name, kind = kind or "item", map = map, x = x, y = y, t = Now() }
end

-- "AetherLedger learned: <quest>" in chat, the first time any of your
-- characters learns a quest (user, Nov 29). AetherLedgerDB.learnNotice =
-- false turns it off (Hub switch, /ledger learnchat).
local function Notice(r)
    if AetherLedgerDB and AetherLedgerDB.learnNotice == false then return end
    if not (r and r.name) or r.told then return end
    r.told = true
    print("|cff4da6ffAetherLedger:|r learned a new quest: |cffffb000" .. r.name .. "|r")
end

local function OnAccepted(id)
    -- a built-in quest's giver is known already: only its gaps (objective
    -- area, turn-in) are learned, later
    if not id or seedData[id] then return end
    local p = pending
    if p and Now() - p.t > PENDING_SECONDS then p = nil end
    pending = nil
    local lvl = UnitLevel("player")
    -- the log needs a moment to list the new quest
    C_Timer.After(1, function()
        local r = Record(id)
        FromLog(r, id, LogQuests()[id])
        if C_QuestLog and C_QuestLog.GetTitleForQuestID and not r.name then
            local ok, t = pcall(C_QuestLog.GetTitleForQuestID, id)
            if ok and type(t) == "string" and t ~= "" then r.name = t end
        end
        if lvl and (not r.req or lvl < r.req) then r.req = lvl end
        Notice(r)
        if p and p.kind ~= "shared" then
            if not r.giver or p.kind ~= "item" then
                r.kind = p.kind
                r.giver = p.giver or r.giver
                if p.map then r.map, r.x, r.y = p.map, p.x, p.y end
            end
            if lastTurnIn and p.giver and lastTurnIn.giver == p.giver and lastTurnIn.id ~= id
                and Now() - lastTurnIn.t <= CHAIN_SECONDS then
                r.pre = r.pre or lastTurnIn.id
            end
        end
        Changed(id)
    end)
end

local function OnComplete()
    local name = Talker()     -- nil for a player (a turn-in is always at an NPC)
    local map, x, y = Here()
    turning = { giver = name, map = map, x = x, y = y, t = Now() }
end

local function OnTurnedIn(id)
    if not id then return end
    local t = turning
    if t and Now() - t.t > PENDING_SECONDS then t = nil end
    turning = nil
    local giver = (t and t.giver) or Talker()
    lastTurnIn = { id = id, giver = giver, t = Now() }
    if not Gap(id) then return end
    local map, x, y
    if t and t.map then map, x, y = t.map, t.x, t.y else map, x, y = Here() end
    if not map then return end
    local r = Record(id)
    r.turn = { map, x, y, giver }
    Changed(id)
end

-- Objective areas of unfinished quests in your log, from the world map's
-- quest areas on the map you're in (finished quests show their turn-in there
-- instead, so they're skipped).
local function ScanObjectives(force)
    if not force and Now() - lastScan < SCAN_SECONDS then return end
    lastScan = Now()
    local Q = C_QuestLog
    if not (Q and Q.GetQuestsOnMap) then return end
    local log = LogQuests()
    local wanted
    for id, q in pairs(log) do
        local r = DB().quests[id]
        if Gap(id) and not q.complete and not (r and r.obj) then
            local p = PLAN[id]
            if not p or (p[2] or 0) == 0 then wanted = wanted or {}; wanted[id] = q end
        end
    end
    -- quests in the log we never saw accepted (taken before this version):
    -- learn what the log says
    for id, q in pairs(log) do
        if not seedData[id] and not DB().quests[id] then
            local r = Record(id)
            FromLog(r, id, q)
            r.req = r.req or UnitLevel("player")
            Notice(r)
            Changed(id)
        end
    end
    -- Finished quests with no known turn-in: the map marks where they're
    -- handed in. Look on every zone of this continent, since a delivery is
    -- usually handed in somewhere else (Dec 1 05:01: "Trek to Ashenvale").
    local turnWanted
    for id, q in pairs(log) do
        local r = DB().quests[id]
        local p = PLAN[id]
        if q.complete and Gap(id) and not (r and r.turn) and (not p or (p[5] or 0) == 0) then
            turnWanted = turnWanted or {}; turnWanted[id] = q
        end
    end
    if turnWanted then
        local maps, here = {}, C_Map.GetBestMapForUnit and C_Map.GetBestMapForUnit("player")
        local m = here
        for _ = 1, 4 do
            if not m then break end
            maps[#maps + 1] = m
            local mi = C_Map.GetMapInfo and C_Map.GetMapInfo(m)
            if mi and mi.mapType and mi.mapType <= 2 then
                if C_Map.GetMapChildrenInfo then
                    local ok, kids = pcall(C_Map.GetMapChildrenInfo, m, 3)
                    if ok and type(kids) == "table" then
                        for _, k in ipairs(kids) do if k.mapID ~= here then maps[#maps + 1] = k.mapID end end
                    end
                end
                break
            end
            m = mi and mi.parentMapID
        end
        for _, map in ipairs(maps) do
            local ok, list = pcall(Q.GetQuestsOnMap, map)
            if ok and type(list) == "table" then
                for _, info in ipairs(list) do
                    local id = info.questID
                    if id and turnWanted[id] and type(info.x) == "number" and type(info.y) == "number" and info.x > 0 then
                        local r = Record(id)
                        FromLog(r, id, turnWanted[id])
                        r.turn = { map, math.floor(info.x * 1000 + 0.5) / 10, math.floor(info.y * 1000 + 0.5) / 10 }
                        turnWanted[id] = nil
                        Changed(id)
                    end
                end
            end
        end
    end
    if not wanted then return end
    local map = C_Map.GetBestMapForUnit and C_Map.GetBestMapForUnit("player")
    for _ = 1, 3 do
        if not map then break end
        local ok, list = pcall(Q.GetQuestsOnMap, map)
        if ok and type(list) == "table" then
            for _, info in ipairs(list) do
                local id = info.questID
                if id and wanted[id] and type(info.x) == "number" and type(info.y) == "number" and info.x > 0 then
                    local r = Record(id)
                    FromLog(r, id, wanted[id])
                    r.obj = { map, math.floor(info.x * 1000 + 0.5) / 10, math.floor(info.y * 1000 + 0.5) / 10 }
                    wanted[id] = nil
                    Changed(id)
                end
            end
        end
        local mi = C_Map.GetMapInfo and C_Map.GetMapInfo(map)
        map = mi and mi.parentMapID
        if not mi or (mi.mapType and mi.mapType <= 2) then break end
    end
end

-- ==========================================
-- FOR THE HUB AND /ledger learned
-- ==========================================

-- quests learned, characters that learned them, quests with a giver
function L.Count()
    local n, chars, givers = 0, {}, 0
    for _, r in pairs(DB().quests) do
        n = n + 1
        for c in pairs(r.by or {}) do chars[c] = true end
        if r.giver and r.kind ~= "item" then givers = givers + 1 end
    end
    local nc = 0
    for _ in pairs(chars) do nc = nc + 1 end
    return n, nc, givers
end

function L.Summary()
    local n, nc = L.Count()
    if n == 0 then return "No quests learned yet. Quests missing from Ledger's data are learned as any of your characters takes them." end
    return string.format("%d %s learned by %d %s (shared by all your characters).",
        n, n == 1 and "quest" or "quests", nc, nc == 1 and "character" or "characters")
end

function L.Lines()
    local out = { L.Summary() }
    local ids = {}
    for id in pairs(DB().quests) do ids[#ids + 1] = id end
    table.sort(ids)
    for _, id in ipairs(ids) do
        local r = DB().quests[id]
        local function spot(s) return s and string.format("map %d (%.0f, %.0f)", s[1], s[2] or 0, s[3] or 0) or "?" end
        out[#out + 1] = string.format("  [%d] %s (%s): from %s at %s; objectives %s; turn in %s%s", id,
            tostring(r.name or "?"), tostring(r.level or "?"),
            r.kind == "item" and "an item" or tostring(r.giver or "?"),
            r.map and spot({ r.map, r.x, r.y }) or "?", spot(r.obj),
            r.turn and (tostring(r.turn[4] or "?") .. " at " .. spot(r.turn)) or "?",
            r.pre and (", after [" .. r.pre .. "]") or "")
    end
    return out
end

-- Forget everything learned. Merged entries go away now too (built-in ones
-- stay as they came).
function L.Clear()
    for id in pairs(DB().quests) do
        if not seedData[id] then DATA[id] = nil end
        if not seedPlan[id] then PLAN[id] = nil end
        if not seedZones[id] then ZONES[id] = nil end
    end
    DB().quests = {}
    if AetherLedger_API and AetherLedger_API.Refresh then pcall(AetherLedger_API.Refresh) end
end

-- ==========================================
-- EVENTS
-- ==========================================

local f = CreateFrame("Frame")
for _, event in ipairs({ "ADDON_LOADED", "PLAYER_LOGIN", "QUEST_DETAIL", "QUEST_ACCEPTED", "QUEST_COMPLETE",
    "QUEST_TURNED_IN", "QUEST_LOG_UPDATE", "ZONE_CHANGED_NEW_AREA" }) do
    pcall(f.RegisterEvent, f, event)
end
local ready = false
f:SetScript("OnEvent", function(_, event, a1, a2)
    if event == "ADDON_LOADED" then
        if a1 == "AetherLedger" then L.Merge() end
        return
    end
    if event == "PLAYER_LOGIN" then
        C_Timer.After(12, function() ready = true; pcall(ScanObjectives, true) end)
    elseif event == "QUEST_DETAIL" then
        pcall(OnDetail)
    elseif event == "QUEST_ACCEPTED" then
        -- (questID) on newer clients, (log index, questID) on older ones
        local id = (type(a2) == "number" and a2 > 0) and a2 or a1
        pcall(OnAccepted, id)
    elseif event == "QUEST_COMPLETE" then
        pcall(OnComplete)
    elseif event == "QUEST_TURNED_IN" then
        pcall(OnTurnedIn, a1)
    elseif ready and not (InCombatLockdown and InCombatLockdown()) then
        pcall(ScanObjectives, event == "ZONE_CHANGED_NEW_AREA")
    end
end)

-- For tests.
L._internal = { MergeOne = MergeOne, Gap = Gap, ScanObjectives = ScanObjectives, OnDetail = OnDetail,
    OnAccepted = OnAccepted, OnComplete = OnComplete, OnTurnedIn = OnTurnedIn, DB = DB,
    seed = { data = seedData, plan = seedPlan, zones = seedZones } }
