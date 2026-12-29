-- AetherSkins: your breath as a bubble.
--
-- You're sinking, looking up (user, Dec 28 11:02-11:12; L1 of
-- mock/breath_lookup.py): the sun is above, your bubbles shrink away to it,
-- lots at first and fewer as you run out, and the ring round the rim is the
-- air left. The light fades, a skull comes out of the dark, and it all turns
-- blood red. In the last 10 seconds the number blinks once a second, and the
-- skull is brighter each time it's gone. (1.30.0's bubble flooded from below.)
-- The game shows fatigue and Feign Death on the same bar, so those get a
-- rounded Aether bar there.
-- Art: AetherHub/Media/br_*.tga (tools/gen_breath_art.py).
--
-- The game's own bars (MirrorTimerContainer) are only made see-through:
-- nothing is written to them. Ours sits where they do and follows their place
-- and size in Edit Mode; while Edit Mode is open, theirs show so you can drag
-- them. Nothing runs unless one of them is up.

local MEDIA = "Interface\\AddOns\\AetherHub\\Media\\"
local CLAMP = "CLAMPTOBLACKADDITIVE"
local R, SPAN = 31, 1.4                  -- the bubble's radius in UI units; its art reaches 1.4 radii
local HW, EDGE = 106, 8                  -- the bar's half width; how far its edge art goes past the edge
local LOW_FROM, LOW_TO = 0.27, 0.18      -- turns red between these shares of what you had
local TEST_FAST, TEST_SLOW = 6, 13       -- /skins breath test: 60 to 13 in 6 seconds, then as long as it says
local BLINK = 10                         -- the number blinks under this many seconds
local MIN_FRAME = 1 / 90                 -- drawn no more often than this
local sin, cos, floor, max, min = math.sin, math.cos, math.floor, math.max, math.min

local AIR, BLOOD = { 0.50, 0.86, 1 }, { 1, 0.34, 0.28 }
local DEEP, DEEP_LOW = { 0.015, 0.16, 0.36 }, { 0.055, 0.012, 0.03 }
local LIGHT, LIGHT_LOW = { 0.02, 0.56, 0.84 }, { 0.42, 0.05, 0.05 }
local SUN, SUN_LOW = { 0.80, 1, 1 }, { 1, 0.50, 0.40 }
local WHITE, WARM = { 1, 1, 1 }, { 1, 0.36, 0.32 }
local BONE, BONE_LOW = { 0.30, 0.62, 0.80 }, { 0.90, 0.47, 0.44 }
local RING, RING_LOW = { 0.62, 0.94, 1 }, { 1, 0.36, 0.30 }
local LIQUID, LIQUID_LOW = { 0.08, 0.50, 0.70 }, { 0.62, 0.08, 0.11 }
local LINE, LINE_LOW = { 0.30, 0.56, 0.80 }, { 0.95, 0.16, 0.12 }

local active = {}                        -- BREATH, EXHAUSTION, FEIGNDEATH -> its view, while up or fading
local views = {}
local bars = {}                          -- the names seen besides BREATH, top to bottom
local holder, editing, unreadable = nil, false, false

local function Secret(v) return issecretvalue ~= nil and issecretvalue(v) end
local function On() return not (AetherSkinsDB and AetherSkinsDB.breath == false) end
-- A tint also sets the opacity, so it's always given.
local function Color(t, a, b, k, alpha)
    t:SetVertexColor(a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k, a[3] + (b[3] - a[3]) * k, alpha or 1)
end

-- The game's bars: see-through while ours stand in for them.
local function Theirs()
    local c = _G.MirrorTimerContainer
    if not (c and c.mirrorTimers) then return end
    local a = (On() and not editing and not unreadable) and 0 or 1
    for _, bar in ipairs(c.mirrorTimers) do bar:SetAlpha(a) end
end

local function Tex(f, file, layer, sub, add, tiled)
    local t = f:CreateTexture(nil, layer, nil, sub)
    if tiled then t:SetTexture(MEDIA .. file, "REPEAT", "CLAMP") else t:SetTexture(MEDIA .. file) end
    if add then t:SetBlendMode("ADD") end
    if t.SetSnapToPixelGrid then t:SetSnapToPixelGrid(false); t:SetTexelSnappingBias(0) end
    return t
end
local function Mask(f, file, ...)
    local m = f:CreateMaskTexture()
    m:SetTexture(MEDIA .. file, CLAMP, CLAMP)
    for i = 1, select("#", ...) do (select(i, ...)):AddMaskTexture(m) end
    return m
end
local function Words(f, size)
    local s = f:CreateFontString(nil, "OVERLAY")
    s:SetFont(MEDIA .. "Fonts\\FiraSans-SemiBold.ttf", size, "")
    s:SetShadowColor(0, 0.01, 0.03, 0.9); s:SetShadowOffset(1, -1)
    s:SetTextColor(1, 1, 1)
    return s
end
local function View(w, h)
    local v = CreateFrame("Frame", nil, holder)
    v:SetSize(w, h)
    v:EnableMouse(false)
    v:SetClampedToScreen(true)
    v.top = CreateFrame("Frame", nil, v)         -- the words, over all the art
    v.top:SetAllPoints(v)
    v.top:SetFrameLevel(v:GetFrameLevel() + 2)
    v:Hide()
    return v
end

-- ---------- the bubble
local SUN_X, SUN_Y = -0.24, 0.36         -- where the sun is, in radii from the middle; the bubbles all go there
local N, SEGS = 72, 48                   -- bubbles; pieces of the ring
-- How bright each light is on a full breath, and once you're deep: a full
-- breath used to glare in dark water (user, Dec 29: C of mock/breath_dim.py).
local LIT = { sun = { 0.30, 0.45 }, light = { 0.38, 0.38 }, rays = { 0.32, 0.24 }, glow = { 0.35, 1 }, mist = { 0.40, 0.90 } }
local function Lit(what, k) local a = LIT[what]; return a[1] + (a[2] - a[1]) * k end
local NEAR = 0.30                        -- the first part of a bubble's way is in front of the skull
local function Smooth(a, b, x)           -- 0 at a, 1 at b, eased; a may be the higher
    local t = min(1, max(0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)
end
-- Every bubble's own way: the same ones each time. Direction, distance out,
-- start, speed, size, look.
local SWIM = {}
do
    local seed = 71
    local function Rnd() seed = (seed * 16807) % 2147483647; return seed / 2147483647 end
    for _ = 1, 9 do Rnd() end
    for i = 1, N do
        local a, r = Rnd() * 6.2832, 0.35 + 0.80 * Rnd()
        SWIM[i] = { x = cos(a) * r - SUN_X * 0.5, y = sin(a) * r - 0.30, p = Rnd(), v = 0.13 + 0.09 * Rnd(),
            s = (2.2 + 7.6 * Rnd() ^ 2.2) * 2.4, look = floor(Rnd() * 4), w = a * 3 }
    end
end
-- Which picture a bubble wears: 1 close and out of focus, 2 close, 3 past the
-- skull, 4 past it and small. Only touched when it changes.
local function Wear(b, d, kind)
    b.worn = kind
    local x = d.look * 0.25
    if kind == 4 then b:SetTexture(MEDIA .. "br_blobs_s"); b:SetTexCoord(x, x + 0.25, 0, 1)
    else
        b:SetTexture(MEDIA .. "br_blobs")
        if kind == 1 then b:SetTexCoord(x, x + 0.25, 0.5, 1) else b:SetTexCoord(x, x + 0.25, 0, 0.5) end
    end
    if kind <= 2 then b:SetDrawLayer("ARTWORK", 3) else b:SetDrawLayer("BORDER", 2) end
end

local function DrawBubble(v, share, low, t)
    local k = Smooth(0, 0.85, 1 - share)         -- how deep you are
    -- in the last seconds the number goes and comes: 0 it's there, 1 it's
    -- gone (only on the way down: coming up, the seconds fly by)
    local blink = 0
    if v.left < BLINK and v.down then blink = Smooth(0.45, 0.85, 0.5 - 0.5 * cos(6.28318 * v.left)) end

    Color(v.glow, AIR, BLOOD, low, Lit("glow", k)); Color(v.glass, AIR, BLOOD, low, 0.62)
    local d = 1 - 0.55 * k
    v.deep:SetVertexColor((DEEP[1] + (DEEP_LOW[1] - DEEP[1]) * low) * d, (DEEP[2] + (DEEP_LOW[2] - DEEP[2]) * low) * d, (DEEP[3] + (DEEP_LOW[3] - DEEP[3]) * low) * d, 1)
    Color(v.light, LIGHT, LIGHT_LOW, low, Lit("light", k))
    local z = 5.2 * R * (0.95 - 0.45 * k)
    v.light:SetSize(z, z)
    local ray = Lit("rays", k)
    Color(v.rays, LIGHT, LIGHT_LOW, low, ray); Color(v.rays2, LIGHT, LIGHT_LOW, low, ray)
    v.rays:SetRotation((t * 0.05) % 6.28318); v.rays2:SetRotation((-t * 0.035) % 6.28318)
    Color(v.sun, SUN, SUN_LOW, low, Lit("sun", k))
    z = 8 * R * 0.30 * (1 - 0.62 * k) * (1 + 0.02 * sin(t * 1.7))
    v.sun:SetSize(z, z)

    -- the clouds of tiny ones
    local haze = Lit("mist", k)
    for i, m in ipairs(v.mist) do
        local p = (t * 0.13 + i / 3) % 1
        local q = 1.9 / (1 + 4.2 * p)
        local a = Smooth(0, 0.75, share) * min(1, p * 5) * min(1, (1 - p) * 3) * haze
        m:SetPoint("CENTER", v, "CENTER", (SUN_X - SUN_X * 0.5 * q) * R, (SUN_Y - 0.30 * q) * R)
        m:SetSize(1.9 * R * q, 1.9 * R * q)
        Color(m, WHITE, WARM, low, a)
    end
    -- the bubbles: all of them on a full breath, the last couple at the end
    local tr, tg, tb = 1, 1 + (WARM[2] - 1) * low, 1 + (WARM[3] - 1) * low
    for i, b in ipairs(v.swim) do
        local on = (share * 1.02 + 0.05 - i / N) * 12.5
        local s = SWIM[i]
        local p = (s.p + t * s.v) % 1
        local q = 1.9 / (1 + 4.2 * p)
        local x, y = SUN_X + s.x * q, SUN_Y + s.y * q
        if on <= 0 or x * x + y * y > 1.6 then
            if b.up then b.up = false; b:Hide() end
        else
            local size = s.s * (q / 1.9) ^ 0.85
            local kind = p < 0.13 and s.s > 7.2 and 1 or p < NEAR and 2 or size > 5 and 3 or 4
            if kind ~= b.worn then Wear(b, s, kind) end
            b:SetPoint("CENTER", v, "CENTER", (x + 0.015 * sin(t * 2.2 + s.w)) * R, y * R)
            b:SetSize(size, size)
            b:SetVertexColor(tr, tg, tb, min(1, on) * min(1, p * 9) * min(1, (1 - p) * 4) * (kind == 1 and 0.75 or 1))
            if not b.up then b.up = true; b:Show() end
        end
    end

    -- the skull, and in the last seconds its jaw
    local show = Smooth(0.60, 0.14, share) * (0.66 + 0.34 * blink)
    v.skull:SetShown(show > 0); v.eyes:SetShown(show > 0)
    if show > 0 then
        z = 60 * (1 + 0.03 * sin(t * 0.6))
        v.skull:SetSize(z, z)
        v.skull:SetPoint("CENTER", v, "CENTER", 0.6 * sin(t * 0.9), 1.5)      -- the eyes follow it
        Color(v.skull, BONE, BONE_LOW, low, show)
        local jaw = floor(7 * Smooth(0.13, 0.02, share) + 0.5)
        if jaw ~= v.jaw then
            v.jaw = jaw
            local cx, cy = (jaw % 4) * 0.25, floor(jaw / 4) * 0.5
            v.skull:SetTexCoord(cx, cx + 0.25, cy, cy + 0.5)
        end
        v.eyes:SetVertexColor(1, 1, 1, Smooth(0.20, 0.08, share) * (0.8 + 0.2 * sin(t * 7)))
    end

    -- the ring: from the top, clockwise, the air left
    local lit = share * SEGS
    if low ~= v.ringLow then v.ringLow = low; v.lit = nil end
    if not v.lit or math.abs(lit - v.lit) > 0.02 then
        v.lit = lit
        for i, g in ipairs(v.segs) do
            local a = min(1, max(0, lit - i + 1))
            if a ~= g.a or not g.low or g.low ~= low then g.a, g.low = a, low; Color(g, RING, RING_LOW, low, a * 0.95) end
        end
    end

    -- the words: the number moves down off the skull's face, "Breath" goes
    local down = Smooth(0.62, 0.42, share)
    if down ~= v.slid then v.slid = down; v.time:SetPoint("CENTER", v, "CENTER", 0, -1 - 14.5 * down) end
    v.time:SetAlpha(1 - blink); v.name:SetAlpha(1 - Smooth(0.62, 0.50, share))
end

local function MakeBubble()
    local v = View(2 * R * SPAN, 2 * R * SPAN)
    v.glow = Tex(v, "br_glow", "BACKGROUND", 0, true); v.glow:SetAllPoints(v)
    v.deep = Tex(v, "br_deep", "BACKGROUND", 1); v.deep:SetAllPoints(v)
    v.light = Tex(v, "br_light", "BACKGROUND", 2, true)
    v.rays = Tex(v, "br_rays", "BACKGROUND", 3, true); v.rays2 = Tex(v, "br_rays", "BACKGROUND", 3, true)
    v.sun = Tex(v, "br_sun", "BACKGROUND", 4, true)
    v.rays:SetSize(3.2 * R, 3.2 * R); v.rays2:SetSize(3.2 * R, 3.2 * R)
    for _, t in ipairs({ v.light, v.rays, v.rays2, v.sun }) do t:SetPoint("CENTER", v, "CENTER", SUN_X * R, SUN_Y * R) end
    v.skull = Tex(v, "br_skull", "ARTWORK", 0); v.eyes = Tex(v, "br_eyes", "ARTWORK", 1, true); v.eyes:SetAllPoints(v.skull)
    local m = Mask(v, "br_mask", v.light, v.rays, v.rays2, v.sun, v.skull, v.eyes)
    m:SetAllPoints(v)
    v.mist, v.swim, v.segs = {}, {}, {}
    for i = 1, 3 do
        local t = Tex(v, "br_mist", "BORDER", 1); t:AddMaskTexture(m)
        t:SetTexCoord(i == 2 and 1 or 0, i == 2 and 0 or 1, i == 3 and 1 or 0, i == 3 and 0 or 1)      -- turned over, so they differ
        v.mist[i] = t
    end
    for i = 1, N do
        local t = Tex(v, "br_blobs", "BORDER", 2); t:AddMaskTexture(m); t:Hide(); t.up = false
        v.swim[i] = t
    end
    v.glass = Tex(v, "br_glass", "OVERLAY", 1, true); v.glass:SetAllPoints(v)
    v.shine = Tex(v, "br_shine", "OVERLAY", 2, true); v.shine:SetAllPoints(v); v.shine:SetVertexColor(1, 1, 1, 0.45)
    v.ring = Tex(v, "br_ring", "OVERLAY", 3); v.ring:SetAllPoints(v)
    for i = 1, SEGS do
        local t, a = Tex(v, "br_seg", "OVERLAY", 4), (i - 0.5) / SEGS * 6.28318
        t:SetSize(12, 12)
        t:SetPoint("CENTER", v, "CENTER", 1.065 * R * sin(a), 1.065 * R * cos(a))
        t:SetRotation(-a)
        v.segs[i] = t
    end
    v.time = Words(v.top, 16); v.time:SetPoint("CENTER", v, "CENTER", 0, -1)
    v.name = Words(v.top, 8.5); v.name:SetPoint("CENTER", v, "CENTER", 0, -13)
    v.name:SetTextColor(0.8, 0.9, 0.97)
    v.Draw = DrawBubble
    return v
end

-- ---------- the bar (fatigue, Feign Death)
local function DrawBar(v, share, low, t)
    Color(v.fill, LIQUID, LIQUID_LOW, low); Color(v.edge, AIR, BLOOD, low)
    Color(v.line, LINE, LINE_LOW, low * (0.5 + 0.3 * sin(t * 5)))
    local a = (t * 0.03) % 1
    v.fill:SetTexCoord(a, a + 1, 0, 1)
    v.edge:SetPoint("RIGHT", v, "CENTER", -HW + 2 * HW * share + EDGE, 13 * sin(t * 0.7))   -- its mask moves with it
    v.fill:SetShown(share > 0); v.edge:SetShown(share > 0)
end

local function MakeBar()
    local v = View(230, 28.75)
    v.back = Tex(v, "br_tube_back", "BACKGROUND", 0); v.back:SetAllPoints(v)
    v.fill = Tex(v, "br_tube_fill", "BORDER", 0, false, true); v.fill:SetSize(2 * HW, 17); v.fill:SetPoint("CENTER")
    v.edge = Tex(v, "br_tube_edge", "ARTWORK", 0, true); v.edge:SetSize(2 * HW + 2 * EDGE, 68)
    Mask(v, "br_tube_mask", v.fill, v.edge):SetAllPoints(v)
    Mask(v, "br_tube_edgemask", v.fill):SetAllPoints(v.edge)
    v.shine = Tex(v, "br_tube_shine", "OVERLAY", 0, true); v.shine:SetAllPoints(v)
    v.line = Tex(v, "br_tube_line", "OVERLAY", 1); v.line:SetAllPoints(v)
    v.name = Words(v.top, 10.5); v.name:SetPoint("LEFT", v, "CENTER", -HW + 9, 0)
    v.time = Words(v.top, 10.5); v.time:SetPoint("RIGHT", v, "CENTER", HW - 9, 0)
    v.Draw = DrawBar
    return v
end

-- ---------- which are up, and where
-- Ours hangs where the game's bars hang (Edit Mode's spot), not on them: with
-- none of theirs up, their frame has no size, and the game doesn't draw what
-- hangs on it (user, Dec 28 11:31: "the bubble never appeared").
local function Arrange()
    local theirs = _G.MirrorTimerContainer
    local p, rel, rp, x, y0
    if theirs then p, rel, rp, x, y0 = theirs:GetPoint(1) end
    holder:SetScale(theirs and theirs:GetScale() or 1)
    holder:ClearAllPoints()
    if p then holder:SetPoint(p, rel or UIParent, rp or p, x or 0, y0 or 0)
    else holder:SetPoint("TOP", UIParent, "TOP", 0, -100) end
    local y = -9                                 -- the middle of the game's first bar
    local b = active.BREATH
    if b then b:ClearAllPoints(); b:SetPoint("CENTER", holder, "TOP", 0, y); y = y - R - 16 end
    for _, name in ipairs(bars) do
        local v = active[name]
        if v then v:ClearAllPoints(); v:SetPoint("CENTER", holder, "TOP", 0, y); y = y - 22 end
    end
end

local function Drop(name)
    local v = active[name]
    if not v then return end
    active[name] = nil
    v:Hide()
    if not next(active) then holder:Hide() end
end

local function Start(name, most, label, test)
    if not On() or editing or (unreadable and not test) or Secret(name) or Secret(most) then return end
    if type(most) ~= "number" or most <= 0 then return end
    local v = views[name]
    if not v then
        if name == "BREATH" then v = MakeBubble() else v = MakeBar(); bars[#bars + 1] = name end
        views[name] = v
    end
    if not active[name] then v.fade, v.clock, v.t = 0, nil, v.t or 0; v:SetAlpha(0) end
    v.most, v.ending, v.test, v.silent = most, false, test and 0 or nil, 0
    v.share, v.left, v.down = v.share or 1, v.left or most / 1000, true
    v.due = MIN_FRAME                                -- draw the first one at once
    v.name:SetText(label or "")
    active[name] = v
    Arrange()
    v:Show(); holder:Show()
end

local function Stop(name)
    local v = not Secret(name) and active[name]
    if v then v.ending = true end                -- fades out where it was
end

-- Time left in ms, or nil when the game won't say. Hidden from addons: the
-- game's own bars take over until a reload. Nothing for a whole second: that
-- timer is over (1.31.1; it used to count as hidden, so one leftover timer
-- at login switched the bubble off, and the test with it).
local function Left(name, v, elapsed)
    if v.test then
        v.test = v.test + elapsed
        if v.test >= TEST_FAST + TEST_SLOW then v.ending = true end
        if v.test < TEST_FAST then return v.most - (v.most - TEST_SLOW * 1000) * v.test / TEST_FAST end
        return max(0, (TEST_FAST + TEST_SLOW - v.test) * 1000)
    end
    local ms = GetMirrorTimerProgress(name)
    if Secret(ms) then unreadable = true; return nil end
    v.silent = ms and 0 or v.silent + elapsed
    if v.silent > 1 then v.ending = true end
    return ms
end

local function Update(_, elapsed)
    for name, v in pairs(active) do
        if not v.ending then
            local ms = Left(name, v, elapsed)
            if ms then
                v.share = min(1, max(0, ms / v.most))
                local left = max(0, ms / 1000)
                if left ~= v.left then v.down = left < v.left; v.left = left end
                local s = max(0, floor(ms / 1000 + 0.5))
                if s ~= v.clock then
                    v.clock = s
                    v.time:SetFormattedText("%d:%02d", floor(s / 60), s % 60)
                end
            end
        end
        v.fade = min(1, max(0, v.fade + (v.ending and -elapsed / 0.5 or elapsed / 0.3)))
        if (v.ending and v.fade == 0) or (unreadable and not v.test) then
            Drop(name)
        else
            v:SetAlpha(v.fade)
            v.t = v.t + elapsed
            local k = min(1, max(0, (LOW_FROM - v.share) / (LOW_FROM - LOW_TO)))
            v.due = v.due + elapsed
            if v.due >= MIN_FRAME then
                v.due = 0
                v:Draw(v.share, k * k * (3 - 2 * k), v.t)
            end
        end
    end
    if unreadable then Theirs() end
end

-- Already underwater when we load (a /reload, a loading screen).
local function Scan()
    if not GetMirrorTimerInfo then return end
    for i = 1, 3 do
        local name, _, most, _, _, label = GetMirrorTimerInfo(i)
        -- the game can still list one that's over: it has no time left to tell
        if name and not Secret(name) and name ~= "UNKNOWN" then
            local ms = GetMirrorTimerProgress(name)
            if Secret(ms) or ms then Start(name, most, label) end
        end
    end
end

local function Clear() for name in pairs(views) do Drop(name) end end

local f = CreateFrame("Frame")
f:RegisterEvent("PLAYER_LOGIN")
f:RegisterEvent("PLAYER_ENTERING_WORLD")
f:RegisterEvent("MIRROR_TIMER_START")
f:RegisterEvent("MIRROR_TIMER_STOP")
f:SetScript("OnEvent", function(_, event, name, _, most, _, _, label)
    if event == "PLAYER_LOGIN" then
        holder = CreateFrame("Frame", nil, UIParent)
        holder:SetSize(206, 32)
        holder:EnableMouse(false)
        holder:Hide()
        holder:SetPoint("TOP", UIParent, "TOP", 0, -100)       -- Arrange puts it in its place
        holder:SetScript("OnUpdate", Update)
        if EventRegistry and EventRegistry.RegisterCallback then
            EventRegistry:RegisterCallback("EditMode.Enter", function() editing = true; Clear(); Theirs() end, f)
            EventRegistry:RegisterCallback("EditMode.Exit", function() editing = false; Theirs(); Scan() end, f)
        end
        Theirs()
    elseif not holder then return
    elseif event == "PLAYER_ENTERING_WORLD" then
        Clear(); Scan()
    elseif event == "MIRROR_TIMER_START" then
        Start(name, most, label)
    else
        Stop(name)
    end
end)

-- The Hub's switch and /skins breath: returns whether it's on; pass true or
-- false to set it. Takes effect at once, even underwater.
function AetherSkins_Breath(on)
    if on ~= nil then
        if on then AetherSkinsDB.breath = nil else AetherSkinsDB.breath = false end
        if holder then Clear(); Theirs(); Scan() end
    end
    return On()
end

-- /skins breath test: a full breath in 19 seconds, the last 13 in real time.
-- Returns true, or false and why not. It needs nothing from the game, so it
-- runs even when the real time is hidden.
function AetherSkins_BreathTest()
    if not holder then return false, "Aether is still loading. Try again in a moment." end
    if not On() then return false, "the bubble is switched off. /skins breath on turns it on." end
    if editing then return false, "Edit Mode is open. Close it and try again." end
    if active.BREATH and not active.BREATH.test then return false, "you're underwater: the real one is up." end
    Drop("BREATH")                                -- a test still running starts over
    Start("BREATH", 60000, _G.BREATH_LABEL or "Breath", true)
    return active.BREATH ~= nil, "it didn't start. Please report this one."
end
