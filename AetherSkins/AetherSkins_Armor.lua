-- ==========================================
-- The armor figure (user, Dec 2-3; mockups mock/out_flames_redder.gif,
-- mock/out_weapon_beside.png). Takes the place of Blizzard's durability
-- figure, to the left of the coordinates and zone pills.
--
-- The figure is your own race and sex, traced from the game's models
-- (tools/armor/gen_armor_art.py): near-black with a gray outline round every
-- piece. Nothing else changes until a piece needs repair: then flames rise
-- off that piece's outline, gold when it's damaged and red when it's broken
-- (fuller), the same moments Blizzard's figure turns it yellow or red (the
-- game's own GetInventoryAlertStatus). The flames are the approved mockup's,
-- pre-rendered per piece as flipbooks (tools/armor/gen_flame_books.py: 32
-- frames of a 4 s loop, cross-faded), each piece starting somewhere else in
-- its loop at its own speed so they burn apart. When a piece first turns
-- damaged or broken it flares up for 2 s (a taller, fuller book), then settles.
-- Everything is drawn on one frame in draw layers (bow at the back, then the
-- body, its flames, then the off and main hand): separate frames were
-- re-levelled by the game and the bow showed through the chest.
-- Your equipped weapon stands to the left of the figure (its type: staff,
-- two-hand sword, dagger...); the off hand item is in the left hand and the
-- ranged weapon on the back (bow, crossbow, gun) or at the hip (wand,
-- thrown). They burn the same way. Hover it for every piece's durability;
-- click it to open your character.
--
-- AetherSkinsDB.armorFigure (nil = on), AetherSkinsDB.armorAlways (nil = only
-- while something needs repair, like Blizzard's; true = always); /skins armor,
-- Hub > Window Look. /skins armor test plays some damage for 20 seconds.
-- ==========================================
local MEDIA = "Interface\\AddOns\\AetherHub\\Media\\armor\\"
local DATA = AetherSkins_ArmorData
local GOLD = { 1, 0.69, 0 }
local GOLD_HOT = { 1, 0.86, 0.45 }
local RED = { 0.86, 0.06, 0.08 }
local RED_HOT = { 1, 0.16, 0.1 }
local FIG_H = 1.05          -- the body's height, in minimap radii (Dec 3 03:08: size B of out_armor_sizes.png)
local RING_OUT = 1.03       -- the ring's outer edge, in minimap radii
local GAP = 8               -- screen px between the figure and the pills
local CLEAR = 1.12          -- keep the figure outside this many minimap radii (the ring and its brightest glow)
local NF, COLS, LOOP = 32, 8, 4.0    -- flame books: frames, columns, seconds per loop
local FLARE_NF, FLARE_COLS, FLARE_T = 16, 4, 2.0

-- Blizzard's slots, in INVENTORY_ALERT_STATUS_SLOTS order
local SLOTS = {
    { key = "head", name = "Head", inv = 1 }, { key = "shoulders", name = "Shoulders", inv = 3 },
    { key = "chest", name = "Chest", inv = 5 }, { key = "waist", name = "Waist", inv = 6 },
    { key = "legs", name = "Legs", inv = 7 }, { key = "feet", name = "Feet", inv = 8 },
    { key = "wrists", name = "Wrists", inv = 9 }, { key = "hands", name = "Hands", inv = 10 },
    { key = "main", name = "Main hand", inv = 16 }, { key = "off", name = "Off hand", inv = 17 },
    { key = "ranged", name = "Ranged", inv = 18 },
}
local BODY = { head = 1, shoulders = 1, chest = 1, waist = 1, legs = 1, feet = 1, wrists = 1, hands = 1 }

local function On() return not AetherSkinsDB or AetherSkinsDB.armorFigure ~= false end
-- like Blizzard's, it shows only while something needs repair (user Dec 3 02:55); armorAlways = true keeps it up
local function Always() return AetherSkinsDB and AetherSkinsDB.armorAlways == true or false end

-- your figure: race and sex as the art names them
local RACE = { troll = "troll", orc = "orc", scourge = "scourge", undead = "scourge", tauren = "tauren", human = "human",
    dwarf = "dwarf", nightelf = "nightelf", gnome = "gnome" }
local function FigureKey()
    local _, file = UnitRace("player")
    file = strlower(tostring(file or ""))
    local race = RACE[file] or (file:find("sky") and "skyborne") or "human"
    local sex = (UnitSex("player") == 3) and "female" or "male"
    return race .. sex
end

-- the equipped weapons' shapes
local MAIN = { [0] = "axe", [1] = "axe2h", [4] = "mace", [5] = "mace2h", [6] = "polearm", [7] = "sword", [8] = "sword2h",
    [10] = "staff", [13] = "fist", [15] = "dagger", [20] = "staff" }
local RANGED = { [2] = "bow", [3] = "gun", [16] = "thrown", [18] = "crossbow", [19] = "wand" }
local function ItemShape(slot)
    local id = GetInventoryItemID("player", slot)
    if not id then return nil end
    local _, _, _, loc, _, class, sub
    if C_Item and C_Item.GetItemInfoInstant then _, _, _, loc, _, class, sub = C_Item.GetItemInfoInstant(id)
    elseif GetItemInfoInstant then _, _, _, loc, _, class, sub = GetItemInfoInstant(id) end
    if slot == 16 then return class == 2 and MAIN[sub] or nil end
    if slot == 17 then
        if loc == "INVTYPE_SHIELD" or (class == 4 and sub == 6) then return "shield" end
        if loc == "INVTYPE_HOLDABLE" then return "tome" end
        if class == 2 then return "offdagger" end
        return nil
    end
    if slot == 18 then return class == 2 and RANGED[sub] or nil end
end

-- ------------------------------------------
local frame, fig, art, pieces, weapons
local test                     -- { start = GetTime() } during /skins armor test
local lastStatus               -- each slot's status at the last update (for the flare)

-- a flame: two textures of its book (this frame and the next, cross-faded),
-- and two of its flare book; each with its own place in the loop and speed
local flameN = 0
local function MakeFlame(layer, sub)
    flameN = flameN + 1
    local n = flameN
    local p = { off = (n * 0.618) % 1 * LOOP, sp = 0.85 + (n * 0.379) % 0.3, tex = {}, ftex = {}, a = 0 }
    for i = 1, 2 do
        local t = art:CreateTexture(nil, layer, nil, sub); t:Hide(); p.tex[i] = t
        local ft = art:CreateTexture(nil, layer, nil, sub); ft:Hide(); p.ftex[i] = ft
    end
    return p
end
local function Cell(t, k, nf, cols)
    k = k % nf
    local c, r = k % cols, math.floor(k / cols)
    local rows = nf / cols
    local du, dv = 0.5 / (64 * cols), 0.5 / (64 * rows)          -- half a texel in, so cells don't bleed
    t:SetTexCoord(c / cols + du, (c + 1) / cols - du, r / rows + dv, (r + 1) / rows - dv)
end
-- place a flame's textures: x, y (frame offsets of the book's top-left, y down) and side
local function PlaceFlame(p, x, y, side, fx, fy, fside)
    for _, t in ipairs(p.tex) do t:ClearAllPoints(); t:SetPoint("TOPLEFT", art, "TOPLEFT", x, -y); t:SetSize(side, side) end
    for _, t in ipairs(p.ftex) do t:ClearAllPoints(); t:SetPoint("TOPLEFT", art, "TOPLEFT", fx or x, -(fy or y)); t:SetSize(fside or side, fside or side) end
end

local function Make()
    frame = CreateFrame("Frame", "AetherSkinsArmor", UIParent)
    frame:SetFrameStrata("LOW")
    frame:EnableMouse(false)
    frame:SetSize(100, 100)
    -- the hover/click area is just the body, so the square never blocks the pills or the world
    frame.hit = CreateFrame("Button", nil, frame)
    frame.hit:EnableMouse(true)
    frame.hit:RegisterForClicks("LeftButtonUp")
    art = frame
    fig = art:CreateTexture(nil, "BORDER", nil, 0); fig:SetAllPoints()
    pieces = {}
    for _, s in ipairs(SLOTS) do
        if BODY[s.key] then pieces[s.key] = MakeFlame("ARTWORK", 0) end
    end
    -- weapons: the image and its flames; ranged behind the body (BACKGROUND),
    -- off and main hand in front (OVERLAY); a wand or thrown weapon at the hip
    -- moves to the front when it's the one you carry
    weapons = {}
    for _, w in ipairs({ { "ranged", "BACKGROUND", 0 }, { "off", "OVERLAY", 0 }, { "main", "OVERLAY", 3 } }) do
        local key, layer, sub = w[1], w[2], w[3]
        local img = art:CreateTexture(nil, layer, nil, sub)
        local flame = MakeFlame(layer, sub + 1)
        weapons[key] = { img = img, flame = flame, layer = layer, sub = sub, layered = (key == "ranged") }
    end
    frame.hit:SetScript("OnEnter", function(hit)
        local self = frame
        GameTooltip:SetOwner(hit, "ANCHOR_BOTTOMLEFT")
        GameTooltip:AddLine("Armor", GOLD[1], GOLD[2], GOLD[3])
        local any
        for i, s in ipairs(SLOTS) do
            local cur, max = GetInventoryItemDurability(s.inv)
            if cur and max and max > 0 then
                any = true
                local pct = math.floor(100 * cur / max + 0.5)
                local st = self.Status and self.Status(i) or 0
                local r, g, b = 0.82, 0.84, 0.88
                if st == 2 then r, g, b = RED[1], RED[2], RED[3] elseif st == 1 then r, g, b = GOLD[1], GOLD[2], GOLD[3] end
                GameTooltip:AddDoubleLine(s.name, cur == 0 and "broken" or (pct .. "%"), 0.82, 0.84, 0.88, r, g, b)
            end
        end
        if not any then GameTooltip:AddLine("Nothing equipped wears down.", 0.7, 0.72, 0.78) end
        GameTooltip:AddLine(" ")
        GameTooltip:AddLine("Click: open your character", 0.3, 0.65, 1)     -- user Dec 3 03:42, option 4
        GameTooltip:Show()
    end)
    frame.hit:SetScript("OnLeave", function() GameTooltip:Hide() end)
    frame.hit:SetScript("OnClick", function() if ToggleCharacter then ToggleCharacter("PaperDollFrame") end end)
    -- the flames play while something burns
    local t = 0
    frame:SetScript("OnUpdate", function(self, e)
        if not self.burning then return end
        t = t + e
        local now = GetTime()
        for _, p in pairs(self.burning) do
            local f = ((t * p.sp + p.off) / LOOP * NF) % NF
            local k = math.floor(f); local w = f - k
            Cell(p.tex[1], k, NF, COLS); Cell(p.tex[2], k + 1, NF, COLS)
            p.tex[1]:SetAlpha(p.a * (1 - w)); p.tex[2]:SetAlpha(p.a * w)
            -- the flare: once through its book, over the settled flames
            if p.flareAt then
                local age = now - p.flareAt
                if age >= FLARE_T then
                    p.flareAt = nil; p.ftex[1]:Hide(); p.ftex[2]:Hide()
                else
                    local ff = age / FLARE_T * FLARE_NF; local fk = math.floor(ff); local fw = ff - fk
                    local env = math.min(1, age / 0.2) * math.min(1, (FLARE_T - age) / 0.6)
                    Cell(p.ftex[1], fk, FLARE_NF, FLARE_COLS); Cell(p.ftex[2], math.min(fk + 1, FLARE_NF - 1), FLARE_NF, FLARE_COLS)
                    p.ftex[1]:SetAlpha(env * (1 - fw)); p.ftex[2]:SetAlpha(env * fw)
                end
            end
        end
    end)
end

-- where Blizzard's figure says a piece stands: 1 yellow (damaged), 2 red (broken)
local function Status(i)
    if test then
        local step = math.floor((GetTime() - test.start) / 5) % 4
        local sets = {
            [0] = { [1] = 1, [6] = 1, [8] = 2 },                       -- helmet and boots damaged, gloves broken
            [1] = { [2] = 2, [3] = 1, [5] = 1, [9] = 1, [11] = 2 },     -- several
            [2] = { [9] = 2, [10] = 1 },                               -- weapons
            [3] = {},                                                  -- all fine
        }
        return sets[step][i] or 0
    end
    if not GetInventoryAlertStatus then return 0 end
    return GetInventoryAlertStatus(i) or 0
end

-- file: the book's base name (fb_<figure>_<piece> or fb_w_<weapon>); st: 1/2; flare: start one
local function Light(p, file, st, flare)
    if frame then frame.Status = Status end
    if st == 1 or st == 2 then
        local c = (st == 2) and RED or GOLD
        local book = MEDIA .. file .. ((st == 2) and "_b" or "")
        if p.book ~= book then p.book = book; for _, t in ipairs(p.tex) do t:SetTexture(book) end end
        for _, t in ipairs(p.tex) do t:SetVertexColor(c[1], c[2], c[3], 1); t:Show() end
        p.a = 1
        if flare then
            p.flareAt = GetTime()
            for _, t in ipairs(p.ftex) do t:SetTexture(MEDIA .. file .. "_f"); t:SetVertexColor(c[1], c[2], c[3], 1); t:SetAlpha(0); t:Show() end
        end
        return true
    end
    p.flareAt = nil
    for _, t in ipairs(p.tex) do t:Hide() end
    for _, t in ipairs(p.ftex) do t:Hide() end
end

local function PlaceWeapon(w, shape, f, size)
    local d = shape and DATA.weapons[shape]
    w.shape = d and shape or nil
    if not d then w.img:Hide(); w.box = nil; return end
    local H = (f.bottom - f.top) * size            -- the body's height on screen
    local ax, ay                                   -- the anchor, from the figure's top-left
    if d.kind == "beside" then ax, ay = (f.left * size) - 0.07 * H, f.top * size + d.yf * H
    elseif d.kind == "off" then ax, ay = f.lx * size, f.ly * size
    else ax, ay = f.cx * size, f.top * size end
    local s = d.size * H
    local cx, cy = ax + d.dx * H, ay + d.dy * H
    if w.layered then
        -- a bow, crossbow or gun hangs behind the body; a wand or thrown weapon sits in front, at the hip
        local front = (shape == "wand" or shape == "thrown")
        local layer, sub = front and "OVERLAY" or "BACKGROUND", 0
        w.img:SetDrawLayer(layer, sub)
        for _, t in ipairs(w.flame.tex) do t:SetDrawLayer(layer, sub + 1) end
        for _, t in ipairs(w.flame.ftex) do t:SetDrawLayer(layer, sub + 1) end
    end
    w.img:ClearAllPoints(); w.img:SetSize(s, s); w.img:SetPoint("CENTER", art, "TOPLEFT", cx, -cy)
    w.img:SetTexture(MEDIA .. "wp_" .. shape); w.img:Show()
    PlaceFlame(w.flame, cx - s / 2, cy - s / 2, s)
    -- the shape's own extent (frame offsets, y down), for keeping clear of the minimap
    w.box = { x0 = ax + (d.ex0 or -d.size / 2) * H, x1 = ax + (d.ex1 or d.size / 2) * H,
              y0 = ay + (d.ey0 or -d.size / 2) * H, y1 = ay + (d.ey1 or d.size / 2) * H }
end
local function Update()
    if not On() then
        if frame then frame:Hide() end
        if DurabilityFrame then DurabilityFrame:SetAlpha(1); if DurabilityFrame.EnableMouse then DurabilityFrame:EnableMouse(true) end end
        return
    end
    if not DATA then return end
    if not frame then Make() end
    -- Blizzard's figure steps aside (faded, not hidden: it's laid out by Blizzard's code)
    if DurabilityFrame then DurabilityFrame:SetAlpha(0); if DurabilityFrame.EnableMouse then DurabilityFrame:EnableMouse(false) end end
    local key = FigureKey()
    local f = DATA.figures[key] or DATA.figures["humanmale"]
    -- size: the body FIG_H minimap radii tall (all in this frame's units)
    local us = frame:GetEffectiveScale()
    local function Px(o, side) local v = o and o[side] and o[side](o); return v and v * o:GetEffectiveScale() / us end
    local mR = (Minimap:GetWidth() or 140) / 2 * Minimap:GetEffectiveScale() / us
    local H = FIG_H * mR
    local size = H / (f.bottom - f.top)
    frame:SetSize(size, size)
    frame.hit:ClearAllPoints()
    frame.hit:SetPoint("TOPLEFT", frame, "TOPLEFT", f.left * size, -f.top * size)
    frame.hit:SetSize((f.right - f.left) * size, (f.bottom - f.top) * size)
    fig:SetTexture(MEDIA .. "fig_" .. key)
    -- each piece's flame books sit on their own squares of the figure
    for k, p in pairs(pieces) do
        local b, fl = f.books and f.books[k], f.flares and f.flares[k]
        if b then PlaceFlame(p, b[1] * size, b[2] * size, b[3] * size, fl and fl[1] * size, fl and fl[2] * size, fl and fl[3] * size) end
    end
    PlaceWeapon(weapons.main, test and "staff" or ItemShape(16), f, size)
    PlaceWeapon(weapons.off, test and "shield" or ItemShape(17), f, size)
    PlaceWeapon(weapons.ranged, test and "bow" or ItemShape(18), f, size)
    -- place: the body's right edge GAP left of both pills, its feet level with
    -- the zone pill's bottom; then slid left until nothing (body or weapon)
    -- reaches into the ring and its glow (CLEAR radii from the minimap's center)
    frame:ClearAllPoints()
    local zone, coords = _G.AetherSkinsZonePill, AetherCoords_MiniUnderMap and AetherCoords_MiniUnderMap()
    local right, bottom
    for _, p in ipairs({ zone, coords }) do
        if p and p:IsShown() and Px(p, "GetLeft") then right = math.min(right or 1e9, Px(p, "GetLeft") - GAP) end
    end
    if zone and zone:IsShown() and Px(zone, "GetBottom") then bottom = Px(zone, "GetBottom") end
    local mx, my
    if Minimap.GetCenter then local cx, cy = Minimap:GetCenter(); if cx then mx, my = cx * Minimap:GetEffectiveScale() / us, cy * Minimap:GetEffectiveScale() / us end end
    if not right or not bottom then
        if not mx then frame:SetPoint("TOPRIGHT", Minimap, "BOTTOMLEFT"); return end
        right, bottom = mx - mR * 0.35, my - mR * 1.55
    end
    -- the frame's left/top from the body's right/bottom
    local left = right - f.right * size
    local top = bottom + f.bottom * size
    -- centered (body and weapons together) between the minimap's leftmost
    -- point and the quest tracker header's left end (user Dec 3 03:08)
    local hdr
    for _, h in ipairs({ _G.QuestObjectiveTracker and _G.QuestObjectiveTracker.Header, _G.ObjectiveTrackerFrame and _G.ObjectiveTrackerFrame.Header }) do
        if h and h.IsVisible and h:IsVisible() and Px(h, "GetLeft") then hdr = h; break end
    end
    if hdr and Minimap.GetCenter then
        local cx = Minimap:GetCenter()
        if cx then
            local mapLeft = cx * Minimap:GetEffectiveScale() / us - RING_OUT * mR
            local mid = (mapLeft + Px(hdr, "GetLeft") - 4) / 2
            local x0, x1 = f.left * size, f.right * size
            for _, w in pairs(weapons) do if w.shape and w.box then x0, x1 = math.min(x0, w.box.x0), math.max(x1, w.box.x1) end end
            left = mid - (x0 + x1) / 2
        end
    end
    if mx then
        -- every box (frame offsets x0..x1, y0..y1, y down) must keep out of the
        -- ring and its glow, and GAP clear of the buttons on the ring (the Aether
        -- logo sits at its lower left: the bow touched it, user Dec 3 03:03)
        local boxes = { { x0 = f.left * size, x1 = f.right * size, y0 = f.top * size, y1 = f.bottom * size } }
        for _, w in pairs(weapons) do if w.shape and w.box then boxes[#boxes + 1] = w.box end end
        local obstacles = {}
        for _, name in ipairs({ "AetherHubMinimapButton" }) do
            local o = _G[name]
            if o and o.IsShown and o:IsShown() and Px(o, "GetLeft") and Px(o, "GetTop") then
                obstacles[#obstacles + 1] = { l = Px(o, "GetLeft") - GAP, t = Px(o, "GetTop") + GAP, b = Px(o, "GetBottom") - GAP }
            end
        end
        local rc = CLEAR * mR
        for _ = 1, 3 do                 -- moving left can't make a box hit something new to its left, but settle anyway
            local need = 0
            for _, bx in ipairs(boxes) do
                local x1, ytop, ybot = left + bx.x1, top - bx.y0, top - bx.y1
                -- the ring: the box's right edge, wherever it is closest to the center's height
                local py = math.max(ybot, math.min(ytop, my))
                local dy = my - py
                if math.abs(dy) < rc then
                    local maxX = mx - math.sqrt(rc * rc - dy * dy)
                    if x1 > maxX then need = math.max(need, x1 - maxX) end
                end
                for _, o in ipairs(obstacles) do
                    if ytop > o.b and ybot < o.t and x1 > o.l then need = math.max(need, x1 - o.l) end
                end
            end
            if need <= 0 then break end
            left = left - need
        end
    end
    frame:SetPoint("TOPLEFT", UIParent, "BOTTOMLEFT", left, top)
    -- light what needs repair; a piece that just got worse flares (not at login)
    local burning, any = {}, false
    local now = {}
    for i, s in ipairs(SLOTS) do
        local st = Status(i); now[i] = st
        local p, file
        if pieces[s.key] then p, file = pieces[s.key], "fb_" .. key .. "_" .. s.key
        elseif weapons[s.key] and weapons[s.key].shape then p, file = weapons[s.key].flame, "fb_w_" .. weapons[s.key].shape end
        if p then
            local flare = lastStatus and st > (lastStatus[i] or 0)
            if Light(p, file, st, flare) then burning[#burning + 1] = p; any = true end
        end
    end
    lastStatus = now
    frame.burning = any and burning or nil
    frame:SetShown(any or Always())
end
AetherSkins_ArmorUpdate = Update

function AetherSkins_ArmorFigure(on, always)
    AetherSkinsDB = AetherSkinsDB or {}
    if on ~= nil then if on then AetherSkinsDB.armorFigure = nil else AetherSkinsDB.armorFigure = false end end
    if always ~= nil then if always then AetherSkinsDB.armorAlways = true else AetherSkinsDB.armorAlways = nil end end
    Update()
    return On(), Always()
end
function AetherSkins_ArmorTest()
    test = { start = GetTime() }
    Update()
    local ticker
    ticker = C_Timer.NewTicker(1, function()
        if not test or GetTime() - test.start >= 20 then test = nil; ticker:Cancel() end
        Update()
    end)
end
function AetherSkins_ArmorDebug()
    local f = DATA and DATA.figures[FigureKey()]
    return string.format("figure %s%s; main %s, off %s, ranged %s; %s", FigureKey(), f and "" or " (not found: human used)",
        tostring(ItemShape(16)), tostring(ItemShape(17)), tostring(ItemShape(18)),
        frame and frame:IsShown() and "shown" or "hidden")
end

local ev = CreateFrame("Frame")
for _, e in ipairs({ "PLAYER_ENTERING_WORLD", "UPDATE_INVENTORY_ALERTS", "PLAYER_EQUIPMENT_CHANGED", "UNIT_INVENTORY_CHANGED",
        "DISPLAY_SIZE_CHANGED", "UI_SCALE_CHANGED" }) do
    pcall(ev.RegisterEvent, ev, e)
end
ev:SetScript("OnEvent", function(_, e, unit)
    if e == "UNIT_INVENTORY_CHANGED" and unit ~= "player" then return end
    -- the pills are laid out a moment after login; place after them
    -- logging in or zoning isn't a change: nothing flares then
    if e == "PLAYER_ENTERING_WORLD" then lastStatus = nil; C_Timer.After(1.5, Update) else Update() end
end)
if DurabilityFrame then DurabilityFrame:HookScript("OnShow", function(self) if On() then self:SetAlpha(0) end end) end
