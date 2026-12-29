-- AetherCoords: always-on player coordinates, a cursor popup on the world map,
-- and your own waypoints (with notes) on the world map and minimap.
-- Clean look to match AetherBars: dark translucent panels, thin edges, outlined text.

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

local ADDON = ...
local defaults = {
    decimals = 1,     -- 0, 1 or 2 decimal places
    minimap  = true,  -- show the readout under the minimap
    popup    = true,  -- show the cursor popup on the world map
    badges   = true,  -- quest counts per zone on the continent map (Dec 4)
    flagWind = true,  -- their banners sway (Dec 28)
    zoneLevels = true, -- each zone's level color on the continent map (Dec 7)
    -- saved position of the minimap readout (nil = under the minimap)
}
local db
local FONT = STANDARD_TEXT_FONT or "Fonts\\FRIZQT__.TTF"

local function Print(msg) print("|cff66ccffAetherCoords:|r " .. msg) end

local function Format(x, y)
    if not x or not y then return "--, --" end
    local f = "%." .. db.decimals .. "f"
    return format(f .. ", " .. f, x * 100, y * 100)
end

-- Player position on a given map (or the map you're standing in). Returns nil in instances.
local function PlayerPos(mapID)
    if not C_Map or not C_Map.GetBestMapForUnit then return end
    mapID = mapID or C_Map.GetBestMapForUnit("player")
    if not mapID then return end
    local pos = C_Map.GetPlayerMapPosition(mapID, "player")
    if not pos then return end
    local x, y = pos:GetXY()
    if not x or (x == 0 and y == 0) then return end
    return x, y
end

-- A small clean panel: dark background, 1px edge, outlined text
local function MakePanel(parent, size)
    local f = CreateFrame("Frame", nil, parent)
    local edge = f:CreateTexture(nil, "BACKGROUND", nil, -8)
    edge:SetPoint("TOPLEFT", -1, 1)
    edge:SetPoint("BOTTOMRIGHT", 1, -1)
    edge:SetColorTexture(0, 0, 0, 0.8)
    local bg = f:CreateTexture(nil, "BACKGROUND", nil, -7)
    bg:SetAllPoints()
    bg:SetColorTexture(0.05, 0.05, 0.05, 0.6)
    f.edge, f.bg = edge, bg
    local text = f:CreateFontString(nil, "OVERLAY")
    if not AetherSetFont(text, "Bold", size, true) then text:SetFont(FONT, size, "OUTLINE") end
    text:SetPoint("CENTER")
    f.text = text
    f.SetValue = function(self, s)
        self.text:SetText(s)
        self:SetSize(self.text:GetStringWidth() + 12, size + 8)
    end
    return f
end

-- The readout under the minimap: a navy pill with rounded ends and a fine
-- gold edge (matches AetherSkins' minimap, look A Nov 30). Plain textures only.
local function PillLook(f)
    local MEDIA_P = "Interface\\AddOns\\AetherHub\\Media\\"
    f.edge:SetAlpha(0); f.bg:SetAlpha(0)
    local NAVY, EDGE = { 0.075, 0.157, 0.29 }, { 1, 0.69, 0 }   -- gold edge (minimap look A)
    local function T(file, sub, c, a)
        local t = f:CreateTexture(nil, "BACKGROUND", nil, sub)
        if file then t:SetTexture(MEDIA_P .. file) else t:SetColorTexture(1, 1, 1, 1) end
        t:SetVertexColor(c[1], c[2], c[3], a or 1)
        return t
    end
    local l, r, m = T("pill_cap", -6, NAVY, 0.94), T("pill_cap", -6, NAVY, 0.94), T(nil, -6, NAVY, 0.94)
    local ll, rl = T("pill_capline", -5, EDGE), T("pill_capline", -5, EDGE)
    local top, bot = T(nil, -5, EDGE), T(nil, -5, EDGE)
    r:SetTexCoord(1, 0, 0, 1); rl:SetTexCoord(1, 0, 0, 1)
    local function Place()
        local h = f:GetHeight(); if not h or h <= 0 then return end
        l:ClearAllPoints(); l:SetPoint("TOPLEFT"); l:SetPoint("BOTTOMLEFT"); l:SetWidth(h / 2)
        r:ClearAllPoints(); r:SetPoint("TOPRIGHT"); r:SetPoint("BOTTOMRIGHT"); r:SetWidth(h / 2)
        ll:SetAllPoints(l); rl:SetAllPoints(r)
        m:ClearAllPoints(); m:SetPoint("TOPLEFT", l, "TOPRIGHT"); m:SetPoint("BOTTOMRIGHT", r, "BOTTOMLEFT")
        top:ClearAllPoints(); top:SetPoint("TOPLEFT", m); top:SetPoint("TOPRIGHT", m); top:SetHeight(1)
        bot:ClearAllPoints(); bot:SetPoint("BOTTOMLEFT", m); bot:SetPoint("BOTTOMRIGHT", m); bot:SetHeight(1)
    end
    f:HookScript("OnSizeChanged", Place)
    Place()
    local set = f.SetValue   -- a little more room at the ends for the round caps
    f.SetValue = function(self, s) set(self, s); self:SetWidth(self.text:GetStringWidth() + 12 + self:GetHeight() / 2) end
end

------------------------------------------------------------
-- 1) Always-on readout under the minimap
------------------------------------------------------------
local mini

local function PlaceMini()
    mini:ClearAllPoints()
    if db.point then
        mini:SetPoint("CENTER", UIParent, "BOTTOMLEFT", db.point[1], db.point[2])
    elseif Minimap then
        -- AetherSkins' ring has a gold chevron hanging below the minimap: sit
        -- just under it, about 2 units clear (its dark backing reaches
        -- AetherSkins_CHEV_REACH map radii below the minimap's edge: 0.261 since the
        -- chevrons moved off the ring, Dec 1)
        local gap = 6
        if _G.AetherSkins_RingActive then gap = (Minimap:GetWidth() or 140) / 2 * (_G.AetherSkins_CHEV_REACH or 0.261) + 2 end
        mini:SetPoint("TOP", Minimap, "BOTTOM", 0, -gap)
    else
        mini:SetPoint("TOP", UIParent, "TOP", 0, -10)
    end
    -- AetherSkins stacks the zone/clock pill under the readout: keep it in step
    if AetherSkins_PlaceZonePill then pcall(AetherSkins_PlaceZonePill) end
end

-- AetherSkins calls this once its ring is up (it loads after AetherCoords)
function AetherCoords_RefreshMini()
    if mini then PlaceMini() end
end
-- for AetherSkins: the readout, if it's showing in its usual spot under the
-- minimap (nil when it's turned off or moved somewhere else)
function AetherCoords_MiniUnderMap()
    if mini and mini:IsShown() and db and not db.point then return mini end
end

local function CreateMini()
    mini = MakePanel(UIParent, 12)
    PillLook(mini)
    mini:SetFrameStrata("MEDIUM")
    mini:SetClampedToScreen(true)
    mini:SetMovable(true)
    mini:RegisterForDrag("LeftButton")
    mini:SetScript("OnDragStart", function(self)
        if IsShiftKeyDown() then self:StartMoving() end
    end)
    mini:SetScript("OnDragStop", function(self)
        self:StopMovingOrSizing()
        local x, y = self:GetCenter()
        db.point = { x, y }
        PlaceMini()
    end)
    mini:EnableMouse(true)
    mini:SetScript("OnEnter", function(self)
        GameTooltip:SetOwner(self, "ANCHOR_BOTTOM")
        GameTooltip:AddLine("Your coordinates")
        GameTooltip:AddLine("Shift-drag to move. /mc for options.", 0.7, 0.7, 0.7)
        GameTooltip:Show()
    end)
    mini:SetScript("OnLeave", function() GameTooltip:Hide() end)
    PlaceMini()

    local t = 0
    mini:SetScript("OnUpdate", function(self, dt)
        t = t + dt
        if t < 0.1 then return end
        t = 0
        self:SetValue(Format(PlayerPos()))
    end)
    mini:SetValue(Format(PlayerPos()))
    mini:SetShown(db.minimap)
end

------------------------------------------------------------
-- 2) World map: cursor popup + your position in the top-right corner
------------------------------------------------------------
local popup, mapLine
local LayoutWorldPins, AskForNote   -- waypoints, below

-- Cursor position on the map canvas as 0..1, or nil when off the map
local function CursorOnMap()
    local wm = WorldMapFrame
    local sc = wm and wm.ScrollContainer
    if not sc or not sc:IsMouseOver() then return end
    local x, y
    if sc.GetNormalizedCursorPosition then
        x, y = sc:GetNormalizedCursorPosition()
    elseif sc.Child then
        local cx, cy = GetCursorPosition()
        local s = sc.Child:GetEffectiveScale()
        cx, cy = cx / s, cy / s
        x = (cx - sc.Child:GetLeft()) / sc.Child:GetWidth()
        y = (sc.Child:GetTop() - cy) / sc.Child:GetHeight()
    end
    if x and y and x >= 0 and x <= 1 and y >= 0 and y <= 1 then return x, y end
end

local function SetupWorldMap()
    local wm = WorldMapFrame
    if not wm or popup then return end
    local anchor = wm.ScrollContainer or wm

    popup = MakePanel(wm, 13)
    popup:SetFrameStrata("TOOLTIP")
    popup:Hide()

    mapLine = MakePanel(anchor, 12)
    mapLine:SetFrameLevel(anchor:GetFrameLevel() + 20)
    mapLine:SetPoint("TOPRIGHT", anchor, "TOPRIGHT", -8, -8)

    local t, onMap = 0, nil
    local updater = CreateFrame("Frame", nil, wm)
    updater:SetScript("OnUpdate", function(_, dt)
        -- Popup follows the cursor every frame for smoothness
        local x, y = CursorOnMap()
        if db.popup and x then
            popup:SetValue(Format(x, y))
            local cx, cy = GetCursorPosition()
            local s = popup:GetEffectiveScale()
            popup:ClearAllPoints()
            popup:SetPoint("BOTTOMLEFT", UIParent, "BOTTOMLEFT", cx / s + 16, cy / s + 12)
            popup:Show()
        else
            popup:Hide()
        end
        -- Your position on whichever map is being viewed: 5 times a second, and at
        -- once on another map (its marks came up to 0.2 s late; clip, Dec 28 19:42)
        t = t + dt
        local mapID = wm.GetMapID and wm:GetMapID()
        if t < 0.2 and mapID == onMap then return end
        t, onMap = 0, mapID
        local px, py = PlayerPos(mapID)
        mapLine:SetValue("You: " .. Format(px, py))
        LayoutWorldPins()
    end)

    -- Double-click a spot on the map to add a waypoint there. (Both clicks must
    -- land on the same spot of the same map: on a continent the first click
    -- opens the zone instead.)
    if wm.ScrollContainer then
        local lastClick
        wm.ScrollContainer:HookScript("OnMouseUp", function(_, button)
            if button ~= "LeftButton" then return end
            local x, y = CursorOnMap()
            local mapID = wm:GetMapID()
            if not x or not mapID then lastClick = nil; return end
            local now = GetTime()
            if lastClick and now - lastClick.t <= 0.4 and lastClick.map == mapID
                and math.abs(x - lastClick.x) < 0.01 and math.abs(y - lastClick.y) < 0.01 then
                lastClick = nil
                AskForNote(mapID, x, y)
            else
                lastClick = { t = now, map = mapID, x = x, y = y }
            end
        end)
    end
end


------------------------------------------------------------
-- 3) Waypoints: your own notes on the world map and minimap
------------------------------------------------------------
-- Add one with /way 26 42 note, or double-click the world map. Hover a pin for
-- its note and distance; right-click it to remove it.

-- The Aether waypoint star (our own art, white, tinted in game): a navy
-- disc, a thin gold ring and a gold star, like the unit frame crests.
local WP_MEDIA = "Interface\\AddOns\\AetherHub\\Media\\"
local WP_GOLD = { 1, 0.69, 0 }                -- Aether gold
local WP_NAVY = { 0.075, 0.157, 0.29, 0.92 }  -- the title strips' navy
local WORLD_PIN_SIZE, MINI_PIN_SIZE = 18, 14
local GLOW_TEXTURE = WP_MEDIA .. "wp_glow"   -- round soft glow (tools/gen_wp_glow.py)
local waypointsDirty = true

local function Waypoints()
    db.waypoints = db.waypoints or {}
    return db.waypoints
end

local function ZoneName(mapID)
    local info = mapID and C_Map.GetMapInfo and C_Map.GetMapInfo(mapID)
    return info and info.name or "?"
end

-- World position (yards) of a spot on a map: instance, x, y.
local function WorldOf(mapID, x, y)
    if not (C_Map.GetWorldPosFromMapPos and CreateVector2D) then return end
    local ok, instance, pos = pcall(C_Map.GetWorldPosFromMapPos, mapID, CreateVector2D(x, y))
    if ok and instance and pos then return instance, pos.x, pos.y end
end

-- A waypoint never moves, so its world position is worked out once and kept
-- (weak keys: forgotten with the waypoint). Saves two new tables per waypoint
-- per frame in the minimap pin loop.
local wpWorld = setmetatable({}, { __mode = "k" })
local function WaypointWorld(wp)
    local c = wpWorld[wp]
    if c and c.map == wp.map and c.x == wp.x and c.y == wp.y then return c.inst, c.wx, c.wy end
    local inst, wx, wy = WorldOf(wp.map, wp.x, wp.y)
    if inst then wpWorld[wp] = { map = wp.map, x = wp.x, y = wp.y, inst = inst, wx = wx, wy = wy } end
    return inst, wx, wy
end

-- Where a waypoint falls on another map (0 to 1), or nil if it isn't on it.
local function OnMap(wp, mapID)
    if wp.map == mapID then return wp.x, wp.y end
    if not C_Map.GetMapPosFromWorldPos then return end
    local instance, wx, wy = WorldOf(wp.map, wp.x, wp.y)
    if not instance then return end
    local ok, _, pos = pcall(C_Map.GetMapPosFromWorldPos, instance, CreateVector2D(wx, wy), mapID)
    if not ok or not pos then return end
    local x, y = pos:GetXY()
    if x and y and x >= 0 and x <= 1 and y >= 0 and y <= 1 then return x, y end
end

local function PlayerWorld()
    local mapID = C_Map.GetBestMapForUnit and C_Map.GetBestMapForUnit("player")
    local x, y = PlayerPos(mapID)
    if x then return WorldOf(mapID, x, y) end
end

local function YardsTo(wp)
    local inst, px, py = PlayerWorld()
    local winst, wx, wy = WorldOf(wp.map, wp.x, wp.y)
    if inst and winst == inst then return math.sqrt((wx - px) ^ 2 + (wy - py) ^ 2) end
end

local function Describe(wp)
    local note = (wp.note and wp.note ~= "") and (wp.note .. " ") or ""
    return note .. "(" .. ZoneName(wp.map) .. " " .. Format(wp.x, wp.y) .. ")"
end

local function AddWaypoint(mapID, x, y, note, npc)
    local wp = { map = mapID, x = x, y = y, note = strtrim(note or ""), npc = npc }
    table.insert(Waypoints(), wp)
    waypointsDirty = true
    Print("Waypoint added: " .. Describe(wp))
    return wp
end

local function RemoveWaypoint(wp, quiet)
    for i, w in ipairs(Waypoints()) do
        if w == wp then
            table.remove(Waypoints(), i)
            waypointsDirty = true
            GameTooltip:Hide()
            if not quiet then Print("Waypoint removed: " .. Describe(wp)) end
            return
        end
    end
end

-- You took a waypoint off yourself (right-click, /way remove, /way clear):
-- if AetherLedger's directions lead there, they end too (user Dec 18 06:33:
-- "Termination of any waypoint should terminate directions"). nil = all of
-- them. Not when you arrive (that's AetherLedger's own arrival) or when an
-- addon moves its own.
local function UserRemoved(wp)
    if AetherLedger_Travel and AetherLedger_Travel.WaypointRemoved then
        pcall(AetherLedger_Travel.WaypointRemoved, wp)
    end
end
AetherCoords_UserRemoved = UserRemoved      -- for tests
-- You placed a waypoint yourself (the map's note box, /way): directions
-- somewhere else end (user Dec 18 06:38: "If there's a quest waypoint but a
-- manually placed waypoint is placed, the latter should end the directions
-- of the former"). "Add + Directions" then starts new ones.
local function UserPlaced(wp)
    if wp and AetherLedger_Travel and AetherLedger_Travel.WaypointPlaced then
        pcall(AetherLedger_Travel.WaypointPlaced, wp)
    end
end

-- Markers (waypoints and route hubs) are faded so town and NPC icons show
-- through them, and go solid when you point at one, with its tooltip (user,
-- Dec 1 04:41, mockup mock/route_markers_fade.py; this replaces the Dec 1
-- 02:49 see-through-on-hover). Only the middle of a marker takes the mouse,
-- so the icons around it can still be pointed at.
local HOVER_ALPHA = 1
local FADED = 0.5          -- route marker 1 on the world map
local FADED_LOW = 0.4      -- route markers 2-3, and the minimap
-- Waypoint stars are near full strength (user Dec 16 06:31 screenshot:
-- "waypoints should be brighter as well. you can barely see the one by
-- the gate"; at 0.5 the gold all but vanished on a gold map). On the
-- minimap's rim (further away) a little fainter.
local WP_ALPHA, WP_ALPHA_EDGE = 0.95, 0.7
local function HitMiddle(pin, size)
    if pin.SetHitRectInsets then local i = size * 0.22; pin:SetHitRectInsets(i, i, i, i) end
end

local function PinTooltip(pin)
    local wp = pin.wp
    if not wp then return end
    GameTooltip:SetOwner(pin, pin.tooltipAnchor or "ANCHOR_RIGHT")
    GameTooltip:AddLine((wp.note and wp.note ~= "") and wp.note or "Waypoint", 1, 0.69, 0)
    GameTooltip:AddLine(ZoneName(wp.map) .. "  " .. Format(wp.x, wp.y), 1, 1, 1)
    local yards = YardsTo(wp)
    if yards then GameTooltip:AddLine(format("%d yards away", yards), 0.7, 0.7, 0.7) end
    if AetherLedger_Travel and AetherLedger_Travel.Start then
        GameTooltip:AddLine("Click: directions here", 0.47, 0.86, 0.47)
    end
    GameTooltip:AddLine("Right-click to remove", 0.5, 0.5, 0.5)
    GameTooltip:Show()
end

-- Left-click a star: AetherLedger's directions there (user Dec 16 06:28).
local function WaypointDirections(wp)
    if not (wp and AetherLedger_Travel and AetherLedger_Travel.Start) then return end
    GameTooltip:Hide()
    AetherLedger_Travel.Start({ name = (wp.note and wp.note ~= "") and wp.note or "your waypoint",
        map = wp.map, x = wp.x, y = wp.y })
end

-- The Aether star (gold star in a gold ring on navy), with a soft gold glow that slowly pulses, so it
-- stands out on any part of the map.
local function MakeWaypointPin(parent, size)
    local pin = CreateFrame("Button", nil, parent)
    pin.isAetherPin = true
    pin:SetSize(size, size)

    local glow = pin:CreateTexture(nil, "BACKGROUND")
    glow:SetTexture(GLOW_TEXTURE)
    glow:SetBlendMode("ADD")
    glow:SetVertexColor(1, 0.69, 0)   -- Aether gold
    glow:SetPoint("CENTER")
    glow:SetSize(size * 2.4, size * 2.4)   -- brightest at the disc's edge, fading out round

    -- Disc, ring and star: three white images tinted navy and Aether gold.
    for _, part in ipairs({ { "wp_disc", "BORDER", WP_NAVY }, { "wp_ring", "ARTWORK", WP_GOLD },
                            { "wp_star", "OVERLAY", WP_GOLD } }) do
        local t = pin:CreateTexture(nil, part[2])
        t:SetAllPoints()
        t:SetTexture(WP_MEDIA .. part[1])
        local c = part[3]
        t:SetVertexColor(c[1], c[2], c[3], c[4] or 1)
    end

    if glow.CreateAnimationGroup then
        local pulse = glow:CreateAnimationGroup()
        pulse:SetLooping("BOUNCE")
        local fade = pulse:CreateAnimation("Alpha")
        fade:SetFromAlpha(1)
        fade:SetToAlpha(0.35)
        fade:SetDuration(0.9)
        if fade.SetSmoothing then fade:SetSmoothing("IN_OUT") end
        pulse:Play()
    end
    pin:RegisterForClicks("LeftButtonUp", "RightButtonUp")
    pin:SetScript("OnClick", function(self, button)
        if button == "RightButton" then
            local wp = self.wp
            RemoveWaypoint(wp); UserRemoved(wp)
        else WaypointDirections(self.wp) end
    end)
    pin:SetScript("OnEnter", function(self) self.hover = true; self:SetAlpha(HOVER_ALPHA); PinTooltip(self) end)
    pin:SetScript("OnLeave", function(self) self.hover = nil; self:SetAlpha(self.baseAlpha or WP_ALPHA); GameTooltip:Hide() end)
    HitMiddle(pin, size)
    pin.baseAlpha = WP_ALPHA
    pin:SetAlpha(WP_ALPHA)
    return pin
end

-- Route markers (user, Nov 30 17:18, mockup ledger_markers.py option A):
-- AetherLedger's next three quest hubs, numbered 1-3 on the world map; hub 1
-- also on the minimap (on its rim when it's further away). A navy disc with a
-- gold rim and a gold number; hub 1 is bigger with a soft steady glow, 2 and 3
-- a little smaller and dimmer. Not saved: Ledger sets them with each plan.
-- Left-click: directions (Ledger's Go); hover: which hub.
local route = {}           -- { { map, x, y, n, name, zone, go, npc }, ... }
-- Right-click a marker to remove it, like a waypoint (user, Nov 30 20:15:
-- "can't click off numbered waypoint"). It stays off for that hub until you
-- log out or reload, even when Ledger plans again; the others keep their numbers.
local dismissed, lastRouteList = {}, nil
local function RouteKey(e) return format("%d:%.3f:%.3f", e.map or 0, e.x or 0, e.y or 0) end
local function MakeRoutePin(parent, size)
    local pin = CreateFrame("Button", nil, parent)
    pin.isAetherPin = true
    pin:SetSize(size, size)
    pin.glow = pin:CreateTexture(nil, "BACKGROUND")
    pin.glow:SetTexture(GLOW_TEXTURE); pin.glow:SetBlendMode("ADD")
    pin.glow:SetVertexColor(1, 0.69, 0, 0.7); pin.glow:SetPoint("CENTER")
    for _, part in ipairs({ { "wp_disc", "BORDER", WP_NAVY }, { "wp_ring", "ARTWORK", WP_GOLD } }) do
        local t = pin:CreateTexture(nil, part[2]); t:SetAllPoints(); t:SetTexture(WP_MEDIA .. part[1])
        local c = part[3]; t:SetVertexColor(c[1], c[2], c[3], 1)
    end
    pin.num = pin:CreateFontString(nil, "OVERLAY", "GameFontNormal")   -- a font first, then Fira Bold in Set
    pin.num:SetPoint("CENTER", 0, 0)
    pin.num:SetTextColor(1, 0.69, 0)
    function pin:Set(entry, px)
        self.entry = entry
        self:SetSize(px, px)
        self.glow:SetSize(px * 2.4, px * 2.4); self.glow:SetShown(entry.n == 1)
        AetherSetFont(self.num, "Bold", math.max(8, math.floor(px * 0.62 + 0.5)))
        self.num:SetText(entry.n)
        self.baseAlpha = (self.mini or entry.n ~= 1) and FADED_LOW or FADED
        HitMiddle(self, px)
        self:SetAlpha(self.hover and HOVER_ALPHA or self.baseAlpha)
    end
    pin:RegisterForClicks("LeftButtonUp", "RightButtonUp")
    pin:SetScript("OnClick", function(self, button)
        local e = self.entry; if not e then return end
        if button == "RightButton" then
            dismissed[RouteKey(e)] = true
            GameTooltip:Hide()
            AetherCoords_API.SetRoute(lastRouteList)
        elseif e.go then e.go() end
    end)
    pin:SetScript("OnEnter", function(self)
        self.hover = true; self:SetAlpha(HOVER_ALPHA)      -- solid while you point at it (user, Dec 1 04:41)
        local e = self.entry; if not e then return end
        GameTooltip:SetOwner(self, self.tooltipAnchor or "ANCHOR_RIGHT")
        GameTooltip:AddLine((e.n == 1 and "Next quest hub: " or ("Quest hub " .. e.n .. ": ")) .. (e.name or "?"), 1, 0.69, 0)
        GameTooltip:AddLine(ZoneName(e.map) .. "  " .. Format(e.x, e.y), 1, 1, 1)
        local yards = YardsTo(e)
        if yards then GameTooltip:AddLine(format("%d yards away", yards), 0.7, 0.7, 0.7) end
        if e.summary then GameTooltip:AddLine(e.summary, 1, 1, 1) end      -- quests, turn-ins, levels
        if e.after then GameTooltip:AddLine(e.after, 0.55, 0.67, 0.82) end   -- the next leg
        if e.go then GameTooltip:AddLine("Click for directions", 0.5, 0.5, 0.5) end
        GameTooltip:AddLine("Right-click to remove", 0.5, 0.5, 0.5)
        GameTooltip:Show()
    end)
    pin:SetScript("OnLeave", function(self)
        GameTooltip:Hide()
        self.hover = nil
        if self.entry then self:SetAlpha(self.baseAlpha or FADED) end
    end)
    return pin
end
local ROUTE_WORLD = { 22, 18 }      -- hub 1, hubs 2-3 (a waypoint star is 18)
local ROUTE_MINI = 17
local routeWorldPins, routeMiniPin = {}, nil

-- Double-click on the world map: ask for a note, then add the waypoint.
-- (Our own small box, not WoW's shared popups: an addon using those can get
-- Blizzard's own protected popups blocked.)
local noteBox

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

local function GetNoteBox()
    if noteBox then return noteBox end
    local f = CreateFrame("Frame", "AetherCoordsNoteBox", UIParent, "BackdropTemplate")
    f:SetSize(304, 112)
    f:SetPoint("CENTER", UIParent, "CENTER", 0, 120)
    f:SetFrameStrata("DIALOG")
    f:EnableMouse(true)
    f:Hide()
    if f.SetBackdrop then
        f:SetBackdrop({ bgFile = "Interface\\Buttons\\WHITE8X8", edgeFile = "Interface\\Buttons\\WHITE8X8", edgeSize = 1 })
        f:SetBackdropColor(0.05, 0.05, 0.08, 0.95)
        f:SetBackdropBorderColor(0.3, 0.7, 1, 0.8)
    end
    AetherDecorate(f, 28)
    if AetherHub_ReadingPane then AetherHub_ReadingPane(f) end   -- text on a soft-edged pane, the mist around it (Dec 15)
    if AetherSkins_Grip then AetherSkins_Grip(f) end   -- corner grip: drag to size it (AetherSkins)

    f.title = f:CreateFontString(nil, "OVERLAY", "AetherFontNormal")
    f.title:SetPoint("TOP", 0, -10)
    local label = f:CreateFontString(nil, "OVERLAY", "AetherFontHighlightSmall")
    label:SetPoint("TOPLEFT", 16, -32)
    label:SetText("Note (optional):")

    local box = CreateFrame("EditBox", nil, f, "InputBoxTemplate")
    box:SetSize(266, 20)
    box:SetPoint("TOPLEFT", 22, -46)
    box:SetAutoFocus(true)
    box:SetMaxLetters(80)
    f.box = box

    local function Accept()
        local d = f.data
        f:Hide()
        if d then UserPlaced(AddWaypoint(d.map, d.x, d.y, box:GetText() or "")) end
    end
    box:SetScript("OnEnterPressed", Accept)
    box:SetScript("OnEscapePressed", function() f:Hide() end)

    -- Add + Directions (user, Nov 29 15:32, option A): adds the waypoint and
    -- has AetherLedger plan the trip there (boats, zeppelins, the tram, your
    -- flights, walking), even on another continent. Only with AetherLedger.
    local function AcceptAndGo()
        local d = f.data
        local note = box:GetText() or ""
        Accept()
        if d and AetherLedger_Travel and AetherLedger_Travel.Start then
            AetherLedger_Travel.Start({ name = (note ~= "" and note) or "your waypoint", map = d.map, x = d.x, y = d.y })
        end
    end
    local go = AetherButton(f)
    go:SetSize(128, 22)
    go:SetText("Add + Directions")
    go:SetScript("OnClick", AcceptAndGo)
    f.go = go
    local add = AetherButton(f)
    add:SetText("Add")
    add:SetScript("OnClick", Accept)
    f.add = add
    local cancel = AetherButton(f)
    cancel:SetText("Cancel")
    cancel:SetScript("OnClick", function() f:Hide() end)
    f.cancel = cancel
    -- the row: [Add + Directions] [Add] [Cancel] with AetherLedger, else [Add] [Cancel]
    f.Layout = function()
        local withGo = AetherLedger_Travel and AetherLedger_Travel.Start and true or false
        go:SetShown(withGo)
        add:ClearAllPoints(); cancel:ClearAllPoints(); go:ClearAllPoints()
        if withGo then
            add:SetSize(70, 22); cancel:SetSize(70, 22)
            go:SetPoint("BOTTOMLEFT", f, "BOTTOMLEFT", 12, 10)
            add:SetPoint("LEFT", go, "RIGHT", 6, 0)
            cancel:SetPoint("LEFT", add, "RIGHT", 6, 0)
        else
            add:SetSize(100, 22); cancel:SetSize(100, 22)
            add:SetPoint("BOTTOMRIGHT", f, "BOTTOM", -6, 10)
            cancel:SetPoint("BOTTOMLEFT", f, "BOTTOM", 6, 10)
        end
    end

    noteBox = f
    return f
end

AskForNote = function(mapID, x, y)
    local f = GetNoteBox()
    f.data = { map = mapID, x = x, y = y }
    f.title:SetText("Waypoint at " .. ZoneName(mapID) .. " " .. Format(x, y))
    f.box:SetText("")
    f.Layout()
    f:Show()
    f.box:SetFocus()
end

-- World map pins
local worldPins = {}
local lastMap, lastScale

local function CanvasScale(sc)
    if sc.GetCanvasScale then
        local ok, s = pcall(sc.GetCanvasScale, sc)
        if ok and s and s > 0 then return s end
    end
    return 1
end

-- Above everything else on the map canvas (zone maps add layers of their own),
-- except the player marker: the shields stay under it (user Dec 14 11:42).
local function TopLevel(canvas)
    local base = canvas:GetFrameLevel()
    local top, player = base, nil
    for _, child in ipairs({ canvas:GetChildren() }) do
        if not child.isAetherPin then
            local level = child:GetFrameLevel()
            local t = type(child.pinTemplate) == "string" and child.pinTemplate or ""
            if level and (t:find("GroupMember", 1, true) or t:find("UnitPosition", 1, true)) then
                if not player or level < player then player = level end
            elseif level and level > top then
                top = level
            end
        end
    end
    if player then return math.max(base + 1, math.min(top + 1, player - 1)) end
    return math.min(top + 25, 9000)
end

-- ==========================================
-- ZONE LEVELS ON THE CONTINENT MAP (user, Dec 7)
-- ==========================================
-- Each zone's levels as a color for yours: gray = you've outleveled it,
-- green = you're in its range, gold = it starts 1-4 levels above you, red =
-- 5 or more above. Ranges: Wowhead's WoW Forever map (the game's own zone
-- levels, Dec 7); Moonglade and Mount Hyjal from the Forever guides.
local ZONE_LEVELS = {
    [1426] = { 4, 12 }, [1429] = { 5, 10 }, [1420] = { 5, 12 }, [1436] = { 9, 18 }, [1432] = { 10, 18 },
    [1421] = { 10, 20 }, [1433] = { 15, 25 }, [1431] = { 19, 30 }, [1437] = { 20, 30 }, [1424] = { 20, 31 },
    [1416] = { 27, 39 }, [1417] = { 30, 40 }, [1434] = { 30, 44 }, [1418] = { 36, 45 }, [1435] = { 36, 43 },
    [2548] = { 36, 44 }, [1425] = { 41, 49 }, [1427] = { 43, 48 }, [1419] = { 46, 55 }, [1422] = { 46, 57 },
    [1428] = { 50, 59 }, [1430] = { 50, 60 }, [1423] = { 54, 59 },                       -- Eastern Kingdoms
    [1411] = { 5, 10 }, [1412] = { 5, 10 }, [1438] = { 5, 11 }, [1413] = { 10, 25 }, [1439] = { 11, 19 },
    [1442] = { 15, 25 }, [1440] = { 19, 30 }, [1441] = { 24, 35 }, [1443] = { 30, 39 }, [1445] = { 36, 43 },
    [1444] = { 40, 50 }, [1446] = { 40, 50 }, [1447] = { 42, 55 }, [1448] = { 47, 54 }, [1449] = { 48, 55 },
    [1451] = { 55, 59 }, [1452] = { 55, 60 }, [1450] = { 55, 60 }, [2482] = { 55, 60 }, -- Kalimdor
    [2521] = { 3, 12 },                                                                  -- Zephras Isle
}
local ZONE_COLOR = { gray = { 0.59, 0.59, 0.63 }, green = { 0.14, 0.66, 0.28 }, gold = WP_GOLD, red = { 0.9, 0.25, 0.25 } }
-- Dec 8 (user: new players won't guess what the colors mean): the hover
-- says what the color means. Off: AetherHubDB.markTips = false.
local ZONE_MEANS = { gray = "Gray: you've outleveled it", green = "Green: your level range",
                    gold = "Gold: starts 1-4 levels above you", red = "Red: starts 5 or more levels above you" }
local function Explain() return not (AetherHubDB and AetherHubDB.markTips == false) end
local function ZoneKind(lo, hi, me)
    if hi < me then return "gray" end
    if lo <= me then return "green" end
    if lo <= me + 4 then return "gold" end
    return "red"
end
AetherCoords_ZoneKind = ZoneKind         -- for tests
-- A zone's levels for a marker, or nil (a city, or zone levels turned off).
local function ZoneRange(zoneID)
    local r = db.zoneLevels ~= false and ZONE_LEVELS[zoneID]
    if not r then return nil end
    local me = UnitLevel and UnitLevel("player") or 1
    return { lo = r[1], hi = r[2], me = me, kind = ZoneKind(r[1], r[2], me) }
end
local function RangeLines(z)            -- its tooltip lines
    local c = ZONE_COLOR[z.kind]
    GameTooltip:AddLine(string.format("Levels %d–%d  |cffb0b0b8(you: %d)|r", z.lo, z.hi, z.me), c[1], c[2], c[3])
    if Explain() and ZONE_MEANS[z.kind] then GameTooltip:AddLine(ZONE_MEANS[z.kind], 0.85, 0.87, 0.9) end
end
-- The markers' art (Dec 28, mock/zone_real.py and zone_wind.py, tools/gen_zone_shields.py):
-- skulls for a Horde character, blue and gold for anyone else. Axes, the
-- banner (60 frames, gray, tinted with the level color), its gold edge
-- (Alliance), and the shield. Sizes in the art's own units, k: a unit's size.
local ZM = {
    PAD = 6, W = 112 / 0.7, H = 126 / 0.7, TW = 112 / 128, TH = 126 / 128,          -- axes and shield: a 128 texture
    CX = 34, CY = 74, CW = 56 / 0.7, CH = 70 / 0.7, FW = 56 / 512, FH = 70 / 512,    -- the banner's frames: 9 to a row
    COLS = 9, FRAMES = 60, FPS = 15,
    TINT = { green = { 0.23, 0.80, 0.34 }, gold = { 1, 0.79, 0.11 }, red = { 0.91, 0.19, 0.19 }, gray = { 0.68, 0.69, 0.72 },
             city = { a = { 0.25, 0.39, 0.80 }, h = { 0.56, 0.47, 0.40 } } },
}
function ZM.Side() return UnitFactionGroup and UnitFactionGroup("player") == "Horde" and "h" or "a" end
function ZM.Frame(pin, i)
    local r, c = math.floor(i / ZM.COLS), i % ZM.COLS
    pin.cloth:SetTexCoord(c * ZM.FW, (c + 1) * ZM.FW, r * ZM.FH, (r + 1) * ZM.FH)
    if pin.side == "a" then pin.trim:SetTexCoord(c * ZM.FW, (c + 1) * ZM.FW, r * ZM.FH, (r + 1) * ZM.FH) end
end
function ZM.Look(pin, kind, zone)
    local side = ZM.Side()
    if pin.side ~= side then
        pin.side = side
        pin.art:SetTexture(WP_MEDIA .. "zm_axes_" .. side)
        pin.cloth:SetTexture(WP_MEDIA .. "zm_cloth_" .. side)
        pin.trim:SetShown(side == "a")
        pin.face:SetTexture(WP_MEDIA .. "zm_face_" .. side)
    end
    local t = ZM.TINT[kind]
    t = t[side] or t
    pin.kind = kind
    pin.cloth:SetVertexColor(t[1], t[2], t[3], 1)
    pin.start = (zone or 0) * 23 % ZM.FRAMES                -- each zone's banner starts at its own moment
    ZM.Frame(pin, ((ZM.step or 0) + pin.start) % ZM.FRAMES)
end

-- ==========================================
-- QUEST COUNTS ON THE CONTINENT MAP (user, Dec 4)
-- ==========================================
-- One shield per zone at the zone's middle, with one mark, the most useful
-- (Dec 23 05:36 and 06:10, C of mock/zone_marks12.py; numbers before that):
-- gold "?" something to hand in, else gold "!" quests to pick up within 2
-- levels of yours, else green "?" only quests in progress; blank, none.
-- Hover: the counts, then each quest with its level (difficulty colour) and
-- Elite / Dungeon tags. Click: that zone's map.
-- Counted by the journal's zone headers (AetherLedger_API.JournalZones);
-- dungeons on the zone with their entrance.
-- Dec 23 (user 04:16, "all in one"): crossed axes behind the shield and a flag
-- in the zone's level color hanging from it, so a zone has one marker.
-- 04:53 ("why are we using two icons when we could use one?"): a zone without
-- quests for you gets the same shield, blank; one you've outleveled gets
-- none then. 05:36 ("I like the size of the smaller shields better"): all small. (Was a small war banner in 1.10.0.)
local zoneBadges = {}
local SHIELD_H = 30                     -- shield height, before SHIELD_SIZE
local SHIELD_SIZE = 0.744               -- their size on the map (0.62 until Dec 28: "20% bigger")
local MARK_GREEN = { 40 / 255, 215 / 255, 85 / 255 }
local SHIELD_ART = 73                   -- shield height inside the art
local SHIELD_TEX_W, SHIELD_TEX_H = 117, 128
ZM.X, ZM.Y = 74 - 58.3, 72 - 62.75      -- the pin's top left corner in the art
local SHIELD_X, SHIELD_Y, SHIELD_W = 27.9, 26.25, 60.83   -- shield face inside the art, px
local badgesReadAt = -10      -- reading the journal opens/closes collapsed zones: its own events are ignored for a moment
-- A zone's mark and its color (nil: blank), and its counts in words.
local function ZoneMark(ready, open, avail)
    if ready > 0 then return "?", WP_GOLD end
    if avail > 0 then return "!", WP_GOLD end
    if open > 0 then return "?", MARK_GREEN end
end
local function CountLine(ready, open, avail)
    local t = {}
    if ready > 0 then t[#t + 1] = "|cffffb000" .. ready .. " to hand in|r" end
    if open > 0 then t[#t + 1] = "|cff28d755" .. open .. " in progress|r" end
    if avail > 0 then t[#t + 1] = "|cffffb000" .. avail .. " to pick up|r" end
    return table.concat(t, ", ")
end
-- A journal line: a table { level, title, elite, dungeon } (or older plain text).
local function QuestLineOf(q)
    if type(q) ~= "table" then return tostring(q), 1, 1, 1 end
    local r, g, b = 1, 1, 1
    if q.level and q.level > 0 and GetQuestDifficultyColor then
        local ok, c = pcall(GetQuestDifficultyColor, q.level)
        if ok and type(c) == "table" and c.r then r, g, b = c.r, c.g, c.b end
    end
    local text = (q.level and q.level > 0) and ("[" .. q.level .. "] " .. q.title) or tostring(q.title)
    if q.elite then text = text .. " |cffb36bffElite|r" end
    if q.dungeon then text = text .. " |cff80ccffDungeon: " .. q.dungeon .. "|r" end
    return text, r, g, b
end
AetherCoords_QuestLine = QuestLineOf     -- for tests
local function MakeBadge(canvas)
    local pin = CreateFrame("Button", nil, canvas)
    pin.isAetherPin = true
    local k = SHIELD_H / SHIELD_ART
    pin:SetSize(SHIELD_TEX_W * k, SHIELD_TEX_H * k)
    local function Part(sub, x, y, w, h)
        local t = pin:CreateTexture(nil, "ARTWORK", nil, sub)
        t:SetSize(w * k, h * k); t:SetPoint("TOPLEFT", pin, "TOPLEFT", (x - ZM.X) * k, -(y - ZM.Y) * k)
        return t
    end
    pin.art = Part(0, -ZM.PAD, -ZM.PAD, ZM.W, ZM.H); pin.art:SetTexCoord(0, ZM.TW, 0, ZM.TH)
    pin.cloth = Part(1, ZM.CX, ZM.CY, ZM.CW, ZM.CH)
    pin.trim = Part(2, ZM.CX, ZM.CY, ZM.CW, ZM.CH); pin.trim:SetTexture(WP_MEDIA .. "zm_trim_a"); pin.trim:Hide()
    pin.face = Part(3, -ZM.PAD, -ZM.PAD, ZM.W, ZM.H); pin.face:SetTexCoord(0, ZM.TW, 0, ZM.TH)
    pin:SetHitRectInsets(0, 0, 0, -22 * k)          -- the flag counts too
    local mark = pin:CreateFontString(nil, "OVERLAY", "GameFontNormal")
    if AetherSetFont then AetherSetFont(mark, "Bold", 0.72 * SHIELD_H, true) end
    mark:SetShadowOffset(0, 0)
    mark:SetPoint("CENTER", pin, "TOPLEFT", (SHIELD_X + 0.5 * SHIELD_W) * k, -(SHIELD_Y + 0.39 * SHIELD_ART) * k)
    pin.mark = mark
    function pin:Set(z)
        self.zone = z
        self.range = ZoneRange(z.map)
        ZM.Look(self, self.range and self.range.kind or "city", z.map)
        local text, c = ZoneMark(#z.ready, #z.open, #(z.avail or {}))
        self.mark:SetText(text or "")
        if c then self.mark:SetTextColor(c[1], c[2], c[3]) end
        self.mark:SetShown(text ~= nil)
    end
    pin:RegisterForClicks("LeftButtonUp")
    pin:SetScript("OnClick", function(self)
        if self.zone and WorldMapFrame and WorldMapFrame.SetMapID then WorldMapFrame:SetMapID(self.zone.map) end
    end)
    pin:SetScript("OnEnter", function(self)
        local z = self.zone; if not z then return end
        GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
        GameTooltip:AddLine(z.name, WP_GOLD[1], WP_GOLD[2], WP_GOLD[3])
        if self.range then RangeLines(self.range) end
        if z.blank then
            local api = AetherLedger_API
            if db.badges ~= false and api and api.JournalZones then      -- (quest shields off: nothing was counted)
                local at, n
                if api.ComingQuests then at, n = api.ComingQuests(z.map) end
                GameTooltip:AddLine(at and string.format("No quests for you yet. %d open%s at level %d.", n, n == 1 and "s" or "", at)
                    or "No quests for you here right now.", 0.96, 0.97, 0.99, true)
            end
            GameTooltip:AddLine("Click: open this zone's map", 0.59, 0.61, 0.67)
            GameTooltip:Show()
            return
        end
        GameTooltip:AddLine(CountLine(#z.ready, #z.open, #(z.avail or {})), 0.96, 0.97, 0.99, true)
        for _, part in ipairs({ { z.ready, "Ready to turn in:" }, { z.open, "In progress:" },
                                { z.avail or {}, "Available to pick up:" } }) do
            if #part[1] > 0 then
                GameTooltip:AddLine(part[2], 0.3, 0.65, 1)
                for _, q in ipairs(part[1]) do
                    local text, r, g, b = QuestLineOf(q)
                    GameTooltip:AddLine("  " .. text, r, g, b)
                end
            end
        end
        -- Dec 8: what the shield's mark means
        if not (AetherHubDB and AetherHubDB.markTips == false) then
            GameTooltip:AddLine("|cffffb000?|r something to hand in, |cffffb000!|r quests to pick up, |cff28d755?|r only quests in progress", 0.85, 0.87, 0.9, true)
        end
        GameTooltip:AddLine("Click: open this zone's map", 0.59, 0.61, 0.67)
        GameTooltip:Show()
    end)
    pin:SetScript("OnLeave", function() GameTooltip:Hide() end)
    return pin
end
local function IsContinent(mapID)
    local info = mapID and C_Map.GetMapInfo and C_Map.GetMapInfo(mapID)
    local continent = (Enum and Enum.UIMapType and Enum.UIMapType.Continent) or 2
    return info and info.mapType == continent
end
-- Where a zone's marker goes on a continent map: the middle of the
-- zone's map area, unless that lands on another zone (Darkshore, a thin coast,
-- had its middle in Felwood; user Dec 21 08:48 "Axes are misaligned"). Then the
-- spot of the zone's own land nearest the middle of that land, found once on a
-- grid and kept.
local zoneSpots = {}
local SPOT_GRID = 15
-- Placed by hand where the game's own map data is wrong:
-- [continent][zone] = { x, y }. Read off the user's screenshot (Dec 21 09:00, Kalimdor):
-- Felwood's middle is drawn as Mount Hyjal (Forever's Hyjal; the game still
-- calls that spot Felwood, so the check below can't see it), and Darkshore is
-- a thin coast.
local SPOT_FIX = {
    [1414] = { [1448] = { 0.4815, 0.3211 }, [1439] = { 0.4599, 0.3103 } },
}
AetherCoords_SpotFix = SPOT_FIX          -- for tests
local function InZone(mapID, x, y, zoneID)
    if not C_Map.GetMapInfoAtPosition then return true end
    local ok, info = pcall(C_Map.GetMapInfoAtPosition, mapID, x, y)
    if not ok or not info then return false end
    return info.mapID == zoneID or info.parentMapID == zoneID
end
local function ZoneSpot(zoneID, mapID)
    local key = mapID .. ":" .. zoneID
    local fix = SPOT_FIX[mapID] and SPOT_FIX[mapID][zoneID]
    if fix then return fix[1], fix[2] end
    local c = zoneSpots[key]
    if c then return c[1], c[2] end
    local x, y = OnMap({ map = zoneID, x = 0.5, y = 0.5 }, mapID)
    if not x or not C_Map.GetMapInfoAtPosition or InZone(mapID, x, y, zoneID) then
        if x then zoneSpots[key] = { x, y } end
        return x, y
    end
    local pts, sx, sy = {}, 0, 0
    for i = 0, SPOT_GRID - 1 do
        for j = 0, SPOT_GRID - 1 do
            local px, py = OnMap({ map = zoneID, x = (i + 0.5) / SPOT_GRID, y = (j + 0.5) / SPOT_GRID }, mapID)
            if px and InZone(mapID, px, py, zoneID) then
                pts[#pts + 1] = { px, py }; sx, sy = sx + px, sy + py
            end
        end
    end
    if #pts > 0 then
        local mx, my = sx / #pts, sy / #pts
        local best, bd
        for _, q in ipairs(pts) do
            local d = (q[1] - mx) ^ 2 + (q[2] - my) ^ 2
            if not bd or d < bd then best, bd = q, d end
        end
        x, y = best[1], best[2]
    end
    zoneSpots[key] = { x, y }
    return x, y
end
AetherCoords_ZoneSpot = ZoneSpot         -- for tests
local function LayoutBadges(canvas, mapID, pinScale, w, h, marks)
    local used, shielded = 0, {}
    local api = AetherLedger_API
    if db.badges ~= false and api and api.JournalZones and IsContinent(mapID) then
        badgesReadAt = GetTime and GetTime() or 0
        for _, z in ipairs(api.JournalZones()) do
            if #z.ready + #z.open + #(z.avail or {}) > 0 then
                local x, y = ZoneSpot(z.map, mapID)
                if x then
                    used = used + 1
                    local pin = zoneBadges[used] or MakeBadge(canvas)
                    zoneBadges[used] = pin
                    pin:Set(z)
                    pin:SetScale(pinScale * SHIELD_SIZE)
                    marks[#marks + 1] = { pin = pin, x = x * w / pinScale, y = y * h / pinScale, size = SHIELD_SIZE }
                    shielded[z.map] = true
                end
            end
        end
    end
    if db.zoneLevels ~= false and IsContinent(mapID) then      -- the zones without quests
        for zoneID in pairs(ZONE_LEVELS) do
            local z = not shielded[zoneID] and ZoneRange(zoneID)
            local x, y
            if z and z.kind ~= "gray" then x, y = ZoneSpot(zoneID, mapID) end
            if x then
                used = used + 1
                local pin = zoneBadges[used] or MakeBadge(canvas)
                zoneBadges[used] = pin
                local info = C_Map.GetMapInfo and C_Map.GetMapInfo(zoneID)
                pin:Set({ map = zoneID, name = info and info.name or "", ready = {}, open = {}, avail = {}, blank = true })
                pin:SetScale(pinScale * SHIELD_SIZE)
                marks[#marks + 1] = { pin = pin, x = x * w / pinScale, y = y * h / pinScale, size = SHIELD_SIZE, blank = true }
            end
        end
    end
    for i = used + 1, #zoneBadges do zoneBadges[i]:Hide() end
    ZM.Wind(canvas, used)
end
-- The banners in the wind (user, Dec 28 16:31): 15 frames a second, one timer
-- for them all. It belongs to the map, so it only runs while the map is open.
function ZM.Wind(canvas, n)
    local on = n > 0 and db.flagWind ~= false
    if on and not ZM.driver then
        local d, t = CreateFrame("Frame", nil, canvas), 0
        d:SetScript("OnUpdate", function(_, e)
            t = (t + e) % (ZM.FRAMES / ZM.FPS)
            local i = math.floor(t * ZM.FPS)
            if i == ZM.step then return end
            ZM.step = i
            for _, pin in ipairs(zoneBadges) do
                if pin:IsShown() then ZM.Frame(pin, (i + pin.start) % ZM.FRAMES) end
            end
        end)
        ZM.driver = d
    end
    if ZM.driver then ZM.driver:SetShown(on) end
    if not on and ZM.step then            -- switched off: every banner back to how it hangs at the start
        ZM.step = nil
        for _, pin in ipairs(zoneBadges) do ZM.Frame(pin, pin.start or 0) end
    end
end
AetherCoords_ZM = ZM                     -- for tests

-- Shields too close together step apart, whichever way is shorter: sideways
-- (a city in its zone: Ironforge and Dun Morogh), so neither covers the
-- other's mark, or up and down (Alterac over Hillsbrad), so a flag clears
-- the next shield. The upper one is drawn over the lower one's axes. Sizes in
-- full-size units; y grows downward here.
local NUDGE_MAX = 19                     -- (16 at the old size)
local FLAG_DOWN, GEM_UP = 38, 26        -- a shield's middle to its flag's point, and to its gem's top
local function Nudge(m, dx, dy)
    m.x = math.max(m.x0 - NUDGE_MAX, math.min(m.x0 + NUDGE_MAX, m.x + dx))
    m.y = math.max(m.y0 - NUDGE_MAX, math.min(m.y0 + NUDGE_MAX, m.y + dy))
end
local function PlaceMarks(canvas, marks, level)
    for _, m in ipairs(marks) do m.x0, m.y0, m.level = m.x, m.y, m.blank and level - 1 or level end
    for _ = 1, 4 do
        for i, a in ipairs(marks) do
            for j = i + 1, #marks do
                local b = marks[j]
                local up, low = a, b
                if a.y > b.y then up, low = b, a end
                local dx, dy = low.x - up.x, low.y - up.y
                local wide = (dy < 8 and 22 or 14) * (up.size + low.size)
                local tall = FLAG_DOWN * up.size + GEM_UP * low.size
                if dy < tall and math.abs(dx) < wide then
                    local sx, sy = (wide - math.abs(dx)) / 2, (tall - dy) / 2
                    if sy < sx then
                        Nudge(up, 0, -sy); Nudge(low, 0, sy)
                    else
                        if dx < 0 then sx = -sx end
                        Nudge(up, -sx, 0); Nudge(low, sx, 0)
                        if low.blank or not up.blank then low.level = level - 1 end
                    end
                end
            end
        end
    end
    for _, m in ipairs(marks) do
        m.pin:SetFrameLevel(math.max(1, m.level))
        m.pin:ClearAllPoints()
        m.pin:SetPoint("CENTER", canvas, "TOPLEFT", m.x / m.size, -m.y / m.size)      -- (offsets are in the pin's own scale)
        m.pin:Show()
    end
end
AetherCoords_ZoneBadges = zoneBadges     -- for tests

-- Your journal changed while the map is open: count again (once, shortly).
local badgeEvents = CreateFrame("Frame")
for _, e in ipairs({ "QUEST_ACCEPTED", "QUEST_REMOVED", "QUEST_TURNED_IN", "UNIT_QUEST_LOG_CHANGED", "PLAYER_LEVEL_UP" }) do
    pcall(badgeEvents.RegisterEvent, badgeEvents, e)
end
local badgePending = false
local BADGE_EVENTS = { QUEST_ACCEPTED = true, QUEST_REMOVED = true, QUEST_TURNED_IN = true, UNIT_QUEST_LOG_CHANGED = true, PLAYER_LEVEL_UP = true }
badgeEvents:SetScript("OnEvent", function(_, event, unit)
    if not BADGE_EVENTS[event] or not C_Timer then return end
    if event == "UNIT_QUEST_LOG_CHANGED" and unit ~= "player" then return end
    if (GetTime and GetTime() or 0) - badgesReadAt < 1 then return end
    if badgePending or not (WorldMapFrame and WorldMapFrame:IsShown()) then return end
    badgePending = true
    C_Timer.After(0.3, function()
        badgePending = false
        waypointsDirty = true
        if LayoutWorldPins and WorldMapFrame and WorldMapFrame:IsShown() then LayoutWorldPins() end
    end)
end)

LayoutWorldPins = function()
    local wm = WorldMapFrame
    local sc = wm and wm.ScrollContainer
    local canvas = sc and sc.Child
    if not canvas then return end
    local mapID = wm:GetMapID()
    local scale = CanvasScale(sc)
    local w, h = canvas:GetWidth(), canvas:GetHeight()
    if not waypointsDirty and mapID == lastMap and scale == lastScale and w == canvas.aetherW then return end
    waypointsDirty, lastMap, lastScale, canvas.aetherW = false, mapID, scale, w

    local pinScale = 1 / scale              -- same size on screen however far you zoom
    local level = TopLevel(canvas)
    local used = 0
    for _, wp in ipairs(Waypoints()) do
        local x, y = OnMap(wp, mapID)
        if x then
            used = used + 1
            local pin = worldPins[used]
            if not pin then
                pin = MakeWaypointPin(canvas, WORLD_PIN_SIZE)
                worldPins[used] = pin
            end
            pin.wp = wp
            pin:SetScale(pinScale)
            pin:SetFrameLevel(level)
            pin:ClearAllPoints()
            pin:SetPoint("CENTER", canvas, "TOPLEFT", x * w / pinScale, -y * h / pinScale)
            pin:Show()
        end
    end
    for i = used + 1, #worldPins do worldPins[i]:Hide() end
    used = 0
    for _, e in ipairs(route) do
        local x, y = OnMap(e, mapID)
        if x then
            used = used + 1
            local pin = routeWorldPins[used]
            if not pin then pin = MakeRoutePin(canvas, ROUTE_WORLD[1]); routeWorldPins[used] = pin end
            pin:Set(e, e.n == 1 and ROUTE_WORLD[1] or ROUTE_WORLD[2])
            pin:SetScale(pinScale)
            pin:SetFrameLevel(level + (e.n == 1 and 2 or 1))
            pin:ClearAllPoints()
            pin:SetPoint("CENTER", canvas, "TOPLEFT", x * w / pinScale, -y * h / pinScale)
            pin:Show()
        end
    end
    for i = used + 1, #routeWorldPins do routeWorldPins[i]:Hide() end
    local marks = {}
    LayoutBadges(canvas, mapID, pinScale, w, h, marks)
    PlaceMarks(canvas, marks, level - 1)
end

-- Minimap pins: follow you, turn with "Rotate Minimap", scale with zoom.
-- Waypoints past the edge sit on the rim, faded, pointing the way.
local MINIMAP_YARDS = {   -- minimap diameter in yards at each zoom level
    outdoor = { [0] = 466 + 2/3, 400, 333 + 1/3, 266 + 2/3, 200, 133 + 1/3 },
    indoor  = { [0] = 300, 240, 180, 120, 80, 50 },
}
local miniPins = {}

local function MinimapDiameter()
    if C_Minimap and C_Minimap.GetViewRadius then
        local ok, r = pcall(C_Minimap.GetViewRadius)
        if ok and r and r > 0 then return r * 2 end
    end
    local zoom = Minimap:GetZoom() or 0
    local list = (IsIndoors and IsIndoors()) and MINIMAP_YARDS.indoor or MINIMAP_YARDS.outdoor
    return list[zoom] or list[0]
end

local function LayoutMiniPins()
    local list = Waypoints()
    local used = 0
    local inst, px, py
    if (#list > 0 or route[1]) and Minimap and Minimap:IsVisible() then inst, px, py = PlayerWorld() end
    if inst then
        local width = Minimap:GetWidth()
        local perYard = width / MinimapDiameter()
        local limit = width / 2 - MINI_PIN_SIZE / 2
        local round = not (GetMinimapShape and GetMinimapShape() ~= "ROUND")
        local sin, cos
        if GetCVar("rotateMinimap") == "1" and GetPlayerFacing then
            local facing = GetPlayerFacing()
            if facing and not (issecretvalue and issecretvalue(facing)) then
                sin, cos = math.sin(-facing), math.cos(-facing)
            end
        end
        for _, wp in ipairs(list) do
            local winst, wx, wy = WaypointWorld(wp)
            if winst == inst then
                -- World x points north and world y points west.
                local east, north = (py - wy) * perYard, (wx - px) * perYard
                if sin then east, north = east * cos - north * sin, east * sin + north * cos end
                local alpha = WP_ALPHA
                if round then
                    local dist = math.sqrt(east * east + north * north)
                    if dist > limit then
                        east, north, alpha = east / dist * limit, north / dist * limit, WP_ALPHA_EDGE
                    end
                else
                    local big = math.max(math.abs(east), math.abs(north))
                    if big > limit then east, north, alpha = east / big * limit, north / big * limit, WP_ALPHA_EDGE end
                end
                used = used + 1
                local pin = miniPins[used]
                if not pin then
                    pin = MakeWaypointPin(Minimap, MINI_PIN_SIZE)
                    pin.tooltipAnchor = "ANCHOR_LEFT"
                    pin:SetFrameLevel(Minimap:GetFrameLevel() + 6)
                    miniPins[used] = pin
                end
                pin.wp = wp
                pin.baseAlpha = alpha
                pin:SetAlpha(pin.hover and HOVER_ALPHA or alpha)
                pin:ClearAllPoints()
                pin:SetPoint("CENTER", Minimap, "CENTER", east, north)
                pin:Show()
            end
        end
    end
    for i = used + 1, #miniPins do miniPins[i]:Hide() end
    -- route hub 1 (the next one), on the rim when it's further than the map shows
    local e = route[1]
    local shown = false
    if e and inst then
        local winst, wx, wy = WaypointWorld(e)
        if winst == inst then
            local width = Minimap:GetWidth()
            local perYard = width / MinimapDiameter()
            local limit = width / 2 - ROUTE_MINI / 2
            local east, north = (py - wy) * perYard, (wx - px) * perYard
            if GetCVar("rotateMinimap") == "1" and GetPlayerFacing then
                local facing = GetPlayerFacing()
                if facing and not (issecretvalue and issecretvalue(facing)) then
                    local sn, cs = math.sin(-facing), math.cos(-facing)
                    east, north = east * cs - north * sn, east * sn + north * cs
                end
            end
            local dist = math.sqrt(east * east + north * north)
            if dist > limit then east, north = east / dist * limit, north / dist * limit end
            if not routeMiniPin then
                routeMiniPin = MakeRoutePin(Minimap, ROUTE_MINI)
                routeMiniPin.mini = true
                routeMiniPin.tooltipAnchor = "ANCHOR_LEFT"
                routeMiniPin:SetFrameLevel(Minimap:GetFrameLevel() + 7)
            end
            routeMiniPin:Set(e, ROUTE_MINI)
            routeMiniPin:ClearAllPoints()
            routeMiniPin:SetPoint("CENTER", Minimap, "CENTER", east, north)
            routeMiniPin:Show()
            shown = true
        end
    end
    if routeMiniPin and not shown then routeMiniPin:Hide() end
end

-- 30 times a second is smooth on the minimap and far lighter than every frame.
local miniDriver, miniT = CreateFrame("Frame"), 0
miniDriver:SetScript("OnUpdate", function(_, dt)
    miniT = miniT + (dt or 0)
    if miniT < 0.033 then return end
    miniT = 0
    if db then LayoutMiniPins() end
end)

-- Markers clear themselves (user, Dec 1 02:49: "any direction marker should
-- disappear if you walk over the marker or speak with the relevant NPC"):
-- a waypoint you reach (ARRIVE_YARDS), a route hub you reach (HUB_YARDS), or
-- the one whose NPC you talk to. A route hub cleared this way stays off like a
-- right-clicked one. Checked twice a second, and on talking to an NPC.
local ARRIVE_YARDS, HUB_YARDS = 30, 40     -- Dec 4: was 10 / 20 ("running around in circles")
local function NpcOf(wp) return wp.npc or (wp.note and wp.note:match(": (.+)$")) end
local function ClearRoute(match)
    local any = false
    for _, e in ipairs(route) do
        if match(e) then dismissed[RouteKey(e)] = true; any = true end
    end
    if any then AetherCoords_API.SetRoute(lastRouteList) end
end
local function ClearArrived()
    if not db then return end
    local inst, px, py = PlayerWorld()
    if not inst then return end
    local list = Waypoints()
    for i = #list, 1, -1 do
        local yards = YardsTo(list[i])
        if yards and yards <= ARRIVE_YARDS then
            Print("You've reached " .. Describe(list[i]) .. ".")
            RemoveWaypoint(list[i], true)
        end
    end
    ClearRoute(function(e)
        local winst, wx, wy = WorldOf(e.map, e.x, e.y)
        return winst == inst and math.sqrt((wx - px) ^ 2 + (wy - py) ^ 2) <= HUB_YARDS
    end)
end
local arriveT = 0
local arriver = CreateFrame("Frame")
arriver:SetScript("OnUpdate", function(_, dt)
    arriveT = arriveT + (dt or 0)
    if arriveT < 0.5 then return end
    arriveT = 0
    ClearArrived()
end)
for _, event in ipairs({ "GOSSIP_SHOW", "QUEST_GREETING", "QUEST_DETAIL", "QUEST_PROGRESS",
    "QUEST_COMPLETE", "MERCHANT_SHOW", "TRAINER_SHOW", "TAXIMAP_OPENED" }) do
    pcall(arriver.RegisterEvent, arriver, event)
end
arriver:SetScript("OnEvent", function()
    if not db then return end
    local ok, name = pcall(UnitName, "npc")
    if not ok or not name or (issecretvalue and issecretvalue(name)) then return end
    local list = Waypoints()
    for i = #list, 1, -1 do
        if NpcOf(list[i]) == name then
            Print("You've reached " .. Describe(list[i]) .. ".")
            RemoveWaypoint(list[i], true)
        end
    end
    ClearRoute(function(e) return e.npc == name end)
end)

-- Finds a zone by name (for /way Thousand Needles 26 42).
local function FindZone(name)
    name = strlower(strtrim(name))
    local here = C_Map.GetBestMapForUnit and C_Map.GetBestMapForUnit("player")
    local root = here
    while root do
        local info = C_Map.GetMapInfo(root)
        if not info or not info.parentMapID or info.parentMapID == 0 then break end
        root = info.parentMapID
    end
    if not root or not C_Map.GetMapChildrenInfo then return nil end
    local best
    for _, info in ipairs(C_Map.GetMapChildrenInfo(root, nil, true) or {}) do
        local n = strlower(info.name or "")
        if n == name then return info.mapID end
        if not best and n:find(name, 1, true) then best = info.mapID end
    end
    return best
end

------------------------------------------------------------
-- Events and slash commands
------------------------------------------------------------
local f = CreateFrame("Frame")
f:RegisterEvent("ADDON_LOADED")
f:RegisterEvent("PLAYER_LOGIN")
f:SetScript("OnEvent", function(_, event, arg1)
    if event == "ADDON_LOADED" and arg1 == ADDON then
        -- The per-character copy (WoW Forever may not load account-wide
        -- settings back), then the account-wide one.
        local saved
        local sources = { AetherCoordsCharDB, AetherCoordsDB }
        for i = 1, 2 do              -- not ipairs: it stops at the first nil
            local source = sources[i]
            if type(source) == "table" and next(source) then saved = source; break end
        end
        saved = saved or {}
        for k, v in pairs(defaults) do
            if saved[k] == nil then saved[k] = v end
        end
        db = saved
        AetherCoordsDB, AetherCoordsCharDB = db, db
    elseif event == "ADDON_LOADED" and arg1 == "Blizzard_WorldMap" then
        SetupWorldMap()
    elseif event == "PLAYER_LOGIN" then
        CreateMini()
        SetupWorldMap()  -- if the world map is already loaded
    end
end)

SLASH_AETHERWAY1, SLASH_AETHERWAY2 = "/way", "/aetherway"
SlashCmdList.AETHERWAY = function(input)
    input = strtrim(input or "")
    local lower = strlower(input)
    local list = Waypoints()
    if lower == "list" then
        if #list == 0 then Print("No waypoints. Add one with /way 26 42 note.") return end
        for i, wp in ipairs(list) do print(format("  %d. %s", i, Describe(wp))) end
        return
    elseif lower == "clear" then
        wipe(list); waypointsDirty = true
        Print("All waypoints removed.")
        UserRemoved(nil)
        return
    elseif lower:match("^remove %d+$") then
        local wp = list[tonumber(lower:match("%d+"))]
        if wp then RemoveWaypoint(wp); UserRemoved(wp) else Print("No waypoint with that number. /way list shows them.") end
        return
    end
    -- [zone] x y [note]
    local zone, x, y, note = input:match("^(.-)%s*(%d+%.?%d*)[%s,]+(%d+%.?%d*)%s*(.*)$")
    x, y = tonumber(x), tonumber(y)
    if x and y and x <= 100 and y <= 100 then
        local mapID
        if zone and zone ~= "" then
            mapID = FindZone(zone)
            if not mapID then Print("Couldn't find a zone called \"" .. zone .. "\".") return end
        elseif WorldMapFrame and WorldMapFrame:IsShown() then
            mapID = WorldMapFrame:GetMapID()     -- the map you're looking at
        else
            mapID = C_Map.GetBestMapForUnit and C_Map.GetBestMapForUnit("player")
        end
        if not mapID then Print("Couldn't tell which zone you're in.") return end
        UserPlaced(AddWaypoint(mapID, x / 100, y / 100, note))
        return
    end
    Print("Waypoints:")
    print("  /way 26 42 note          add one in your zone (or the map you have open)")
    print("  /way Thousand Needles 26 42 note   add one in another zone")
    print("  /way list                list them")
    print("  /way remove 2            remove number 2")
    print("  /way clear               remove them all")
    print("  Double-click the world map to add one there. Right-click a pin to remove it.")
end

SLASH_AETHERCOORDS1, SLASH_AETHERCOORDS2 = "/aethercoords", "/mc"
SlashCmdList.AETHERCOORDS = function(input)
    local cmd, val = strsplit(" ", strlower(strtrim(input or "")), 2)
    if cmd == "decimals" and tonumber(val) then
        db.decimals = math.max(0, math.min(2, math.floor(tonumber(val))))
        Print("Decimal places: " .. db.decimals)
    elseif cmd == "minimap" then
        db.minimap = (val ~= "off"); mini:SetShown(db.minimap); PlaceMini()
        Print("Minimap readout " .. (db.minimap and "on" or "off"))
    elseif cmd == "popup" then
        db.popup = (val ~= "off")
        Print("Map cursor popup " .. (db.popup and "on" or "off"))
    elseif cmd == "badges" then
        db.badges = (val ~= "off"); waypointsDirty = true
        if LayoutWorldPins and WorldMapFrame and WorldMapFrame:IsShown() then LayoutWorldPins() end
        Print("Quest counts on the continent map " .. (db.badges and "on" or "off"))
    elseif cmd == "levels" then
        db.zoneLevels = (val ~= "off"); waypointsDirty = true
        if LayoutWorldPins and WorldMapFrame and WorldMapFrame:IsShown() then LayoutWorldPins() end
        Print("Zone level flags on the continent map " .. (db.zoneLevels and "on" or "off"))
    elseif cmd == "wind" then
        db.flagWind = (val ~= "off"); waypointsDirty = true
        if LayoutWorldPins and WorldMapFrame and WorldMapFrame:IsShown() then LayoutWorldPins() end
        Print("The zone shields' banners " .. (db.flagWind and "sway in the wind" or "hang still"))
    elseif cmd == "defaults" then
        -- settings back to how they started; waypoints and the readout's spot are kept
        for k, v in pairs(defaults) do db[k] = v end
        mini:SetShown(db.minimap); PlaceMini()
        Print("Settings back to their defaults (waypoints kept).")
    elseif cmd == "reset" then
        db.point = nil; PlaceMini()
        Print("Readout moved back under the minimap.")
    else
        Print("Commands:")
        print("  /mc decimals 0-2     coordinate precision (now " .. db.decimals .. ")")
        print("  /mc minimap on|off   readout under the minimap")
        print("  /mc popup on|off     cursor popup on the world map")
        print("  /mc badges on|off    quest counts per zone on the continent map")
        print("  /mc wind on|off      the zone shields' banners sway")
        print("  /mc levels on|off    zone level flags on the continent map")
        print("  /mc reset            move the readout back under the minimap")
        print("  /mc defaults         settings back to their defaults (waypoints kept)")
        print("  Shift-drag the readout to move it.")
        print("  /way for waypoints (notes on the world map and minimap).")
    end
end

-- ==========================================
-- FOR OTHER AETHER ADDONS
-- ==========================================
-- AetherLedger adds a waypoint on the quest giver it sends you to.
AetherCoords_API = {
    -- AetherLedger's route: a list of { map, x, y, name, go } in order (hub 1
    -- first), or nil/{} to clear. Numbered markers, not saved.
    SetRoute = function(list)
        lastRouteList = list
        wipe(route)
        for i, e in ipairs(list or {}) do
            if i > 3 then break end
            if e.map and e.x and e.y and not dismissed[RouteKey(e)] then
                route[#route + 1] = { map = e.map, x = e.x, y = e.y, n = i, name = e.name, go = e.go, npc = e.npc }
            end
        end
        waypointsDirty = true
        if LayoutWorldPins and WorldMapFrame and WorldMapFrame:IsShown() then LayoutWorldPins() end
    end,
    -- x, y from 0 to 1. Returns the waypoint (pass it to RemoveWaypoint later)
    -- and true when it's a new one (false: one already there was reused).
    -- npc (optional): the NPC it leads to; talking to them clears it.
    AddWaypoint = function(mapID, x, y, note, npc)
        if not db or not mapID or not x or not y then return nil end
        for _, wp in ipairs(Waypoints()) do       -- already there: don't double up
            if wp.map == mapID and math.abs(wp.x - x) < 0.002 and math.abs(wp.y - y) < 0.002 then
                wp.npc = wp.npc or npc
                return wp, false
            end
        end
        AddWaypoint(mapID, x, y, note, npc)
        local list = Waypoints()
        return list[#list], true
    end,
    RemoveWaypoint = function(wp)
        if db and wp then
            for _, w in ipairs(Waypoints()) do
                if w == wp then RemoveWaypoint(wp); return end
            end
        end
    end,
    -- Waypoints another addon placed carry its name (owner), saved with them,
    -- so it can find them again after a reload (Dec 4: AetherLedger kept a
    -- saved copy, which no longer matched after a /reload, and its stars
    -- piled up). Removes them quietly; keep (optional) stays.
    RemoveOwned = function(owner, keep)
        if not db or not owner then return 0 end
        local n = 0
        for i = #Waypoints(), 1, -1 do
            local w = Waypoints()[i]
            if w.owner == owner and w ~= keep then RemoveWaypoint(w, true); n = n + 1 end
        end
        return n
    end,
    -- A zone's levels: lowest, highest (nil for a city or a zone not listed).
    ZoneLevels = function(map)
        local r = map and ZONE_LEVELS[map]
        if r then return r[1], r[2] end
    end,
    -- The frame level the stars use on the world map's canvas (AetherLedger's
    -- gates go just under them).
    MapLevel = function(canvas) return TopLevel(canvas) end,
    -- A copy of the waypoint list (to read; change them through this API).
    List = function()
        local t = {}
        if db then for i, w in ipairs(Waypoints()) do t[i] = w end end
        return t
    end,
    Remove = function(wp, quiet) if db and wp then RemoveWaypoint(wp, quiet) end end,
}
