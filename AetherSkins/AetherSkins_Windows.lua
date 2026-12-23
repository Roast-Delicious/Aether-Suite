-- AetherSkins: Blizzard's windows in the Aether look (user, Nov 25: "the
-- entire interface"). One skinner for every window built on Blizzard's
-- standard portrait-window templates (PortraitFrameTemplate,
-- ButtonFrameTemplate and friends, wow-ui-source 12.1.5), which covers
-- Character/Reputation, Friends, Talents, Progress Track and most others.
--
-- The look (B3, user Dec 15 08:12-09:14; was style A, Nov 24): the action
-- bars' trim on every window, faded the way the bars fade it: square, thin
-- blue lines and small gold corner brackets. The body stays solid with a
-- faint cool mist drifting through it (Hub > Window Look > Mist). The title
-- strip is pressed in, with no gold line under it. No chevrons. Window
-- buttons: an inset navy box with the symbol cut in in gold. A plain navy
-- crest with a blue rim behind the portrait. Inside: square navy buttons
-- with a blue edge and white text, dark checkboxes with a gold check, blue
-- scroll bars, square navy tabs (gold edge when selected), and Blizzard's
-- yellow text turned Aether gold (the only yellow). The frame, mist and
-- buttons are AetherHub's (AetherHub_B3*), shared with Aether's own windows.

-- Safety: Blizzard's own art is only faded out (SetAlpha 0), never removed,
-- moved or resized, so their code keeps working; nothing is written into
-- Blizzard's frames (our notes live in weak tables); windows that open in
-- combat are skinned right after it. /skins windows off + /reload turns it
-- all off.

local MEDIA = "Interface\\AddOns\\AetherHub\\Media\\"
local WHITE = "Interface\\Buttons\\WHITE8X8"
local GOLD  = { 1, 0.69, 0 }
local BLUE  = { 0.3, 0.65, 1 }
local NAVY  = { 0.075, 0.157, 0.29 }   -- boxes, strips, rows
local PANEL = { 0.047, 0.055, 0.075, 1 }   -- windows fully solid (user, Nov 25 13:56; HUD stays see-through)
-- three background layers (user, Nov 25 12:05, mock/bg_tiers.py A):
-- frame = PANEL (window body), box = NAVY (strips, panels, lists),
-- page = PAGE (anything you read: quest text, gossip, map quest log)
local PAGE  = { 10 / 255, 11 / 255, 14 / 255 }   -- pages near-black (user, Nov 25 14:25, black_screens mock)
local TEXT  = { 0.92, 0.93, 0.96 }

local function FontFile(weight)
    return (AETHER_FONT_DIR or "Interface\\AddOns\\AetherHub\\Media\\Fonts\\FiraSans-") .. weight .. ".ttf"
end

local W = {}                -- the module, for /skins and tests
AetherSkins_Windows = W
W.skinned = setmetatable({}, { __mode = "k" })   -- window -> true
W.done    = setmetatable({}, { __mode = "k" })   -- any styled widget -> kind
W.names   = {}                                   -- window names, for /skins debug
W.ours    = setmetatable({}, { __mode = "k" })   -- textures we made (left out of /skins tree)
W.chev    = setmetatable({}, { __mode = "k" })   -- window -> its chevrons, by direction
local pending = setmetatable({}, { __mode = "k" })

local function Enabled()
    return not (AetherSkinsDB and AetherSkinsDB.windows == false)
end
W.Enabled = Enabled

local function Forbidden(f)
    return not f or (f.IsForbidden and f:IsForbidden())
end

-- A failure on the window path used to be swallowed by pcall with no trace,
-- so a window could quietly stay Blizzard's. Now it goes into the Aether
-- error report (Hub > Errors) as "Caught error", once per kind (Dec 21).
local function Caught(where, fn, ...)
    local ok, err = pcall(fn, ...)
    if not ok then
        local text = "AetherSkins " .. where .. ": " .. tostring(err):gsub("0x%x+", "0x")
        AetherSwallowed = AetherSwallowed or {}
        if #AetherSwallowed < 50 then AetherSwallowed[#AetherSwallowed + 1] = text end
        if AetherHub_RecordError then pcall(AetherHub_RecordError, "Caught error", text) end
    end
    return ok, err
end
W.Caught = Caught

-- A widget or texture stored under a key (Blizzard parentKeys), else nil.
local function T(o, k)
    local v = o and o[k]
    return type(v) == "table" and v or nil
end

-- Blizzard art we replace is faded out, and kept out: Blizzard's own code can
-- set its alpha back later (re-applying a window's border layout), and the
-- window then showed Blizzard's look until a /reload (user Dec 21 12:43,
-- "random screens reverting to blizz default"; tools/soak_skins_test.py).
local guarded = setmetatable({}, { __mode = "k" })
local function KeepFaded(self, a)
    if not guarded[self] or a == nil then return end
    if issecretvalue and issecretvalue(a) then return end
    if a > 0 then self:SetAlpha(0) end
end
local function Fade(r)
    if type(r) == "table" and r.SetAlpha and not Forbidden(r) then
        r:SetAlpha(0)
        if not guarded[r] and hooksecurefunc then
            guarded[r] = true
            pcall(hooksecurefunc, r, "SetAlpha", KeepFaded)
        end
    end
end

local function Tex(owner, layer, sub, file, c)
    local t = owner:CreateTexture(nil, layer, nil, sub)
    if W.ours then W.ours[t] = true end
    t:SetTexture(file)
    t:SetVertexColor(c[1], c[2], c[3], c[4] or 1)
    if t.SetSnapToPixelGrid then t:SetSnapToPixelGrid(false); t:SetTexelSnappingBias(0) end
    return t
end

-- 1-pixel edge on all four sides of owner, inset px in.
local function Edge(owner, layer, sub, c, inset)
    inset = inset or 0
    local parts = {}
    for _, side in ipairs({ "TOP", "BOTTOM", "LEFT", "RIGHT" }) do
        local t = Tex(owner, layer, sub, WHITE, c)
        if side == "TOP" or side == "BOTTOM" then
            local dy = side == "TOP" and -inset or inset
            t:SetPoint(side .. "LEFT", owner, side .. "LEFT", inset, dy)
            t:SetPoint(side .. "RIGHT", owner, side .. "RIGHT", -inset, dy)
            t:SetHeight(1)
        else
            local dx = side == "LEFT" and inset or -inset
            t:SetPoint("TOP" .. side, owner, "TOP" .. side, dx, -inset)
            t:SetPoint("BOTTOM" .. side, owner, "BOTTOM" .. side, dx, inset)
            t:SetWidth(1)
        end
        parts[#parts + 1] = t
    end
    return parts
end

-- ------------------------------------------
-- Fonts: white buttons, gray disabled, gold window titles (Fira Sans).
-- ------------------------------------------
local fonts
local function Fonts()
    if fonts then return fonts end
    local function Make(name, weight, size, c)
        local f = _G[name] or CreateFont(name)
        f:SetFont(FontFile(weight), size, "")
        f:SetTextColor(c[1], c[2], c[3])
        f:SetShadowColor(0, 0, 0, 0.8); f:SetShadowOffset(1, -1)
        return f
    end
    fonts = {
        button  = Make("AetherSkinsFontButton", "SemiBold", 12, GOLD),   -- gold, like every Aether button (user, Dec 15 16:59)
        disable = Make("AetherSkinsFontDisable", "SemiBold", 12, { 0.5, 0.52, 0.56 }),
        title   = Make("AetherSkinsFontTitle", "SemiBold", 12, GOLD),
    }
    return fonts
end

-- Blizzard's yellow text -> Aether gold, on every font object that is
-- Blizzard's yellow (1, 0.82, 0). Font objects only: no secure tables touched.
function W.GoldText()
    if W.goldDone then return W.goldDone end
    local n = 0
    for name, v in pairs(_G) do
        if type(name) == "string" and name:find("Font") and type(v) == "table" and type(v.GetObjectType) == "function" then
            local ok, kind = pcall(v.GetObjectType, v)
            if ok and kind == "Font" and not name:find("^Aether") then
                local ok2, r, g, b = pcall(v.GetTextColor, v)
                if ok2 and r and math.abs(r - 1) < 0.02 and math.abs(g - 0.82) < 0.02 and b < 0.05 then
                    v:SetTextColor(GOLD[1], GOLD[2], GOLD[3]); n = n + 1
                end
            end
        end
    end
    W.goldDone = n
    return n
end

-- ------------------------------------------
-- The window frame
-- ------------------------------------------
local TITLE_H = 22

local function Frame(f, noStrip)
    -- The B3 look (user Dec 15 08:12-09:14), shared with every Aether window
    -- (AetherHub_B3*): solid body with a drifting mist, the action bars' trim
    -- faded the way the bars fade it, square, an inset title strip with no
    -- gold line, no chevrons.
    local fill = Tex(f, "BACKGROUND", -8, WHITE, PANEL)
    fill:SetAllPoints(f)
    if AetherHub_AddMist then AetherHub_AddMist(f, -7) end
    if noStrip or not AetherHub_B3Strip then
        if AetherHub_B3Trim then AetherHub_B3Trim(f, { BLUE[1], BLUE[2], BLUE[3], 1 }) end
    else
        -- the strip's edge lines sit on their own frame just above the
        -- window's own panes: Character's level bar starts at the title and
        -- covered the strip's bottom edge (user Dec 15 09:26). The crest
        -- (portrait disc) stays above the lines, and the title text, on its
        -- own frame, isn't covered (the lines are 1 px at the strip's edges).
        local ol = CreateFrame("Frame", nil, f)
        ol:SetAllPoints(f)
        if ol.EnableMouse then ol:EnableMouse(false) end
        local crest = T(f, "PortraitContainer") or (T(f, "BorderFrame") and T(T(f, "BorderFrame"), "PortraitContainer"))
        local function Highest(fr, depth, best)
            if depth > 4 or not fr.GetChildren then return best end
            for _, c in ipairs({ fr:GetChildren() }) do
                if c ~= ol and c ~= crest and c.GetFrameLevel and not (c.IsForbidden and c:IsForbidden()) then
                    local ok, lv = pcall(c.GetFrameLevel, c)
                    if ok and type(lv) == "number" and lv > best then best = lv end
                    best = Highest(c, depth + 1, best)
                end
            end
            return best
        end
        local function Lift()
            if not (ol.SetFrameLevel and f.GetFrameLevel) then return end
            local top = Highest(f, 1, f:GetFrameLevel() or 0)
            local lv = math.min(9000, math.max(top + 1, (f:GetFrameLevel() or 0) + 20))
            pcall(ol.SetFrameLevel, ol, lv)
            if crest and crest.SetFrameLevel and not (crest.IsForbidden and crest:IsForbidden()) then
                pcall(crest.SetFrameLevel, crest, lv + 1)
            end
        end
        Lift()
        if f.HookScript then f:HookScript("OnShow", function() Lift(); if C_Timer then C_Timer.After(0.3, Lift) end end) end
        -- the trim (edge line, gold corners) goes on the lifted frame too, so
        -- panes that run to the window's edge can't cut it off (Dec 22 08:44)
        if AetherHub_B3Trim then AetherHub_B3Trim(f, { BLUE[1], BLUE[2], BLUE[3], 1 }, ol) end
        AetherHub_B3Strip(f, TITLE_H, nil, ol)   -- right up to the border (Dec 15 09:43)
        W.lines = W.lines or setmetatable({}, { __mode = "k" }); W.lines[f] = ol
    end
    W.chev[f] = {}              -- (marks a skinned window; no chevrons since B3)
end

-- Portrait crest: plain navy disc with a blue rim behind Blizzard's portrait.
local function Crest(f)
    local pc = T(f, "PortraitContainer")
    local p = pc and T(pc, "portrait") or T(f, "portrait")
    if not p or Forbidden(pc) then return end
    local owner = pc or f
    local disc = Tex(owner, "BORDER", 0, MEDIA .. "btn_disc", { 1, 1, 1, 1 })
    disc:SetSize(66, 66)
    disc:SetPoint("CENTER", p, "CENTER", 0, 0)
end

-- Window buttons (B3, user Dec 15 09:02-09:14): an inset navy box with a
-- faint blue edge and the symbol cut into it in lighter gold, lit up under
-- the mouse (AetherHub_B3Button). Close, maximize and minimize all use it.
-- (Was the navy coin, Nov 30.) Blizzard's art fades out; the button itself
-- is never moved or resized.
local function Coin(b, kind)
    if not AetherHub_B3Button then return end
    -- 16, moved 4 in and 1 down: Blizzard's buttons hang over the window's
    -- edge, and the box sat on the border and the gold corner (user Dec 15 09:26)
    return AetherHub_B3Button(b, kind == "close" and "x" or kind, 16, -4, -1)
end

local function Close(b)
    if not b or W.done[b] or Forbidden(b) then return end
    W.done[b] = "close"
    for _, get in ipairs({ "GetNormalTexture", "GetPushedTexture", "GetHighlightTexture", "GetDisabledTexture" }) do
        if b[get] then Fade(b[get](b)) end
    end
    Coin(b, "close")
end

-- ------------------------------------------
-- Widgets inside a window
-- ------------------------------------------
-- Soft rounded boxes (Release C, user Nov 25 15:36: the Hub's button shape
-- everywhere; radius 5). A box is an invisible anchor texture with rounded
-- fill and edge pieces pinned to its corners, so callers can still move it
-- (ClearAllPoints / SetPoint), recolor it (SetVertexColor) and show or hide
-- it, exactly as with the old single square texture.
local RFLIP = { TOPLEFT = { 0, 1, 0, 1 }, TOPRIGHT = { 1, 0, 0, 1 }, BOTTOMLEFT = { 0, 1, 1, 0 }, BOTTOMRIGHT = { 1, 0, 1, 0 } }
local SQUARE = true   -- B3 (Dec 15): square boxes, buttons and tabs, like the bars
local function RoundPieces(owner, layer, sub, box, kind, c, R)
    R = R or 5
    local parts = {}
    if SQUARE then
        if kind == "line" then
            for _, e in ipairs({ { "TOPLEFT", "TOPRIGHT", 0, 0, true }, { "BOTTOMLEFT", "BOTTOMRIGHT", 0, 0, true },
                                 { "TOPLEFT", "BOTTOMLEFT", 0, -1, false }, { "TOPRIGHT", "BOTTOMRIGHT", 0, -1, false } }) do
                local t = Tex(owner, layer, sub, WHITE, c)
                if e[5] then
                    t:SetPoint(e[1], box, e[1], 0, 0); t:SetPoint(e[2], box, e[2], 0, 0); t:SetHeight(1)
                else
                    t:SetPoint(e[1], box, e[1], 0, -1); t:SetPoint(e[2], box, e[2], 0, 1); t:SetWidth(1)
                end
                parts[#parts + 1] = t
            end
        else
            local t = Tex(owner, layer, sub, WHITE, c); t:SetAllPoints(box)
            parts[#parts + 1] = t
        end
        return parts
    end
    for corner, fl in pairs(RFLIP) do
        local t = Tex(owner, layer, sub, MEDIA .. "btn_round" .. R .. "_" .. kind, c)
        t:SetTexCoord(fl[1], fl[2], fl[3], fl[4]); t:SetSize(R, R); t:SetPoint(corner, box, corner, 0, 0)
        parts[#parts + 1] = t
    end
    local function Add(p1, p2, x1, y1, x2, y2, w, h)
        local t = Tex(owner, layer, sub, WHITE, c)
        t:SetPoint(p1, box, p1, x1, y1); t:SetPoint(p2, box, p2, x2, y2)
        if w then t:SetWidth(w) end
        if h then t:SetHeight(h) end
        parts[#parts + 1] = t
    end
    if kind == "line" then
        Add("TOPLEFT", "TOPRIGHT", R, 0, -R, 0, nil, 1)
        Add("BOTTOMLEFT", "BOTTOMRIGHT", R, 0, -R, 0, nil, 1)
        Add("TOPLEFT", "BOTTOMLEFT", 0, -R, 0, R, 1, nil)
        Add("TOPRIGHT", "BOTTOMRIGHT", 0, -R, 0, R, 1, nil)
    else
        Add("TOPLEFT", "BOTTOMRIGHT", R, 0, -R, 0)
        Add("TOPLEFT", "BOTTOMLEFT", 0, -R, 0, R, R, nil)
        Add("TOPRIGHT", "BOTTOMRIGHT", 0, -R, 0, R, R, nil)
    end
    return parts
end
local function RoundBox(owner, l, r, t, b, fillC, edgeC, layer)
    local box = Tex(owner, layer or "BACKGROUND", 0, WHITE, { 1, 1, 1, 0 })
    box:SetPoint("TOPLEFT", owner, "TOPLEFT", l, -t); box:SetPoint("BOTTOMRIGHT", owner, "BOTTOMRIGHT", -r, b)
    local fill = RoundPieces(owner, layer or "BACKGROUND", 1, box, "fill", fillC)
    local e = RoundPieces(owner, "BORDER", 1, box, "line", edgeC)
    -- the anchor stands in for the old fill texture
    box.SetVertexColor = function(_, r2, g2, b2, a2) for _, x in ipairs(fill) do x:SetVertexColor(r2, g2, b2, a2 or 1) end end
    local show, hide = box.Show, box.Hide
    box.SetShown = function(self, on) if on then self:Show() else self:Hide() end end
    box.Show = function(self) show(self); for _, x in ipairs(fill) do x:Show() end end
    box.Hide = function(self) hide(self); for _, x in ipairs(fill) do x:Hide() end end
    box.SetDesaturated = function(_, v) for _, x in ipairs(fill) do if x.SetDesaturated then x:SetDesaturated(v) end end end
    box.parts = fill
    return box, e
end
local function NavyBox(owner, l, r, t, b)   -- navy fill + blue edge on owner, inset by l/r/t/b
    return RoundBox(owner, l, r, t, b, { NAVY[1], NAVY[2], NAVY[3], 1 }, { BLUE[1], BLUE[2], BLUE[3], 0.9 })
end

-- Red/gold panel buttons (Left/Middle/Right art) -> navy, blue edge, gold text.
local function Button(b)
    W.done[b] = "button"
    Fade(T(b, "Left")); Fade(T(b, "Middle")); Fade(T(b, "Right")); Fade(T(b, "Center"))
    if b.GetHighlightTexture then Fade(b:GetHighlightTexture()) end
    local box = NavyBox(b, 1, 1, 1, 1)
    for _, x in ipairs(RoundPieces(b, "HIGHLIGHT", 0, box, "fill", { BLUE[1], BLUE[2], BLUE[3], 0.3 })) do x:SetBlendMode("ADD") end
    local F = Fonts()
    if b.SetNormalFontObject then
        b:SetNormalFontObject(F.button); b:SetHighlightFontObject(F.button); b:SetDisabledFontObject(F.disable)
    end
end

-- Checkboxes -> dark box, blue edge, gold check.
local function Check(b)
    W.done[b] = "check"
    local n = b.GetNormalTexture and b:GetNormalTexture()
    Fade(n)
    if b.GetPushedTexture then Fade(b:GetPushedTexture()) end
    if b.GetHighlightTexture then Fade(b:GetHighlightTexture()) end
    local w = math.min(b:GetWidth() or 0, b:GetHeight() or 0)
    local inset = w > 20 and math.floor((w - 18) / 2) or 3
    local fill = Tex(b, "BACKGROUND", 1, WHITE, { 0.03, 0.047, 0.086, 1 })
    fill:SetPoint("TOPLEFT", b, "TOPLEFT", inset, -inset); fill:SetPoint("BOTTOMRIGHT", b, "BOTTOMRIGHT", -inset, inset)
    local c = { BLUE[1], BLUE[2], BLUE[3], 1 }
    for _, s in ipairs({ { "TOPLEFT", "TOPRIGHT", "H" }, { "BOTTOMLEFT", "BOTTOMRIGHT", "H" },
                         { "TOPLEFT", "BOTTOMLEFT", "V" }, { "TOPRIGHT", "BOTTOMRIGHT", "V" } }) do
        local e = Tex(b, "BORDER", 1, WHITE, c); e:SetPoint(s[1], fill); e:SetPoint(s[2], fill)
        if s[3] == "H" then e:SetHeight(1) else e:SetWidth(1) end
    end
    local ck = b.GetCheckedTexture and b:GetCheckedTexture()
    if ck then ck:SetDesaturated(true); ck:SetVertexColor(GOLD[1], GOLD[2], GOLD[3]) end
    local dk = b.GetDisabledCheckedTexture and b:GetDisabledCheckedTexture()
    if dk then dk:SetDesaturated(true); dk:SetVertexColor(0.5, 0.5, 0.5) end
    local hl = Tex(b, "HIGHLIGHT", 0, WHITE, { BLUE[1], BLUE[2], BLUE[3], 0.25 })
    hl:SetAllPoints(fill); hl:SetBlendMode("ADD")
end

-- Blizzard's minimal scroll bar -> faint blue track, blue thumb, white arrows.
local function Scroll(s)
    W.done[s] = "scroll"
    local function Tint(t, c, a)
        if type(t) == "table" and t.SetVertexColor and not Forbidden(t) then
            if t.SetDesaturated then t:SetDesaturated(true) end
            t:SetVertexColor(c[1], c[2], c[3], a or 1)
        end
    end
    local tr = T(s, "Track")
    if tr then Tint(T(tr, "Begin"), BLUE, 0.35); Tint(T(tr, "Middle"), BLUE, 0.35); Tint(T(tr, "End"), BLUE, 0.35) end
    -- the thumb itself gets our gold art laid over it (AetherSkins_Pass3); no tint here,
    -- a desaturated thumb turned our gold white (user, Nov 25 11:36)
    for _, k in ipairs({ "Back", "Forward" }) do
        local a = T(s, k)
        if a then Tint(T(a, "Texture") or (a.GetNormalTexture and a:GetNormalTexture()), TEXT) end
    end
end

-- Bottom tabs (PanelTabButtonTemplate) -> navy, blue edge; gold edge when selected.
local tabEdges = setmetatable({}, { __mode = "k" })
local tabText = setmetatable({}, { __mode = "k" })   -- tab -> our own label
local function TabColor(tab)
    local e = tabEdges[tab]; if not e then return end
    local la = T(tab, "LeftActive")
    local sel = la and la:IsShown()
    local c = sel and GOLD or BLUE
    for _, t in ipairs(e) do t:SetVertexColor(c[1], c[2], c[3], sel and 1 or 0.9) end
    -- text like the Hub's tabs: gold when picked, light gray otherwise
    local own = tabText[tab]
    if own then
        if sel then own:SetTextColor(GOLD[1], GOLD[2], GOLD[3]) else own:SetTextColor(0.85, 0.85, 0.85) end
        -- Blizzard's own label stays hidden: every one of its text regions,
        -- each time a tab is picked or unpicked (user, Nov 25 15:22: Buyback
        -- showed Blizzard's gold label above ours)
        if tab.GetRegions then
            for _, r in ipairs({ tab:GetRegions() }) do
                if r ~= own and r.GetObjectType and r:GetObjectType() == "FontString" and r.SetAlpha then r:SetAlpha(0) end
            end
        end
    end
end
W.TabColor = TabColor
-- Blizzard's label comes back on the unpicked tab without any SetAlpha call
-- we can hook (user, Nov 30 04:18: /run showed MerchantFrameTab2.Text at
-- alpha 1, Tab1's at 0; same bug as Nov 25 15:22 and Nov 29 21:02). So a
-- small watcher puts it back to 0 on every frame while the tab is on screen:
-- a handful of tabs, one GetAlpha each, nothing to do when no window is open.
-- (Dec 9 cleanup: it sleeps while no watched tab is on screen, and a tab
-- showing wakes it.)
local tabBliz = setmetatable({}, { __mode = "k" })   -- tab -> Blizzard's label
local tabHooked = setmetatable({}, { __mode = "k" })
local tabWatch
local function WakeTabWatch() if tabWatch then tabWatch:Show() end end
local function WatchTabText(tab, text)
    tabBliz[tab] = text
    if not CreateFrame then return end
    if not tabWatch then
        tabWatch = CreateFrame("Frame")
        tabWatch:SetScript("OnUpdate", function(self)
            local any = false
            for t, fs in pairs(tabBliz) do
                if t.IsVisible and t:IsVisible() then
                    any = true
                    if fs.GetAlpha and fs:GetAlpha() > 0 then fs:SetAlpha(0) end
                end
            end
            if not any then self:Hide() end
        end)
    end
    if not tabHooked[tab] and tab.HookScript then
        tabHooked[tab] = true
        tab:HookScript("OnShow", WakeTabWatch)
    end
    WakeTabWatch()
end
W.WatchTabText = WatchTabText
local function Tab(tab)
    W.done[tab] = "tab"
    local sq, sqa = T(tab, "SquareBackground"), T(tab, "SquareBackgroundActive")
    if (sq and sq.IsShown and sq:IsShown()) or (sqa and sqa.IsShown and sqa:IsShown()) then
        W.done[tab] = "sqtab"
        if W.SquareTab then W.SquareTab(tab) end
        return
    end
    for _, k in ipairs({ "Left", "Middle", "Right", "LeftActive", "MiddleActive", "RightActive",
                         "LeftHighlight", "MiddleHighlight", "RightHighlight" }) do
        local t = T(tab, k)
        if t and t.GetAlpha then
            -- Active pieces stay as Blizzard shows/hides them (we read that for
            -- the gold edge) but turn invisible.
            Fade(t)
        end
    end
    -- The box is centered on the tab's text, not stretched over the whole
    -- button: Blizzard's tab buttons are taller than their art, and the text
    -- sits where the art was, so a full-height box left it low (user, Nov 25,
    -- Talents' Primary / Secondary).
    -- The selected tab's text sits a few pixels higher than the others, so a
    -- box tied to each tab's own text came out at different heights (user,
    -- Nov 25, Merchant / Buyback). The box is tied to the tab instead, at the
    -- tab's middle on every window (user Dec 22 08:04 "always zero", mock/
    -- tab_box_offset.py; until 1.29.13 a measured offset that never worked
    -- left some rows 2 px lower).
    local fill, e = NavyBox(tab, 4, 4, 2, 4)
    local text = T(tab, "Text") or (tab.GetFontString and tab:GetFontString())
    if type(text) == "table" and text.GetObjectType then
        local dy = 0
        local h = (text.GetStringHeight and text:GetStringHeight()) or 12
        if type(h) ~= "number" or h <= 0 then h = 12 end
        fill:ClearAllPoints()
        fill:SetPoint("LEFT", tab, "LEFT", 4, 0)
        fill:SetPoint("RIGHT", tab, "RIGHT", -4, 0)
        fill:SetPoint("TOP", tab, "CENTER", 0, dy + h / 2 + 7)
        fill:SetPoint("BOTTOM", tab, "CENTER", 0, dy - h / 2 - 7)
        -- Blizzard lifts the picked tab's text a few pixels; ours stays put in
        -- the middle of the box, so only the color says which one is open
        -- (user, Nov 25 13:39). Blizzard's text turns invisible and ours
        -- copies its words.
        if not tabText[tab] and tab.CreateFontString then
            local own = tab:CreateFontString(nil, "OVERLAY")
            local okf, fo = pcall(text.GetFontObject, text)
            if okf and fo then own:SetFontObject(fo) else own:SetFontObject(Fonts().button) end
            own:SetPoint("LEFT", fill, "LEFT", 4, 0); own:SetPoint("RIGHT", fill, "RIGHT", -4, 0)
            own:SetJustifyH("CENTER")
            local okt, words = pcall(text.GetText, text)
            own:SetText(okt and words or "")
            text:SetAlpha(0)
            if hooksecurefunc then
                pcall(hooksecurefunc, text, "SetText", function(_, w) own:SetText(w or "") end)
                pcall(hooksecurefunc, text, "SetAlpha", function(self, a) if a and a > 0 then self:SetAlpha(0) end end)
            end
            tabText[tab] = own
            WatchTabText(tab, text)
        end
    end
    tabEdges[tab] = e
    TabColor(tab)
end

-- Search and input boxes (Left/Middle/Right art on an EditBox) -> dark, blue edge.
local function Input(eb)
    W.done[eb] = "input"
    Fade(T(eb, "Left")); Fade(T(eb, "Middle")); Fade(T(eb, "Right"))
    -- dark, with a soft rounded blue edge (Release C)
    RoundBox(eb, -4, 0, 0, 0, { 0.03, 0.047, 0.086, 1 }, { BLUE[1], BLUE[2], BLUE[3], 0.8 })
end

-- Insets (InsetFrameTemplate) -> a faint dark panel with a fine blue line.
local function Inset(f)
    W.done[f] = "inset"
    Fade(T(f, "NineSlice")); Fade(T(f, "Bg"))
    -- the content area: page blue (small ones, like the money bar: navy);
    -- no more near-black (user, Nov 25 14:00: "black areas ... covered")
    local okh, h = pcall(f.GetHeight, f)
    local small = okh and type(h) == "number" and h > 0 and h < 60
    local c = small and { NAVY[1], NAVY[2], NAVY[3], 1 } or { PAGE[1], PAGE[2], PAGE[3], 1 }
    if not small and AetherHub_SoftPane then
        -- the content area is a soft-edged reading pane: solid under the
        -- text, its edges fading into the window's mist (user Dec 15 11:26)
        AetherHub_SoftPane(f, 0, 0, 0, 0, c)
        return
    end
    local fill = Tex(f, "BACKGROUND", -6, WHITE, c)
    fill:SetAllPoints(f)
    Edge(f, "BORDER", -1, { 0.24, 0.43, 0.69, 0.9 }, 0)
end

-- What a widget is, from Blizzard's template keys.
local function Kind(o)
    local ok, t = pcall(o.GetObjectType, o)
    if not ok then return end
    if t == "CheckButton" then
        local n = o.GetNormalTexture and o:GetNormalTexture()
        -- only real checkboxes: big picture buttons (Legacy Tree cards,
        -- 67-110px) are CheckButtons too and lost their art to our box
        local okw, w = pcall(o.GetWidth, o)
        if n and o.GetCheckedTexture and o:GetCheckedTexture() and not T(o, "Ring") and not (okw and w and w > 34) then return "check" end
    elseif t == "Button" then
        if T(o, "LeftActive") and T(o, "MiddleActive") then return "tab" end
        if T(o, "Left") and T(o, "Right") and (T(o, "Middle") or T(o, "Center")) and o.GetFontString and o:GetFontString() then return "button" end
    elseif t == "EditBox" then
        if T(o, "Left") and T(o, "Right") and T(o, "Middle") then return "input" end
    end
    local tr = T(o, "Track")
    if (tr and T(tr, "Thumb")) or (T(o, "Thumb") and T(o, "Back") and T(o, "Forward")) then return "scroll" end
    if T(o, "NineSlice") and o.layoutType == "InsetFrameTemplate" then return "inset" end
end
W.Kind = Kind

local STYLE = { check = Check, tab = Tab, button = Button, input = Input, scroll = Scroll, inset = Inset }

-- Style everything inside a window (depth-first, capped).
function W.Contents(root)
    local seen, count = 0, 0
    local function Walk(f, depth)
        if depth > 10 or seen > 4000 then return end
        local kids = { f:GetChildren() }
        for i = 1, #kids do
            local k = kids[i]
            seen = seen + 1
            if not Forbidden(k) then
                if not W.done[k] then
                    local kind = Kind(k)
                    if kind and STYLE[kind] then
                        local ok = Caught("style " .. tostring(kind), STYLE[kind], k)
                        if ok then count = count + 1 else W.done[k] = "failed" end
                    end
                end
                if W.Visit then Caught("visit", W.Visit, k, root) end
                if W.done[k] ~= "close" then Walk(k, depth + 1) end
            end
        end
    end
    if W.Visit then Caught("visit", W.Visit, root, root) end
    Walk(root, 0)
    if W.AfterWalk then Caught("after walk", W.AfterWalk, root) end
    return count
end

-- ------------------------------------------
-- Which frames are windows we skin
-- ------------------------------------------
-- Icon pickers (IconSelectorPopupFrameTemplate: the macro icon window and
-- its kin): a BorderBox of diamond-metal art, an icon grid, no title.
local function IsIconPopup(f)
    return (T(f, "BorderBox") and T(f, "IconSelector")) and true or false
end
W.IsIconPopup = IsIconPopup
function W.IsWindow(f)
    if Forbidden(f) or type(f) ~= "table" or not f.GetObjectType then return false end
    if f.aetherTrim then return false end                    -- one of our own Aether windows
    if IsIconPopup(f) then return true end                   -- icon pickers (user Dec 7: "the old interface")
    if f == _G.GameMenuFrame then return true end            -- diamond-metal frame, no NineSlice (Nov 25)
    if T(f, "NineSlice") and (T(f, "TitleContainer") or T(f, "PortraitContainer")) then return true end
    local bf = T(f, "BorderFrame")       -- WorldMapFrame keeps its window art one level down
    return (bf and T(bf, "NineSlice") and T(bf, "TitleContainer")) and true or false
end

-- The money boxes end BID_GAP px before the Bid button. Their pill art
-- spills past the boxes' own edge (by ~8 px in the user's shot), so the
-- spill is measured from the art and the boxes move left by it; the Bid
-- button stays where Blizzard put it, clear of the Buyout button.
W.BID_GAP = 8
local function RightOf(o)
    local ok, r = pcall(o.GetRight, o)
    if ok and type(r) == "number" and not (issecretvalue and issecretvalue(r)) then return r end
end
function W.BidSpill(amt)
    local edge, own = nil, RightOf(amt)
    if not own then return 8 end
    local function Look(o)
        local r = RightOf(o)
        if r and (not edge or r > edge) then edge = r end
        if o.GetRegions then for _, g in ipairs({ o:GetRegions() }) do local rr = RightOf(g); if rr and (not edge or rr > edge) then edge = rr end end end
    end
    for _, k in ipairs({ "GoldBox", "SilverBox", "CopperBox" }) do local b = T(amt, k); if b then Look(b) end end
    if not edge then return 8 end
    return math.max(0, math.min(40, edge - own))
end
function W.BidGap(ah)
    local buy = T(ah, "ItemBuyFrame")
    local bf = buy and T(buy, "BidFrame")
    local btn, amt = bf and T(bf, "BidButton"), bf and T(bf, "BidAmount")
    if not (btn and amt) then return false end
    local function Lay()
        -- exactly where Blizzard had it (just after the boxes' own width),
        -- now pinned to the bid frame so the boxes can hang off it
        local okw, w = pcall(amt.GetWidth, amt)
        btn:ClearAllPoints()
        if okw and type(w) == "number" and w > 0 and not (issecretvalue and issecretvalue(w)) then
            btn:SetPoint("LEFT", bf, "LEFT", w, 0)
        else
            btn:SetPoint("RIGHT", bf, "RIGHT", 0, 0)
        end
        amt:ClearAllPoints(); amt:SetPoint("RIGHT", btn, "LEFT", -(W.BID_GAP + W.BidSpill(amt)), 0)
    end
    Lay()
    -- measured again once the frame is on screen and its art has a place
    if not W.bidHooked and buy.HookScript then
        W.bidHooked = true
        buy:HookScript("OnShow", function()
            if C_Timer and C_Timer.After then C_Timer.After(0, function() Caught("bid gap", Lay) end) else Caught("bid gap", Lay) end
        end)
    end
    return true
end

function W.Skin(f)
    if not Enabled() or not W.IsWindow(f) then return false end
    -- Only a protected window has to wait for combat to end. The loot
    -- window (and most others) can be styled in combat; before 1.29.11
    -- the first loot of a session, opened as the kill ends combat, showed
    -- Blizzard's own frame until combat ended (user's clip, Dec 22 04:07)
    if InCombatLockdown and InCombatLockdown() then
        local okp, prot = pcall(f.IsProtected, f)
        if not okp or prot then pending[f] = true; return false end
    end
    if not W.skinned[f] then
        W.skinned[f] = true
        local chrome = (not T(f, "NineSlice") and T(f, "BorderFrame")) or f
        Fade(T(chrome, "NineSlice")); Fade(T(f, "Bg")); Fade(T(chrome, "TopTileStreaks"))
        Fade(T(f, "Background")); Fade(T(chrome, "Underlay"))
        local nm = f.GetName and f:GetName()
        if nm and _G[nm .. "Bg"] then Fade(_G[nm .. "Bg"]) end
        -- Auction House: the Bid button sits flush against the money boxes,
        -- whose rounded pills then ran over its left end (user, Dec 22
        -- 17:34). It now starts a clear gap after the copper pill.
        if f == _G.AuctionHouseFrame then Caught("bid gap", W.BidGap, f) end
        -- Game Menu: Blizzard's diamond-metal border and header go; our own
        -- title in the strip shows the same words (user, Nov 25 13:04)
        if f == _G.GameMenuFrame then
            local bd = T(f, "Border")
            if bd and bd.GetRegions then for _, r in ipairs({ bd:GetRegions() }) do Fade(r) end end
            local hd = T(f, "Header")
            if hd then
                for _, k in ipairs({ "LeftBG", "RightBG", "CenterBG" }) do Fade(T(hd, k)) end
                local ht = T(hd, "Text")
                if ht and ht.SetAlpha then
                    local ok, words = pcall(ht.GetText, ht)
                    ht:SetAlpha(0)
                    local tt = f:CreateFontString(nil, "OVERLAY")
                    tt:SetFontObject(Fonts().title); tt:SetPoint("TOP", f, "TOP", 0, -5)
                    tt:SetText((ok and words) or _G.MAINMENU_BUTTON or "Game Menu")
                end
            end
        end
        -- Icon pickers: Blizzard's border art and background go; the name box
        -- gets the dark rounded box of our other inputs
        local popup = IsIconPopup(f)
        if popup then
            local bb = T(f, "BorderBox")
            for _, r in ipairs({ bb:GetRegions() }) do
                local okt, kind = pcall(r.GetObjectType, r)
                if okt and kind == "Texture" then Fade(r) end
            end
            Fade(T(f, "BG"))
            local eb = T(bb, "IconSelectorEditBox")
            if eb and not W.done[eb] then
                W.done[eb] = "input"
                for _, k in ipairs({ "IconSelectorPopupNameLeft", "IconSelectorPopupNameMiddle", "IconSelectorPopupNameRight" }) do Fade(T(eb, k)) end
                RoundBox(eb, -6, 0, 0, 0, { 0.03, 0.047, 0.086, 1 }, { BLUE[1], BLUE[2], BLUE[3], 0.8 })
            end
        end
        Frame(f, popup)
        Crest(chrome)
        local title = (T(chrome, "TitleContainer") and T(chrome.TitleContainer, "TitleText")) or T(f, "TitleText")
        if title and title.SetFontObject then title:SetFontObject(Fonts().title) end
        Close(T(chrome, "CloseButton") or (nm and _G[nm .. "CloseButton"]))
        if T(f, "Inset") and not W.done[f.Inset] then Caught("inset", Inset, f.Inset) end
        local name = f.GetName and f:GetName() or (f.GetDebugName and f:GetDebugName()) or "?"
        W.names[#W.names + 1] = name
        -- content that appears later (tabs switched, lists filled) gets styled on each show
        if f.HookScript then f:HookScript("OnShow", function(self) if Enabled() then W.Contents(self) end end) end
    end
    W.Contents(f)
    return true
end

-- Blizzard windows by name (some load later, with their Blizzard_ addon).
W.KNOWN = {
    "CharacterFrame", "FriendsFrame", "SocialUIFrame", "LegacySystemFrame", "LFGListingFrame", "LFGBrowseFrame", "LFGWhoListFrame", "PVEFrame", "PlayerSpellsFrame", "SpellBookFrame", "PlayerTalentFrame",
    "ProfessionsFrame", "CollectionsJournal", "EncounterJournal", "AchievementFrame", "CommunitiesFrame",
    "GuildFrame", "MerchantFrame", "GossipFrame", "QuestFrame", "MailFrame", "OpenMailFrame", "TradeFrame",
    "BankFrame", "AuctionHouseFrame", "ClassTrainerFrame", "TaxiFrame", "DressUpFrame", "ItemTextFrame",
    "PetStableFrame", "InspectFrame", "ChannelFrame", "MacroFrame", "KeyBindingFrame", "WardrobeFrame",
    "ItemSocketingFrame", "TradeSkillFrame", "LootFrame", "GuildBankFrame", "QuestLogPopupDetailFrame",
    "WorldMapFrame", "CalendarFrame", "TimeManagerFrame", "HelpFrame", "PlayerChoiceFrame", "GameMenuFrame",
    "MacroPopupFrame", "GearManagerPopupFrame", "GuildBankPopupFrame",   -- icon pickers
}

local hooked = setmetatable({}, { __mode = "k" })
function W.Watch(f)
    if not f or hooked[f] or not W.IsWindow(f) then return end
    hooked[f] = true
    f:HookScript("OnShow", function(self) W.Skin(self) end)
    if f:IsShown() then W.Skin(f) end
end

function W.ScanKnown()
    for _, n in ipairs(W.KNOWN) do
        local f = _G[n]
        if f then Caught("watch", W.Watch, f) end
    end
end

function W.Init()
    if not Enabled() or W.started then return end
    W.started = true
    Fonts()
    Caught("gold text", W.GoldText)
    W.ScanKnown()
    local ev = CreateFrame("Frame")
    ev:RegisterEvent("ADDON_LOADED"); ev:RegisterEvent("PLAYER_ENTERING_WORLD")
    ev:SetScript("OnEvent", function() Caught("scan", W.ScanKnown) end)
    -- any other standard window, when Blizzard opens it as a panel
    if hooksecurefunc then
        if ShowUIPanel then hooksecurefunc("ShowUIPanel", function(f) if f then Caught("watch", W.Watch, f) end end) end
        if PanelTemplates_SelectTab then hooksecurefunc("PanelTemplates_SelectTab", function(t) TabColor(t) end) end
        if PanelTemplates_DeselectTab then hooksecurefunc("PanelTemplates_DeselectTab", function(t) TabColor(t) end) end
        if PanelTemplates_UpdateTabs then
            hooksecurefunc("PanelTemplates_UpdateTabs", function(frame)
                if frame and frame.Tabs then for _, t in ipairs(frame.Tabs) do TabColor(t) end end
            end)
        end
    end
end

-- Helpers shared with AetherSkins_Pass2.lua
W.H = { Tex = Tex, Fade = Fade, T = T, Edge = Edge, NavyBox = NavyBox, RoundBox = RoundBox, RoundPieces = RoundPieces, Fonts = Fonts, Forbidden = Forbidden,
        MEDIA = MEDIA, WHITE = WHITE, GOLD = GOLD, BLUE = BLUE, NAVY = NAVY, PAGE = PAGE, PANEL = PANEL, TEXT = TEXT, FontFile = FontFile,
        Close = Close, Coin = Coin }

-- The window under the mouse (or its window), for /skins this.
function W.SkinUnderMouse()
    local foci = GetMouseFoci and GetMouseFoci() or { GetMouseFocus and GetMouseFocus() }
    local f = foci and foci[1]
    while f and not W.IsWindow(f) do f = f.GetParent and f:GetParent() end
    if f then W.Watch(f); W.Skin(f); return f end
end

-- /skins tree: the structure of the window under the mouse, so the second
-- pass can style Forever's own parts by name (they aren't Blizzard's
-- standard templates). Saved in AetherSkinsDB.lastTree for the Hub's Debug
-- page to show in its copy box. Names only: no text that could be secret.
local function KeyIn(parent, child)
    if type(parent) ~= "table" then return nil end
    local ok, key = pcall(function()
        for k, v in pairs(parent) do if v == child and type(k) == "string" then return k end end
    end)
    return ok and key or nil
end
local function Describe(o, parent)
    local ok, kind = pcall(o.GetObjectType, o)
    kind = ok and kind or "?"
    local name = (o.GetName and o:GetName()) or nil
    local key = KeyIn(parent, o)
    local bits = { kind, name or ("." .. (key or "?")) }
    if o.GetWidth then
        local okw, w, h = pcall(function() return o:GetWidth(), o:GetHeight() end)
        if okw and w and not (issecretvalue and (issecretvalue(w) or issecretvalue(h))) then
            bits[#bits + 1] = string.format("%dx%d", math.floor(w + 0.5), math.floor(h + 0.5))
        end
    end
    if o.IsShown and not o:IsShown() then bits[#bits + 1] = "hidden" end
    if kind == "Texture" then
        local a = o.GetAtlas and o:GetAtlas()
        local t = o.GetTexture and o:GetTexture()
        if a and not (issecretvalue and issecretvalue(a)) then bits[#bits + 1] = "atlas=" .. tostring(a)
        elseif t and not (issecretvalue and issecretvalue(t)) then bits[#bits + 1] = "tex=" .. tostring(t) end
    end
    if W.done[o] then bits[#bits + 1] = "[styled " .. W.done[o] .. "]" end
    return table.concat(bits, " ")
end
local MAX_LINES = 1500
function W.Tree(root)
    local lines, count = {}, 0
    local function Walk(f, parent, depth)
        if count >= MAX_LINES or Forbidden(f) then return end
        count = count + 1
        local line = string.rep("  ", depth) .. Describe(f, parent)
        -- A hidden part (another tab's page, gamepad hints): one line, not its insides.
        if f.IsShown and not f:IsShown() and depth > 0 then
            local n = f.GetNumChildren and f:GetNumChildren() or 0
            local r = f.GetNumRegions and f:GetNumRegions() or 0
            lines[#lines + 1] = line .. string.format(" (%d parts inside, skipped)", n + r)
            return
        end
        lines[#lines + 1] = line
        if depth >= 7 then return end
        if f.GetRegions then
            for _, r in ipairs({ f:GetRegions() }) do
                if count >= MAX_LINES then break end
                if not Forbidden(r) and not W.ours[r] then
                    count = count + 1
                    lines[#lines + 1] = string.rep("  ", depth + 1) .. Describe(r, f)
                end
            end
        end
        if f.GetChildren then
            for _, c in ipairs({ f:GetChildren() }) do Walk(c, f, depth + 1) end
        end
    end
    Walk(root, root.GetParent and root:GetParent(), 0)
    if count >= MAX_LINES then lines[#lines + 1] = "(stopped at " .. MAX_LINES .. " lines)" end
    return lines
end
function W.TreeUnderMouse()
    local foci = GetMouseFoci and GetMouseFoci() or { GetMouseFocus and GetMouseFocus() }
    local f = foci and foci[1]
    local top = f
    while f do
        if W.IsWindow(f) then top = f; break end
        f = f.GetParent and f:GetParent()
        if f == UIParent then break end
    end
    if not top or top == UIParent then return nil end
    local name = (top.GetName and top:GetName()) or "window"
    AetherSkinsDB = AetherSkinsDB or {}
    AetherSkinsDB.lastTree = { name = name, lines = W.Tree(top) }
    return name, #AetherSkinsDB.lastTree.lines
end

function W.Debug(print)
    print(("Windows: %s; %d skinned; Blizzard yellow text turned gold on %d fonts.")
        :format(Enabled() and "on" or "off", #W.names, W.goldDone or 0))
    if #W.names > 0 then print("  " .. table.concat(W.names, ", ")) end
    local kinds = {}
    for _, k in pairs(W.done) do kinds[k] = (kinds[k] or 0) + 1 end
    local out = {}
    for k, n in pairs(kinds) do out[#out + 1] = k .. " " .. n end
    table.sort(out)
    if #out > 0 then print("  Styled inside: " .. table.concat(out, ", ")) end
end

local ev = CreateFrame("Frame")
ev:RegisterEvent("PLAYER_LOGIN")
ev:RegisterEvent("ADDON_LOADED")
ev:RegisterEvent("PLAYER_REGEN_ENABLED")
ev:SetScript("OnEvent", function(_, event, arg)
    if event == "PLAYER_LOGIN" then
        W.Init()
    elseif event == "ADDON_LOADED" then
        if W.started and type(arg) == "string" and arg:find("^Blizzard_") then W.ScanKnown() end
    elseif event == "PLAYER_REGEN_ENABLED" then
        for f in pairs(pending) do pending[f] = nil; W.Skin(f) end
    end
end)
