-- ==========================================
-- AetherSkins: Blizzard's windows in the Aether look
-- First part: the minimap.
--  * Blizzard's ring art is hidden; a ring of light takes its place (Dec 18,
--    mocks mock/minimap_corona*.py): sunlight yellow by day, moonlight by
--    night, with rays streaming out of it. With the glow off, a thin solid
--    Aether-gold ring instead (Dec 1 07:08, mock/minimap_glow.py "C"). No
--    chevrons (Dec 1 18:29). At 12, two swords made of fire, one gold and
--    one silver, crossed and pointing down at the ring, with the same rising
--    heat as the glow (user, Dec 1 16:17-21:34, mockups mock/flame_sword*.py
--    and mock/crossed_swords.py "B").
--  * A soft glow around the map follows the game's day and night (realm
--    time): by day gold, shimmering like heat rising off the ring; by night
--    white, slower and crisper, with a pale band of light drifting round.
--    Day and night change over by fading out and back in.
--  * The day/night button is our own: a navy button with an Aether-gold
--    sun or a pale moon. Click it for the calendar.
--  * Under the minimap: AetherCoords' coordinates pill just under the
--    ring, then a navy pill with the zone name and the clock
--    (yellow zone text turns Aether gold, the only yellow). The tracking
--    magnifier moves onto the ring across from the sun; the calendar button
--    (our sun opens it), the addon compartment and Forever's own minimap
--    coordinates are hidden.
-- Only looks change: the map, its pins and every button keep working.
-- /skins for options; /skins debug lists what was found and hidden.
-- ==========================================

local MEDIA = "Interface\\AddOns\\AetherHub\\Media\\"
local GOLD  = { 1, 0.69, 0 }
local NAVY  = { 0.075, 0.157, 0.29 }
local BLUE  = { 0.3, 0.65, 1 }
local MOON  = { 0.88, 0.91, 0.96 }
local SILVER_RING = { 206 / 255, 220 / 255, 240 / 255 }
local PREFIX = "|cff4da6ffAetherSkins:|r "
local K = 1.2821            -- ring art spans +-K map radii (tools/gen_skins_art.py)
local KG = 2.2              -- the glow art spans +-KG (tools/gen_minimap_gold.py; Dec 3: room for its tails; Dec 18: 1.75 -> 2.2 for the corona)
local SUN_AT = { 0.718, 0.735 }   -- the day/night button, in map radii from the center (right, up)
local SUN_SIZE = 0.29             -- button diameter, in map diameters' halves (radii)
local FADE = 0.8                  -- seconds for each half of a day/night change
local CHEV_IN = 1.0594            -- the chevrons' inner edge, in map radii: 3 px off the gold ring on the
                                  -- user's minimap (ring outer edge 1.039, tools/gen_minimap_gold.py)
AetherSkins_CHEV_REACH = 0.066                -- what hangs below the map's edge, in radii: just the ring now (its
                                              -- outer edge 0.039, + ~4 px on the user's map); the pills sit under it

AetherSkinsDB = AetherSkinsDB or {}
AetherSkinsDB.cursorGlow, AetherSkinsDB.cursorSize = nil, nil   -- clear settings left by the removed 1.10.0 feature
local db
local function Print(s) print(PREFIX .. s) end
local function Obj(x) return type(x) == "table" and x or nil end   -- only real frames/regions
-- Some Blizzard frames are forbidden to addons (touching them errors); every
-- scan lists regions and children through these, which skip such frames.
local function SafeList(obj, method)
    if not obj or not obj[method] then return {} end
    if obj.IsForbidden then
        local okF, forb = pcall(obj.IsForbidden, obj)
        if not okF or forb then return {} end
    end
    local ok, list = pcall(function() return { obj[method](obj) } end)
    return ok and list or {}
end
local function Regions(obj) return SafeList(obj, "GetRegions") end
local function Children(obj) return SafeList(obj, "GetChildren") end
local function FontFile(weight)
    return (AETHER_FONT_DIR or "Interface\\AddOns\\AetherHub\\Media\\Fonts\\FiraSans-") .. weight .. ".ttf"
end

-- ------------------------------------------
-- Day or night: the game's own answer when Forever offers it
-- (C_DateAndTime.IsDayTime), else the classic rule: day from 5:30 to 21:00
-- realm time, the hours Blizzard's sun/moon icon used.
-- ------------------------------------------
local DAWN = (_G.GAMETIME_DAWN or (5 * 60 + 30))
local DUSK = (_G.GAMETIME_DUSK or (21 * 60))
local forced            -- "day" / "night" from /skins day|night, for checking the look
local function IsDay()
    if forced then return forced == "day", "set by /skins" end
    if C_DateAndTime and C_DateAndTime.IsDayTime then
        local ok, v = pcall(C_DateAndTime.IsDayTime)
        if ok and type(v) == "boolean" then return v, "game (IsDayTime)" end
    end
    local h, m = GetGameTime()
    local t = (h or 12) * 60 + (m or 0)
    return t >= DAWN and t < DUSK, "realm clock"
end

-- ------------------------------------------
-- Hiding Blizzard's minimap art (kept hidden)
-- ------------------------------------------
local hidden, hiddenNames = {}, {}
local function Name(obj)
    local n = obj.GetDebugName and obj:GetDebugName() or (obj.GetName and obj:GetName())
    return n or tostring(obj)
end
local function HideRegion(obj)
    obj = Obj(obj)
    if not obj or hidden[obj] or not obj.SetAlpha then return end
    hidden[obj] = true
    hiddenNames[#hiddenNames + 1] = Name(obj)
    obj:SetAlpha(0)
    if obj.GetObjectType and obj:GetObjectType() ~= "Texture" and obj.EnableMouse and not obj:IsProtected() then
        obj:EnableMouse(false)
    end
end
local function Rehide()
    for obj in pairs(hidden) do if obj.GetAlpha and obj:GetAlpha() > 0 then obj:SetAlpha(0) end end
end
local ours = {}         -- everything AetherSkins creates is skipped by the scans
local function HideTextures(frame)
    frame = Obj(frame)
    if not frame or not frame.GetRegions then return end
    for _, r in ipairs(Regions(frame)) do
        if not ours[r] and r.GetObjectType and r:GetObjectType() == "Texture" then HideRegion(r) end
    end
end

-- ------------------------------------------
-- Pills: navy, rounded ends, a fine edge (blue; gold under the minimap, look A
-- Nov 30 17:04, matching AetherCoords' readout)
-- ------------------------------------------
local function Pill(parent, layer, edge)
    edge = edge or BLUE
    local p = { parts = {} }
    local function T(file, sub, c, a)
        local t = parent:CreateTexture(nil, layer or "BACKGROUND", nil, sub)
        if file then t:SetTexture(MEDIA .. file) else t:SetColorTexture(1, 1, 1, 1) end
        t:SetVertexColor(c[1], c[2], c[3], a or 1)
        ours[t] = true; p.parts[#p.parts + 1] = t
        return t
    end
    p.l = T("pill_cap", -6, NAVY, 0.94); p.r = T("pill_cap", -6, NAVY, 0.94); p.m = T(nil, -6, NAVY, 0.94)
    p.r:SetTexCoord(1, 0, 0, 1)
    p.ll = T("pill_capline", -5, edge); p.rl = T("pill_capline", -5, edge); p.rl:SetTexCoord(1, 0, 0, 1)
    p.top = T(nil, -5, edge); p.bot = T(nil, -5, edge)
    function p:Place(anchor, padX, padY)
        local h = anchor:GetHeight() + 2 * (padY or 0)
        local cap = h / 2
        self.l:ClearAllPoints(); self.l:SetPoint("RIGHT", anchor, "LEFT", -(padX or 0) + cap, 0); self.l:SetSize(cap, h)
        self.r:ClearAllPoints(); self.r:SetPoint("LEFT", anchor, "RIGHT", (padX or 0) - cap, 0); self.r:SetSize(cap, h)
        self.ll:ClearAllPoints(); self.ll:SetAllPoints(self.l); self.rl:ClearAllPoints(); self.rl:SetAllPoints(self.r)
        self.m:ClearAllPoints(); self.m:SetPoint("TOPLEFT", self.l, "TOPRIGHT"); self.m:SetPoint("BOTTOMRIGHT", self.r, "BOTTOMLEFT")
        self.top:ClearAllPoints(); self.top:SetPoint("TOPLEFT", self.m, "TOPLEFT"); self.top:SetPoint("TOPRIGHT", self.m, "TOPRIGHT"); self.top:SetHeight(1)
        self.bot:ClearAllPoints(); self.bot:SetPoint("BOTTOMLEFT", self.m, "BOTTOMLEFT"); self.bot:SetPoint("BOTTOMRIGHT", self.m, "BOTTOMRIGHT"); self.bot:SetHeight(1)
    end
    return p
end
AetherSkins_Pill = Pill

-- ------------------------------------------
-- The minimap
-- ------------------------------------------
local ring, sunButton, state, zoneText, found = nil, nil, {}, nil, {}
local PlaceTracking      -- defined with the top bar below; Layout calls it

local function Radius() return (Minimap:GetWidth() or 140) / 2 end
local function GlowOn() return not AetherSkinsDB or AetherSkinsDB.minimapGlow ~= false end

-- The ring (user Dec 18 02:31: "the ring itself should be made of glow and
-- should be more transparent. same with the sun, but ... brighter"): with
-- the glow on, ring.lit is light (mm_ring_light, added), the sun's ring
-- brighter than the moon's; the solid rings (ring_plain, ring_white) only
-- when the glow is off. sw: how much of the day look (1 day, 0 night).
-- The sun's light is sunlight yellow (user 05:49-06:03 picked Y3): the
-- one yellow besides Aether gold, for the sun only.
local SUN_LIGHT = { 1, 0.88, 0.48 }
local RING_LIGHT = { day = 0.7, night = 0.05 }   -- night: Dec 30 21:02, C (was .325)      -- added light: the sun near 1 would wash out to white (checked with mock/minimap_corona_ingame.py)
AetherSkins_SUN_LIGHT = SUN_LIGHT
local function DayRing() return GlowOn() and SUN_LIGHT or GOLD end
local function RingLook(c, sw)
    if not ring then return end
    if GlowOn() then
        ring.lit:SetTexture(MEDIA .. "mm_ring_light"); ring.lit:SetBlendMode("ADD")
        ring.litA = RING_LIGHT.night + (RING_LIGHT.day - RING_LIGHT.night) * (sw or 1)
        ring.lit:SetVertexColor(c[1], c[2], c[3], ring.litA)
        ring.plain:SetAlpha(0)
    else
        ring.lit:SetTexture(MEDIA .. "ring_white"); ring.lit:SetBlendMode("BLEND")
        ring.litA = 1
        ring.lit:SetVertexColor(c[1], c[2], c[3], 1)
        ring.plain:SetAlpha(1)
    end
end

local function Layout()
    if not ring then return end
    local R = Radius()
    ring:SetSize(2 * K * R, 2 * K * R)
    -- The chevrons at 12, 3 and 9 are 55% size (user, Nov 30 17:24, mockup
    -- mm_chev_small.py C); the one at 6 became the flame sword (Dec 1).
    -- Each sits with its inner edge at CHEV_IN, just off the ring: the art's
    -- inner edge is INNER of the texture's size inside its center.
    local INNER = { up = 0.203, left = 0.203, right = 0.211, down = 0.211 }
    for _, c in ipairs(ring.chevrons) do
        local full = 0.343 * R
        local f = c.dir == "down" and 1 or 0.55
        local s = full * f
        local at = CHEV_IN * R + INNER[c.dir] * s
        c.dark:SetSize(s, s); c.gold:SetSize(s, s)
        c.dark:ClearAllPoints(); c.dark:SetPoint("CENTER", Minimap, "CENTER", c.dx * at, c.dy * at)
        c.gold:ClearAllPoints(); c.gold:SetAllPoints(c.dark)
    end
    if ring.glow then ring.glow:SetSize(2 * KG * R, 2 * KG * R) end
    if PlaceTracking then PlaceTracking() end
    if AetherSkins_PlaceZonePill then AetherSkins_PlaceZonePill() end
    if sunButton then
        sunButton:SetSize(SUN_SIZE * R, SUN_SIZE * R)
        sunButton:ClearAllPoints()
        sunButton:SetPoint("CENTER", Minimap, "CENTER", SUN_AT[1] * R, SUN_AT[2] * R)
    end
end

-- Day/night: the lit ring and the icon fade out to the plain ring, swap, fade in.
local fader = CreateFrame("Frame")
-- The ring's light at a share of its strength. In rain it's a faint steel line
-- (ring.rain, set in UpdateTwilight) whose strength rides in its color, and in
-- game a SetAlpha after that replaces it: the ring stayed full white in
-- rain all through dusk and dawn (user Dec 30 20:14, on video). So in rain
-- the color goes on last, and in clear weather SetAlpha gets the strength
-- itself (ring.litA), or the ring would jump as dusk ends.
local function LitAlpha(a)
    ring.lit:SetAlpha(ring.rain and 1 or a * (ring.litA or 1))
    local c = ring.rain
    if c then ring.lit:SetVertexColor(c[1], c[2], c[3], c[4] * a) end
end
local function ShowState(day, instant)
    if not ring then return end
    local function Apply(d)
        RingLook(d and DayRing() or SILVER_RING, d and 1 or 0)
        if AetherSkins_TwilightDirty then AetherSkins_TwilightDirty() end   -- the plain colors just went on: re-tint
        if AetherSkins_UpdateTwilight and not (AetherSkins_TwilightActive and AetherSkins_TwilightActive()) then AetherSkins_UpdateTwilight() end
        if AetherSkins_GlowState then AetherSkins_GlowState(d) end
        sunButton.icon:SetTexture(MEDIA .. (d and "ico_sun" or "ico_moon"))
        local c = d and GOLD or MOON
        sunButton.icon:SetVertexColor(c[1], c[2], c[3], 1)
    end
    state.day = day
    if AetherSkins_TwilightActive and AetherSkins_TwilightActive() then instant = true end   -- dawn/dusk does its own blend
    if instant then
        fader:SetScript("OnUpdate", nil); Apply(day); LitAlpha(1); sunButton.icon:SetAlpha(1)
        if ring.glow then ring.glow.fade = 1 end
        return
    end
    local t, swapped = 0, false
    fader:SetScript("OnUpdate", function(self, elapsed)
        t = t + elapsed
        local a
        if t < FADE then a = 1 - t / FADE
        else
            if not swapped then Apply(day); swapped = true end
            a = math.min(1, (t - FADE) / FADE)
        end
        LitAlpha(a); sunButton.icon:SetAlpha(0.25 + 0.75 * a)
        if ring.glow then ring.glow.fade = a end
        if t >= 2 * FADE then self:SetScript("OnUpdate", nil) end
    end)
end

-- ==========================================
-- The glow around the minimap (user, Dec 1 06:58-07:08; mockup
-- mock/minimap_glow.py; art tools/gen_minimap_gold.py).
-- Day: a gold glow, stronger over the top, with two layers of soft noise
-- scrolling upward through it at different speeds (heat rising off the
-- ring), and a light flicker. Night (user, Dec 1 20:12, mockup
-- mock/night_glow.py "A"): the ring turns silver; a soft navy "night sky"
-- halo just outside it (normal blend, so it shows on bright ground too)
-- under a silver glow with the same rising shimmer as the day, at a quarter
-- of the speed, breathing slowly, with a pale band of light turning once
-- every 12 s.
-- AetherSkinsDB.minimapGlow (nil = on), /skins glow, Hub > Window Look.
-- ==========================================
-- Dec 18: the sun's glow and heat are sunlight yellow (was gold + a pale
-- gold), so the light never adds up to a washed-out white-yellow.
local HEAT = SUN_LIGHT
local HOT = SUN_LIGHT
local COLD = { 0.84, 0.91, 1 }
-- Dec 18 (user 02:23-06:03, mocks mock/minimap_corona*.py, mock/minimap_sun_colors.py):
-- the corona is wider and see-through, half a steady glow and half rays
-- streaming out of the ring: three layers, each growing outward (scaled
-- 1 -> RAY_GROW) while it fades in and out, staggered, each cycle turned a
-- new way. Sun: crisp rays every 4 s that shimmer (each layer a pair a few
-- degrees apart, trading light, plus a flicker); moon: soft rays every 6 s.
-- (Replaced Dec 19, below.)
-- Dec 19 (user 20:58-21:50; mocks mock/minimap_sun_rays2.py, _sun_heat.py,
-- _sun_short.py, _edge_fix.py): "I can see the circle cutting off the
-- animation": every sunburst layer grew to the same size and faded at the
-- same distance, so the light ended on a clean circle. Now every ray has its
-- own reach.
--  * Sun (picked S2 + H1, rays at 55%): eclipse streamers (replaced by the
--    plasma arcs on Dec 20, below). The heat radiates out from the center instead of rising: each heat set
--    is three layers whose SetTexCoord window shrinks around a point (the
--    noise swells outward) while it fades in and out, staggered, a new
--    point each cycle.
--  * Moon: replaced the same night by E1 (the eclipse look, below).
--  * Night is 35% dimmer (user 21:47, T3 "35%"): the ring's night light
--    (RING_LIGHT.night). E1's own strengths are in MOON_A.
-- Dec 20 05:50 (R2b): the streamers streamed out of the ring (replaced by the
-- arcs the same day, below).
-- Dec 20 (user 09:26-12:45; mock/minimap_sun_arcs.py, picked P3's arcs with
-- P7's shading, P8's less-red tops, and P10's eruptions): the short rays
-- "that look stumpy" became plasma arcs, and the long rays went. Three
-- sheets of arcs (mm_arcs_1..3, +-ARC_SPAN radii, colored in the art:
-- sunlight low, hot orange higher, red-orange only on the tall tops), each
-- rising out of the ring (scaled 1 -> 1 + ARC_GROW) and fading over ARC_BEAT
-- s, staggered, turned a new way each cycle. Now and then (every ERUPT_GAP
-- s) a tall arc on a rising sheet erupts: its top balloons into a loop, lets
-- go of its legs, rises and fades (mm_erupt, 16 frames over ERUPT_LEN s,
-- cross-faded; the arcs' positions in AetherSkins_SkyData.lua).
-- Dec 21 (user 08:49: "let's get rid of the plasma arcs ... they just don't
-- work"): the arcs and their eruptions are gone (art, SkyData, code). The sun
-- keeps its glow and outward heat; no rays (Dec 20).
-- the moon (Dec 19 22:18, E1): its colors and strengths
local MOON_SKY, MOON_TAIL = { 0.015, 0.018, 0.03 }, { 0.80, 0.83, 0.88 }
local MOON_A = { sky = 0.82, stars = 1.0, corona = 1.0, core = 1.0, shine = 0.18, rim = 0.55 }
-- a clear night's light: a quiet silver line with a hint of glow (user Dec 30
-- 20:56 "don't you think this is too bright?", 21:02 "go with c",
-- mock/moon_dimmer.py). Rain dims MOON_A's own strengths, as before, but
-- never to more than this.
local MOON_CLEAR = { corona = 0.26, core = 0.16, shine = 0.04, rim = 0.16 }
local HEATZ = { { span = 3, per = 3.0, grow = 0.6, alpha = 0.154, t0 = 0 }, { span = 5, per = 2.2, grow = 0.6, alpha = 0.102, t0 = 1.1 } }
local function Hash(i, k) local x = math.sin(i * 12.9898 + k * 78.233) * 43758.5453; return x - math.floor(x) end
function AetherSkins_MakeGlow(r)
    local g = CreateFrame("Frame", "AetherSkinsMinimapGlow", Minimap)
    g:SetPoint("CENTER")
    -- its own level, above the map and under the ring: tied with the minimap,
    -- the game could swap which drew first for a frame (the halo blinking out,
    -- user Dec 3 02:32 video)
    g:SetFrameLevel((Minimap:GetFrameLevel() or 1) + 1)
    g:EnableMouse(false)
    ours[g] = true
    local function T(file, sub, color, wrap)
        local t = g:CreateTexture(nil, "BACKGROUND", nil, sub)
        if wrap then t:SetTexture(MEDIA .. file, "REPEAT", "REPEAT") else t:SetTexture(MEDIA .. file) end
        t:SetAllPoints(); t:SetBlendMode("ADD")
        t:SetVertexColor(color[1], color[2], color[3], 1)
        if t.SetSnapToPixelGrid then t:SetSnapToPixelGrid(false); t:SetTexelSnappingBias(0) end
        ours[t] = true
        return t
    end
    g.day = T("mm_glow_day", 0, HEAT)
    -- heat: noise seen through the day glow's shape (needs mask textures);
    -- three layers per set, swelling outward (Dec 19)
    g.heatZ = {}
    if g.CreateMaskTexture then
        local ok = pcall(function()
            local m = g:CreateMaskTexture()
            m:SetTexture(MEDIA .. "mm_glow_day", "CLAMPTOBLACKADDITIVE", "CLAMPTOBLACKADDITIVE")
            m:SetAllPoints()
            for s = 1, #HEATZ do
                for i = 1, 3 do
                    local t = T("mm_heat", s, s == 1 and HOT or HEAT, true); t:AddMaskTexture(m)
                    g.heatZ[#g.heatZ + 1] = { t = t, set = s, i = i }
                end
            end
        end)
        if not ok then g.heatZ = {} end
    end
    -- night (user Dec 19 22:18 picked E1, mock mock/minimap_moon_eclipse.py,
    -- from the user's lunar-eclipse photo): the map is the moon. A dark night
    -- sky painted behind it (soft ragged edge, turning slowly) with faint
    -- stars twinkling, and a white corona painted over that, brightest at the
    -- rim and widest at the upper left, with a little added shine; the ring
    -- a painted white rim. Painted (BLEND), so it shows on bright ground too
    -- (user 22:03: "moonglow disappears in front of some backgrounds").
    g.moon = {}
    local function M(file, sub, mode, span, c)
        local t = g:CreateTexture(nil, "BACKGROUND", nil, sub)
        t:SetTexture(MEDIA .. file); t:SetBlendMode(mode)
        t:SetPoint("CENTER", g, "CENTER")
        c = c or { 1, 1, 1 }
        t:SetVertexColor(c[1], c[2], c[3], 1)
        if t.SetSnapToPixelGrid then t:SetSnapToPixelGrid(false); t:SetTexelSnappingBias(0) end
        ours[t] = true
        g.moon[#g.moon + 1] = { t = t, span = span }
        return t
    end
    g.sky = M("mm_moon_sky", -3, "BLEND", 1.5, MOON_SKY)
    g.stars = { M("mm_moon_stars_1", -2, "BLEND", 1.5), M("mm_moon_stars_2", -2, "BLEND", 1.5) }
    g.corona = M("mm_moon_corona", 4, "BLEND", 1.75, MOON_TAIL)
    g.core = M("mm_moon_core", 5, "BLEND", 1.75)
    g.shine = M("mm_moon_add", 6, "ADD", 1.75)
    g.rim = M("mm_ring_light", 7, "BLEND", K)
    if g.CreateMaskTexture then
        local ok = pcall(function()
            local m = g:CreateMaskTexture()
            m:SetTexture(MEDIA .. "mm_glow_night", "CLAMPTOBLACKADDITIVE", "CLAMPTOBLACKADDITIVE")
            m:SetAllPoints()
            -- rain (Dec 19, R3): mist drifting through the wet shadow, in the night corona's shape
            g.mist = {}
            for i = 1, 2 do
                local t = T("mm_mist", 2, { 0.58, 0.63, 0.69 }, true); t:SetBlendMode("BLEND"); t:AddMaskTexture(m); t:SetAlpha(0); t:Hide()
                g.mist[i] = t
            end
        end)
        if not ok then g.mist = nil end
    end
    -- rain's dark, wet shadow round the map (under the mist)
    g.wet = T("mm_rain_shadow", -1, { 0.05, 0.07, 0.10 }); g.wet:SetBlendMode("BLEND"); g.wet:Hide()
    g.t, g.fade = 0, 1
    -- Paint sets every layer's strength. It runs each frame, and again right
    -- after anything recolors or shows the layers: in game a color set with
    -- SetVertexColor carries its own alpha (1), so until the next frame's
    -- SetAlpha the sun's glow and heat drew at full strength, a bright flash
    -- all round the map for one frame, once a minute through dawn and dusk
    -- and as the weather changed (user Dec 25, caught on video).
    g.Paint = function(self, e)
        self.t = self.t + e
        local t, f = self.t, (self.fade or 1) * (self.wxDim or 1)
        local W = self:GetWidth() or 0
        -- sw: how much of the day look shows (1 day, 0 night; between at dawn/dusk)
        local sw = self.sunW or (self.isDay and 1 or 0)
        if sw > 0 then
            local fd = f * sw
            AetherSkins_Heat(self, t, fd)
            local flicker = 0.82 + 0.1 * math.sin(t * 2.1) * math.sin(t * 3.7 + 1) + 0.08 * math.sin(t * 5.3)
            self.day:SetAlpha(0.35 * flicker * fd)
        end
        if sw < 1 then AetherSkins_Moon(self, t, W, (self.fade or 1) * (1 - sw), self.wxDim or 1) end
    end
    g:SetScript("OnUpdate", g.Paint)
    r.glow = g
    AetherSkins_GlowState(true)
end
-- the sun's heat swelling outward: each layer's window shrinks around a point
function AetherSkins_Heat(g, t, fade)
    for _, L in ipairs(g.heatZ or {}) do
        local H = HEATZ[L.set]
        local u = (t + H.t0) / H.per + (L.i - 1) / 3
        local cyc = math.floor(u)
        local p = u - cyc
        local half = H.span / (2 * (1 + H.grow * p))
        local u0, v0 = 1 + Hash(cyc * 3 + L.i, L.set), 1 + Hash(cyc * 3 + L.i, L.set + 7)
        L.t:SetTexCoord(u0 - half, u0 + half, v0 - half, v0 + half)
        L.t:SetAlpha(H.alpha / 1.27 * (math.sin(math.pi * p) ^ 1.5) * (fade or 1))
    end
end
-- the moon (E1): sizes, the sky's slow turn (its ragged edge moves), the
-- stars twinkling apart, the corona steady
function AetherSkins_Moon(g, t, W, fade, dim)
    local function A(k) return math.min(MOON_CLEAR[k], MOON_A[k] * dim) * fade end
    for _, L in ipairs(g.moon or {}) do local s = W * L.span / KG; L.t:SetSize(s, s) end
    if not g.sky then return end
    if g.sky.SetRotation then g.sky:SetRotation((t * 2 * math.pi / 150) % (2 * math.pi)) end
    g.sky:SetAlpha(MOON_A.sky * dim * fade)
    g.stars[1]:SetAlpha(MOON_A.stars * (0.55 + 0.45 * math.sin(t * 2 * math.pi / 3.1)) * dim * fade)
    g.stars[2]:SetAlpha(MOON_A.stars * (0.55 + 0.45 * math.sin(t * 2 * math.pi / 4.3 + 2)) * dim * fade)
    g.corona:SetAlpha(A("corona")); g.core:SetAlpha(A("core"))
    g.shine:SetAlpha(A("shine")); g.rim:SetAlpha(A("rim"))
end

function AetherSkins_GlowState(day)
    local g = ring and ring.glow
    if not g then return end
    if day ~= nil then g.isDay = day end
    local on = GlowOn()
    g:SetShown(on)
    local sw = g.sunW or (g.isDay and 1 or 0)
    local d, n = sw > 0, sw < 1
    g.day:SetShown(d)
    for _, L in ipairs(g.heatZ or {}) do L.t:SetShown(d) end
    for _, L in ipairs(g.moon or {}) do L.t:SetShown(n) end
    if g.Paint then g:Paint(0) end           -- just shown: at their own strength from the first frame
end

-- ==========================================
-- Dawn and dusk (user, Dec 2 05:22, mockup mock/dawn_dusk.py). Forever only
-- says day or night, so Aether makes its own half hour either side of each
-- switch (DAWN 5:30, DUSK 21:00 on the realm clock): at dawn the silver
-- warms through rose-gold into gold, the night halo fades out and the moon
-- cross-fades into the sun; at dusk the gold cools through amber and violet
-- into silver, the halo comes back and the sun turns to the moon. The ring,
-- the glow and its shimmer all take the color. /skins dawn and /skins dusk
-- play one in 20 seconds to look at it.
-- ==========================================
local TWI = 30                  -- minutes either side of the switch
local TW_COLORS = {
    silver = { 206 / 255, 220 / 255, 240 / 255 }, rose = { 245 / 255, 168 / 255, 170 / 255 },
    gold = { 1, 0.69, 0 }, amber = { 1, 0.5, 0.12 }, violet = { 0.65, 0.49, 0.92 },
    red = { 1, 0.30, 0.20 }, purple = { 0.70, 0.54, 0.93 },
}
-- "day": sunlight yellow while the ring is light (Dec 18), gold when solid
setmetatable(TW_COLORS, { __index = function(_, k) if k == "day" then return DayRing() end end })
local DAWN_PATH = { "silver", "rose", "day" }
-- Dusk (user Dec 19 20:58 picked T3, mock/minimap_twilight.py): two tones,
-- the horizon's red low on the ring and the sky's purple at the top. Every
-- layer gets a vertical gradient (bottom, top) along one path; the top runs
-- ahead (f * 1.3) and the bottom behind (f * 1.3 - 0.3), so the purple comes
-- down from the top while the bottom keeps its red longer.
local DUSK_PATH = { "day", "amber", "red", "purple", "silver" }
local DUSK_LEAD = 0.3
local function PathColor(path, f)
    local n = #path - 1
    local k = math.min(math.floor(f * n), n - 1)
    local u = f * n - k; u = u * u * (3 - 2 * u)
    local a, b = TW_COLORS[path[k + 1]], TW_COLORS[path[k + 2]]
    return { a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u, a[3] + (b[3] - a[3]) * u }
end
local preview        -- { kind = "dawn"/"dusk", start = GetTime() } from /skins dawn|dusk
local PREVIEW_LEN = 20
-- "dawn"/"dusk" and how far through (0..1), or nil
function AetherSkins_Twilight()
    if preview then
        local f = (GetTime() - preview.start) / PREVIEW_LEN
        if f < 1 then return preview.kind, math.max(0, f) end
        preview = nil
    end
    if forced then return nil end
    local h, m = GetGameTime()
    if not h then return nil end
    local t = h * 60 + (m or 0)
    if t >= DAWN - TWI and t < DAWN + TWI then return "dawn", (t - (DAWN - TWI)) / (2 * TWI) end
    if t >= DUSK - TWI and t < DUSK + TWI then return "dusk", (t - (DUSK - TWI)) / (2 * TWI) end
    return nil
end
function AetherSkins_TwilightActive() return AetherSkins_Twilight() ~= nil end
-- ==========================================
-- Weather (user, Dec 2 08:29-08:38, mockups mock/weather.py): Forever's
-- C_Weather.GetCurrentWeather() says rain (1), snow (2) or sandstorm (3) and
-- how strong. The ring and glow lean toward the weather's color (more as it
-- gets stronger): steel blue for rain, frosty white for snow, dusty amber for
-- a sandstorm; drops run down the ring and drip off underneath it, flakes
-- drift through the glow, sand streams past; a small cloud, flake or dust
-- badge joins the sun/moon. AetherSkinsDB.minimapWeather (nil = on),
-- /skins weather, Hub > Window Look; /skins rain|snow|sand shows one for 30 s.
-- ==========================================
local WX = { [1] = "rain", [2] = "snow", [3] = "sand" }
local WX_COL = { rain = { 120 / 255, 172 / 255, 232 / 255 }, snow = { 225 / 255, 238 / 255, 1 }, sand = { 225 / 255, 160 / 255, 80 / 255 } }
local wxPreview, wxKind, wxStr
local function WeatherOn() return not AetherSkinsDB or AetherSkinsDB.minimapWeather ~= false end
function AetherSkins_Weather()
    if wxPreview then
        if GetTime() - wxPreview.start < 30 then return wxPreview.kind, 0.9 end
        wxPreview = nil
    end
    if not WeatherOn() or not (C_Weather and C_Weather.GetCurrentWeather) then return nil end
    local ok, info = pcall(C_Weather.GetCurrentWeather)
    if not ok or type(info) ~= "table" then return nil end
    local kind, i = WX[info.type], tonumber(info.intensity) or 0
    if not kind or i < 0.05 then return nil end
    return kind, math.min(1, i)
end
local function Mix(c, w, m) return { c[1] + (w[1] - c[1]) * m, c[2] + (w[2] - c[2]) * m, c[3] + (w[3] - c[3]) * m } end
local function Pale(c) return { 0.55 + 0.45 * c[1], 0.55 + 0.45 * c[2], 0.55 + 0.45 * c[3] } end
local WHITE = { 1, 1, 1 }

local twiWas, lastKey
-- a layer's color: one color, or a vertical gradient (bottom, top) while
-- dusk's two tones differ; alpha rides in the vertex color too
local function Tint(t, b, top, a)
    if not t then return end
    a = a or 1
    if top and t.SetGradient and CreateColor and (math.abs(b[1] - top[1]) + math.abs(b[2] - top[2]) + math.abs(b[3] - top[3])) > 0.004 then
        t:SetGradient("VERTICAL", CreateColor(b[1], b[2], b[3], a), CreateColor(top[1], top[2], top[3], a))
    else
        t:SetVertexColor(b[1], b[2], b[3], a)
    end
end
AetherSkins_Tint = Tint
-- Dec 20 19:32-19:53 (user, in game at dusk: the sun "is wild", a thick fiery
-- ring and a faint halo; /reload didn't help): in the game a gradient on a
-- layer overrode the transparency its OnUpdate sets (SetAlpha), so the glow
-- (.35) and the heat (~.1) drew at full strength at dawn and dusk. The glow's
-- layers take one color, the two tones mixed; only the ring's light (whose
-- strength rides in its colors) keeps the gradient.
local function TintFlat(t, b, top, a)
    if not t then return end
    top = top or b
    t:SetVertexColor((b[1] + top[1]) / 2, (b[2] + top[2]) / 2, (b[3] + top[3]) / 2, a or 1)
end
AetherSkins_TintFlat = TintFlat
local STEEL = { 0.62, 0.72, 0.84 }
local function UpdateTwilight()
    if not ring or not ring.lit then return end
    local g = ring.glow
    local kind, f = AetherSkins_Twilight()
    wxKind, wxStr = AetherSkins_Weather()
    -- re-applying the same texture and colors every second could make the
    -- game redraw a layer for a frame (user Dec 2-3: a pop every 2 s); only
    -- touch them when something changed
    local key = (kind or "-") .. string.format("%.3f", f or 0) .. (wxKind or "-") .. string.format("%.2f", wxStr or 0)
        .. tostring(state.day) .. tostring(g and g.isDay)
    if key == lastKey then return end
    lastKey = key
    local wc, wm = wxKind and WX_COL[wxKind], wxKind and math.min(1, 0.35 + 0.65 * wxStr) or 0
    local function W(c) if wc then return Mix(c, wc, wm) end return c end
    local function WP(c) if wc then return Mix(c, Pale(wc), wm) end return c end
    -- the colors before the weather: dawn/dusk's path (bottom and top), or plain day/night
    local ringB, ringT, cols
    if kind == "dusk" then
        ringB = PathColor(DUSK_PATH, math.max(0, math.min(1, f * (1 + DUSK_LEAD) - DUSK_LEAD)))
        ringT = PathColor(DUSK_PATH, math.min(1, f * (1 + DUSK_LEAD)))
    elseif kind then
        ringB = PathColor(DAWN_PATH, f); ringT = ringB
    end
    if kind then
        local pB, pT = Pale(ringB), Pale(ringT)
        cols = { day = { ringB, ringT }, heat1 = { pB, pT }, heat2 = { ringB, ringT }, night = { ringB, ringT },
                 cool1 = { pB, pT }, cool2 = { ringB, ringT }, band = { pB, pT } }
    else
        ringB = (state.day == false) and SILVER_RING or DayRing(); ringT = ringB
        cols = { day = { HEAT, HEAT }, heat1 = { HOT, HOT }, heat2 = { HEAT, HEAT }, night = { COLD, COLD },
                 cool1 = { WHITE, WHITE }, cool2 = { COLD, COLD }, band = { WHITE, WHITE } }
    end
    local sw = kind and ((kind == "dawn") and f or (1 - f)) or ((state.day == false) and 0 or 1)
    RingLook(W(ringB), sw)
    local rain = wxKind == "rain"
    ring.rain = nil
    if GlowOn() then
        -- the ring's light: its alpha as RingLook set it (day .7 / night .325); in
        -- rain (Dec 19, R3) it fades toward a faint steel line
        local ra = RING_LIGHT.night + (RING_LIGHT.day - RING_LIGHT.night) * sw
        if rain then
            local st = Mix(W(ringB), STEEL, wm)
            st[4] = ra + (0.10 - ra) * wm
            Tint(ring.lit, st, st, st[4])
            ring.rain = st
        else
            Tint(ring.lit, W(ringB), W(ringT), ra)
        end
    end
    if g then
        for k, c in pairs(cols) do
            local t = g[k]
            if t then
                local pale = (k == "heat1" or k == "cool1" or k == "band")
                if pale then TintFlat(t, WP(c[1]), WP(c[2])) else TintFlat(t, W(c[1]), W(c[2])) end
            end
        end
        for _, L in ipairs(g.heatZ or {}) do
            local c = cols[L.set == 1 and "heat1" or "heat2"]
            if L.set == 1 then TintFlat(L.t, WP(c[1]), WP(c[2])) else TintFlat(L.t, W(c[1]), W(c[2])) end
        end
        -- rain (Dec 19, R3): the sun's and moon's light mostly goes; a dark wet
        -- shadow and drifting mist take the corona's place
        g.wxDim = rain and (1 - 0.92 * wm) or 1
        if g.wet then g.wet:SetShown(rain); g.wet:SetAlpha(rain and 0.75 * wm or 0) end
        for _, t in ipairs(g.mist or {}) do t:SetShown(rain) end
    end
    if kind then
        local sw = (kind == "dawn") and f or (1 - f)
        LitAlpha(1)
        if g then g.sunW = sw; AetherSkins_GlowState(nil) end
        if sunButton and sunButton.alt then
            sunButton.icon:SetTexture(MEDIA .. "ico_sun"); sunButton.icon:SetVertexColor(GOLD[1], GOLD[2], GOLD[3], 1)
            sunButton.icon:SetAlpha(sw)
            sunButton.alt:SetTexture(MEDIA .. "ico_moon"); sunButton.alt:SetVertexColor(MOON[1], MOON[2], MOON[3], 1)
            sunButton.alt:SetAlpha(1 - sw); sunButton.alt:Show()
        end
        twiWas = true
    elseif twiWas then
        -- back to plain day or night
        twiWas = nil
        if g then g.sunW = nil; AetherSkins_GlowState(nil) end
        if sunButton and sunButton.alt then sunButton.alt:Hide() end
        state.day = nil; lastKey = nil
        if AetherSkins_CheckDayNow then AetherSkins_CheckDayNow(true) end
    end
    if sunButton and sunButton.wx then
        if wxKind then sunButton.wx:SetTexture(MEDIA .. "ico_wx_" .. wxKind); sunButton.wx:Show() else sunButton.wx:Hide() end
    end
    if g and g.Paint then g:Paint(0) end     -- just recolored: put their strengths back before they're drawn
    if AetherSkins_WeatherFx then AetherSkins_WeatherFx(wxKind, wxStr) end
end
AetherSkins_UpdateTwilight = UpdateTwilight
function AetherSkins_TwilightDirty() lastKey = nil end
local twiClock = 0
local twiFrame = CreateFrame("Frame", "AetherSkinsTwilight")
twiFrame:SetScript("OnUpdate", function(_, e)
    twiClock = twiClock + e
    if twiClock < (preview and 0.05 or 1) then return end
    twiClock = 0
    UpdateTwilight()
end)
function AetherSkins_PreviewTwilight(kind)
    preview = { kind = kind, start = GetTime() }
    UpdateTwilight()
end
function AetherSkins_PreviewWeather(kind)
    wxPreview = { kind = kind, start = GetTime() }
    UpdateTwilight()
end
function AetherSkins_MinimapWeather(on)
    if on ~= nil then
        AetherSkinsDB = AetherSkinsDB or {}
        if on then AetherSkinsDB.minimapWeather = nil else AetherSkinsDB.minimapWeather = false end
    end
    UpdateTwilight()
    return WeatherOn()
end
pcall(function() twiFrame:RegisterEvent("WEATHER_CHANGED") end)
twiFrame:SetScript("OnEvent", function() UpdateTwilight() end)

-- the weather's particles, laid out as on the mockup (its numbers are pixels
-- on the user's map, R ~148.7; K turns them into this map's size). Each
-- particle has fixed random numbers; MAXN of each kind, fewer when it's light.
-- Rain (user Dec 19 20:24-20:56 picked R3 Downpour + drips, mock
-- mock/minimap_rain_anim.py): drops bead on the map's face, grow, and run
-- down leaving wet trails; little beads glint; beads slide down the ring
-- and drip off; water gathers under the bottom of the ring and drips away;
-- gray clouds blow across the face right to left; the face looks wet; the
-- ring keeps a wet sheen at the upper left. Snow and sand (Dec 19, the
-- circle fix) spread over an uneven band and fade with distance.
local FX_R = 148.7
local FX_RC = 1.0256 * FX_R      -- the ring's line
local MAXN = { drop = 18, bead = 40, rbead = 14, drip = 26, snow = 46, sand = 70 }
local FX_C = { rain = { 225 / 255, 240 / 255, 1 }, snow = { 250 / 255, 252 / 255, 1 }, sand = { 240 / 255, 205 / 255, 150 / 255 } }
local DROP_DARK, DROP_LITE = { 0.03, 0.05, 0.08 }, { 0.9, 0.95, 1 }
local TRAIL_C, DRIP_C = { 0.10, 0.13, 0.18 }, { 0.52, 0.62, 0.76 }
local WET_FACE = { 0.12, 0.16, 0.24 }
local RAIN_STEEL = { 0.62, 0.72, 0.84 }
local function Rnd(i, k) local x = math.sin(i * 12.9898 + k * 78.233) * 43758.5453; return x - math.floor(x) end
local fx, pool, fxKind, fxStr, faceMask
local function Tex(name, i, file, mode, masked)
    pool[name] = pool[name] or {}
    local t = pool[name][i]
    if not t then
        t = fx:CreateTexture(nil, "ARTWORK"); t:SetTexture(MEDIA .. file); t:SetBlendMode(mode or "BLEND")
        if masked and faceMask then t:AddMaskTexture(faceMask) end
        ours[t] = true; pool[name][i] = t
    end
    return t
end
local function HideFrom(name, n)
    for i = n + 1, #(pool[name] or {}) do pool[name][i]:Hide() end
end
local function Place(t, x, y, w, h, rot, a, c)
    -- x, y: mockup pixels from the map's center, y downward. A particle only
    -- ever has its CENTER point, so SetPoint replaces it (no ClearAllPoints),
    -- and its color and turn change rarely: set only when they do (Dec 22
    -- cleanup: up to ~1,200 calls a frame in a downpour, now ~700)
    t:SetPoint("CENTER", Minimap, "CENTER", x, -y)
    t:SetSize(math.max(0.5, w), math.max(0.5, h))
    rot = rot or 0
    if t.SetRotation and t.fxRot ~= rot then t.fxRot = rot; t:SetRotation(rot) end
    if t.fxC ~= c then t.fxC = c; t:SetVertexColor(c[1], c[2], c[3], 1) end
    t:SetAlpha(math.max(0, math.min(1, a))); t:Show()
end
-- a water drop: its dark body and rim, then its glint (added); sz = radius
local DROP_PX = 64 / 26
local function Drop(name, i, x, y, sz, a, K, stretch, masked)
    local w = sz * DROP_PX * K
    Place(Tex(name .. "d", i, "fx_drop_dark", "BLEND", masked), x * K, y * K, w, w * (stretch or 1), 0, 0.75 * a, DROP_DARK)
    Place(Tex(name .. "l", i, "fx_drop_lite", "ADD", masked), x * K, y * K, w, w * (stretch or 1), 0, 0.95 * a, DROP_LITE)
end
local function RainLayers(on, now, wm, R)
    -- the steady layers: the wet face, the ring's sheen, the mist (in the glow);
    -- the clouds are their own layer now (Dec 20, C7: AetherSkins_Clouds)
    if on and not pool.face then
        local f = fx:CreateTexture(nil, "ARTWORK", nil, -3); f:SetTexture(MEDIA .. "mm_face"); f:SetAllPoints(fx); f:SetBlendMode("BLEND")
        ours[f] = true; pool.face = { f }
        local sh = fx:CreateTexture(nil, "ARTWORK", nil, 3); sh:SetTexture(MEDIA .. "mm_ring_sheen"); sh:SetBlendMode("ADD")
        sh:SetPoint("CENTER", Minimap, "CENTER"); ours[sh] = true; pool.sheen = { sh }
    end
    for _, t in ipairs(pool.face or {}) do t:SetShown(on) end
    for _, t in ipairs(pool.sheen or {}) do t:SetShown(on) end
    if not on then return end
    local f = pool.face[1]; f:SetVertexColor(WET_FACE[1], WET_FACE[2], WET_FACE[3], 1); f:SetAlpha(0.22 * wm)
    local sh = pool.sheen[1]
    sh:SetSize(2 * K * R, 2 * K * R)
    if sh.SetRotation then sh:SetRotation(math.rad(6) * math.sin(now * 2 * math.pi / 6)) end
    sh:SetVertexColor(RAIN_STEEL[1], RAIN_STEEL[2], RAIN_STEEL[3], 1)
    sh:SetAlpha(0.3 * wm * (0.85 + 0.15 * math.sin(now * 2 * math.pi / 3)))
    local g = ring and ring.glow
    for i, t in ipairs(g and g.mist or {}) do
        -- % 1: the mist tiles, and GetTime() is the PC's uptime: after ~2 days
        -- now/12 passed SetTexCoord's range and it errored every frame in rain
        -- (user Dec 21 10:13, 8819 errors). Wrapped, it looks the same.
        -- (Dec 30: five times slower and a third as strong, "move too quickly")
        local span, u = (i == 1) and 2 or 3.5, ((i == 1) and now / 60 or now / 30) % 1
        local v = (i == 1) and 0.3 or 0.1
        t:SetTexCoord(u, u + span, v, v + span); t:SetAlpha(0.13 * wm)
    end
end
local fxUsed = {}                -- how many of each kind were placed this frame (reused)
local function FxUpdate()
    local R = (Minimap:GetWidth() or 140) / 2
    local K = R / FX_R
    local RO = 1.039 * FX_R
    local now = GetTime()
    local tt = now / 2.16
    local k = 0.25 + 0.75 * (fxStr or 1)
    local function n(m) return math.floor(m * k + 0.5) end
    local used = fxUsed
    used.drop, used.bead, used.rbead, used.drip, used.snow, used.sand = 0, 0, 0, 0, 0, 0
    local col = FX_C[fxKind]
    local wm = math.min(1, 0.35 + 0.65 * (fxStr or 1))
    RainLayers(fxKind == "rain", now, wm, R)
    if fxKind == "rain" then
        for i = 1, n(MAXN.bead) do       -- little beads on the face, glinting
            local a, d = Rnd(i, 30) * 2 * math.pi, FX_R * math.sqrt(Rnd(i, 31) * 0.95)
            local sz = (1.6 + 1.2 * Rnd(i, 32)) * 1.05
            Drop("bead", i, d * math.cos(a), -d * math.sin(a), sz, 0.75 + 0.25 * math.sin(now * 1.3 + Rnd(i, 33) * 6.3), K, 1, true)
            used.bead = i
        end
        for i = 1, n(MAXN.drop) do       -- drops that bead, grow, then run down the face
            local y0 = (Rnd(i, 20) * 1.35 - 0.85) * FX_R
            local x0 = (Rnd(i, 21) * 2 - 1) * math.sqrt(math.max(0, (0.88 * FX_R) ^ 2 - y0 * y0))
            local sz = (2.6 + 1.6 * Rnd(i, 22)) * 1.1
            local per = 12 / (1 + math.floor(Rnd(i, 23) * 3))
            local ph, hold = Rnd(i, 24), 0.35 + 0.25 * Rnd(i, 25)
            local speed, wob = 60 + 60 * Rnd(i, 26), Rnd(i, 27) * 2 - 1
            local u = (now / per + ph) % 1
            local tr = Tex("trail", i, "fx_trail", "BLEND", true)
            if u < hold then
                local g = u / hold
                Drop("drop", i, x0, y0, sz * (0.45 + 0.55 * g), math.min(1, g * 3), K, 1, true)
                tr:Hide()
            else
                local tau = (u - hold) * per
                local dy = 0.5 * speed * tau * tau + 6 * tau
                local x, y = x0 + wob * 2 * math.sin(dy / 9), y0 + dy
                local fade = math.max(0, math.min(1, (FX_R - 2 - math.sqrt(x * x + y * y)) / 8))
                local top, bot = y0, y - sz * 0.6
                if bot > top + 1 then
                    Place(tr, (x0 + wob) * K, (top + bot) / 2 * K, sz * 1.8 * K, (bot - top) * K, 0, 0.24, TRAIL_C)
                else tr:Hide() end
                Drop("drop", i, x, y, sz * 0.9, fade, K, 1, true)
            end
            used.drop = i
        end
        for i = 1, n(MAXN.rbead) do      -- beads sliding down the ring, dripping off the bottom
            local side = (Rnd(i, 40) < 0.5) and -1 or 1
            local per = 12 / (1 + math.floor(Rnd(i, 41) * 4))
            local u = (now / per + Rnd(i, 42)) % 1
            local sz = 1.4 + 0.8 * Rnd(i, 43)
            local a0 = math.rad(20 + 140 * Rnd(i, 44))
            local ang = a0 * (1 - u * u)
            local th = -math.pi / 2 + side * ang
            local x, y = (FX_RC + 0.8) * math.cos(th), -(FX_RC + 0.8) * math.sin(th)
            if ang < 0.12 then
                local fall = (u - math.sqrt(math.max(0, 1 - 0.12 / a0))) * per
                y = y + 240 * fall * fall
            end
            Drop("rbead", i, x, y, sz, 1, K)
            used.rbead = i
        end
        for i = 1, n(MAXN.drip) do       -- water gathering under the ring, letting go
            local a = -math.pi / 2 + (Rnd(i, 50) * 2 - 1) * math.rad(62)
            local per = 12 / ({ 6, 8, 12 })[1 + math.floor(Rnd(i, 51) * 3)]
            local u = (now / per + Rnd(i, 52)) % 1
            local sz, hang, gr = 1.5 + 0.9 * Rnd(i, 53), 0.45 + 0.25 * Rnd(i, 54), 500 + 300 * Rnd(i, 55)
            local bx, by = (FX_RC + 1.5) * math.cos(a), -(FX_RC + 1.5) * math.sin(a)
            local b, l = Tex("dripb", i, "fx_dot", "BLEND"), Tex("dripl", i, "fx_drop_lite", "ADD")
            local x, y, s, st, al
            if u < hang then
                local g = u / hang
                s = sz * (0.35 + 0.75 * g); st = 1 + 0.6 * g; al = math.min(1, g * 4); x, y = bx, by + s * 0.9
            else
                local tau = (u - hang) * per
                local dy = 0.5 * gr * tau * tau
                s = sz * 0.85; st = 1 + math.min(2.2, gr * tau / 120); al = math.max(0, 1 - dy / 85); x, y = bx, by + sz + dy
            end
            local w = s * 2.6 * K
            Place(b, x * K, (y - s * (st - 1) / 2) * K, w, w * st, 0, 0.6 * al, DRIP_C)
            Place(l, x * K, y * K, s * DROP_PX * K, s * DROP_PX * K, 0, 0.9 * al, DROP_LITE)
            used.drip = i
        end
    elseif fxKind == "snow" then
        for i = 1, n(MAXN.snow) do
            local a0, ph, sp = Rnd(i, 8) * 2 * math.pi, Rnd(i, 10), 0.6 + 0.8 * Rnd(i, 11)
            local off = 2 + 44 * Rnd(i, 9) ^ 1.6                 -- an uneven band (Dec 19)
            local fall = 18 + 22 * Rnd(i, 16)
            local u = (tt * sp + ph) % 1
            local x = (RO + off) * math.cos(a0) + 3 * math.sin(2 * math.pi * (u * 2 + ph))
            local y = (RO + off) * math.sin(a0) - fall / 2 + fall * u
            local r = 0.9 + 0.8 * sp
            Place(Tex("snow", i, "fx_dot"), x * K, y * K, 2.6 * r * K, 2.6 * r * K, 0, 0.94 * math.sin(math.pi * u) * (1 - 0.55 * off / 46), col)
            used.snow = i
        end
    elseif fxKind == "sand" then
        for i = 1, n(MAXN.sand) do
            local a0, ph, sp = Rnd(i, 12) * 2 * math.pi, Rnd(i, 14), 0.7 + 0.8 * Rnd(i, 15)
            local off = 1 + 42 * Rnd(i, 13) ^ 1.6                 -- an uneven band (Dec 19)
            local run = 28 + 24 * Rnd(i, 17)
            local u = (tt * sp * 2 + ph) % 1
            local x = (RO + off) * math.cos(a0) - run / 2 + run * u - 1.5
            local y = (RO + off) * math.sin(a0) + 3 * math.sin(2 * math.pi * u)
            Place(Tex("sand", i, "fx_streak"), x * K, y * K, 1.6 * K, 4 * K, math.pi / 2, 0.86 * math.sin(math.pi * u) * (1 - 0.55 * off / 43), col)
            used.sand = i
        end
    end
    HideFrom("snow", used.snow); HideFrom("sand", used.sand)
    HideFrom("beadd", used.bead); HideFrom("beadl", used.bead)
    HideFrom("dropd", used.drop); HideFrom("dropl", used.drop); HideFrom("trail", used.drop)
    HideFrom("rbeadd", used.rbead); HideFrom("rbeadl", used.rbead)
    HideFrom("dripb", used.drip); HideFrom("dripl", used.drip)
end
function AetherSkins_WeatherFx(kind, str)
    if not ring then return end
    if not fx then
        fx = CreateFrame("Frame", "AetherSkinsWeather", Minimap)
        fx:SetAllPoints(Minimap); fx:EnableMouse(false)
        fx:SetFrameLevel((Minimap:GetFrameLevel() or 1) + 2)
        ours[fx] = true; pool = {}
        if fx.CreateMaskTexture then
            pcall(function()
                faceMask = fx:CreateMaskTexture()
                faceMask:SetTexture(MEDIA .. "mm_face", "CLAMPTOBLACKADDITIVE", "CLAMPTOBLACKADDITIVE")
                faceMask:SetAllPoints(fx)
            end)
        end
        fx:SetScript("OnUpdate", FxUpdate)
    end
    fxKind, fxStr = kind, str
    fx:SetShown(kind ~= nil)
    if AetherSkins_Clouds then AetherSkins_Clouds(kind) end
end
-- ==========================================
-- Clouds (user Dec 20 10:48-12:45; mocks mock/minimap_rain_clouds.py c7hd,
-- mock/minimap_sky_clouds.py). They pass behind the map but over its ring,
-- lit from the ring's side. Fair weather, day and night: fewer, softer
-- clouds of mixed sizes (small puffs, mm_cloud_puff, and big ones up to 5x,
-- mm_cloud_big), crossing the map in about a minute, colored by the time of
-- day. In rain, separate storm clouds take their place (Dec 30, below). None in
-- a sandstorm. Each shape is two coats: its shadow color, then its lit color
-- with the shading baked in (<file>_l1..4: lit from the map as seen from the
-- right, top, left and bottom quarters, each shown in its quarter), as in the
-- approved mock: lit toward the ring, blue-gray beyond, wisps see-through.
-- ==========================================
local CLOUD_SPAN = 1.6           -- the layer spans +-1.6 map radii (Dec 20: 1.6 -> 2.6 -> 3.0; Dec 21 02:47 "reduce horizontal cloud distance limit": 1.6, clouds end by ~1.33-1.43, none above/below)
local CLOUD_PAL = {   -- shadow side, lit side, alpha (the mock's colors)
    day = { { 0.62, 0.67, 0.78 }, { 1.0, 0.98, 0.94 }, 0.78 },
    dusk = { { 0.36, 0.26, 0.46 }, { 1.0, 0.64, 0.42 }, 0.80 },
    night = { { 0.06, 0.08, 0.15 }, { 0.34, 0.39, 0.50 }, 0.82 },
    dawn = { { 0.46, 0.38, 0.58 }, { 1.0, 0.75, 0.74 }, 0.78 },
    -- each storm cloud somewhere between two: its body, its light (Dec 30: slate read "uniformly gray"; navy, purple beside the mist)
    storm = { { { 0.030, 0.038, 0.058 }, { 0.085, 0.095, 0.120 } }, { { 0.60, 0.67, 0.78 }, { 0.90, 0.93, 0.97 } }, 0.94 },
}
-- file; periods of the art across the layer (u, v); its drift (u per second); v start.
-- The spans were set for a +-1.6 layer: CLOUD_K keeps the clouds' size on screen.
local CLOUD_K = CLOUD_SPAN / 1.6
-- fair-weather clouds cross the map in CLOUD_CROSS s (Dec 20 15:14 "slower": was 60)
-- (Dec 21 02:19 "clouds should move a bit faster": 120 -> 80 s a map width.)
local CLOUD_CROSS = 80
-- ... "'release' should be more varied": the fair-weather layers also wander
-- slowly up and down (wv: how far, in art periods; wt: one swing, s; wp: where
-- in it they start), so clouds come out from behind the map at new heights.
local DECKS = {
    puff = { file = "mm_cloud_puff", su = 0.6 * CLOUD_K, sv = 1.2 * CLOUD_K, sp = 0.6 * CLOUD_K / (CLOUD_SPAN * CLOUD_CROSS), v0 = 0.4, wv = 0.08, wt = 197, wp = 1.3 },
    -- (Dec 20: .36 x .72, was .12 x .24: three times the detail on screen)
    big = { file = "mm_cloud_big", su = 0.36 * CLOUD_K, sv = 0.72 * CLOUD_K, sp = 0.36 * CLOUD_K / (CLOUD_SPAN * CLOUD_CROSS), v0 = 0.71, u0 = 0.37, wv = 0.12, wt = 263, wp = 0 },
}
AetherSkins_CLOUD_DECKS, AetherSkins_CLOUD_PAL = DECKS, CLOUD_PAL
local clouds
local function Mix3(a, b, f) return { a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f, a[3] + (b[3] - a[3]) * f } end
local function MixPal(a, b, f) return { Mix3(a[1], b[1], f), Mix3(a[2], b[2], f), a[3] + (b[3] - a[3]) * f } end
-- the fair-weather colors now: day, night, or along dawn/dusk
function AetherSkins_CloudPalette()
    local kind, f = AetherSkins_Twilight()
    local P = CLOUD_PAL
    if kind == "dusk" then
        if f < 0.5 then return MixPal(P.day, P.dusk, f * 2) end
        return MixPal(P.dusk, P.night, (f - 0.5) * 2)
    elseif kind == "dawn" then
        if f < 0.5 then return MixPal(P.night, P.dawn, f * 2) end
        return MixPal(P.dawn, P.day, (f - 0.5) * 2)
    end
    return (state.day == false) and P.night or P.day
end
local function MakeClouds()
    local c = CreateFrame("Frame", "AetherSkinsClouds", Minimap)
    c:SetPoint("CENTER", Minimap, "CENTER")
    c:SetFrameLevel((Minimap:GetFrameLevel() or 1) + 4)     -- over the ring (+3), under the buttons
    c:EnableMouse(false)
    ours[c] = true
    c.slots = {}
    if not c.CreateMaskTexture then clouds = c; return end
    local ok = pcall(function()
        local function Mask(file)
            local m = c:CreateMaskTexture()
            m:SetTexture(MEDIA .. file, "CLAMPTOBLACKADDITIVE", "CLAMPTOBLACKADDITIVE")
            m:SetAllPoints(c)
            return m
        end
        -- the whole clouds near the map, their frayed version further out
        -- (Dec 20 18:44: they "dissipate, not fade out"; none above/below)
        local out, oute = Mask("mm_cloud_out"), Mask("mm_cloud_oute")
        -- the storm clouds' only mask: the map's face and the labels hide them.
        -- CLAMP: its clear edge carries on outward, so nothing cuts them off there
        c.faceMask = c:CreateMaskTexture()
        c.faceMask:SetTexture(MEDIA .. "mm_cloud_face", "CLAMP", "CLAMP")
        c.faceMask:SetAllPoints(c)
        local sec, sece = {}, {}
        for k = 1, 4 do sec[k] = Mask("mm_cloud_sec_" .. k); sece[k] = Mask("mm_cloud_sece_" .. k) end
        -- two slots: "b" (the big clouds, underneath) and "a" (the puffs)
        for si, name in ipairs({ "b", "a" }) do
            local slot = { shade = nil, lit = {} }
            local function L(sub, mask)
                local t = c:CreateTexture(nil, "ARTWORK", nil, sub)
                t:SetAllPoints(c); t:SetBlendMode("BLEND"); t:AddMaskTexture(mask)
                if t.SetSnapToPixelGrid then t:SetSnapToPixelGrid(false); t:SetTexelSnappingBias(0) end
                ours[t] = true
                return t
            end
            slot.shade = L(si * 2 - 2, out)
            for k = 1, 4 do slot.lit[k] = L(si * 2 - 1, sec[k]) end
            slot.fray = { shade = L(si * 2 - 2, oute), lit = {} }
            for k = 1, 4 do slot.fray.lit[k] = L(si * 2 - 1, sece[k]) end
            c.slots[name] = slot
        end
    end)
    if not ok then c.slots = {} end
    c:SetScript("OnUpdate", function(self, e)
        self.t = (self.t or 0) + e
        -- storm clouds move ~2 pixels a second: 12 steps a second look the same
        -- as every frame, for a fraction of the work (Dec 30)
        if self.storm then
            self.wait = (self.wait or 0) - e
            if self.strike then AetherSkins_StrikeUpdate(self, self.t) end    -- a flash needs every frame
            if self.wait > 0 then return end
            self.wait = 0.08
        end
        AetherSkins_CloudsUpdate(self, self.t)
    end)
    clouds = c
end
local function SetDeck(slot, deck)
    if slot.deck == deck then return end
    slot.deck = deck
    local function Set(t, file)
        if deck then t:SetTexture(MEDIA .. file, "REPEAT", "REPEAT"); t:Show() else t:Hide() end
    end
    Set(slot.shade, deck and deck.file)
    for k, t in ipairs(slot.lit) do Set(t, deck and (deck.file .. "_l" .. k)) end
    Set(slot.fray.shade, deck and (deck.file .. "_e"))
    for k, t in ipairs(slot.fray.lit) do Set(t, deck and (deck.file .. "_e_l" .. k)) end
end
-- Rain's clouds (user Dec 30 07:06 "b3 it is", mock/storm_clouds_v3.py). Each is
-- its own piece ("the circle of cloud visibility can be clearly seen ... have
-- clouds fade into view then dissipate"): it forms out of wisps to the right,
-- drifts behind the map, and thins and comes apart to the left, each at its own
-- place, so no edge is shared. Art: tools/gen_storm_clouds.py, 8 clouds (each
-- also mirrored) in 3 stages. Everything here is in map radii, y down.
--
-- Dec 30 16:28 ("C it is", mock/storm_lightning.py; "uniformly gray ... a bit of
-- lightning lighting up the clouds"): dark crowns with silver undersides, each
-- its own shade; every 10-25 s one flashes from inside, the clouds
-- round it catch the light on the near side, and often a bolt comes out of it.
-- AetherSkinsDB.minimapLightning (nil = on), /skins lightning, AetherHub.
local StormUpdate, StrikeEnd
do
    local V = 2 / 80                     -- a map width in 80 s, like the fair-weather clouds
    local GAP = 2.25 / V / 9             -- a new one every 10 s
    local SLOTS = 14                     -- more than are ever alive at once (~13)
    local SIZE, REACH = 1.95, 0.35       -- a cell's width; how much further out they may form and come apart
    local EX, EY = 0.40, 0.165           -- how far a cloud's art reaches from its middle, in cell widths
    local FILL = 1.55                    -- how soon they fill out: a body to be dark
    local LANES = { -0.30, 0.34, -0.62, 0.06, 0.60, -0.12, 0.46, -0.46, 0.20 }
    local MIRROR = { 3, 2, 1, 4 }        -- a mirrored cloud's right is its art's left
    local BODY, RIM, A, FAR = CLOUD_PAL.storm[1], CLOUD_PAL.storm[2], CLOUD_PAL.storm[3], { 0.45, 0.62, 0.95 }
    local PULSE = { { 0, 1, 0.07 }, { 0.15, 0.55, 0.06 }, { 0.34, 0.85, 0.20 } }    -- a flash, a dip, a second, a last long one: when, how bright, how long
    local floor, sqrt, max, min, abs, pi, exp, atan2 = math.floor, math.sqrt, math.max, math.min, math.abs, math.pi, math.exp, math.atan2
    local random = math.random
    local function Ease(v) v = min(1, max(0, v)); return v * v * (3 - 2 * v) end
    local function New(c, layer, sub, mode)
        local t = c:CreateTexture(nil, layer, nil, sub); t.on = false; t.a = -1
        t:SetBlendMode(mode); t:AddMaskTexture(c.faceMask); t:Hide()
        if t.SetSnapToPixelGrid then t:SetSnapToPixelGrid(false); t:SetTexelSnappingBias(0) end
        ours[t] = true
        return t
    end
    local function Fade(t, a)
        if a < 0.004 then
            if t.on then t.on = false; t:Hide() end
            return
        end
        if abs(t.a - a) > 0.002 then t.a = a; t:SetAlpha(min(1, a)) end
        if not t.on then t.on = true; t:Show() end
    end
    local function Cell(t, i, flip)      -- cell i of a 4 x 2 sheet
        local u, v = (i % 4) / 4, floor(i / 4) / 2
        if flip then t:SetTexCoord(u + 0.25, u, v, v + 0.5) else t:SetTexCoord(u, u + 0.25, v, v + 0.5) end
    end
    local function Mix(p, k) return p[1][1] + (p[2][1] - p[1][1]) * k, p[1][2] + (p[2][2] - p[1][2]) * k, p[1][3] + (p[2][3] - p[1][3]) * k end
    local function Dress(s, t)           -- this cloud's cell of the art, its shade, and its place in the stack
        Cell(t, s.cell, s.mirror)
        if t.k > 2 then return end
        t:SetDrawLayer("ARTWORK", -8 + 2 * (s.n % 8) + (t.k > 0 and 1 or 0))
        local r, g, b = Mix(t.k > 0 and RIM or BODY, s.tone)
        t:SetVertexColor(r, g, b, 1)
    end
    -- a coat (k 0: the dark body; 1, 2: its light, from the lower right, lower
    -- left; 3-6: a flash's light on it), made the first time it's needed
    local FILE = { [0] = "", "_r", "_l", "_n1", "_n2", "_n3", "_n4" }
    local function Coat(c, s, st, k, a)
        local i = st * 10 + k
        local t = s.coats[i]
        if not t then
            if a < 0.004 then return end
            t = New(c, k > 2 and "OVERLAY" or "ARTWORK", -8, k > 2 and "ADD" or "BLEND"); t.k = k
            t:SetTexture(MEDIA .. "mm_storm_" .. st .. FILE[k]); t:SetAllPoints(s.box)
            if k > 2 then t:SetVertexColor(FAR[1], FAR[2], FAR[3], 1) end
            s.coats[i] = t
            Dress(s, t)
        end
        Fade(t, a)
    end
    local function Rest(s)
        if not s.up then return end
        s.up = false
        for _, t in pairs(s.coats) do Fade(t, 0) end
    end
    local function Born(s, n)            -- cloud number n: its lane, size, shape, shade, where it forms and comes apart
        Rest(s)
        local y = LANES[n % 9 + 1] + 0.10 * (Rnd(n, 1) - 0.5)
        local ch = sqrt(1 - y * y)       -- the map's edge at that height
        s.n, s.y, s.size = n, y, SIZE * (0.95 + 0.4 * Rnd(n, 2))
        s.x0 = ch - 0.02 + (0.16 + REACH) * Rnd(n, 3)
        s.x1 = -(ch - 0.04 + REACH * 0.15 + (0.20 + REACH) * Rnd(n, 4))
        s.fi = 0.24 + 0.16 * Rnd(n, 5) + REACH * 0.25
        s.fo = 0.42 + 0.20 * Rnd(n, 6) + REACH * 0.4
        s.at = (n + 0.5 * Rnd(n, 8)) * GAP
        local shape = floor(Rnd(n, 7) * 16)
        s.cell, s.mirror, s.tone = shape % 8, shape >= 8, Rnd(n, 9)
        for _, t in pairs(s.coats) do Dress(s, t) end
    end

    -- Lightning. One strike at a time: c.strike is the cloud it's in, and c.sky
    -- its textures (the glow twice over, for its brightness, and the bolt).
    function StrikeEnd(c)
        c.strike = nil
        if c.sky then for _, t in ipairs(c.sky) do Fade(t, 0) end end
        for _, s in ipairs(c.clouds or {}) do
            for _, t in pairs(s.coats) do if t.k > 2 then Fade(t, 0) end end
        end
    end
    local function Room(R)               -- how far the screen goes left and right of the map's middle, in map radii
        local x, w = Minimap:GetCenter(), UIParent:GetWidth()
        local k = (UIParent:GetEffectiveScale() or 1) / (Minimap:GetEffectiveScale() or 1)
        if not (x and w and w > 0) then return 9, 9 end
        return x / R, (w * k - x) / R
    end
    local function Strike(c, t, R)
        -- in a well-formed cloud, at an end of it that's clear of the map and on the screen
        -- (a map in the screen's corner has little room on its outer side)
        local s, best, left, room, roomL, roomR = nil, 0, nil, nil, Room(R)
        for _, q in ipairs(c.clouds) do
            if q.up and q.w0 + q.w1 > 0.5 then
                for e = 1, 2 do
                    local x = q.x + (e == 1 and -0.16 or 0.14) * q.w
                    local free, d = (x < 0 and roomL or roomR) - abs(x), sqrt(x * x + q.y1 * q.y1)
                    if d > 1.06 and d < 1.6 and free > 0.12 then
                        local v = 3 + q.w0 * 2 + q.w1 + 2 * min(free, 0.6) - abs(d - 1.3) + 1.2 * random()
                        if v > best then s, best, left, room = q, v, e == 1, free end
                    end
                end
            end
        end
        if not s then c.nextStrike = t + 1; return end
        c.nextStrike = t + 10 + 15 * random()
        if not c.sky then
            c.sky = {}
            for i = 1, 4 do c.sky[i] = New(c, "OVERLAY", 1, "ADD") end
            c.sky[5] = New(c, "OVERLAY", 3, "BLEND"); c.sky[5]:SetTexture(MEDIA .. "mm_storm_bolts")
        end
        c.strike, c.struck = s, t
        c.fx, c.fy = s.x + (left and -0.16 or 0.14) * s.w, s.y1
        for i = 1, 4 do
            local g = c.sky[i]
            g:SetTexture(MEDIA .. "mm_storm_f" .. ((left ~= s.mirror) and 1 or 2) .. "_" .. (i > 2 and 1 or 0))
            Cell(g, s.cell, s.mirror); g:ClearAllPoints(); g:SetAllPoints(s.box)
        end
        local down, side = c.fy < 0.25, c.fx > 0 and 1 or -1
        c.bolt = random() < 0.7 and room > (down and 0.2 or 0.55)
        if c.bolt then                   -- down out of the cloud; from a low one, up and outward
            local b = c.sky[5]
            Cell(b, down and random(0, 4) or random(5, 7), (down and random() < 0.5) or (not down and side < 0))
            local x, y = c.fx, c.fy + 0.02
            if down then y = y + 0.38 else x = x + 0.28 * side; y = y - 0.22 end
            b:ClearAllPoints(); b:SetSize(R, R); b:SetPoint("CENTER", c, "CENTER", x * R, -y * R)
        end
    end
    function AetherSkins_StrikeUpdate(c, t)
        local s, u, e = c.strike, t - c.struck, 0
        if u > 1.25 or not s.up then StrikeEnd(c); return end
        for _, p in ipairs(PULSE) do
            local d = u - p[1]
            if d >= 0 then e = max(e, p[2] * min(1, d / 0.025) * exp(-max(0, d - 0.025) / p[3])) end
        end
        for i = 1, 4 do Fade(c.sky[i], 0.825 * e * (i > 2 and s.w1 + 0.5 * s.w2 or s.w0)) end
        Fade(c.sky[5], c.bolt and u < 0.62 and 1.4 * e or 0)
        for _, q in ipairs(c.clouds) do
            if q.up and q ~= s then      -- the others: more the nearer, on the side toward it
                local dx, dy = q.x - c.fx, q.y1 - c.fy
                local f = 0.55 * e * exp(-(dx * dx + dy * dy) / 0.5625)
                local an = atan2(-dy, dx)
                for k = 1, 4 do
                    local d = abs((an - (k - 1) * pi / 2 + pi) % (2 * pi) - pi)
                    local a, m = f * max(0, 1 - d / (pi / 2)), 2 + (q.mirror and MIRROR[k] or k)
                    Coat(c, q, 0, m, a * q.w0); Coat(c, q, 1, m, a * (q.w1 + 0.5 * q.w2))
                end
            end
        end
    end

    function StormUpdate(c, t, R)
        if not c.storm then
            if c.strike then StrikeEnd(c) end
            if c.clouds then for _, s in ipairs(c.clouds) do Rest(s) end end
            return
        end
        if not c.faceMask then return end
        if not c.clouds then
            c.clouds = {}
            for i = 1, SLOTS do
                local box = CreateFrame("Frame", nil, c); box:EnableMouse(false); ours[box] = true
                c.clouds[i] = { box = box, coats = {} }
            end
        end
        local come, clock = Ease((t - c.stormStart) / 6), t               -- as the rain starts, they come in over 6 s
        t = t + c.stormSeed
        local now = floor(t / GAP)
        for n = now - SLOTS + 1, now do
            local s = c.clouds[n % SLOTS + 1]
            if s.n ~= n then Born(s, n) end
            local x = s.x0 - V * (t - s.at)
            local going = Ease((x - s.x1) / s.fo)                         -- 1 whole, 0 gone
            local w = s.size * (1 + 0.10 * (1 - going))
            local y = s.y - 0.03 * (1 - going)
            local fx_, fy = abs(x) + EX * w, abs(y) + EY * w
            if x > s.x0 or x < s.x1 or fx_ * fx_ + fy * fy < 0.98 then    -- not there, or all behind the map
                Rest(s)
            else
                s.up = true
                s.box:SetPoint("CENTER", c, "CENTER", x * R, -y * R)
                local px = w * R
                if s.px ~= px then s.px = px; s.box:SetSize(px, px / 2) end
                -- wisps first, then thinning, then whole, and back again
                local p = 3 * min(1, FILL * min(Ease((s.x0 - x) / s.fi), going))
                local w0, w1, w2 = max(0, p - 2), max(0, 1 - abs(p - 2)), min(p, max(0, 2 - p))
                s.x, s.y1, s.w, s.w0, s.w1, s.w2 = x, y, w, w0, w1, w2
                -- lit from below and a little from the map's side, turning as it passes behind
                local r = Ease(0.5 - x / 0.4)
                if s.mirror then r = 1 - r end
                for st = 0, 2 do
                    local ws = come * ((st == 0 and w0) or (st == 1 and w1) or w2)
                    Coat(c, s, st, 0, A * ws); Coat(c, s, st, 1, ws * r); Coat(c, s, st, 2, ws * (1 - r))
                end
            end
        end
        if not c.strike and clock >= c.nextStrike and AetherSkins_Lightning() then Strike(c, clock, R) end
    end
    function AetherSkins_Lightning(on)
        if on ~= nil then
            AetherSkinsDB = AetherSkinsDB or {}
            if on then AetherSkinsDB.minimapLightning = nil else AetherSkinsDB.minimapLightning = false end
            if clouds and clouds.strike and not on then StrikeEnd(clouds) end
        end
        return not AetherSkinsDB or AetherSkinsDB.minimapLightning ~= false
    end
end
-- which decks show for the weather: fair (puffs + big), or none
function AetherSkins_CloudDecks(kind)
    if kind == "rain" or kind == "sand" then return nil, nil end    -- rain has its own (StormUpdate)
    return DECKS.puff, DECKS.big
end
function AetherSkins_Clouds(kind)
    if not ring then return end
    if not clouds then MakeClouds() end
    local on = GlowOn()
    clouds:SetShown(on)
    local a, b = AetherSkins_CloudDecks(kind)
    local storm = on and kind == "rain"
    if storm and not clouds.storm then
        clouds.stormStart, clouds.stormSeed = clouds.t or 0, math.random(0, 9999)    -- different clouds each rain
        clouds.nextStrike = clouds.stormStart + 7 + 5 * math.random()                -- the first soon after they're in
    end
    clouds.storm = storm
    if clouds.slots.a then SetDeck(clouds.slots.a, on and a or nil); SetDeck(clouds.slots.b, on and b or nil) end
    AetherSkins_CloudsUpdate(clouds, clouds.t or 0)   -- colored and placed before they're first drawn
end
function AetherSkins_CloudsUpdate(c, t)
    local R = (Minimap:GetWidth() or 140) / 2
    c:SetSize(2 * CLOUD_SPAN * R, 2 * CLOUD_SPAN * R)
    StormUpdate(c, t, R)
    if c.storm then return end
    local pal = AetherSkins_CloudPalette()
    local sh, lit, A = pal[1], pal[2], pal[3]
    for _, slot in pairs(c.slots) do
        local d = slot.deck
        if d then
            -- u0 % 1: tiled, kept in SetTexCoord's range (Dec 21)
            local u0, v0 = ((d.u0 or 0) + t * d.sp) % 1, d.v0 + (d.wv or 0) * math.sin(2 * math.pi * t / (d.wt or 1) + (d.wp or 0))
            for _, set in ipairs({ slot, slot.fray }) do
                set.shade:SetTexCoord(u0, u0 + d.su, v0, v0 + d.sv)
                set.shade:SetVertexColor(sh[1], sh[2], sh[3], 1); set.shade:SetAlpha(A)
                for _, L in ipairs(set.lit) do
                    L:SetTexCoord(u0, u0 + d.su, v0, v0 + d.sv)
                    L:SetVertexColor(lit[1], lit[2], lit[3], 1); L:SetAlpha(0.95)
                end
            end
        end
    end
end
function AetherSkins_MinimapGlow(on)
    if on ~= nil then
        AetherSkinsDB = AetherSkinsDB or {}
        if on then AetherSkinsDB.minimapGlow = nil else AetherSkinsDB.minimapGlow = false end
    end
    AetherSkins_GlowState(nil)
    -- the ring is light only with the glow on: re-dress it
    if AetherSkins_TwilightDirty then AetherSkins_TwilightDirty() end
    if AetherSkins_UpdateTwilight then AetherSkins_UpdateTwilight() end
    return GlowOn()
end

local function CheckDay(instant)
    local day = IsDay()
    if day ~= state.day then ShowState(day, instant) end
end
AetherSkins_CheckDayNow = CheckDay

local function GameTimeText()
    local h, m = GetGameTime()
    if GetCVarBool and GetCVarBool("timeMgrUseMilitaryTime") then return string.format("%02d:%02d", h, m) end
    local suffix = h < 12 and " AM" or " PM"
    local hh = h % 12; if hh == 0 then hh = 12 end
    return string.format("%d:%02d%s", hh, m, suffix)
end

local function MakeSunButton()
    local b = CreateFrame("Button", "AetherSkinsDayNight", Minimap)
    b:SetFrameStrata("MEDIUM")
    b:SetFrameLevel((Minimap:GetFrameLevel() or 1) + 9)
    -- look A (Nov 30 17:04): navy with a gold rim, like the ring's gold lines
    local disc = b:CreateTexture(nil, "BACKGROUND"); disc:SetAllPoints(); disc:SetTexture(MEDIA .. "btn_disc_gold")
    local icon = b:CreateTexture(nil, "ARTWORK")
    icon:SetPoint("CENTER"); icon:SetSize(1, 1)
    b:SetScript("OnSizeChanged", function(self, w) icon:SetSize(w * 0.75, w * 0.75) end)
    local hl = b:CreateTexture(nil, "HIGHLIGHT"); hl:SetAllPoints(); hl:SetTexture(MEDIA .. "btn_disc_gold")
    hl:SetBlendMode("ADD"); hl:SetAlpha(0.3)
    b.icon = icon
    -- dawn/dusk: the other icon, cross-fading with this one (Dec 2)
    local alt = b:CreateTexture(nil, "ARTWORK", nil, 1)
    alt:SetPoint("CENTER"); alt:SetSize(1, 1); alt:Hide()
    b:HookScript("OnSizeChanged", function(self, w) alt:SetSize(w * 0.75, w * 0.75) end)
    b.alt = alt
    -- weather badge (Dec 2): a cloud, flake or dust badge at the lower right
    local wx = b:CreateTexture(nil, "OVERLAY", nil, 2)
    wx:SetSize(1, 1); wx:Hide()
    b:HookScript("OnSizeChanged", function(self, w)
        wx:SetSize(w * 0.76, w * 0.76); wx:ClearAllPoints(); wx:SetPoint("CENTER", self, "CENTER", w * 0.36, -w * 0.32)
    end)
    b.wx = wx
    b:RegisterForClicks("LeftButtonUp")
    b:SetScript("OnClick", function()
        GameTooltip:Hide()
        if ToggleCalendar then ToggleCalendar()
        elseif Calendar_Toggle then Calendar_Toggle() end
    end)
    b:SetScript("OnEnter", function(self)
        GameTooltip:SetOwner(self, "ANCHOR_LEFT")
        GameTooltip:AddLine(IsDay() and "Day" or "Night", 1, 1, 1)
        GameTooltip:AddLine("Game time " .. GameTimeText(), 0.8, 0.8, 0.8)
        if ToggleCalendar or Calendar_Toggle then GameTooltip:AddLine("Click: calendar", 0.6, 0.6, 0.6) end
        GameTooltip:Show()
    end)
    b:SetScript("OnLeave", function() GameTooltip:Hide() end)
    for _, r in ipairs(Regions(b)) do ours[r] = true end
    ours[b] = true
    return b
end

-- Forever's own day/night icon sits on the ring at the top-right (about
-- 1 o'clock, a little higher than ours). It's found by where it is, never by
-- guessing its name: something button-sized whose center is on the ring
-- (0.8-1.35 map radii out) between 20 and 85 degrees (3 o'clock = 0, 12 = 90).
-- Frames and loose textures are both checked, a few levels deep under the
-- minimap and its cluster. The zone bar's buttons sit further out and aren't
-- touched; nor are protected frames or other addons' minimap buttons.
local ARC = { 20, 85 }; local DIST = { 0.8, 1.35 }; local AIM = { 57, 1.08 }
local function IsOtherAddonsButton(f)
    local n = f.GetName and f:GetName() or ""
    return n:find("^LibDBIcon") or (n:find("^Aether") and not n:find("^AetherSkins"))
end
local function Spot(obj)
    -- where obj's center is, in degrees and map radii from the minimap's center
    local mx, my = Minimap:GetCenter(); local cx, cy = obj:GetCenter()
    if not (mx and cx) then return end
    local s = obj:GetEffectiveScale() / Minimap:GetEffectiveScale()
    local dx, dy = cx * s - mx, cy * s - my
    local R = Radius()
    local w, h = obj:GetSize(); w, h = (w or 0) * s, (h or 0) * s
    return math.deg(math.atan2(dy, dx)), math.sqrt(dx * dx + dy * dy) / R, w / R, h / R
end
local function Candidate(obj)
    if ours[obj] or not obj.GetCenter or not obj:IsShown() then return end
    if obj.IsProtected and obj:IsProtected() then return end
    if obj.GetName and IsOtherAddonsButton(obj) then return end
    local ang, dist, w, h = Spot(obj)
    if not ang then return end
    if ang >= ARC[1] and ang <= ARC[2] and dist >= DIST[1] and dist <= DIST[2]
        and w > 0.15 and w < 0.8 and h > 0.15 and h < 0.8 then
        return math.abs(ang - AIM[1]) / 40 + math.abs(dist - AIM[2])   -- how far from the expected spot
    end
end
local function Scan(frame, depth, best)
    if not frame or depth > 3 then return best end
    if frame.GetRegions then
        for _, r in ipairs(Regions(frame)) do
            if r.GetObjectType and r:GetObjectType() == "Texture" then
                local score = Candidate(r)
                if score and (not best.score or score < best.score) then best.obj, best.score = r, score end
            end
        end
    end
    if frame.GetChildren then
        for _, f in ipairs(Children(frame)) do
            local score = Candidate(f)
            if score and (not best.score or score < best.score) then best.obj, best.score = f, score end
            if not ours[f] then Scan(f, depth + 1, best) end
        end
    end
    return best
end
local function FindDayNightIcon()
    if not Minimap:GetCenter() then return end
    local best = { }
    local named = Obj(_G.GameTimeFrame)
    if named and Candidate(named) then return named end      -- Blizzard's classic sun/moon, if it's on the ring
    for _, p in ipairs({ Minimap, Obj(_G.MinimapCluster) or false, Obj(_G.MinimapBackdrop) or false }) do
        if p then Scan(p, 1, best) end
    end
    return best.obj
end
-- for /skins debug: everything near the ring's top-right, with where it is
local function NearTopRight()
    local out = {}
    local function Look(frame, depth)
        if not frame or depth > 3 then return end
        if not frame.GetChildren then return end
        for _, f in ipairs(Children(frame)) do
            if not ours[f] and f.GetCenter then
                local ang, dist = Spot(f)
                if ang and ang > 0 and ang < 110 and dist > 0.6 and dist < 1.9 then
                    out[#out + 1] = string.format("%s (%d deg, %.2fR%s)", Name(f), ang, dist, f:IsShown() and "" or ", hidden")
                end
                Look(f, depth + 1)
            end
        end
    end
    for _, p in ipairs({ Minimap, Obj(_G.MinimapCluster) or false, Obj(_G.MinimapBackdrop) or false }) do
        if p then Look(p, 1) end
    end
    return out
end

-- Zone name + clock. Layout 3 (user, Nov 24): under the minimap come
-- AetherCoords' coordinates pill (just under the bottom chevron), then a navy
-- pill with the zone name and the clock. Blizzard's own zone button and clock
-- are moved into it, so they keep working (click the clock for the stopwatch,
-- hover the zone for its tooltip). The top bar's art stays hidden.
local function GoldZoneText(fs)
    if not fs or fs.aetherGold then return end
    fs.aetherGold = true
    local busy = false
    local function Fix(self, r, g, b)
        if busy or not r or (issecretvalue and (issecretvalue(r) or issecretvalue(g) or issecretvalue(b))) then return end
        if r > 0.6 and g > r * 0.72 and g < r * 0.93 and b < 0.3 * r then
            busy = true; self:SetTextColor(GOLD[1] * r, GOLD[2] * r, GOLD[3]); busy = false
        end
    end
    hooksecurefunc(fs, "SetTextColor", Fix)
    Fix(fs, fs:GetTextColor())
    pcall(function()
        local _, size, flags = fs:GetFont()
        if size then fs:SetFont(FontFile("SemiBold"), size, flags or "") end
    end)
end

local cluster, zoneButton, clock, indicator, zonePill, placing
local PILL_H, PILL_PAD, PILL_GAP = 20, 10, 5      -- pill height, end padding, gap under the coordinates
local function TextWidth(fs, fallback)
    local ok, w = pcall(function() return fs:GetStringWidth() end)
    return (ok and w and w > 0) and w or fallback
end
-- Re-anchored Blizzard frames go back to Blizzard's spot when its minimap
-- re-lays itself out; put them back in the pill when that happens.
local function Keep(frame)
    if not frame or frame.aetherKept then return end
    frame.aetherKept = true
    hooksecurefunc(frame, "SetPoint", function()
        if placing or not zonePill then return end
        C_Timer.After(0, function() if AetherSkins_PlaceZonePill then AetherSkins_PlaceZonePill() end end)
    end)
end
function AetherSkins_PlaceZonePill()
    if not zonePill or placing then return end
    placing = true
    local ok, err = pcall(function()
        zonePill:ClearAllPoints()
        local mini = AetherCoords_MiniUnderMap and AetherCoords_MiniUnderMap()
        if mini then
            zonePill:SetPoint("TOP", mini, "BOTTOM", 0, -PILL_GAP)
            found.zonePill = "under the coordinates"
        else   -- no coordinates pill there: take its spot, just under the bottom chevron
            zonePill:SetPoint("TOP", Minimap, "BOTTOM", 0, -(Radius() * AetherSkins_CHEV_REACH + 2))
            found.zonePill = "under the minimap"
        end
        -- contents: the zone name on the left, the clock on the right
        local zw = math.min(TextWidth(zoneText, 80), 130)
        local width = PILL_PAD + zw + PILL_PAD
        if zoneButton then
            zoneButton:ClearAllPoints()
            zoneButton:SetPoint("LEFT", zonePill, "LEFT", PILL_PAD - 2, 0)
            zoneButton:SetSize(zw + 4, 14)
        end
        if clock and clock:IsShown() then
            local cw = TextWidth(_G.TimeManagerClockTicker, clock:GetWidth() or 40)
            clock:ClearAllPoints()
            clock:SetPoint("RIGHT", zonePill, "RIGHT", -(PILL_PAD - 2), 0)
            clock:SetSize(cw + 4, 16)
            width = width + 12 + cw
        end
        zonePill:SetSize(width, PILL_H)
        -- the mail / crafting-order indicator hung under the tracking button,
        -- which is now on the ring: it sits just left of the pill instead
        if indicator then
            indicator:ClearAllPoints()
            indicator:SetPoint("RIGHT", zonePill, "LEFT", -3, 0)
        end
        local env = indicator and indicator.MailFrame and indicator.MailFrame.aetherEnvelope
            or (_G.MiniMapMailFrame and _G.MiniMapMailFrame.aetherEnvelope)
        if env then env:ClearAllPoints(); env:SetPoint("RIGHT", zonePill, "LEFT", -4, 0) end
        local lv = zoneButton and zoneButton:GetFrameLevel() or 2
        if clock then lv = math.min(lv, clock:GetFrameLevel() or lv) end
        zonePill:SetFrameLevel(math.max(0, lv - 1))
    end)
    placing = false
    if not ok then found.zonePill = "error: " .. tostring(err) end
    if AetherSkins_ArmorUpdate then pcall(AetherSkins_ArmorUpdate) end
end

-- The tracking magnifier on the ring, across from the sun (top-left): Blizzard's
-- own button (its menu and clicks unchanged), its art hidden, our navy disc
-- and a flat magnifier in Aether Blue on top. Mouse goes through ours to it.
local TRACK_AT = { -SUN_AT[1], SUN_AT[2] }
local tracking, trackBtn, trackDeco
PlaceTracking = function()
    if not tracking then return end
    placing = true
    local R = Radius(); local d = SUN_SIZE * R
    tracking:ClearAllPoints()
    tracking:SetPoint("CENTER", Minimap, "CENTER", TRACK_AT[1] * R, TRACK_AT[2] * R)
    tracking:SetSize(d, d)
    if trackBtn ~= tracking then trackBtn:ClearAllPoints(); trackBtn:SetAllPoints(tracking) end
    placing = false
end
local function MoveTracking()
    tracking = (cluster and Obj(cluster.Tracking)) or Obj(_G.MiniMapTracking)
    if not tracking then found.track = "none found"; return end
    trackBtn = Obj(tracking.Button) or Obj(_G.MiniMapTrackingButton) or tracking
    HideTextures(tracking); if trackBtn ~= tracking then HideTextures(trackBtn) end
    if tracking.SetFrameStrata then tracking:SetFrameStrata("MEDIUM") end
    tracking:SetFrameLevel((Minimap:GetFrameLevel() or 1) + 9)
    if trackBtn ~= tracking then trackBtn:SetFrameLevel((Minimap:GetFrameLevel() or 1) + 10) end
    trackDeco = CreateFrame("Frame", "AetherSkinsTracking", tracking)
    trackDeco:SetAllPoints(tracking); trackDeco:EnableMouse(false)
    trackDeco:SetFrameLevel((Minimap:GetFrameLevel() or 1) + 11)
    local disc = trackDeco:CreateTexture(nil, "BACKGROUND"); disc:SetAllPoints(); disc:SetTexture(MEDIA .. "btn_disc_gold")
    local icon = trackDeco:CreateTexture(nil, "ARTWORK"); icon:SetTexture(MEDIA .. "ico_track")
    icon:SetVertexColor(GOLD[1], GOLD[2], GOLD[3], 1); icon:SetPoint("CENTER")   -- gold magnifier (look A)
    local hl = trackDeco:CreateTexture(nil, "OVERLAY"); hl:SetAllPoints(); hl:SetTexture(MEDIA .. "btn_disc_gold")
    hl:SetBlendMode("ADD"); hl:SetAlpha(0)
    trackDeco:SetScript("OnSizeChanged", function(_, w) icon:SetSize(w * 0.68, w * 0.68) end)
    trackBtn:HookScript("OnEnter", function() hl:SetAlpha(0.3) end)
    trackBtn:HookScript("OnLeave", function() hl:SetAlpha(0) end)
    ours[trackDeco] = true; ours[disc] = true; ours[icon] = true; ours[hl] = true
    trackDeco.icon = icon
    hooksecurefunc(tracking, "SetPoint", function()
        if not placing then C_Timer.After(0, PlaceTracking) end
    end)
    PlaceTracking()
    found.track = Name(tracking)
end

-- Forever's own coordinates under the minimap (the game option "Player
-- Minimap Coordinates"): AetherCoords' pill replaces them. /fstack showed the
-- frame: MinimapCluster.MinimapContainer.PlayerCoords (with .CoordText). It's
-- hidden by name; any other text near the minimap that reads as a pair of
-- numbers ("26.8, 77.0") is hidden too, in case the name differs.
local function IsCoordText(fs)
    if not fs.GetText then return false end
    local ok, t = pcall(fs.GetText, fs)
    -- Forever hides some text from addons (Midnight's "secret" values, in
    -- instances and combat): reading one is an error, so skip it (user's
    -- /skins debug error, Nov 25).
    if not ok or (issecretvalue and issecretvalue(t)) or type(t) ~= "string" then return false end
    t = t:gsub("|c%x%x%x%x%x%x%x%x", ""):gsub("|r", "")
    return t:match("^%s*%(?%s*%d+%.?%d*%s*[,/ ]%s*%d+%.?%d*%s*%)?%s*$") ~= nil
end
local function HideCoordText(frame, depth)
    if not frame or depth > 4 or ours[frame] then return end
    if frame.GetRegions then
        for _, r in ipairs(Regions(frame)) do
            if not ours[r] and r.GetObjectType and r:GetObjectType() == "FontString" and IsCoordText(r) then
                if not hidden[r] then found.coords = (found.coords and found.coords .. ", " or "") .. Name(r) end
                HideRegion(r)
            end
        end
    end
    if frame.GetChildren then
        for _, c in ipairs(Children(frame)) do HideCoordText(c, depth + 1) end
    end
end
local function HideForeverCoords()
    local box = cluster and Obj(cluster.MinimapContainer)
    local pc = box and Obj(box.PlayerCoords)
    if pc then
        if not hidden[pc] then found.coords = (found.coords and found.coords .. ", " or "") .. Name(pc) end
        HideRegion(pc)
        if not pc.aetherHidden and pc.Hide then
            pc.aetherHidden = true
            pc:Hide()
            hooksecurefunc(pc, "Show", function(self) self:Hide() end)
        end
    end
    for _, p in ipairs({ Minimap, cluster or false, Obj(_G.MinimapBackdrop) or false }) do
        if p then HideCoordText(p, 1) end
    end
end
-- for /skins debug: coordinate-like text anywhere on screen, with its frame
local function CoordTextAnywhere()
    local out = {}
    local function Look(frame, depth)
        if not frame or depth > 4 or ours[frame] then return end
        if frame.GetRegions then
            for _, r in ipairs(Regions(frame)) do
                if r.GetObjectType and r:GetObjectType() == "FontString" and IsCoordText(r) then
                    out[#out + 1] = Name(r) .. (hidden[r] and " (hidden)" or "")
                end
            end
        end
        if frame.GetChildren then for _, c in ipairs(Children(frame)) do Look(c, depth + 1) end end
    end
    Look(UIParent, 1)
    return out
end

local function SkinTopBar()
    cluster = Obj(_G.MinimapCluster)
    local bar = (cluster and Obj(cluster.BorderTop)) or Obj(_G.MinimapBorderTop)
    zoneButton = (cluster and Obj(cluster.ZoneTextButton)) or Obj(_G.MinimapZoneTextButton)
    zoneText = Obj(_G.MinimapZoneText) or (zoneButton and Obj(zoneButton.Text))
    if bar then
        if bar.GetObjectType and bar:GetObjectType() == "Texture" then HideRegion(bar) else HideTextures(bar) end
    end
    found.bar = bar and Name(bar) or "none"
    if zoneButton then HideTextures(zoneButton) end
    clock = Obj(_G.TimeManagerClockButton)
    if clock then
        for _, r in ipairs(Regions(clock)) do
            if r:GetObjectType() == "Texture" and r ~= clock:GetHighlightTexture() then HideRegion(r) end
        end
    end
    indicator = cluster and Obj(cluster.IndicatorFrame)
    GoldZoneText(zoneText)
    -- the calendar button and the addon compartment ("1"): hidden. Our sun
    -- opens the calendar; AetherHub's ring button opens the Hub.
    local cal = Obj(_G.GameTimeFrame)
    if cal then HideRegion(cal) end
    local comp = Obj(_G.AddonCompartmentFrame)
    if comp then HideRegion(comp) end
    found.hidTop = (cal and "calendar " or "") .. (comp and "addon compartment" or "")
    -- the pill
    zonePill = CreateFrame("Frame", "AetherSkinsZonePill", (zoneButton and zoneButton:GetParent()) or cluster or UIParent)
    ours[zonePill] = true
    zonePill:EnableMouse(false)
    local p = Pill(zonePill, "BACKGROUND", GOLD)
    zonePill:SetScript("OnSizeChanged", function() p:Place(zonePill, 0, 0) end)
    zonePill:SetSize(120, PILL_H); p:Place(zonePill, 0, 0)
    Keep(zoneButton); Keep(clock); Keep(indicator)
    -- the mail icon (user, Nov 30 08:12, look A1; blue edge 08:16): our flat navy
    -- envelope instead of Blizzard's, a little bigger, just left of the
    -- pill. It lives on Blizzard's mail frame, so it shows only with mail.
    local mail = (indicator and Obj(indicator.MailFrame)) or Obj(_G.MiniMapMailFrame)
    if mail and not mail.aetherEnvelope then
        for _, r in ipairs(Regions(mail)) do
            if r:GetObjectType() == "Texture" then HideRegion(r); if r.Hide then r:Hide() end end
        end
        local env = mail:CreateTexture(nil, "OVERLAY")
        env:SetTexture(MEDIA .. "mail_flat")
        env:SetTexCoord(72 / 512, 440 / 512, 4 / 256, 252 / 256)   -- mail_flat.tga is 512x256 (Nov 30: blue, sharp for the fly-in)
        env:SetSize(30, 20)
        env:SetPoint("RIGHT", zonePill, "LEFT", -4, 0)
        mail.aetherEnvelope = env
        found.mail = Name(mail)
    end
    if zoneText and zoneText.SetText then hooksecurefunc(zoneText, "SetText", function() AetherSkins_PlaceZonePill() end) end
    AetherSkins_PlaceZonePill()
    C_Timer.After(1, AetherSkins_PlaceZonePill)          -- the bar may still be laying out at login
    -- the tracking magnifier goes onto the ring
    pcall(MoveTracking)
    found.pill = (zoneButton and Name(zoneButton) or "no zone button") .. (clock and (" + " .. Name(clock)) or "")
end

local function InstallMinimap()
    if ring or not Minimap then return end
    -- 1) Blizzard's ring art
    HideTextures(Minimap)
    if _G.MinimapBackdrop then HideTextures(MinimapBackdrop) end
    for _, n in ipairs({ "MinimapBorder", "MinimapCompassTexture", "MinimapNorthTag" }) do
        if _G[n] then HideRegion(_G[n]) end
    end
    HideRegion(Minimap.MinimapCompassTexture)
    -- 2) Our ring: plain underneath, the lit one (day or night) on top
    ring = CreateFrame("Frame", "AetherSkinsMinimapRing", Minimap)
    ring:SetPoint("CENTER")
    ring:SetFrameLevel((Minimap:GetFrameLevel() or 1) + 3)
    ring:EnableMouse(false)
    ours[ring] = true
    ring.plain = ring:CreateTexture(nil, "ARTWORK", nil, 0); ring.plain:SetAllPoints(); ring.plain:SetTexture(MEDIA .. "ring_plain")
    ring.lit = ring:CreateTexture(nil, "ARTWORK", nil, 1); ring.lit:SetAllPoints()
    ours[ring.plain] = true; ours[ring.lit] = true
    ring.chevrons = {}
    -- 3D gold chevrons (bevel ridge), lit from the top-right like the ring: one
    -- baked texture per direction, so the light stays put (no rotation).
    for _, c in ipairs({}) do   -- no chevrons since Dec 1 18:29 (was 12, 3, 9; 6 went Dec 1 17:45)
        local dark = ring:CreateTexture(nil, "OVERLAY", nil, 0); dark:SetTexture(MEDIA .. "win_chev_dark")
        dark:SetVertexColor(0.04, 0.045, 0.055, 1)
        local gold = ring:CreateTexture(nil, "OVERLAY", nil, 1); gold:SetTexture(MEDIA .. "chev3d_" .. c[4])
        if c[3] ~= 0 then dark:SetRotation(c[3]) end
        ours[dark] = true; ours[gold] = true
        ring.chevrons[#ring.chevrons + 1] = { dx = c[1], dy = c[2], dark = dark, gold = gold, dir = c[4] }
    end
    -- (the crossed flame swords, navy shield and smoke at 12 o'clock, Dec 1-4:
    -- gone, user Dec 20 12:50 "Let's get rid of the shield and swords".)
    -- Glow around the map (user, Dec 1 06:58-07:08)
    pcall(AetherSkins_MakeGlow, ring)
    -- 3) Day/night button: ours in place of Forever's
    sunButton = MakeSunButton()
    Layout()
    local function ReplaceIcon()
        if found.daynightFrame then return true end
        local icon = FindDayNightIcon()
        if icon then HideRegion(icon); found.daynightFrame = icon; found.daynight = Name(icon); return true end
        found.daynight = "none found"
    end
    -- the minimap's buttons may not be in place yet right at login: try again shortly
    if not ReplaceIcon() then C_Timer.After(2, ReplaceIcon); C_Timer.After(6, ReplaceIcon) end
    -- 4) Zone + clock pill under the coordinates; magnifier onto the ring;
    --    calendar and addon compartment hidden
    local ok, err = pcall(SkinTopBar)
    if not ok then found.pill = "error: " .. tostring(err) end
    -- 5) Forever's own coordinates text (it may only get its text a moment after login)
    HideForeverCoords(); C_Timer.After(2, HideForeverCoords); C_Timer.After(6, HideForeverCoords)
    -- keep it all in step
    hooksecurefunc(Minimap, "SetSize", Layout)
    Minimap:HookScript("OnSizeChanged", Layout)
    _G.AetherSkins_RingActive = true
    if AetherHub_RefreshMinimapButton then pcall(AetherHub_RefreshMinimapButton) end
    if AetherCoords_RefreshMini then pcall(AetherCoords_RefreshMini) end   -- coordinates go just under the ring
    CheckDay(true)
    C_Timer.NewTicker(15, function() CheckDay(false); HideForeverCoords(); Rehide(); AetherSkins_PlaceZonePill() end)
end

-- ------------------------------------------
-- Wiring and commands
-- ------------------------------------------
local f = CreateFrame("Frame")
f:RegisterEvent("PLAYER_LOGIN")
f:RegisterEvent("PLAYER_ENTERING_WORLD")
f:RegisterEvent("ZONE_CHANGED_NEW_AREA")
f:SetScript("OnEvent", function(_, event)
    if event == "PLAYER_LOGIN" then
        db = AetherSkinsDB
        -- window grips show more now, never bigger text: old scales go once (Dec 7)
        local P3 = AetherSkins_Windows and AetherSkins_Windows.P3
        if P3 and P3.RetireScales then pcall(P3.RetireScales) end
        if db.minimap == nil then db.minimap = true end
        if db.minimap then
            local ok, err = pcall(InstallMinimap)
            if not ok then Print("couldn't restyle the minimap: " .. tostring(err)) end
        end
    elseif ring then
        Rehide()
    end
end)

SLASH_AETHERSKINS1 = "/skins"
SLASH_AETHERSKINS2 = "/aetherskins"
SlashCmdList["AETHERSKINS"] = function(msg)
    local cmd = strlower(strtrim(msg or ""))
    if cmd == "minimap" or cmd == "minimap on" or cmd == "minimap off" then
        if cmd == "minimap" then db.minimap = not db.minimap else db.minimap = (cmd == "minimap on") end
        Print("minimap look " .. (db.minimap and "on" or "off") .. ". Type /reload to see the change.")
    elseif cmd == "windows" or cmd == "windows on" or cmd == "windows off" then
        local on = db.windows ~= false
        if cmd == "windows" then on = not on else on = (cmd == "windows on") end
        db.windows = on
        Print("windows look " .. (on and "on" or "off") .. ". Type /reload to see the change.")
    elseif cmd == "tree" then
        local W = AetherSkins_Windows
        local name, n
        if W then name, n = W.TreeUnderMouse() end
        if name then
            Print("saved the structure of " .. name .. " (" .. n .. " lines). In AetherHub: Help & Debug > tick Show developer tools at the bottom > open Reports, memory, window dump, learned data > Show Window Dump.")
        else
            Print("point at a Blizzard window first, then type /skins tree.")
        end
    elseif cmd == "this" then
        local W = AetherSkins_Windows
        local f = W and W.Enabled() and W.SkinUnderMouse()
        Print(f and ("styled " .. (f:GetName() or "that window") .. ".") or "no Blizzard window under the mouse (or windows look is off).")
    elseif cmd == "sizes" then
        -- every window the grip resized back to its normal size
        db.scale = nil
        local W = AetherSkins_Windows
        if W and W.P3 and W.P3.ResetScales then pcall(W.P3.ResetScales) end
        Print("every window back to its normal size.")
    elseif cmd == "mail fly" or cmd == "mail glow" then
        -- try the mail animations (Hub: Window Look)
        local ok = (cmd == "mail fly") and AetherSkins_MailFly and AetherSkins_MailFly()
            or (cmd == "mail glow") and AetherSkins_MailRemind and AetherSkins_MailRemind(true)
        if not ok then Print("can't play that right now (minimap look off, or one is playing).") end
    elseif cmd == "mail fly on" or cmd == "mail fly off" then
        db.mailFly = (cmd == "mail fly on")
        Print("mail fly-in " .. (db.mailFly and "on" or "off") .. ".")
    elseif cmd == "mail remind on" or cmd == "mail remind off" then
        db.mailRemind = (cmd == "mail remind on")
        Print("mail reminder every 20 minutes " .. (db.mailRemind and "on" or "off") .. ".")
    elseif cmd == "tooltip" or cmd == "tooltip on" or cmd == "tooltip off" then
        local on = AetherSkins_TooltipLook and AetherSkins_TooltipLook()
        if cmd == "tooltip" then on = not on else on = (cmd == "tooltip on") end
        if AetherSkins_TooltipLook then AetherSkins_TooltipLook(on) end
        print(PREFIX .. "tooltips in the Aether look: " .. (on and "on" or "off"))
    elseif cmd == "glow" or cmd == "glow on" or cmd == "glow off" then
        local on = AetherSkins_MinimapGlow()
        if cmd == "glow" then on = not on else on = (cmd == "glow on") end
        AetherSkins_MinimapGlow(on)
        Print("glow around the minimap (gold by day, white by night): " .. (on and "on" or "off"))
    elseif cmd == "defaults" then
        db.minimap, db.windows = true, true
        db.mailFly, db.mailRemind, db.tooltipLook, db.minimapGlow, db.minimapWeather, db.minimapLightning = nil, nil, nil, nil, nil, nil
        db.armorFigure, db.armorAlways = nil, nil
        if AetherSkins_Breath then AetherSkins_Breath(true) end
        if AetherSkins_ArmorUpdate then AetherSkins_ArmorUpdate() end
        forced = nil; AetherSkins_Light = "auto"; CheckDay(false)
        Print("settings back to their defaults. Type /reload to see the change.")
    elseif cmd == "rain" or cmd == "snow" or cmd == "sand" then
        AetherSkins_PreviewWeather(cmd)
        Print("showing " .. (cmd == "sand" and "a sandstorm" or cmd) .. " for 30 seconds.")
    elseif cmd == "weather" or cmd == "weather on" or cmd == "weather off" then
        local on = WeatherOn()
        if cmd == "weather" then on = not on else on = (cmd == "weather on") end
        AetherSkins_MinimapWeather(on)
        Print("weather on the minimap (rain, snow, sandstorms): " .. (on and "on" or "off"))
    elseif cmd == "lightning" or cmd == "lightning on" or cmd == "lightning off" then
        local on = AetherSkins_Lightning()
        if cmd == "lightning" then on = not on else on = (cmd == "lightning on") end
        AetherSkins_Lightning(on)
        Print("lightning in the rain clouds: " .. (on and "on" or "off") .. (on and ". /skins rain shows some." or ""))
    elseif cmd == "armor" or cmd == "armor on" or cmd == "armor off" then
        local on = AetherSkins_ArmorFigure()
        if cmd == "armor" then on = not on else on = (cmd == "armor on") end
        AetherSkins_ArmorFigure(on)
        Print("armor figure by the minimap: " .. (on and "on" or "off (Blizzard's is back)"))
    elseif cmd == "breath" or cmd == "breath on" or cmd == "breath off" then
        local on = AetherSkins_Breath()
        if cmd == "breath" then on = not on else on = (cmd == "breath on") end
        AetherSkins_Breath(on)
        Print("breath as a bubble: " .. (on and "on" or "off (Blizzard's bar is back)"))
    elseif cmd == "breath test" then
        local shown, why = AetherSkins_BreathTest()
        Print(shown and "running out of breath in 19 seconds." or why)
    elseif cmd == "armor always" or cmd == "armor damaged" then
        AetherSkins_ArmorFigure(nil, cmd == "armor always")
        Print("armor figure shown " .. (cmd == "armor always" and "all the time" or "only when something needs repair"))
    elseif cmd == "armor test" then
        AetherSkins_ArmorTest()
        Print("showing some damage on the armor figure for 20 seconds.")
    elseif cmd == "armor debug" then
        Print(AetherSkins_ArmorDebug())
    elseif cmd == "dawn" or cmd == "dusk" then
        AetherSkins_PreviewTwilight(cmd)
        Print("playing " .. cmd .. " in 20 seconds (in game it takes an hour, from " .. (cmd == "dawn" and "5:00 to 6:00" or "20:30 to 21:30") .. ").")
    elseif cmd == "day" or cmd == "night" or cmd == "auto" then
        forced = (cmd ~= "auto") and cmd or nil
        AetherSkins_Light = cmd     -- AetherHub reads it for its Sun or moon choice
        CheckDay(false)
        local day, src = IsDay()
        Print((day and "day" or "night") .. " (" .. src .. ")")
    elseif cmd == "debug" then
        local day, src = IsDay()
        Print(string.format("minimap %s, %.0f wide; ring %s", db.minimap and "on" or "off", Minimap:GetWidth() or 0, ring and "shown" or "not made"))
        Print("now: " .. (day and "day" or "night") .. " (" .. src .. "), game time " .. GameTimeText())
        Print("day/night icon replaced: " .. tostring(found.daynight))
        local near = NearTopRight()
        Print("near the ring's top-right: " .. (#near > 0 and table.concat(near, ", ") or "nothing"))
        Print("zone bar art: " .. tostring(found.bar) .. "; zone pill holds " .. tostring(found.pill) .. ", " .. tostring(found.zonePill))
        Print("tracking (magnifier on the ring): " .. tostring(found.track) .. "; hidden at the top: " .. tostring(found.hidTop))
        Print("Forever's coordinates hidden: " .. tostring(found.coords or "none found"))
        local ct = CoordTextAnywhere()
        Print("coordinate text on screen: " .. (#ct > 0 and table.concat(ct, ", ") or "none"))
        Print("hidden (" .. #hiddenNames .. "): " .. table.concat(hiddenNames, ", "))
        local kids = {}
        for _, p in ipairs({ Minimap, Obj(_G.MinimapCluster) or false }) do
            if p then for _, c in ipairs(Children(p)) do if not ours[c] then kids[#kids + 1] = Name(c) end end end
        end
        Print("other minimap frames: " .. table.concat(kids, ", "))
        if AetherSkins_Windows then AetherSkins_Windows.Debug(Print) end
    else
        Print("the Aether look for the minimap and Blizzard's windows.")
        print("  /skins minimap       turn the minimap look on or off (then /reload)")
        print("  /skins glow          the glow around the minimap, on or off")
        print("  /skins windows       turn the windows look on or off (then /reload)")
        print("  /skins this          style the Blizzard window under your mouse, if it was missed")
        print("  /skins tree          save the structure of the window under your mouse (for its next restyle)")
        print("  /skins day | night   preview the day or night light; /skins auto follows the game again")
        print("  /skins dawn | dusk   play a dawn or dusk in 20 seconds")
        print("  /skins weather [on|off]   rain, snow and sandstorms on the minimap; /skins rain | snow | sand shows one for 30 s")
        print("  /skins lightning [on|off]   lightning in the rain clouds")
        print("  /skins armor [on|off]     the armor figure left of the pills; /skins armor always | damaged; /skins armor test")
        print("  /skins breath [on|off]    your breath as a bubble; /skins breath test shows it for 19 s")
        print("  /skins debug         what was found and hidden (send this if something looks off)")
    end
end

AetherSkins_API = { IsDay = IsDay, Layout = Layout, Found = found }
