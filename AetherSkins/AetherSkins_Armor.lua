-- ==========================================
-- The armor figure (user, Dec 2-3; mockups mock/out_flames_redder.gif,
-- mock/out_weapon_beside.png). Takes the place of Blizzard's durability
-- figure, to the left of the coordinates and zone pills.
--
-- The figure is your own race and sex, traced from the game's models
-- (tools/armor/gen_armor_art.py): near-black with a gray outline round every
-- piece. Nothing else changes until a piece needs repair: then flames rise
-- off that piece's outline, gold when it's damaged and red when it's broken,
-- the same moments Blizzard's figure turns it yellow or red (the game's own
-- GetInventoryAlertStatus). Only the hottest spots flare at a time, slowly.
-- Your equipped weapon stands to the left of the figure (its type: staff,
-- two-hand sword, dagger...); the off hand item is in the left hand and the
-- ranged weapon on the back (bow, crossbow, gun) or at the hip (wand,
-- thrown). They burn the same way. Hover it for every piece's durability.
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
local FIG_H = 0.78          -- the body's height, in minimap radii (Dec 3 02:50: 1.16 crowded the minimap)
local GAP = 8               -- screen px between the figure and the pills
local CLEAR = 1.12          -- keep the figure outside this many minimap radii (the ring and its brightest glow)
local FLAME_SPEED = 1 / 16  -- noise tiles per second (half the first speed, user Dec 2)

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
local frame, fig, art, pieces, weapons, shown
local test                     -- { start = GetTime() } during /skins armor test

local function MakeFlame(parent, layer, sub, zoneFile, rect)
    local p = { tex = {} }
    local mask = parent:CreateMaskTexture()
    mask:SetTexture(zoneFile, "CLAMPTOBLACKADDITIVE", "CLAMPTOBLACKADDITIVE")
    p.mask = mask
    for i = 1, 2 do
        local t = parent:CreateTexture(nil, layer, nil, sub + i - 1)
        t:SetTexture(MEDIA .. "flame", "REPEAT", "REPEAT")
        t:AddMaskTexture(mask)
        t:Hide()
        p.tex[i] = t
    end
    p.Place = function(self, anchorTo)
        self.mask:ClearAllPoints(); self.mask:SetAllPoints(anchorTo)
        for _, t in ipairs(self.tex) do t:ClearAllPoints(); t:SetAllPoints(anchorTo) end
    end
    return p
end

local function Make()
    frame = CreateFrame("Frame", "AetherSkinsArmor", UIParent)
    frame:SetFrameStrata("LOW")
    frame:EnableMouse(false)
    frame:SetSize(100, 100)
    -- the hover area is just the body, so the square never blocks the pills or the world
    frame.hit = CreateFrame("Frame", nil, frame)
    frame.hit:EnableMouse(true)
    -- the figure (one square texture; everything else is placed from it)
    art = CreateFrame("Frame", nil, frame); art:SetAllPoints()
    art:SetFrameLevel(frame:GetFrameLevel() + 2)
    fig = art:CreateTexture(nil, "ARTWORK", nil, 0); fig:SetAllPoints()
    pieces = {}
    for key in pairs(BODY) do
        pieces[key] = MakeFlame(art, "ARTWORK", 2, MEDIA .. "flame", nil)
        pieces[key]:Place(art)
    end
    -- weapons: ranged under the body, the others over it
    weapons = {}
    -- each in its own frame: a frame draws over its parent whatever the layer,
    -- so the bow's frame sits a level under the figure's (it showed through
    -- the chest, user Dec 3 02:51) and the others a level over it
    for _, w in ipairs({ { "ranged", "ARTWORK", 0 }, { "off", "ARTWORK", 0 }, { "main", "ARTWORK", 0 } }) do
        local key, layer, sub = w[1], w[2], w[3]
        local holder = CreateFrame("Frame", nil, frame)
        holder:SetFrameLevel(frame:GetFrameLevel() + (key == "ranged" and 1 or 3))
        local img = holder:CreateTexture(nil, layer, nil, sub)
        img:SetAllPoints()
        local flame = MakeFlame(holder, layer, sub + 1, MEDIA .. "flame", nil)
        flame:Place(holder)
        weapons[key] = { holder = holder, img = img, flame = flame, layered = (key == "ranged") }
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
        GameTooltip:Show()
    end)
    frame.hit:SetScript("OnLeave", function() GameTooltip:Hide() end)
    -- flames rise slowly through the noise; only while something burns
    local t = 0
    frame:SetScript("OnUpdate", function(self, e)
        if not self.burning then return end
        t = t + e
        local v1, v2 = -t * FLAME_SPEED, -t * FLAME_SPEED * 1.37 + 0.43
        for _, p in pairs(self.burning) do
            p.tex[1]:SetTexCoord(0, 1.6, v1, v1 + 1.6)
            p.tex[2]:SetTexCoord(0.31, 1.31, v2, v2 + 1)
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

local function Light(p, st)
    if frame then frame.Status = Status end
    if st == 1 or st == 2 then
        local c, hot = (st == 2) and RED or GOLD, (st == 2) and RED_HOT or GOLD_HOT
        p.tex[1]:SetVertexColor(c[1], c[2], c[3], 1); p.tex[1]:SetAlpha(1); p.tex[1]:Show()
        p.tex[2]:SetVertexColor(hot[1], hot[2], hot[3], 1); p.tex[2]:SetAlpha(st == 2 and 0.8 or 0.6); p.tex[2]:Show()
        return true
    end
    p.tex[1]:Hide(); p.tex[2]:Hide()
end

local function PlaceWeapon(w, shape, f, size)
    local d = shape and DATA.weapons[shape]
    if not d then w.holder:Hide(); return end
    local H = (f.bottom - f.top) * size            -- the body's height on screen
    local ax, ay                                   -- the anchor, from the figure's top-left
    if d.kind == "beside" then ax, ay = (f.left * size) - 0.07 * H, f.top * size + d.yf * H
    elseif d.kind == "off" then ax, ay = f.lx * size, f.ly * size
    else ax, ay = f.cx * size, f.top * size end
    local s = d.size * H
    w.holder:ClearAllPoints()
    w.holder:SetSize(s, s)
    w.holder:SetPoint("CENTER", frame, "TOPLEFT", ax + d.dx * H, -(ay + d.dy * H))
    w.box = { x0 = ax + d.dx * H - s / 2, x1 = ax + d.dx * H + s / 2, y0 = ay + d.dy * H - s / 2 }   -- for clearing the minimap
    if w.layered then
        -- a bow, crossbow or gun hangs behind the body; a wand or thrown weapon sits in front, at the hip
        local front = (shape == "wand" or shape == "thrown")
        w.holder:SetFrameLevel(frame:GetFrameLevel() + (front and 3 or 1))
    end
    w.img:SetTexture(MEDIA .. "wp_" .. shape)
    w.flame.mask:SetTexture(MEDIA .. "wz_" .. shape, "CLAMPTOBLACKADDITIVE", "CLAMPTOBLACKADDITIVE")
    w.holder:Show()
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
    for k, p in pairs(pieces) do p.mask:SetTexture(MEDIA .. "fz_" .. key .. "_" .. k, "CLAMPTOBLACKADDITIVE", "CLAMPTOBLACKADDITIVE") end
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
    if mx then
        local need = 0
        local function Clear(x, y)    -- a corner at frame offset (x, y from top-left, y down)
            local px, py = left + x, top - y
            local rc = CLEAR * mR
            local dy = my - py
            if math.abs(dy) < rc then
                local maxX = mx - math.sqrt(rc * rc - dy * dy)
                if px > maxX then need = math.max(need, px - maxX) end
            end
        end
        Clear(f.right * size, f.top * size)
        for _, w in pairs(weapons) do
            if w.holder:IsShown() and w.box then Clear(math.min(w.box.x1, f.right * size), math.max(w.box.y0, 0)) end
        end
        left = left - need
    end
    frame:SetPoint("TOPLEFT", UIParent, "BOTTOMLEFT", left, top)
    -- light what needs repair
    local burning, any = {}, false
    for i, s in ipairs(SLOTS) do
        local p = pieces[s.key] or (weapons[s.key] and weapons[s.key].holder:IsShown() and weapons[s.key].flame)
        if p then
            if Light(p, Status(i)) then burning[#burning + 1] = p; any = true end
        end
    end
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
    if e == "PLAYER_ENTERING_WORLD" then C_Timer.After(1.5, Update) else Update() end
end)
if DurabilityFrame then DurabilityFrame:HookScript("OnShow", function(self) if On() then self:SetAlpha(0) end end) end
