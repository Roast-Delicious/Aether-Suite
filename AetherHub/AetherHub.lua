-- ==========================================
-- AetherHub - one options window for our WoW Forever addons
-- AetherMeter, AetherBars, AetherCoords, AetherPathfinder, AetherMarks, AetherItemID, AetherLedger and AetherPack.
--
-- It changes settings through each addon's own slash commands, so every
-- change applies right away.
--
-- It also keeps a backup of the settings of the addons that only save
-- account-wide (WoW Forever 1.60 has been reported not to load those back)
-- and puts the backup in place if their settings come back empty.
-- They list AetherHub as an optional dependency, so it loads before them.
-- ==========================================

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

local ADDON_NAME = ...
local PREFIX = "|cff4da6ffAetherHub:|r "

local hubDB   -- merged account + character settings for the hub itself

-- Addons whose settings the hub backs up, and the saved table each one uses.
local BACKUP = {
    AetherMeter  = "AetherMeterDB",
    AetherBars   = "AetherBarsDB",
    AetherCoords = "AetherCoordsDB",
}


-- ==========================================
-- HELPERS
-- ==========================================

local function IsLoaded(name)
    if C_AddOns and C_AddOns.IsAddOnLoaded then return C_AddOns.IsAddOnLoaded(name) end
    return IsAddOnLoaded and IsAddOnLoaded(name)
end

local function Version(name)
    local get = (C_AddOns and C_AddOns.GetAddOnMetadata) or GetAddOnMetadata
    return get and get(name, "Version") or "?"
end

local function DeepCopy(v)
    if type(v) ~= "table" then return v end
    local out = {}
    for k, x in pairs(v) do out[k] = DeepCopy(x) end
    return out
end

-- Runs another addon's slash command (it prints its usual one-line confirmation).
local function Run(slashKey, input)
    local handler = SlashCmdList[slashKey]
    if not handler then return end
    local ok, err = pcall(handler, input or "")
    if not ok then geterrorhandler()(err) end
end

local function Pct(v) return math.floor((v or 0) * 100 + 0.5) end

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

-- Soft rounded corners (Release C, user Nov 25 15:36: the button shape of
-- the Hub mockups, everywhere; radius 5, checkboxes 3). Turns a square
-- Aether box (a backdrop edge, and for buttons the plain color textures
-- AetherFill made) into rounded pieces in the same colors: fill, blue edge,
-- and for buttons a rounded hover glow and pressed / disabled shades. Later
-- SetBackdropColor / SetBackdropBorderColor calls paint the rounded pieces.
-- Global, so every Aether addon's buttons use it (they load after AetherHub).
local ROUND_MEDIA = "Interface\\AddOns\\AetherHub\\Media\\"

-- ==========================================
-- THE WISP (user, Dec 8 15:23-15:29: the Aether logo is now a little gold
-- flame spirit on a blue orbit, look C: he blinks every 3-7 s with a small
-- squash, bobs gently, and every third blink glances aside). Four layers
-- from tools/gen_wisp.py, each the logo's whole square: base (disc, the
-- orbit's back half, sparkles), body (moves), face (4 cells: open, half,
-- shut, open; follows the body), front (the orbit's front half). The
-- "Wisp blinks" switch (Window Look) holds him still. Only runs while shown.
-- ==========================================
local WISP_BLINK = { 0, 1, 2, 2, 1, 0 }     -- face cells, 0.04 s each
-- crop: the part of the square to show (bare Bobby: just the flame, with room round him)
local WISP_BARE = { 0.10, 0.90, 0.06, 0.86 }
local function WispFace(tex, cell, crop)
    local c = crop or { 0, 1, 0, 1 }
    tex:SetTexCoord((cell + c[1]) * 0.25, (cell + c[2]) * 0.25, c[3], c[4])
end
local function WispUpdate(self, e)
    local S = self.size
    if hubDB and hubDB.wispBlink == false then
        if not self.still then
            self.still = true; self.cell = 0
            WispFace(self.face, 0, self.crop)
            self.body:SetSize(S, S)
            self.body:ClearAllPoints(); self.body:SetPoint("CENTER", self, "CENTER", 0, 0)
            self.face:ClearAllPoints(); self.face:SetPoint("CENTER", self, "CENTER", 0, 0)
        end
        return
    end
    self.still = nil
    local t = (self.t or 0) + (e or 0); self.t = t
    local bob = 0.015 * S * math.sin(2 * math.pi * (t + self.phase) / 2.0)
    local cell, squash, look = 0, 0, 0
    if not self.blinkT and t >= self.nextBlink then self.blinkT = t; self.blinks = self.blinks + 1 end
    if self.blinkT then
        local i = math.floor((t - self.blinkT) / 0.04) + 1
        if WISP_BLINK[i] then
            cell = WISP_BLINK[i]; squash = 0.03 * cell
        else
            self.blinkT = nil
            self.nextBlink = t + 3 + math.random() * 4
            if self.blinks % 3 == 0 then self.lookT = t + 0.6 end
        end
    end
    if self.lookT and t >= self.lookT then
        local p = (t - self.lookT) / 1.0
        if p >= 1 then self.lookT = nil else look = 0.05 * S * math.sin(math.pi * p) end
    end
    -- squash about the body's base (about 0.27 of the size below the middle)
    local y = bob - squash * S * self.baseOff
    self.body:SetSize(S * (1 + squash * 0.5), S * (1 - squash))
    self.body:ClearAllPoints(); self.body:SetPoint("CENTER", self, "CENTER", 0, y)
    self.face:ClearAllPoints(); self.face:SetPoint("CENTER", self, "CENTER", look, y)
    if cell ~= self.cell then self.cell = cell; WispFace(self.face, cell, self.crop) end
end
-- bare: just Bobby (no disc, no orbit), cropped to fill a small square (the
-- Legend's sample slots, Dec 8 16:11). Every Bobby starts his bob at a random
-- point and blinks on his own random timer, so no two move in step.
function AetherHub_MakeWisp(parent, size, small, bare)
    local sfx = small and "_small" or ""
    local w = CreateFrame("Frame", nil, parent)
    w:SetSize(size, size)
    local function T(sub, file)
        local t = w:CreateTexture(nil, "ARTWORK", nil, sub)
        t:SetTexture(ROUND_MEDIA .. file .. sfx)
        return t
    end
    w.crop = bare and WISP_BARE or nil
    if not bare then w.base = T(0, "wisp_base"); w.base:SetAllPoints() end
    w.body = T(1, "wisp_body"); w.body:SetSize(size, size); w.body:SetPoint("CENTER")
    if bare then w.body:SetTexCoord(WISP_BARE[1], WISP_BARE[2], WISP_BARE[3], WISP_BARE[4]) end
    w.face = T(2, "wisp_face"); w.face:SetSize(size, size); w.face:SetPoint("CENTER"); WispFace(w.face, 0, w.crop)
    if not bare then w.front = T(3, "wisp_front"); w.front:SetAllPoints() end
    w.size, w.t, w.blinks, w.cell = size, 0, 0, 0
    w.phase = math.random() * 2                       -- where his bob starts
    w.baseOff = bare and 0.375 or 0.27                 -- his base, below the middle
    w.nextBlink = 0.5 + math.random() * 4
    w:SetScript("OnUpdate", WispUpdate)
    return w
end
local SQUARE = true   -- B3 (Dec 15): every Aether box and button is square
local ROUND_FLIP = { TOPLEFT = { 0, 1, 0, 1 }, TOPRIGHT = { 1, 0, 0, 1 }, BOTTOMLEFT = { 0, 1, 1, 0 }, BOTTOMRIGHT = { 1, 0, 1, 0 } }
local BTN = { normal = { 0.07, 0.17, 0.32, 0.95 }, pushed = { 0.03, 0.09, 0.19, 0.95 },
              disabled = { 0.13, 0.13, 0.15, 0.9 }, hover = { 0.3, 0.65, 1, 0.3 } }
local function RoundShape(f, layer, sub, R, kind, color)
    local parts = {}
    local W8 = "Interface\\Buttons\\WHITE8X8"
    local function Tex(file)
        local t = f:CreateTexture(nil, layer, nil, sub)
        t:SetTexture(file)
        t:SetVertexColor(color[1], color[2], color[3], color[4] or 1)
        if t.SetSnapToPixelGrid then t:SetSnapToPixelGrid(false); t:SetTexelSnappingBias(0) end
        parts[#parts + 1] = t
        return t
    end
    -- Square since the B3 look (user Dec 15: square buttons, boxes and tabs,
    -- like the bars). Same parts list, so callers still recolor them.
    if SQUARE then
        if kind == "line" then
            local t = Tex(W8); t:SetPoint("TOPLEFT", f, "TOPLEFT"); t:SetPoint("TOPRIGHT", f, "TOPRIGHT"); t:SetHeight(1)
            t = Tex(W8); t:SetPoint("BOTTOMLEFT", f, "BOTTOMLEFT"); t:SetPoint("BOTTOMRIGHT", f, "BOTTOMRIGHT"); t:SetHeight(1)
            t = Tex(W8); t:SetPoint("TOPLEFT", f, "TOPLEFT", 0, -1); t:SetPoint("BOTTOMLEFT", f, "BOTTOMLEFT", 0, 1); t:SetWidth(1)
            t = Tex(W8); t:SetPoint("TOPRIGHT", f, "TOPRIGHT", 0, -1); t:SetPoint("BOTTOMRIGHT", f, "BOTTOMRIGHT", 0, 1); t:SetWidth(1)
        else
            local t = Tex(W8); t:SetAllPoints(f)
        end
        return parts
    end
    for c, fl in pairs(ROUND_FLIP) do
        local t = Tex(ROUND_MEDIA .. "btn_round" .. R .. "_" .. kind)
        t:SetTexCoord(fl[1], fl[2], fl[3], fl[4]); t:SetSize(R, R); t:SetPoint(c, f, c, 0, 0)
    end
    if kind == "line" then
        local t = Tex(W8); t:SetPoint("TOPLEFT", f, "TOPLEFT", R, 0); t:SetPoint("TOPRIGHT", f, "TOPRIGHT", -R, 0); t:SetHeight(1)
        t = Tex(W8); t:SetPoint("BOTTOMLEFT", f, "BOTTOMLEFT", R, 0); t:SetPoint("BOTTOMRIGHT", f, "BOTTOMRIGHT", -R, 0); t:SetHeight(1)
        t = Tex(W8); t:SetPoint("TOPLEFT", f, "TOPLEFT", 0, -R); t:SetPoint("BOTTOMLEFT", f, "BOTTOMLEFT", 0, R); t:SetWidth(1)
        t = Tex(W8); t:SetPoint("TOPRIGHT", f, "TOPRIGHT", 0, -R); t:SetPoint("BOTTOMRIGHT", f, "BOTTOMRIGHT", 0, R); t:SetWidth(1)
    else
        local t = Tex(W8); t:SetPoint("TOPLEFT", f, "TOPLEFT", R, 0); t:SetPoint("BOTTOMRIGHT", f, "BOTTOMRIGHT", -R, 0)
        t = Tex(W8); t:SetPoint("TOPLEFT", f, "TOPLEFT", 0, -R); t:SetPoint("BOTTOMLEFT", f, "BOTTOMLEFT", 0, R); t:SetWidth(R)
        t = Tex(W8); t:SetPoint("TOPRIGHT", f, "TOPRIGHT", 0, -R); t:SetPoint("BOTTOMRIGHT", f, "BOTTOMRIGHT", 0, R); t:SetWidth(R)
    end
    return parts
end
local function Paint(parts, c)
    if not (c and c[1] and c[2] and c[3]) then return end      -- never paint with an empty color
    for _, t in ipairs(parts) do t:SetVertexColor(c[1], c[2], c[3], c[4] or 1) end
end

function AetherHub_Round(f, R, fill)
    if not f or f.aetherRound or not f.CreateTexture then return end
    f.aetherRound = true
    R = (R == 3) and 3 or 5
    local edge, bg = { 0.3, 0.65, 1, 0.9 }, fill
    if f.GetBackdrop and f:GetBackdrop() then
        local bd = f:GetBackdrop()
        if bd.bgFile and not bg then local r, g, b, a = f:GetBackdropColor(); if r then bg = { r, g, b, a or 1 } end end
        local r, g, b, a = f:GetBackdropBorderColor(); if r then edge = { r, g, b, a or 1 } end
        f:SetBackdrop(nil)
    end
    local button = f.aetherButton
    if button then bg = bg or BTN.normal end
    local fillParts = bg and RoundShape(f, "BACKGROUND", 1, R, "fill", bg)
    local edgeParts = RoundShape(f, "BORDER", 2, R, "line", edge)
    f.SetBackdropBorderColor = function(_, r, g, b, a) edge = { r, g, b, a or 1 }; Paint(edgeParts, edge) end
    f.GetBackdropBorderColor = function() return edge[1], edge[2], edge[3], edge[4] end
    f.SetBackdropColor = function(_, r, g, b, a)
        -- a button's fill follows its state only: Blizzard's backdrop code can
        -- set it white on a resize (Release C in game: every button was white)
        if button or not r then return end
        bg = { r, g, b, a or 1 }
        if fillParts then Paint(fillParts, bg) else fillParts = RoundShape(f, "BACKGROUND", 1, R, "fill", bg) end
    end
    f.GetBackdropColor = function() if bg then return bg[1], bg[2], bg[3], bg[4] end end
    if not button then return end
    -- the button's own square state textures give way to the rounded pieces
    for _, get in ipairs({ "GetNormalTexture", "GetPushedTexture", "GetDisabledTexture", "GetHighlightTexture" }) do
        local t = f[get] and f[get](f)
        if t and t.SetAlpha then t:SetAlpha(0) end
    end
    local hover = RoundShape(f, "HIGHLIGHT", 0, R, "fill", BTN.hover)
    for _, t in ipairs(hover) do t:SetBlendMode("ADD") end
    local down = false
    local function State()
        local c = (f.IsEnabled and not f:IsEnabled()) and BTN.disabled or (down and BTN.pushed) or BTN.normal
        if fillParts and c then Paint(fillParts, c) end
    end
    f:HookScript("OnMouseDown", function() down = true; State() end)
    f:HookScript("OnMouseUp", function() down = false; State() end)
    f:HookScript("OnShow", State)
    if hooksecurefunc then
        for _, m in ipairs({ "Enable", "Disable", "SetEnabled" }) do
            if f[m] then hooksecurefunc(f, m, State) end
        end
    end
    State()
end

-- A button (use SetText/SetSize/SetScript as usual). small: smaller text.
local function AetherButton(parent, name, small, template)
    local b = CreateFrame("Button", name, parent, template or "BackdropTemplate")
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
    b.aetherSmall = small
    b.aetherButton = true
    AetherHub_Round(b, 5)
    return b
end

-- Mark a choice button as selected: it stays lit, and its lettering glows
-- (user, Dec 15 17:07, look A of mock/choice_glow.py): a brighter gold over a
-- soft gold glow. Every button's lettering is gold now (Dec 15 16:59), so the
-- light and the glow mark the choice. Fonts are set on both states so
-- mouse-over never wipes them.
local function ChosenFont(small)
    local name = small and "AetherFontChosenSmall" or "AetherFontChosen"
    if not _G[name] and CreateFont then
        local f = CreateFont(name)
        local src = _G[small and "AetherFontNormalSmall" or "AetherFontNormal"]
        if src then f:CopyFontObject(src) end
        f:SetTextColor(1, 0.89, 0.55)
    end
    return _G[name] and name or (small and "AetherFontNormalSmall" or "AetherFontNormal")
end
function AetherHub_ChoiceGlow(b, on, small)
    if small == nil then small = b.aetherSmall end
    local font = on and ChosenFont(small) or ("AetherFontNormal" .. (small and "Small" or ""))
    b:SetNormalFontObject(font)
    b:SetHighlightFontObject(font)
    if on and not b.aetherGlow then
        local g = b:CreateTexture(nil, "ARTWORK", nil, 7)
        g:SetTexture("Interface\\AddOns\\AetherHub\\Media\\cast_head")
        g:SetBlendMode("ADD")
        g:SetVertexColor(1, 0.74, 0.2, 1)
        b.aetherGlow = g
    end
    if b.aetherGlow then
        local fs = b.GetFontString and b:GetFontString()
        local w = fs and fs.GetStringWidth and fs:GetStringWidth() or 40
        if type(w) ~= "number" or w <= 0 then w = 40 end
        b.aetherGlow:ClearAllPoints()
        b.aetherGlow:SetPoint("CENTER", b, "CENTER", 0, 0)
        b.aetherGlow:SetSize(math.min(w + 26, (b:GetWidth() or w) + 6), (b:GetHeight() or 22) + 4)
        b.aetherGlow:SetShown(on and true or false)
    end
    if b.LockHighlight then if on then b:LockHighlight() else b:UnlockHighlight() end end
end
local function SetSelected(b, on)
    AetherHub_ChoiceGlow(b, on)
end

-- ==========================================
-- THE AETHER WINDOW LOOK (B3, user Dec 15 08:12-09:14; mocks
-- mock/windows_wispy.py 'mist', windows_header_depth.py 'inset' no gold
-- line, windows_close_inset.py 'groove_gold_lt'): the action bars' trim on
-- every window. Square, the bars' thin blue lines and small gold corner
-- brackets, faded the way the bars fade them (the "wispy" look). Opaque
-- windows stay opaque: their body is solid, with a faint cool mist drifting
-- through it. The title strip is pressed in (inset), with no gold line under
-- it. No chevrons. Shared by AetherSkins for Blizzard's windows.
-- ==========================================
local B3 = {
    MEDIA = "Interface\\AddOns\\AetherHub\\Media\\",
    WHITE = "Interface\\Buttons\\WHITE8X8",
    LINE = 0.42,            -- the outer blue line, as the bars show it
    INNER = 0.13,           -- the fine inner line
    HALO = 0.05,            -- the soft glow just outside
    GOLD = 0.5,             -- the gold corner brackets
    NAVY = { 0.075, 0.157, 0.29 },
    NAVY_D = { 0.047, 0.102, 0.196 },   -- the inset strip: darker at the top...
    NAVY_L = { 0.118, 0.227, 0.392 },   -- ...lighter at the bottom
    MIST = { 0.133, 0.204, 0.29 },      -- the mist's color over the dark body
    MIST_A = 0.75,
    TILE = 300,             -- one mist tile spans this many UI units
}
AetherHub_B3 = B3

-- One screen pixel in this frame's units, and whole pixels per unit (like the bars).
local function PixelOf(frame)
    local scale = (frame.GetEffectiveScale and frame:GetEffectiveScale()) or 1
    local physH = GetPhysicalScreenSize and select(2, GetPhysicalScreenSize()) or 768
    if not physH or physH <= 0 then physH = 768 end
    if not scale or scale <= 0 then scale = 1 end
    local px = 768 / (physH * scale)
    return px, math.max(1, math.floor(1 / px + 0.5))
end

local function B3Tex(owner, layer, sub, file, c, a)
    local t = owner:CreateTexture(nil, layer, nil, sub)
    t:SetTexture(file or B3.WHITE)
    t:SetVertexColor(c[1], c[2], c[3], a or c[4] or 1)
    if t.SetSnapToPixelGrid then t:SetSnapToPixelGrid(false); t:SetTexelSnappingBias(0) end
    return t
end

-- A rectangle outline, w units thick, inset units in from owner's edges.
local function B3Outline(owner, layer, sub, c, a, inset, w)
    local parts = {}
    for _, side in ipairs({ "TOP", "BOTTOM", "LEFT", "RIGHT" }) do
        local t = B3Tex(owner, layer, sub, nil, c, a)
        if side == "TOP" or side == "BOTTOM" then
            local dy = side == "TOP" and -inset or inset
            t:SetPoint(side .. "LEFT", owner, side .. "LEFT", inset, dy)
            t:SetPoint(side .. "RIGHT", owner, side .. "RIGHT", -inset, dy)
            t:SetHeight(w)
        else
            local dx = side == "LEFT" and inset or -inset
            t:SetPoint("TOP" .. side, owner, "TOP" .. side, dx, -inset)
            t:SetPoint("BOTTOM" .. side, owner, "BOTTOM" .. side, dx, inset)
            t:SetWidth(w)
        end
        parts[#parts + 1] = t
    end
    return parts
end

-- ----- The mist -----
-- Two layers of one small tileable image (Media\win_mist), drifting slowly
-- in different directions by sliding where the image is shown: no new art
-- per frame. One shared timer (about 20 a second) moves the mist in every
-- open window and stops when none is open. AetherHubDB.mist: "drift"
-- (default), "still" or "off" (Hub > Aether Skins).
local mistFrames = setmetatable({}, { __mode = "k" })   -- frame -> { a, b }
local mistDriver, mistT = nil, 0
local function MistMode()
    local m = AetherHubDB and AetherHubDB.mist
    return (m == "still" or m == "off") and m or "drift"
end
AetherHub_MistMode = MistMode

-- The mist floats right to left and off the window, in a loop you can't see
-- (the image tiles): the nearer layer (A) crosses a tile in 18 s, the farther
-- (B) in 28 s, for depth, and each rises and falls a little on its own slow
-- wave (user Dec 15 11:19-11:29, mock/windows_mist_flow.py).
local function MistPlace(f, layers, t)
    local w, h = f:GetWidth() or 0, f:GetHeight() or 0
    if w <= 0 or h <= 0 then return end
    local tile = B3.TILE
    local ax = (t / 18) % 1                 -- % 1: tiled; kept in SetTexCoord's range (Dec 21)
    local ay = 4 / tile * math.sin(2 * math.pi * t / 23)
    local a, b = layers[1], layers[2]
    a:SetTexCoord(ax, ax + w / tile, ay, ay + h / tile)
    local s2 = tile * 0.62
    local bx = (t / 28 + 0.37) % 1
    local by = 0.21 + 6 / s2 * math.sin(2 * math.pi * t / 31 + 1.3)
    b:SetTexCoord(bx, bx + w / s2, by, by + h / s2)
end

local function MistTick(self, elapsed)
    self.acc = (self.acc or 0) + elapsed
    if self.acc < 0.05 then return end
    mistT = mistT + self.acc; self.acc = 0
    local any = false
    for f, layers in pairs(mistFrames) do
        if f:IsVisible() then any = true; MistPlace(f, layers, mistT) end
    end
    if not any then self:Hide() end
end

local function MistWake()
    if MistMode() ~= "drift" then return end
    if not mistDriver then
        mistDriver = CreateFrame("Frame")
        mistDriver:SetScript("OnUpdate", MistTick)
    end
    mistDriver:Show()
end

-- Show the mist as the setting says, in every window that has it.
function AetherHub_MistApply()
    local mode = MistMode()
    for f, layers in pairs(mistFrames) do
        for _, l in ipairs(layers) do l:SetShown(mode ~= "off") end
        if mode ~= "off" then MistPlace(f, layers, mistT) end
    end
    if mode == "drift" then MistWake() elseif mistDriver then mistDriver:Hide() end
end

local function AddMist(f, sub)
    if mistFrames[f] then return end
    local layers = {}
    for i, alpha in ipairs({ B3.MIST_A, B3.MIST_A * 0.55 }) do
        local t = f:CreateTexture(nil, "BACKGROUND", nil, sub)
        t:SetTexture(B3.MEDIA .. "win_mist", "REPEAT", "REPEAT")   -- wraps, so coordinates past 1 tile it
        t:SetVertexColor(B3.MIST[1], B3.MIST[2], B3.MIST[3], alpha)
        t:SetAllPoints(f)
        layers[i] = t
    end
    mistFrames[f] = layers
    local mode = MistMode()
    for _, l in ipairs(layers) do l:SetShown(mode ~= "off") end
    MistPlace(f, layers, mistT)
    if f.HookScript then
        f:HookScript("OnShow", function() MistPlace(f, layers, mistT); MistWake() end)
        f:HookScript("OnSizeChanged", function() MistPlace(f, layers, mistT) end)
    end
    if f:IsVisible() then MistWake() end
end
AetherHub_AddMist = AddMist
AetherHub_MistFrames = mistFrames   -- (tests)

-- ----- Soft-edged reading pane -----
-- Text you read sits on solid ground: a pane in the window's own color whose
-- edges fade into the mist around it (user Dec 15 11:22-11:29: "mist should
-- go around the text, not through it" ... "a pane but give it soft edges").
-- Drawn once, above the mist and below everything else; costs nothing per
-- frame. Covers owner's rect (or anchor's, when given) from TOPLEFT (x1, y1)
-- to BOTTOMRIGHT (x2, y2), offsets as for SetPoint; the
-- fade runs outward over B3.FEATHER units, so the rect itself is solid.
B3.FEATHER = 7
function AetherHub_SoftPane(owner, x1, y1, x2, y2, color, anchor)
    color = color or (owner.GetBackdropColor and { owner:GetBackdropColor() }) or { 0.047, 0.055, 0.075 }
    if not color[1] then color = { 0.047, 0.055, 0.075 } end
    local F = B3.FEATHER
    local core = B3Tex(owner, "BACKGROUND", -5, nil, color, 1)
    local rel = anchor or owner
    core:SetPoint("TOPLEFT", rel, "TOPLEFT", x1 or 0, y1 or 0)
    core:SetPoint("BOTTOMRIGHT", rel, "BOTTOMRIGHT", x2 or 0, y2 or 0)
    local parts = { core }
    local function Fade(t, orient, inside)
        if t.SetGradient and CreateColor then
            local on, off = CreateColor(color[1], color[2], color[3], 1), CreateColor(color[1], color[2], color[3], 0)
            -- VERTICAL: min = bottom, max = top. HORIZONTAL: min = left, max = right.
            local minC, maxC
            if orient == "VERTICAL" then minC, maxC = (inside == "bottom") and on or off, (inside == "bottom") and off or on
            else minC, maxC = (inside == "left") and on or off, (inside == "left") and off or on end
            pcall(t.SetGradient, t, orient, minC, maxC)
        else
            t:SetVertexColor(color[1], color[2], color[3], 0.5)
        end
    end
    -- top edge (above the core: opaque at its bottom), bottom, left, right
    local top = B3Tex(owner, "BACKGROUND", -5, nil, color, 1)
    top:SetPoint("BOTTOMLEFT", core, "TOPLEFT"); top:SetPoint("BOTTOMRIGHT", core, "TOPRIGHT"); top:SetHeight(F)
    Fade(top, "VERTICAL", "bottom"); parts[#parts + 1] = top
    local bottom = B3Tex(owner, "BACKGROUND", -5, nil, color, 1)
    bottom:SetPoint("TOPLEFT", core, "BOTTOMLEFT"); bottom:SetPoint("TOPRIGHT", core, "BOTTOMRIGHT"); bottom:SetHeight(F)
    Fade(bottom, "VERTICAL", "top"); parts[#parts + 1] = bottom
    local left = B3Tex(owner, "BACKGROUND", -5, nil, color, 1)
    left:SetPoint("TOPRIGHT", core, "TOPLEFT"); left:SetPoint("BOTTOMRIGHT", core, "BOTTOMLEFT"); left:SetWidth(F)
    Fade(left, "HORIZONTAL", "right"); parts[#parts + 1] = left
    local right = B3Tex(owner, "BACKGROUND", -5, nil, color, 1)
    right:SetPoint("TOPLEFT", core, "TOPRIGHT"); right:SetPoint("BOTTOMLEFT", core, "BOTTOMRIGHT"); right:SetWidth(F)
    Fade(right, "HORIZONTAL", "left"); parts[#parts + 1] = right
    -- corners: the soft corner art, flipped for each
    for _, c in ipairs({ { "BOTTOMRIGHT", "TOPLEFT", 0, 1, 0, 1 }, { "BOTTOMLEFT", "TOPRIGHT", 1, 0, 0, 1 },
                         { "TOPRIGHT", "BOTTOMLEFT", 0, 1, 1, 0 }, { "TOPLEFT", "BOTTOMRIGHT", 1, 0, 1, 0 } }) do
        local t = B3Tex(owner, "BACKGROUND", -5, B3.MEDIA .. "win_soft_corner", color, 1)
        t:SetSize(F, F); t:SetPoint(c[1], core, c[2]); t:SetTexCoord(c[3], c[4], c[5], c[6])
        parts[#parts + 1] = t
    end
    return parts
end

-- The usual reading pane: the window's body below its title strip, in from
-- the edges by inset (the mist shows in the margins).
function AetherHub_ReadingPane(frame, inset)
    inset = inset or 10
    local th = frame.aetherTitleH or 0
    return AetherHub_SoftPane(frame, inset, -(th + inset), -inset, inset)
end

-- ----- Trim, strip and body -----
-- The bars' trim on f: soft halo outside, blue line on the edge, fine inner
-- line, gold corner brackets (thick with a fine echo inside). Faded.
-- Returns the outer line's parts (SetBackdropBorderColor repaints them).
-- lineOwner: the frame the edge line and gold corners go on (default f).
-- Blizzard's windows pass the frame lifted above their own panes, so a pane
-- running to the edge can't cut them off (user Dec 22 08:31, the character
-- window); it covers f exactly. The halo and the inner line stay on f.
function AetherHub_B3Trim(f, edge, lineOwner)
    local px, m = PixelOf(f)
    local P = px * m                       -- one bar "unit": m whole pixels
    edge = edge or { 0.3, 0.7, 1, 1 }
    local o = lineOwner or f
    B3Outline(f, "BACKGROUND", -8, edge, B3.HALO * (edge[4] or 1), -3 * P, 3 * P)
    local outline = B3Outline(o, "BORDER", 3, edge, B3.LINE * (edge[4] or 1), 0, P)
    B3Outline(f, "BORDER", 0, { 0.3, 0.7, 1 }, B3.INNER, 3 * P, P)   -- under the title strip
    local corners = {}
    for _, corner in ipairs({ "TOPLEFT", "TOPRIGHT", "BOTTOMLEFT", "BOTTOMRIGHT" }) do
        local ix = corner:find("LEFT") and 1 or -1
        local iy = corner:find("TOP") and -1 or 1
        local set = {}
        for _, spec in ipairs({ { 10, 2, 0, 1 }, { 2, 10, 0, 1 }, { 6, 1, 3, 0.9 }, { 1, 6, 3, 0.9 } }) do
            local t = B3Tex(o, "OVERLAY", 6, nil, { 1, 0.69, 0 }, B3.GOLD * spec[4])
            t:SetSize(spec[1] * P, spec[2] * P)
            t:SetPoint(corner, o, corner, ix * spec[3] * P, iy * spec[3] * P)
            set[#set + 1] = t
        end
        corners[corner] = set
    end
    f.aetherB3Corners = corners
    return outline
end

-- The inset title strip from the top down to titleHeight, sides in by S:
-- darker at the top, lighter at the bottom, a shadow along the top and left
-- edges and a faint light along the bottom and right (pressed in).
-- lineOwner: the frame the strip's edge lines go on (default f). Blizzard's
-- windows pass a frame lifted above their own panes, so a pane that starts
-- at the title (Character's level bar) can't cover the strip's edges (user
-- Dec 15 09:26: "the header ... seems to be under the gray bar").
function AetherHub_B3Strip(f, titleHeight, S, lineOwner)
    local px, m = PixelOf(f)
    -- right up to the window's border (user Dec 15 09:43: "the insert should
    -- touch the border"): one bar unit in, inside the outer line, over the
    -- fine inner line
    S = S or px * m
    lineOwner = lineOwner or f
    local strip = B3Tex(f, "BORDER", 1, nil, B3.NAVY, 1)
    strip:SetPoint("TOPLEFT", f, "TOPLEFT", S, -S); strip:SetPoint("BOTTOMRIGHT", f, "TOPRIGHT", -S, -titleHeight)
    if strip.SetGradient and CreateColor then
        local D, Lc = B3.NAVY_D, B3.NAVY_L
        pcall(strip.SetGradient, strip, "VERTICAL", CreateColor(Lc[1], Lc[2], Lc[3], 1), CreateColor(D[1], D[2], D[3], 1))
    end
    local function Line(p1, p2, horiz, c, a, off)
        local t = B3Tex(lineOwner, lineOwner == f and "BORDER" or "OVERLAY", 2, nil, c, a)
        t:SetPoint(p1, strip, p1, horiz and 0 or off, horiz and off or 0)
        t:SetPoint(p2, strip, p2, horiz and 0 or off, horiz and off or 0)
        if horiz then t:SetHeight(px) else t:SetWidth(px) end
        return t
    end
    local K, LT = { 0, 0, 0 }, { 0.35, 0.55, 0.78 }
    Line("TOPLEFT", "TOPRIGHT", true, K, 0.8, 0)
    Line("TOPLEFT", "TOPRIGHT", true, K, 0.35, -px)
    Line("TOPLEFT", "BOTTOMLEFT", false, K, 0.6, 0)
    Line("BOTTOMLEFT", "BOTTOMRIGHT", true, LT, 0.43, 0)
    Line("TOPRIGHT", "BOTTOMRIGHT", false, LT, 0.27, 0)
    f.aetherStrip = strip
    return strip
end

-- ----- The window buttons -----
-- An inset navy box with a faint blue edge and the symbol cut into it in
-- gold; under the mouse the edge brightens and the gold lights up. kind:
-- "x" (close), "max", "min". Our textures only (safe on Blizzard's buttons).
-- dx, dy: nudge the art inside the button (Blizzard's close buttons hang over
-- the window's edge; the art moves in, the button itself never moves).
function AetherHub_B3Button(b, kind, size, dx, dy)
    if not b or b.aetherB3 then return end
    kind = kind or "x"
    size = size or math.min(20, math.max(14, math.floor(math.min(b:GetWidth() or 20, b:GetHeight() or 20))))
    -- The gold symbol alone, no box or edge (user Dec 22 08:41-08:44, mock/
    -- winbtn_glyph_only.py; an inset navy box with a blue edge until then).
    -- The box stays as an invisible anchor (it places the symbol); under the
    -- mouse the symbol brightens over a soft gold glow.
    local box = B3Tex(b, "BACKGROUND", 1, nil, B3.NAVY, 1)
    box:SetSize(size, size); box:SetPoint("CENTER", b, "CENTER", dx or 0, dy or 0)
    box:SetAlpha(0)
    local glow = B3Tex(b, "BACKGROUND", 2, B3.MEDIA .. "portrait_glow", { 1, 0.69, 0 }, 0.35)
    glow:SetSize(size * 1.5, size * 1.5); glow:SetPoint("CENTER", box, "CENTER", 0, 0)
    if glow.SetBlendMode then glow:SetBlendMode("ADD") end
    glow:Hide()
    local sym = B3Tex(b, "ARTWORK", 1, B3.MEDIA .. "win_" .. kind .. "_gold", { 1, 1, 1 }, 1)
    sym:SetSize(size * 0.8, size * 0.8); sym:SetPoint("CENTER", box, "CENTER", 0, 0)
    local hot = B3Tex(b, "ARTWORK", 2, B3.MEDIA .. "win_" .. kind .. "_gold_hot", { 1, 1, 1 }, 1)
    hot:SetAllPoints(sym); hot:Hide()
    local function Light(on)
        hot:SetShown(on); sym:SetShown(not on); glow:SetShown(on)
    end
    if b.HookScript then
        b:HookScript("OnEnter", function() Light(true) end)
        b:HookScript("OnLeave", function() Light(false) end)
    end
    b.aetherB3 = { box = box, sym = sym, hot = hot, glow = glow, Light = Light, kind = kind }
    return box
end

-- The one Aether close button (every window, user Dec 15 09:02: Pack's
-- differed). Centered in parent's title strip; hides parent when clicked
-- (set OnClick to change that).
function AetherHub_CloseButton(parent)
    local b = CreateFrame("Button", nil, parent)
    local th = parent.aetherTitleH or 0
    local S = 4
    -- a little smaller and clear of the edge and the gold corners (user Dec 15
    -- 09:26: "the Xs ... overlap with the border a bit")
    if th >= 18 then
        local size = math.min(16, th - S - 8)
        b:SetSize(size + 4, size + 4)
        local y = -(1 + (th - 1) / 2)        -- the strip runs from the border (Dec 15 09:43)
        b:SetPoint("CENTER", parent, "TOPRIGHT", -(S + 6 + size / 2), y)
        AetherHub_B3Button(b, "x", size)
    else
        b:SetSize(18, 18)
        b:SetPoint("TOPRIGHT", parent, "TOPRIGHT", -8, -8)
        AetherHub_B3Button(b, "x", 14)
    end
    b:SetFrameLevel((parent:GetFrameLevel() or 0) + 5)
    b:SetScript("OnClick", function() parent:Hide() end)
    return b
end
local function AetherClose(parent) return AetherHub_CloseButton(parent) end

-- Every Aether window: the look above. The window's own backdrop colors are
-- kept (body color and edge color; SetBackdropColor and
-- SetBackdropBorderColor keep working). See-through windows (the HUD: the
-- meter) stay see-through, with no mist; opaque ones get the mist.
-- titleHeight 0 = no title strip. Square.
local function AetherDecorate(frame, titleHeight)
    if frame.aetherTrim then return end
    frame.aetherTrim = true
    local bg, edge = { 0.05, 0.05, 0.05, 0.95 }, { 0.3, 0.7, 1, 1 }
    if frame.GetBackdrop and frame:GetBackdrop() then
        local r, g, b, a = frame:GetBackdropColor()
        if r then bg = { r, g, b, a or 1 } end
        r, g, b, a = frame:GetBackdropBorderColor()
        if r then edge = { r, g, b, a or 1 } end
        frame:SetBackdrop(nil)
    end
    local opaque = (bg[4] or 1) >= 0.9
    if opaque then bg[4] = 1 end                     -- opaque windows stay fully opaque
    local fill = B3Tex(frame, "BACKGROUND", -7, nil, bg)
    fill:SetAllPoints(frame)
    if opaque then AddMist(frame, -6) end
    local outline = AetherHub_B3Trim(frame, edge)
    frame.SetBackdropColor = function(_, r, g, b, a)
        bg = { r, g, b, a or 1 }
        fill:SetVertexColor(r, g, b, a or 1)
    end
    frame.SetBackdropBorderColor = function(_, r, g, b, a)
        edge = { r, g, b, a or 1 }
        for _, t in ipairs(outline) do t:SetVertexColor(r, g, b, B3.LINE * (a or 1)) end
    end
    frame.GetBackdropColor = function() return bg[1], bg[2], bg[3], bg[4] end
    frame.GetBackdropBorderColor = function() return edge[1], edge[2], edge[3], edge[4] end
    frame.aetherTitleH = titleHeight or 0
    if titleHeight and titleHeight >= 12 then AetherHub_B3Strip(frame, titleHeight) end
    frame.aetherChevrons = {}            -- no chevrons (kept for callers that hide them)
end
-- Shared with every Aether addon (Nov 29 cleanup: it was copied into ten
-- files). AetherHub is required by all of them, so it is always loaded first.
AetherHub_Decorate = AetherDecorate

-- Yes/No question. Our own small box, not WoW's shared popups: an addon using
-- those can get Blizzard's own protected popups blocked.
local confirmBox

local function Confirm(question, action)
    if not confirmBox then
        local f = CreateFrame("Frame", "AetherHubConfirm", UIParent, "BackdropTemplate")
        f:SetSize(320, 96)
        f:SetPoint("CENTER", UIParent, "CENTER", 0, 140)
        f:SetFrameStrata("FULLSCREEN_DIALOG")
        f:EnableMouse(true)
        f:Hide()
        if f.SetBackdrop then
            f:SetBackdrop({ bgFile = "Interface\\Buttons\\WHITE8X8", edgeFile = "Interface\\Buttons\\WHITE8X8", edgeSize = 1 })
            f:SetBackdropColor(0.05, 0.05, 0.08, 0.95)
            f:SetBackdropBorderColor(0.3, 0.7, 1, 0.8)
        end
        AetherDecorate(f, 0)
        f.text = f:CreateFontString(nil, "OVERLAY", "AetherFontHighlight")
        f.text:SetPoint("TOPLEFT", 14, -14)
        f.text:SetPoint("TOPRIGHT", -14, -14)
        f.text:SetJustifyH("CENTER")
        local yes = AetherButton(f)
        yes:SetSize(100, 22)
        yes:SetPoint("BOTTOMRIGHT", f, "BOTTOM", -6, 12)
        yes:SetText(YES or "Yes")
        yes:SetScript("OnClick", function()
            local run = f.action
            f:Hide()
            if run then run() end
        end)
        local no = AetherButton(f)
        no:SetSize(100, 22)
        no:SetPoint("BOTTOMLEFT", f, "BOTTOM", 6, 12)
        no:SetText(NO or "No")
        no:SetScript("OnClick", function() f:Hide() end)
        f.yes, f.no = yes, no
        confirmBox = f
    end
    confirmBox.text:SetText(question)
    confirmBox.action = action
    -- a notice (no action): one centered OK button
    confirmBox.yes:ClearAllPoints()
    if action then
        confirmBox.yes:SetPoint("BOTTOMRIGHT", confirmBox, "BOTTOM", -6, 12)
        confirmBox.yes:SetText(YES or "Yes"); confirmBox.no:Show()
    else
        confirmBox.yes:SetPoint("BOTTOM", confirmBox, "BOTTOM", 0, 12)
        confirmBox.yes:SetText(OKAY or "OK"); confirmBox.no:Hide()
    end
    confirmBox.text:SetWidth(292)
    confirmBox:Show()
    -- as tall as the question (a long one ran into its buttons at 96)
    local h = confirmBox.text.GetStringHeight and confirmBox.text:GetStringHeight()
    confirmBox:SetHeight(math.max(96, (type(h) == "number" and h or 0) + 14 + 46))
end

-- Forever blocks addons from reloading the interface (AetherHub's own
-- Reload() was refused, Dec 1 17:43): whatever needs a reload is saved
-- first, then this asks you to type /reload, which always works.
function AetherHub_AskReload(why)
    local msg = (why and (why .. "\n\n") or "") .. "Type |cffffb000/reload|r in chat and press Enter to finish (or log out and back in)."
    print("|cff4da6ffAetherHub:|r " .. (why and (why .. " ") or "") .. "Type |cffffb000/reload|r to finish.")
    Confirm(msg)
end

-- ==========================================
-- A Reload button that works like your own /reload macro (user, Dec 3): a
-- secure button whose click runs the macro text "/reload", so it is you
-- reloading, not the addon (an addon's ReloadUI() is refused in Forever).
-- Secure buttons can't be shown, hidden or moved in combat, so this one:
--   * belongs to UIParent, never to the window it sits on (anchoring it to
--     the Hub would make the Hub itself locked in combat);
--   * follows its owner by position, checked every frame out of combat;
--   * hides the moment combat starts and comes back when it ends.
-- AetherHub_ShowReload(owner, point, x, y) puts it at that point of owner;
-- AetherHub_HideReload(owner) takes it away (only if owner still has it).
-- ==========================================
local reloadBtn, reloadOwner, reloadPoint, reloadX, reloadY
local SIDE_RELOAD_W = 132

local function ReloadPos()
    local o = reloadOwner
    if not (o and o:IsVisible()) then return end
    local l, b, w, h = o:GetRect()
    if not l then return end
    local k = (o:GetEffectiveScale() or 1) / (UIParent:GetEffectiveScale() or 1)
    local p = reloadPoint or "CENTER"
    local fx = p:find("LEFT") and 0 or (p:find("RIGHT") and 1 or 0.5)
    local fy = p:find("BOTTOM") and 0 or (p:find("TOP") and 1 or 0.5)
    return (l + w * fx + (reloadX or 0)) * k, (b + h * fy + (reloadY or 0)) * k
end

-- Moves the button only when its spot changed (Dec 9 cleanup: this runs
-- every frame while the button shows).
local placedX, placedY, placedPoint
local function ReloadSync()
    if not reloadBtn or InCombatLockdown() then return end
    local x, y = ReloadPos()
    if x then
        local point = reloadPoint or "CENTER"
        if x ~= placedX or y ~= placedY or point ~= placedPoint then
            reloadBtn:ClearAllPoints()
            reloadBtn:SetPoint(point, UIParent, "BOTTOMLEFT", x, y)
            placedX, placedY, placedPoint = x, y, point
        end
        if not reloadBtn:IsShown() then reloadBtn:Show() end
    elseif reloadBtn:IsShown() then
        reloadBtn:Hide()
    end
end

local function MakeReloadButton()
    if reloadBtn then return reloadBtn end
    local b = AetherButton(UIParent, "AetherHubReloadButton", true, "SecureActionButtonTemplate,BackdropTemplate")
    b:SetSize(SIDE_RELOAD_W, 22)    -- the sidebar's width (it sits at the sidebar's foot)
    b:SetText("Reload")
    b:SetFrameStrata("FULLSCREEN_DIALOG")
    b:SetToplevel(true)
    b:RegisterForClicks("AnyUp", "AnyDown")
    b:SetAttribute("type", "macro")
    b:SetAttribute("macrotext", "/reload")
    b:SetScript("OnEnter", function(self)
        GameTooltip:SetOwner(self, "ANCHOR_TOP")
        GameTooltip:SetText("Reload the interface")
        GameTooltip:AddLine("Same as typing /reload.", 0.8, 0.8, 0.8)
        GameTooltip:Show()
    end)
    b:SetScript("OnLeave", function() GameTooltip:Hide() end)
    b:Hide()
    -- a plain helper frame does the following, never the secure button itself
    local watch = CreateFrame("Frame")
    watch:RegisterEvent("PLAYER_REGEN_DISABLED")
    watch:RegisterEvent("PLAYER_REGEN_ENABLED")
    watch:SetScript("OnEvent", function(_, event)
        if event == "PLAYER_REGEN_DISABLED" then
            if not InCombatLockdown() then b:Hide() end
        else
            ReloadSync()
        end
    end)
    watch:SetScript("OnUpdate", function()
        if reloadOwner then ReloadSync() end
    end)
    reloadBtn = b
    return b
end

function AetherHub_ShowReload(owner, point, x, y)
    if not owner then return end
    MakeReloadButton()
    reloadOwner, reloadPoint, reloadX, reloadY = owner, point, x, y
    ReloadSync()
end

function AetherHub_HideReload(owner)
    if owner and reloadOwner ~= owner then return end
    reloadOwner = nil
    if reloadBtn and reloadBtn:IsShown() and not InCombatLockdown() then reloadBtn:Hide() end
end

-- A question with a one-line name box (Save This Setup...). action(text) on
-- Save or Enter; Cancel or Esc closes it.
local nameBox
local function AskName(question, default, action)
    if not nameBox then
        local f = CreateFrame("Frame", "AetherHubAskName", UIParent, "BackdropTemplate")
        f:SetSize(320, 118)
        f:SetPoint("CENTER", UIParent, "CENTER", 0, 140)
        f:SetFrameStrata("FULLSCREEN_DIALOG")
        f:EnableMouse(true)
        f:Hide()
        if f.SetBackdrop then
            f:SetBackdrop({ bgFile = "Interface\\Buttons\\WHITE8X8", edgeFile = "Interface\\Buttons\\WHITE8X8", edgeSize = 1 })
            f:SetBackdropColor(0.05, 0.05, 0.08, 0.95)
            f:SetBackdropBorderColor(0.3, 0.7, 1, 0.8)
        end
        AetherDecorate(f, 0)
        f.text = f:CreateFontString(nil, "OVERLAY", "AetherFontHighlight")
        f.text:SetPoint("TOPLEFT", 14, -14)
        f.text:SetPoint("TOPRIGHT", -14, -14)
        f.text:SetJustifyH("CENTER")
        local eb = CreateFrame("EditBox", nil, f, "BackdropTemplate")
        eb:SetSize(240, 22)
        eb:SetPoint("TOP", f, "TOP", 0, -38)
        eb:SetAutoFocus(false)
        eb:SetMaxLetters(40)
        eb:SetFontObject("AetherFontHighlight")
        eb:SetTextInsets(6, 6, 0, 0)
        if eb.SetBackdrop then
            eb:SetBackdrop({ bgFile = "Interface\\Buttons\\WHITE8X8", edgeFile = "Interface\\Buttons\\WHITE8X8", edgeSize = 1 })
            eb:SetBackdropColor(0.03, 0.047, 0.086, 1)
            eb:SetBackdropBorderColor(0.3, 0.7, 1, 0.8)
        end
        f.edit = eb
        local function Done()
            local run, words = f.action, eb:GetText()
            f:Hide()
            if run then run(words) end
        end
        eb:SetScript("OnEnterPressed", Done)
        eb:SetScript("OnEscapePressed", function() f:Hide() end)
        local yes = AetherButton(f)
        yes:SetSize(100, 22)
        yes:SetPoint("BOTTOMRIGHT", f, "BOTTOM", -6, 12)
        yes:SetText(SAVE or "Save")
        yes:SetScript("OnClick", Done)
        local no = AetherButton(f)
        no:SetSize(100, 22)
        no:SetPoint("BOTTOMLEFT", f, "BOTTOM", 6, 12)
        no:SetText(CANCEL or "Cancel")
        no:SetScript("OnClick", function() f:Hide() end)
        nameBox = f
    end
    nameBox.text:SetText(question)
    nameBox.action = action
    nameBox.edit:SetText(default or "")
    nameBox:Show()
    nameBox.edit:SetFocus()
    nameBox.edit:HighlightText()
end

-- ==========================================
-- SETTINGS BACKUP
-- ==========================================

local hubCharWasEmpty = false   -- no Hub file for this character yet: a brand-new character

local hubWasNew = false         -- no Hub account file at all: a fresh install of Aether

local function LoadHubDB()
    hubCharWasEmpty = type(AetherHubCharDB) ~= "table" or next(AetherHubCharDB) == nil
    hubWasNew = type(AetherHubDB) ~= "table" or next(AetherHubDB) == nil
    local merged = {}
    local sources = { AetherHubCharDB, AetherHubDB }
    for i = 1, 2 do              -- not ipairs: it stops at the first nil
        local source = sources[i]
        if type(source) == "table" then
            for k, v in pairs(source) do
                if merged[k] == nil then merged[k] = v end
            end
        end
    end
    merged.backup = type(merged.backup) == "table" and merged.backup or {}
    hubDB = merged
    AetherHubDB = hubDB
    AetherHubCharDB = hubDB
end

-- Called as each addon finishes loading, before that addon reads its settings.
local function RestoreIfEmpty(addon)
    local varName = BACKUP[addon]
    local saved = hubDB and hubDB.backup[addon]
    if not varName or type(saved) ~= "table" then return end
    local current = _G[varName]
    if current == nil or (type(current) == "table" and next(current) == nil) then
        _G[varName] = DeepCopy(saved)
        hubDB.restored = hubDB.restored or {}
        hubDB.restored[addon] = true
    end
end

local function TakeBackups()
    if not hubDB then return end
    for addon, varName in pairs(BACKUP) do
        if type(_G[varName]) == "table" then
            hubDB.backup[addon] = DeepCopy(_G[varName])
        end
    end
end

-- ==========================================
-- YOUR CHARACTER (shared with the other Aether addons)
-- ==========================================
-- Class, race, level and professions are read from the game, so there's
-- nothing to set up and it's right on every character. The only settings
-- are "interests" (which suggestions you want), kept per character.
-- Other addons read it through AetherHub_Profile.

local PROFESSIONS = {
    { key = "alchemy",        name = "Alchemy",        id = 171, kind = "craft",  words = { "alchem" } },
    { key = "blacksmithing",  name = "Blacksmithing",  id = 164, kind = "craft",  words = { "blacksmith", "armorsmith", "weaponsmith" } },
    { key = "enchanting",     name = "Enchanting",     id = 333, kind = "craft",  words = { "enchant" } },
    { key = "engineering",    name = "Engineering",    id = 202, kind = "craft",  words = { "engineer" } },
    { key = "leatherworking", name = "Leatherworking", id = 165, kind = "craft",  words = { "leatherwork" } },
    { key = "tailoring",      name = "Tailoring",      id = 197, kind = "craft",  words = { "tailor" } },
    { key = "herbalism",      name = "Herbalism",      id = 182, kind = "gather", words = { "herbalis" } },
    { key = "mining",         name = "Mining",         id = 186, kind = "gather", words = { "mining", "miner" } },
    { key = "skinning",       name = "Skinning",       id = 393, kind = "gather", words = { "skinning", "skinner" } },
    { key = "cooking",        name = "Cooking",        id = 185, kind = "second", words = { "cook", "chef" } },
    { key = "firstaid",       name = "First Aid",      id = 129, kind = "second", words = { "first aid" } },
    { key = "fishing",        name = "Fishing",        id = 356, kind = "second", words = { "fishing", "fisherman" } },
}
local PROFESSION_BY_NAME = {}
for _, p in ipairs(PROFESSIONS) do PROFESSION_BY_NAME[p.name:lower()] = p end

-- The next rank to train when your skill is capped at "cap".
-- trainers: words a trainer's title must have to teach it (nil = any trainer
-- of that profession). Crafting trainers are titled by their own rank, and
-- teach the rank below it (an "Artisan Leatherworker" teaches Expert).
-- skill: when it opens. gather: herbalism, mining and skinning open at a lower
-- level (Icy Veins' Forever table, Dec 28).
local RANKS = {
    [75]  = { name = "Journeyman", cap = 150, level = 10, gather = 1, skill = 50 },
    [150] = { name = "Expert",     cap = 225, level = 20, gather = 10, skill = 125, craftTrainers = { "artisan", "master" } },
    [225] = { name = "Artisan",    cap = 300, level = 35, gather = 25, skill = 200, craftTrainers = { "master" } },
}

local profCache, profDirty = nil, true

local function ReadProfessions()
    local list, seen = {}, {}
    local function Add(name, rank, max)
        local p = name and PROFESSION_BY_NAME[tostring(name):lower()]
        if p and not seen[p.key] and rank then
            seen[p.key] = true
            list[#list + 1] = { key = p.key, name = p.name, id = p.id, kind = p.kind, rank = rank, max = max or rank }
        end
    end
    if GetNumSkillLines and GetSkillLineInfo then
        pcall(function()
            for i = 1, GetNumSkillLines() or 0 do
                local name, isHeader, _, rank, _, _, max = GetSkillLineInfo(i)
                if not isHeader then Add(name, rank, max) end
            end
        end)
    end
    if #list == 0 and GetProfessions and GetProfessionInfo then
        pcall(function()
            for _, index in pairs({ GetProfessions() }) do
                if index then
                    local name, _, rank, max = GetProfessionInfo(index)
                    Add(name, rank, max)
                end
            end
        end)
    end
    table.sort(list, function(a, b) return a.name < b.name end)
    return list
end

local function CharKey()
    return (UnitName("player") or "?") .. "-" .. ((GetRealmName and GetRealmName()) or "?")
end

local function Interests()
    if not hubDB then return {} end
    hubDB.interests = hubDB.interests or {}
    hubDB.interests[CharKey()] = hubDB.interests[CharKey()] or {}
    return hubDB.interests[CharKey()]
end

-- ==========================================
-- COPY SETTINGS FROM ANOTHER CHARACTER
-- ==========================================
-- Each character leaves a snapshot of its Aether settings in an account-wide
-- table (AetherHubCharsDB) when it logs in and when it logs out. WoW Forever
-- loads account-wide saved variables (checked in the user's WTF folder, Nov
-- 27), so every character sees every snapshot. Copy marks one as pending and
-- reloads; it's applied as each addon loads, before that addon reads its
-- settings (the Hub loads first: every Aether addon lists it in OptionalDeps).
-- Learned data, waypoints, quest memory and tracker pins are never copied.
-- AetherBars' heldBars (where the pet and stance bars sit while hidden) IS
-- copied (Dec 15): the Edit Mode layout comes along now, so the spots
-- match, and a new character with no pet yet keeps the full-height block
-- for chat and the meter (Sauce's were cut down to two rows).
local COPY = {
    { addon = "AetherBars",       vars = { "AetherBarsDB", "AetherBarsCharDB" },             skip = { cdLearned = true, alignUndo = true, alignXPUndo = true } },
    { addon = "AetherMeter",      vars = { "AetherMeterDB", "AetherMeterCharDB" } },
    { addon = "AetherCoords",     vars = { "AetherCoordsDB", "AetherCoordsCharDB" },         skip = { waypoints = true } },
    { addon = "AetherMarks",      vars = { "AetherMarksDB", "AetherMarksCharDB" },           skip = { learned = true, savedCVars = true } },
    { addon = "AetherItemID",     vars = { "AetherItemIDDB", "AetherItemIDCharDB" },         skip = { known = true, learned = true, statPicks = true }, perChar = { "statPicks" } },
    { addon = "AetherPathfinder", vars = { "AetherPathfinderDB", "AetherPathfinderCharDB" }, skip = { npcs = true, knownFlights = true, mailboxes = true, mine = true } },
    { addon = "AetherFrames",     vars = { "AetherFramesDB" },                                skip = { petPowerBy = true } },
    { addon = "AetherPack",       vars = { "AetherPackDB" } },
    { addon = "AetherChat",       vars = { "AetherChatDB" } },
    { addon = "AetherSkins",      vars = { "AetherSkinsDB" },                                skip = { lastTree = true } },
    { addon = "AetherLedger",     vars = { "AetherLedgerDB" },                               only = { suggest = true, turnInDirections = true, tooltipSpot = true, learnNotice = true } },
}
local COPY_BY = {}
for _, spec in ipairs(COPY) do COPY_BY[spec.addon] = spec end
local HUB_KEYS = { "panels", "minimapAngle", "minimapHidden", "size" }

local function CharsDB()
    if type(AetherHubCharsDB) ~= "table" then AetherHubCharsDB = {} end
    if type(AetherHubCharsDB.chars) ~= "table" then AetherHubCharsDB.chars = {} end
    return AetherHubCharsDB
end

-- Saved setups (user, Nov 30 04:49): a named copy of one character's
-- settings, kept until replaced or deleted (a character's own snapshot is
-- replaced every logout). Stored in AetherHubCharsDB.saves[name]; in the lists
-- and in pending/newFrom their key is "saved:<name>".
local SAVED = "saved:"
local function SavedName(key)
    if type(key) == "string" and key:sub(1, #SAVED) == SAVED then return key:sub(#SAVED + 1) end
    return nil
end
local function Saves()
    local c = CharsDB()
    if type(c.saves) ~= "table" then c.saves = {} end
    return c.saves
end
-- The snapshot behind a list key: a character's or a saved setup's.
local function SnapOf(key)
    local name = SavedName(key)
    if name then return Saves()[name] end
    return type(key) == "string" and CharsDB().chars[key] or nil
end
-- The setup Aether comes with (AetherHub_Defaults.lua), offered in Copy from
-- to everyone: a new player has no other character to copy (user, Dec 25
-- 13:09: "use roast as default ... and allow them to install").
local AETHER = "aether:"
-- How to name a key in a sentence: "Jay" or the saved setup "Soup, Nov 30".
local function WhoOf(key)
    if key == AETHER then return ((AetherHub_Defaults or {}).from or "Aether") .. "'s setup" end
    local name = SavedName(key)
    if name then return 'the saved setup "' .. name .. '"' end
    return tostring(key):match("^([^-]+)") or tostring(key)
end

-- A name we can trust (very early in loading the game may not know it yet).
local function KnownKey()
    local name = UnitName and UnitName("player")
    if not name or name == "" or name == UNKNOWNOBJECT or name == "Unknown" then return nil end
    return CharKey()
end

local function Filtered(src, spec)
    local out = {}
    for k, v in pairs(src) do
        local keep
        if spec.only then keep = spec.only[k] else keep = not (spec.skip and spec.skip[k]) end
        if keep then out[k] = DeepCopy(v) end
    end
    return out
end

-- Key bindings and the Edit Mode layout ride along with a snapshot (user,
-- Nov 30 06:35). Bindings are put back for you (out of combat); the layout
-- can't be (addons can't save Edit Mode layouts), so it opens as text to
-- import. Both are defined further down.
local ActiveEditModeExport, ShowEditModeText, EDIT_MODE_HOW
local GetLastLayout, UseLayoutFrom   -- also defined further down

-- Every binding as { command, key, key, ... } (only those with a key).
local function ReadBindings()
    if not (GetNumBindings and GetBinding) then return nil end
    local list = {}
    for i = 1, GetNumBindings() do
        local r = { GetBinding(i) }
        local cmd = r[1]
        if type(cmd) == "string" and cmd ~= "" and r[3] then
            local e = { cmd }
            for j = 3, #r do if type(r[j]) == "string" and r[j] ~= "" then e[#e + 1] = r[j] end end
            if #e > 1 then list[#list + 1] = e end
        end
    end
    return #list > 0 and list or nil
end

-- Replace this character's bindings with a saved list, then save them to
-- the set in use (account-wide unless Character Specific Key Bindings is
-- ticked). Nothing is saved if anything goes wrong.
local bindsWaiting
local function ApplyBindings(list)
    if type(list) ~= "table" or not (SetBinding and SaveBindings and GetBinding and GetNumBindings) then return false end
    if InCombatLockdown and InCombatLockdown() then bindsWaiting = list; return false end
    local ok = pcall(function()
        for i = 1, GetNumBindings() do
            local r = { GetBinding(i) }
            for j = 3, #r do if type(r[j]) == "string" and r[j] ~= "" then SetBinding(r[j]) end end
        end
        for _, e in ipairs(list) do
            for j = 2, #e do SetBinding(e[j], e[1]) end
        end
    end)
    if ok then
        SaveBindings((GetCurrentBindingSet and GetCurrentBindingSet()) or 1)
    elseif LoadBindings then
        LoadBindings((GetCurrentBindingSet and GetCurrentBindingSet()) or 1)   -- put the old ones back
    end
    bindsWaiting = nil
    return ok
end

local function TakeSnapshot()
    local me = hubDB and KnownKey()
    if not me then return end
    local snap = { t = time and time() or 0, data = {} }
    snap.level = UnitLevel and UnitLevel("player")
    snap.class = UnitClass and select(2, UnitClass("player"))
    snap.className = UnitClass and UnitClass("player")
    snap.faction = UnitFactionGroup and UnitFactionGroup("player")
    for _, spec in ipairs(COPY) do
        local src = _G[spec.vars[1]]
        if IsLoaded(spec.addon) and type(src) == "table" then
            local d = Filtered(src, spec)
            for _, k in ipairs(spec.perChar or {}) do
                if type(src[k]) == "table" and src[k][me] ~= nil then d["@" .. k] = DeepCopy(src[k][me]) end
            end
            snap.data[spec.addon] = d
        end
    end
    local hub = {}
    for _, k in ipairs(HUB_KEYS) do hub[k] = DeepCopy(hubDB[k]) end
    if type(hubDB.interests) == "table" and hubDB.interests[me] then hub.interests = DeepCopy(hubDB.interests[me]) end
    snap.data.AetherHub = hub
    -- bindings may not be loaded yet very early: keep the last ones then
    local old = CharsDB().chars[me]
    snap.binds = ReadBindings() or (type(old) == "table" and old.binds) or nil
    -- the layout: read now, else this session's last good read, else the
    -- last snapshot's (the game may not answer at logout)
    local ok, text, name = pcall(function() if ActiveEditModeExport then return ActiveEditModeExport() end end)
    if not ok then text, name = nil, nil end
    local last = GetLastLayout and GetLastLayout()
    if not (text or name) and last then text, name = last.text, last.name end
    if not (text or name) and type(old) == "table" then text, name = old.editMode, old.editModeName end
    snap.editMode, snap.editModeName = text, name
    CharsDB().chars[me] = snap
end

-- The snapshot a pending copy (or a new character) should take, if any.
local function PendingSnap()
    local c = CharsDB()
    local p = c.pending
    if type(p) ~= "table" or not p.from then return nil end
    local me = KnownKey()
    if p.to and me and p.to ~= me then return nil end   -- meant for another character
    local snap = SnapOf(p.from)
    return type(snap) == "table" and type(snap.data) == "table" and snap or nil
end

-- Into an addon's saved tables, as it loads. Its account table always; its
-- per-character table only when it already has something (an addon uses
-- that one first when it isn't empty, so an empty one stays empty).
local function ApplyCopy(addon)
    local snap = PendingSnap()
    local spec = COPY_BY[addon]
    local d = snap and spec and snap.data[addon]
    if type(d) ~= "table" then return end
    for i, var in ipairs(spec.vars) do
        local target = _G[var]
        if type(target) ~= "table" and i == 1 then target = {}; _G[var] = target end
        if type(target) == "table" and (i == 1 or next(target) ~= nil) then
            for k, v in pairs(d) do
                if not (type(k) == "string" and k:sub(1, 1) == "@") then target[k] = DeepCopy(v) end
            end
        end
    end
end

-- The Hub's own settings, right after the Hub loads.
local function CopyOnHubLoaded()
    local c = CharsDB()
    -- a brand-new character starts from the chosen one
    if hubCharWasEmpty and not c.pending and c.newFrom and SnapOf(c.newFrom) then
        c.pending = { from = c.newFrom, auto = true }
    end
    local snap = PendingSnap()
    local hub = snap and snap.data.AetherHub
    if type(hub) ~= "table" then return end
    for _, k in ipairs(HUB_KEYS) do if hub[k] ~= nil then hubDB[k] = DeepCopy(hub[k]) end end
end

-- At login the name is certain: per-character picks (Interests, ItemID's
-- stats) go under it, then the copy is done.
local function FinishCopy()
    local c = CharsDB()
    local snap = PendingSnap()
    local p = c.pending
    if snap then
        local me = CharKey()
        local hub = snap.data.AetherHub
        if type(hub) == "table" and type(hub.interests) == "table" then
            hubDB.interests = hubDB.interests or {}
            hubDB.interests[me] = DeepCopy(hub.interests)
        end
        for _, spec in ipairs(COPY) do
            local d = snap.data[spec.addon]
            local target = _G[spec.vars[1]]
            if type(d) == "table" and type(target) == "table" then
                for _, k in ipairs(spec.perChar or {}) do
                    if d["@" .. k] ~= nil then
                        target[k] = type(target[k]) == "table" and target[k] or {}
                        target[k][me] = DeepCopy(d["@" .. k])
                    end
                end
            end
        end
        if snap.data.AetherPathfinder and AetherPathfinder_API and AetherPathfinder_API.UseFilters then AetherPathfinder_API.UseFilters() end
        print(PREFIX .. (p.auto and "new character: " or "") .. "settings copied from " .. WhoOf(p.from) .. ".")
        -- key bindings: a moment after login (they load around now), out of combat
        local binds, layout, who = snap.binds, snap.editMode, WhoOf(p.from)
        local function Binds()
            if type(binds) ~= "table" then
                print(PREFIX .. "no key bindings in " .. who .. " (saved before bindings were included).")
            elseif ApplyBindings(binds) then
                print(PREFIX .. "key bindings copied from " .. who .. ".")
                TakeSnapshot()
            elseif bindsWaiting then
                print(PREFIX .. "key bindings from " .. who .. " will be copied when combat ends.")
            end
        end
        local layoutName = snap.editModeName
        local function Layout()
            if UseLayoutFrom then UseLayoutFrom(layoutName, layout, who) end
        end
        if C_Timer then
            C_Timer.After(2, Binds)
            C_Timer.After(3, Layout)
        else
            Binds(); Layout()
        end
    end
    c.pending = nil
    TakeSnapshot()
end

-- ==========================================
-- AETHER DEFAULT SETTINGS (user, Nov 29)
-- ==========================================
-- AetherHub_Defaults.lua holds the user's own settings (Soup's, Nov 29) as
-- the starting point for everyone: an addon with no saved settings yet gets
-- them as it loads (the same way Copy Settings works). Class and profession
-- picks and values the addons set up themselves aren't in there, and are
-- kept when you restore the defaults. Positions are fitted to your screen:
-- each one keeps its distance from the nearest screen edge (or the middle).

-- Kept as they are on Restore (in step with SKIP in tools/gen_hub_defaults.py).
local DEFAULTS_SKIP = {
    AetherItemID = { statPicks = true, statWeights = true },
    AetherPathfinder = { trainerClass = true, mine = true, allTypes = true, fishSpots = true },
    AetherPack = { locked = true },
    AetherFrames = { petPowerBy = true, portraitPose = true },
    AetherChat = { fontSize = true }, AetherMeter = { dockSpot = true },
    AetherBars = { noDim191 = true, sideFix1134 = true, alignUndo = true, alignXPUndo = true },
}

local function Defaults() return type(AetherHub_Defaults) == "table" and AetherHub_Defaults or nil end

-- Your screen in UI units (UIParent), or nil if the game doesn't know yet.
local function Screen()
    local w = UIParent and UIParent.GetWidth and UIParent:GetWidth()
    local h = UIParent and UIParent.GetHeight and UIParent:GetHeight()
    if type(w) == "number" and type(h) == "number" and w > 200 and h > 200 then return w, h end
end

-- One coordinate, from a screen `from` long to one `to` long: near the low
-- edge it stays put, near the high edge it keeps its distance from that
-- edge, in between it keeps its distance from the middle.
local function FitOne(v, from, to)
    if type(v) ~= "number" or not from or not to or from == to then return v end
    local nv
    if v < from / 3 then nv = v
    elseif v > from * 0.6 then nv = v + (to - from)
    else nv = v + (to - from) / 2 end
    return math.max(0, math.min(to, nv))
end

-- Fit every saved position in one addon's defaults (a copy) to this screen.
local function FitDefaults(addon, d)
    local def = Defaults()
    local W0, H0 = def and def.screen and def.screen[1], def and def.screen and def.screen[2]
    local W, H = Screen()
    if not (W0 and H0 and W and H) or (math.abs(W - W0) < 1 and math.abs(H - H0) < 1) then return d end
    local function xy(t, xi, yi)
        if type(t) == "table" then t[xi] = FitOne(t[xi], W0, W); t[yi] = FitOne(t[yi], H0, H) end
    end
    if addon == "AetherFrames" and type(d.pos) == "table" then
        for _, t in pairs(d.pos) do xy(t, 1, 2) end
    elseif addon == "AetherPack" then
        xy(d.pos, 1, 2)
        xy(d.bagStack, 1, 2)
        if type(d.bagPos) == "table" then for _, t in pairs(d.bagPos) do xy(t, 1, 2) end end
    elseif addon == "AetherMeter" and type(d.positions) == "table" then
        for _, t in pairs(d.positions) do xy(t, "left", "top") end
    elseif addon == "AetherBars" then
        if type(d.align) == "table" then for _, t in pairs(d.align) do xy(t, 1, 2) end end
        if type(d.xp) == "table" then
            -- the bar's middle keeps its place, not its left end
            local w = d.xp.w or 0
            if type(d.xp.left) == "number" then d.xp.left = FitOne(d.xp.left + w / 2, W0, W) - w / 2 end
            d.xp.bottom = FitOne(d.xp.bottom, H0, H)
        end
    elseif addon == "AetherCoords" then
        xy(d.point, 1, 2)
    end
    return d
end

-- A pending restore: true = everything (Restore Aether Default Settings...),
-- or { addons = { name = true }, hub = { key = true } } from one page's
-- Restore Defaults... (Nov 29: the page buttons gave the addons' factory
-- settings, not the Aether defaults).
local function Restoring(addon)
    local p = hubDB and hubDB.defaultsPending
    if p == true then return true end
    return type(p) == "table" and type(p.addons) == "table" and p.addons[addon] == true
end
local function RestoringHub(key)
    local p = hubDB and hubDB.defaultsPending
    if p == true then return true end
    return type(p) == "table" and type(p.hub) == "table" and p.hub[key] == true
end

local function IsNew(addon)
    local spec = COPY_BY[addon]
    if not spec then return false end
    local t = _G[spec.vars[1]]
    if type(t) == "table" and next(t) ~= nil then return false end
    return true
end

-- As an addon loads (after any backup restore or copy): its defaults, if it
-- has no settings yet, or if Restore Aether Default Settings... is pending.
local function ApplyDefaults(addon)
    local def = Defaults()
    local spec = COPY_BY[addon]
    local d = def and def.data and spec and def.data[addon]
    if type(d) ~= "table" then return end
    local restoring = Restoring(addon)
    if not restoring and not IsNew(addon) then return end
    d = FitDefaults(addon, DeepCopy(d))
    -- the account table always; a per-character table only when it has
    -- something (the addon uses that one first then), as with Copy Settings
    for i, var in ipairs(spec.vars) do
        local target = _G[var]
        if type(target) ~= "table" and i == 1 then target = {}; _G[var] = target end
        if type(target) == "table" and (i == 1 or next(target) ~= nil) then
            if restoring then
                -- settings back to the defaults; learned data, waypoints and
                -- the class and profession picks stay
                local keep = DEFAULTS_SKIP[addon] or {}
                for k in pairs(target) do
                    local kept = keep[k] or (spec.skip and spec.skip[k]) or (spec.only and not spec.only[k])
                    if not kept then target[k] = nil end
                end
            end
            for k, v in pairs(d) do target[k] = DeepCopy(v) end
        end
    end
end

-- The Hub's own settings from the defaults (fresh install or restore).
local function DefaultsOnHubLoaded()
    local def = Defaults()
    local hub = def and def.data and def.data.AetherHub
    if type(hub) ~= "table" then return end
    if not (hubWasNew or hubDB.defaultsPending) then return end
    for _, k in ipairs(HUB_KEYS) do
        if hubWasNew or RestoringHub(k) then
            if hub[k] ~= nil then hubDB[k] = DeepCopy(hub[k]) elseif not hubWasNew then hubDB[k] = nil end
        end
    end
    -- the Hub window must fit a smaller screen
    local _, H = Screen()
    if H and type(hubDB.size) == "table" and hubDB.size[2] and hubDB.size[2] > H - 40 then
        hubDB.size = { hubDB.size[1], math.floor(H - 40) }
    end
    if hubWasNew and def.editMode then hubDB.editModePopup = true end
end

local function FinishDefaults()
    if hubDB and hubDB.defaultsPending then
        local all = hubDB.defaultsPending == true
        if Restoring("AetherPathfinder") and AetherPathfinder_API and AetherPathfinder_API.UseFilters then AetherPathfinder_API.UseFilters() end
        hubDB.defaultsPending = nil
        print(PREFIX .. (all and "Aether default settings restored." or "this page's settings are back to the Aether defaults."))
    end
end

-- ----- Edit Mode layout -----
-- Blizzard's Edit Mode layouts can't be saved by an addon (SaveLayouts is
-- for Blizzard's own code), so the Aether layout is given as an export
-- string to import by hand. Your own active layout's string is kept at each
-- logout (AetherHubDB.editModeExport), so you can copy it from the Hub too.
-- Custom layouts belong to the whole account, though, so Copy Settings
-- switches to the source's layout by name (C_EditMode.SetActiveLayout,
-- which addons may call) and only falls back to the text when this account
-- doesn't have it (Dec 15: Sauce kept Blizzard's default bars after a copy).

-- Every layout as Blizzard lists them in Edit Mode (its presets first),
-- the index of the active one, and how many presets come first. Blizzard's
-- own list (EditModeManagerFrame.layoutInfo) is used when it's there, so
-- no guessing at the number of presets; else C_EditMode's custom list.
local function EditModeLayouts()
    local em = EditModeManagerFrame
    local li = em and rawget(em, "layoutInfo")
    if type(li) == "table" and type(li.layouts) == "table" and #li.layouts > 0
        and type(li.activeLayout) == "number" and li.layouts[li.activeLayout] then
        return li.layouts, li.activeLayout, 0
    end
    local E = C_EditMode
    if not (E and E.GetLayouts) then return nil end
    local ok, info = pcall(E.GetLayouts)
    if not ok or type(info) ~= "table" or type(info.layouts) ~= "table" then return nil end
    local presets = (Enum and Enum.EditModePresetLayoutsMeta and Enum.EditModePresetLayoutsMeta.NumValues) or 2
    return info.layouts, info.activeLayout, presets
end

-- The active layout: its export string (nil for Blizzard's presets) and name.
local lastLayout        -- the last good read this session ({ text, name })
function ActiveEditModeExport()
    local list, active, presets = EditModeLayouts()
    if not (list and type(active) == "number") then return nil end
    local layout = list[active - presets]
    if type(layout) ~= "table" then return nil end
    local name = layout.layoutName
    local str
    if C_EditMode and C_EditMode.ConvertLayoutInfoToString then
        local ok2, s = pcall(C_EditMode.ConvertLayoutInfoToString, layout)
        if ok2 and type(s) == "string" and s ~= "" then str = s end
    end
    if str or name then lastLayout = { text = str, name = name } end
    return str, name
end

-- Switch this character to the layout with that name, if the account has
-- it. "on" = now in use (or already was), "missing", "wait" (combat, or the
-- game hasn't loaded its layouts yet), or "failed".
local function UseEditModeLayout(name)
    if type(name) ~= "string" or name == "" then return "missing" end
    if InCombatLockdown and InCombatLockdown() then return "wait" end
    local list, active, presets = EditModeLayouts()
    if not list then return "wait" end
    for i, l in ipairs(list) do
        if type(l) == "table" and l.layoutName == name then
            local index = i + presets
            if index == active then return "on" end
            if not (C_EditMode and C_EditMode.SetActiveLayout) then return "failed" end
            local ok = pcall(C_EditMode.SetActiveLayout, index)
            return ok and "on" or "failed"
        end
    end
    -- Blizzard's own presets aren't in C_EditMode's list
    if presets > 0 and C_EditMode and C_EditMode.SetActiveLayout then
        for i, preset in ipairs({ LAYOUT_STYLE_MODERN or "Modern", LAYOUT_STYLE_CLASSIC or "Classic" }) do
            if name == preset and i <= presets then
                if i == active then return "on" end
                return pcall(C_EditMode.SetActiveLayout, i) and "on" or "failed"
            end
        end
    end
    return "missing"
end

local function SaveEditModeExport()
    if not hubDB then return end
    local str, name = ActiveEditModeExport()
    if str then hubDB.editModeExport = { text = str, name = name, t = time and time() or 0 } end
    local W, H = Screen()
    if W then hubDB.screen = { math.floor(W * 100 + 0.5) / 100, math.floor(H * 100 + 0.5) / 100 } end
end

GetLastLayout = function() return lastLayout end

-- Copy Settings: put the source's layout in use (bar sizes, which bars show,
-- the bag bar, and where things sit), then let the bars, chat and meter
-- settle on it. Waits out combat and a game that hasn't loaded its layouts;
-- if the account doesn't have that layout, its text opens to import.
local layoutWaiting     -- { name, text, who, tries } while waiting
UseLayoutFrom = function(name, text, who)
    layoutWaiting = nil
    local result = UseEditModeLayout(name)
    if result == "on" then
        print(PREFIX .. 'Edit Mode layout "' .. name .. '" from ' .. who .. " is in use (bar sizes and places).")
        local function Settle()
            if AetherBars_Reapply then pcall(AetherBars_Reapply) end
            TakeSnapshot()
        end
        if C_Timer then C_Timer.After(1, Settle); C_Timer.After(3, Settle) else Settle() end
        return
    end
    if result == "wait" then
        layoutWaiting = { name = name, text = text, who = who }
        return
    end
    if type(text) == "string" and text ~= "" and ShowEditModeText then
        ShowEditModeText("Edit Mode layout from " .. who, text,
            "This account doesn't have that layout, so import it by hand. " .. EDIT_MODE_HOW)
    elseif type(name) == "string" and name ~= "" then
        print(PREFIX .. 'couldn\'t switch to the Edit Mode layout "' .. name .. '" from ' .. who ..
            ". Pick it in Esc > Edit Mode > Layout.")
    else
        print(PREFIX .. "no Edit Mode layout in " .. who .. ", so the bars keep this character's layout.")
    end
end

-- A waiting layout switch: try again (combat ended, or layouts arrived).
local function RetryLayout()
    local w = layoutWaiting
    if not w then return end
    if InCombatLockdown and InCombatLockdown() then return end
    w.tries = (w.tries or 0) + 1
    if w.tries > 5 then
        layoutWaiting = nil
        print(PREFIX .. 'couldn\'t switch to the Edit Mode layout "' .. tostring(w.name) .. '" from ' .. w.who ..
            ". Pick it in Esc > Edit Mode > Layout.")
        return
    end
    local tries = w.tries
    UseLayoutFrom(w.name, w.text, w.who)
    if layoutWaiting then layoutWaiting.tries = tries end
end
AetherHub_RetryLayout = RetryLayout

local editModeBox
function ShowEditModeText(title, text, how)
    if not editModeBox then
        local f = CreateFrame("Frame", "AetherHubEditModeText", UIParent, "BackdropTemplate")
        f:SetSize(460, 230)
        f:SetPoint("CENTER")
        f:SetFrameStrata("DIALOG")
        f:EnableMouse(true)
        f:SetMovable(true)
        f:RegisterForDrag("LeftButton")
        f:SetScript("OnDragStart", f.StartMoving)
        f:SetScript("OnDragStop", f.StopMovingOrSizing)
        if AetherDecorate then pcall(AetherDecorate, f) elseif f.SetBackdrop then
            f:SetBackdrop({ bgFile = "Interface\\Buttons\\WHITE8x8", edgeFile = "Interface\\Buttons\\WHITE8x8", edgeSize = 1 })
            f:SetBackdropColor(0.04, 0.07, 0.16, 0.95); f:SetBackdropBorderColor(0.3, 0.6, 1, 1)
        end
        f.title = f:CreateFontString(nil, "OVERLAY", "AetherFontHighlight")
        f.title:SetPoint("TOP", 0, -12)
        f.title:SetTextColor(1, 0.69, 0)
        f.how = f:CreateFontString(nil, "OVERLAY", "AetherFontHighlight")
        f.how:SetPoint("TOPLEFT", 16, -36); f.how:SetPoint("TOPRIGHT", -16, -36)
        f.how:SetJustifyH("LEFT")
        local scroll = CreateFrame("ScrollFrame", nil, f, "UIPanelScrollFrameTemplate")
        scroll:SetPoint("TOPLEFT", 16, -96); scroll:SetPoint("BOTTOMRIGHT", -34, 44)
        local edit = CreateFrame("EditBox", nil, scroll)
        edit:SetMultiLine(true); edit:SetAutoFocus(false); edit:SetFontObject("ChatFontNormal")
        edit:SetWidth(400)
        edit:SetScript("OnEscapePressed", function() f:Hide() end)
        scroll:SetScrollChild(edit)
        f.edit = edit
        local sel = CreateFrame("Button", nil, f, "UIPanelButtonTemplate")
        sel:SetSize(130, 22); sel:SetPoint("BOTTOMLEFT", 16, 14); sel:SetText("Select Text")
        sel:SetScript("OnClick", function() edit:SetFocus(); edit:HighlightText() end)
        local close = CreateFrame("Button", nil, f, "UIPanelButtonTemplate")
        close:SetSize(90, 22); close:SetPoint("BOTTOMRIGHT", -16, 14); close:SetText("Close")
        close:SetScript("OnClick", function() f:Hide() end)
        tinsert(UISpecialFrames, "AetherHubEditModeText")
        editModeBox = f
    end
    editModeBox.title:SetText(title)
    editModeBox.how:SetText(how)
    editModeBox.edit:SetText(text)
    editModeBox:Show()
    editModeBox.edit:SetFocus()
    editModeBox.edit:HighlightText()
end

EDIT_MODE_HOW = "Press Ctrl+C to copy it. Then Esc > Edit Mode > the Layout list > Import, " ..
    "press Ctrl+V, name it, and save. Pick \"Account\" so all your characters use it."

local function ShowAetherEditMode()
    local def = Defaults()
    if not (def and def.editMode) then
        print(PREFIX .. "this version doesn't come with an Aether Edit Mode layout yet.")
        return
    end
    ShowEditModeText("The Aether Edit Mode layout", def.editMode,
        "Aether's action bars and chat are placed with Blizzard's Edit Mode. " .. EDIT_MODE_HOW)
end

local function ShowMyEditMode()
    local mine = ActiveEditModeExport()
    if not mine and hubDB and type(hubDB.editModeExport) == "table" then mine = hubDB.editModeExport.text end
    if not mine then
        print(PREFIX .. "no Edit Mode layout of yours to show (a Blizzard preset is in use, or the game doesn't share it).")
        return
    end
    ShowEditModeText("Your Edit Mode layout", mine, "To use it on another account or share it: " .. EDIT_MODE_HOW)
end

-- First login after a fresh install: offer the Aether layout once.
local function EditModePopupSoon()
    -- Aether's setup was picked in Copy from: its bar layout too (switched to
    -- when this account has it, else its text opens to import).
    if hubDB and hubDB.aetherLayout then
        hubDB.aetherLayout, hubDB.editModePopup = nil, nil
        local def = Defaults()
        if C_Timer and def and (def.editMode or def.editModeName) then
            C_Timer.After(6, function() UseLayoutFrom(def.editModeName, def.editMode, WhoOf(AETHER)) end)
        end
        return
    end
    if not (hubDB and hubDB.editModePopup) then return end
    hubDB.editModePopup = nil
    if C_Timer then C_Timer.After(6, function()
        if InCombatLockdown and InCombatLockdown() then return end
        ShowAetherEditMode()
    end) end
end

AetherHub_Defaults_API = {
    Has = function() return Defaults() ~= nil end,
    From = function() local d = Defaults(); return d and d.from end,
    Restore = function(addons, hubKeys)
        if not hubDB then return end
        if addons then
            local a, h = {}, {}
            for _, n in ipairs(addons) do a[n] = true end
            for _, k in ipairs(hubKeys or {}) do h[k] = true end
            hubDB.defaultsPending = { addons = a, hub = h }
        else
            hubDB.defaultsPending = true
        end
        AetherHub_AskReload("Aether's default settings will be restored.")
    end,
    ShowAether = ShowAetherEditMode,
    ShowMine = ShowMyEditMode,
    HasAetherEditMode = function() local d = Defaults(); return d and d.editMode ~= nil end,
    _fit = FitOne, _save = SaveEditModeExport,
}

-- Characters with a snapshot, for the Hub's lists: { {key, label}, ... }.
local function SnapshotList(includeMe)
    local list, me = {}, KnownKey()
    for key, snap in pairs(CharsDB().chars) do
        if includeMe or key ~= me then
            local name = key:match("^([^-]+)") or key
            local bits = {}
            if snap.level then bits[#bits + 1] = "level " .. snap.level end
            if snap.className then bits[#bits + 1] = snap.className end
            list[#list + 1] = { key, name .. (#bits > 0 and (" (" .. table.concat(bits, " ") .. ")") or "") }
        end
    end
    table.sort(list, function(a, b) return a[2] < b[2] end)
    -- saved setups after the characters, on every character
    local saved = {}
    for name in pairs(Saves()) do saved[#saved + 1] = name end
    table.sort(saved)
    for _, name in ipairs(saved) do list[#list + 1] = { SAVED .. name, "Saved: " .. name } end
    -- (not in "New characters start with": includeMe)
    if not includeMe and Defaults() then table.insert(list, 1, { AETHER, WhoOf(AETHER) .. " (default)" }) end
    return list
end

-- "Soup, Nov 30": the name a new saved setup gets unless you type another.
local MONTHS = { "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec" }
local function DefaultSaveName()
    local who = (UnitName and UnitName("player")) or "Setup"
    local d = date and date("*t")
    if type(d) == "table" and d.month and d.day then return who .. ", " .. MONTHS[d.month] .. " " .. d.day end
    return who
end
local function CleanName(name)
    name = tostring(name or ""):gsub("|", ""):match("^%s*(.-)%s*$") or ""
    if #name > 40 then name = name:sub(1, 40) end
    return name
end

-- For the Hub page and tests.
AetherHub_Copy = {
    Take = function() TakeSnapshot() end,
    List = SnapshotList,
    -- The one picked until you choose: Roast on the account he's on (as he is
    -- today), else the setup Aether comes with.
    Default = function()
        local def, me = Defaults(), KnownKey()
        if not def then return nil end
        for key in pairs(CharsDB().chars) do
            if key ~= me and key:match("^([^-]+)") == def.from then return key end
        end
        return AETHER
    end,
    IsAether = function(key) return key == AETHER end,
    -- The question asked before copying.
    Ask = function(key)
        if key == AETHER then
            return "Install " .. WhoOf(key) .. "? It replaces your Aether settings. You'll type /reload to finish; then you get the bar layout for Edit Mode too. Your key bindings, waypoints, and learned data stay."
        end
        return "Copy all Aether settings and key bindings from " .. WhoOf(key) .. "? You'll type /reload to finish. Your key bindings and Edit Mode layout (bar sizes and places) are replaced. Waypoints and learned data stay."
    end,
    Start = function(from)
        if from == AETHER then
            if not (Defaults() and hubDB) then return false end
            CharsDB().pending = nil                 -- the last pick counts
            hubDB.defaultsPending, hubDB.aetherLayout = true, true
            AetherHub_AskReload(WhoOf(from):gsub("^%l", string.upper) .. " is ready to install.")
            return true
        end
        if not from or not SnapOf(from) then return false end
        TakeSnapshot()
        CharsDB().pending = { from = from, to = KnownKey() }
        if hubDB and hubDB.aetherLayout then hubDB.defaultsPending, hubDB.aetherLayout = nil, nil end
        AetherHub_AskReload("The settings from " .. WhoOf(from) .. " are ready to copy.")
        return true
    end,
    GetNewFrom = function() return CharsDB().newFrom end,
    SetNewFrom = function(key) CharsDB().newFrom = key end,
    Forget = function(key) CharsDB().chars[key] = nil; if CharsDB().newFrom == key then CharsDB().newFrom = nil end end,
    -- saved setups
    IsSaved = function(key) return SavedName(key) ~= nil end,
    Who = WhoOf,
    DefaultName = DefaultSaveName,
    Clean = CleanName,
    Exists = function(name) return Saves()[CleanName(name)] ~= nil end,
    -- This character's settings as they are right now, under that name.
    Save = function(name)
        name = CleanName(name)
        if name == "" then return nil end
        TakeSnapshot()
        local me = KnownKey()
        local snap = me and CharsDB().chars[me]
        if type(snap) ~= "table" then return nil end
        local copy = DeepCopy(snap)
        copy.t = time and time() or 0
        copy.by = me
        Saves()[name] = copy
        return SAVED .. name
    end,
    Delete = function(key)
        local name = SavedName(key)
        if not name then return false end
        Saves()[name] = nil
        local c = CharsDB()
        if c.newFrom == key then c.newFrom = nil end
        return true
    end,
}

local function GetProfile()
    if profDirty or not profCache then
        profCache, profDirty = ReadProfessions(), false
    end
    local className, classToken, classID = UnitClass("player")
    local raceName, raceToken, raceID = UnitRace("player")
    return {
        name = UnitName("player"), level = UnitLevel("player"),
        className = className, class = classToken, classID = classID,
        raceName = raceName, race = raceToken, raceID = raceID,
        faction = UnitFactionGroup("player"),
        professions = profCache,
    }
end

-- What to train next for a profession entry from GetProfile(), or nil when
-- it isn't open yet or is maxed out. Open: skill 50, 125 and 200, well before
-- the cap (user Dec 28: "the reminder for fishing popped up once I reached
-- 70"; it used to wait for 5 points below the cap). Artisan fishing, cooking
-- and first aid come from a quest that opens at the cap itself, 225, so
-- those still speak up 5 points early.
local function NextRank(prof)
    local rank = RANKS[prof.max]
    if not rank then return nil end
    local info = PROFESSION_BY_NAME[prof.name:lower()]
    local opens = (info and info.kind == "second" and prof.max == 225) and 220 or rank.skill
    if prof.rank < opens then return nil end
    return {
        name = rank.name, cap = rank.cap, level = (info and info.kind == "gather") and rank.gather or rank.level,
        full = prof.rank >= prof.max - 5,          -- about to stop gaining skill
        trainerWords = info and info.words,
        titleWords = (info and info.kind == "craft") and rank.craftTrainers or nil,
        fromBook = info and info.kind == "second" and prof.max >= 150,   -- Expert/Artisan cooking, first aid, fishing
    }
end

-- This character, for settings kept per character: its GUID once you're in
-- the world (names can repeat across realms, and the realm name isn't always
-- there early on).
local function Who()
    local g = UnitGUID and UnitGUID("player")
    if type(g) == "string" and g ~= "" then return g end
end

-- Suggestions that follow your professions are on Auto until you tick or
-- untick them (Dec 2026); the rest default to on, as before.
local function HasProfession(me, key)
    for _, prof in ipairs(me.professions) do if prof.key == key then return true end end
    return false
end
local INTEREST_AUTO = {
    rankUps    = function(me) return #me.professions > 0 end,
    profQuests = function(me) return #me.professions > 0 end,
    newRecipes = function(me) return #me.professions > 0 end,
    skinning   = function(me) return HasProfession(me, "skinning") end,
}
local function InterestAuto(key)
    local f = INTEREST_AUTO[key]
    if f then return f(GetProfile()) and true or false end
    return true
end
local function Interest(key)
    local v = Interests()[key]
    if v ~= nil then return v and true or false end
    return InterestAuto(key)
end

-- When you learn or drop a profession, each addon whose Auto settings change
-- says what changed, and you get one line in chat (only you see it; it waits
-- until you're out of combat). Addons add a function with
-- AetherHub_Profile.OnChange(fn): fn("learned" or "dropped", prof) returns a
-- short phrase ("its trainers are on your map") or nil.
local changeFns, waitingNotes = {}, {}
local function SayNote(text)
    if InCombatLockdown and InCombatLockdown() then
        waitingNotes[#waitingNotes + 1] = text
    else
        print(PREFIX .. text)
    end
end
local function JoinPhrases(list)
    if #list == 1 then return list[1] end
    return table.concat(list, ", ", 1, #list - 1) .. (#list > 2 and "," or "") .. " and " .. list[#list]
end
local function CheckForChanges()
    if not hubDB then return end
    local who = Who()
    if not who then return end
    -- right after login the skills list can still be empty: wait for it
    if GetNumSkillLines and (GetNumSkillLines() or 0) == 0 then return end
    profDirty = true
    local me = GetProfile()
    local now = {}
    for _, prof in ipairs(me.professions) do now[prof.key] = prof.name end
    hubDB.charState = type(hubDB.charState) == "table" and hubDB.charState or {}
    local was = hubDB.charState[who]
    hubDB.charState[who] = { profs = now }
    if type(was) ~= "table" or type(was.profs) ~= "table" then return end   -- first look: just remember
    local changed = false
    local function Tell(kind, key, name)
        changed = true
        local phrases = {}
        for _, fn in ipairs(changeFns) do
            local ok, phrase = pcall(fn, kind, { key = key, name = name })
            if ok and type(phrase) == "string" and phrase ~= "" then phrases[#phrases + 1] = phrase end
        end
        if #phrases > 0 then
            SayNote((kind == "learned" and "Learned " or "Dropped ") .. name .. ": " .. JoinPhrases(phrases) .. ".")
        end
    end
    for key, name in pairs(now) do if not was.profs[key] then Tell("learned", key, name) end end
    for key, name in pairs(was.profs) do if not now[key] then Tell("dropped", key, name) end end
    if changed then
        if AetherLedger_API and AetherLedger_API.Refresh then pcall(AetherLedger_API.Refresh) end
        if AetherHub_RebuildPage then AetherHub_RebuildPage("Character") end
    end
end
local checkSoon = false
local function CheckSoon(delay)
    if checkSoon then return end
    checkSoon = true
    C_Timer.After(delay or 1, function() checkSoon = false; CheckForChanges() end)
end

-- AetherLedger's suggestions are the Hub's own settings, so the Hub says
-- what changed for them.
changeFns[#changeFns + 1] = function(kind, prof)
    if not (C_AddOns and C_AddOns.IsAddOnLoaded and C_AddOns.IsAddOnLoaded("AetherLedger")) then return end
    local list = {}
    local me = GetProfile()
    if Interests().profQuests == nil and prof.key ~= "skinning" then
        if kind == "learned" then list[#list + 1] = "Ledger suggests its quests"
        elseif #me.professions == 0 then list[#list + 1] = "Ledger stops suggesting profession quests" end
    end
    if prof.key == "skinning" and Interests().skinning == nil then
        list[#list + 1] = kind == "learned" and "Ledger shows where to skin" or "Ledger stops showing where to skin"
    end
    return #list > 0 and JoinPhrases(list) or nil
end

AetherHub_Profile = {
    Get = GetProfile,
    NextRank = NextRank,
    PROFESSIONS = PROFESSIONS,
    Who = Who,
    Interest = Interest,
    SetInterest = function(key, value) Interests()[key] = value and true or false end,
    InterestAuto = InterestAuto,
    InterestIsAuto = function(key) return Interests()[key] == nil end,
    ResetInterest = function(key) Interests()[key] = nil end,
    OnChange = function(fn) if type(fn) == "function" then changeFns[#changeFns + 1] = fn end end,
    Check = CheckForChanges,
}

-- ==========================================
-- WINDOW
-- ==========================================

local WIN_W, WIN_H = 620, 525     -- 525: room for the Debug tab (Nov 25)
local SIDE_W = 160
local PAGE_W = WIN_W - SIDE_W - 24 - 30   -- page content width (room for the scroll bar); grows with the window
local hub, pages, tabs = nil, {}, {}
local SelectPage            -- below (the shared-page links use it)
local UpdateMinimapButton   -- below

local function Backdrop(frame, alpha)
    frame:SetBackdrop({
        bgFile   = "Interface\\ChatFrame\\ChatFrameBackground",
        edgeFile = "Interface\\Tooltips\\UI-Tooltip-Border",
        tile = true, tileSize = 16, edgeSize = 12,
        insets = { left = 4, right = 4, top = 4, bottom = 4 },
    })
    frame:SetBackdropColor(0.05, 0.05, 0.05, alpha or 0.95)
    frame:SetBackdropBorderColor(0.3, 0.7, 1, 1)
end

-- ----- controls -----

local function Track(page, control)
    page.controls[#page.controls + 1] = control
    return control
end

-- How many controls a page has made (for the "More options (n)" counts).
local function Count(page, k) page.n = (page.n or 0) + (k or 1) end

-- SEARCH INDEX (user, Dec 8 15:44, look D1): every control says its name,
-- hover text, and where it is. On a real page it notes its frame (so a
-- search result can scroll to it and flash it); while the index is being
-- made (each page built once, out of sight, every fold open) it adds an
-- entry: label, tip, the pages it's on, and the fold it sits in there.
local searchIndex, indexFold
local function Plain(text)
    if type(text) ~= "string" then return nil end
    return (text:gsub("|c%x%x%x%x%x%x%x%x", ""):gsub("|r", ""))
end
local function Index(page, label, tip, frame, h)
    label = Plain(type(label) == "function" and label() or label)
    if not label or label == "" then return end
    if page.isIndex then
        local e = searchIndex.byLabel[label]
        if not e then
            e = { label = label, pages = {}, fold = {} }
            searchIndex.byLabel[label] = e
            searchIndex[#searchIndex + 1] = e
        end
        if not e.tip and type(tip) == "string" then e.tip = Plain(tip) end
        e.onPage = e.onPage or {}
        if not e.onPage[page.indexKey] then
            e.onPage[page.indexKey] = true
            e.pages[#e.pages + 1] = page.indexKey
        end
        e.fold[page.indexKey] = indexFold or false
    elseif frame then
        page.targets = page.targets or {}
        if not page.targets[label] then page.targets[label] = { frame = frame, h = h or 26 } end
    end
end

-- A one-line explanation when you hover a control.
local function Tip(frame, text)
    if not text or not frame then return end
    frame:HookScript("OnEnter", function(self)
        -- Beside the window, level with the control, so it never covers the page.
        local top, hubTop = self:GetTop(), hub and hub:GetTop()
        if hub and hub:IsShown() and top and hubTop then
            GameTooltip:SetOwner(self, "ANCHOR_NONE")
            GameTooltip:ClearAllPoints()
            GameTooltip:SetPoint("TOPLEFT", hub, "TOPRIGHT", 6, math.min(0, top - hubTop + 4))
        else
            GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
        end
        GameTooltip:SetText(text, 1, 1, 1, 1, true)
        GameTooltip:Show()
    end)
    frame:HookScript("OnLeave", function() GameTooltip:Hide() end)
end


local function AddNote(page, text, getText, minLines)
    local fs = page:CreateFontString(nil, "OVERLAY", "AetherFontHighlight")   -- easy-to-read size
    fs:SetPoint("TOPLEFT", page, "TOPLEFT", 2, page.y)
    fs:SetPoint("RIGHT", page, "RIGHT", -4, 0)
    fs:SetJustifyH("LEFT")
    fs:SetTextColor(0.86, 0.86, 0.86)
    fs:SetText(text)
    page.notes = page.notes or {}
    page.notes[#page.notes + 1] = { fs = fs, y = page.y }   -- for the scroll height
    page.y = page.y - math.max(18 * (minLines or 1), fs:GetStringHeight() + 8)
    if getText then
        Track(page, { Refresh = function() fs:SetText(getText()) end })
    end
end

local function MakeCheck(parent, label)
    -- Aether look: a navy box with a blue edge; when on, a gold fill and gold edge.
    local cb = CreateFrame("CheckButton", nil, parent, "BackdropTemplate")
    cb:SetSize(16, 16)
    if cb.SetBackdrop then
        cb:SetBackdrop({ edgeFile = "Interface\\Buttons\\WHITE8x8", edgeSize = 1 })
        cb:SetBackdropBorderColor(0.3, 0.65, 1, 0.9)
    end
    cb:SetNormalTexture(AetherFill(cb, 0.07, 0.17, 0.32, 0.95))
    local hl = AetherFill(cb, 0.3, 0.65, 1, 0.3)
    hl:SetBlendMode("ADD")
    cb:SetHighlightTexture(hl)
    local function Mark(r, g, b)
        local t = cb:CreateTexture(nil, "ARTWORK")
        t:SetColorTexture(r, g, b, 1)
        t:SetPoint("TOPLEFT", 4, -4)
        t:SetPoint("BOTTOMRIGHT", -4, 4)
        return t
    end
    cb:SetCheckedTexture(Mark(1, 0.69, 0))
    cb:SetDisabledCheckedTexture(Mark(0.45, 0.45, 0.48))
    function cb:UpdateEdge()
        if not self.SetBackdropBorderColor then return end
        if not self:IsEnabled() then self:SetBackdropBorderColor(0.4, 0.4, 0.42, 0.9)
        elseif self:GetChecked() then self:SetBackdropBorderColor(1, 0.69, 0, 1)
        else self:SetBackdropBorderColor(0.3, 0.65, 1, 0.9) end
    end
    AetherHub_Round(cb, 3, { 0.07, 0.17, 0.32, 0.95 })
    local n = cb.GetNormalTexture and cb:GetNormalTexture(); if n then n:SetAlpha(0) end
    hl:SetAlpha(0)                                     -- a rounded hover glow instead
    for _, t in ipairs(RoundShape(cb, "HIGHLIGHT", 0, 3, "fill", BTN.hover)) do t:SetBlendMode("ADD") end
    cb.label = cb:CreateFontString(nil, "OVERLAY", "AetherFontHighlight")
    cb.label:SetPoint("LEFT", cb, "RIGHT", 6, 0)
    cb.label:SetText(label)
    cb:SetHitRectInsets(0, -(cb.label:GetStringWidth() + 6), 0, 0)   -- label is clickable too
    return cb
end

-- get() returns true/false; set(value) applies it.
-- label may be text or a function that returns the text (re-read on refresh).
-- enabled, if given, is a function; the box is grayed out when it returns false.
local function AddCheck(page, label, get, set, x, sameRow, enabled, tip)
    local labelFn = type(label) == "function" and label or nil
    local cb = MakeCheck(page, labelFn and labelFn() or label)
    Tip(cb, tip)
    cb:SetPoint("TOPLEFT", page, "TOPLEFT", (x or 0) + 4, page.y - 4)
    cb:SetScript("OnClick", function(self)
        set(self:GetChecked() and true or false)
        cb:Refresh()
    end)
    function cb:Refresh()
        if labelFn then
            self.label:SetText(labelFn())
            self:SetHitRectInsets(0, -(self.label:GetStringWidth() + 6), 0, 0)
        end
        local on = not enabled or enabled()
        self:SetEnabled(on)
        if on then self.label:SetTextColor(1, 1, 1) else self.label:SetTextColor(0.5, 0.5, 0.5) end
        self:SetChecked(get() and true or false)
        self:UpdateEdge()
    end
    if not sameRow then page.y = page.y - 26 end
    Count(page)
    Index(page, labelFn or label, tip, cb, 24)
    return Track(page, cb)
end

-- Two columns of checkboxes.
local function AddCheckGrid(page, items)
    for i, item in ipairs(items) do
        local col = (i - 1) % 2
        AddCheck(page, item.label, item.get, item.set, col == 0 and 0 or 210, true, item.enabled, item.tip)
        if col == 1 or i == #items then page.y = page.y - 26 end
    end
end

-- A checkbox that follows Auto (your class or professions) until you change
-- it (Your Character, Dec 2026). After its label: a quiet gray "Auto" while
-- it follows; once you've changed it, a blue "Back to Auto" link.
-- isAuto() says which; reset() hands it back to Auto.
local function AddAutoCheck(page, label, get, set, isAuto, reset, enabled, tip)
    local cb = AddCheck(page, label, get, set, nil, true, enabled, tip)
    local link = CreateFrame("Button", nil, page)
    link:SetSize(80, 16)
    local fs = link:CreateFontString(nil, "OVERLAY", "AetherFontHighlightSmall")
    fs:SetPoint("LEFT", link, "LEFT", 0, 0)
    link.fs = fs
    link:SetScript("OnClick", function()
        reset()
        if page:IsShown() then page:GetScript("OnShow")(page) end
    end)
    link:SetScript("OnEnter", function() if not isAuto() then fs:SetTextColor(0.55, 0.8, 1) end end)
    link:SetScript("OnLeave", function() if not isAuto() then fs:SetTextColor(0.3, 0.65, 1) end end)
    Tip(link, "Let this follow your class and professions again.")
    local plain = cb.Refresh
    function cb:Refresh()
        plain(self)
        link:ClearAllPoints()
        link:SetPoint("LEFT", self.label, "RIGHT", 10, 0)
        if isAuto() then
            fs:SetText("Auto"); fs:SetTextColor(0.5, 0.52, 0.58)
            link:EnableMouse(false)
        else
            fs:SetText("Back to Auto"); fs:SetTextColor(0.3, 0.65, 1)
            link:EnableMouse(true)
        end
        link:SetWidth(fs:GetStringWidth() + 4)
    end
    cb.autoLink = link
    page.y = page.y - 26
    return cb
end

-- A slider; values are whole numbers between min and max.
local function AddSlider(page, label, min, max, step, get, set, suffix, tip)
    local title = page:CreateFontString(nil, "OVERLAY", "AetherFontHighlight")
    title:SetPoint("TOPLEFT", page, "TOPLEFT", 4, page.y)
    title:SetText(label)
    Index(page, label, tip, title, 58)
    page.y = page.y - 20

    local s = CreateFrame("Slider", nil, page)
    s:SetOrientation("HORIZONTAL")
    s:SetSize(240, 16)
    s:SetPoint("TOPLEFT", page, "TOPLEFT", 8, page.y)
    s:SetMinMaxValues(min, max)
    s:SetValueStep(step)
    if s.SetObeyStepOnDrag then s:SetObeyStepOnDrag(true) end
    local thumb = s:CreateTexture(nil, "OVERLAY")      -- Aether look: a gold handle
    thumb:SetColorTexture(1, 0.69, 0, 1)
    thumb:SetSize(8, 16)
    s:SetThumbTexture(thumb)
    s:EnableMouse(true)

    local track = s:CreateTexture(nil, "BACKGROUND")
    track:SetColorTexture(0.12, 0.28, 0.5, 0.9)
    track:SetHeight(4)
    track:SetPoint("LEFT", s, "LEFT", 0, 0)
    track:SetPoint("RIGHT", s, "RIGHT", 0, 0)

    Tip(s, tip)
    -- The range at each end, under the track.
    local function Fmt(v) return (math.floor(v * 100 + 0.5) / 100) .. (suffix or "") end
    local lo = s:CreateFontString(nil, "OVERLAY", "AetherFontDisableSmall")
    lo:SetPoint("TOPLEFT", s, "BOTTOMLEFT", 0, 1)
    lo:SetText(Fmt(min))
    local hi = s:CreateFontString(nil, "OVERLAY", "AetherFontDisableSmall")
    hi:SetPoint("TOPRIGHT", s, "BOTTOMRIGHT", 0, 1)
    hi:SetText(Fmt(max))

    -- The value: click it to type an exact number, Enter to apply.
    local valueText = CreateFrame("EditBox", nil, s, "BackdropTemplate")
    valueText:SetSize(54, 20)
    valueText:SetPoint("LEFT", s, "RIGHT", 12, 0)
    valueText:SetAutoFocus(false)
    valueText:SetFontObject("AetherFontHighlight")
    valueText:SetJustifyH("CENTER")
    if valueText.SetBackdrop then
        valueText:SetBackdrop({ bgFile = "Interface\\Buttons\\WHITE8x8", edgeFile = "Interface\\Buttons\\WHITE8x8", edgeSize = 1 })
        valueText:SetBackdropColor(0.07, 0.17, 0.32, 0.95)
        valueText:SetBackdropBorderColor(0.3, 0.65, 1, 0.9)
    end
    AetherHub_Round(valueText, 5)
    Tip(valueText, "Click to type an exact value, then press Enter.")
    valueText:SetScript("OnEnterPressed", function(self)
        local v = tonumber((self:GetText() or ""):match("[%d%.]+"))
        self:ClearFocus()
        if v then
            v = math.max(min, math.min(max, math.floor(v / step + 0.5) * step))
            s:SetValue(v)
        end
        self:SetText(Fmt(s:GetValue()))
    end)
    valueText:SetScript("OnEscapePressed", function(self) self:ClearFocus(); self:SetText(Fmt(s:GetValue())) end)
    valueText:SetScript("OnEditFocusGained", function(self) self:HighlightText() end)

    local pending
    s:SetScript("OnValueChanged", function(self, value)
        value = math.floor(value / step + 0.5) * step
        valueText:SetText(Fmt(value))
        if self.refreshing then return end
        -- Wait until the slider stops moving, then apply once.
        if pending then pending:Cancel() end
        pending = C_Timer.NewTimer(0.2, function() pending = nil; set(value) end)
    end)
    function s:Refresh()
        local value = get()
        self.refreshing = true
        self:SetValue(value)
        self.refreshing = false
        valueText:SetText(Fmt(value))
    end
    page.y = page.y - 36
    Count(page)
    return Track(page, s)
end

-- A row of buttons where one is selected: options = { {value, label}, ... }
local function AddChoice(page, label, options, get, set, tip)
    local title = page:CreateFontString(nil, "OVERLAY", "AetherFontHighlight")
    title:SetPoint("TOPLEFT", page, "TOPLEFT", 4, page.y)
    title:SetText(label)
    Index(page, label, tip, title, 46)
    page.y = page.y - 20

    local buttons, prev = {}, nil
    for _, opt in ipairs(options) do
        local b = AetherButton(page)
        b:SetText(opt[2])
        b:SetSize(math.max(80, b:GetFontString():GetStringWidth() + 20), 20)
        if prev then b:SetPoint("LEFT", prev, "RIGHT", 4, 0)
        else b:SetPoint("TOPLEFT", page, "TOPLEFT", 6, page.y) end
        b.value = opt[1]
        Tip(b, tip)
        buttons[#buttons + 1] = b
        prev = b
    end
    local control = {}
    function control:Refresh()
        local current = get()
        for _, b in ipairs(buttons) do
            SetSelected(b, b.value == current)
        end
    end
    for _, b in ipairs(buttons) do
        b:SetScript("OnClick", function() set(b.value); control:Refresh() end)
    end
    page.y = page.y - 28
    Count(page)
    return Track(page, control)
end

-- A dropdown: a button showing the current choice; clicking it lists the options.
-- options() returns { {value, label}, ... }; getText() is the button's text.
-- After a choice, the whole page refreshes (other labels may depend on it).
local function AddDropdown(page, label, options, get, set, getText, tip)
    local title = page:CreateFontString(nil, "OVERLAY", "AetherFontHighlight")
    title:SetPoint("TOPLEFT", page, "TOPLEFT", 4, page.y - 3)
    title:SetText(label)
    Index(page, label, tip, title, 28)

    local b = AetherButton(page)
    b:SetSize(190, 22)
    b:SetPoint("LEFT", title, "RIGHT", 10, 0)
    Tip(b, tip)
    local control = {}
    function control:Refresh() b:SetText(getText() .. "  |cff4da6ffv|r") end
    b:SetScript("OnClick", function(self)
        MenuUtil.CreateContextMenu(self, function(_, root)
            for _, opt in ipairs(options()) do
                root:CreateRadio(opt[2],
                    function() return get() == opt[1] end,
                    function()
                        set(opt[1])
                        if page:IsShown() then page:GetScript("OnShow")(page) end
                    end)
            end
        end)
    end)
    page.y = page.y - 30
    Count(page)
    return Track(page, control)
end

-- A row of action buttons: list = { {label, onClick}, ... }
local function AddButtons(page, list)
    local prev
    for _, item in ipairs(list) do
        local b = AetherButton(page)
        b:SetText(item[1])
        b:SetSize(math.max(90, b:GetFontString():GetStringWidth() + 24), 22)
        if prev then b:SetPoint("LEFT", prev, "RIGHT", 6, 0)
        else b:SetPoint("TOPLEFT", page, "TOPLEFT", 4, page.y) end
        Tip(b, item[3])
        -- reset / restore / clear: a faint red edge (Hub naming rules)
        local first = item[1]:match("^(%a+)")
        if (first == "Reset" or first == "Restore" or first == "Clear" or first == "Delete") and b.SetBackdropBorderColor then
            b:SetBackdropBorderColor(0.85, 0.3, 0.25, 0.9)
        end
        b:SetScript("OnClick", function()
            item[2]()
            if page:IsShown() then page:GetScript("OnShow")(page) end
        end)
        Index(page, item[1], item[3], b, 26)
        prev = b
    end
    Count(page, #list)
    page.y = page.y - 30
end

-- ==========================================
-- RELOAD HINT
-- ==========================================
-- The few settings that need a reload show a gold "Type /reload or click to
-- apply." at the bottom right of the Hub (and say so once in chat), with a
-- secure Reload button beside it (AetherHub_ShowReload above): Forever
-- blocks addons from calling ReloadUI (Dec 1 17:43), but a button running
-- the macro text /reload is the same as the player's own macro (Dec 3).
local needsReload, toldReload = false, false
local function NeedReload()
    needsReload = true
    if hub and hub.reloadNote then hub.reloadNote:Show() end
    if not toldReload then
        toldReload = true
        print("|cff4da6ffAetherHub:|r A change needs a reload: type |cffffb000/reload|r to apply.")
    end
end

-- ==========================================
-- MINIMAP BUTTON
-- ==========================================
-- A round button on the minimap's edge: left-click opens AetherHub,
-- right-click lists shortcuts, drag slides it around the edge.
local minimapButton

local function PlaceMinimapButton()
    local angle = math.rad(hubDB.minimapAngle or 215)
    local x, y = math.cos(angle), math.sin(angle)
    -- on AetherSkins' ring, sit on the ring itself; otherwise just outside Blizzard's
    local radius = _G.AetherSkins_RingActive and (Minimap:GetWidth() or 140) / 2 * 1.03
        or (Minimap:GetWidth() or 140) / 2 + 6
    local square = GetMinimapShape and GetMinimapShape() == "SQUARE"
    if square then   -- run along the square's edge instead of a circle
        local m = math.max(math.abs(x), math.abs(y))
        x, y = x / m, y / m
    end
    minimapButton:ClearAllPoints()
    minimapButton:SetPoint("CENTER", Minimap, "CENTER", x * radius, y * radius)
end

local function ShortcutMenu(owner)
    if not (MenuUtil and MenuUtil.CreateContextMenu) then AetherHub_Toggle(); return end
    MenuUtil.CreateContextMenu(owner, function(_, root)
        root:CreateTitle("Aether")
        root:CreateButton("Open AetherHub", function() AetherHub_Toggle() end)
        local ledger = AetherLedger_API
        if ledger then
            root:CreateButton("Show Route Now", function() ledger.Check() end)
            root:CreateButton("Go to Next Quest Hub", function() Run("AETHERLEDGER", "go") end)
            root:CreateButton("Clean Up Quest Log", function() ledger.Cleanup() end)
        end
        if AetherPathfinder_Find then
            root:CreateButton("Find an NPC...", function() AetherPathfinder_Find() end)
        end
        if SlashCmdList["AETHERMETER"] then
            root:CreateButton("Show or Hide Meter", function()
                Run("AETHERMETER", (AetherMeterFrame and AetherMeterFrame:IsShown()) and "hide" or "show")
            end)
        end
        root:CreateDivider()
        root:CreateButton("Reset Window Size", function() AetherHub_ResetSize() end)
        root:CreateButton("Hide This Button", function()
            hubDB.minimapHidden = true
            UpdateMinimapButton()
            print(PREFIX .. "minimap button hidden. Turn it back on in AetherHub, Windows & Minimap (/hub skins).")
        end)
    end)
end

-- AetherSkins calls this once its ring is up, so the button moves onto it.
function AetherHub_RefreshMinimapButton()
    if minimapButton and minimapButton:IsShown() then PlaceMinimapButton() end
end

UpdateMinimapButton = function()
    if not hubDB or not Minimap then return end
    if hubDB.minimapHidden then
        if minimapButton then minimapButton:Hide() end
        return
    end
    if not minimapButton then
        local b = CreateFrame("Button", "AetherHubMinimapButton", Minimap)
        b:SetSize(31, 31)
        b:SetFrameStrata("MEDIUM")
        b:SetFrameLevel((Minimap:GetFrameLevel() or 1) + 8)
        local bg = b:CreateTexture(nil, "BACKGROUND")
        bg:SetSize(22, 22)
        bg:SetPoint("CENTER")
        bg:SetColorTexture(0.05, 0.08, 0.14, 1)
        -- the Aether logo (Nov 30: it replaced a borrowed Blizzard spell icon).
        -- On the minimap: logo C (user 16:55), a bolder small version with its
        -- own navy disc and gold rim (minimap look A); the crest keeps aether_logo.
        bg:Hide()
        -- Dec 8: the Wisp (blinks too, user 15:29 "he looks great animated")
        local disc = AetherHub_MakeWisp(b, 27, true)
        disc:SetPoint("CENTER")
        b.wisp = disc
        local hl = b:CreateTexture(nil, "HIGHLIGHT")
        hl:SetAllPoints(disc)
        hl:SetTexture("Interface\\AddOns\\AetherHub\\Media\\btn_disc_gold")
        hl:SetBlendMode("ADD"); hl:SetAlpha(0.3)
        b:RegisterForClicks("LeftButtonUp", "RightButtonUp")
        b:RegisterForDrag("LeftButton")
        b:SetScript("OnClick", function(self, button)
            GameTooltip:Hide()
            if button == "RightButton" then ShortcutMenu(self) else AetherHub_Toggle() end
        end)
        b:SetScript("OnDragStart", function(self)
            self:SetScript("OnUpdate", function()
                local mx, my = Minimap:GetCenter()
                local px, py = GetCursorPosition()
                local scale = Minimap:GetEffectiveScale()
                hubDB.minimapAngle = math.deg(math.atan2(py / scale - my, px / scale - mx)) % 360
                PlaceMinimapButton()
            end)
        end)
        b:SetScript("OnDragStop", function(self) self:SetScript("OnUpdate", nil) end)
        b:SetScript("OnEnter", function(self)
            GameTooltip:SetOwner(self, "ANCHOR_LEFT")
            GameTooltip:AddLine("|cffffb000Bobby|r  |cff9d9d9dAetherHub v" .. Version("AetherHub") .. "|r", 0.3, 0.65, 1)
            GameTooltip:AddLine("Left-click: open AetherHub", 1, 1, 1)
            GameTooltip:AddLine("Right-click: shortcuts", 1, 1, 1)
            GameTooltip:AddLine("Drag: move around the minimap", 0.7, 0.7, 0.7)
            GameTooltip:Show()
        end)
        b:SetScript("OnLeave", function() GameTooltip:Hide() end)
        minimapButton = b
    end
    PlaceMinimapButton()
    minimapButton:Show()
end

-- ==========================================
-- PAGES (Release C, Nov 25: eight tabs grouped by what you see)
-- ==========================================
-- Every option of every Aether addon has a control here; the slash commands
-- still work as a backup. Each page is split into bands (navy strip, gold
-- name, the addon it belongs to on the right).

local ADDONS = { "AetherMeter", "AetherBars", "AetherCoords", "AetherPathfinder", "AetherMarks", "AetherItemID", "AetherLedger", "AetherPack", "AetherChat", "AetherFrames", "AetherSkins", "AetherMacros" }
local PAGES = {
    -- Dec 8 (user: "the hub is once again difficult to follow"): a first page.
    -- First in the list, so a character that has never opened the Hub (no
    -- lastPage yet) lands here; after that it opens to the last page used.
    { key = "Start",     title = "Start here",      side = "First steps, copy a setup", info = "Bring a setup over, the settings most people change, and where the rest are" },
    { key = "Character", title = "Your Character",  side = "Class, professions",        info = "Who you're playing, and the options that follow its class and professions" },
    { key = "ActionBar", title = "Action Bar Area", side = "Bars, Chat, Meter, Macros", info = "Your bars, chat, meter, XP bar, and macros" },
    { key = "Frames",    title = "Unit Frames",     side = "Frames",                    info = "You, your pet, your target, and your party" },
    { key = "Map",       title = "Map & Waypoints", side = "Coords, Pathfinder",        info = "Coordinates, waypoints, and NPCs on your maps" },
    { key = "Quests",    title = "Quests & Mobs",   side = "Ledger, Marks",             info = "Where to quest, your tracker, and mob names" },
    { key = "Bags",      title = "Bags & Items",    side = "Pack, ItemID",              info = "Your bags and item details" },
    { key = "Look",      title = "Windows & Minimap", side = "Skins, minimap",            info = "The Aether look for Blizzard's windows and the minimap" },
    { key = "Legend",    title = "Legend",          side = "What the marks mean",       info = "What the colors and marks in the Aether addons mean" },
    { key = "Debug",     title = "Help & Debug",    side = "Versions, reports",         info = "Versions and reports, ready to copy" },
    -- search results (no tab: it shows while you type in the sidebar's search)
    { key = "Search",    title = "Search",          side = nil,                         info = "", hidden = true },
}
local PAGE_ORDER, PAGE_BY_KEY = {}, {}
for _, pg in ipairs(PAGES) do PAGE_ORDER[#PAGE_ORDER + 1] = pg.key; PAGE_BY_KEY[pg.key] = pg end
-- old page names (saved lastPage, other addons' links) -> the new page
local OLD_PAGE = {
    Appearance = "ActionBar", Fading = "ActionBar", Layout = "ActionBar",
    AetherMeter = "ActionBar", AetherBars = "ActionBar", AetherChat = "ActionBar", AetherMacros = "ActionBar",
    AetherFrames = "Frames", AetherCoords = "Map", AetherPathfinder = "Map",
    AetherLedger = "Quests", AetherMarks = "Quests", AetherPack = "Bags", AetherItemID = "Bags",
    AetherSkins = "Look",
}

local BUILDERS = {}

-- A band: navy strip fading to the right, gold name, a thin gold line under
-- it, and the addon it belongs to on the right in gray.
local function AddBand(page, text, addon)
    if page.y < -34 then page.y = page.y - 6 end
    local band = CreateFrame("Frame", nil, page)
    band:SetPoint("TOPLEFT", page, "TOPLEFT", -4, page.y)
    band:SetPoint("RIGHT", page, "RIGHT", 0, 0)
    band:SetHeight(20)
    local bg = band:CreateTexture(nil, "BACKGROUND")
    bg:SetAllPoints()
    bg:SetColorTexture(1, 1, 1, 1)
    local ok = bg.SetGradient and CreateColor and pcall(bg.SetGradient, bg, "HORIZONTAL",
        CreateColor(0.075, 0.157, 0.29, 0.95), CreateColor(0.075, 0.157, 0.29, 0.15))
    if not ok then bg:SetColorTexture(0.075, 0.157, 0.29, 0.75) end
    local line = band:CreateTexture(nil, "ARTWORK")
    line:SetPoint("BOTTOMLEFT"); line:SetPoint("BOTTOMRIGHT"); line:SetHeight(1)
    line:SetColorTexture(1, 0.69, 0, 0.75)
    local fs = band:CreateFontString(nil, "OVERLAY", "AetherFontNormal")
    fs:SetPoint("LEFT", band, "LEFT", 8, 1)
    fs:SetText(text)
    if addon then
        local a = band:CreateFontString(nil, "OVERLAY", "AetherFontHighlightSmall")
        a:SetPoint("RIGHT", band, "RIGHT", -6, 1)
        a:SetTextColor(0.6, 0.62, 0.68)
        a:SetText(addon)
    end
    page.y = page.y - 27
end

-- An addon that isn't loaded: a gray line instead of its controls.
local function Need(page, addon)
    if IsLoaded(addon) then return true end
    AddNote(page, "|cff888888" .. addon .. " isn't loaded (turn it on from the AddOns button on the character select screen).|r")
    return false
end

-- A row of short buttons after a label ("Report:  Bars  Chat ...").
local function AddRowButtons(page, label, list, labelW)
    local fs = page:CreateFontString(nil, "OVERLAY", "AetherFontHighlight")
    fs:SetPoint("TOPLEFT", page, "TOPLEFT", 4, page.y - 4)
    fs:SetTextColor(0.7, 0.72, 0.78)
    fs:SetText(label)
    local x0 = 4 + (labelW or 90)
    local x = x0
    for _, item in ipairs(list) do
        local b = AetherButton(page)
        b:SetText(item[1])
        local w = math.max(56, b:GetFontString():GetStringWidth() + 22)
        b:SetSize(w, 22)
        if x + w > PAGE_W - 4 then page.y = page.y - 28; x = x0 end
        b:SetPoint("TOPLEFT", page, "TOPLEFT", x, page.y)
        Tip(b, item[3])
        b:SetScript("OnClick", function()
            item[2]()
            if page:IsShown() then page:GetScript("OnShow")(page) end
        end)
        Index(page, item[1], item[3], b, 26)
        x = x + w + 6
    end
    Count(page, #list)
    page.y = page.y - 30
end

-- The fold (option A, user Nov 30 16:35): a quiet blue "More options (n)"
-- link at the end of a band. Click it and that band's extras open in place
-- (the link then reads "Fewer options"); every option keeps a Hub control,
-- one click away. Open or closed is remembered per band (hubDB.open[key]).
-- n is shown while closed; the hub tests check it matches what build makes.
local function AddMore(page, key, n, build, label)
    if page.isIndex then                  -- making the search index: every fold, noting which one
        local was = indexFold
        indexFold = key
        build(page)
        indexFold = was
        return true
    end
    local open = hubDB and type(hubDB.open) == "table" and hubDB.open[key]
    local b = CreateFrame("Button", nil, page)
    b:SetPoint("TOPLEFT", page, "TOPLEFT", 4, page.y - 2)
    b:SetHeight(20)
    local arrow = b:CreateTexture(nil, "OVERLAY")
    arrow:SetTexture(ROUND_MEDIA .. "arrow_head_blue")
    arrow:SetSize(9, 9)
    arrow:SetPoint("LEFT", b, "LEFT", 2, 0)
    if not open and arrow.SetRotation then arrow:SetRotation(math.pi / 2) end   -- points right while closed
    local fs = b:CreateFontString(nil, "OVERLAY", "AetherFontHighlight")
    fs:SetPoint("LEFT", arrow, "RIGHT", 6, 0)
    fs:SetTextColor(0.3, 0.65, 1)
    -- n nil: a fold of live content (the route, a list), shown without a count
    local shut = label and ("Hide " .. label:sub(1, 1):lower() .. label:sub(2)) or "Fewer options"
    fs:SetText(open and shut or ((label or "More options") .. (n and (" (" .. n .. ")") or "")))
    b:SetWidth(fs:GetStringWidth() + 24)
    b.foldKey = key
    b:SetScript("OnEnter", function() fs:SetTextColor(0.55, 0.8, 1) end)
    b:SetScript("OnLeave", function() fs:SetTextColor(0.3, 0.65, 1) end)
    b:SetScript("OnClick", function()
        if not hubDB then return end
        hubDB.open = type(hubDB.open) == "table" and hubDB.open or {}
        hubDB.open[key] = not open or nil
        if page.name and AetherHub_RebuildPage then AetherHub_RebuildPage(page.name) end
    end)
    page.y = page.y - 24
    page.folds = page.folds or {}
    local fold = { key = key, n = n, open = open and true or false }
    page.folds[#page.folds + 1] = fold
    if open then
        local before = page.n or 0
        build(page)
        fold.made = (page.n or 0) - before
    end
    return open
end

-- Restore Defaults... for a page: asks first, runs each addon's own defaults
-- command, then the gold "Type /reload to apply." shows.
-- addons: the page's addons; hubKeys: the Hub's own settings shown on it.
-- run: each addon's own defaults command first (the base), then the Aether
-- defaults go on top after the reload.
local function AddDefaults(page, what, addons, hubKeys, run)
    AddButtons(page, {
        { "Restore Defaults...", function()
            Confirm("Put every " .. what .. " setting back to the Aether defaults? You'll type /reload to finish. Waypoints and learned data are kept.", function()
                if run then run() end
                if AetherHub_Defaults_API and AetherHub_Defaults_API.Has() then
                    AetherHub_Defaults_API.Restore(addons, hubKeys)
                else
                    NeedReload()
                end
            end)
        end, "Every setting on this page back to the Aether defaults (asks first; type /reload to finish). Waypoints and learned data are kept." },
    })
    page.danger = page.danger or {}
end

-- Panel opacity lives in AetherHub (AetherPanels) so it works without the meter.
local function Panels()
    hubDB.panels = type(hubDB.panels) == "table" and hubDB.panels or {}
    local p = hubDB.panels
    if p.opacityInCombat == nil then
        local m = type(AetherMeterDB) == "table" and AetherMeterDB or {}
        p.opacityInCombat = m.opacityInCombat or 0.8
        p.opacityOutCombat = m.opacityOutCombat or 0.3
    end
    AetherPanels = p
    return p
end


SelectPage = function(name)
    name = OLD_PAGE[name] or name
    if not pages[name] then name = PAGE_ORDER[1] end
    for n, page in pairs(pages) do page:SetShown(n == name) end
    for n, tab in pairs(tabs) do
        tab.selected:SetShown(n == name)
        if tab.notch then tab.notch:SetShown(n == name) end
        tab.text:SetTextColor(n == name and 1 or 0.85, n == name and 0.69 or 0.85, n == name and 0 or 0.85)
    end
    if hubDB and name ~= "Search" then hubDB.lastPage = name end
end

-- Pages scroll with the mouse wheel when they're taller than the window;
-- a thin bar on the right shows where you are.

local function UpdateScroll(view)
    local page = view.content
    local h = -page.y
    for _, n in ipairs(page.notes or {}) do h = math.max(h, -n.y + n.fs:GetStringHeight() + 8) end
    page:SetHeight(h + 12)
    local range = math.max(0, page:GetHeight() - view:GetHeight())
    if view:GetVerticalScroll() > range then view:SetVerticalScroll(range) end
    local bar = view.bar
    if range <= 0 then bar:Hide(); return end
    local trackH = view:GetHeight()
    local thumbH = math.max(24, trackH * view:GetHeight() / page:GetHeight())
    bar.thumb:SetHeight(thumbH)
    bar.thumb:ClearAllPoints()
    bar.thumb:SetPoint("TOP", bar, "TOP", 0, -(trackH - thumbH) * view:GetVerticalScroll() / range)
    bar:Show()
end

local function BuildPage(name)
    local view = CreateFrame("ScrollFrame", nil, hub)
    view:SetPoint("TOPLEFT", hub, "TOPLEFT", SIDE_W + 24, -40)
    view:SetPoint("BOTTOMRIGHT", hub, "BOTTOMRIGHT", -26, 44)
    local page = CreateFrame("Frame", nil, view)
    page:SetSize(PAGE_W, 10)
    view:SetScrollChild(page)
    view.content = page
    page.controls, page.y, page.name = {}, 0, name

    view.bar = CreateFrame("Frame", nil, hub)
    view.bar:SetPoint("TOPLEFT", view, "TOPRIGHT", 8, 0)
    view.bar:SetPoint("BOTTOMLEFT", view, "BOTTOMRIGHT", 8, 0)
    view.bar:SetWidth(4)
    local barBg = view.bar:CreateTexture(nil, "BACKGROUND")
    barBg:SetAllPoints()
    barBg:SetColorTexture(0.12, 0.28, 0.5, 0.6)
    view.bar.thumb = view.bar:CreateTexture(nil, "ARTWORK")
    view.bar.thumb:SetWidth(4)
    view.bar.thumb:SetColorTexture(1, 0.69, 0, 0.9)
    view:EnableMouseWheel(true)
    view:SetScript("OnMouseWheel", function(self, delta)
        local range = math.max(0, page:GetHeight() - self:GetHeight())
        self:SetVerticalScroll(math.max(0, math.min(range, self:GetVerticalScroll() - delta * 40)))
        UpdateScroll(self)
    end)
    view:SetScript("OnHide", function(self)
        self.bar:Hide()
        self:SetScript("OnUpdate", nil)               -- a drag ends with its page
        if self.movingHub then self.movingHub = nil; hub:StopMovingOrSizing() end
    end)
    -- Drag a page's empty space to scroll it, like a phone (user Dec 16
    -- 03:00-03:17); the window moves by its title bar and border. A page too
    -- short to scroll still moves the window when dragged.
    view:EnableMouse(true)
    view:RegisterForDrag("LeftButton")
    view:SetScript("OnDragStart", function(self)
        local range = math.max(0, page:GetHeight() - self:GetHeight())
        if range <= 0 then self.movingHub = true; hub:StartMoving(); return end
        local _, y = GetCursorPosition()
        self.dragY, self.dragFrom = y, self:GetVerticalScroll()
        self:SetScript("OnUpdate", function(v)
            local _, cy = GetCursorPosition()
            local r = math.max(0, page:GetHeight() - v:GetHeight())
            local to = v.dragFrom + (cy - v.dragY) / (v:GetEffectiveScale() or 1)
            v:SetVerticalScroll(math.max(0, math.min(r, to)))
            UpdateScroll(v)
        end)
    end)
    view:SetScript("OnDragStop", function(self)
        if self.movingHub then self.movingHub = nil; hub:StopMovingOrSizing() end
        self:SetScript("OnUpdate", nil)
    end)

    local info = PAGE_BY_KEY[name]
    local title = page:CreateFontString(nil, "OVERLAY", "AetherFontNormalLarge")
    title:SetPoint("TOPLEFT", page, "TOPLEFT", 0, 0)
    title:SetText(info.title)
    local sub = page:CreateFontString(nil, "OVERLAY", "AetherFontHighlightSmall")
    sub:SetPoint("LEFT", title, "RIGHT", 8, -1)
    sub:SetTextColor(0.6, 0.6, 0.6)
    sub:SetText(info.info)
    page.y = -30

    local ok, err = pcall(BUILDERS[name], page)
    if not ok then
        AddNote(page, "|cffff6666This page hit an error: " .. tostring(err) .. "|r")
        geterrorhandler()(err)
    end

    page:SetScript("OnShow", function(self)
        for _, c in ipairs(self.controls) do c:Refresh() end
        UpdateScroll(view)
    end)
    view:Hide()
    pages[name] = view
end

-- ==========================================
-- SEARCH (user, Dec 8 15:44, look D1)
-- ==========================================
-- Type in the sidebar's field: the page turns into a list of the settings
-- whose name (or, below those, hover text) has those letters, each with the
-- page it's on. Click one: its page opens (its fold too, if it's folded),
-- scrolls to it, and it flashes gold for a moment. The index is made the
-- first time you search: each page built once, out of sight, folds open.
local searchQuery, searchTimer = "", nil
local function BuildSearchIndex()
    if searchIndex then return end
    searchIndex = { byLabel = {} }
    for _, key in ipairs(PAGE_ORDER) do
        local info = PAGE_BY_KEY[key]
        if not info.hidden and key ~= "Legend" and BUILDERS[key] then
            local tmp = CreateFrame("Frame", nil, hub)
            tmp:Hide()
            tmp:SetSize(PAGE_W, 10)
            tmp.controls, tmp.y, tmp.isIndex, tmp.indexKey = {}, 0, true, key
            pcall(BUILDERS[key], tmp)
        end
    end
end
AetherHub_BuildSearchIndex = BuildSearchIndex

local function Highlight(text, q)
    local i = text:lower():find(q, 1, true)
    if not i then return text end
    return text:sub(1, i - 1) .. "|cffffb000" .. text:sub(i, i + #q - 1) .. "|r" .. text:sub(i + #q)
end

local function Flash(page, t)
    local f = page.flash
    if not f then
        f = CreateFrame("Frame", nil, page, "BackdropTemplate")
        f:SetFrameLevel((page:GetFrameLevel() or 1) + 10)
        if f.SetBackdrop then
            f:SetBackdrop({ edgeFile = "Interface\\Buttons\\WHITE8x8", edgeSize = 2 })
            f:SetBackdropBorderColor(1, 0.69, 0, 1)
        end
        local fill = f:CreateTexture(nil, "BACKGROUND")
        fill:SetAllPoints(); fill:SetColorTexture(1, 0.69, 0, 0.12)
        page.flash = f
    end
    f:ClearAllPoints()
    f:SetPoint("TOPLEFT", t.frame, "TOPLEFT", -6, 5)
    f:SetPoint("RIGHT", page, "RIGHT", -4, 0)
    f:SetHeight(t.h + 8)
    f.t = 0; f:SetAlpha(1); f:Show()
    f:SetScript("OnUpdate", function(self, e)
        self.t = self.t + (e or 0)
        if self.t > 2.2 then self:Hide(); self:SetScript("OnUpdate", nil); return end
        local a = self.t < 1.4 and (0.55 + 0.45 * math.cos(self.t * math.pi * 2 / 0.7)) or (1 - (self.t - 1.4) / 0.8)
        self:SetAlpha(math.max(0, a))
    end)
end

-- Go to a search result: its page (not Start here, if it's elsewhere too),
-- its fold opened, scrolled into view, flashed gold.
function AetherHub_GoTo(e)
    if not hub or not e then return end
    local key = e.pages[1]
    for _, k in ipairs(e.pages) do if k ~= "Start" then key = k; break end end
    if hub.search and hub.search:GetText() ~= "" then hub.search:SetText(""); hub.search:ClearFocus() end
    hub.preSearch, searchQuery = nil, ""      -- (the field's own handler does this too)
    local fold = e.fold[key]
    if fold and hubDB then
        hubDB.open = type(hubDB.open) == "table" and hubDB.open or {}
        if not hubDB.open[fold] then hubDB.open[fold] = true; AetherHub_RebuildPage(key) end
    end
    SelectPage(key)
    local view = pages[key]
    if not view then return end
    local page = view.content
    page:GetScript("OnShow")(page)
    local t = page.targets and page.targets[e.label]
    if not t then return end
    local top, ftop = page:GetTop(), t.frame:GetTop()
    if top and ftop then
        local range = math.max(0, page:GetHeight() - view:GetHeight())
        view:SetVerticalScroll(math.max(0, math.min(range, top - ftop - 40)))
        UpdateScroll(view)
    end
    Flash(page, t)
    return key
end

local function AddSearchRow(p, e, q, byTip)
    local b = CreateFrame("Button", nil, p, "BackdropTemplate")
    b:SetPoint("TOPLEFT", p, "TOPLEFT", 0, p.y)
    b:SetPoint("RIGHT", p, "RIGHT", -4, 0)
    local h = byTip and 60 or 44
    b:SetHeight(h)
    if b.SetBackdrop then
        b:SetBackdrop({ bgFile = "Interface\\Buttons\\WHITE8x8", edgeFile = "Interface\\Buttons\\WHITE8x8", edgeSize = 1 })
        b:SetBackdropColor(0.08, 0.1, 0.15, 0.9)
        b:SetBackdropBorderColor(0.16, 0.24, 0.36, 1)
    end
    local name = b:CreateFontString(nil, "OVERLAY", "AetherFontHighlight")
    name:SetPoint("TOPLEFT", 10, -6); name:SetPoint("RIGHT", b, "RIGHT", -28, 0); name:SetJustifyH("LEFT")
    name:SetText(Highlight(e.label, q))
    local where = b:CreateFontString(nil, "OVERLAY", "AetherFontHighlightSmall")
    where:SetPoint("TOPLEFT", name, "BOTTOMLEFT", 0, -3)
    where:SetTextColor(0.3, 0.65, 1)
    local names = {}
    for _, k in ipairs(e.pages) do
        names[#names + 1] = PAGE_BY_KEY[k].title .. (e.fold[k] and " (More options)" or "")
    end
    where:SetText(table.concat(names, ", "))
    if byTip and e.tip then                 -- the hover text, around the match
        local i = e.tip:lower():find(q, 1, true) or 1
        local a = math.max(1, i - 40)
        local snip = (a > 1 and "..." or "") .. e.tip:sub(a, i + #q + 50) .. (i + #q + 50 < #e.tip and "..." or "")
        local tip = b:CreateFontString(nil, "OVERLAY", "AetherFontHighlightSmall")
        tip:SetPoint("TOPLEFT", where, "BOTTOMLEFT", 0, -3); tip:SetPoint("RIGHT", b, "RIGHT", -28, 0)
        tip:SetJustifyH("LEFT"); if tip.SetWordWrap then tip:SetWordWrap(false) end
        tip:SetTextColor(0.6, 0.62, 0.68)
        tip:SetText(Highlight(snip, q))
    end
    local arrow = b:CreateFontString(nil, "OVERLAY", "AetherFontNormalLarge")
    arrow:SetPoint("RIGHT", -10, 0); arrow:SetTextColor(0.3, 0.65, 1); arrow:SetText(">")
    b:SetScript("OnEnter", function(self) if self.SetBackdropBorderColor then self:SetBackdropBorderColor(0.3, 0.65, 1, 1) end end)
    b:SetScript("OnLeave", function(self) if self.SetBackdropBorderColor then self:SetBackdropBorderColor(0.16, 0.24, 0.36, 1) end end)
    b:SetScript("OnClick", function() AetherHub_GoTo(e) end)
    b.entry = e
    p.results = p.results or {}
    p.results[#p.results + 1] = b
    p.y = p.y - h - 6
end

BUILDERS.Search = function(p)
    local q = searchQuery
    if q == "" then return end
    BuildSearchIndex()
    local hits = {}
    for _, e in ipairs(searchIndex) do
        local inLabel = e.label:lower():find(q, 1, true)
        local inTip = (not inLabel) and e.tip and e.tip:lower():find(q, 1, true)
        if inLabel or inTip then hits[#hits + 1] = { e = e, byTip = not inLabel } end
    end
    table.sort(hits, function(a, b)
        if a.byTip ~= b.byTip then return not a.byTip end
        return a.e.label < b.e.label
    end)
    local shown = math.min(#hits, 30)
    if #hits == 0 then
        AddNote(p, "Nothing matches \"" .. q .. "\". Try a shorter word, like \"fade\", \"bag\", or \"map\".")
        return
    end
    AddNote(p, "|cff9aa0aa" .. #hits .. (#hits == 1 and " setting" or " settings") .. (#hits > shown and (", the first " .. shown .. " shown") or "")
        .. ". Click one to go to it.|r")
    for i = 1, shown do AddSearchRow(p, hits[i].e, q, hits[i].byTip) end
end

function AetherHub_Search(q)
    if not hub then return end
    if q == "" then
        searchQuery = ""
        if searchTimer and searchTimer.Cancel then searchTimer:Cancel() end
        if hub.preSearch then local back = hub.preSearch; hub.preSearch = nil; SelectPage(back) end
        return
    end
    if not hub.preSearch then hub.preSearch = (hubDB and hubDB.lastPage) or PAGE_ORDER[1] end
    searchQuery = q
    local function Show()
        searchTimer = nil
        if searchQuery == "" then return end
        PAGE_BY_KEY.Search.title = "Search: " .. searchQuery
        AetherHub_RebuildPage("Search")
        SelectPage("Search")
        local page = pages.Search and pages.Search.content
        if page then page:GetScript("OnShow")(page) end
    end
    -- wait for a pause in typing (each search builds a fresh list)
    if searchTimer and searchTimer.Cancel then searchTimer:Cancel() end
    if C_Timer and C_Timer.NewTimer then searchTimer = C_Timer.NewTimer(0.2, Show) else Show() end
end

-- ==========================================
-- YOUR CHARACTER, LIVE (the Your Character page)
-- ==========================================
-- Your character on a dark stage, in the gear you're wearing: it waves when
-- the page opens, then dances. Click it for another emote, drag to turn it.
-- (It was a hidden easter egg on the Hub's title until the Your Character
-- page came back, Dec 2026; the easter egg is gone.)
local DANCE, EMOTES = 69, { 67, 68, 70, 66 }      -- dance; wave, cheer, laugh, bow
local WAVE = 67
function AetherHub_Stage(parent, w, h)
    local f = CreateFrame("Frame", nil, parent, "BackdropTemplate")
    f:SetSize(w, h)
    if f.SetBackdrop then
        f:SetBackdrop({ bgFile = "Interface\\Buttons\\WHITE8x8", edgeFile = "Interface\\Buttons\\WHITE8x8", edgeSize = 1 })
        f:SetBackdropColor(0.02, 0.025, 0.035, 1)
        f:SetBackdropBorderColor(0.18, 0.41, 0.63, 1)
    end
    if AetherHub_Round then AetherHub_Round(f, 5) end
    local floor = f:CreateTexture(nil, "ARTWORK")        -- soft blue light on the floor
    floor:SetTexture("Interface\\AddOns\\AetherHub\\Media\\btn_disc")
    floor:SetVertexColor(0.3, 0.65, 1, 0.2)
    floor:SetSize(w * 0.7, 22)
    floor:SetPoint("BOTTOM", f, "BOTTOM", 0, 8)
    floor:SetBlendMode("ADD")

    local m = CreateFrame("PlayerModel", nil, f)
    m:SetPoint("TOPLEFT", f, "TOPLEFT", 4, -4)
    m:SetPoint("BOTTOMRIGHT", f, "BOTTOMRIGHT", -4, 4)
    m:EnableMouse(true)
    local back                                           -- timer back to the dance
    local function Play(anim)
        if not (m.HasAnimation and m.SetAnimation) then return end
        local ok, has = pcall(m.HasAnimation, m, anim)
        if ok and has == false then anim = 0 end          -- no such animation: stand
        pcall(m.SetAnimation, m, anim)
    end
    local function Camera()
        if m.SetPortraitZoom then pcall(m.SetPortraitZoom, m, 0) end
        if m.SetCamDistanceScale then pcall(m.SetCamDistanceScale, m, 1.32) end
        if m.SetPosition then pcall(m.SetPosition, m, 0, 0, 0) end
    end
    local function Emote(anim)
        Play(anim)
        if back then back:Cancel() end
        back = C_Timer.NewTimer(2.6, function() back = nil; Play(DANCE) end)
    end
    local greeted = false
    local function Refresh()
        if not f:IsVisible() then return end
        pcall(m.SetUnit, m, "player")
        Camera()
        if greeted then Play(DANCE) else greeted = true; Emote(WAVE) end
    end
    -- the model resets its camera when it finishes loading
    pcall(m.SetScript, m, "OnModelLoaded", function() Camera(); if not back then Play(DANCE) end end)
    local nextEmote, downX, facing = 2, nil, 0
    m:SetScript("OnMouseDown", function(self, button)
        if button ~= "LeftButton" then return end
        downX = GetCursorPosition()
        facing = (self.GetFacing and self:GetFacing()) or 0
        self:SetScript("OnUpdate", function()
            local x = GetCursorPosition()
            if self.SetFacing then self:SetFacing(facing + (x - downX) * 0.012) end
        end)
    end)
    m:SetScript("OnMouseUp", function(self, button)
        self:SetScript("OnUpdate", nil)
        if button ~= "LeftButton" or not downX then return end
        local moved = math.abs(GetCursorPosition() - downX) > 4
        downX = nil
        if moved then return end
        Emote(EMOTES[nextEmote]); nextEmote = nextEmote % #EMOTES + 1
    end)
    local ev = CreateFrame("Frame", nil, f)
    ev:RegisterUnitEvent("UNIT_MODEL_CHANGED", "player")
    ev:RegisterEvent("PLAYER_EQUIPMENT_CHANGED")
    ev:SetScript("OnEvent", function() if f:IsVisible() then pcall(m.SetUnit, m, "player"); Camera() end end)
    f:SetScript("OnShow", function() greeted = false; C_Timer.After(0.05, Refresh) end)
    f:SetScript("OnHide", function() if back then back:Cancel(); back = nil end end)
    f.model = m
    f.Greet = function() greeted = false; C_Timer.After(0.05, Refresh) end
    C_Timer.After(0.05, Refresh)
    return f
end

local function BuildWindow()
    hub = CreateFrame("Frame", "AetherHubFrame", UIParent, "BackdropTemplate")
    -- Resizable: today's size is the smallest, the screen the largest. Saved.
    local function MaxW() return math.max(WIN_W, math.floor(UIParent:GetWidth() - 20)) end
    local function MaxH() return math.max(WIN_H, math.floor(UIParent:GetHeight() - 20)) end
    local saved = hubDB and hubDB.size
    local w = saved and tonumber(saved[1]) or WIN_W
    local h = saved and tonumber(saved[2]) or WIN_H
    w = math.max(WIN_W, math.min(MaxW(), w))
    h = math.max(WIN_H, math.min(MaxH(), h))
    PAGE_W = w - SIDE_W - 24 - 30
    hub:SetSize(w, h)
    hub:SetResizable(true)
    if hub.SetResizeBounds then hub:SetResizeBounds(WIN_W, WIN_H, MaxW(), MaxH())
    elseif hub.SetMinResize then hub:SetMinResize(WIN_W, WIN_H); hub:SetMaxResize(MaxW(), MaxH()) end
    hub:SetPoint("CENTER")
    hub:SetFrameStrata("DIALOG")
    hub:SetMovable(true)
    hub:SetClampedToScreen(true)
    hub:EnableMouse(true)
    hub:RegisterForDrag("LeftButton")
    hub:SetScript("OnDragStart", hub.StartMoving)
    hub:SetScript("OnDragStop", hub.StopMovingOrSizing)
    Backdrop(hub)
    AetherDecorate(hub, 30)
    tinsert(UISpecialFrames, "AetherHubFrame")   -- Esc closes it

    -- The Aether logo as the window's corner crest, like the auction house's
    -- (user, Nov 30 15:02-15:09: the chevron A with a blue orbit in front).
    -- Dragging it moves the window.
    local function MakeDragTarget(button)
        button:RegisterForDrag("LeftButton")
        button:SetScript("OnDragStart", function() hub:StartMoving() end)
        button:SetScript("OnDragStop", function() hub:StopMovingOrSizing() end)
    end
    local crest = CreateFrame("Button", nil, hub)
    crest:SetSize(62, 62)
    crest:SetPoint("CENTER", hub, "TOPLEFT", 22, -19)
    crest:SetFrameLevel((hub:GetFrameLevel() or 1) + 20)
    local shadow = crest:CreateTexture(nil, "BACKGROUND")
    shadow:SetTexture(ROUND_MEDIA .. "crest_shadow"); shadow:SetSize(74, 74)
    shadow:SetPoint("CENTER", crest, "CENTER", 2, -4)
    -- Dec 8: the Wisp
    local logo = AetherHub_MakeWisp(crest, 62)
    logo:SetPoint("CENTER")
    crest.wisp = logo
    MakeDragTarget(crest)
    crest:SetScript("OnEnter", function(self)
        GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
        GameTooltip:AddLine("|cffffb000Bobby|r", 1, 1, 1)
        GameTooltip:AddLine("Hi! I'm Bobby, the Aether wisp. I bob, I blink, and I keep your settings.", 0.85, 0.87, 0.9, true)
        GameTooltip:AddLine("Drag me to move this window.", 0.6, 0.62, 0.68, true)
        GameTooltip:Show()
    end)
    crest:SetScript("OnLeave", function() GameTooltip:Hide() end)
    hub.crest = crest

    local title = hub:CreateFontString(nil, "OVERLAY", "AetherFontNormal")
    title:SetPoint("TOPLEFT", hub, "TOPLEFT", 68, -12)
    title:SetText("|cff4da6ffAETHER HUB|r  |cff9d9d9dv" .. Version("AetherHub") .. "|r")

    AetherClose(hub)
    -- the settings side reads on a soft-edged pane; the mist stays in the
    -- margins and around the sidebar (user Dec 15 11:24-11:29)
    AetherHub_SoftPane(hub, SIDE_W + 16, -38, -14, 40)

    -- Sidebar
    local side = CreateFrame("Frame", nil, hub, "BackdropTemplate")
    side:SetPoint("TOPLEFT", hub, "TOPLEFT", 10, -34)
    side:SetPoint("BOTTOMLEFT", hub, "BOTTOMLEFT", 10, 40)
    side:SetWidth(SIDE_W)
    Backdrop(side, 0.6)

    -- Eight tabs, grouped by what you see: the name, and under it the
    -- addons it covers (Release C, layout B).
    -- Search (look D1): a field above the tabs; typing shows the matches as a page
    local search = CreateFrame("EditBox", "AetherHubSearch", side, "BackdropTemplate")
    search:SetSize(SIDE_W - 12, 22)
    search:SetPoint("TOPLEFT", side, "TOPLEFT", 6, -7 - 16)       -- 16 lower: clear of the crest (Nov 30)
    search:SetAutoFocus(false)
    search:SetFontObject("AetherFontHighlightSmall")
    search:SetTextInsets(22, 6, 0, 0)
    if search.SetBackdrop then
        search:SetBackdrop({ bgFile = "Interface\\Buttons\\WHITE8x8", edgeFile = "Interface\\Buttons\\WHITE8x8", edgeSize = 1 })
        search:SetBackdropColor(0.07, 0.13, 0.24, 0.8)
        search:SetBackdropBorderColor(0.3, 0.65, 1, 0.6)
    end
    local glass = search:CreateTexture(nil, "OVERLAY")
    glass:SetTexture(ROUND_MEDIA .. "gl_search"); glass:SetVertexColor(0.3, 0.65, 1)
    glass:SetSize(13, 13); glass:SetPoint("LEFT", 6, 0)
    local hint = search:CreateFontString(nil, "OVERLAY", "AetherFontDisableSmall")
    hint:SetPoint("LEFT", 22, 0); hint:SetText("Search settings")
    search:SetScript("OnTextChanged", function(self)
        local q = (self:GetText() or ""):lower():gsub("^%s+", ""):gsub("%s+$", "")
        hint:SetShown((self:GetText() or "") == "")
        if AetherHub_Search then AetherHub_Search(q) end
    end)
    search:SetScript("OnEscapePressed", function(self) self:SetText(""); self:ClearFocus() end)
    search:SetScript("OnEnterPressed", function(self) self:ClearFocus() end)
    search:SetScript("OnEditFocusGained", function(self) if search.SetBackdropBorderColor then self:SetBackdropBorderColor(0.3, 0.65, 1, 1) end end)
    search:SetScript("OnEditFocusLost", function(self) if search.SetBackdropBorderColor then self:SetBackdropBorderColor(0.3, 0.65, 1, 0.6) end end)
    hub.search = search

    local prev = search
    for _, name in ipairs(PAGE_ORDER) do
      local info = PAGE_BY_KEY[name]
      if info.hidden then
        BuildPage(name)
      else
        local tab = CreateFrame("Button", nil, side)
        tab:SetSize(SIDE_W - 12, 36)
        tab:SetPoint("TOP", prev, "BOTTOM", 0, prev == search and -6 or -3)

        tab.selected = tab:CreateTexture(nil, "BACKGROUND")
        tab.selected:SetAllPoints()
        tab.selected:SetColorTexture(0.3, 0.7, 1, 0.25)
        tab.selected:Hide()
        tab.notch = tab:CreateTexture(nil, "ARTWORK")      -- gold notch on the open tab
        tab.notch:SetColorTexture(1, 0.69, 0, 1)
        tab.notch:SetPoint("TOPLEFT", tab, "TOPLEFT", 0, -4)
        tab.notch:SetPoint("BOTTOMLEFT", tab, "BOTTOMLEFT", 0, 4)
        tab.notch:SetWidth(2)
        tab.notch:Hide()
        local hl = tab:CreateTexture(nil, "HIGHLIGHT")
        hl:SetAllPoints()
        hl:SetColorTexture(1, 1, 1, 0.08)

        tab.text = tab:CreateFontString(nil, "OVERLAY", "AetherFontHighlight")
        tab.text:SetPoint("TOPLEFT", tab, "TOPLEFT", 10, -4)
        tab.text:SetText(info.title)
        local subline = tab:CreateFontString(nil, "OVERLAY", "AetherFontHighlightSmall")
        subline:SetPoint("TOPLEFT", tab.text, "BOTTOMLEFT", 0, -2)
        subline:SetTextColor(0.55, 0.57, 0.63)
        subline:SetText(info.side)

        tab:SetScript("OnClick", function()
            if search:GetText() ~= "" then search:SetText(""); search:ClearFocus() end
            SelectPage(name)
        end)
        tabs[name] = tab
        if name == "Debug" and AetherHub_Errors then AetherHub_Errors.Tab() end
        prev = tab
        BuildPage(name)
      end
    end

    -- Footer
    local note = hub:CreateFontString(nil, "OVERLAY", "AetherFontHighlight")
    note:SetPoint("BOTTOMRIGHT", hub, "BOTTOMRIGHT", -24, 17)
    note:SetText("|cffffb000Type /reload or click Reload to apply.|r")
    note:Hide()
    hub.reloadNote = note
    -- The Reload button: always there while the Hub is open (user, Dec 3
    -- 04:18), at the foot of the sidebar, over Move Frames & Meter (user, Dec
    -- 15 16:56-16:59: "I couldn't find the reload button" at the bottom right).
    -- In a fight the game won't let it show (it runs /reload as you), so a
    -- grayed stand-in takes its place and says to type /reload.
    local RX, RY = 14, 12 + 22 + 8
    function hub.ShowReloadButton()
        AetherHub_ShowReload(hub, "BOTTOMLEFT", RX, RY)
    end
    hub:HookScript("OnShow", hub.ShowReloadButton)
    hub:HookScript("OnHide", function() AetherHub_HideReload(hub) end)
    if needsReload then note:Show() end
    if hub:IsShown() then hub.ShowReloadButton() end
    local stand = AetherButton(hub)
    stand:SetSize(SIDE_RELOAD_W, 22)
    stand:SetText("Reload")
    stand:SetPoint("BOTTOMLEFT", hub, "BOTTOMLEFT", RX, RY)
    stand:Disable()
    stand:SetScript("OnEnter", function(self)
        GameTooltip:SetOwner(self, "ANCHOR_TOP")
        GameTooltip:SetText("Reload")
        GameTooltip:AddLine("The game blocks this button during a fight. Type /reload, or wait until the fight is over.", 0.8, 0.8, 0.8, true)
        GameTooltip:Show()
    end)
    stand:SetScript("OnLeave", function() GameTooltip:Hide() end)
    stand:Hide()
    hub.reloadStandIn = stand
    stand:RegisterEvent("PLAYER_REGEN_DISABLED")
    stand:RegisterEvent("PLAYER_REGEN_ENABLED")
    stand:SetScript("OnEvent", function(self, event) self:SetShown(event == "PLAYER_REGEN_DISABLED") end)
    if InCombatLockdown() then stand:Show() end

    -- Always at hand, on every page: move things, and put them back.
    local unlock = AetherButton(hub)
    unlock:SetText("Move Frames & Meter")
    unlock:SetSize(150, 22)
    unlock:SetPoint("BOTTOMLEFT", hub, "BOTTOMLEFT", 14, 12)
    Tip(unlock, "Unlocks your unit frames, the meter, and the XP bar together: drag them, then click Lock (or Done on any of them). Action bars move in Edit Mode.")
    local locked = true
    unlock:SetScript("OnClick", function(self)
        if InCombatLockdown() then print(PREFIX .. "can't move things in combat."); return end
        local cmd = locked and "unlock" or "lock"
        if IsLoaded("AetherFrames") then Run("AETHERFRAMES", cmd) end
        if IsLoaded("AetherMeter") then Run("AETHERMETER", cmd) end
        if IsLoaded("AetherBars") then Run("AETHERBARS", "xp " .. cmd) end
        locked = not locked
        self:SetText(locked and "Move Frames & Meter" or "Lock")
        SetSelected(self, not locked)
    end)
    local resetPos = AetherButton(hub)
    resetPos:SetText("Reset Positions...")
    resetPos:SetSize(128, 22)
    resetPos:SetPoint("LEFT", unlock, "RIGHT", 6, 0)
    if resetPos.SetBackdropBorderColor then resetPos:SetBackdropBorderColor(0.85, 0.3, 0.25, 0.9) end
    Tip(resetPos, "Every Aether window and frame back to its starting spot (asks first; unit frames need a reload). Your action bars stay where they are.")
    resetPos:SetScript("OnClick", function()
        Confirm("Put your unit frames, meter, bag window, coordinates, XP bar, and directions windows back in their starting spots?", function()
            if IsLoaded("AetherFrames") then Run("AETHERFRAMES", "reset"); NeedReload() end
            if IsLoaded("AetherMeter") then Run("AETHERMETER", "reset") end
            if IsLoaded("AetherPack") then Run("AETHERPACK", "reset") end
            if IsLoaded("AetherCoords") then Run("AETHERCOORDS", "reset") end
            if IsLoaded("AetherBars") then Run("AETHERBARS", "xp reset") end
            if IsLoaded("AetherLedger") then Run("AETHERLEDGER", "resetwindows") end
        end)
    end)

    -- Resize grip in the bottom-right corner (the same one AetherMeter uses).
    local grip = CreateFrame("Button", nil, hub)
    grip:SetSize(16, 16)
    grip:SetPoint("BOTTOMRIGHT", hub, "BOTTOMRIGHT", -3, 3)
    grip:SetFrameLevel((hub:GetFrameLevel() or 1) + 10)
    grip:SetNormalTexture("Interface\\ChatFrame\\UI-ChatIM-SizeGrabber-Up")
    grip:SetHighlightTexture("Interface\\ChatFrame\\UI-ChatIM-SizeGrabber-Highlight")
    grip:SetPushedTexture("Interface\\ChatFrame\\UI-ChatIM-SizeGrabber-Down")
    Tip(grip, "Drag to resize the window. Right-click the minimap button and pick Reset Window Size to go back.")
    local sizingFrom
    grip:SetScript("OnMouseDown", function(_, button)
        if button ~= "LeftButton" then return end
        sizingFrom = hub:GetWidth()
        hub:StartSizing("BOTTOMRIGHT")
    end)
    grip:SetScript("OnMouseUp", function()
        hub:StopMovingOrSizing()
        AetherHub_SizeChanged(sizingFrom)
        sizingFrom = nil
    end)
    -- While sizing, keep the scroll bar of the open page right.
    hub:SetScript("OnSizeChanged", function()
        for _, view in pairs(pages) do if view:IsShown() then UpdateScroll(view) end end
    end)

    hub:Hide()
    -- Start here once per character, characters set up before 1.36 included.
    if hubDB and not hubDB.startSeen then
        hubDB.startSeen = true
        SelectPage("Start")
    else
        SelectPage(hubDB and hubDB.lastPage or PAGE_ORDER[1])
    end
end

-- After a resize: save it, and if the window got wider or narrower, rebuild
-- the pages so text wraps to the new width.
function AetherHub_SizeChanged(oldWidth)
    if not hub then return end
    local w, h = math.floor(hub:GetWidth() + 0.5), math.floor(hub:GetHeight() + 0.5)
    if hubDB then hubDB.size = { w, h } end
    if oldWidth and math.abs(oldWidth - w) < 1 then return end
    PAGE_W = w - SIDE_W - 24 - 30
    local current = hubDB and hubDB.lastPage
    for name, view in pairs(pages) do
        view:Hide(); view.bar:Hide()
        pages[name] = nil
    end
    for _, name in ipairs(PAGE_ORDER) do BuildPage(name) end
    SelectPage(current or PAGE_ORDER[1])
end

function AetherHub_RebuildPage(name)
    local view = pages[name]
    if not view then return end
    local shown = view:IsShown()
    view:Hide(); view.bar:Hide()
    pages[name] = nil
    BuildPage(name)
    if shown then SelectPage(name); local page = pages[name].content; page:GetScript("OnShow")(page) end
end

function AetherHub_ResetSize()
    if hubDB then hubDB.size = nil end
    if not hub then return end
    local old = hub:GetWidth()
    hub:SetSize(WIN_W, WIN_H)
    AetherHub_SizeChanged(old)
    hubDB.size = nil
end

local ToggleWindow
-- For the keybinding, the minimap button and the addon list button.
function AetherHub_Toggle(pageName) ToggleWindow(pageName) end
AetherHub_OnCompartmentClick = function() ToggleWindow() end
BINDING_HEADER_AETHERHUB = "AetherHub"
BINDING_NAME_AETHERHUB_TOGGLE = "Open or close AetherHub"

ToggleWindow = function(pageName)
    if not hub then BuildWindow() end
    pageName = pageName and (OLD_PAGE[pageName] or pageName)
    if pageName and pages[pageName] then
        SelectPage(pageName)
        hub:Show()
        if hub.Raise then hub:Raise() end
    else
        hub:SetShown(not hub:IsShown())
    end
    -- Re-read current values every time it opens.
    for name, view in pairs(pages) do
        local page = view.content or view
        if view:IsShown() then page:GetScript("OnShow")(page) end
    end
end

-- ==========================================
-- ENTRY IN OPTIONS -> ADDONS
-- ==========================================

local function RegisterOptionsEntry()
    local panel = CreateFrame("Frame")
    panel.name = "AetherHub"
    local t = panel:CreateFontString(nil, "OVERLAY", "AetherFontNormalLarge")
    t:SetPoint("TOPLEFT", 16, -16)
    t:SetText("AetherHub")
    local d = panel:CreateFontString(nil, "OVERLAY", "AetherFontHighlight")
    d:SetPoint("TOPLEFT", t, "BOTTOMLEFT", 0, -8)
    d:SetText("All options for the Aether addons: a Start here page, then eight pages grouped by what you see.")
    local b = AetherButton(panel)
    b:SetSize(180, 26)
    b:SetPoint("TOPLEFT", d, "BOTTOMLEFT", 0, -14)
    b:SetText("Open AetherHub")
    b:SetScript("OnClick", function()
        if SettingsPanel and SettingsPanel:IsShown() then HideUIPanel(SettingsPanel) end
        if InterfaceOptionsFrame and InterfaceOptionsFrame:IsShown() then HideUIPanel(InterfaceOptionsFrame) end
        ToggleWindow(hubDB and hubDB.lastPage or PAGE_ORDER[1])
    end)

    if Settings and Settings.RegisterCanvasLayoutCategory then
        local category = Settings.RegisterCanvasLayoutCategory(panel, "AetherHub")
        Settings.RegisterAddOnCategory(category)
    elseif InterfaceOptions_AddCategory then
        InterfaceOptions_AddCategory(panel)
    end
end

-- For AetherHub_Pages.lua (the page builders).
-- ==========================================
-- ERROR CATCHER (user, Nov 30 12:07: "a light way")
-- Records Lua errors from Aether addons and actions the game blocked or
-- forbade for them (the quiet "Interface action failed because of an
-- AddOn"), with when, who, where and whether you were in combat. Costs
-- nothing until something goes wrong. Repeats only bump a count; the
-- last 50 are kept (AetherHubDB.errors, account-wide). A new one shows
-- as a count on the Help & Debug tab; Show Error Report there lists them.
-- ==========================================
local ERR_KEEP = 50
local function ErrDB()
    if type(AetherHubDB) ~= "table" then return nil end
    local e = AetherHubDB.errors
    if type(e) ~= "table" then e = { list = {}, unseen = 0 }; AetherHubDB.errors = e end
    if type(e.list) ~= "table" then e.list = {} end
    e.unseen = tonumber(e.unseen) or 0
    return e
end
local function ErrTab()
    local tab = tabs and tabs.Debug
    local e = ErrDB()
    if tab and tab.text then
        local n = e and e.unseen or 0
        tab.text:SetText("Help & Debug" .. (n > 0 and (" |cffff6666(" .. n .. ")|r") or ""))
    end
end
local errBusy
local function RecordError(kind, text, stack)
    if errBusy then return end            -- never loop on our own trouble
    errBusy = true
    pcall(function()
        local e = ErrDB()
        if not e then return end
        text = tostring(text or "?"):gsub("Interface\\AddOns\\", ""):sub(1, 400)
        local key = kind .. "|" .. text
        for _, it in ipairs(e.list) do
            if it.key == key then
                it.count = (it.count or 1) + 1
                it.last = time and time() or 0
                return                    -- a repeat: counted, not new
            end
        end
        local where = (GetZoneText and GetZoneText()) or "?"
        local combat = (InCombatLockdown and InCombatLockdown()) or (UnitAffectingCombat and UnitAffectingCombat("player"))
        table.insert(e.list, 1, { key = key, kind = kind, text = text, stack = stack and tostring(stack):gsub("Interface\\AddOns\\", ""):sub(1, 900) or nil,
            count = 1, first = time and time() or 0, last = time and time() or 0,
            who = (UnitName and UnitName("player")) or "?", where = where, combat = combat and true or nil,
            hub = Version and Version("AetherHub") or nil })
        while #e.list > ERR_KEEP do table.remove(e.list) end
        e.unseen = e.unseen + 1
        ErrTab()
    end)
    errBusy = nil
end
AetherHub_RecordError = RecordError      -- for errors other Aether addons catch themselves (Dec 21)
-- Lua errors: only ones that come from an Aether addon
if geterrorhandler and seterrorhandler then
    local before = geterrorhandler()
    seterrorhandler(function(msg, ...)
        local m = tostring(msg)
        local stack = debugstack and debugstack(3, 12, 0) or nil
        -- (a command typed in chat, /run ..., shows up as [string "..."]: not
        -- an Aether bug even when it names Aether; user, Nov 30 13:36)
        local typed = m:find('^%[string "') ~= nil
        if (m:find("Aether", 1, true) and not typed) or (stack and stack:find("AddOns\\Aether", 1, true)) then
            RecordError("Lua error", m, stack)
        end
        if before then return before(msg, ...) end
    end)
end
-- Blocked or forbidden actions (no stack: the game only names the addon and what it tried)
do
    local f = CreateFrame("Frame")
    f:RegisterEvent("ADDON_ACTION_BLOCKED")
    f:RegisterEvent("ADDON_ACTION_FORBIDDEN")
    local warnedAt
    f:SetScript("OnEvent", function(_, event, addon, what)
        if type(addon) == "string" and addon:find("^Aether") then
            RecordError(event == "ADDON_ACTION_FORBIDDEN" and "Forbidden action" or "Blocked action",
                addon .. ": " .. tostring(what or "?"))
            -- The game asks "Disable / Ignore" then, and Disable turns that
            -- addon off for this character; the Hub's takes all of Aether with
            -- it (user Dec 23 07:09: Roast had no Aether). Said at most once a
            -- minute, never by touching the game's popup.
            local now = GetTime and GetTime() or 0
            if event == "ADDON_ACTION_FORBIDDEN" and now - (warnedAt or -60) >= 60 then
                warnedAt = now
                print("|cff4da6ffAetherHub:|r If the game asks about " .. addon .. ", press |cffffb000Ignore|r. Disable turns off "
                    .. (addon == "AetherHub" and "all of Aether" or "that addon") .. " on this character. (To turn it back on: Esc, AddOns, tick " .. addon .. ", Reload UI.)")
            end
        end
    end)
end
-- The report, newest first; viewing it clears the tab's count.
local function ErrorLines(markSeen)
    local e = ErrDB()
    local out = {}
    if not e or #e.list == 0 then
        out[1] = "Nothing caught. Aether records its errors and blocked actions here as they happen."
        return out
    end
    out[1] = "Aether errors: " .. #e.list .. " (newest first). Copy this and send it over."
    for i, it in ipairs(e.list) do
        local when = (date and it.last) and date("%b %d %H:%M", it.last) or "?"
        out[#out + 1] = string.format("%d. %s x%d, last %s, %s in %s%s, Hub %s", i, it.kind, it.count or 1, when,
            tostring(it.who), tostring(it.where), it.combat and " (in combat)" or "", tostring(it.hub or "?"))
        out[#out + 1] = "   " .. it.text
        if it.stack then
            for line in it.stack:gmatch("[^\n]+") do
                if line:find("Aether", 1, true) then out[#out + 1] = "     " .. line end
            end
        end
    end
    if markSeen then e.unseen = 0; ErrTab() end
    return out
end
local function ClearErrors()
    local e = ErrDB()
    if e then e.list, e.unseen = {}, 0 end
    ErrTab()
end
AetherHub_Errors = { Record = RecordError, Lines = ErrorLines, Clear = ClearErrors, Tab = ErrTab,
    Count = function() local e = ErrDB(); return e and #e.list or 0 end }

AetherHub_Internal = {
    ADDONS = ADDONS, AddBand = AddBand, AddButtons = AddButtons, AddCheck = AddCheck, AddCheckGrid = AddCheckGrid, AddChoice = AddChoice,
    AddAutoCheck = AddAutoCheck, AddDefaults = AddDefaults, AddDropdown = AddDropdown, AddMore = AddMore, AddNote = AddNote, AddRowButtons = AddRowButtons, AddSlider = AddSlider, AetherButton = AetherButton,
    AskName = AskName, BUILDERS = BUILDERS, Confirm = Confirm, GetProfile = GetProfile, Interests = Interests, IsLoaded = IsLoaded, Need = Need,
    NeedReload = NeedReload, NextRank = NextRank, PAGE_W = PAGE_W, PREFIX = PREFIX, Panels = Panels, Pct = Pct,
    Run = Run, Tip = Tip, Track = Track, UpdateMinimapButton = UpdateMinimapButton, Version = Version,
    DB = function() return hubDB end,
}

-- ==========================================
-- EVENTS
-- ==========================================

local events = CreateFrame("Frame")
events:RegisterEvent("ADDON_LOADED")
events:RegisterEvent("PLAYER_LOGIN")
events:RegisterEvent("PLAYER_LOGOUT")
pcall(events.RegisterEvent, events, "SKILL_LINES_CHANGED")
events:RegisterEvent("PLAYER_REGEN_ENABLED")   -- key bindings that waited for combat to end
pcall(events.RegisterEvent, events, "EDIT_MODE_LAYOUTS_UPDATED")   -- layouts loaded or changed

events:SetScript("OnEvent", function(_, event, arg1)
    if event == "ADDON_LOADED" then
        if arg1 == ADDON_NAME then
            LoadHubDB()
            CopyOnHubLoaded()
            DefaultsOnHubLoaded()
            if type(hubDB.panels) == "table" and hubDB.panels.opacityInCombat then AetherPanels = hubDB.panels end
        elseif hubDB then
            if BACKUP[arg1] then RestoreIfEmpty(arg1) end
            ApplyCopy(arg1)
            ApplyDefaults(arg1)
        end
    elseif event == "PLAYER_LOGIN" then
        FinishCopy()     -- per-character picks, then this character's snapshot
        FinishDefaults()
        CheckSoon(8)       -- what this character knows, once the game has loaded it
        EditModePopupSoon()
        RegisterOptionsEntry()
        Panels()
        UpdateMinimapButton()
        if hubDB and hubDB.restored and next(hubDB.restored) then
            local names = {}
            for name in pairs(hubDB.restored) do names[#names + 1] = name end
            table.sort(names)
            print(PREFIX .. "restored saved settings for " .. table.concat(names, ", ") .. ".")
            hubDB.restored = nil
        end
    elseif event == "PLAYER_REGEN_ENABLED" then
        if #waitingNotes > 0 then
            for _, text in ipairs(waitingNotes) do print(PREFIX .. text) end
            wipe(waitingNotes)
        end
        if bindsWaiting and ApplyBindings(bindsWaiting) then
            print(PREFIX .. "key bindings copied (combat ended).")
            TakeSnapshot()
        end
        AetherHub_RetryLayout()
    elseif event == "EDIT_MODE_LAYOUTS_UPDATED" then
        pcall(ActiveEditModeExport)     -- remember the layout in use
        if C_Timer then C_Timer.After(0.5, AetherHub_RetryLayout) else AetherHub_RetryLayout() end
    elseif event == "SKILL_LINES_CHANGED" then
        profDirty = true
        CheckSoon(1)
    elseif event == "PLAYER_LOGOUT" then
        pcall(SaveEditModeExport)
        TakeBackups()
        TakeSnapshot()
    end
end)

-- ==========================================
-- SLASH COMMANDS
-- ==========================================

local SHORTCUTS = {
    me = "Character", character = "Character", professions = "Character", char = "Character",
    bars = "ActionBar", cb = "ActionBar", chat = "ActionBar", achat = "ActionBar", meter = "ActionBar", am = "ActionBar",
    xp = "ActionBar", look = "ActionBar", fade = "ActionBar", layout = "ActionBar", move = "ActionBar",
    frames = "Frames", af = "Frames",
    map = "Map", coords = "Map", mc = "Map", way = "Map", pfm = "Map", pathfinder = "Map",
    quests = "Quests", ledger = "Quests", marks = "Quests", qm = "Quests",
    bags = "Bags", pack = "Bags", itemid = "Bags", items = "Bags",
    skins = "Look", askins = "Look", windows = "Look", minimapskin = "Look",
    debug = "Debug", report = "Debug", help = "Debug",
    legend = "Legend", start = "Start",
}

SLASH_AETHERHUB1 = "/hub"
SLASH_AETHERHUB2 = "/aetherhub"
SlashCmdList["AETHERHUB"] = function(msg)
    local word = (msg:match("^(%S*)") or ""):lower()
    if word == "version" or word == "versions" then
        print(PREFIX .. "AetherHub v" .. Version("AetherHub"))
        for _, name in ipairs(ADDONS) do
            do
                print("  " .. name .. " " .. (IsLoaded(name) and ("v" .. Version(name)) or "not installed"))
            end
        end
        return
    end
    if word == "resetsize" or word == "size" then
        AetherHub_ResetSize()
        print(PREFIX .. "window size reset.")
        return
    end
    if word == "minimap" then
        hubDB.minimapHidden = not hubDB.minimapHidden
        UpdateMinimapButton()
        print(PREFIX .. "minimap button " .. (hubDB.minimapHidden and "hidden." or "shown."))
        return
    end
    if word == "find" or word == "search" then          -- /hub find fade: the Hub opens on the matches
        local q = msg:match("^%S+%s+(.+)$")
        if not hub or not hub:IsShown() then ToggleWindow() end
        if q and hub and hub.search then
            hub.search:SetText(q)
            AetherHub_Search(q:lower())
        end
        return
    end
    ToggleWindow(SHORTCUTS[word])
end
