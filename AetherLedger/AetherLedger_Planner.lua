-- ==========================================
-- AetherLedger quest route planner (Nov 28; Dec 4: a stop list, see P.Route)
-- (History) Planned your next three quest HUBS (a town or camp where several quest
-- givers stand) so you move from chain to chain with as little travel as
-- possible (user, Nov 28: zone picks sent you back and forth).
--   * hubs: givers close together (and the places your quests are handed in)
--   * each hub is rated by levels gained per minute: quest experience
--     (estimated from quest level) over travel there + doing its quests
--     (time grows with how far the objectives are from the hub; elite
--     quests take longer but still count, user: "sometimes I solo elites")
--   * you stay where you are until your hub is nearly used up
--   * stop 2 and 3 are planned as if you'd done stop 1: follow-up quests
--     open up, and quests carried from earlier stops pull you toward where
--     they're handed in (chain to chain)
-- Data: AetherLedger_Data (givers), AetherLedger_Plan (elite, objective and
-- turn-in spots), AetherLedger_Travel.Trip (travel time). Levels are
-- estimates: quest XP isn't in our data.
-- ==========================================

AetherLedger_Planner = {}
local P = AetherLedger_Planner

local HUB_YARDS = 260          -- givers this close together are one hub
local HUB_FRACTION = 0.06      -- same, in map units, when yards aren't known
local HERE_YARDS = 320         -- you're "at" a hub this close to it
local SHARED_YARDS = 120       -- quest spots this close share a walk
local QUEST_SECONDS = 180      -- doing a quest, besides walking to its objectives
local ELITE_TIMES = 1.6        -- elite / group quests take longer
local TURN_SECONDS = 20        -- handing in a finished quest
local SETTLE_SECONDS = 60      -- per stop: talking, selling, flying in
local OBJECTIVE_CAP = 1800     -- an objective further than this is a trip of its own
local STAY_LEVELS = 0.25       -- your hub is "nearly done" below this much XP...
local STAY_RATIO = 0.6         -- ...or when another is this much better (with travel)
local MIN_LEVELS = 0.1        -- a hub worth a stop gives at least this (turn-ins you carry count)
local STOPS = 3                -- rows in the compact popup (the Hub shows more: NewSteps' maxRows)

local function I() return AetherLedger_Internal end

-- Share of a level a quest gives at your level (Classic-style: about 6-7%
-- for a quest at your level, a bit more for higher ones, much less once it
-- is 6+ levels below you).
local GRAY = { [6] = 0.8, [7] = 0.6, [8] = 0.4, [9] = 0.2 }
function P.LevelShare(questLevel, level)
    local share = 0.065 * (1 + 0.04 * (questLevel - level))
    local below = level - questLevel
    if below >= 10 then share = share * 0.1 elseif GRAY[below] then share = share * GRAY[below] end
    return math.max(share, 0)
end

local function Plan(id) return AetherLedger_Plan and AetherLedger_Plan[id] end

-- How far below your level a quest still isn't trivial (the game's own green
-- range: at 19 that's quests of 14 and up, the yellow "!" on the minimap).
-- The planner counts all of those: LevelShare already gives lower ones less
-- XP. (User, Nov 29: in Auberdine at 19 it walked Soup to Stonetalon past
-- four green quests, because only quests of your level -2 counted.)
local function GreenRange(level)
    local function Range(f)
        if not f then return nil end
        local ok, n = pcall(f, "player")
        if ok and not (issecretvalue and issecretvalue(n)) and type(n) == "number" and n > 0 then return n end
    end
    return Range(UnitQuestTrivialLevelRange) or Range(GetQuestGreenRange)
        or (level <= 39 and 5 + math.floor(level / 10) or 9)
end

-- spot: { map, x, y } with x, y 0-1; .w = world spot (yards) when known
local function Spot(map, x, y)
    if not map or map == 0 then return nil end
    local s = { map = map, x = x, y = y }
    s.w = AetherLedger_Travel and AetherLedger_Travel.World and AetherLedger_Travel.World(map, x, y)
    return s
end

local function Yards(a, b)
    if not (a and b) then return math.huge end
    if a.w and b.w then
        if a.w.inst ~= b.w.inst then return math.huge end
        return math.sqrt((a.w.x - b.w.x) ^ 2 + (a.w.y - b.w.y) ^ 2)
    end
    if a.map ~= b.map then return math.huge end
    return math.sqrt((a.x - b.x) ^ 2 + (a.y - b.y) ^ 2) * (HUB_YARDS / HUB_FRACTION)
end

local function Speed(level) return (level or 1) >= 40 and 10.5 or 7 end

local function PlayerSpot()
    local zone = I().CurrentZone()
    local pos = zone and C_Map.GetPlayerMapPosition and C_Map.GetPlayerMapPosition(zone, "player")
    if not pos then return nil end
    local x, y = pos:GetXY()
    if not x or (x == 0 and y == 0) then return nil end
    return Spot(zone, x, y)
end

local function TurnSpot(id)
    local p = Plan(id)
    if p and p[5] and p[5] ~= 0 then return Spot(p[5], p[6] / 100, p[7] / 100) end
    local Q = C_QuestLog
    if Q and Q.GetNextWaypoint then
        local ok, map, x, y = pcall(Q.GetNextWaypoint, id)
        if ok and type(map) == "number" and map > 0 and type(x) == "number" then return Spot(map, x, y) end
    end
end

local function ObjectiveSpot(id)
    local p = Plan(id)
    if p and p[2] and p[2] ~= 0 then return Spot(p[2], p[3] / 100, p[4] / 100) end
end

local function Pickup(id, d)
    local F, p = I().F, Plan(id)
    return { kind = "pick", id = id, level = d[F.LEVEL],
        at = Spot(d[F.MAP], d[F.X] / 100, d[F.Y] / 100), giver = d[F.GIVER],
        obj = ObjectiveSpot(id), turn = TurnSpot(id), elite = p and p[1] == 1 }
end

local function Followups(data, F)
    local nextByID = {}
    for id, d in pairs(data) do
        for _, field in ipairs({ F.PRE_ANY, F.PRE_ALL }) do
            for _, pre in ipairs(d[field] or {}) do
                local list = nextByID[pre] or {}
                list[id] = true
                nextByID[pre] = list
            end
        end
    end
    return nextByID
end

-- Only credit a reachable solo payoff in this zone. The simulated chain
-- satisfies its own prerequisites, never another missing prerequisite.
local function UnlockPath(id, map, nextByID, sim, race, class, side, green, dungeon, visited)
    local In, best = I(), nil
    local F = In.F
    visited[id] = true
    for nextID in pairs(nextByID[id] or {}) do
        local d, p = In.DATA[nextID], Plan(nextID)
        if not visited[nextID] and d[F.MAP] == map and not d[F.KIND] and not dungeon[nextID]
                and not (p and p[1] == 1) and not In.Available(nextID, d, sim.level, race, class, side, sim.log, 99, 4)
                and In.Available(nextID, d, sim.level, race, class, side, sim.log, 99, 4, visited) then
            local path = d[F.LEVEL] >= sim.level - green and {}
                or UnlockPath(nextID, map, nextByID, sim, race, class, side, green, dungeon, visited)
            if path and (not best or #path < #best or (#path == #best and nextID < best[1].id)) then
                table.insert(path, 1, Pickup(nextID, d))
                best = path
            end
        end
    end
    visited[id] = nil
    return best
end

-- Everything you could do, as items placed at a spot:
--   pick: a quest to pick up (at its giver)
--   work: an unfinished quest in your log (at where it's handed in)
--   turn: a finished quest in your log (at where it's handed in)
--   carry: a quest picked up at an earlier stop, handed in elsewhere
local function Gather(sim, onlyMap)
    local In = I()
    local DATA, F = In.DATA, In.F
    local raceID, classID, side = In.Me()
    local items, green, followups = {}, GreenRange(sim.level), nil
    -- No dungeon quests (user, Dec 8 17:09: "We should not include dungeon
    -- quests in the quest suggestion/assessment"): not as stops, in plans,
    -- or in a plan's speed. Quests filed under a dungeon were never in our
    -- data; AetherLedger_DungeonQuests holds those done inside one anyway,
    -- and your journal's are marked by LogQuests (header, the game's tag).
    local DUNGEON = AetherLedger_DungeonQuests or {}
    for id, d in pairs(DATA) do
        local delta = d[F.LEVEL] - sim.level
        if (not onlyMap or d[F.MAP] == onlyMap) and not d[F.KIND] and not sim.taken[id] and not DUNGEON[id]
                and (delta < 3 or (d[F.TOP] or d[F.LEVEL]) <= d[F.LEVEL])
                and (delta >= -green or (d[F.LEN] or 1) > 1)
                and In.Available(id, d, sim.level, raceID, classID, side, sim.log, 99, 4, sim.done) then
            local it = Pickup(id, d)
            if delta < -green and not it.elite then
                followups = followups or Followups(DATA, F)
                it.unlock = UnlockPath(id, d[F.MAP], followups, sim, raceID, classID, side, green, DUNGEON, {})
            end
            if delta >= -green or it.unlock then items[#items + 1] = it end
        end
    end
    for id, q in pairs(sim.log) do
        local d = DATA[id]
        local classQuest = d and d[F.KIND] == "c"                -- Dec 8 18:45: class quests stay
        local level = q.level or sim.level
        if not onlyMap and not sim.done[id] and (classQuest or not (q.dungeon or DUNGEON[id]))
                and (q.done or (level < sim.level + 5 and (classQuest or level >= sim.level - green
                    or (d and (d[F.LEN] or 1) > 1)))) then
            local at = TurnSpot(id)
            -- Turn-in spot not known yet (a quest our data doesn't have, and the
            -- game gives no waypoint): most are handed in where they were
            -- picked up, so use the giver's spot. (User, Nov 30 11:56: two
            -- finished Lakeshire quests and still "No quests nearby".)
            -- Not when its objective names another zone ("Find Raene Wolfrunner in
            -- Ashenvale."): that's a delivery, handed in over there (Dec 1 05:01).
            if not at then
                local d = DATA[id]
                if d and d[F.MAP] and d[F.MAP] ~= 0 and d[F.X] and d[F.Y]
                        and not (In.TurnElsewhere and In.TurnElsewhere(id, d[F.MAP], q.index)) then
                    at = Spot(d[F.MAP], d[F.X] / 100, d[F.Y] / 100)
                end
            end
            if at then
                local p = Plan(id)
                local it = { kind = q.done and "turn" or "work", id = id, level = level,
                    at = at, obj = (not q.done) and ObjectiveSpot(id) or nil,
                    index = q.index, class = classQuest,
                    elite = not q.done and ((p and p[1] == 1) or (tonumber(q.group) or 0) > 0) }
                if not q.done and not classQuest and level < sim.level - green and not it.elite and d then
                    followups = followups or Followups(DATA, F)
                    it.unlock = UnlockPath(id, at.map, followups, sim, raceID, classID, side, green, DUNGEON, {})
                end
                if q.done or classQuest or level >= sim.level - green or it.unlock then items[#items + 1] = it end
            end
        end
    end
    for id, c in pairs(sim.carry) do
        items[#items + 1] = { kind = "carry", id = id, level = c.level, at = c.turn }
    end
    return items
end

function P.HasLocalWork(map)
    if not map or not I() then return false end
    I().Ready()
    local sim = { level = UnitLevel("player"), log = I().LogQuests(), taken = {}, done = {}, carry = {} }
    for _, it in ipairs(Gather(sim, map)) do
        if it.at and not it.elite then return true end
    end
    return false
end

-- Givers close together become one hub; its spot is the busiest giver's.
local function Hubs(items)
    local hubs = {}
    for _, it in ipairs(items) do
        if it.at then
            local home
            for _, h in ipairs(hubs) do
                if h.map == it.at.map or (h.spot.w and it.at.w) then
                    for _, other in ipairs(h.items) do
                        local d = Yards(other.at, it.at)
                        if d <= HUB_YARDS then home = h; break end
                    end
                end
                if home then break end
            end
            if not home then
                home = { map = it.at.map, spot = it.at, items = {} }
                hubs[#hubs + 1] = home
            end
            home.items[#home.items + 1] = it
        end
    end
    for _, h in ipairs(hubs) do
        local count, best = {}, nil
        for _, it in ipairs(h.items) do
            local k = string.format("%d:%.3f:%.3f", it.at.map, it.at.x, it.at.y)
            count[k] = (count[k] or 0) + (it.kind == "pick" and 2 or 1)
            if not best or count[k] > count[best.k] then best = { k = k, it = it } end
        end
        h.spot, h.map, h.key = best.it.at, best.it.at.map, best.k
        h.giver = best.it.giver
        for _, it in ipairs(h.items) do                  -- a giver's name for directions
            if not h.giver and it.giver and Yards(it.at, h.spot) < 30 then h.giver = it.giver end
        end
    end
    return hubs
end

local function LiveNumber(fn, arg)
    if not fn then return nil end
    local ok, n = pcall(fn, arg)
    if ok and not (issecretvalue and issecretvalue(n)) and type(n) == "number" and n > 0 then return n end
end

local function AddSpot(list, spot)
    if not spot then return end
    for _, other in ipairs(list) do
        if spot.map == other.map and Yards(spot, other) <= SHARED_YARDS then return end
    end
    list[#list + 1] = spot
end

local function WalkStops(at, spots, speed)
    local seconds = 0
    while #spots > 0 do
        local best, distance = 1, Yards(at, spots[1])
        for i = 2, #spots do
            local d = Yards(at, spots[i])
            if d < distance then best, distance = i, d end
        end
        seconds = seconds + math.min(distance / speed, OBJECTIVE_CAP)
        at = table.remove(spots, best)
    end
    return at, seconds
end

-- Price each shared walk once, in pickup / objective / turn-in order.
local function Work(h, items, sim, credited)
    local xp, seconds, starts = 0, SETTLE_SECONDS, 0
    local pickups, objectives, turns, deferred = {}, {}, {}, {}
    local speed = Speed(sim.level)
    local function Add(it, future)
        if future then
            if credited[it.id] then return end
            credited[it.id] = true
        end
        local xpMax = sim.xpMax
        local live = not future and (it.kind == "work" or it.kind == "turn") and LiveNumber(GetQuestLogRewardXP, it.id)
        xp = xp + (live and xpMax and live / xpMax or P.LevelShare(it.level, sim.level))
        if it.kind ~= "turn" and it.kind ~= "carry" then
            local remaining = it.kind == "work" and 0.6 or 1
            local tracker = AetherLedger_Tracker
            if it.kind == "work" and tracker and tracker.Progress then
                local done, need = tracker.Progress(it.id, it.index)
                if need then remaining = math.max(0, 1 - done / need) end
            end
            seconds = seconds + QUEST_SECONDS * remaining * (it.elite and ELITE_TIMES or 1)
            if it.kind == "pick" then AddSpot(pickups, it.at) end
            if remaining > 0 then AddSpot(objectives, it.obj) end
        end
        AddSpot(turns, it.turn or it.at)
        seconds = seconds + TURN_SECONDS
        if it.unlock then
            starts = starts + 1
            for _, nextQuest in ipairs(it.unlock) do deferred[#deferred + 1] = nextQuest end
        end
    end
    for _, it in ipairs(items) do Add(it) end
    local at, duration = WalkStops(h.spot, pickups, speed)
    seconds = seconds + duration
    at, duration = WalkStops(at, objectives, speed)
    seconds = seconds + duration
    at, duration = WalkStops(at, turns, speed)
    seconds = seconds + duration
    -- A locked quest is a separate leg, not another objective you can do on
    -- the first loop. Carry the last location into each newly unlocked leg.
    for _, it in ipairs(deferred) do
        pickups, objectives, turns = {}, {}, {}
        Add(it, true)
        for _, spots in ipairs({ pickups, objectives, turns }) do
            at, duration = WalkStops(at, spots, speed)
            seconds = seconds + duration
        end
    end
    return xp, seconds, starts, at
end

local function Rate(h, from, sim, flights, credited)
    local travel, words = 0, nil
    local hereNow = from and Yards(from, h.spot) <= HERE_YARDS
    if not hereNow then
        if not AetherLedger_Travel or not AetherLedger_Travel.Trip then return nil end
        travel, words = AetherLedger_Travel.Trip(from, h.spot, nil, flights)
        if not travel then return nil end
    end
    local r = { hub = h, here = hereNow, travel = travel, words = words, quests = 0, ready = 0,
                elite = 0, working = 0, solo = {}, group = {} }
    for _, it in ipairs(h.items) do
        if it.kind == "pick" then r.quests = r.quests + 1
        elseif it.kind == "work" then r.working = r.working + 1
        else r.ready = r.ready + 1 end
        local list = it.elite and r.group or r.solo
        list[#list + 1] = it
    end
    r.elite = #r.group
    r.levels, r.work, r.unlocks, r.lastSpot = Work(h, r.solo, sim, credited or {})
    if r.elite > 0 then r.groupLevels, r.groupWork = Work(h, r.group, sim, {}) end
    return r
end

local function Flights()
    if AetherLedger_Travel and AetherLedger_Travel.Flights then return AetherLedger_Travel.Flights() end
end

-- After a stop: what you did there, and what you carry to the next.
local function Visit(sim, stop)
    for _, it in ipairs(stop.hub.items) do
        sim.done[it.id] = true
        sim.carry[it.id] = nil
        if it.kind == "pick" then
            sim.taken[it.id] = true
            if it.turn and Yards(it.turn, stop.hub.spot) > HUB_YARDS then
                sim.carry[it.id] = { level = it.level, turn = it.turn }
            end
        end
    end
    sim.gained = sim.gained + stop.levels
    sim.level = sim.start + math.floor(sim.gained + sim.frac)
    sim.at = stop.hub.spot
end

-- ==========================================
-- THE STOP LIST (user, Dec 4: "finish this zone first")
-- ==========================================
-- Prefer your zone's eligible quest hubs and turn-ins. Travel time from the
-- player is shown for each stop but does not score a zone plan.
-- (user: "show travel time, forget about cost"). The order is yours:
-- "nearest" (the closest stop, then the closest from there...) or "most"
-- (most quests first). The list doesn't re-plan by itself: AetherLedger
-- trims it as you go (P.Prune) and builds it again only on Plan Again.
function P.OrderMode()
    local m = AetherLedgerDB and AetherLedgerDB.routeOrder
    return (m == "most") and "most" or "nearest"
end

local function Count(stop) return (stop.quests or 0) + (stop.ready or 0) + (stop.working or 0) end
P.Count = Count

-- Sort the stops in place by the chosen order; from = where you are.
function P.Sort(route, mode, from)
    if not route then return route end
    mode = mode or P.OrderMode()
    local stops = {}
    for i = 1, #route do stops[i] = route[i] end
    local out = {}
    if mode == "most" then
        table.sort(stops, function(a, b)
            if Count(a) ~= Count(b) then return Count(a) > Count(b) end
            return (a.travel or 0) < (b.travel or 0)
        end)
        out = stops
    else
        local at = from or PlayerSpot()
        while #stops > 0 do
            local bi, bd = 1, math.huge
            for i, s in ipairs(stops) do
                local d = at and s.spot and Yards(at, s.spot) or math.huge
                if d == math.huge then d = 1e9 + (s.travel or 0) end      -- no straight line (another zone or continent): by travel time
                if d < bd then bi, bd = i, d end
            end
            out[#out + 1] = table.remove(stops, bi)
            at = out[#out].spot or at
        end
    end
    local index = 0
    for _, groupOnly in ipairs({ false, true }) do
        for _, stop in ipairs(out) do
            if (stop.groupOnly == true) == groupOnly then
                index = index + 1
                route[index] = stop
            end
        end
    end
    route.order = mode
    return route
end

-- PLAN OPTIONS (user, Dec 8 16:34): "quest plan should include multiple
-- options, including ones that require switching continents, if it makes
-- sense from a speed of leveling perspective. Speed of leveling does not
-- include travel time." Every zone with quests at your level, on any
-- continent, rated by levels per hour on its quest loop, excluding the
-- trip from the player to the zone. The fastest
-- few are offered; the one you pick is your plan until it runs out.
local OPTIONS = 3              -- plans offered
local OPTION_MIN_QUESTS = 3    -- a zone needs this many quests (and turn-ins)...
local OPTION_MIN_LEVELS = 0.15 -- ...and this much XP to be a plan
P.OPTIONS = OPTIONS

local function ContinentOf(map)
    local seen = 0
    while map and map ~= 0 and seen < 8 do
        local info = C_Map and C_Map.GetMapInfo and C_Map.GetMapInfo(map)
        if not info then return nil end
        if info.mapType == 2 then return info.mapID or map, info.name end      -- Enum.UIMapType.Continent
        map = info.parentMapID
        seen = seen + 1
    end
    return nil
end
P.ContinentOf = ContinentOf

local function Options(byZone, sim, flights, here)
    local In = I()
    local hereCont = here and ContinentOf(here)
    local list = {}
    for map, hubs in pairs(byZone) do
        local levels, work, quests, group, groupLevels, groupWork, unlocks = 0, 0, 0, 0, 0, 0, 0
        local pending, credited, at = {}, {}, nil
        for _, h in ipairs(hubs) do pending[#pending + 1] = h end
        while #pending > 0 do
            local best = 1
            if at then
                for i = 2, #pending do
                    if Yards(at, pending[i].spot) < Yards(at, pending[best].spot) then best = i end
                end
            end
            local h = table.remove(pending, best)
            local r = Rate(h, h.spot, sim, flights, credited)
            if #r.solo > 0 then
                local between = at and math.min(Yards(at, h.spot) / Speed(sim.level), OBJECTIVE_CAP) or 0
                levels, work = levels + r.levels, work + r.work + between
                quests, unlocks = quests + #r.solo, unlocks + r.unlocks
                at = r.lastSpot
            end
            group = group + r.elite
            groupLevels, groupWork = groupLevels + (r.groupLevels or 0), groupWork + (r.groupWork or 0)
        end
        if quests >= OPTION_MIN_QUESTS and levels >= OPTION_MIN_LEVELS and work > 0 then
            local contID, contName = ContinentOf(map)
            list[#list + 1] = { map = map, name = In.MapName(map), levels = levels, work = work,
                perHour = levels / work * 3600, quests = quests, hubs = #hubs, here = (map == here),
                group = group, groupPerHour = groupWork > 0 and groupLevels / groupWork * 3600 or nil, unlocks = unlocks,
                continent = contName, otherContinent = (hereCont ~= nil and contID ~= nil and contID ~= hereCont) }
        end
    end
    table.sort(list, function(a, b)
        if a.here ~= b.here then return a.here end
        if math.abs(a.perHour - b.perHour) > 1e-9 then return a.perHour > b.perHour end
        if a.quests ~= b.quests then return a.quests > b.quests end
        return a.map < b.map
    end)
    while #list > OPTIONS do table.remove(list) end
    -- Travel time, shown for each, decides nothing (user: speed only)
    for _, o in ipairs(list) do
        if not o.here then
            local best = byZone[o.map][1]
            local r = best and sim.at and Rate(best, sim.at, sim, flights)
            o.travel, o.words = r and r.travel or nil, r and r.words or nil
        end
    end
    return list
end
P.Options = Options

-- chosen: the zone of the plan you picked (AetherLedger keeps it per
-- character). It holds while it has quests for you; then route.needsPick.
-- arrived: you've been in that zone since you picked it.
function P.Route(chosen, arrived)
    local In = I()
    if not In then return nil end
    In.Ready()
    local level = UnitLevel("player")
    local sim = { level = level, start = level, frac = 0, gained = 0, done = {}, taken = {}, carry = {},
                  log = In.LogQuests(), at = PlayerSpot(), xpMax = LiveNumber(UnitXPMax, "player") }
    local items = Gather(sim)
    table.sort(items, function(a, b) return a.id < b.id end)
    local hubs = Hubs(items)
    local byZone, counts, classStops = {}, {}, {}
    for _, h in ipairs(hubs) do
        byZone[h.map] = byZone[h.map] or {}
        table.insert(byZone[h.map], h)
        for _, it in ipairs(h.items) do
            if not it.elite then counts[h.map] = (counts[h.map] or 0) + 1 end
            if it.class then classStops[h.map] = true end
        end
    end
    local here = In.CurrentZone()
    local flights = Flights()
    local options = Options(byZone, sim, flights, here)
    -- A plan runs out when its zone has nothing left to pick up (user, Dec 10:
    -- Redridge stayed the plan with 0 new quests, only turn-ins and quests
    -- in progress, so Plan Again kept showing the same two stops).
    local picks = {}
    for _, h in ipairs(hubs) do
        for _, it in ipairs(h.items) do
            if it.kind == "pick" and not it.elite then picks[h.map] = (picks[h.map] or 0) + 1 end
        end
    end
    local zone, planned, needsPick
    -- Plans are ranked by levels an hour, turn-ins and quests in progress
    -- included, so a zone you picked holds on those too until you've been
    -- there (user Dec 17 15:02: Redridge, 0.9 levels an hour, all quests
    -- already in the log, was dropped the moment it was picked). Once
    -- you're there, the Dec 10 rule: it runs out with nothing to pick up.
    if chosen and byZone[chosen] and ((picks[chosen] or 0) > 0 or (not arrived and (counts[chosen] or 0) > 0)) then
        zone, planned = chosen, true
    elseif here and (counts[here] or classStops[here]) then
        zone = here
    else                                               -- your zone is used up: the fastest plan, until you pick
        zone = options[1] and options[1].map
        if not zone then
            for map, n in pairs(counts) do
                if not zone or n > counts[zone] or (n == counts[zone] and map < zone) then zone = map end
            end
        end
        needsPick = zone ~= nil
    end
    local route = { zone = zone, planZone = zone, moved = (zone ~= nil and zone ~= here), planned = planned,
                    needsPick = needsPick, options = options, chosenGone = (chosen ~= nil and not planned) or nil }
    for _, h in ipairs(zone and byZone[zone] or {}) do
        local r = Rate(h, sim.at, sim, flights)
        if not r and zone ~= here then                 -- a plan we can't route to (yet): its stops still list
            r = Rate(h, h.spot, sim, flights)
            if r then r.here, r.travel, r.words = false, 0, "Travel" end
        end
        if r then
            r.groupOnly = #r.solo == 0
            r.spot, r.key, r.map = h.spot, h.key, h.map
            r.zone = In.MapName(h.map)
            r.giver = h.giver
            local place = AetherLedger_Travel and AetherLedger_Travel.PlaceName
            r.name = place and place(h.map, h.spot.x, h.spot.y, h.giver or r.zone) or (h.giver or r.zone)
            if Count(r) > 0 then route[#route + 1] = r end
        end
    end
    if route.moved and here then route.hereName = In.MapName(here) end
    return P.Sort(route, nil, sim.at)
end

-- One plan option in words: "Desolace (Kalimdor): 14 quests, 0.9 levels an
-- hour, ~12 min away". The continent shows when it isn't yours.
function P.OptionText(o)
    local t = (o.here and "Stay in " or "") .. o.name .. (o.otherContinent and o.continent and (" (" .. o.continent .. ")") or "")
        .. ": " .. o.quests .. " quest" .. (o.quests == 1 and "" or "s")
        .. ", " .. string.format("%.1f", o.perHour) .. " levels an hour solo"
    if (o.unlocks or 0) > 0 then t = t .. " (includes chain unlocks)" end
    if (o.group or 0) > 0 then t = t .. ", " .. o.group .. " group" end
    if o.travel then t = t .. ", " .. P.MinutesText(o.travel) .. " away" end
    return t
end

-- No re-planning by itself (user, Dec 4): keep the list you were given, in
-- its order, with fresh counts; stops you've emptied drop out. Empty -> the
-- fresh list (your zone is used up, or there was none yet).
function P.Prune(old, fresh)
    if not old or not old[1] then return fresh end
    local byKey = {}
    for _, s in ipairs(fresh or {}) do byKey[s.key] = s end
    local kept = { zone = old.zone, moved = old.moved, hereName = old.hereName, order = old.order,
                   planZone = fresh and fresh.planZone, planned = fresh and fresh.planned, needsPick = fresh and fresh.needsPick,
                   options = fresh and fresh.options, chosenGone = fresh and fresh.chosenGone }
    for _, s in ipairs(old) do
        local now = byKey[s.key]
        if now and Count(now) > 0 then kept[#kept + 1] = now end
    end
    if not kept[1] then return fresh end
    return kept
end

-- Words for a stop's numbers: "~0.6 level", "~7 min".
function P.LevelsText(v)
    local s = string.format("%.1f", math.max(v, 0.1))
    return "~" .. s .. (tonumber(s) <= 1 and " level" or " levels")
end
function P.MinutesText(seconds)
    return "~" .. math.max(1, math.floor(seconds / 60 + 0.5)) .. " min"
end

-- ==========================================
-- ROUTE STEPS (the look chosen Nov 28: Hub "A", popup "P1")
-- ==========================================
-- Numbered stops on a blue line: a navy disc with a gold ring for where you
-- are (blue for the others), the hub name (gold when you're there), its
-- zone, a summary (quests, elite in purple, turn-ins in Aether blue, levels)
-- and the travel to the next stop. compact = the popup's one-line rows.
-- makeGo(row) (optional) returns a button placed on the first stop away.
local MEDIA = "Interface\\AddOns\\AetherHub\\Media\\"
local C = { gold = { 1, 0.69, 0 }, blue = { 0.3, 0.65, 1 }, navy = { 0.075, 0.157, 0.29 },
            line = { 0.18, 0.41, 0.63 } }
local HEX = { dim = "969cab", light = "bec4d2", white = "ffffff", gold = "ffb000", blue = "4da6ff",
              elite = "d78cff", travel = "8caad2" }
local function Hex(key, s) return "|cff" .. HEX[key] .. s .. "|r" end

function P.Summary(stop)
    local parts = { Hex("light", stop.quests .. (stop.quests == 1 and " quest" or " quests")) }
    if stop.elite > 0 then parts[#parts + 1] = Hex("elite", stop.elite .. " elite") end
    if stop.ready > 0 then parts[#parts + 1] = Hex("blue", stop.ready .. " to turn in") end
    if (stop.working or 0) > 0 then parts[#parts + 1] = Hex("light", stop.working .. " in progress") end
    if (stop.unlocks or 0) > 0 then parts[#parts + 1] = Hex("light", stop.unlocks .. " to unlock chains") end
    if not stop.groupOnly then parts[#parts + 1] = Hex("light", P.LevelsText(stop.levels)) end
    return table.concat(parts, Hex("dim", "  ·  "))
end

function P.Tag(route, i)
    local stop = route[i]
    if stop.here then return "Now" end
    for j = 1, i - 1 do if not route[j].here then return "Then" end end
    return "Next"
end

function P.NewSteps(parent, compact, makeGo, maxRows)
    local w = CreateFrame("Frame", nil, parent)
    w.rows = {}
    local D = compact and 14 or 16                  -- disc size
    local STEP = compact and 34 or 62               -- row height
    for i = 1, (maxRows or STOPS) do
        local row = CreateFrame("Frame", nil, w)
        row:SetHeight(STEP)
        row.line = row:CreateTexture(nil, "BACKGROUND")
        row.line:SetColorTexture(C.line[1], C.line[2], C.line[3], 1)
        row.line:SetWidth(2)
        row.line:SetPoint("TOP", row, "TOPLEFT", D / 2 + 1, -D)
        row.line:SetPoint("BOTTOM", row, "BOTTOMLEFT", D / 2 + 1, 0)
        row.disc = row:CreateTexture(nil, "ARTWORK", nil, 0)
        row.disc:SetTexture(MEDIA .. "trk_disc"); row.disc:SetVertexColor(C.navy[1], C.navy[2], C.navy[3], 1)
        row.disc:SetSize(D, D); row.disc:SetPoint("TOPLEFT", row, "TOPLEFT", 1, 0)
        row.ring = row:CreateTexture(nil, "ARTWORK", nil, 1)
        row.ring:SetTexture(MEDIA .. "trk_ring"); row.ring:SetSize(D, D); row.ring:SetPoint("CENTER", row.disc)
        row.num = row:CreateFontString(nil, "OVERLAY", "AetherFontHighlightSmall")
        row.num:SetPoint("CENTER", row.disc, "CENTER", 0, 0)
        row.title = row:CreateFontString(nil, "OVERLAY", compact and "AetherFontHighlightSmall" or "AetherFontHighlight")
        row.title:SetPoint("LEFT", row.disc, "RIGHT", 8, 0)
        row.title:SetJustifyH("LEFT")
        row.sum = row:CreateFontString(nil, "OVERLAY", "AetherFontHighlightSmall")
        row.sum:SetJustifyH("LEFT")
        if compact then
            row.sum:SetPoint("LEFT", row.title, "RIGHT", 8, 0)
        else
            row.sum:SetPoint("TOPLEFT", row.title, "BOTTOMLEFT", 0, -5)
        end
        row.travel = row:CreateFontString(nil, "OVERLAY", "AetherFontHighlightSmall")
        row.travel:SetJustifyH("LEFT")
        row.travel:SetPoint("TOPLEFT", compact and row.title or row.sum, "BOTTOMLEFT", 0, compact and -4 or -8)
        if makeGo then
            row.go = makeGo(row)
            row.go:SetPoint("TOPRIGHT", row, "TOPRIGHT", 0, 2)
        end
        w.rows[i] = row
    end
    -- how to get to the first stop, when you're not there yet
    w.lead = w:CreateFontString(nil, "OVERLAY", "AetherFontHighlightSmall")
    w.lead:SetPoint("TOPLEFT", w, "TOPLEFT", 0, 0)
    w.lead:SetJustifyH("LEFT")
    -- Dec 4: a list to choose from. Each stop: its name and zone, what's
    -- there, and the trip from where you are now (shown, never counted). Go on
    -- every stop you're not at: that one becomes your next stop.
    function w:SetRoute(route)
        local y = 0
        self.lead:SetShown(route ~= nil and route.moved == true)
        if route and route.moved then
            self.lead:SetText(Hex("dim", (route.hereName and ("No suitable quests found in " .. route.hereName .. ". ") or "")
                .. "Suggested quest stops:"))
            y = compact and 20 or 24
        end
        for i, row in ipairs(self.rows) do
            local stop = route and route[i]
            row:SetShown(stop ~= nil)
            if stop then
                row:ClearAllPoints()
                row:SetPoint("TOPLEFT", self, "TOPLEFT", 0, -y)
                row:SetPoint("RIGHT", self, "RIGHT", 0, 0)
                local here = stop.here
                local ring = (here or stop.chosen) and C.gold or C.blue
                row.ring:SetVertexColor(ring[1], ring[2], ring[3], 1)
                row.num:SetText(((here or stop.chosen) and "|cffffb000" or "|cffffffff") .. i .. "|r")
                local name = Hex((here or stop.chosen) and "gold" or "white", stop.name)
                if compact then
                    row.title:SetText(name)
                else
                    row.title:SetText(name .. "  " .. Hex("dim", (stop.zone or "")
                        .. (here and "  (you're here)" or (stop.chosen and "  (your next stop)" or ""))))
                end
                row.sum:SetText(P.Summary(stop))
                local nextStop = route[i + 1]
                row.line:SetShown(nextStop ~= nil)
                row.travel:SetShown(not here)
                if not here then
                    row.travel:SetText(Hex("dim", "From here:") .. "  " .. Hex("travel", "›  " .. (stop.words or "Walk"))
                        .. ((stop.words == "Travel" and (stop.travel or 0) == 0) and "" or ("  " .. Hex(compact and "travel" or "dim", P.MinutesText(stop.travel or 0)))))
                end
                if row.go then row.go:SetShown(not here); row.go.stop = i end
                y = y + (nextStop and STEP or (compact and 34 or 62))
            end
        end
        self:SetHeight(math.max(y, 1))
        return y
    end
    return w
end
