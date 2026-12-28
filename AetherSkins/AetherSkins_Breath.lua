-- AetherSkins: your breath as one big bubble.
--
-- (User, Dec 28 02:57-03:15: "hi-res, maybe something with bubbles"; picked C
-- of mock/breath_bar.py.) It starts full of air, and dark water rises inside
-- until it floods; blood red when little is left. The game shows fatigue and
-- Feign Death on the same bar, so those get a rounded Aether bar there.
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
local TEST = 12                          -- /skins breath test: seconds from full to empty
local sin, floor, sqrt, max, min = math.sin, math.floor, math.sqrt, math.max, math.min

local AIR, BLOOD = { 0.50, 0.86, 1 }, { 1, 0.34, 0.28 }
local BACK, BACK_LOW = { 0.10, 0.30, 0.38 }, { 0.30, 0.06, 0.06 }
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
-- Small bubbles rising through the water: across (-1 to 1), start, radius, speed.
local RISE = {
    { -0.83, 0.02, 0.9, 0.36 }, { 0.17, 0.41, 1.1, 0.44 }, { 0.60, 0.77, 0.8, 0.52 }, { -0.41, 0.23, 2.3, 0.33 },
    { 0.88, 0.58, 1.0, 0.41 }, { -0.12, 0.90, 1.5, 0.38 }, { 0.36, 0.13, 0.9, 0.57 }, { -0.64, 0.66, 1.8, 0.31 },
    { 0.05, 0.31, 0.8, 0.49 }, { 0.72, 0.36, 2.0, 0.35 }, { -0.28, 0.52, 1.0, 0.55 }, { -0.93, 0.80, 1.3, 0.42 },
    { 0.47, 0.96, 1.4, 0.40 }, { -0.52, 0.08, 0.9, 0.47 },
}

local function DrawBubble(v, share, low, t)
    Color(v.glow, AIR, BLOOD, low); Color(v.glass, AIR, BLOOD, low); Color(v.back, BACK, BACK_LOW, low)
    Color(v.wave, AIR, BLOOD, low); Color(v.far, AIR, BLOOD, low, 0.35)
    local level = (2 * share - 1) * 0.93         -- the surface, in radii below the middle
    if level ~= v.level then
        v.level = level
        v.water:SetPoint("TOP", v, "CENTER", 0, (0.1 - level) * R)
    end
    local a = (t * 0.12) % 1                     -- kept in 0..1: SetTexCoord has a range
    v.water:SetTexCoord(a, a + 0.5, 0, 1); v.wave:SetTexCoord(a, a + 0.5, 0, 1)
    a = (t * 0.085 + 0.3) % 1
    v.far:SetTexCoord(a + 0.5, a, 0, 1)          -- mirrored: drifts the other way
    local deep = 0.9 - level
    local seen = min(1, max(0, (deep - 0.12) * 6))    -- none in a last puddle
    for i, b in ipairs(v.rise) do
        local d = RISE[i]
        local p = (d[2] + t * d[4]) % 1
        local y = 0.9 - deep * p
        local x = d[1] * 0.75 * sqrt(max(0, 1 - y * y)) + 0.03 * sin(t * 3 + d[1] * 9)
        b:SetPoint("CENTER", v, "CENTER", x * R, -y * R)
        Color(b, AIR, BLOOD, low, min(1, p * 6) * min(1, (1 - p) * 9) * 0.8 * seen)
    end
end

local function MakeBubble()
    local v = View(2 * R * SPAN, 2 * R * SPAN)
    v.glow = Tex(v, "br_glow", "BACKGROUND", 0, true); v.glow:SetAllPoints(v)
    v.back = Tex(v, "br_back", "BACKGROUND", 1); v.back:SetAllPoints(v)
    v.water = Tex(v, "br_water", "BORDER", 0, false, true); v.water:SetSize(2 * R, 2.2 * R)
    v.far = Tex(v, "br_wave", "ARTWORK", 0, true, true); v.far:SetAllPoints(v.water)
    v.wave = Tex(v, "br_wave", "ARTWORK", 1, true, true); v.wave:SetAllPoints(v.water)
    Mask(v, "br_mask", v.water, v.far, v.wave):SetAllPoints(v)
    v.rise = {}
    for i, d in ipairs(RISE) do
        local b = Tex(v, "br_bubble", "ARTWORK", 2, true)
        b:SetSize(d[3] * 2.6, d[3] * 2.6)
        v.rise[i] = b
    end
    v.glass = Tex(v, "br_glass", "OVERLAY", 1, true); v.glass:SetAllPoints(v)
    v.shine = Tex(v, "br_shine", "OVERLAY", 2, true); v.shine:SetAllPoints(v)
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
local function Arrange()
    local theirs = _G.MirrorTimerContainer
    holder:SetScale(theirs and theirs:GetScale() or 1)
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
    if not On() or editing or unreadable or Secret(name) or Secret(most) then return end
    if type(most) ~= "number" or most <= 0 then return end
    local v = views[name]
    if not v then
        if name == "BREATH" then v = MakeBubble() else v = MakeBar(); bars[#bars + 1] = name end
        views[name] = v
    end
    if not active[name] then v.fade, v.clock, v.t = 0, nil, v.t or 0; v:SetAlpha(0) end
    v.most, v.ending, v.test, v.silent = most, false, test and 0 or nil, 0
    v.share = v.share or 1
    v.name:SetText(label or "")
    active[name] = v
    Arrange()
    v:Show(); holder:Show()
end

local function Stop(name)
    local v = not Secret(name) and active[name]
    if v then v.ending = true end                -- fades out where it was
end

-- Time left in ms, or nil when the game won't say (hidden, or nothing for a
-- whole second: then the game's own bars take over until a reload).
local function Left(name, v, elapsed)
    if v.test then
        v.test = v.test + elapsed
        if v.test >= TEST then v.ending = true end
        return max(0, v.most * (1 - v.test / TEST))
    end
    local ms = GetMirrorTimerProgress(name)
    if Secret(ms) then unreadable = true; return nil end
    v.silent = ms and 0 or v.silent + elapsed
    if v.silent > 1 then unreadable = true end
    return ms
end

local function Update(_, elapsed)
    for name, v in pairs(active) do
        if not v.ending then
            local ms = Left(name, v, elapsed)
            if ms then
                v.share = min(1, max(0, ms / v.most))
                local s = max(0, floor(ms / 1000 + 0.5))
                if s ~= v.clock then
                    v.clock = s
                    v.time:SetFormattedText("%d:%02d", floor(s / 60), s % 60)
                end
            end
        end
        v.fade = min(1, max(0, v.fade + (v.ending and -elapsed / 0.5 or elapsed / 0.3)))
        if (v.ending and v.fade == 0) or unreadable then
            Drop(name)
        else
            v:SetAlpha(v.fade)
            v.t = v.t + elapsed
            local k = min(1, max(0, (LOW_FROM - v.share) / (LOW_FROM - LOW_TO)))
            v:Draw(v.share, k * k * (3 - 2 * k), v.t)
        end
    end
    if unreadable then Theirs() end
end

-- Already underwater when we load (a /reload, a loading screen).
local function Scan()
    if not GetMirrorTimerInfo then return end
    for i = 1, 3 do
        local name, _, most, _, _, label = GetMirrorTimerInfo(i)
        if name and not Secret(name) and name ~= "UNKNOWN" then Start(name, most, label) end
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
        if _G.MirrorTimerContainer then holder:SetPoint("TOP", MirrorTimerContainer, "TOP", 0, 0)
        else holder:SetPoint("TOP", UIParent, "TOP", 0, -100) end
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

-- /skins breath test: a full breath in 12 seconds. False if it can't show.
function AetherSkins_BreathTest()
    if not holder or not On() or editing or unreadable or active.BREATH then return false end
    Start("BREATH", 60000, _G.BREATH_LABEL or "Breath", true)
    return active.BREATH ~= nil
end
