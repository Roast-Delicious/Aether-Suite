-- ==========================================
-- AetherLedger quest route planner (Nov 28)
-- Plans your next three quest HUBS (a town or camp where several quest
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
local QUEST_SECONDS = 180      -- doing a quest, besides walking to its objectives
local ELITE_TIMES = 1.6        -- elite / group quests take longer
local TURN_SECONDS = 20        -- handing in a finished quest
local SETTLE_SECONDS = 60      -- per stop: talking, selling, flying in
local OBJECTIVE_CAP = 1800     -- an objective further than this is a trip of its own
local STAY_LEVELS = 0.25       -- your hub is "nearly done" below this much XP...
local STAY_RATIO = 0.6         -- ...or when another is this much better (with travel)
local MIN_LEVELS = 0.1        -- a hub worth a stop gives at least this (turn-ins you carry count)
local CARRY_PULL = 0.5         -- a carried quest's turn-in counts this much of its XP
local STOPS = 3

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
local function GreenRange()
    for _, f in ipairs({ UnitQuestTrivialLevelRange, GetQuestGreenRange }) do
        local ok, n = pcall(f, "player")
        if ok and type(n) == "number" and n > 0 then return n end
    end
    return 5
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

-- Everything you could do, as items placed at a spot:
--   pick: a quest to pick up (at its giver)
--   work: an unfinished quest in your log (at where it's handed in)
--   turn: a finished quest in your log (at where it's handed in)
--   carry: a quest picked up at an earlier stop, handed in elsewhere
local function Gather(sim)
    local In = I()
    local DATA, F = In.DATA, In.F
    local raceID, classID, side = In.Me()
    local items, green = {}, GreenRange()
    for id, d in pairs(DATA) do
        if not d[F.KIND] and not sim.taken[id]
                and In.Available(id, d, sim.level, raceID, classID, side, sim.log, green, nil, sim.done) then
            local p = Plan(id)
            items[#items + 1] = { kind = "pick", id = id, level = d[F.LEVEL],
                at = Spot(d[F.MAP], d[F.X] / 100, d[F.Y] / 100), giver = d[F.GIVER],
                obj = ObjectiveSpot(id), turn = TurnSpot(id), elite = p and p[1] == 1 }
        end
    end
    for id, q in pairs(sim.log) do
        if not sim.done[id] then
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
                items[#items + 1] = { kind = q.done and "turn" or "work", id = id, level = q.level or sim.level,
                    at = at, obj = (not q.done) and ObjectiveSpot(id) or nil,
                    elite = (p and p[1] == 1) or (q.group ~= nil) }
            end
        end
    end
    for id, c in pairs(sim.carry) do
        items[#items + 1] = { kind = "carry", id = id, level = c.level, at = c.turn }
    end
    return items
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

-- How good a hub is from "from": XP (share of a level) per second, counting
-- travel there. Returns the rated hub or nil when it can't be reached.
local function Rate(h, from, sim, flights)
    local speed = Speed(sim.level)
    local travel, words = 0, nil
    local hereNow = from and Yards(from, h.spot) <= HERE_YARDS
    if not hereNow then
        if not AetherLedger_Travel or not AetherLedger_Travel.Trip then return nil end
        travel, words = AetherLedger_Travel.Trip(from, h.spot, nil, flights)
        if not travel then return nil end
    end
    local xp, pull, work = 0, 0, SETTLE_SECONDS
    local r = { hub = h, here = hereNow, travel = travel, words = words, quests = 0, ready = 0, elite = 0 }
    for _, it in ipairs(h.items) do
        local share = P.LevelShare(it.level, sim.level)
        if it.kind == "carry" then
            pull = pull + share * CARRY_PULL
            r.carried = (r.carried or 0) + share
            r.ready = r.ready + 1
            work = work + TURN_SECONDS
        elseif it.kind == "turn" then
            xp = xp + share
            r.ready = r.ready + 1
            work = work + TURN_SECONDS
        else
            xp = xp + share
            local trip = it.obj and math.min(2 * Yards(h.spot, it.obj) / speed, OBJECTIVE_CAP) or 0
            local t = (it.kind == "work" and QUEST_SECONDS * 0.6 or QUEST_SECONDS) + trip
            if it.elite then t = t * ELITE_TIMES; r.elite = r.elite + 1 end
            work = work + t
            if it.kind == "pick" then r.quests = r.quests + 1 end
        end
    end
    r.levels, r.work = xp, work
    r.score = (xp + pull) / (travel + work)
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

-- The route: up to three stops, { here, name, zone, quests, ready, elite,
-- levels, travel, words, spot, giver, key }.
function P.Route()
    local In = I()
    if not In then return nil end
    In.Ready()
    local level = UnitLevel("player")
    local frac = 0
    if UnitXP and UnitXPMax then
        local xp, max = UnitXP("player"), UnitXPMax("player")
        if type(xp) == "number" and type(max) == "number" and max > 0 then frac = xp / max end
    end
    local sim = { level = level, start = level, frac = frac, gained = 0, done = {}, taken = {}, carry = {},
                  log = In.LogQuests(), at = PlayerSpot() }
    local flights = Flights()
    local route = {}
    for n = 1, STOPS do
        local rated, here, best = {}, nil, nil
        for _, h in ipairs(Hubs(Gather(sim))) do
            local r = Rate(h, sim.at, sim, flights)
            if r then
                rated[#rated + 1] = r
                if r.here and (not here or r.levels > here.levels) then here = r end
                if r.levels + (r.carried or 0) >= MIN_LEVELS and (not best or r.score > best.score) then best = r end
            end
        end
        if P.debug then P.debug(n, rated, sim) end
        local pick = best
        if n == 1 and here and here.levels >= STAY_LEVELS and (not best or here.score >= best.score * STAY_RATIO) then
            pick = here
        end
        if not pick then break end
        local h = pick.hub
        pick.spot, pick.key, pick.map = h.spot, h.key, h.map
        pick.zone = In.MapName(h.map)
        pick.giver = h.giver
        local place = AetherLedger_Travel and AetherLedger_Travel.PlaceName
        pick.name = place and place(h.map, h.spot.x, h.spot.y, h.giver or pick.zone) or (h.giver or pick.zone)
        if n == 1 then route.hereHub = here end
        route[#route + 1] = pick
        Visit(sim, pick)
        -- follow-ups that open at the same hub are done in the same stop
        for _ = 1, 4 do
            local more
            for _, h2 in ipairs(Hubs(Gather(sim))) do
                if Yards(h2.spot, h.spot) <= HUB_YARDS then more = h2; break end
            end
            local r2 = more and Rate(more, more.spot, sim, flights)
            if not r2 or (r2.levels + (r2.carried or 0)) <= 0 then break end
            pick.quests, pick.ready, pick.elite = pick.quests + r2.quests, pick.ready + r2.ready, pick.elite + r2.elite
            pick.levels, pick.work = pick.levels + r2.levels, pick.work + r2.work - SETTLE_SECONDS
            for _, it in ipairs(more.items) do h.items[#h.items + 1] = it end
            Visit(sim, r2)
        end
    end
    -- you're not at your first stop: tell why ("Ratchet is nearly done")
    if route[1] and not route[1].here and route.hereHub then
        local h = route.hereHub.hub
        local place = AetherLedger_Travel and AetherLedger_Travel.PlaceName
        route.hereName = place and place(h.map, h.spot.x, h.spot.y, h.giver or In.MapName(h.map)) or In.MapName(h.map)
    end
    return route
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
    parts[#parts + 1] = Hex("light", P.LevelsText(stop.levels))
    return table.concat(parts, Hex("dim", "  ·  "))
end

function P.Tag(route, i)
    local stop = route[i]
    if stop.here then return "Now" end
    for j = 1, i - 1 do if not route[j].here then return "Then" end end
    return "Next"
end

function P.NewSteps(parent, compact, makeGo)
    local w = CreateFrame("Frame", nil, parent)
    w.rows = {}
    local D = compact and 14 or 16                  -- disc size
    local STEP = compact and 34 or 62               -- row height
    for i = 1, STOPS do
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
    function w:SetRoute(route)
        local y = 0
        local first = route and route[1]
        self.lead:SetShown(first ~= nil and not first.here)
        if first and not first.here then
            self.lead:SetText(Hex("dim", "From here:") .. "  " .. Hex("travel", "›  " .. (first.words or "Walk"))
                .. "  " .. Hex(compact and "travel" or "dim", P.MinutesText(first.travel or 0)))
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
                local ring = here and C.gold or C.blue
                row.ring:SetVertexColor(ring[1], ring[2], ring[3], 1)
                row.num:SetText((here and "|cffffb000" or "|cffffffff") .. i .. "|r")
                local name = Hex(here and "gold" or "white", stop.name)
                if compact then
                    row.title:SetText(name)
                else
                    row.title:SetText(Hex("dim", P.Tag(route, i) .. ":") .. "  " .. name .. "  "
                        .. Hex("dim", (stop.zone or "") .. (here and "  (you're here)" or "")))
                end
                row.sum:SetText(P.Summary(stop))
                local nextStop = route[i + 1]
                row.line:SetShown(nextStop ~= nil)
                row.travel:SetShown(nextStop ~= nil)
                if nextStop then
                    local t = Hex("travel", "›  " .. (nextStop.words or "Walk"))
                    row.travel:SetText(t .. (compact and "," or "") .. "  " .. Hex(compact and "travel" or "dim", P.MinutesText(nextStop.travel or 0)))
                end
                if row.go then row.go:SetShown(false) end
                y = y + (nextStop and STEP or (compact and 18 or 40))
            end
        end
        -- Go sits on the first stop away from you
        for i, row in ipairs(self.rows) do
            local stop = route and route[i]
            if row.go and stop and not stop.here then row.go:SetShown(true); row.go.stop = i; break end
        end
        self:SetHeight(math.max(y, 1))
        return y
    end
    return w
end
