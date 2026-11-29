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
      b = { 1426, 63.6, 29.3, "the Deeprun Tram in Ironforge's Tinker Town", "Ironforge" } },
    { kind = "skyship", side = "A",
      a = { "Zephras Isle", 65.8, 83.8, "the Alliance skydock in Valanaar", "Valanaar" },
      b = { 1416, 12.8, 51.2, "the skyship dock at Dalaran", "Dalaran" } },
}
local RIDE_YARDS = 300        -- what a ride "costs", compared with walking (waiting, docking)
local LANDED_YARDS = 150      -- off a ride on the same continent: this close to where it docks

local ARRIVED_YARDS = 20      -- close enough to the quest giver
local REACHED_YARDS = 35      -- close enough to a flight master or dock
local FLY_RATIO = 0.6         -- fly when walk-to-flight + walk-from-landing is under 60% of walking all the way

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

-- Where to land: the known flight master nearest the destination, but one in
-- the destination's own zone wins unless another is less than half as far.
-- Distances are straight lines, and a closer one across a zone border can
-- be behind mountains (user, Nov 25: Desolace, it picked Thunder Bluff).
local LANDING_SAME_ZONE = 0.5
local function Landing(flights, to, toMap)
    local ft, fromFt = Nearest(flights, to)
    if not (ft and toMap) or ft.map == toMap then return ft, fromFt end
    local same = {}
    for _, f in ipairs(flights) do if f.map == toMap then same[#same + 1] = f end end
    local zt, fromZt = Nearest(same, to)
    if zt and fromFt >= fromZt * LANDING_SAME_ZONE then return zt, fromZt end
    return ft, fromFt
end

-- How a trip over land from "from" to "to" goes: by flight when walking to a
-- known flight master and from the landing is clearly shorter than walking.
-- Returns the yards you walk, and the two flight masters if it flies.
local function LandLeg(from, to, flights, toMap)
    local direct = Dist(from, to)
    local fs, toFs = Nearest(flights, from)
    local ft, fromFt = Landing(flights, to, toMap)
    if fs and ft and fs ~= ft and toFs + fromFt < direct * FLY_RATIO then
        return toFs + fromFt, fs, toFs, ft
    end
    return direct
end

-- Steps to get from spot "from" to spot "to" on the same continent.
local function OverLand(steps, from, to, toLabel, flights, toMap)
    local _, fs, toFs, ft = LandLeg(from, to, flights, toMap)
    if fs then
        if toFs > REACHED_YARDS then
            steps[#steps + 1] = { kind = "walk", w = fs.w, text = string.format("Go to %s, the flight master in %s (%.0f, %.0f)",
                fs.name, MapName(fs.map), fs.x * 100, fs.y * 100) }
        end
        steps[#steps + 1] = { kind = "fly", w = ft.w, flight = ft, text = "Fly to " .. MapName(ft.map) .. " (" .. ft.name .. ")" }
    end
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
local function Plan(dest)
    local here = PlayerWorld()
    if not here then return nil, "couldn't tell where you are (try again outside)" end
    local target = World(dest.map, dest.x, dest.y)
    if not target then return nil, "couldn't place " .. dest.name .. " on the map" end
    local flights = KnownFlights()
    local steps = {}
    local label = string.format("Walk to %s in %s (%.0f, %.0f)", dest.name, MapName(dest.map), dest.x * 100, dest.y * 100)
    if dest.route then
        label = string.format("Walk to the road %s travels in %s (%.0f, %.0f): on the move, look along it",
            dest.name, MapName(dest.map), dest.x * 100, dest.y * 100)
    end
    local sameLand = here.inst == target.inst
    local bestCost = sameLand and LandLeg(here, target, flights, dest.map) or nil
    local best
    for _, r in ipairs(Rides()) do
        if r.fromW.inst == here.inst and r.toW.inst == target.inst then
            local cost = LandLeg(here, r.fromW, flights) + RIDE_YARDS + LandLeg(r.toW, target, flights, dest.map)
            -- on the same continent a ride must clearly win (FLY_RATIO), like a flight
            local beats = not bestCost or (sameLand and cost < bestCost * FLY_RATIO) or (not sameLand and cost < bestCost)
            if beats then best, bestCost = r, cost end
        end
    end
    if not best then
        if sameLand then
            OverLand(steps, here, target, label, flights, dest.map)
            return steps, nil, target
        end
        return nil, "no zeppelin, boat or skyship route known to " .. MapName(dest.map)
    end
    OverLand(steps, here, best.fromW, nil, flights)
    local last = steps[#steps]
    last.text = "Go to " .. best.from[4] .. " (" .. MapName(best.from[1]) .. string.format(" %.0f, %.0f)", best.from[2], best.from[3])
    local text = "Take the " .. best.t.kind .. " to " .. best.to[5]
    if best.t.via then text = text .. " (stay aboard past " .. best.t.via .. ")" end
    steps[#steps + 1] = { kind = "ride", inst = best.toW.inst, w = best.toW,
                          same = (best.fromW.inst == best.toW.inst), text = text }
    OverLand(steps, best.toW, target, label, flights, dest.map)
    return steps, nil, target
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
    b:SetNormalFontObject(small and "AetherFontHighlightSmall" or "AetherFontHighlight")
    b:SetHighlightFontObject(small and "AetherFontHighlightSmall" or "AetherFontHighlight")
    b:SetDisabledFontObject(small and "AetherFontDisableSmall" or "AetherFontDisable")
    b:SetText(" ")
    -- soft rounded corners (AetherHub, Release C)
    b.aetherButton = true
    if AetherHub_Round then AetherHub_Round(b, 5) end
    return b
end

-- A small square close button that hides its parent (set OnClick to change that).
local function AetherClose(parent)
    local b = AetherButton(parent, nil, true)
    b:SetSize(18, 18)
    b:SetText("x")
    b:SetPoint("TOPRIGHT", parent, "TOPRIGHT", -6, -6)
    b:SetScript("OnClick", function() parent:Hide() end)
    return b
end

-- Aether window trim: a double blue frame with a soft halo, gold corner
-- brackets, a title strip with a gold underline, and a small gold gem at the
-- top center. Plain colored textures only. titleHeight 0 = no title strip.
local function AetherDecorate(frame, titleHeight)
    if frame.aetherTrim then return end
    frame.aetherTrim = true
    -- The Aether window look: rounded corners, a blue edge with a fine inner
    -- line, a soft blue glow, a navy title strip with a gold underline, and
    -- gold chevrons at 12, 3, 6 and 9. Smooth images (Media\win_*), so it
    -- stays crisp at any UI scale.
    local MEDIA, WHITE = "Interface\\AddOns\\AetherLedger\\Media\\", "Interface\\Buttons\\WHITE8X8"
    local R, IN, GLOW = 8, 3, 6.7          -- corner radius, inner line inset, glow width
    local function Tex(layer, sub, file, c)
        local t = frame:CreateTexture(nil, layer, nil, sub)
        t:SetTexture(file)
        t:SetVertexColor(c[1], c[2], c[3], c[4] or 1)
        if t.SetSnapToPixelGrid then t:SetSnapToPixelGrid(false); t:SetTexelSnappingBias(0) end
        return t
    end
    -- corner images are drawn as the top-left corner; flip them for the others
    local FLIP = { TOPLEFT = { 0, 1, 0, 1 }, TOPRIGHT = { 1, 0, 0, 1 }, BOTTOMLEFT = { 0, 1, 1, 0 }, BOTTOMRIGHT = { 1, 0, 1, 0 } }
    local CORNERS = { "TOPLEFT", "TOPRIGHT", "BOTTOMLEFT", "BOTTOMRIGHT" }
    -- A rounded shape: a corner image at each corner, plus straight pieces.
    -- line = thickness for an outline (nil: a solid fill); inset = distance in.
    local function Shape(layer, sub, file, color, inset, line)
        local parts = {}
        local function Add(t) parts[#parts + 1] = t; return t end
        for _, c in ipairs(CORNERS) do
            local t = Add(Tex(layer, sub, MEDIA .. file, color))
            local f = FLIP[c]
            t:SetTexCoord(f[1], f[2], f[3], f[4])
            t:SetSize(R, R)
            t:SetPoint(c, frame, c, 0, 0)
        end
        if line then
            local t = Add(Tex(layer, sub, WHITE, color))       -- top
            t:SetPoint("TOPLEFT", frame, "TOPLEFT", R, -inset); t:SetPoint("TOPRIGHT", frame, "TOPRIGHT", -R, -inset); t:SetHeight(line)
            t = Add(Tex(layer, sub, WHITE, color))             -- bottom
            t:SetPoint("BOTTOMLEFT", frame, "BOTTOMLEFT", R, inset); t:SetPoint("BOTTOMRIGHT", frame, "BOTTOMRIGHT", -R, inset); t:SetHeight(line)
            t = Add(Tex(layer, sub, WHITE, color))             -- left
            t:SetPoint("TOPLEFT", frame, "TOPLEFT", inset, -R); t:SetPoint("BOTTOMLEFT", frame, "BOTTOMLEFT", inset, R); t:SetWidth(line)
            t = Add(Tex(layer, sub, WHITE, color))             -- right
            t:SetPoint("TOPRIGHT", frame, "TOPRIGHT", -inset, -R); t:SetPoint("BOTTOMRIGHT", frame, "BOTTOMRIGHT", -inset, R); t:SetWidth(line)
        else
            local t = Add(Tex(layer, sub, WHITE, color))       -- middle, full height
            t:SetPoint("TOPLEFT", frame, "TOPLEFT", R, 0); t:SetPoint("BOTTOMRIGHT", frame, "BOTTOMRIGHT", -R, 0)
            t = Add(Tex(layer, sub, WHITE, color))             -- left side, between the corners
            t:SetPoint("TOPLEFT", frame, "TOPLEFT", 0, -R); t:SetPoint("BOTTOMLEFT", frame, "BOTTOMLEFT", 0, R); t:SetWidth(R)
            t = Add(Tex(layer, sub, WHITE, color))             -- right side
            t:SetPoint("TOPRIGHT", frame, "TOPRIGHT", 0, -R); t:SetPoint("BOTTOMRIGHT", frame, "BOTTOMRIGHT", 0, R); t:SetWidth(R)
        end
        return parts
    end

    -- The window's own (square) backdrop becomes the rounded fill and edge, in
    -- the same colors; later color changes go to the rounded pieces.
    local bg, edge = { 0.05, 0.05, 0.05, 0.95 }, { 0.3, 0.7, 1, 1 }
    if frame.GetBackdrop and frame:GetBackdrop() then
        local r, g, b, a = frame:GetBackdropColor()
        if r then bg = { r, g, b, a or 1 } end
        r, g, b, a = frame:GetBackdropBorderColor()
        if r then edge = { r, g, b, a or 1 } end
        frame:SetBackdrop(nil)
    end
    local fill = Shape("BACKGROUND", -7, "win_round_fill", bg, 0, nil)
    local outline = Shape("BORDER", 3, "win_round_line", edge, 0, 1)
    Shape("BORDER", 1, "win_round_inner", { 0.3, 0.65, 1, 0.3 }, IN, 1)
    local function Paint(parts, r, g, b, a) for _, t in ipairs(parts) do t:SetVertexColor(r, g, b, a or 1) end end
    frame.SetBackdropColor = function(_, r, g, b, a) bg = { r, g, b, a or 1 }; Paint(fill, r, g, b, a) end
    frame.SetBackdropBorderColor = function(_, r, g, b, a) edge = { r, g, b, a or 1 }; Paint(outline, r, g, b, a) end
    frame.GetBackdropColor = function() return bg[1], bg[2], bg[3], bg[4] end
    frame.GetBackdropBorderColor = function() return edge[1], edge[2], edge[3], edge[4] end

    -- Soft blue glow just outside, brightest at the edge, following the corners.
    local BLUE = { 0.3, 0.65, 1, 0.42 }
    local function Glow(file, l, r, t, b)
        local g = Tex("BACKGROUND", -8, MEDIA .. file, BLUE)
        g:SetTexCoord(l, r, t, b)
        return g
    end
    local t = Glow("win_glow_v", 0, 1, 1, 0)          -- top
    t:SetPoint("BOTTOMLEFT", frame, "TOPLEFT", R, 0); t:SetPoint("BOTTOMRIGHT", frame, "TOPRIGHT", -R, 0); t:SetHeight(GLOW)
    t = Glow("win_glow_v", 0, 1, 0, 1)                -- bottom
    t:SetPoint("TOPLEFT", frame, "BOTTOMLEFT", R, 0); t:SetPoint("TOPRIGHT", frame, "BOTTOMRIGHT", -R, 0); t:SetHeight(GLOW)
    t = Glow("win_glow_h", 1, 0, 0, 1)                -- left
    t:SetPoint("TOPRIGHT", frame, "TOPLEFT", 0, -R); t:SetPoint("BOTTOMRIGHT", frame, "BOTTOMLEFT", 0, R); t:SetWidth(GLOW)
    t = Glow("win_glow_h", 0, 1, 0, 1)                -- right
    t:SetPoint("TOPLEFT", frame, "TOPRIGHT", 0, -R); t:SetPoint("BOTTOMLEFT", frame, "BOTTOMRIGHT", 0, R); t:SetWidth(GLOW)
    for _, c in ipairs(CORNERS) do
        local f = FLIP[c]
        t = Glow("win_rglow_c", f[1], f[2], f[3], f[4])
        t:SetSize(GLOW + R, GLOW + R)
        t:SetPoint(c, frame, c, c:find("LEFT") and -GLOW or GLOW, c:find("TOP") and GLOW or -GLOW)
    end

    -- Title strip (navy, rounded at the top) with a gold underline.
    if titleHeight and titleHeight > R then
        local NAVY = { 0.075, 0.157, 0.29, 1 }
        local S = IN + 1
        for _, c in ipairs({ "TOPLEFT", "TOPRIGHT" }) do
            local f = FLIP[c]
            t = Tex("BORDER", 0, MEDIA .. "win_round_strip", NAVY)
            t:SetTexCoord(f[1], f[2], f[3], f[4]); t:SetSize(R, R); t:SetPoint(c, frame, c, 0, 0)
        end
        t = Tex("BORDER", 0, WHITE, NAVY)                 -- top band between the rounded corners
        t:SetPoint("TOPLEFT", frame, "TOPLEFT", R, -S); t:SetPoint("TOPRIGHT", frame, "TOPRIGHT", -R, -S); t:SetHeight(R - S)
        t = Tex("BORDER", 0, WHITE, NAVY)                 -- the rest, full width
        t:SetPoint("TOPLEFT", frame, "TOPLEFT", S, -R); t:SetPoint("TOPRIGHT", frame, "TOPRIGHT", -S, -R); t:SetHeight(titleHeight - R)
        local line = Tex("BORDER", 2, WHITE, { 1, 0.69, 0, 0.7 })
        line:SetPoint("TOPLEFT", frame, "TOPLEFT", S, -titleHeight); line:SetPoint("TOPRIGHT", frame, "TOPRIGHT", -S, -titleHeight)
        line:SetHeight(1)
    end

    -- One gold chevron, centered on the top edge, 3 px out (the bottom and
    -- side ones were dropped Nov 27: fewer chevrons). frame.aetherChevrons.top
    -- lets a docked window hide it.
    frame.aetherChevrons = {}
    for _, c in ipairs({ { "top", "TOP", 0, 3, 0, 26 } }) do   -- top only (user Nov 27: fewer chevrons)
        local set = {}
        for _, g in ipairs({ { "dark", { 0.04, 0.05, 0.07, 1 }, 6 }, { "gold", { 1, 0.69, 0, 1 }, 7 } }) do
            -- the gold is the 3D bevel, baked per direction and lit from the
            -- top-right, so it's never rotated; the dark backing still turns
            local gold3d = g[1] == "gold"
            local ch = Tex("OVERLAY", g[3], MEDIA .. (gold3d and ("chev3d_" .. ({ top = "up", bottom = "down", left = "left", right = "right" })[c[1]]) or ("win_chev_" .. g[1])),
                gold3d and { 1, 1, 1, 1 } or g[2])
            ch:SetSize(c[6], c[6])
            ch:SetPoint("CENTER", frame, c[2], c[3], c[4])
            if not gold3d and c[5] ~= 0 and ch.SetRotation then ch:SetRotation(c[5]) end   -- positive turns counter-clockwise
            set[#set + 1] = ch
        end
        frame.aetherChevrons[c[1]] = set
    end
end

-- ==========================================
-- WINDOW
-- ==========================================

local win, trip
local tick = 0

-- Fades like AetherMeter (and uses its opacity settings when it's installed):
-- solid for 10 seconds after you click or drag it, or a step is done,
-- then back to the meter's in-combat or out-of-combat transparency.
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
    local alpha = InCombatLockdown() and (m.opacityInCombat or 0.8) or (m.opacityOutCombat or 0.3)
    win:SetAlpha(alpha)
end

local function Wake()
    awakeUntil = GetTime() + WAKE_SECONDS
    ApplyAlpha()
end

local function BuildWindow()
    win = CreateFrame("Frame", "AetherLedgerTravel", UIParent, "BackdropTemplate")
    win:SetSize(300, 100)
    win:SetPoint("RIGHT", UIParent, "RIGHT", -40, 120)
    win:SetFrameStrata("MEDIUM")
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
    close:SetScript("OnClick", function() AetherLedger_Travel.Stop() end)
    win:SetScript("OnUpdate", function(_, elapsed)
        tick = tick + elapsed
        if tick < 0.5 then return end
        tick = 0
        AetherLedger_Travel.Update()
        ApplyAlpha()
    end)
    win:Hide()
end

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
    -- (and if even that is too long, the game trims it with "...").
    local full = "To " .. trip.dest.name .. " (" .. MapName(trip.dest.map) .. (trip.dest.route and ", on the move)" or ")")
    local titleText = full
    if OneLineWidth(win.title, full) + PADX + 40 > MAX_W then titleText = "To " .. trip.dest.name end
    local want = OneLineWidth(win.title, titleText) + PADX + 40
    for _, step in ipairs(trip.steps) do
        want = math.max(want, OneLineWidth(win.extra, step.text) + PADX * 2 + MARK + 2)
    end
    if extra then want = math.max(want, OneLineWidth(win.extra, extra) + PADX * 2) end
    local width = math.floor(math.min(MAX_W, math.max(MIN_W, want)) + 0.5)
    win:SetWidth(width)
    win.title:SetText(titleText)

    local y = -34                    -- just below the title strip (26) and its underline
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
    win:SetHeight(math.floor(-y + 10 + 0.5))
end

-- ==========================================
-- FLIGHT MAP GLOW
-- ==========================================

local glow
local function GlowOn(button)
    if not glow then
        glow = CreateFrame("Frame", nil, UIParent)
        glow:SetFrameStrata("TOOLTIP")
        local t = glow:CreateTexture(nil, "OVERLAY")
        t:SetAllPoints()
        t:SetTexture("Interface\\Buttons\\UI-ActionButton-Border")
        t:SetBlendMode("ADD")
        t:SetVertexColor(0.2, 1, 0.4)
        local anim = glow:CreateAnimationGroup()
        anim:SetLooping("BOUNCE")
        local a = anim:CreateAnimation("Alpha")
        a:SetFromAlpha(1); a:SetToAlpha(0.25); a:SetDuration(0.6)
        glow.anim = anim
    end
    glow:ClearAllPoints()
    glow:SetPoint("CENTER", button, "CENTER")
    glow:SetSize(math.max(40, (button:GetWidth() or 20) * 2.6), math.max(40, (button:GetHeight() or 20) * 2.6))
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
    if name then print(PREFIX .. "fly to |cff33dd66" .. name .. "|r.") end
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

AetherLedger_Travel = {}

-- ==========================================
-- TRIP TIME (for the quest route planner)
-- ==========================================
-- How long a trip takes, roughly, and how it goes in a few words ("Boat to
-- Booty Bay, fly to Sentinel Hill"). Same choices as the directions (Plan):
-- one ride at most, flights you know. from/to: { map, x, y } (0-1);
-- from nil = where you are. Returns seconds, words; nil if no way is known.
local RUN_SPEED, MOUNT_SPEED, FLY_SPEED, RIDE_SECONDS = 7, 10.5, 25, 240
local function GroundSpeed()
    local level = UnitLevel and UnitLevel("player") or 1
    return level >= 40 and MOUNT_SPEED or RUN_SPEED
end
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

local function LandTime(from, to, flights, toMap, toName)
    local walk, fs, toFs, ft = LandLeg(from, to, flights, toMap)
    if fs then
        return toFs / GroundSpeed() + Dist(fs.w, ft.w) / FLY_SPEED + (walk - toFs) / GroundSpeed(),
            "fly to " .. Short(PlaceName(ft.map, ft.x, ft.y, toName or MapName(ft.map)))
    end
    return walk / GroundSpeed(), nil
end

function AetherLedger_Travel.Trip(from, to, toName, flights)
    local a = from and (from.w or World(from.map, from.x, from.y)) or PlayerWorld()
    local b = to and (to.w or World(to.map, to.x, to.y))
    if not (a and b) then return nil end
    flights = flights or KnownFlights()
    local sameLand = a.inst == b.inst
    local best, bestWords
    if sameLand then best, bestWords = LandTime(a, b, flights, to.map, toName) end
    for _, r in ipairs(Rides()) do
        if r.fromW.inst == a.inst and r.toW.inst == b.inst then
            local t1, w1 = LandTime(a, r.fromW, flights)
            local t2, w2 = LandTime(r.toW, b, flights, to.map, toName)
            local t = t1 + RIDE_SECONDS + t2
            if not best or (sameLand and t < best * FLY_RATIO) or (not sameLand and t < best) then
                best = t
                local words = { r.t.kind .. " to " .. r.to[5] }
                if w2 then words[#words + 1] = w2 end
                bestWords = table.concat(words, ", ")
            end
        end
    end
    if not best then return nil end
    bestWords = bestWords and (bestWords:gsub("^%l", string.upper)) or "Walk"
    return best, bestWords
end

-- A quest giver on the move (AetherLedger_Routes): his route on the map, as
-- world spots, so "there" is anywhere along it.
local ROUTE_YARDS = 40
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

function AetherLedger_Travel.Start(dest)
    if not win then BuildWindow() end
    dest.route = RouteOf(dest)
    local steps, why, target = Plan(dest)
    if not steps then
        print(PREFIX .. "no directions: " .. why .. ". The waypoint is on your map.")
        return
    end
    trip = { dest = dest, steps = steps, at = 1, target = target }
    if AetherLedger_SavedPos then AetherLedger_SavedPos(win, "travel") end
    win:Show()
    Wake()
    if AetherLedger_Tracker and AetherLedger_Tracker.Apply then AetherLedger_Tracker.Apply() end
    AetherLedger_Travel.Update()
end

-- The map you're headed to (the quest tracker shows its quests on the way).
function AetherLedger_Travel.DestMap()
    return trip and not trip.doneAt and trip.dest.map or nil
end

function AetherLedger_Travel.Stop()
    trip = nil
    GlowOff()
    if win then win:Hide() end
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
        flash:SetFrameStrata("HIGH")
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
    local db = AetherLedgerDB
    if db and db.waypoint and AetherCoords_API then
        AetherCoords_API.RemoveWaypoint(db.waypoint)
        db.waypoint = nil
    end
    AetherLedger_Travel.Stop()
end

function AetherLedger_Travel.Update()
    if not trip then return end
    if trip.doneAt then
        if GetTime() - trip.doneAt >= SHOW_ARRIVED + FADE_SECONDS then AetherLedger_Travel.Stop() end
        return
    end
    local here = PlayerWorld()
    if not here then Render("(position unknown here)"); return end
    local onTaxi = UnitOnTaxi and UnitOnTaxi("player")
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
        else
            done = Dist(here, step.w) <= REACHED_YARDS
                or (nextStep and nextStep.kind == "fly" and onTaxi)
                or (nextStep and nextStep.kind == "ride" and not nextStep.same and here.inst == nextStep.inst)
                or (nextStep and nextStep.kind == "ride" and nextStep.same and Dist(here, nextStep.w) <= LANDED_YARDS)
        end
        if done then
            trip.at = trip.at + 1
            advanced = true
            Wake()          -- a step is done: show the next one clearly
        end
    end
    local step = trip.steps[trip.at]
    local extra
    if step and step.kind == "walk" and step.w.inst == here.inst then
        extra = string.format("%.0f yards %s", Dist(here, step.w), Direction(here, step.w))
    elseif step and step.kind == "fly" then
        extra = onTaxi and "In flight..." or "Open the flight map: your stop glows green."
    elseif step and step.kind == "ride" then
        extra = "Waiting for the ride..."
    end
    Render(extra)
end

local events = CreateFrame("Frame")
for _, event in ipairs({ "TAXIMAP_OPENED", "TAXIMAP_CLOSED", "PLAYER_TARGET_CHANGED",
    "GOSSIP_SHOW", "QUEST_GREETING", "QUEST_DETAIL", "QUEST_PROGRESS" }) do
    pcall(events.RegisterEvent, events, event)
end

-- Is this unit the quest giver you're headed to?
local function IsDestination(unit)
    if not trip or trip.doneAt then return false end
    local ok, name = pcall(UnitName, unit)
    if not ok or not name or (issecretvalue and issecretvalue(name)) then return false end
    return name == trip.dest.name
end

events:SetScript("OnEvent", function(_, event)
    if event == "PLAYER_TARGET_CHANGED" then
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
