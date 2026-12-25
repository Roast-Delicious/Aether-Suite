-- ==========================================
-- GATES ON THE MAP (user, Dec 24 07:40-08:09): where your trip enters and
-- leaves each zone, a stone gate on that zone's map (design N1, mock/
-- gates_final.py; art tools/gen_gate_art.py). Something looks out of
-- every one, and blinks (Dec 25 04:54: "I love the critter. Let's spread it
-- around"; levels are the world map's job). Capitals have a mist of their
-- own and something else in it (05:22: never an outline, only the blink says
-- it's alive). The gold star still
-- marks the step you're on: a gate at the same spot stands clear of it.
-- Off: AetherLedgerDB.gates = false (/ledger gates, Hub: Quests & Mobs).
-- ==========================================
local ART = "Interface\\AddOns\\AetherHub\\Media\\"
local SIZE = 36                      -- UI units, the same however far you zoom (24 before Dec 25)
local STAR = 27                      -- from a star's middle to the gate's
local COLS, ROWS, LOOP = 8, 16, 8.4  -- the sheets: 8 x 16 frames, 8.4 seconds
local EYES_AT, EYES_IN = 0.6, 0.8    -- they open this long after the map does, over this long
local GOLD = { 1, 0.69, 0 }
local CITY = { [1453] = "gate_stormwind", [1454] = "gate_orgrimmar", [1455] = "gate_ironforge",
               [1456] = "gate_thunder", [1457] = "gate_darnassus", [1458] = "gate_undercity" }
local G = {}
AetherLedger_Gates = G
local pins, driver = {}, nil

function G.On() return not (AetherLedgerDB and AetherLedgerDB.gates == false) end
local function Name(map)
    local info = map and C_Map.GetMapInfo(map)
    return info and info.name or "?"
end
-- The gates on a map: { map, x, y, from, to, into = true where you come in }.
function G.For(map)
    local list = {}
    local gates = G.On() and AetherLedger_Travel and AetherLedger_Travel.Gates and AetherLedger_Travel.Gates()
    for _, g in ipairs(gates or {}) do
        for _, key in ipairs({ "out", "into" }) do
            local e = g[key]
            if e and e.map == map then
                list[#list + 1] = { map = map, x = e.x, y = e.y, from = g.from, to = g.to, into = key == "into" }
            end
        end
    end
    return list
end

local function Tip(pin)
    local e = pin.entry
    if not e then return end
    GameTooltip:SetOwner(pin, "ANCHOR_RIGHT")
    GameTooltip:AddLine(e.into and ("You come in here from " .. Name(e.from)) or ("You leave here for " .. Name(e.to)), GOLD[1], GOLD[2], GOLD[3])
    GameTooltip:AddLine(string.format("%s  %.1f, %.1f", Name(e.map), e.x * 100, e.y * 100), 1, 1, 1)
    GameTooltip:Show()
end
local function MakePin(canvas)
    local pin = CreateFrame("Frame", nil, canvas)
    pin.isAetherPin = true
    pin:SetSize(SIZE, SIZE)
    pin.calm = pin:CreateTexture(nil, "ARTWORK")
    pin.calm:SetTexture(ART .. "gate")
    pin.calm:SetAllPoints()
    pin.eyes = pin:CreateTexture(nil, "OVERLAY")
    pin.eyes:SetAllPoints()
    -- hovering only: clicks go through to the map
    pin:EnableMouse(true)
    if pin.SetMouseClickEnabled then pin:SetMouseClickEnabled(false) end
    pin:SetScript("OnEnter", Tip)
    pin:SetScript("OnLeave", function() GameTooltip:Hide() end)
    return pin
end

local function Scale(sc)
    if sc.GetCanvasScale then
        local ok, s = pcall(sc.GetCanvasScale, sc)
        if ok and s and s > 0 then return s end
    end
    return 1
end
-- The gate's middle on the canvas, in screen-sized units: on its spot, or
-- above the star when there's one there (below it at the map's top edge),
-- and never cut off by the map's edge.
function G.Place(x, y, w, h, star)
    local px, py = x * w, y * h
    if star then py = (py - STAR - SIZE / 2 >= 0) and py - STAR or py + STAR end
    local r = SIZE / 2
    return math.max(r, math.min(w - r, px)), math.max(r, math.min(h - r, py))
end
local function Layout(sc, map, scale, star)
    local canvas = sc.Child
    local w, h = canvas:GetWidth() * scale, canvas:GetHeight() * scale
    local api = AetherCoords_API
    local level = math.max(canvas:GetFrameLevel() + 1, (api and api.MapLevel and api.MapLevel(canvas) or canvas:GetFrameLevel() + 2) - 1)
    local list = G.For(map)
    for i, e in ipairs(list) do
        local pin = pins[i]
        if not pin then pin = MakePin(canvas); pins[i] = pin end
        pin.entry = e
        local art = CITY[e.to]
        if pin.art ~= (art or "gate_eyes") then pin.art = art or "gate_eyes"; pin.eyes:SetTexture(ART .. pin.art) end
        pin.city = art ~= nil                                -- a city's is one picture: nothing to open
        local atStar = star and star.map == map and math.abs(star.x - e.x) < 0.01 and math.abs(star.y - e.y) < 0.01
        local px, py = G.Place(e.x, e.y, w, h, atStar)
        pin:SetScale(1 / scale)
        pin:SetFrameLevel(level)
        pin:ClearAllPoints()
        pin:SetPoint("CENTER", canvas, "TOPLEFT", px, -py)
        pin:Show()
    end
    for i = #list + 1, #pins do pins[i].entry = nil; pins[i]:Hide() end
    return #list
end

-- Only runs while the map is open (its frame lives on the map).
local seen, clock, shown, frame = {}, 0, 0, nil
function G.Tick(dt)
    local wm = WorldMapFrame
    local sc = wm and wm.ScrollContainer
    if not (sc and sc.Child) then return end
    clock = clock + (dt or 0)
    local T = AetherLedger_Travel
    local map, scale = wm:GetMapID(), Scale(sc)
    local gates, star = T.Gates(), T.StepWaypoint()
    local on = G.On()
    if seen.map ~= map or seen.scale ~= scale or seen.gates ~= gates or seen.star ~= star or seen.on ~= on then
        if seen.map ~= map then clock = 0 end                -- another map: they open again
        seen.map, seen.scale, seen.gates, seen.star, seen.on = map, scale, gates, star, on
        shown = Layout(sc, map, scale, star)
        frame = nil
    end
    if shown == 0 then return end
    local f = math.floor((clock % LOOP) / LOOP * COLS * ROWS)
    if f == frame then return end
    frame = f
    local cx, cy = f % COLS, math.floor(f / COLS)
    local open = math.max(0, math.min(1, (clock - EYES_AT) / EYES_IN))
    for i = 1, shown do
        local p = pins[i]
        p.calm:SetTexCoord(cx / COLS, (cx + 1) / COLS, cy / ROWS, (cy + 1) / ROWS)
        p.calm:SetShown(open < 1 and not p.city)
        p.eyes:SetTexCoord(cx / COLS, (cx + 1) / COLS, cy / ROWS, (cy + 1) / ROWS)
        p.eyes:SetAlpha(p.city and 1 or open)
    end
end
G.pins = pins       -- for tests

function G.Install()
    if driver then return true end
    local sc = WorldMapFrame and WorldMapFrame.ScrollContainer
    if not sc then return false end
    driver = CreateFrame("Frame", nil, sc)
    driver:SetScript("OnShow", function() seen.map = nil end)       -- the map just opened
    driver:SetScript("OnUpdate", function(_, dt) G.Tick(dt) end)
    return true
end
if not G.Install() then                    -- the map loads later on some clients
    local ev = CreateFrame("Frame")
    ev:RegisterEvent("ADDON_LOADED")
    ev:RegisterEvent("PLAYER_LOGIN")
    ev:SetScript("OnEvent", function(self) if G.Install() then self:UnregisterAllEvents() end end)
end
