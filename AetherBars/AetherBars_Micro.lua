-- AetherBars: flat Aether micro menu (user, Dec 3 2026, style A).
-- Each micro button becomes a navy tile with a 1px Aether-blue outline and a
-- gold glyph (professions, spellbook, talents, achievements, quest log,
-- guild, group finder, collections, shop, game menu). The character button
-- shows your character as a live 3D head, inside the same tile and outline.
-- Blizzard's own pictures are faded out (alpha 0), not removed: clicks,
-- tooltips, the notification pips and the latency bar all stay.
-- Glyphs: AetherHub/Media/micro (tools/gen_micro_art.py).

local MEDIA = "Interface\\AddOns\\AetherHub\\Media\\micro\\"
local NAVY, NAVY_DOWN = { 0.075, 0.157, 0.29 }, { 0.12, 0.24, 0.42 }

-- Button name -> glyph. Unknown buttons keep Blizzard's look (/cb micro probe).
AetherBars_MicroKinds = {
    CharacterMicroButton = "portrait",
    ProfessionMicroButton = "prof",
    SpellbookMicroButton = "book", PlayerSpellsMicroButton = "book",
    TalentMicroButton = "talents",
    AchievementMicroButton = "achieve",
    LegacyMicroButton = "achieve",   -- WoW Forever's "Legacy" (Y): the visible shield button (Dec 3 /fstack)
    QuestLogMicroButton = "quest",
    GuildMicroButton = "guild", SocialsMicroButton = "guild",
    LFDMicroButton = "lfg", LFGMicroButton = "lfg", GroupFinderMicroButton = "lfg",
    CollectionsMicroButton = "collect",
    MainMenuMicroButton = "menu",
    HelpMicroButton = "shop",   -- in WoW Forever this button opens the Shop (user, Dec 3)
    StoreMicroButton = "shop",
}

-- Blizzard pieces that stay: the notification pip and the latency bar.
-- (Not "Flash": a button with an alert draws a glowing COPY of its icon
-- under that name, which hid our glyph on the shield and the Shop, Dec 3.)
local KEEP = { "Notification", "Performance", "Latency" }

local function Keep(region, b)
    local n = region.GetName and region:GetName() or ""
    for _, k in ipairs(KEEP) do if n:find(k) then return true end end
    for key, v in pairs(b) do
        if v == region and type(key) == "string" then
            for _, k in ipairs(KEEP) do if key:find(k) then return true end end
        end
    end
    return false
end

local function On()
    return not (AetherBarsDB and AetherBarsDB.microArt == false)
end

local function Buttons()
    local list, seen = {}, {}
    if type(MICRO_BUTTONS) == "table" then
        for _, n in ipairs(MICRO_BUTTONS) do
            local b = _G[n]
            if b and not seen[b] then seen[b] = true; list[#list + 1] = b end
        end
    end
    for n in pairs(AetherBars_MicroKinds) do
        local b = _G[n]
        if b and not seen[b] then seen[b] = true; list[#list + 1] = b end
    end
    -- Anything else in the micro menu (Forever adds its own buttons, like
    -- Legacy): listed by the probe even when we don't know its name yet.
    for _, holder in ipairs({ _G.MicroMenu, _G.MicroMenuContainer }) do
        if holder and holder.GetChildren and not (holder.IsForbidden and holder:IsForbidden()) then
            for _, c in ipairs({ holder:GetChildren() }) do
                if c.IsObjectType and c:IsObjectType("Button") and not seen[c] then
                    seen[c] = true; list[#list + 1] = c
                end
            end
        end
    end
    return list
end

local Fade   -- below

-- Our pieces for one button, made once.
local function Make(b, kind)
    if b.aetherMicro then return b.aetherMicro end
    local m = { ours = {} }
    -- The tile covers the button's clickable part (classic micro buttons are
    -- taller than their picture; the hit rect says which part is real).
    local tile = CreateFrame("Frame", nil, b)
    local l, r, t, bo = 0, 0, 0, 0
    if b.GetHitRectInsets then l, r, t, bo = b:GetHitRectInsets() end
    tile:SetPoint("TOPLEFT", b, "TOPLEFT", l or 0, -(t or 0))
    tile:SetPoint("BOTTOMRIGHT", b, "BOTTOMRIGHT", -(r or 0), bo or 0)
    tile:SetFrameLevel(b:GetFrameLevel())
    tile:EnableMouse(false)
    m.tile = tile
    m.fill = b:CreateTexture(nil, "ARTWORK", nil, -7)
    m.fill:SetAllPoints(tile)
    if kind ~= "portrait" then
        m.glyph = b:CreateTexture(nil, "ARTWORK", nil, 5)
        m.glyph:SetTexture(MEDIA .. kind)
    end
    m.hl = b:CreateTexture(nil, "HIGHLIGHT")
    m.hl:SetAllPoints(tile); m.hl:SetColorTexture(1, 1, 1, 0.12)
    m.lines = AetherBars_Outline(b, tile, "ARTWORK", 7)
    for _, x in ipairs({ m.fill, m.glyph, m.hl }) do m.ours[x] = true end
    for _, x in ipairs(m.lines) do m.ours[x] = true end
    m.hidden = {}
    b.aetherMicro = m
    -- Pressed (or its window open): a lighter tile, the glyph a pixel down.
    if b.SetButtonState then
        hooksecurefunc(b, "SetButtonState", function() if On() then Fade(b, m) end; AetherBars_UpdateMicroButton(b) end)
    end
    local function Again() if On() then Fade(b, m) end end
    b:HookScript("OnMouseDown", function() m.down = true; Again(); AetherBars_UpdateMicroButton(b) end)
    b:HookScript("OnMouseUp", function() m.down = false; Again(); AetherBars_UpdateMicroButton(b) end)
    b:HookScript("OnEnter", Again)
    b:HookScript("OnLeave", Again)
    return m
end

-- Fade Blizzard's pictures (and AetherBars' older socket/edge) on this button.
-- A faded picture stays faded: if Blizzard sets its alpha again (its pressed
-- and hover pictures did, Dec 3: the old icon poked through on click), it
-- goes straight back to 0 in the same moment.
local function Lock(region)
    region.aetherLock = true
    if region.aetherHooked then return end
    region.aetherHooked = true
    hooksecurefunc(region, "SetAlpha", function(r, a)
        if r.aetherLock and not r.aetherSetting and a and a > 0 then
            r.aetherSetting = true; r:SetAlpha(0); r.aetherSetting = nil
        end
    end)
end

local function Unlock(region)
    region.aetherLock = nil
    region.aetherSetting = true; region:SetAlpha(1); region.aetherSetting = nil
end

Fade = function(b, m)
    for _, region in ipairs({ b:GetRegions() }) do
        if region:IsObjectType("Texture") and not m.ours[region] and not Keep(region, b) then
            if region:GetAlpha() > 0 then region:SetAlpha(0) end
            Lock(region)
            m.hidden[region] = true
        end
    end
    -- The flat portrait may live outside the button's own regions: fade it too
    -- (the 3D head replaces it; turning the look off brings it back).
    if m.kind == "portrait" then
        local p = b.Portrait or _G.MicroButtonPortrait
        if p and p.SetAlpha then p:SetAlpha(0); Lock(p); m.hidden[p] = true end
    end
end

-- Your portrait as a live 3D head (user's pick, Dec 3): Blizzard's flat
-- portrait is a round picture that clips big ears; the model is framed so
-- the whole head fits the tile. PORTRAIT_ZOOM: 1 = face only, 0 = full body.
local PORTRAIT_ZOOM = 0.62
local function Head(b, m)
    if m.head then return m.head end
    local h = CreateFrame("PlayerModel", nil, b)
    h:SetPoint("TOPLEFT", m.tile, "TOPLEFT", 1, -1)
    h:SetPoint("BOTTOMRIGHT", m.tile, "BOTTOMRIGHT", -1, 1)
    h:SetFrameLevel(b:GetFrameLevel() + 1)
    h:EnableMouse(false)
    function h:Refresh()
        if not UnitExists or UnitExists("player") then
            self:SetUnit("player")
            self:SetPortraitZoom(PORTRAIT_ZOOM)
        end
    end
    h:RegisterUnitEvent("UNIT_MODEL_CHANGED", "player")
    h:RegisterUnitEvent("UNIT_PORTRAIT_UPDATE", "player")
    h:SetScript("OnEvent", h.Refresh)
    h:SetScript("OnShow", h.Refresh)
    -- The model loads a moment after SetUnit; a zoom set before that is
    -- dropped (1.16.1 showed the whole body). Set it again once it's in.
    h:SetScript("OnModelLoaded", function(self) self:SetPortraitZoom(PORTRAIT_ZOOM) end)
    m.head = h
    h:Refresh()
    return h
end

function AetherBars_UpdateMicroButton(b)
    local m = b.aetherMicro
    if not m then return end
    local on = On() and m.kind
    m.fill:SetShown(on); m.hl:SetShown(on)
    if m.kind == "portrait" then
        if on then Head(b, m):Show() elseif m.head then m.head:Hide() end
    end
    for _, x in ipairs(m.lines) do x:SetShown(on) end
    if m.glyph then m.glyph:SetShown(on) end
    if not on then return end
    local pressed = m.down or (b.GetButtonState and b:GetButtonState() == "PUSHED")
    local c = pressed and NAVY_DOWN or NAVY
    m.fill:SetColorTexture(c[1], c[2], c[3], 1)
    if m.glyph then
        local s = math.min(m.tile:GetWidth() or 0, m.tile:GetHeight() or 0)
        if s and s > 0 then m.glyph:SetSize(s, s) end
        m.glyph:ClearAllPoints()
        m.glyph:SetPoint("CENTER", m.tile, "CENTER", pressed and 1 or 0, pressed and -1 or 0)
        local enabled = not b.IsEnabled or b:IsEnabled()
        m.glyph:SetAlpha(enabled and 1 or 0.35)
    end
end

function AetherBars_UpdateMicroArt()
    for _, b in ipairs(Buttons()) do
        local kind = AetherBars_MicroKinds[b:GetName() or ""]
        if kind then
            local m = Make(b, kind)
            m.kind = kind
            if On() then
                Fade(b, m)
                if b.aetherEdge then   -- AetherBars' older socket and edge sit behind: not needed now
                    b.aetherEdge:SetAlpha(0)
                    if b.aetherEdge.socket then b.aetherEdge.socket:SetAlpha(0) end
                    for _, x in ipairs(b.aetherEdge.lines or {}) do x:SetAlpha(0) end
                end
            else
                for region in pairs(m.hidden) do Unlock(region) end
                wipe(m.hidden)
                if b.aetherEdge then
                    b.aetherEdge:SetAlpha(1)
                    if b.aetherEdge.socket then b.aetherEdge.socket:SetAlpha(1) end
                    for _, x in ipairs(b.aetherEdge.lines or {}) do x:SetAlpha(1) end
                end
            end
            AetherBars_UpdateMicroButton(b)
        end
    end
end

-- Blizzard redraws these buttons now and then (guild emblem, state changes):
-- look again on entering the world and once a second after.
local ev = CreateFrame("Frame")
ev:RegisterEvent("PLAYER_ENTERING_WORLD")
ev:SetScript("OnEvent", function()
    C_Timer.After(0.5, AetherBars_UpdateMicroArt)
    if not ev.ticker and C_Timer.NewTicker then
        ev.ticker = C_Timer.NewTicker(1, function() if On() then AetherBars_UpdateMicroArt() end end)
    end
end)

-- /cb micro on|off|probe
function AetherBars_MicroArtCommand(val, Print)
    Print = Print or print
    if val == "on" or val == "off" then
        AetherBarsDB = AetherBarsDB or {}
        if val == "on" then AetherBarsDB.microArt = nil else AetherBarsDB.microArt = false end
        AetherBars_UpdateMicroArt()
        Print("Flat micro menu: " .. val)
    elseif val == "probe" then
        for _, b in ipairs(Buttons()) do
            local n = b:GetName() or "?"
            local l, r, t, bo = 0, 0, 0, 0
            if b.GetHitRectInsets then l, r, t, bo = b:GetHitRectInsets() end
            Print(("%s -> %s  (%dx%d, hit insets %d %d %d %d)"):format(n,
                AetherBars_MicroKinds[n] or "Blizzard's look", b:GetWidth() or 0, b:GetHeight() or 0,
                l or 0, r or 0, t or 0, bo or 0))
        end
    else
        Print("/cb micro on|off   flat Aether micro menu (now " .. (On() and "on" or "off") .. ")")
        Print("/cb micro probe    each micro button and the glyph it gets")
    end
end
