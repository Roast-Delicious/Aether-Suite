-- ==========================================
-- AetherLedger travel directions
-- "Take me there" plans a route to a quest giver and shows it, step by step,
-- in a small window that ticks steps off as you go:
--   walk to a zeppelin or boat and ride it (other continent),
--   walk to a flight master you know and fly (when that's clearly shorter),
--   walk the rest, with the distance and direction counting down.
-- Flight paths come from AetherPathfinder (the ones this character knows).
-- While a flight is part of the plan, the flight map makes your destination
-- glow. The window only updates while it's open (twice a second, one
-- position read), and closes itself shortly after you arrive.
-- ==========================================

local PREFIX = "|cff4da6ffAetherLedger:|r "
AetherLedger_Travel = AetherLedger_Travel or {}

-- Zeppelins, boats, skyships and the tram. Spots are map coordinates (0-100)
-- of the tower or dock (Wowhead's WoW Forever transport guide, Nov 28).
-- side: "H" Horde, "A" Alliance, "" anyone. oneway: only a -> b.
-- A map can be a name instead of an id for Forever's new zones (looked up in
-- the game; the route is skipped if the zone isn't found).
-- Until Nov 28 this held only the Horde zeppelins and two Alliance boats
-- (user, Nov 28: audit for an Alliance character).
local TRANSPORTS = {
    -- Horde
    { kind = "zeppelin", side = "H",
      a = { 1411, 51.0, 13.9, "the zeppelin tower north of Orgrimmar", "Orgrimmar" },
      b = { 1420, 60.6, 58.9, "the zeppelin tower outside Undercity", "Undercity" } },
    { kind = "zeppelin", side = "H",
      a = { 1411, 50.5, 12.7, "the zeppelin tower north of Orgrimmar", "Orgrimmar" },
      b = { 1434, 31.2, 30.4, "the zeppelin tower at Grom'gol", "Grom'gol" } },
    { kind = "zeppelin", side = "H",
      a = { 1420, 61.9, 58.9, "the zeppelin tower outside Undercity", "Undercity" },
      b = { 1434, 31.5, 29.1, "the zeppelin tower at Grom'gol", "Grom'gol" } },
    { kind = "skyship", side = "H",
      a = { "Zephras Isle", 57.7, 81.0, "the Horde skydock in Valanaar", "Valanaar" },
      b = { 1412, 34.3, 26.1, "the skyship tower at Thunder Bluff", "Thunder Bluff" } },
    -- Anyone
    { kind = "boat", side = "",
      a = { 1413, 63.8, 38.8, "the docks in Ratchet", "Ratchet" },
      b = { 1434, 25.7, 73.1, "the docks in Booty Bay", "Booty Bay" } },
    { kind = "boat", side = "",
      a = { 1446, 68.6, 23.0, "the docks at Steamwheedle Port", "Steamwheedle Port" },
      b = { "Riverglades", 80.6, 54.6, "the docks at Powderfuse Port", "Powderfuse Port" } },
    -- Alliance
    { kind = "boat", side = "A",
      a = { 1453, 21.8, 56.9, "the Auberdine boat in Stormwind Harbor", "Stormwind Harbor" },
      b = { 1439, 30.5, 40.9, "the Stormwind boat on the Auberdine docks", "Auberdine" } },
    { kind = "boat", side = "A",
      a = { 1439, 33.3, 39.8, "the Rut'theran boat on Auberdine's north dock", "Auberdine" },
      b = { 1438, 54.8, 97.2, "the docks in Rut'theran Village", "Rut'theran Village" } },
    { kind = "boat", side = "A",
      a = { 1445, 71.7, 56.7, "the docks in Theramore", "Theramore" },
      b = { 1437, 4.7, 63.8, "the Theramore boat in Menethil Harbor", "Menethil Harbor" } },
    -- The three-port ship sails one way: Auberdine -> Menethil -> Southshore -> Auberdine.
    { kind = "boat", side = "A", oneway = true,
      a = { 1439, 32.3, 44.1, "the Menethil boat on the Auberdine docks", "Auberdine" },
      b = { 1437, 4.5, 56.7, "the docks in Menethil Harbor", "Menethil Harbor" } },
    { kind = "boat", side = "A", oneway = true,
      a = { 1437, 4.5, 56.7, "the Southshore boat in Menethil Harbor", "Menethil Harbor" },
      b = { 1424, 50.7, 70.4, "the docks in Southshore", "Southshore" } },
    { kind = "boat", side = "A", oneway = true,
      a = { 1424, 50.7, 70.4, "the Auberdine boat in Southshore", "Southshore" },
      b = { 1439, 32.3, 44.1, "the docks in Auberdine", "Auberdine" } },
    { kind = "boat", side = "A", oneway = true, via = "Southshore",
      a = { 1437, 4.5, 56.7, "the Southshore boat in Menethil Harbor", "Menethil Harbor" },
      b = { 1439, 32.3, 44.1, "the docks in Auberdine", "Auberdine" } },
    { kind = "boat", side = "A", oneway = true, via = "Menethil Harbor",
      a = { 1439, 32.3, 44.1, "the Menethil boat on the Auberdine docks", "Auberdine" },
      b = { 1424, 50.7, 70.4, "the docks in Southshore", "Southshore" } },
    { kind = "boat", side = "A",
      a = { 1444, 43.5, 42.6, "the Feathermoon ferry on the Forgotten Coast", "the Forgotten Coast" },
      b = { 1444, 31.0, 39.5, "the docks at Feathermoon Stronghold", "Feathermoon Stronghold" } },
    { kind = "tram", side = "A",
      a = { 1453, 69.6, 30.3, "the Deeprun Tram in Stormwind's Dwarven District", "Stormwind" },
      -- Dec 14: on the Ironforge map (allthings.how: Tinker Town 76.28, 51.31). On
      -- Dun Morogh's map the walk from it went out the front gate and back in.
      b = { 1455, 76.3, 51.3, "the Deeprun Tram in Ironforge's Tinker Town", "Ironforge" } },
    { kind = "skyship", side = "A",
      a = { "Zephras Isle", 65.8, 83.8, "the Alliance skydock in Valanaar", "Valanaar" },
      b = { 1416, 12.8, 51.2, "the skyship dock at Dalaran", "Dalaran" } },
}
local BOARD_YARDS = 300       -- took off this close to the planned flight master: it's the planned flight
local LANDED_YARDS = 150      -- off a ride on the same continent: this close to where it docks

local ARRIVED_YARDS = 40      -- close enough to the quest giver (Dec 4: was 20)
local KEEP_STAR_SECONDS = 30  -- already there when you asked: the star stays this long
local REACHED_YARDS = 35      -- close enough to a flight master or dock
local FLY_RATIO = 0.95        -- fly (or ride on the same continent) when it's faster than walking
local WALK_DETOUR = 1.3       -- a walk is longer than the straight line: roads, hills, rivers
-- (user, Nov 29: from Auberdine it had Soup run through Ashenvale and the
-- Barrens instead of flying to Ratchet; straight-line walks looked short
-- and flights had to win by 25%)
-- Routes are compared in TIME (user, Nov 29: from Stormwind's flight master
-- it sent Soup on a flight to Wetlands and the slow three-port boat instead
-- of the Stormwind Harbor boat, because flying and the extra stop were free).
local RUN_SPEED, MOUNT_SPEED, FLY_SPEED = 7, 10.5, 25   -- yards per second (flights: straight line, so a bit slow)
local TAXI_SECONDS = 20       -- talking to the flight master, take-off and landing
local RIDE_SECONDS = 240      -- a boat, zeppelin or skyship: waiting plus sailing
local TRAM_SECONDS = 120      -- the Deeprun Tram: cars come often, the ride is about a minute (user, Dec 10)
-- Flights don't go in a straight line (user, Dec 10: Stormwind to Ironforge
-- was "about 1 min" by air and beat the tram; it's about 3). A flight you've
-- taken is timed and remembered (AetherLedgerDB.flightTimes, all your
-- characters); one you haven't is the straight line plus this much.
local FLY_DETOUR = 1.4
local STOP_SECONDS = 180      -- each extra port it calls at on the way ("stay aboard past ...")
local function GroundSpeed()
    local level = UnitLevel and UnitLevel("player") or 1
    return level >= 40 and MOUNT_SPEED or RUN_SPEED
end
local function RideTime(t)
    if t.kind == "tram" then return TRAM_SECONDS end
    return RIDE_SECONDS + (t.via and STOP_SECONDS or 0)
end

local function MapName(map)
    if type(map) == "string" then return map end
    local info = map and C_Map.GetMapInfo(map)
    return info and info.name or "?"
end

-- A map id for Forever's new zones, by name (nil if the game hasn't got it).
local mapByName
local function MapByName(name)
    if not mapByName then
        mapByName = {}
        local function Norm(n) return (tostring(n):lower():gsub("^the ", "")) end
        if C_Map.GetMapChildrenInfo then
            for _, root in ipairs({ 946, 947 }) do
                local ok, list = pcall(C_Map.GetMapChildrenInfo, root, nil, true)
                if ok and type(list) == "table" then
                    for _, info in ipairs(list) do
                        if info.name and info.mapID and not mapByName[Norm(info.name)] then mapByName[Norm(info.name)] = info.mapID end
                    end
                end
            end
        end
        mapByName.norm = Norm
    end
    return mapByName[mapByName.norm(name)]
end

-- World spot (yards) of a map position (0-1): { inst, x, y }.
local function World(map, x, y)
    if type(map) == "string" then map = MapByName(map) end
    if not map then return nil end
    if not (C_Map.GetWorldPosFromMapPos and CreateVector2D) then return nil end
    local ok, inst, pos = pcall(C_Map.GetWorldPosFromMapPos, map, CreateVector2D(x, y))
    if not ok or not inst or not pos then return nil end
    local wx, wy = pos.x, pos.y
    if issecretvalue and (issecretvalue(wx) or issecretvalue(inst)) then return nil end
    return { inst = inst, x = wx, y = wy }
end

local function PlayerWorld()
    local map = C_Map.GetBestMapForUnit and C_Map.GetBestMapForUnit("player")
    local pos = map and C_Map.GetPlayerMapPosition(map, "player")
    if not pos then return nil end
    local x, y = pos:GetXY()
    if not x or (x == 0 and y == 0) then return nil end
    return World(map, x, y)
end

local function Dist(a, b)
    if not a or not b or a.inst ~= b.inst then return math.huge end
    return math.sqrt((a.x - b.x) ^ 2 + (a.y - b.y) ^ 2)
end

-- Compass direction from a to b. World x grows north, world y grows west.
local DIRS = { "north", "northeast", "east", "southeast", "south", "southwest", "west", "northwest" }
local function Direction(a, b)
    local north, east = b.x - a.x, -(b.y - a.y)
    local angle = math.deg(math.atan2(east, north)) % 360
    return DIRS[math.floor((angle + 22.5) / 45) % 8 + 1]
end

local function MySide()
    local f = UnitFactionGroup and UnitFactionGroup("player")
    return f == "Horde" and "H" or (f == "Alliance" and "A" or "")
end

-- ==========================================
-- PLANNING
-- ==========================================

-- Known flight masters as { name, map, x, y, w = world spot }.
local function KnownFlights()
    local list = {}
    if not (AetherPathfinder_API and AetherPathfinder_API.FlightMasters) then return list end
    for _, fm in ipairs(AetherPathfinder_API.FlightMasters()) do
        if fm.known then
            local w = World(fm.map, fm.x, fm.y)
            if w then fm.w = w; list[#list + 1] = fm end
        end
    end
    return list
end

local function Nearest(list, spot)
    local best, bestDist
    for _, item in ipairs(list) do
        local d = Dist(item.w, spot)
        if d < (bestDist or math.huge) then best, bestDist = item, d end
    end
    return best, bestDist
end

-- Where to land (user, Dec 9 06:31, Wolves at Our Heels: "fly to Westfall
-- and run east, or fly to Duskwood and run west?" ... "run duration I
-- meant"): the known flight master with the SHORTEST RUN to the
-- destination, the run measured along the zone crossings (RunYards, below),
-- so one across a border behind mountains doesn't look close (user, Nov 25:
-- Desolace, it picked Thunder Bluff). How long the flight takes only
-- breaks near-ties (runs within RUN_TIE_SECONDS). fs: the flight master
-- you start from (never a landing). Returns the landing, its run in yards,
-- and the runner-up { f, yards } (the window says why).
local RunYards, ZoneOf         -- below, with the zone exits
local RUN_TIE_SECONDS = 30
local function Landing(flights, to, toMap, fs)
    local speed = GroundSpeed()
    -- A run is never shorter than the straight line, so flight masters are
    -- tried nearest first and the search stops once even a straight line
    -- can't come near the best run (keeps the quest planner, which asks this
    -- for every stop, from routing through every flight master you know).
    local near = {}
    for _, f in ipairs(flights) do
        if f ~= fs and f.w and to and f.w.inst == to.inst then near[#near + 1] = { f = f, straight = Dist(f.w, to) } end
    end
    table.sort(near, function(a, b) return a.straight < b.straight end)
    local list, bestRun = {}, math.huge
    for _, n in ipairs(near) do
        if n.straight * WALK_DETOUR / speed > bestRun + RUN_TIE_SECONDS and #list >= 2 then break end
        local yards, risk, via = RunYards(n.f.w, n.f.map, to, toMap)
        if yards and yards < math.huge then
            local c = { f = n.f, yards = yards, risk = risk or 0, via = via, run = yards * WALK_DETOUR / speed + (risk or 0),      -- (its risk counts)
                       
                        fly = fs and Dist(fs.w, n.f.w) or 0 }
            list[#list + 1] = c
            if c.run < bestRun then bestRun = c.run end
        end
    end
    local pick
    for _, c in ipairs(list) do      -- among the near-shortest runs, the shortest flight
        if c.run <= bestRun + RUN_TIE_SECONDS and (not pick or c.fly < pick.fly
            or (c.fly == pick.fly and c.run < pick.run)) then pick = c end
    end
    if not pick then return nil end
    local alt
    for _, c in ipairs(list) do
        if c ~= pick and (not alt or c.run < alt.run) then alt = c end
    end
    return pick.f, pick.yards, alt and { f = alt.f, yards = alt.yards, via = alt.risk > pick.risk and alt.via or nil } or nil, pick.risk
end

-- Seconds in the air from flight master fs to ft (plus take-off and landing),
-- and whether that's learned from a flight you took.
local function FlightKey(fs, ft) return tostring(fs.name) .. ">" .. tostring(ft.name) end
local function FlightTime(fs, ft)
    local learned = AetherLedgerDB and AetherLedgerDB.flightTimes and AetherLedgerDB.flightTimes[FlightKey(fs, ft)]
    if type(learned) == "number" then return learned, true end
    return TAXI_SECONDS + Dist(fs.w, ft.w) * FLY_DETOUR / FLY_SPEED, false
end
-- Timing your flights: where you took off (the nearest known flight master)
-- and when; on landing, the nearest one there and the time it took.
local takeoff
local function FlightStarted()
    local here = PlayerWorld()
    -- (not "here and Nearest(...)": "and" keeps only the first value, so the
    -- distance was always nil and no flight was ever timed before 1.28.4)
    local fs, d
    if here then fs, d = Nearest(KnownFlights(), here) end
    takeoff = (fs and d and d <= 80) and { fs = fs, t = GetTime() } or nil
end
local function FlightEnded()
    local start = takeoff
    takeoff = nil
    if not start then return end
    local here = PlayerWorld()
    local ft, d
    if here then ft, d = Nearest(KnownFlights(), here) end
    local secs = GetTime() - start.t
    if not (ft and d and d <= 80 and ft.name ~= start.fs.name and secs > 10 and secs < 1800) then return end
    AetherLedgerDB = AetherLedgerDB or {}
    AetherLedgerDB.flightTimes = AetherLedgerDB.flightTimes or {}
    AetherLedgerDB.flightTimes[FlightKey(start.fs, ft)] = math.floor(secs + TAXI_SECONDS / 2 + 0.5)
end

-- How a trip over land from "from" to "to" goes: by flight when walking to a
-- known flight master, flying, and walking from the landing clearly beats
-- walking all the way. Walks are measured along the zone crossings.
-- Returns the seconds it takes, and if it flies: the two flight masters
-- (plus the yards to the first) and the runner-up landing. The last value
-- is its risk (in DANGERs).
local function LandLeg(from, to, flights, toMap, fromMap)
    local speed = GroundSpeed()
    local yards, walkRisk = RunYards(from, fromMap, to, toMap)
    walkRisk = walkRisk or 0
    local walk = yards * WALK_DETOUR / speed
    local fs, toFs = Nearest(flights, from)
    -- In a zone with a cut-off part, the nearest flight master can be behind
    -- the mountains: the one with the shortest run instead.
    local zone = AetherLedger_Pieces and fromMap and ZoneOf(fromMap)
    if fs and zone and AetherLedger_Pieces[zone] then
        local near = {}
        for _, f in ipairs(flights) do
            if f.w and f.w.inst == from.inst then near[#near + 1] = { f = f, d = Dist(f.w, from) } end
        end
        table.sort(near, function(a, b) return a.d < b.d end)
        local best
        for i = 1, math.min(4, #near) do
            if best and near[i].d >= best then break end
            local run, risk = RunYards(from, fromMap, near[i].f.w, near[i].f.map)
            local cost = run + (risk or 0)
            if not best or cost < best then best, fs, toFs = cost, near[i].f, run end
        end
    end
    if fs then
        local ft, fromFt, alt, risk = Landing(flights, to, toMap, fs)
        if ft then
            local fly = (toFs + fromFt) * WALK_DETOUR / speed + FlightTime(fs, ft)
            if risk < walkRisk or (risk == walkRisk and fly < walk * FLY_RATIO) then return fly, fs, toFs, ft, alt, fromFt, risk end
        end
    end
    return walk, nil, nil, nil, nil, nil, walkRisk
end
local function LegTime(...)           -- just the seconds and the risk
    local t, _, _, _, _, _, risk = LandLeg(...)
    return t, risk
end
-- Is a way (seconds, risk) better than the best so far? The least risk
-- first; then under ratio of its time.
local function Beats(t, risk, bestT, bestRisk, ratio)
    if not bestT then return true end
    return risk < bestRisk or (risk == bestRisk and t < bestT * ratio)
end

-- ==========================================
-- ZONE EXITS (user, Dec 4 13:15: "I'm running through the Wetlands to the
-- Badlands. I don't know where the exit is, or what map I should go to next")
-- ==========================================
-- A walk that leaves its zone goes zone by zone through the crossings in
-- AetherLedger_Exits (one step per zone: which way, which zone is next, the
-- exit's spot), cheapest chain by straight-line yards. An open border (0, 0)
-- can be crossed anywhere: that step aims at the next exit (or the end).
-- The waypoint follows the step you're on (SyncStepWaypoint).
local zoneSet, crossings
local byZone, runs, runsN = {}, {}, 0      -- the crossings out of each zone; runs already measured (RunYards)
local LEARNED_REPLACES = 250      -- yards: a recorded crossing this close to a built-in one replaces it
local function Learned()
    local db = AetherLedgerDB
    return db and db.crossings or {}
end
local function ZoneID(z)
    if type(z) == "string" then return MapByName(z) end
    return z
end
-- The part of a zone a spot is in: the zone itself, or zone + 0.5 for the part
-- behind the mountains (AetherLedger_Pieces).
local function Piece(zone, w)
    local line = zone and AetherLedger_Pieces and AetherLedger_Pieces[zone]
    if not (line and w and C_Map.GetMapPosFromWorldPos and CreateVector2D) then return zone end
    local ok, _, pos = pcall(C_Map.GetMapPosFromWorldPos, w.inst, CreateVector2D(w.x, w.y), zone)
    if not ok or not pos then return zone end
    local x, y = pos:GetXY()
    if not x or not y or (issecretvalue and issecretvalue(x)) then return zone end
    x, y = x * 100, y * 100
    local at = line[1][2]
    for i = 1, #line do
        local a, b = line[i], line[i + 1]
        if y >= a[1] then
            at = b and y < b[1] and a[2] + (b[2] - a[2]) * (y - a[1]) / (b[1] - a[1]) or a[2]
        end
    end
    return x > at and zone + 0.5 or zone
end
AetherLedger_Travel_Piece = Piece      -- for tests
local function Crossings()
    if crossings then return crossings end
    crossings, zoneSet = {}, {}
    byZone, runs, runsN = {}, {}, 0
    local function Add(id, za, ax, ay, zb, bx, by, learned, mobs, times)
        za, zb = ZoneID(za), ZoneID(zb)
        if not (za and zb) then return end
        zoneSet[za] = true; zoneSet[zb] = true
        local open = ax == 0 and ay == 0 and (bx or 0) == 0 and (by or 0) == 0
        local wa, wb
        if not open then
            wa = World(za, ax / 100, ay / 100)
            -- one side given: the same spot on both sides of the border
            wb = bx and World(zb, bx / 100, by / 100) or wa
            if not (wa and wb) then return end
        end
        local pa, pb = Piece(za, wa), Piece(zb, wb)
        -- ax, ay are on map "on": the exit's own zone, or (one-sided, coming
        -- the other way) the zone across the border
        crossings[#crossings + 1] = { id = id .. "a", za = pa, zb = pb, ma = za, mb = zb, wa = wa, wb = wb, ax = ax, ay = ay, on = za, open = open, learned = learned, mobs = mobs, times = times,
                                      bx = bx or ax, by = by or ay, bon = bx and zb or za }
        crossings[#crossings + 1] = { id = id .. "b", za = pb, zb = pa, ma = zb, mb = za, wa = wb, wb = wa, ax = bx or ax, ay = by or ay,
                                      on = bx and zb or za, open = open, learned = learned, mobs = mobs, times = times,
                                      bx = ax, by = ay, bon = za }
    end
    -- A crossing you walked between two zones that have a built-in one, far
    -- from it, needs walking twice (user Dec 16 07:58: one step on the
    -- Stonewrought Dam put you in the Wetlands; directions then sent you to
    -- the cliff over the dam, "don't see a path forward"). Near a built-in
    -- one, or with none between those zones, once is enough.
    local built = {}
    local function PairKey(a, b) if a > b then a, b = b, a end return a .. ":" .. b end
    for _, c in ipairs(AetherLedger_Exits or {}) do
        local za, zb = ZoneID(c[1]), ZoneID(c[4])
        if za and zb and not (c[2] == 0 and c[3] == 0) then
            local w = World(za, c[2] / 100, c[3] / 100)
            if w then
                local k = PairKey(za, zb)
                built[k] = built[k] or {}
                built[k][#built[k] + 1] = w
            end
        end
    end
    local function Trusted(c)
        if (c[7] or 1) >= 2 then return true end
        local za, zb = ZoneID(c[1]), ZoneID(c[4])
        local list = za and zb and built[PairKey(za, zb)]
        if not list then return true end           -- no road known: yours is the one
        local wa, wb = World(za, c[2] / 100, c[3] / 100), World(zb, c[5] / 100, c[6] / 100)
        for _, w in ipairs(list) do
            if (wa and Dist(wa, w) <= LEARNED_REPLACES) or (wb and Dist(wb, w) <= LEARNED_REPLACES) then return true end
        end
        return false
    end
    for i, c in ipairs(Learned()) do
        if Trusted(c) then Add("L" .. i, c[1], c[2], c[3], c[4], c[5], c[6], true, nil, c[7]) end
    end
    local learnedN = #crossings
    for i, c in ipairs(AetherLedger_Exits or {}) do
        local before = #crossings
        Add(i, c[1], c[2], c[3], c[4], c[5], c[6], nil, c.mobs)
        -- a crossing you've walked near this one, between the same zones, replaces it
        -- (and keeps its mobs' level: walking a trail doesn't make it safe)
        local a = crossings[before + 1]
        if a and not a.open then
            for j = 1, learnedN do
                local l = crossings[j]
                if l.za == a.za and l.zb == a.zb and Dist(l.wa, a.wa) <= LEARNED_REPLACES then
                    l.mobs = l.mobs or a.mobs
                    local back = crossings[j % 2 == 1 and j + 1 or j - 1]
                    if back then back.mobs = back.mobs or a.mobs end
                    table.remove(crossings, before + 2); table.remove(crossings, before + 1)
                    break
                end
            end
        end
    end
    for _, c in ipairs(crossings) do
        byZone[c.za] = byZone[c.za] or {}
        table.insert(byZone[c.za], c)
    end
    return crossings
end
AetherLedger_Travel_ForgetCrossings = function() crossings = nil end   -- after the data changes (and for tests)

-- ==========================================
-- CROSSINGS YOU WALK (Dec 4, part 2): twice a second, where you are; when
-- the zone changes between two readings close together (you walked, not
-- flew or ported), the spot is kept on both zones' maps. Walked again
-- nearby, it's averaged in. These replace the built-in crossings near them.
-- ==========================================
local RECORD_GAP, RECORD_STEP, RECORD_MERGE, RECORD_MAX = 1.5, 40, 60, 400
-- Some borders lie just off the next zone's map (Redridge Pass comes into the
-- Swamp of Sorrows above its map's top edge): for a few steps the game gives
-- no position. The crossing still counts when you turn up again soon, close by.
local BLIND_GAP, BLIND_STEP = 15, 120
local TURN_BACK = 90        -- seconds: back over the same border this soon undoes the crossing
-- The zone-level map you're in (not a town or cave map inside it).
local zoneLevel = {}
local function ZoneLevel(map)
    if not map then return nil end
    if zoneLevel[map] ~= nil then return zoneLevel[map] or nil end
    local m = map
    for _ = 1, 6 do
        local info = C_Map.GetMapInfo and C_Map.GetMapInfo(m)
        if not info then break end
        local zoneType = (Enum and Enum.UIMapType and Enum.UIMapType.Zone) or 3
        if info.mapType == zoneType then zoneLevel[map] = m; return m end
        if not info.mapType or info.mapType < zoneType or not info.parentMapID or info.parentMapID == 0 then break end
        m = info.parentMapID
    end
    zoneLevel[map] = false
    return nil
end
local function Learn(za, xa, ya, zb, xb, yb)
    AetherLedgerDB = AetherLedgerDB or {}
    local db = AetherLedgerDB
    db.crossings = db.crossings or {}
    local wa = World(za, xa, ya)
    for _, c in ipairs(db.crossings) do
        local same = c[1] == za and c[4] == zb
        local flipped = c[1] == zb and c[4] == za
        if same or flipped then
            local cw = same and World(c[1], c[2] / 100, c[3] / 100) or World(c[4], c[5] / 100, c[6] / 100)
            if Dist(cw, wa) <= RECORD_MERGE then
                local n = math.min(c[7] or 1, 19)
                local ax, ay, bx, by = xa * 100, ya * 100, xb * 100, yb * 100
                if flipped then ax, ay, bx, by = bx, by, ax, ay end
                c[2], c[3] = (c[2] * n + ax) / (n + 1), (c[3] * n + ay) / (n + 1)
                c[5], c[6] = (c[5] * n + bx) / (n + 1), (c[6] * n + by) / (n + 1)
                c[7] = n + 1
                crossings = nil
                return c, false
            end
        end
    end
    if #db.crossings >= RECORD_MAX then return nil end
    local c = { za, xa * 100, ya * 100, zb, xb * 100, yb * 100, 1 }
    db.crossings[#db.crossings + 1] = c
    crossings = nil
    return c, true
end
local rec
local function RecordTick()
    local map = C_Map.GetBestMapForUnit and C_Map.GetBestMapForUnit("player")
    local inside = IsInInstance and IsInInstance()
    if inside or (UnitOnTaxi and UnitOnTaxi("player")) then rec = nil; return end
    local function Blind()          -- no position here: remember where you were, for a while
        if rec and GetTime() - rec.t <= BLIND_GAP then rec.blind = true else rec = nil end
    end
    if not map then Blind(); return end
    local zone = ZoneLevel(map)
    local pos = zone and C_Map.GetPlayerMapPosition(zone, "player")
    if not pos then Blind(); return end
    local x, y = pos:GetXY()
    if not x or (issecretvalue and issecretvalue(x)) or (x == 0 and y == 0) then Blind(); return end
    local w = World(zone, x, y)
    if not w then rec = nil; return end
    local now = GetTime()
    if rec and rec.zone ~= zone and now - rec.t <= (rec.blind and BLIND_GAP or RECORD_GAP)
            and Dist(rec.w, w) <= (rec.blind and BLIND_STEP or RECORD_STEP) then
        local back = AetherLedger_Travel.lastCross
        if back and back.c[1] and back.to == rec.zone and back.from == zone and now - back.t <= TURN_BACK
                and Dist(back.w, w) <= RECORD_MERGE then
            -- straight back where you came from: a step over the border, not a way through
            local db = AetherLedgerDB
            local c = back.c
            c[7] = (c[7] or 1) - 1
            if c[7] <= 0 and db and db.crossings then
                for i, d in ipairs(db.crossings) do if d == c then table.remove(db.crossings, i) break end end
            end
            crossings = nil
            AetherLedger_Travel.lastCross = nil
            rec = { zone = zone, x = x, y = y, w = w, t = now }
            return
        end
        local c, new = Learn(rec.zone, rec.x, rec.y, zone, x, y)
        AetherLedger_Travel.lastCross = c and { c = c, from = rec.zone, to = zone, t = now, w = w } or nil
        if AetherLedger_Travel.debug and c then
            AetherLedger_Travel.debug(string.format("crossing %s: %s %.1f, %.1f -> %s %.1f, %.1f", new and "new" or "seen again",
                MapName(c[1]), c[2], c[3], MapName(c[4]), c[5], c[6]))
        end
    end
    rec = { zone = zone, x = x, y = y, w = w, t = now }
end
AetherLedger_Travel_RecordTick = RecordTick     -- for tests
local recordT = 0
local recorder = CreateFrame and CreateFrame("Frame")
if recorder then
    recorder:SetScript("OnUpdate", function(_, dt)
        recordT = recordT + (dt or 0)
        if recordT < 0.5 then return end
        recordT = 0
        pcall(RecordTick)
    end)
end
function AetherLedger_Travel.CrossingsInfo()
    local list = Learned()
    return #list, list
end
function AetherLedger_Travel.ForgetCrossings()
    if AetherLedgerDB then AetherLedgerDB.crossings = nil end
    crossings = nil
end

-- The zone (one with crossings) a map belongs to: itself or a parent.
ZoneOf = function(map)
    if type(map) == "string" then map = MapByName(map) end
    Crossings()
    for _ = 1, 6 do
        if not map then return nil end
        if zoneSet[map] then return map end
        local info = C_Map.GetMapInfo and C_Map.GetMapInfo(map)
        if not info or not info.parentMapID or info.parentMapID == 0 then return nil end
        map = info.parentMapID
    end
end

-- A crossing through mobs above your level (an exit's mobs = N, Dec 14:
-- Scalding Ridge, "bit of a death run, all nearby mobs are lvl 40+") is
-- taken only when no other way joins the zones. The yards stay real.
local DANGER = 1e6
local goalZone                 -- the trip's own destination (not a dock or flight master on the way)
local avoid = true             -- planning the safe way (false: the risky one, see Risky)
local function Danger(c, lvl)
    if not avoid or not c.mobs or (lvl and lvl >= c.mobs) then return 0 end
    return DANGER
end
-- Your level counts (user, Dec 24 08:42-08:53: "[Deadwind Pass] is a lvl
-- 50-60 area" ... "ledger should give the user a choice. risk a high level
-- zone, or trek for 30 min", design A of mock/route_choice.py): a zone that
-- starts RED or more levels above you (red on AetherCoords' continent map)
-- is gone round however long that takes. When a shorter way goes through it,
-- the window has a tab for each: Play it safe (picked first) and Risk it.
-- The zone you're headed to doesn't count: you asked to go there. No way
-- round: it goes through, and the step says "(mobs 50-60)". Risks are in
-- DANGERs, only for comparing: fewest first, then the shortest.
local RED = 5
local function MyLevel()
    local lvl = UnitLevel and UnitLevel("player")
    if type(lvl) ~= "number" or (issecretvalue and issecretvalue(lvl)) then return nil end
    return lvl
end
local function RedZone(zone, lvl)          -- its lowest and highest level, or nil
    local api = AetherCoords_API
    if not (zone and lvl and api and api.ZoneLevels) then return nil end
    local lo, hi = api.ZoneLevels(zone)
    if lo and lo >= lvl + RED then return lo, hi end
end

-- The zones to walk through from (fromW in fromZone) to (toW in toZone):
-- a list of { from, to, w = the exit (nil on an open border), x, y (0-100) }.
-- nil when it's one zone, or no chain of crossings joins them.
local function ExitPath(fromW, fromZone, toW, toZone)
    if not (fromW and toW and fromZone and toZone) or fromZone == toZone or fromW.inst ~= toW.inst then return nil end
    Crossings()
    local lvl = MyLevel()
    local red = {}
    local function Red(zone)
        if red[zone] == nil then red[zone] = avoid and zone ~= goalZone and RedZone(zone, lvl) ~= nil end
        return red[zone]
    end
    local best, done = {}, {}
    local start = { z = fromZone, w = fromW, pid = "s", cost = 0, pen = 0 }
    best[fromZone .. ":s"] = start
    local goal
    while true do
        local node, key
        for k, n in pairs(best) do
            if not done[k] and (not node or n.cost + n.pen < node.cost + node.pen) then node, key = n, k end
        end
        if not node then break end
        if node.goal then goal = node; break end
        done[key] = true
        local function Offer(k, n)
            local old = best[k]
            if not done[k] and (not old or n.cost + n.pen < old.cost + old.pen) then best[k] = n end
        end
        if node.z == toZone then
            Offer("goal", { goal = true, cost = node.cost + Dist(node.w, toW), pen = node.pen, prev = node })
        end
        for _, c in ipairs(byZone[node.z] or {}) do
            do
                local risk = Red(c.mb) and DANGER or 0
                if c.open then
                    Offer(c.zb .. ":" .. node.pid, { z = c.zb, w = node.w, pid = node.pid, cost = node.cost, pen = node.pen + risk, prev = node, via = c })
                else
                    local d = Dist(node.w, c.wa)
                    if d < math.huge then
                        Offer(c.zb .. ":" .. c.id, { z = c.zb, w = c.wb, pid = c.id, prev = node, via = c,
                                                    cost = node.cost + d + Dist(c.wa, c.wb), pen = node.pen + Danger(c, lvl) + risk })
                    end
                end
            end
        end
    end
    if not goal then return nil end
    local path = {}
    local n = goal.prev
    while n and n.via do
        table.insert(path, 1, { from = n.via.ma, to = n.via.mb, piece = n.via.zb, w = (not n.via.open) and n.via.wa or nil,
                                x = n.via.ax, y = n.via.ay, on = n.via.on, mobs = n.via.mobs, c = n.via })
        n = n.prev
    end
    -- its risk (starting out in a zone like that counts too), and the first such zone
    local start = math.floor(fromZone)
    local out = avoid and RedZone(start, lvl) and start or nil
    local via = out
    for _, t in ipairs(path) do if not via and Red(t.to) then via = t.to end end
    return #path > 0 and path or nil, goal.cost, goal.pen + (out and DANGER or 0), via
end
AetherLedger_Travel_ExitPath = ExitPath

-- Yards on foot from one spot to another: along the chain of zone crossings
-- when they're in different zones, else (or with no chain known) straight.
-- Also the risk (in DANGERs), and the first zone that's too high for you.
RunYards = function(fromW, fromMap, toW, toMap)
    if not (fromW and toW) or fromW.inst ~= toW.inst then return math.huge end
    local fz, tz = Piece(fromMap and ZoneOf(fromMap), fromW), Piece(toMap and ZoneOf(toMap), toW)
    if fz and tz and fz ~= tz then
        -- Remembered (user, Dec 24 09:11: a 0.3 s hitch every 10 s): flight
        -- masters and docks don't move, so on a trip only the run from where
        -- you stand is new. Forgotten when the crossings change.
        local key = string.format("%.1f:%.0f:%.0f:%.1f:%.0f:%.0f:%s:%s:%s", fz, fromW.x, fromW.y, tz, toW.x, toW.y,
            tostring(avoid), tostring(goalZone), tostring(MyLevel()))
        local r = runs[key]
        if not r then
            local _, yards, risk, via = ExitPath(fromW, fz, toW, tz)
            r = { yards or false, risk, via }
            if runsN >= 1500 then runs, runsN = {}, 0 end
            runs[key] = r; runsN = runsN + 1
        end
        if r[1] then return r[1], r[2], r[3] end
    end
    return Dist(fromW, toW), 0
end
AetherLedger_Travel_RunYards = function(...) return RunYards(...) end   -- for tests
AetherLedger_Travel_RunsMeasured = function() return runsN end           -- for tests

-- A crossing's two ends as { map, x, y } (0-1), each on its own zone's map:
-- where you leave c.za, and where you come out in c.zb (user Dec 24 07:40:
-- "entry/exit didn't show up in the swamp of sorrows"). A one-sided crossing
-- has one spot written down; the other map's comes from the world position.
-- Either is nil when the game can't place it on that map.
local function Ends(c)
    if not c or c.open then return nil end
    local function End(zone, on, x, y, w)
        if on == zone then return { map = zone, x = x / 100, y = y / 100 } end
        if not (w and C_Map.GetMapPosFromWorldPos and CreateVector2D) then return nil end
        local ok, _, pos = pcall(C_Map.GetMapPosFromWorldPos, w.inst, CreateVector2D(w.x, w.y), zone)
        if not ok or not pos then return nil end
        local mx, my = pos:GetXY()
        if not mx or not my or (issecretvalue and issecretvalue(mx)) then return nil end
        if mx < -0.05 or mx > 1.05 or my < -0.05 or my > 1.05 then return nil end
        return { map = zone, x = math.max(0, math.min(1, mx)), y = math.max(0, math.min(1, my)) }
    end
    return End(c.ma, c.on, c.ax, c.ay, c.wa), End(c.mb, c.bon, c.bx, c.by, c.wb)
end
AetherLedger_Travel_Ends = Ends      -- for tests

-- Every way out of a zone Ledger knows, for the map's quiet gates (user Dec 30
-- 13:20): { map, x, y (0-1), to, mobs }. One for each road: crossings to the same
-- zone within ROAD of each other on the map share one, the most walked. No gate
-- between zones with an open border, though you've walked it here and there.
local ROAD = 0.06           -- of the map's width
local exitsOf, exitsFrom = {}, nil
function AetherLedger_Travel.Exits(map)
    if not map then return nil end
    local all = Crossings()
    if exitsFrom ~= all then exitsOf, exitsFrom = {}, all end
    if exitsOf[map] then return exitsOf[map] end
    local list, open, found = {}, {}, {}
    for i, c in ipairs(all) do
        if c.ma == map then
            if c.open then open[c.mb] = true
            else found[#found + 1] = { c = c, i = i, n = c.learned and (c.times or 1) or 1.5 } end
        end
    end
    table.sort(found, function(a, b) if a.n ~= b.n then return a.n > b.n end return a.i < b.i end)
    for _, f in ipairs(found) do
        local e = not open[f.c.mb] and Ends(f.c)
        if e then
            local new = true
            for _, o in ipairs(list) do
                -- a map is 3 wide by 2 high
                if o.to == f.c.mb and (o.x - e.x) ^ 2 + ((o.y - e.y) * 2 / 3) ^ 2 < ROAD ^ 2 then new = false; o.mobs = o.mobs and f.c.mobs; break end
            end
            if new then list[#list + 1] = { map = map, x = e.x, y = e.y, to = f.c.mb, mobs = f.c.mobs } end
        end
    end
    exitsOf[map] = list
    return list
end

-- The exit steps on a walk (not the walk's last step).
local function AddExits(steps, fromW, fromMap, toW, toMap)
    local path = ExitPath(fromW, Piece(ZoneOf(fromMap), fromW), toW, Piece(ZoneOf(toMap), toW))
    if not path then return end
    local prev = fromW
    for i, t in ipairs(path) do
        local after = {}
        for j = i, #path do after[path[j].piece] = true end
        local aim = t.w
        if not aim then                          -- open border: toward the next exit, or the end
            for j = i + 1, #path do if path[j].w then aim = path[j].w; break end end
            aim = aim or toW
        end
        local text
        if t.w and t.on == t.from then
            text = string.format("%s: head %s to %s (%.0f, %.0f)", MapName(t.from), Direction(prev, t.w), MapName(t.to), t.x, t.y)
        elseif t.w then          -- the spot is only known on the other zone's map: the waypoint shows it
            text = string.format("%s: head %s to %s", MapName(t.from), Direction(prev, t.w), MapName(t.to))
        else
            text = string.format("%s: head %s into %s", MapName(t.from), Direction(prev, aim), MapName(t.to))
        end
        local out, into = Ends(t.c)
        if into then text = text .. string.format(", coming in at %.0f, %.0f", into.x * 100, into.y * 100) end
        local lvl = MyLevel()
        local lo, hi = RedZone(t.to, lvl)
        if lo then text = text .. string.format(" (mobs %d-%d)", lo, hi)
        elseif t.mobs then text = text .. string.format(" (mobs %d+)", t.mobs) end
        -- what the tabs warn about: not the zone you're headed to, but one
        -- you set out from (where you land) too
        local danger = {}
        if i == 1 and t.from ~= goalZone then
            local a, b = RedZone(t.from, lvl)
            if a then danger[1] = { lo = a, hi = b, map = t.from } end
        end
        if lo and t.to ~= goalZone then danger[#danger + 1] = { lo = lo, hi = hi, map = t.to }
        elseif not lo and t.mobs and lvl and lvl < t.mobs then danger[#danger + 1] = { lo = t.mobs, map = t.to } end
        steps[#steps + 1] = { kind = "walk", w = aim, exit = true, after = after, text = text,
                              danger = danger[1] and danger or nil,
                              gate = (out or into) and { from = t.from, to = t.to, out = out, into = into } or nil,
                              wp = t.w and { map = t.on, x = t.x / 100, y = t.y / 100, note = "Exit to " .. MapName(t.to) } or nil }
        prev = t.w or prev
    end
end

-- Steps to get from spot "from" to spot "to" on the same continent.
-- fromMap / toMap: the maps those spots are on (for the zone exits).
local function OverLand(steps, from, to, toLabel, flights, toMap, fromMap)
    local _, fs, toFs, ft, alt, run = LandLeg(from, to, flights, toMap, fromMap)
    if fs then
        if toFs > REACHED_YARDS then
            AddExits(steps, from, fromMap, fs.w, fs.map)
            steps[#steps + 1] = { kind = "walk", w = fs.w, text = string.format("Go to %s, the flight master in %s (%.0f, %.0f)",
                fs.name, MapName(fs.map), fs.x * 100, fs.y * 100),
                wp = { map = fs.map, x = fs.x, y = fs.y, note = "Flight master: " .. fs.name, npc = fs.name } }
        end
        local air, learned = FlightTime(fs, ft)
        local text = "Fly to " .. MapName(ft.map) .. " (" .. ft.name .. string.format("), about %d min in the air (%s)",
            math.max(1, math.floor(air / 60 + 0.5)), learned and "timed" or "estimate")
        local speed = GroundSpeed()
        local function Min(yards) return math.max(1, math.floor(yards * WALK_DETOUR / speed / 60 + 0.5)) end
        if run then     -- why this landing (user, Dec 9): the shortest run, and the next best
            text = text .. string.format(alt and alt.via and ": the safest run, about %d min" or ": the shortest run, about %d min", Min(run))
            if alt then
                text = text .. string.format(" (%s, %s: about %d min%s)", MapName(alt.f.map), alt.f.name, Min(alt.yards),
                    alt.via and ", through " .. MapName(alt.via) or "")
            end
        end
        steps[#steps + 1] = { kind = "fly", w = ft.w, flight = ft, from = fs, text = text }
        from, fromMap = ft.w, ft.map
    end
    AddExits(steps, from, fromMap, to, toMap)
    steps[#steps + 1] = { kind = "walk", w = to, final = (toLabel ~= nil), text = toLabel or "" }
end

-- Every way to ride from here: { t, from, to, fromW, toW } (one-way routes
-- only forward; your faction's and everyone's).
local function Rides()
    local side, list = MySide(), {}
    for _, t in ipairs(TRANSPORTS) do
        if t.side == "" or t.side == side then
            local dirs = t.oneway and { { t.a, t.b } } or { { t.a, t.b }, { t.b, t.a } }
            for _, dir in ipairs(dirs) do
                local from = World(dir[1][1], dir[1][2] / 100, dir[1][3] / 100)
                local to = World(dir[2][1], dir[2][2] / 100, dir[2][3] / 100)
                if from and to then list[#list + 1] = { t = t, from = dir[1], to = dir[2], fromW = from, toW = to } end
            end
        end
    end
    return list
end

-- A route to dest { name, map, x, y (0-1) }. Returns steps, or nil and why not.
-- One ride at most: a boat, zeppelin, skyship or the tram, between continents
-- (needed) or on the same one (when it beats going over land, e.g. the tram,
-- the Teldrassil boat, the Feathermoon ferry).
-- start (optional): plan from { w, map } instead of where you are (the
-- Hearthstone route plans from your inn).
local function Plan(dest, start)
    local here = start and start.w or PlayerWorld()
    local hereMap = start and start.map or (C_Map.GetBestMapForUnit and C_Map.GetBestMapForUnit("player"))
    if not here then return nil, "couldn't tell where you are (try again outside)" end
    local target = World(dest.map, dest.x, dest.y)
    if not target then return nil, "couldn't place " .. dest.name .. " on the map" end
    goalZone = ZoneOf(dest.map)
    local flights = KnownFlights()
    local steps = {}
    local label = string.format("Walk to %s in %s (%.0f, %.0f)", dest.name, MapName(dest.map), dest.x * 100, dest.y * 100)
    if dest.route then
        label = string.format("Walk to the road %s travels in %s (%.0f, %.0f): on the move, look along it",
            dest.name, MapName(dest.map), dest.x * 100, dest.y * 100)
    end
    local sameLand = here.inst == target.inst
    local bestCost, bestRisk
    if sameLand then bestCost, bestRisk = LegTime(here, target, flights, dest.map, hereMap) end
    local best
    for _, r in ipairs(Rides()) do
        if r.fromW.inst == here.inst and r.toW.inst == target.inst then
            -- (the dock's own map too: without it the run there was a straight line
            -- with no danger in it; user, Dec 27 13:35, sent through Tanaris at 14)
            local t1, k1 = LegTime(here, r.fromW, flights, r.from[1], hereMap)
            local t2, k2 = LegTime(r.toW, target, flights, dest.map, r.to[1])
            local cost, risk = t1 + RideTime(r.t) + t2, k1 + k2
            -- on the same continent a ride must clearly win (FLY_RATIO), like a flight
            if Beats(cost, risk, bestCost, bestRisk, sameLand and FLY_RATIO or 1) then best, bestCost, bestRisk = r, cost, risk end
        end
    end
    if not best then
        if sameLand then
            OverLand(steps, here, target, label, flights, dest.map, hereMap)
            return steps, nil, target
        end
        return nil, "no zeppelin, boat or skyship route known to " .. MapName(dest.map)
    end
    OverLand(steps, here, best.fromW, nil, flights, best.from[1], hereMap)
    local last = steps[#steps]
    last.text = "Go to " .. best.from[4] .. " (" .. MapName(best.from[1]) .. string.format(" %.0f, %.0f)", best.from[2], best.from[3])
    local dockMap = type(best.from[1]) == "string" and MapByName(best.from[1]) or best.from[1]
    if dockMap then
        last.wp = { map = dockMap, x = best.from[2] / 100, y = best.from[3] / 100, note = best.from[4]:gsub("^%l", string.upper) }
    end
    local text = "Take the " .. best.t.kind .. " to " .. best.to[5]
    if best.t.via then text = text .. " (stay aboard past " .. best.t.via .. ")" end
    steps[#steps + 1] = { kind = "ride", inst = best.toW.inst, w = best.toW,
                          same = (best.fromW.inst == best.toW.inst), text = text }
    OverLand(steps, best.toW, target, label, flights, dest.map, best.to[1])
    return steps, nil, target
end

-- ==========================================
-- HEARTHSTONE (user, Dec 7 14:25-14:40): suggest the Hearthstone wherever
-- it makes sense, even on cooldown ("I can decide to wait for the stone
-- cooldown"), as a second route you can pick (mockup B: two tabs, "Walk and
-- fly" | "Hearthstone"). It's offered when hearthing and going on from your
-- inn beats the normal trip by HEARTH_RATIO, not counting the wait; the one
-- picked first is the faster counting the wait.
-- Where your inn is: the game only gives its name (GetBindLocation), so the
-- spot is learned and kept for all your characters (AetherLedgerDB.innSpots,
-- by name): where you stand when you set it (HEARTHSTONE_BOUND), where you
-- land after hearthing, and the innkeeper nearest you whenever you're in a
-- place with that name. A capital's name finds its innkeeper right away.
-- ==========================================
local HEARTH_ITEM, HEARTH_SPELL = 6948, 8690
local HEARTH_SECONDS = 30      -- the 10 second cast plus the loading screen
local HEARTH_RATIO = 0.9       -- the hearth trip must take under 90% of the normal one
local HEARTH_SAVES = 180        -- and it's only picked first when it saves this many seconds, the wait counted
local INN_YARDS = 400          -- an innkeeper this close counts as your inn's (when you're in its place)
local AT_INN_YARDS = 150       -- already this close to your inn: no hearth

local function InnSpots()
    if not AetherLedgerDB then return {} end
    AetherLedgerDB.innSpots = AetherLedgerDB.innSpots or {}
    return AetherLedgerDB.innSpots
end

local function BindName()
    local ok, name = pcall(function() return GetBindLocation and GetBindLocation() end)
    if ok and type(name) == "string" and name ~= "" then return name end
end

-- Seconds left on the Hearthstone (0 = ready), or nil without one.
local function HearthCooldown()
    if GetItemCount and (GetItemCount(HEARTH_ITEM) or 0) < 1 then return nil end
    local f = (C_Container and C_Container.GetItemCooldown) or GetItemCooldown
    if not f then return 0 end
    local ok, start, duration = pcall(f, HEARTH_ITEM)
    if not ok or not start or start <= 0 or not duration or duration <= 0 then return 0 end
    return math.max(0, start + duration - GetTime())
end

local function Innkeepers(map)
    local list = {}
    local seed = AetherPathfinder_Seed and AetherPathfinder_Seed[map]
    for _, n in ipairs(seed or {}) do
        if n[3] == "Innkeeper" then list[#list + 1] = { name = n[2], x = n[6], y = n[7] } end
    end
    return list
end

-- Your inn: its world spot and { map, x, y, name }, or nil if not known yet.
local function BindSpot()
    local name = BindName()
    if not name then return nil end
    local s = InnSpots()[name]
    if not s then
        local map = MapByName(name)              -- a capital: its own innkeeper
        local inns = map and Innkeepers(map) or {}
        if #inns == 1 then s = { map, inns[1].x, inns[1].y } end
    end
    if not s then return nil end
    local w = World(s[1], s[2], s[3])
    return w and { w = w, map = s[1], x = s[2], y = s[3], name = name } or nil
end

local function RememberInn(map, x, y)
    local name = BindName()
    if name and map and x then InnSpots()[name] = { map, x, y } end
end
local function RememberHere()
    local map = C_Map.GetBestMapForUnit and C_Map.GetBestMapForUnit("player")
    local pos = map and C_Map.GetPlayerMapPosition(map, "player")
    if not pos then return end
    local x, y = pos:GetXY()
    if x and not (x == 0 and y == 0) then RememberInn(map, x, y) end
end
-- In a place named like your inn's: the innkeeper nearest you there.
local function LearnFromPlace()
    local name = BindName()
    if not name or InnSpots()[name] then return end
    local sub = GetSubZoneText and GetSubZoneText()
    local zone = GetZoneText and GetZoneText()
    if sub ~= name and zone ~= name then return end
    local map = C_Map.GetBestMapForUnit and C_Map.GetBestMapForUnit("player")
    local here = PlayerWorld()
    if not (map and here) then return end
    local best, bestD
    for _, n in ipairs(Innkeepers(map)) do
        local d = Dist(here, World(map, n.x, n.y))
        if d < (bestD or math.huge) then best, bestD = n, d end
    end
    if best and bestD <= INN_YARDS then RememberInn(map, best.x, best.y) end
end
AetherLedger_Travel.HEARTH_SAVES = HEARTH_SAVES
AetherLedger_Travel.LearnInn = LearnFromPlace
AetherLedger_Travel.BindSpot = BindSpot

-- The Hearthstone route to dest, when it makes sense: its steps, its time
-- (without the wait), the seconds left on the stone. normalT: the normal
-- trip's time (nil when there isn't one).
-- Run a planning function for the risky way: zones above your level count
-- like any other. (The first three values it returns.)
local function Risky(fn, ...)
    avoid = false
    local ok, a, b, c = pcall(fn, ...)
    avoid = true
    if not ok then error(a, 0) end
    return a, b, c
end
-- The mobs above your level on a plan: how many zones, the lowest and
-- highest level (nil for "40+"), and the zones' names.
local function Dangers(steps)
    local n, lo, hi, names = 0, nil, nil, {}
    for _, s in ipairs(steps or {}) do
        for _, d in ipairs(s.danger or {}) do
            n = n + 1
            if not lo or d.lo < lo then lo = d.lo end
            if d.hi and (not hi or d.hi > hi) then hi = d.hi end
            names[#names + 1] = MapName(d.map)
        end
    end
    if n == 0 then return nil end
    return { n = n, names = names, text = hi and string.format("mobs %d-%d", lo, hi) or string.format("mobs %d+", lo) }
end
local function HearthPlan(dest, target, normalT, normalRisk)
    if AetherLedgerDB and AetherLedgerDB.hearth == false then return nil end
    local cd = HearthCooldown()
    if not cd then return nil end
    local inn = BindSpot()
    if not inn then return nil end
    local here = PlayerWorld()
    if here and Dist(here, inn.w) <= AT_INN_YARDS then return nil end
    local legT, _, risk = AetherLedger_Travel.Trip({ w = inn.w, map = inn.map }, { w = target, map = dest.map }, dest.name)
    if not legT then return nil end
    local t = HEARTH_SECONDS + legT
    -- a hearth trip past mobs above your level isn't offered when the normal
    -- one is safe; a safe one is, when the normal one isn't
    risk = (risk or 0) - (normalRisk or 0)
    if normalT and (risk > 0 or (risk == 0 and t >= normalT * HEARTH_RATIO)) then return nil end
    local rest = Plan(dest, { w = inn.w, map = inn.map })
    if not rest then return nil end
    local steps = { { kind = "hearth", inst = inn.w.inst, w = inn.w, text = "Use your Hearthstone: " .. inn.name } }
    for _, st in ipairs(rest) do steps[#steps + 1] = st end
    return steps, t, cd, risk < 0
end

local function Minutes(seconds) return math.max(1, math.floor(seconds / 60 + 0.5)) end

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
local AetherCloseButton = AetherHub_CloseButton or function(p)   -- the one Aether close button (AetherHub)
    local b = CreateFrame("Button", nil, p); b:SetSize(18, 18); b:SetPoint("TOPRIGHT", p, "TOPRIGHT", -6, -6)
    b:SetScript("OnClick", function() p:Hide() end); return b
end
-- The one Aether close button (AetherHub, Dec 15): hides its parent.
local function AetherClose(parent) return AetherCloseButton(parent) end

-- ==========================================
-- WINDOW
-- ==========================================

local win, trip
local tick = 0
-- You closed the window (user Dec 18 06:36: "Directions should be hidden
-- when the window is closed and should be brought back when the directions
-- text is clicked in the tracker"): the trip keeps going, its waypoints
-- stay; Ledger's own re-plans keep it hidden; asking for directions, or the
-- tracker's "Directions", shows it again. Asking for the same place too (user's
-- clip Dec 24 07:28: Nat Pagle's icon clicked again and again, nothing
-- came up): a re-plan hands Start the trip's own dest, a click a new one.
local userHid = false

-- Fades to AetherMeter's out-of-combat transparency (or 30% without it), and
-- is solid for 10 seconds after you click or drag it, or a step is done. A
-- fight doesn't light it up (user, Jan 2: "when a fight starts, both meter
-- and directions light up. should not be the case"): that's the meter's job.
local WAKE_SECONDS = 10
local awakeUntil = 0
local hovered = false        -- the mouse is over the window: stay solid
local HOVER_LINGER = 2       -- seconds it stays solid after the mouse leaves

local SHOW_ARRIVED, FADE_SECONDS = 2.5, 1.5   -- "You're there!" stays this long, then fades out

local function ApplyAlpha()
    if not win then return end
    if trip and trip.doneAt then                 -- arrived: hold, then fade away
        local t = GetTime() - trip.doneAt
        win:SetAlpha(t < SHOW_ARRIVED and 1 or math.max(0, 1 - (t - SHOW_ARRIVED) / FADE_SECONDS))
        return
    end
    if hovered or GetTime() < awakeUntil then win:SetAlpha(1); return end
    local m = (type(AetherPanels) == "table" and AetherPanels) or AetherMeterDB or {}
    win:SetAlpha(m.opacityOutCombat or 0.3)
end

local function Wake()
    awakeUntil = GetTime() + WAKE_SECONDS
    ApplyAlpha()
end

-- Dec 7 (mockup B): the two route tabs, "Walk and fly" | "Hearthstone".
-- The one you're on: navy, white name, gold underline; the other dimmer.
local TAB_H, TAB_H3 = 32, 49       -- two lines; three when there's a risky way
-- What a tab means, when there's a risky way: title, text.
local function TabTip(key)
    local d, lvl = trip.alt.danger[key], MyLevel()
    local through = d and string.format("Goes through %s, %s (you: %s).", table.concat(d.names, " and "), d.text, tostring(lvl or "?"))
    if key == "risk" then return { "Risk it", (through or "") .. " Stay on the road!" } end
    if key == "hearth" then return { "Hearthstone", through or "Goes around zones far above your level." } end
    return { "Play it safe", through and (through .. " There's no way around it.") or "Goes around zones that start 5 or more levels above you." }
end
local function RouteTab(key)
    local b = CreateFrame("Button", nil, win, "BackdropTemplate")
    b:SetHeight(TAB_H)
    if b.SetBackdrop then
        b:SetBackdrop({ bgFile = "Interface\\Buttons\\WHITE8x8", edgeFile = "Interface\\Buttons\\WHITE8x8", edgeSize = 1 })
    end
    local hl = b:CreateTexture(nil, "HIGHLIGHT")
    hl:SetPoint("TOPLEFT", 1, -1); hl:SetPoint("BOTTOMRIGHT", -1, 1)
    hl:SetColorTexture(0.3, 0.65, 1, 0.15)
    b.name = b:CreateFontString(nil, "OVERLAY", "AetherFontHighlightSmall")
    b.name:SetPoint("TOPLEFT", 8, -5)
    b.name:SetJustifyH("LEFT")
    b.time = b:CreateFontString(nil, "OVERLAY", "AetherFontHighlightSmall")
    b.time:SetPoint("TOPLEFT", 8, -18)
    b.time:SetJustifyH("LEFT")
    b.note = b:CreateFontString(nil, "OVERLAY", "AetherFontHighlightSmall")      -- a third line, with Risk it
    b.note:SetPoint("TOPLEFT", 8, -31)
    b.note:SetJustifyH("LEFT")
    b.line = b:CreateTexture(nil, "OVERLAY")
    b.line:SetColorTexture(1, 0.69, 0, 1)                 -- Aether gold
    b.line:SetHeight(2)
    b.line:SetPoint("BOTTOMLEFT", 6, 1); b.line:SetPoint("BOTTOMRIGHT", -6, 1)
    b:SetScript("OnClick", function() Wake(); AetherLedger_Travel.Choose(key) end)
    b:SetScript("OnEnter", function(self)
        hovered = true; ApplyAlpha()
        local tip = trip and trip.alt and trip.alt.risk and TabTip(key)
        if tip and GameTooltip then
            GameTooltip:SetOwner(self, "ANCHOR_TOP")
            GameTooltip:AddLine(tip[1], 1, 0.69, 0)
            GameTooltip:AddLine(tip[2], 0.85, 0.87, 0.9, true)
            GameTooltip:Show()
        end
    end)
    b:SetScript("OnLeave", function()
        hovered = false
        awakeUntil = math.max(awakeUntil, GetTime() + HOVER_LINGER)
        ApplyAlpha()
        if GameTooltip then GameTooltip:Hide() end
    end)
    if AetherHub_Round then AetherHub_Round(b, 5) end
    b:Hide()
    return b
end
local function SetTab(b, on, name, time, note, danger)
    if b.SetBackdropColor then
        if on then
            b:SetBackdropColor(0.07, 0.17, 0.32, 0.95); b:SetBackdropBorderColor(0.3, 0.65, 1, 0.9)
        else
            b:SetBackdropColor(0.03, 0.09, 0.19, 0.95); b:SetBackdropBorderColor(0.3, 0.65, 1, 0.43)
        end
    end
    b.name:SetText(name); b.time:SetText(time); b.note:SetText(note or "")
    b:SetHeight(note and TAB_H3 or TAB_H)
    if danger then b.note:SetTextColor(1, 0.45, 0.3, on and 1 or 0.8)
    elseif on then b.note:SetTextColor(0.73, 0.73, 0.73)
    else b.note:SetTextColor(0.59, 0.61, 0.67) end
    if on then
        b.name:SetTextColor(1, 1, 1); b.time:SetTextColor(0.73, 0.73, 0.73)
    else
        b.name:SetTextColor(0.59, 0.61, 0.67); b.time:SetTextColor(0.59, 0.61, 0.67)
    end
    b.line:SetShown(on)
    b:Show()
end

local function BuildWindow()
    win = CreateFrame("Frame", "AetherLedgerTravel", UIParent, "BackdropTemplate")
    win:SetSize(300, 100)
    win:SetPoint("RIGHT", UIParent, "RIGHT", -40, 120)
    win:SetFrameStrata("MEDIUM")
    win:SetToplevel(true)                  -- front when clicked, behind other windows when they are
    win:SetMovable(true)
    win:SetClampedToScreen(true)
    win:EnableMouse(true)
    win:RegisterForDrag("LeftButton")
    win:SetScript("OnDragStart", function(self) Wake(); self:StartMoving() end)
    win:SetScript("OnDragStop", function(self)
        self:StopMovingOrSizing()
        if AetherLedger_SavePos then AetherLedger_SavePos(self, "travel") end
        Wake()
    end)
    win:SetScript("OnMouseDown", Wake)
    win:SetScript("OnEnter", function() hovered = true; ApplyAlpha() end)
    win:SetScript("OnLeave", function()
        hovered = false
        awakeUntil = math.max(awakeUntil, GetTime() + HOVER_LINGER)
        ApplyAlpha()
    end)
    if win.SetBackdrop then
        win:SetBackdrop({ bgFile = "Interface\\Buttons\\WHITE8x8", edgeFile = "Interface\\Buttons\\WHITE8x8", edgeSize = 1 })
        win:SetBackdropColor(0.05, 0.06, 0.09, 0.88)
        win:SetBackdropBorderColor(0.3, 0.65, 1, 0.8)
    end
    AetherDecorate(win, 26)
    if AetherHub_ReadingPane then AetherHub_ReadingPane(win) end   -- text on a soft-edged pane, the mist around it (Dec 15)
    if AetherSkins_Grip then AetherSkins_Grip(win) end   -- corner grip: drag to size it (AetherSkins)
    win.title = win:CreateFontString(nil, "OVERLAY", "AetherFontNormal")
    win.title:SetPoint("TOPLEFT", 10, -8)
    win.title:SetPoint("RIGHT", win, "RIGHT", -26, 0)
    win.title:SetJustifyH("LEFT")
    win.title:SetWordWrap(false)          -- one line, so it always fits the title strip
    if win.title.SetMaxLines then win.title:SetMaxLines(1) end
    win.rows = {}                         -- one row per step: a marker column and wrapped text
    win.extra = win:CreateFontString(nil, "OVERLAY", "AetherFontHighlightSmall")
    win.extra:SetJustifyH("LEFT")
    local close = AetherClose(win)
    close:SetScript("OnClick", function() AetherLedger_Travel.Hide() end)
    -- End Trip (user Dec 18 06:36: "add a button to the directions window
    -- to end the trip"): the directions and their waypoints end, and the
    -- tracker's "Directions" goes away. Faint red edge, like Clear buttons.
    win.endTrip = AetherButton(win, nil, true)
    win.endTrip:SetText("End Trip")
    win.endTrip:SetSize(84, 20)
    if win.endTrip.SetBackdropBorderColor then win.endTrip:SetBackdropBorderColor(0.85, 0.35, 0.35, 0.7) end
    win.endTrip:SetScript("OnClick", function() AetherLedger_Travel.End() end)
    win.endTrip:SetScript("OnEnter", function(self)
        hovered = true; ApplyAlpha()
        if GameTooltip then
            GameTooltip:SetOwner(self, "ANCHOR_BOTTOM")
            GameTooltip:AddLine("End Trip", 1, 0.69, 0)
            GameTooltip:AddLine("Stops these directions and takes their waypoints off the map. To get them back, use Directions in the Hub (Quests & Mobs) or /ledger dir. Closing the window (X) only hides them.", 0.85, 0.87, 0.9, true)
            GameTooltip:Show()
        end
    end)
    win.endTrip:SetScript("OnLeave", function()
        hovered = false
        awakeUntil = math.max(awakeUntil, GetTime() + HOVER_LINGER)
        ApplyAlpha()
        if GameTooltip then GameTooltip:Hide() end
    end)
    win.tabWalk, win.tabRisk, win.tabHearth = RouteTab("walk"), RouteTab("risk"), RouteTab("hearth")
    win:Hide()
end
-- The directions run twice a second, window shown or hidden.
local pulse = CreateFrame("Frame")
pulse:SetScript("OnUpdate", function(_, elapsed)
    tick = tick + (elapsed or 0)
    if tick < 0.5 then return end
    tick = 0
    if not trip then return end
    AetherLedger_Travel.Update()
    ApplyAlpha()
end)

-- Width of a text on one line (wrapping ignored).
local function OneLineWidth(fs, text)
    fs:SetText(text)
    if fs.GetUnboundedStringWidth then
        local ok, w = pcall(fs.GetUnboundedStringWidth, fs)
        if ok and w then return w end
    end
    return fs:GetStringWidth() or 0
end

local MIN_W, MAX_W = 280, 430   -- the window grows to fit, up to MAX_W, then wraps
local TABS_MIN_W, TABS_MIN_W3 = 330, 370          -- with the two route tabs (Dec 7)
local PADX, MARK = 10, 14       -- side padding; the marker column (> or a check)

local function Row(i)
    local r = win.rows[i]
    if r then return r end
    r = {}
    r.mark = win:CreateFontString(nil, "OVERLAY", "AetherFontHighlightSmall")
    r.mark:SetJustifyH("LEFT")
    r.check = win:CreateTexture(nil, "OVERLAY")
    r.check:SetTexture("Interface\\RaidFrame\\ReadyCheck-Ready")
    r.check:SetSize(11, 11)
    r.text = win:CreateFontString(nil, "OVERLAY", "AetherFontHighlightSmall")
    r.text:SetJustifyH("LEFT")
    r.text:SetWordWrap(true)
    r.text:SetSpacing(2)
    win.rows[i] = r
    return r
end

local function Render(extra)
    if not trip then return end
    -- Title: destination and zone; if that's too long, the destination alone
    -- (and if even that is too long, the game trims it with "..."). An NPC's
    -- job goes after the name in grey instead of the zone (user Dec 16 09:28:
    -- "To Arnold Leland (Fishing Trainer) (Stormwind City)"); the step says
    -- the zone.
    local full = trip.dest.sub and ("To " .. trip.dest.name .. "  |cffa0a6b2\194\183  " .. trip.dest.sub .. "|r")
        or ("To " .. trip.dest.name .. " (" .. MapName(trip.dest.map) .. (trip.dest.route and ", on the move)" or ")"))
    local titleText = full
    if OneLineWidth(win.title, full) + PADX + 40 > MAX_W then titleText = "To " .. trip.dest.name end
    local want = OneLineWidth(win.title, titleText) + PADX + 40
    for _, step in ipairs(trip.steps) do
        want = math.max(want, OneLineWidth(win.extra, step.text) + PADX * 2 + MARK + 2)
    end
    if extra then want = math.max(want, OneLineWidth(win.extra, extra) + PADX * 2) end
    if trip.alt then want = math.max(want, trip.alt.risk and trip.alt.hearth and TABS_MIN_W3 or TABS_MIN_W) end
    local width = math.floor(math.min(MAX_W, math.max(MIN_W, want)) + 0.5)
    win:SetWidth(width)
    win.title:SetText(titleText)

    local y = -34                    -- just below the title strip (26) and its underline
    if trip.alt and win.tabWalk then
        local alt, three = trip.alt, trip.alt.risk ~= nil and trip.alt.risk ~= false
        local cd = alt.hearth and HearthCooldown() or 0
        local ready = cd >= 30 and ("ready in " .. Minutes(cd) .. " min") or nil
        local function About(t) return t and ("about " .. Minutes(t) .. " min") or "" end
        local list = { { win.tabWalk, "walk", three and "Play it safe" or "Walk and fly", About(alt.walk),
                         three and (Minutes(alt.walk) - Minutes(alt.risk)) .. " min longer" } }
        if three then list[#list + 1] = { win.tabRisk, "risk", "Risk it", About(alt.risk) } end
        if alt.hearth then
            list[#list + 1] = { win.tabHearth, "hearth", "Hearthstone",
                About(alt.hearth) .. (ready and not three and ("  ready in " .. Minutes(cd)) or ""), three and (ready or "a safe way") }
        end
        win.tabWalk:Hide(); win.tabRisk:Hide(); win.tabHearth:Hide()
        local tw = (width - 16 - 8 * (#list - 1)) / #list
        for i, t in ipairs(list) do
            local b, d = t[1], three and alt.danger[t[2]] or nil
            b:ClearAllPoints(); b:SetPoint("TOPLEFT", win, "TOPLEFT", 8 + (i - 1) * (tw + 8), -32); b:SetWidth(tw)
            SetTab(b, trip.choice == t[2], t[3], t[4], d and d.text or t[5] or nil, d ~= nil)
        end
        y = -32 - (three and TAB_H3 or TAB_H) - 10
    elseif win.tabWalk then
        win.tabWalk:Hide(); win.tabRisk:Hide(); win.tabHearth:Hide()
    end
    local textW = width - PADX * 2 - MARK
    for i, step in ipairs(trip.steps) do
        local r = Row(i)
        r.mark:ClearAllPoints(); r.mark:SetPoint("TOPLEFT", win, "TOPLEFT", PADX, y)
        r.check:ClearAllPoints(); r.check:SetPoint("TOPLEFT", win, "TOPLEFT", PADX - 1, y + 1)
        r.text:ClearAllPoints(); r.text:SetPoint("TOPLEFT", win, "TOPLEFT", PADX + MARK, y)
        r.text:SetWidth(textW)
        r.text:SetText(step.text)
        r.mark:SetText(i == trip.at and ">" or "")
        r.check:SetShown(i < trip.at)
        if i < trip.at then
            r.text:SetTextColor(0.53, 0.53, 0.53)
        elseif i == trip.at then
            r.text:SetTextColor(1, 0.69, 0); r.mark:SetTextColor(1, 0.69, 0)
        else
            r.text:SetTextColor(0.73, 0.73, 0.73)
        end
        r.mark:Show(); r.text:Show()
        y = y - (r.text:GetStringHeight() or 12) - 4
    end
    for i = #trip.steps + 1, #win.rows do
        local r = win.rows[i]; r.mark:Hide(); r.text:Hide(); r.check:Hide()
    end
    win.extra:ClearAllPoints()
    if extra then
        y = y - 6
        win.extra:SetPoint("TOPLEFT", win, "TOPLEFT", PADX, y)
        win.extra:SetWidth(width - PADX * 2)
        win.extra:SetText(extra)
        win.extra:Show()
        y = y - (win.extra:GetStringHeight() or 12)
    else
        win.extra:SetText(""); win.extra:Hide()
    end
    if win.endTrip then
        y = y - 10
        win.endTrip:ClearAllPoints(); win.endTrip:SetPoint("TOPRIGHT", win, "TOPRIGHT", -PADX, y)
        win.endTrip:SetShown(not trip.doneAt)
        if not trip.doneAt then y = y - 20 end
    end
    win:SetHeight(math.floor(-y + 10 + 0.5))
end

-- ==========================================
-- FLIGHT MAP GLOW
-- ==========================================

local glow
local function GlowOn(button)
    if not glow then
        -- Round, in the Aether gold, like the route markers' glow (user, Dec 1
        -- 05:01: the old one was a green square, Blizzard's button border).
        local M = "Interface\\AddOns\\AetherHub\\Media\\"
        glow = CreateFrame("Frame", nil, UIParent)
        glow:SetFrameStrata("TOOLTIP")
        local t = glow:CreateTexture(nil, "OVERLAY")
        t:SetAllPoints()
        t:SetTexture(M .. "wp_glow")
        t:SetBlendMode("ADD")
        t:SetVertexColor(1, 0.69, 0)
        local ring = glow:CreateTexture(nil, "OVERLAY", nil, 1)
        ring:SetPoint("CENTER")
        ring:SetTexture(M .. "wp_ring")
        ring:SetVertexColor(1, 0.69, 0)
        glow.ring = ring
        local anim = glow:CreateAnimationGroup()
        anim:SetLooping("BOUNCE")
        local a = anim:CreateAnimation("Alpha")
        a:SetFromAlpha(1); a:SetToAlpha(0.35); a:SetDuration(0.9)
        glow.anim = anim
    end
    glow:ClearAllPoints()
    glow:SetPoint("CENTER", button, "CENTER")
    local s = math.max(20, button:GetWidth() or 20)
    glow:SetSize(s * 2.6, s * 2.6)
    glow.ring:SetSize(s * 1.35, s * 1.35)
    glow:Show()
    glow.anim:Play()
end

local function GlowOff()
    if glow then glow.anim:Stop(); glow:Hide() end
end

-- On the flight map, find the node for the flight master you're flying to and make it glow.
local function MarkFlightNode()
    local step = trip and trip.steps[trip.at]
    local fly = step and step.kind == "fly" and step
    if not fly then
        for i = trip and trip.at or 1, trip and #trip.steps or 0 do
            if trip.steps[i].kind == "fly" then fly = trip.steps[i]; break end
        end
    end
    if not fly or not (NumTaxiNodes and TaxiNodePosition) then return end
    local taxiMap = (GetTaxiMapID and GetTaxiMapID()) or nil
    local best, bestDist
    for i = 1, NumTaxiNodes() or 0 do
        local x, y = TaxiNodePosition(i)
        local w = x and taxiMap and World(taxiMap, x, y)
        local d = w and Dist(w, fly.w) or math.huge
        if d < (bestDist or math.huge) then best, bestDist = i, d end
    end
    if not best or bestDist > 200 then return end
    local name = TaxiNodeName and TaxiNodeName(best)
    if name then print(PREFIX .. "fly to |cffffb000" .. name .. "|r.") end
    local button = _G["TaxiButton" .. best]
    if not button and FlightMapFrame and FlightMapFrame.EnumerateAllPins then
        pcall(function()
            for pin in FlightMapFrame:EnumerateAllPins() do
                if pin.taxiNodeData and pin.taxiNodeData.slotIndex == best then button = pin end
            end
        end)
    end
    if button then GlowOn(button) end
end

-- ==========================================
-- PROGRESS
-- ==========================================

AetherLedger_Travel = AetherLedger_Travel or {}

-- ==========================================
-- TRIP TIME (for the quest route planner)
-- ==========================================
-- How long a trip takes, roughly, and how it goes in a few words ("Boat to
-- Booty Bay, fly to Sentinel Hill"). Same choices as the directions (Plan):
-- one ride at most, flights you know. from/to: { map, x, y } (0-1);
-- from nil = where you are. Returns seconds, words; nil if no way is known.
local function Short(name) return (tostring(name or "?"):gsub(",.*$", "")) end
local function PlaceName(map, x, y, fallback)
    if C_MapExplorationInfo and C_MapExplorationInfo.GetExploredAreaIDsAtPosition and C_Map.GetAreaInfo and CreateVector2D then
        local ok, ids = pcall(C_MapExplorationInfo.GetExploredAreaIDsAtPosition, map, CreateVector2D(x, y))
        if ok and type(ids) == "table" and ids[1] then
            local ok2, name = pcall(C_Map.GetAreaInfo, ids[1])
            if ok2 and type(name) == "string" and name ~= "" then return name end
        end
    end
    return fallback or MapName(map)
end
AetherLedger_Travel.PlaceName = PlaceName
AetherLedger_Travel.World = function(map, x, y) return World(map, x, y) end
AetherLedger_Travel.Flights = function() return KnownFlights() end
AetherLedger_Travel.Beats = Beats         -- for whoever compares trips (AetherLedger_Trainers)

local function LandTime(from, to, flights, toMap, toName, fromMap)
    local t, fs, _, ft, _, _, risk = LandLeg(from, to, flights, toMap, fromMap)
    if fs then return t, "fly to " .. Short(PlaceName(ft.map, ft.x, ft.y, toName or MapName(ft.map))), risk end
    return t, nil, risk
end

function AetherLedger_Travel.Trip(from, to, toName, flights)
    local a = from and (from.w or World(from.map, from.x, from.y)) or PlayerWorld()
    local b = to and (to.w or World(to.map, to.x, to.y))
    if not (a and b) then return nil end
    -- the map you start on, as Plan has it: walks are measured the same way
    -- (Dec 14: they weren't, and "faster from here" planned again every 10 s)
    local aMap = from and from.map or (not from and C_Map.GetBestMapForUnit and C_Map.GetBestMapForUnit("player")) or nil
    goalZone = ZoneOf(to.map)
    flights = flights or KnownFlights()
    local sameLand = a.inst == b.inst
    local best, bestWords, bestRisk
    if sameLand then best, bestWords, bestRisk = LandTime(a, b, flights, to.map, toName, aMap) end
    for _, r in ipairs(Rides()) do
        if r.fromW.inst == a.inst and r.toW.inst == b.inst then
            local t1, w1, k1 = LandTime(a, r.fromW, flights, r.from[1], nil, aMap)
            local t2, w2, k2 = LandTime(r.toW, b, flights, to.map, toName, r.to[1])
            local t = t1 + RideTime(r.t) + t2
            if Beats(t, k1 + k2, best, bestRisk, sameLand and FLY_RATIO or 1) then      -- (as in Plan)
                best, bestRisk = t, k1 + k2
                -- every leg, the one to the boat too (user, Nov 29: "Boat to
                -- Menethil Harbor" from Ratchet left out the flight to Auberdine)
                local words = {}
                if w1 then words[#words + 1] = w1 end
                words[#words + 1] = r.t.kind .. " to " .. r.to[5]
                if w2 then words[#words + 1] = w2 end
                bestWords = table.concat(words, ", ")
            end
        end
    end
    if not best then return nil end
    bestWords = bestWords and (bestWords:gsub("^%l", string.upper)) or "Walk"
    return best, bestWords, bestRisk
end

-- A quest giver on the move (AetherLedger_Routes): his route on the map, as
-- world spots, so "there" is anywhere along it.
local ROUTE_YARDS = 40
-- Dec 7 (user: "the directions should update based on current location.
-- they do not"): on the same continent too, plan again from where you are
-- when you've wandered off the step you're on, or when starting over from
-- here is clearly faster than the rest of the plan.
local DRIFT_YARDS = 200       -- this much farther from the step's spot than the closest you've been
local RECHECK_SECONDS = 10    -- how often to compare a fresh plan with the rest of this one
local FASTER_RATIO = 0.8      -- a fresh plan must take under 80% of the time left
local function RouteOf(dest)
    local r = dest.qid and AetherLedger_Routes and AetherLedger_Routes[dest.qid]
    if not r or r[1] ~= dest.map then return nil end
    local pts = {}
    for i = 2, #r - 1, 2 do
        local w = World(r[1], r[i] / 100, r[i + 1] / 100)
        if w then pts[#pts + 1] = w end
    end
    return #pts >= 2 and pts or nil
end
local function Nearest(here, pts)
    local best, bd
    for _, p in ipairs(pts) do
        local d = Dist(here, p)
        if not bd or d < bd then best, bd = p, d end
    end
    return best, bd or math.huge
end
AetherLedger_Travel_RouteOf = RouteOf     -- for tests

-- The waypoint for the step you're on (Dec 4): an exit, the flight master,
-- the dock. Directions add it next to the destination's own waypoint and
-- move it as steps tick off; none while you fly or ride, or on the last walk.
local stepWp
local function ClearStepWaypoint()
    if stepWp and AetherCoords_API and AetherCoords_API.RemoveWaypoint then AetherCoords_API.RemoveWaypoint(stepWp) end
    stepWp = nil
end
local function SyncStepWaypoint()
    local step = trip and not trip.doneAt and trip.steps[trip.at]
    local wp = step and step.wp
    if trip then
        if trip.wpStep == trip.at and (stepWp ~= nil) == (wp ~= nil) then return end
        trip.wpStep = trip.at
    end
    -- the same spot as the one up already (a new plan, same first step): keep it
    if stepWp and wp and stepWp.map == wp.map and math.abs(stepWp.x - wp.x) < 0.002 and math.abs(stepWp.y - wp.y) < 0.002 then return end
    ClearStepWaypoint()
    if wp and AetherCoords_API and AetherCoords_API.AddWaypoint then
        local w, isNew = AetherCoords_API.AddWaypoint(wp.map, wp.x, wp.y, wp.note, wp.npc)
        stepWp = (isNew ~= false) and w or nil     -- one that was already there (yours, the destination's) stays yours
        if stepWp then stepWp.owner = "AetherLedger" end      -- found again after a reload (swept at login)
    end
end
AetherLedger_Travel_StepWaypoint = function() return stepWp end     -- for tests

local lastDest          -- the last directions asked for (Dec 8: recall)
-- Kept through a reload, per character (user Dec 16 06:28: after a reload
-- the Directions button was gone, the waypoint still on the map). Saved in
-- AetherLedgerDB.lastDir["Name-Realm"]: the destination, and the waypoint
-- Ledger placed for it, if any.
local DirKeep = {}
function DirKeep.Key() return (UnitName and UnitName("player") or "?") .. "-" .. (GetRealmName and GetRealmName() or "") end
-- AetherLedger_LastWaypoint, when it's this destination's own
function DirKeep.WpFor(dest)
    local wp = AetherLedger_LastWaypoint
    if wp and dest and wp[1] == dest.map and math.abs((wp[2] or -1) - (dest.x or -2)) < 0.002
            and math.abs((wp[3] or -1) - (dest.y or -2)) < 0.002 then
        return wp
    end
end
function DirKeep.Save(dest)
    if type(AetherLedgerDB) ~= "table" then return end
    AetherLedgerDB.lastDir = AetherLedgerDB.lastDir or {}
    local wp = DirKeep.WpFor(dest)
    AetherLedgerDB.lastDir[DirKeep.Key()] = dest and { name = dest.name, sub = dest.sub, map = dest.map, x = dest.x, y = dest.y,
        qid = dest.qid, choice = dest.choice, wp = wp and { wp[1], wp[2], wp[3], wp[4], wp[5] } or nil } or nil
end
-- Trips you ended (user Dec 23 06:35: "end trip doesn't seem to work, it only
-- hides the trip": the tracker's Directions came right back, just as for a
-- hidden one). Ended: no Directions on the tracker; the Hub's Directions and
-- /ledger dir still bring the last trip back. Kept through a reload.
function DirKeep.SetEnded()
    DirKeep.Load()
    if lastDest then lastDest.ended = true end
    local all = type(AetherLedgerDB) == "table" and AetherLedgerDB.lastDir
    local d = all and all[DirKeep.Key()]
    if d then d.ended = true end
end
function DirKeep.Load()
    if lastDest then return lastDest end
    local all = type(AetherLedgerDB) == "table" and AetherLedgerDB.lastDir
    local d = all and all[DirKeep.Key()]
    if type(d) ~= "table" or not (d.map and d.x and d.y) then return nil end
    lastDest = { name = d.name, sub = d.sub, map = d.map, x = d.x, y = d.y, qid = d.qid, choice = d.choice, ended = d.ended }
    if d.wp and not AetherLedger_LastWaypoint then AetherLedger_LastWaypoint = d.wp end
    return lastDest
end
function AetherLedger_Travel.Start(dest)
    if not win then BuildWindow() end
    -- Directions TO the step's own waypoint (user Dec 16 07:43: clicked the
    -- "Exit to Loch Modan" star, and the marker vanished: the new plan's
    -- clean-up took the step waypoint, now the destination). It's this
    -- trip's destination now, so it stays, as if you'd placed it.
    if stepWp and dest and stepWp.map == dest.map and math.abs((stepWp.x or -1) - (dest.x or -2)) < 0.002
            and math.abs((stepWp.y or -1) - (dest.y or -2)) < 0.002 then
        stepWp.owner = nil
        stepWp = nil
    end
    local sameDest = trip and trip.dest and trip.dest.map == dest.map
        and math.abs((trip.dest.x or -1) - (dest.x or -2)) < 0.002 and math.abs((trip.dest.y or -1) - (dest.y or -2)) < 0.002
    local replan = trip ~= nil and trip.dest == dest      -- Ledger's own, not a click
    lastDest = dest
    dest.ended = nil
    DirKeep.Save(dest)
    dest.route = RouteOf(dest)
    local steps, why, target = Plan(dest)
    -- Dec 7: the Hearthstone route, when it makes sense (and when there's
    -- no other way at all). dest.choice keeps your pick through re-plans.
    local tgt = target or World(dest.map, dest.x, dest.y)
    local normalT, normalRisk, _
    if steps and tgt then normalT, _, normalRisk = AetherLedger_Travel.Trip(nil, { w = tgt, map = dest.map }, dest.name) end
    local hSteps, hearthT, cd, safer
    if tgt then hSteps, hearthT, cd, safer = HearthPlan(dest, tgt, normalT, normalRisk) end
    if not steps and not hSteps then
        -- Dec 4: a failed request left the OLD route on screen (the user, in
        -- Stormwind, saw a route that started in Ashenvale). Close it.
        AetherLedger_Travel.Stop()
        print(PREFIX .. "no directions: " .. why .. ". The waypoint is on your map.")
        return
    end
    -- The risky way, when it's shorter and goes past more mobs above your
    -- level than the safe one (Dec 24 08:53, tabs: Play it safe | Risk it).
    local rSteps, riskT
    if steps and tgt and normalT then
        rSteps = Risky(Plan, dest)
        riskT = rSteps and Risky(AetherLedger_Travel.Trip, nil, { w = tgt, map = dest.map }, dest.name)
        local more, less = Dangers(rSteps), Dangers(steps)
        if not (riskT and more and more.n > (less and less.n or 0)
                and Minutes(riskT) < Minutes(normalT)) then rSteps = nil end
    end
    local choice = dest.choice
    local risk = choice == "risk"                  -- your pick, kept for this trip
    if risk and rSteps then choice = "risk"
    elseif not hSteps or risk then choice = "walk"
    elseif not steps then choice = "hearth"
    elseif not choice then
        choice = (not safer and normalT and cd + hearthT + AetherLedger_Travel.HEARTH_SAVES > normalT) and "walk" or "hearth"
    end
    if not risk then dest.choice = (hSteps and steps) and choice or dest.choice end
    local alt
    if steps and (hSteps or rSteps) then
        alt = { walk = normalT, hearth = hSteps and hearthT, risk = rSteps and riskT, danger = {
            walk = Dangers(steps), hearth = Dangers(hSteps), risk = rSteps and Dangers(rSteps) } }
    end
    local here = PlayerWorld()
    -- the step waypoint stays until the new plan's is known (SyncStepWaypoint)
    trip = { dest = dest, steps = (choice == "hearth" and hSteps) or (choice == "risk" and rSteps) or steps, at = 1, target = tgt,
             inst = here and here.inst, started = GetTime(), choice = choice,
             alt = alt }
    if AetherLedger_SavedPos then AetherLedger_SavedPos(win, "travel") end
    if userHid and not (sameDest and replan) then
        userHid = false
    end
    if not userHid then win:Show(); win:Raise() end
    Wake()
    if AetherLedger_Tracker and AetherLedger_Tracker.Apply then AetherLedger_Tracker.Apply() end
    AetherLedger_Travel.Update()
end

-- Pick the other route (a tab in the window).
function AetherLedger_Travel.Choose(choice)
    if not trip or trip.doneAt or trip.choice == choice or not trip.alt then return end
    trip.dest.choice = choice
    AetherLedger_Travel.Start(trip.dest)
end

-- The zone borders on this trip, for the map's gates (AetherLedger_Gates):
-- a list of { from, to, out = {map, x, y}, into = {map, x, y} }. The same
-- table until the trip changes; nil with no trip (or you've arrived).
function AetherLedger_Travel.Gates()
    if not trip or trip.doneAt then return nil end
    if not trip.gates then
        trip.gates = {}
        for _, s in ipairs(trip.steps) do if s.gate then trip.gates[#trip.gates + 1] = s.gate end end
    end
    return trip.gates
end
function AetherLedger_Travel.StepWaypoint() return stepWp end

-- Where the trip goes (Ledger 1.27.2: re-aimed when a quest's next objective is elsewhere).
function AetherLedger_Travel.Current()
    return trip and not trip.doneAt and trip.dest or nil
end

-- The map you're headed to (the quest tracker shows its quests on the way).
function AetherLedger_Travel.DestMap()
    return trip and not trip.doneAt and trip.dest.map or nil
end

function AetherLedger_Travel.Stop()
    userHid = false
    ClearStepWaypoint()
    local had = trip ~= nil
    trip = nil
    GlowOff()
    if win then win:Hide() end
    if had and AetherLedger_Travel.OnEnd then pcall(AetherLedger_Travel.OnEnd) end
end

-- You closed the directions (Dec 4): the waypoint they put on your map goes
-- with them. A waypoint you placed yourself stays.
local function ClearLedgerWaypoints()
    if AetherLedger_ClearWaypoints then AetherLedger_ClearWaypoints(); return end
    local db = AetherLedgerDB          -- (AetherLedger.lua not loaded: tests)
    if db and db.waypoint and AetherCoords_API and AetherCoords_API.RemoveWaypoint then
        AetherCoords_API.RemoveWaypoint(db.waypoint)
        db.waypoint = nil
    end
end
-- The directions window again (user, Dec 8 16:34: "If closed, or when it
-- disappears, there needs to be a way to recall the directions window"):
-- open ones come back to the front; closed or finished ones are planned
-- again from where you are, with their waypoint. Tracker button, Hub
-- (Quests & Mobs), /ledger dir.
function AetherLedger_Travel.Reopen()
    if trip and win then
        userHid = false
        win:Show(); win:Raise(); Wake()
        return true
    end
    userHid = false
    if not DirKeep.Load() then
        print(PREFIX .. "no directions yet. Ask for some first (a quest's icon in the tracker, a stop's Go, a waypoint's star).")
        return false
    end
    -- the waypoint Ledger placed for these directions (not one from older ones)
    local wp = DirKeep.WpFor(lastDest)
    if wp and AetherLedger_PlaceWaypoint then AetherLedger_PlaceWaypoint(wp[1], wp[2], wp[3], wp[4], wp[5]) end
    AetherLedger_Travel.Start(lastDest)
    return true
end
-- (for the tracker's Directions: not once you've ended them)
AetherLedger_Travel.HasDirections = function() local d = DirKeep.Load(); return d ~= nil and not d.ended end
AetherLedger_Travel.IsOpen = function() return win ~= nil and win:IsShown() and true or false end

function AetherLedger_Travel.Close()
    ClearLedgerWaypoints()
    AetherLedger_Travel.Stop()
end
-- The window's X: hide the directions, keep the trip.
function AetherLedger_Travel.Hide()
    if not trip then AetherLedger_Travel.Close(); return end
    userHid = true
    if win then win:Hide() end
    if AetherLedger_Tracker and AetherLedger_Tracker.Apply then AetherLedger_Tracker.Apply() end
end
AetherLedger_Travel.IsHidden = function() return userHid end
-- End Trip: the directions and their waypoints end. The last directions
-- you asked for are still remembered (user Dec 18 06:38: "the directions
-- window should remember the last set of requested directions"): the Hub's
-- Directions and /ledger dir plan them again from where you are.
function AetherLedger_Travel.End()
    AetherLedger_Travel.Close()
    DirKeep.SetEnded()
    if AetherLedger_Tracker and AetherLedger_Tracker.Apply then AetherLedger_Tracker.Apply() end
end
-- You placed a waypoint yourself (AetherCoords, Pathfinder's NPC mark):
-- directions to somewhere else end (user Dec 18 06:38).
function AetherLedger_Travel.WaypointPlaced(wp)
    if not trip or trip.doneAt or not wp then return false end
    local d = trip.dest
    if d and wp.map == d.map and math.abs((wp.x or -1) - (d.x or -2)) < 0.002 and math.abs((wp.y or -1) - (d.y or -2)) < 0.002 then
        return false        -- the same place the directions lead to
    end
    print(PREFIX .. "new waypoint: the directions to " .. (d and d.name or "your last stop") .. " ended.")
    AetherLedger_Travel.End()
    return true
end

-- You took a waypoint off the map yourself (AetherCoords: right-click,
-- /way remove, /way clear; wp nil = all). User Dec 18 06:33-06:36: the
-- destination's star (the last one) ends the directions; the current
-- step's star (exit, flight master, dock) doesn't: they point on to the
-- next step's waypoint. A star of yours they don't lead to: nothing.
function AetherLedger_Travel.WaypointRemoved(wp)
    if not trip or trip.doneAt then return false end
    local d = trip.dest
    local function Near(w)
        return w and d and w.map == d.map and math.abs((w.x or -1) - (d.x or -2)) < 0.002
            and math.abs((w.y or -1) - (d.y or -2)) < 0.002
    end
    if wp == nil or Near(wp) then
        print(PREFIX .. "waypoint removed: directions stopped.")
        AetherLedger_Travel.Close()
        DirKeep.SetEnded()
        return true
    end
    if stepWp and wp == stepWp then
        stepWp = nil                    -- already off the map
        if trip.at < #trip.steps then
            trip.at = trip.at + 1
            trip.wpStep = nil
            Wake()
            print(PREFIX .. "waypoint removed: on to the next step.")
            AetherLedger_Travel.Update()
        end
        return true
    end
    return false
end

-- ==========================================
-- ARRIVAL FLASH
-- ==========================================
-- Big text in the upper middle of the screen (where zone names appear):
-- fades in, holds, fades out. No sound.
local flash
local FLASH_IN, FLASH_HOLD, FLASH_OUT = 0.25, 2, 1

local function Flash(title, subtitle)
    if not flash then
        flash = CreateFrame("Frame", "AetherLedgerFlash", UIParent)
        flash:SetSize(800, 90)
        flash:SetPoint("TOP", UIParent, "TOP", 0, -170)
        -- above the world map (user Dec 22 09:03: "You're there!" showed behind it)
        flash:SetFrameStrata("DIALOG")
        flash.title = flash:CreateFontString(nil, "OVERLAY", "AetherFontNormalHuge")
        flash.title:SetPoint("TOP", 0, 0)
        flash.title:SetTextColor(0.45, 1, 0.5)
        flash.title:SetShadowOffset(2, -2)
        flash.sub = flash:CreateFontString(nil, "OVERLAY", "AetherFontNormalLarge")
        flash.sub:SetPoint("TOP", flash.title, "BOTTOM", 0, -6)
        flash.sub:SetTextColor(1, 0.69, 0)
        flash.sub:SetShadowOffset(1, -1)
        flash:SetScript("OnUpdate", function(self)
            local t = GetTime() - self.started
            local alpha
            if t < FLASH_IN then alpha = t / FLASH_IN
            elseif t < FLASH_IN + FLASH_HOLD then alpha = 1
            else alpha = 1 - (t - FLASH_IN - FLASH_HOLD) / FLASH_OUT end
            if alpha <= 0 then self:Hide() else self:SetAlpha(alpha) end
        end)
    end
    flash.title:SetText(title)
    flash.sub:SetText(subtitle or "")
    flash.started = GetTime()
    flash:SetAlpha(0)
    flash:Show()
end

-- You've reached the quest giver: flash it in the middle of the screen, take
-- the waypoint off the map, and close the directions window.
function AetherLedger_Travel.Arrived(how)
    if not trip or trip.doneAt then return end
    if how == "route" then       -- on his road, but he may be anywhere along it
        Flash("You're on the road!", trip.dest.name .. " travels it: look along it")
    else
        Flash("You're there!", trip.dest.name)
    end
    -- there already when you asked (user Dec 22 09:03: Directions to a vendor
    -- 15 yards away, and nothing happened): the star stays a while, so you
    -- can see which one he is
    local db = AetherLedgerDB
    local wp = db and db.waypoint
    if wp and trip.started and GetTime() - trip.started < 1 and C_Timer and C_Timer.After then
        C_Timer.After(KEEP_STAR_SECONDS, function()
            if AetherLedgerDB and AetherLedgerDB.waypoint == wp and not AetherLedger_Travel.Current() then ClearLedgerWaypoints() end
        end)
    else
        ClearLedgerWaypoints()
    end
    AetherLedger_Travel.Stop()
end

-- Seconds the rest of the plan takes from here (nil when a boat, zeppelin
-- or skyship is still ahead: those times aren't in the steps).
local function TimeLeft(here)
    local speed, prev, t = GroundSpeed(), here, 0
    for i = trip.at, #trip.steps do
        local step = trip.steps[i]
        if step.kind == "ride" or step.kind == "hearth" or not (step.w and step.w.inst == prev.inst) then return nil end
        if step.kind == "fly" then
            t = t + (step.from and FlightTime(step.from, step.flight) or (TAXI_SECONDS + Dist(prev, step.w) * FLY_DETOUR / FLY_SPEED))
        else
            t = t + Dist(prev, step.w) * WALK_DETOUR / speed
        end
        prev = step.w
    end
    return t
end

-- Plan the same trip again from where you are now (quietly: same window).
local function StepsKey(t)
    local k = {}
    for i = t.at, #t.steps do k[#k + 1] = t.steps[i].kind .. ":" .. tostring(t.steps[i].text) end
    return table.concat(k, "|")
end
local function Replan(why)
    if not trip then return end
    local dest = trip.dest
    local before = why == "faster from here" and StepsKey(trip) or nil
    if AetherLedger_Travel.debug then AetherLedger_Travel.debug("replan: " .. why) end
    AetherLedger_Travel.Start(dest)
    -- the "faster" way came out the same as the plan you had: the two
    -- estimates disagree, so stop comparing them on this trip (no loop)
    if before and trip and StepsKey(trip) == before then trip.noFaster = true end
end
AetherLedger_Travel.Replan = Replan

function AetherLedger_Travel.Update()
    if not trip then return end
    if trip.doneAt then
        if GetTime() - trip.doneAt >= SHOW_ARRIVED + FADE_SECONDS then AetherLedger_Travel.Stop() end
        return
    end
    local here = PlayerWorld()
    if not here then Render("(position unknown here)"); return end
    local onTaxi = UnitOnTaxi and UnitOnTaxi("player")
    -- Dec 4: off the route? Plan again from here.
    --  * on another continent than the route expects (a portal, hearthstone,
    --    a boat it didn't call for): unless the step you're on is the ride
    --    that brings you here
    if not onTaxi and trip.inst and here.inst ~= trip.inst then
        local step = trip.steps[trip.at]
        local nextStep = trip.steps[trip.at + 1]
        local expected = (step and (step.kind == "ride" or step.kind == "hearth") and step.inst == here.inst)
            or (nextStep and nextStep.kind == "ride" and nextStep.inst == here.inst)
        if expected then trip.inst = here.inst else Replan("continent"); return end
    end
    --  * landed from a flight you didn't board at the planned flight master
    if onTaxi then
        trip.flying = true
    elseif trip.flying then
        trip.flying = nil
        if trip.offRoute then Replan("landed off the route"); return end
    end
    -- Already at the quest giver (whatever way you came)? For one on the
    -- move: anywhere along his route, and the last walk aims at its nearest point.
    local route = trip.dest.route
    if route then
        local near, d = Nearest(here, route)
        if d <= ROUTE_YARDS then AetherLedger_Travel.Arrived("route"); return end
        local last = trip.steps[#trip.steps]
        if near and last and last.kind == "walk" and near.inst == here.inst then last.w = near end
    elseif Dist(here, trip.target) <= ARRIVED_YARDS then
        AetherLedger_Travel.Arrived()
        return
    end
    -- Skip ahead past every step that's done.
    local zoneNow = Piece(ZoneOf(C_Map.GetBestMapForUnit and C_Map.GetBestMapForUnit("player")), here)
    local advanced = true
    while advanced and trip.at <= #trip.steps do
        advanced = false
        local step = trip.steps[trip.at]
        local nextStep = trip.steps[trip.at + 1]
        local done
        if step.kind == "ride" then
            -- across the sea you're done once on the other continent; on the
            -- same one (tram, Teldrassil, Feathermoon) once near where it docks
            if step.same then done = Dist(here, step.w) <= LANDED_YARDS
            else done = here.inst == step.inst end
        elseif step.kind == "fly" then
            done = not onTaxi and Dist(here, step.w) <= 150
        elseif step.kind == "hearth" then
            done = Dist(here, step.w) <= LANDED_YARDS
        else
            if nextStep and nextStep.kind == "fly" and onTaxi and Dist(here, step.w) > BOARD_YARDS
                and not trip.boarded then
                trip.offRoute = true     -- a flight, but not from the planned flight master
            end
            done = Dist(here, step.w) <= REACHED_YARDS
                or (step.exit and zoneNow and step.after[zoneNow])     -- crossed into the next zone (or one past it)
                or (nextStep and nextStep.kind == "fly" and onTaxi and not trip.offRoute)
                or (nextStep and nextStep.kind == "ride" and not nextStep.same and here.inst == nextStep.inst)
                or (nextStep and nextStep.kind == "ride" and nextStep.same and Dist(here, nextStep.w) <= LANDED_YARDS)
        end
        if done and step.kind ~= "fly" and nextStep and nextStep.kind == "fly" and onTaxi then trip.boarded = true end
        if done then
            trip.at = trip.at + 1
            advanced = true
            Wake()          -- a step is done: show the next one clearly
        end
    end
    -- Dec 7: off the route on the same continent? Plan again from here.
    if not onTaxi then
        local cur = trip.steps[trip.at]
        --  * wandered off: well past the closest you've been to this step's spot
        if cur and cur.kind == "walk" and cur.w and cur.w.inst == here.inst then
            local d = Dist(here, cur.w)
            if trip.watchAt ~= trip.at or trip.watchW ~= cur.w then
                trip.watchAt, trip.watchW, trip.closest = trip.at, cur.w, d
            elseif d < trip.closest then
                trip.closest = d
            elseif d > trip.closest + DRIFT_YARDS then
                Replan("wandered off"); return
            end
        end
        --  * a fresh plan from here clearly beats the rest of this one
        local now = GetTime()
        if cur and not trip.noFaster and now - (trip.checked or trip.started or now) >= RECHECK_SECONDS then
            trip.checked = now
            local left = TimeLeft(here)
            local to = { w = trip.target, map = trip.dest.map }
            local fresh
            if left and trip.dest.choice == "risk" then fresh = Risky(AetherLedger_Travel.Trip, nil, to, trip.dest.name)
            elseif left then fresh = AetherLedger_Travel.Trip(nil, to, trip.dest.name) end
            if fresh and fresh < left * FASTER_RATIO then Replan("faster from here"); return end
        end
    end
    local step = trip.steps[trip.at]
    local extra
    if step and step.kind == "walk" and step.w.inst == here.inst then
        extra = string.format("%.0f yards %s", Dist(here, step.w), Direction(here, step.w))
    elseif step and step.kind == "fly" then
        extra = onTaxi and "In flight..." or "Open the flight map: your stop glows gold."
    elseif step and step.kind == "ride" then
        extra = "Waiting for the ride..."
    elseif step and step.kind == "hearth" then
        local cd = HearthCooldown()
        if cd and cd > 0 then
            extra = string.format("Ready in %d min (cast 10 sec)\nWaiting for your Hearthstone...", Minutes(cd))
        else
            extra = "Your Hearthstone is ready (cast 10 sec)"
        end
    end
    Render(extra)
    SyncStepWaypoint()
end

local events = CreateFrame("Frame")
for _, event in ipairs({ "TAXIMAP_OPENED", "TAXIMAP_CLOSED", "PLAYER_TARGET_CHANGED",
    "GOSSIP_SHOW", "QUEST_GREETING", "QUEST_DETAIL", "QUEST_PROGRESS",
    -- Dec 7: learning where your inn is (Hearthstone routes)
    "HEARTHSTONE_BOUND", "PLAYER_ENTERING_WORLD", "ZONE_CHANGED", "ZONE_CHANGED_INDOORS",
    "ZONE_CHANGED_NEW_AREA",
    -- Dec 10: timing flights
    "PLAYER_CONTROL_LOST", "PLAYER_CONTROL_GAINED" }) do
    pcall(events.RegisterEvent, events, event)
end
if events.RegisterUnitEvent then pcall(events.RegisterUnitEvent, events, "UNIT_SPELLCAST_SUCCEEDED", "player") end
local hearthedAt = 0           -- you just used your Hearthstone: where you land is your inn

-- Is this unit the quest giver you're headed to?
local function IsDestination(unit)
    if not trip or trip.doneAt then return false end
    local ok, name = pcall(UnitName, unit)
    if not ok or not name or (issecretvalue and issecretvalue(name)) then return false end
    return name == trip.dest.name
end

events:SetScript("OnEvent", function(_, event, ...)
    if event == "PLAYER_CONTROL_LOST" then
        C_Timer.After(1, function() if UnitOnTaxi and UnitOnTaxi("player") then pcall(FlightStarted) end end)
    elseif event == "PLAYER_CONTROL_GAINED" then
        pcall(FlightEnded)
    elseif event == "HEARTHSTONE_BOUND" then
        RememberHere()                                    -- standing at the innkeeper
    elseif event == "UNIT_SPELLCAST_SUCCEEDED" then
        local _, _, spellID = ...
        if spellID == HEARTH_SPELL then hearthedAt = GetTime() end
    elseif event == "PLAYER_ENTERING_WORLD" or event:find("^ZONE_CHANGED") then
        C_Timer.After(2, function()
            if GetTime() - hearthedAt < 60 then
                hearthedAt = 0
                RememberHere()                            -- landed from your Hearthstone
            else
                pcall(LearnFromPlace)
            end
        end)
    elseif event == "PLAYER_TARGET_CHANGED" then
        if IsDestination("target") then AetherLedger_Travel.Arrived() end
    elseif event == "GOSSIP_SHOW" or event:find("^QUEST_") then
        if IsDestination("npc") or IsDestination("target") then AetherLedger_Travel.Arrived() end
    elseif event == "TAXIMAP_OPENED" then
        if trip then
            -- The flight map builds its buttons as it opens; look a moment later.
            C_Timer.After(0.2, function() pcall(MarkFlightNode) end)
        end
    else
        GlowOff()
    end
end)
