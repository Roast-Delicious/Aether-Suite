-- AetherSkins, Build 2 designs (Nov 25), all approved from mockups:
--   side tabs: flat gold glyphs on navy, the open tab with a thick gold
--     frame, gold notch and soft gold glow (mock/sidetabs_flat.py B,
--     mock/crests_flat.py); the Character tab keeps your portrait
--   window crests: flat gold glyphs on a navy disc (map, spellbook,
--     talents, Group Finder, Friends, Progress Track)
--   vendor: flat gold repair, guild repair and sell-junk buttons
--     (mock/vendor.py A)
--   scroll bars: beveled gold thumb on a dark navy track, the arrows our
--     3D gold chevrons (mock/slider3d.py)
--   quest and gossip pages: the Aether page (mock/pass2_parch.py 3), gold
--     headings, gossip choices in Aether blue (mock/gossip_opt.py B)
--   Friends: the picked friend brighter, with a gold notch and blue edge;
--     a thin blue edge under the mouse (mock/friends_sel.py A)
--   a corner grip on every window but the quest windows: drag to scale,
--     right-click to reset; saved per window.
-- Same safety rules: Blizzard's art is faded, tinted or given our texture;
-- nothing of Blizzard's is moved (the grip scales the whole window, as
-- Blizzard's own UI scale does); hooks are post-hooks.

local W = AetherSkins_Windows
local P = W and W.P2
if not (P and P.H and W.H) then return end
local H, PH = W.H, P.H
local Tex, T, Edge, Forbidden = H.Tex, H.T, H.Edge, H.Forbidden
local MEDIA, WHITE, GOLD, BLUE, NAVY, TEXT = H.MEDIA, H.WHITE, H.GOLD, H.BLUE, H.NAVY, H.TEXT
local PAGE = H.PAGE or { 10 / 255, 11 / 255, 14 / 255 }
local Tint, Atlas, FileID, Shown, Once, HookShow = PH.Tint, PH.Atlas, PH.FileID, PH.Shown, PH.Once, PH.HookShow
local weak = PH.weak
local P3 = {}
W.P3 = P3
local Usable

-- ------------------------------------------
-- Gold when you can click it, gray when you can't (user, Nov 25)
-- ------------------------------------------
local usable = weak()            -- button -> { look = fn }
local GRAY = { 0.62, 0.65, 0.72 }
Usable = function(b, o, extra, col)
    local u = usable[b]
    if not u then
        u = { list = {} }
        usable[b] = u
        u.look = function()
            local okE, en = pcall(function() return not b.IsEnabled or b:IsEnabled() end)
            local on = (not okE) or en
            if on and u.extra then local okX, x = pcall(u.extra); on = okX and x end
            for ob, c in pairs(u.list) do
                if ob.SetDesaturated then ob:SetDesaturated(not on) end
                local k = on and c or GRAY
                ob:SetVertexColor(k[1], k[2], k[3], 1)
            end
            if u.onLook then pcall(u.onLook, on) end
        end
        if hooksecurefunc then
            for _, m in ipairs({ "Enable", "Disable", "SetEnabled" }) do
                if b[m] then pcall(hooksecurefunc, b, m, u.look) end
            end
        end
    end
    if o then u.list[o] = col or { 1, 1, 1 } end
    if extra then u.extra = extra end
    u.look()
    return u
end
P3.Usable = Usable
function P3.RefreshUsable() for _, u in pairs(usable) do pcall(u.look) end end
-- repairs and money change without the buttons being touched
if CreateFrame then
    local ev = CreateFrame("Frame")
    for _, e in ipairs({ "MERCHANT_SHOW", "MERCHANT_UPDATE", "UPDATE_INVENTORY_DURABILITY", "PLAYER_MONEY", "BAG_UPDATE_DELAYED" }) do
        pcall(ev.RegisterEvent, ev, e)
    end
    ev:SetScript("OnEvent", function() P3.RefreshUsable() end)
end

-- ------------------------------------------
-- Page arrows (vendor, Spellbook): our chevron inside a navy square
-- ------------------------------------------
local PAGE_DIR = { ["130864"] = "right", ["130865"] = "right", ["130866"] = "right",
                   ["130867"] = "left", ["130868"] = "left", ["130869"] = "left" }
function P.PageArrow(t, id)
    local dir = PAGE_DIR[id]
    local b = t.GetParent and t:GetParent()
    if not dir or not b or not b.CreateTexture then return false end
    t:SetAlpha(0)
    if not Once(b, "pagearrow") then return true end
    local okw, bw = pcall(b.GetWidth, b)
    local q = math.min(26, math.max(14, ((okw and bw) or 32) - 6))
    local s = Tex(b, "BACKGROUND", 7, WHITE, { NAVY[1], NAVY[2], NAVY[3], 1 })
    s:SetSize(q, q); s:SetPoint("CENTER", b, "CENTER")
    local f = CreateFrame("Frame", nil, b)
    f:SetSize(q, q); f:SetPoint("CENTER", b, "CENTER")
    local e = Edge(f, "BORDER", 1, { BLUE[1], BLUE[2], BLUE[3], 1 }, 0)
    local c = Tex(b, "ARTWORK", 7, MEDIA .. "chev3d_" .. dir, { 1, 1, 1, 1 })
    c:SetSize(q - 6, q - 6); c:SetPoint("CENTER", b, "CENTER")
    local u = Usable(b, c)
    u.onLook = function(on)
        local k = on and BLUE or { 0.24, 0.27, 0.35 }
        for _, x in ipairs(e) do x:SetVertexColor(k[1], k[2], k[3], 1) end
    end
    u.look()
    if b.HookScript then
        b:HookScript("OnMouseDown", function() c:ClearAllPoints(); c:SetPoint("CENTER", b, "CENTER", 1, -1) end)
        b:HookScript("OnMouseUp", function() c:ClearAllPoints(); c:SetPoint("CENTER", b, "CENTER") end)
    end
    return true
end

-- ------------------------------------------
-- Side tabs: glyph, thick gold frame and glow on the open one
-- ------------------------------------------
local TAB_BY_ICON = {
    ["8197103"] = "tab_rep", ["2447783"] = "tab_skills", ["8197098"] = "tab_pvp", ["8197097"] = "tab_pvp", -- PvP tab: Horde / Alliance icon
    ["8197078"] = "tab_coin", ["8197104"] = "tab_stats", ["8197096"] = "gl_eyeball",
    ["2056011"] = "gl_track", ["413584"] = "tab_pvp", ["442272"] = "gl_talents",
    ["8197095"] = "gl_search", ["8197123"] = "gl_people",          -- Group Finder browse / who
    -- professions (flat set approved Nov 25 12:22, mock/profs_flat.py)
    ["8197101"] = "pr_overview", ["136247"] = "pr_leather", ["134366"] = "pr_skinning", ["135966"] = "pr_firstaid",
    ["136245"] = "pr_fishing", ["133971"] = "pr_cooking", ["136241"] = "pr_blacksmith", ["136248"] = "pr_mining",
    ["136246"] = "pr_herbalism", ["136240"] = "pr_alchemy", ["136249"] = "pr_tailoring", ["136244"] = "pr_enchanting",
    ["136243"] = "pr_engineering", ["134071"] = "pr_jewel", ["237171"] = "pr_inscription",
    -- Collections (mock/coll_flat.py)
    ["2143124"] = "cl_mount", ["5279604"] = "cl_pet", ["8197120"] = "cl_toy", ["7539422"] = "cl_appearance",
}
local TAB_BY_NAME = { CollectionsJournalTab1 = "cl_mount", CollectionsJournalTab2 = "cl_pet", CollectionsJournalTab3 = "cl_toy",
    CollectionsJournalTab4 = "cl_heirloom", CollectionsJournalTab5 = "cl_appearance" }
local TAB_BY_ATLAS = { { "^friends%-icon%-tab%-friends", "gl_friends" }, { "^friends%-icon%-tab%-recentAllies", "gl_clock" },
    { "^friends%-icon%-tab%-friendRequest", "gl_request" }, { "^friends%-icon%-tab%-raid", "gl_people" } }
-- Group Finder keys (dumps 14:36): ListingTab, BrowsingTab, WhoListingTab.
-- "WhoListingTab" contains "Listing", so Who goes first (it showed the eye).
local TAB_BY_KEY = { { "^WhoListing", "gl_people" }, { "^Who", "gl_people" }, { "^Brows", "gl_search" },
    { "^Listing", "gl_eyeball" },
    { "RewardTrack", "gl_track" }, { "Challenge", "tab_pvp" }, { "Tree", "gl_talents" } }

local function TabKey(tab)
    local par = tab.GetParent and tab:GetParent()
    if type(par) == "table" then
        for k, v in pairs(par) do if v == tab and type(k) == "string" then return k end end
    end
    -- loose tabs (Group Finder): the debug path still names them
    local ok, dn = pcall(function() return tab.GetDebugName and tab:GetDebugName() end)
    if ok and type(dn) == "string" then return dn:match("([%w_]+)$") or dn end
end
function P3.TabGlyph(tab)
    local ic = T(tab, "Icon")
    local a = ic and Atlas(ic)
    if a then for _, m in ipairs(TAB_BY_ATLAS) do if a:find(m[1]) then return m[2] end end end
    local nm = tab.GetName and tab:GetName()
    if nm and TAB_BY_NAME[nm] then return TAB_BY_NAME[nm] end
    -- by key first: Group Finder's Listing and Who tabs share one icon
    -- (user, Nov 25 14:12: both showed the eye; Browse kept Blizzard's)
    local key = TabKey(tab) or nm
    if key then for _, m in ipairs(TAB_BY_KEY) do if key:find(m[1]) then return m[2] end end end
    local id = ic and FileID(ic)
    if id and TAB_BY_ICON[id] then return TAB_BY_ICON[id] end
    -- the bank's chest tab (user Nov 28 11:19, A of mock/bank_tab.py): its
    -- icon ID isn't known yet, so any tab we don't know on the bank window
    local w = tab
    for _ = 1, 6 do
        w = w and w.GetParent and w:GetParent()
        if not w then break end
        local wn = w.GetName and w:GetName()
        if wn == "BankFrame" then return "gl_chest" end
    end
    return nil     -- the portrait tab, or one we don't know: Blizzard's icon stays
end

local extra = weak()
function P.SideTabExtra(tab)
    local p = PH.tabParts[tab]; if not p then return end
    local x = extra[tab]
    if not x then
        x = {}
        extra[tab] = x
        -- the thick frame: two more gold rings inside the edge, on a frame over the fill
        local ff = CreateFrame("Frame", nil, tab)
        ff:SetPoint("TOPLEFT", p.fill, "TOPLEFT"); ff:SetPoint("BOTTOMRIGHT", p.fill, "BOTTOMRIGHT")
        -- rounded like the tab's own edge (radius 5): ring 1 = radius 4,
        -- ring 2 = radius 3, so the corners stay solid (user 16:49: square
        -- rings left notches in the rounded corners)
        x.rings = {}
        for i = 1, 2 do
            local box = Tex(ff, "BORDER", 2, WHITE, { 1, 1, 1, 0 })
            box:SetPoint("TOPLEFT", ff, "TOPLEFT", i, -i); box:SetPoint("BOTTOMRIGHT", ff, "BOTTOMRIGHT", -i, i)
            local parts = H.RoundPieces and H.RoundPieces(ff, "BORDER", 2, box, "line", { GOLD[1], GOLD[2], GOLD[3], 1 }, 5 - i)
                or Edge(ff, "BORDER", 2, { GOLD[1], GOLD[2], GOLD[3], 1 }, i)
            for _, e in ipairs(parts) do x.rings[#x.rings + 1] = e end
        end
        -- glow_sq is a hollow square: the hole is the middle half of the
        -- art, with a hard edge. It was sized from the tab's width, so on
        -- tabs whose box is smaller or not square the hole showed around the
        -- box as a dark frame (user 16:49, every tabbed window). Now the
        -- hole matches the box, 2 px inside it, so the edge hides under it.
        x.glow = Tex(tab, "BACKGROUND", -3, MEDIA .. "glow_sq", GOLD)
        x.glow:SetPoint("CENTER", p.fill, "CENTER")
        local w = (tab.GetWidth and tab:GetWidth()) or 55
        x.glow:SetSize(w * 2, w * 2)
        local function Fit()
            local fw = p.fill.GetWidth and p.fill:GetWidth()
            local fh = p.fill.GetHeight and p.fill:GetHeight()
            if type(fw) == "number" and type(fh) == "number" and fw > 8 and fh > 8 then
                x.glow:SetSize((fw - 4) * 2, (fh - 4) * 2)
                return true
            end
        end
        x.fit = Fit
        if tab.HookScript then tab:HookScript("OnSizeChanged", Fit) end
        x.w = w
        -- Blizzard reuses side tabs and changes their icon later (the
        -- profession tabs: when you learn one, or when the list fills in
        -- after the window opens), so the glyph follows the icon (user,
        -- Nov 27: First Aid's tab showed the chef hat, Fishing and Cooking
        -- kept Blizzard's icons).
        local ic = T(tab, "Icon")
        if ic and hooksecurefunc then
            local function Again() if extra[tab] then P.SideTabExtra(tab) end end
            for _, m in ipairs({ "SetTexture", "SetAtlas" }) do
                if ic[m] then pcall(hooksecurefunc, ic, m, Again) end
            end
        end
    end
    local g = P3.TabGlyph(tab)
    local ic = T(tab, "Icon")
    if g ~= x.g then
        x.g = g
        if g then
            if not x.glyph then
                x.glyph = Tex(tab, "ARTWORK", 7, MEDIA .. g, GOLD)
                x.glyph:SetSize(x.w * 0.55, x.w * 0.55); x.glyph:SetPoint("CENTER", p.fill, "CENTER")
            else
                x.glyph:SetTexture(MEDIA .. g)
            end
        end
    end
    if x.glyph then x.glyph:SetShown(g ~= nil) end
    if ic then ic:SetAlpha(g and 0 or 1) end   -- an icon we don't know: Blizzard's shows
    local sel = Shown(T(tab, "SelectedTexture"))
    for _, e in ipairs(x.rings) do e:SetShown(sel) end
    if sel and x.fit then x.fit() end
    x.glow:SetShown(sel)
    if p.notch then p.notch:Hide() end   -- the thick gold frame replaces it (user, Nov 25 11:36)
end

-- ------------------------------------------
-- Window crests
-- ------------------------------------------
local CREST = { WorldMapFrame = "gl_map", SocialUIFrame = "gl_friends", FriendsFrame = "gl_friends",
    LegacySystemFrame = "gl_track", LFGListingFrame = "gl_eyeball", LFGBrowseFrame = "gl_search",
    LFGWhoListFrame = "gl_people", PlayerSpellsFrame = "gl_book",
    -- Guild & Communities: the banner (user 17:01, mock/guild_crest.py A)
    CommunitiesFrame = "gl_banner", GuildFrame = "gl_banner",
    -- Bank: vault door; Auction House: scales (user Nov 27 15:12, A and B
    -- of mock/bank_ah_crest.py)
    -- Auction House: coin sack since Nov 28 (user 11:19, D of mock/bank_tab.py)
    BankFrame = "gl_vault", AuctionHouseFrame = "gl_coinsack", AuctionFrame = "gl_coinsack",
    -- Books, letters and plaques: an open book (user Nov 28 21:58, C of mock/itemtext_crest.py)
    ItemTextFrame = "gl_openbook",
    -- Macros: a slash, for slash commands (user Dec 7 05:10, A of mock/macro_crest.py)
    MacroFrame = "gl_slash" }
local crestParts = weak()
local COLL_PAGES = { { "MountJournal", "cl_mount" }, { "PetJournal", "cl_pet" }, { "ToyBox", "cl_toy" },
    { "HeirloomsJournal", "cl_heirloom" }, { "WardrobeCollectionFrame", "cl_appearance" } }
local function CrestKind(win, name, portrait)
    -- Professions: the portrait shows the open profession's icon
    if name == "ProfessionsFrame" then
        local id = portrait and FileID(portrait)
        local k = id and TAB_BY_ICON[id]
        return (k and k:find("^pr_")) and k or "pr_overview"
    end
    if name == "CollectionsJournal" then
        for _, pg in ipairs(COLL_PAGES) do
            local f = _G[pg[1]]
            if f and f.IsShown and f:IsShown() then return pg[2] end
        end
        return "cl_mount"
    end
    if name == "PlayerSpellsFrame" then
        local tf = T(win, "TalentsFrame")
        if tf and tf.IsShown and tf:IsShown() then return "gl_talents" end
    end
    return CREST[name]
end
-- Character window: your own face, live (user, Nov 25 12:59, mock/char_crest.py A)
local face
-- The strip behind "Level 34 Hunter" (Blizzard's tiled gray rock, PaperDollFrame
-- .TopBackgroundStripHost, and its bottom edge) goes: the window's dark body
-- runs up to the title strip (user Dec 22 08:04, B of mock/charwin_strip.py).
local function NoRockStrip()
    local pd = _G.PaperDollFrame
    local host = pd and T(pd, "TopBackgroundStripHost")
    if host then H.Fade(T(host, "TopBackgroundStrip")); H.Fade(T(host, "TopBackgroundStripBottomEdge")) end
end
P3.NoRockStrip = NoRockStrip
local function FaceCrest(win)
    pcall(NoRockStrip)
    local chrome = (not T(win, "NineSlice") and T(win, "BorderFrame")) or win
    local pc = T(chrome, "PortraitContainer")
    local portrait = (pc and (T(pc, "portrait") or T(pc, "Portrait"))) or _G.CharacterFramePortrait
    if not portrait then return end
    if not face then
        local owner = pc or chrome
        face = {}
        face.disc = Tex(owner, "OVERLAY", 5, MEDIA .. "disc_plain", NAVY)
        face.disc:SetSize(60, 60); face.disc:SetPoint("CENTER", portrait, "CENTER")
        face.tex = owner:CreateTexture(nil, "OVERLAY", nil, 6)
        face.tex:SetSize(56, 56); face.tex:SetPoint("CENTER", portrait, "CENTER")
        if owner.CreateMaskTexture then
            local m = owner:CreateMaskTexture()
            m:SetTexture("Interface\\CharacterFrame\\TempPortraitAlphaMask", "CLAMPTOBLACKADDITIVE", "CLAMPTOBLACKADDITIVE")
            m:SetAllPoints(face.tex); face.tex:AddMaskTexture(m)
        end
        local ev = CreateFrame("Frame")
        for _, e in ipairs({ "UNIT_PORTRAIT_UPDATE", "PLAYER_ENTERING_WORLD", "UNIT_MODEL_CHANGED" }) do pcall(ev.RegisterEvent, ev, e) end
        ev:SetScript("OnEvent", function(_, _, unit)
            if (unit == nil or unit == "player") and SetPortraitTexture then pcall(SetPortraitTexture, face.tex, "player") end
        end)
        if win.HookScript then win:HookScript("OnShow", function() if SetPortraitTexture then pcall(SetPortraitTexture, face.tex, "player") end end) end
    end
    portrait:SetAlpha(0)
    if SetPortraitTexture then pcall(SetPortraitTexture, face.tex, "player") end
end
P3.FaceCrest = FaceCrest

-- The full-screen map has no corner for the round icon: it covered "World" in
-- the bar below and ran off the screen's top (user Dec 23 04:43). It steps
-- aside there, and comes back with the small map.
function P3.MapCrest(win, pc)
    if Forbidden(pc) then return end
    local function Fit()
        local ok, big = pcall(function() return win:IsMaximized() end)
        if ok and type(big) == "boolean" then pc:SetAlpha(big and 0 or 1) end
    end
    Fit()
    if win.HookScript and Once(win, "mapcrest") then
        win:HookScript("OnShow", Fit)
        win:HookScript("OnSizeChanged", function() Fit(); if C_Timer then C_Timer.After(0, Fit) end end)
    end
end

function P3.Crest(win)
    local name = win.GetName and win:GetName()
    if not name then return end
    if name == "CharacterFrame" then return FaceCrest(win) end
    local chrome = (not T(win, "NineSlice") and T(win, "BorderFrame")) or win
    local pc = T(chrome, "PortraitContainer")
    local portrait = (pc and (T(pc, "portrait") or T(pc, "Portrait"))) or (name and _G[name .. "Portrait"])
    local kind = CrestKind(win, name, portrait)
    if not kind or not portrait then return end
    local c = crestParts[win]
    if not c then
        local owner = pc or chrome
        c = {}
        c.disc = Tex(owner, "OVERLAY", 5, MEDIA .. "disc_plain", NAVY)
        c.disc:SetSize(60, 60); c.disc:SetPoint("CENTER", portrait, "CENTER")
        c.glyph = Tex(owner, "OVERLAY", 6, MEDIA .. kind, GOLD)
        c.glyph:SetSize(36, 36); c.glyph:SetPoint("CENTER", portrait, "CENTER")
        crestParts[win] = c
        if name == "ProfessionsFrame" and hooksecurefunc and portrait.SetTexture then
            pcall(hooksecurefunc, portrait, "SetTexture", function() pcall(P3.Crest, win) end)
        end
        if name == "CollectionsJournal" then
            for _, pg in ipairs(COLL_PAGES) do
                local f = _G[pg[1]]
                if f and f.HookScript then f:HookScript("OnShow", function() pcall(P3.Crest, win) end) end
            end
        end
        if name == "PlayerSpellsFrame" then
            for _, k in ipairs({ "TalentsFrame", "SpellBookFrame", "SpecFrame" }) do
                local sub = T(win, k)
                if sub and sub.HookScript then sub:HookScript("OnShow", function() pcall(P3.Crest, win) end) end
            end
        end
    end
    portrait:SetAlpha(0)
    c.glyph:SetTexture(MEDIA .. kind)
    if name == "WorldMapFrame" and pc then P3.MapCrest(win, pc) end
    -- Guild & Communities: our banner always (user 17:03, "our icon
    -- forever"): Blizzard's guild tabard over the portrait is faded too
    if kind == "gl_banner" then
        local ov = T(win, "PortraitOverlay") or T(chrome, "PortraitOverlay")
        if ov and ov.SetAlpha and not Forbidden(ov) then
            ov:SetAlpha(0)
            if hooksecurefunc and not c.ovHooked then
                c.ovHooked = true
                pcall(hooksecurefunc, ov, "SetAlpha", function(self, a) if a ~= 0 then self:SetAlpha(0) end end)
            end
        end
    end
end

-- ------------------------------------------
-- Art rules (called first by the second pass's Rule)
-- ------------------------------------------
local VENDOR = { ["SpellIcon-256x256-RepairAll"] = "btn_repairall", ["SpellIcon-256x256-Repair"] = "btn_repair",
                 ["SpellIcon-256x256-SellJunk"] = "btn_junk" }
-- Our art goes on a texture of our own laid over Blizzard's, which turns
-- invisible but keeps its atlas: Blizzard reads some atlases back (the
-- scroll thumb asks for its size on every resize; replacing it raised
-- "Usage: C_Texture.GetAtlasInfo(atlas)", user, Nov 25 10:55).
local over = weak()
local function Ours(t, file, col, w, h, path)
    -- (returns our texture)
    local o = over[t]
    local par = t.GetParent and t:GetParent()
    if not par or not par.CreateTexture then return end
    if not o then
        local layer, sub = "ARTWORK", 0
        if t.GetDrawLayer then
            local ok, l, sl = pcall(t.GetDrawLayer, t)
            if ok and l then layer, sub = l, math.min((sl or 0) + 1, 7) end
        end
        o = Tex(par, layer, sub, path or (MEDIA .. file), col)
        over[t] = o
        local function Sync()
            o:SetShown(Shown(t))
            if o.mirrorDesat then
                local okd, d = pcall(function() return t.IsDesaturated and t:IsDesaturated() end)
                if o.SetDesaturated then o:SetDesaturated(okd and d or false) end
            end
        end
        HookShow(t, Sync)
        if hooksecurefunc and t.SetDesaturated then pcall(hooksecurefunc, t, "SetDesaturated", Sync) end
        Sync()
    end
    o:SetTexture(path or (MEDIA .. file))
    o:SetVertexColor(col[1], col[2], col[3], col[4] or 1)
    o:ClearAllPoints()
    if w then o:SetSize(w, h or w); o:SetPoint("CENTER", t, "CENTER")
    else
        o:SetPoint("TOPLEFT", t, "TOPLEFT"); o:SetPoint("BOTTOMRIGHT", t, "BOTTOMRIGHT")
        -- a flat fill never reaches into the window's title strip: Blizzard's
        -- page art often starts higher, and since pages went solid black
        -- (Nov 25 14:25) the Spellbook's covered the strip's lower half and
        -- its gold line (user, 15:25)
        if not file then P3.BelowTitle(o, t) end
    end
    t:SetAlpha(0)
    return o
end
local TITLE_LINE = 23          -- title strip (22) + its gold line
function P3.BelowTitle(o, t)
    local win, f = nil, t.GetParent and t:GetParent()
    for _ = 1, 12 do
        if not f then break end
        if W.chev and W.chev[f] then win = f; break end
        f = f.GetParent and f:GetParent()
    end
    if not win then return end
    local ok1, top = pcall(t.GetTop, t)
    local ok2, wtop = pcall(win.GetTop, win)
    local ok3, scale = pcall(t.GetEffectiveScale, t)
    local ok4, wscale = pcall(win.GetEffectiveScale, win)
    if not (ok1 and ok2 and type(top) == "number" and type(wtop) == "number") then
        -- not laid out yet (windows are styled before they first open, e.g.
        -- Character, user 16:25): measure again each time the window shows
        if win.HookScript and not (o.belowTitleHooked) then
            o.belowTitleHooked = true
            win:HookScript("OnShow", function() if C_Timer then C_Timer.After(0, function() P3.BelowTitle(o, t) end) end end)
        end
        return
    end
    local k = (ok3 and ok4 and type(scale) == "number" and type(wscale) == "number" and wscale > 0) and scale / wscale or 1
    if top * k <= wtop - TITLE_LINE then return end      -- starts below the strip already
    o:ClearAllPoints()
    o:SetPoint("LEFT", t, "LEFT"); o:SetPoint("RIGHT", t, "RIGHT"); o:SetPoint("BOTTOM", t, "BOTTOM")
    o:SetPoint("TOP", win, "TOP", 0, -TITLE_LINE)
end

-- The Aether page in place of the parchment: a soft-edged pane (Dec 15);
-- without AetherHub's pane, a flat page with a thin blue edge.
local pageEdge = weak()
local function Page(t)
    local o = Ours(t, nil, { PAGE[1], PAGE[2], PAGE[3], 1 }, nil, nil, WHITE)   -- flat page (bg_tiers A)
    -- fill the whole inset, scroll bar included: Blizzard's parchment is
    -- smaller and left dark bands around it (user, Nov 25 12:44)
    local par = t.GetParent and t:GetParent()
    local nm = par and par.GetName and par:GetName()
    local inset = par and (T(par, "Inset") or (nm and _G[nm .. "Inset"]))
    local area = t
    if o and inset and inset.GetObjectType then
        area = inset
        o:ClearAllPoints()
        o:SetPoint("TOPLEFT", inset, "TOPLEFT", 3, -3); o:SetPoint("BOTTOMRIGHT", inset, "BOTTOMRIGHT", -3, 3)
    end
    -- Quest and gossip pages read on a soft-edged pane, the window's mist
    -- around it (user Dec 15 11:34 screenshot: the gossip page was still a
    -- hard-edged box): our flat page hides, the pane takes its place.
    if not pageEdge[t] and par and AetherHub_SoftPane then
        local d = (area == t) and 0 or 3
        if o then o:SetAlpha(0) end
        pageEdge[t] = AetherHub_SoftPane(par, d, -d, -d, d, { PAGE[1], PAGE[2], PAGE[3], 1 }, area)
        return
    end
    if not pageEdge[t] and par then
        local f = CreateFrame("Frame", nil, par)
        local d = (area == t) and 0 or 3
        f:SetPoint("TOPLEFT", area, "TOPLEFT", d, -d); f:SetPoint("BOTTOMRIGHT", area, "BOTTOMRIGHT", -d, d)
        pageEdge[t] = Edge(f, "BORDER", 3, { 0.24, 0.43, 0.69, 0.9 }, 0)
    end
end

local cardFill, cardSel = weak(), weak()
local function FriendCardSel(card)
    local f = cardFill[card]; if not f then return end
    local sel = cardSel[card] or false
    local c = sel and { PAGE[1], PAGE[2], PAGE[3], 1 } or f.c
    f.o:SetVertexColor(c[1], c[2], c[3], c[4])
    local x = card.aetherSel
    if x then x.notch:SetShown(sel); for _, e in ipairs(x.edge) do e:SetShown(sel) end end
end
local friendSel = weak()
local function FriendSelected(t)
    local card = t.GetParent and t:GetParent()
    if not card or friendSel[t] then return end
    local notch = Tex(card, "OVERLAY", 4, WHITE, GOLD)
    notch:SetPoint("TOPLEFT", t, "TOPLEFT", 0, -4); notch:SetPoint("BOTTOMLEFT", t, "BOTTOMLEFT", 0, 4); notch:SetWidth(4)
    local f = CreateFrame("Frame", nil, card)
    f:SetPoint("TOPLEFT", t, "TOPLEFT"); f:SetPoint("BOTTOMRIGHT", t, "BOTTOMRIGHT")
    local e = Edge(f, "OVERLAY", 3, { BLUE[1], BLUE[2], BLUE[3], 1 }, 0)
    friendSel[t] = { notch, e }
    card.aetherSel = { notch = notch, edge = e }
    -- Blizzard marks the picked friend by locking the card's highlight
    if hooksecurefunc and card.LockHighlight then
        pcall(hooksecurefunc, card, "LockHighlight", function() cardSel[card] = true; FriendCardSel(card) end)
        pcall(hooksecurefunc, card, "UnlockHighlight", function() cardSel[card] = false; FriendCardSel(card) end)
    end
    notch:SetShown(false); for _, x in ipairs(e) do x:SetShown(false) end
    FriendCardSel(card)
    -- under the mouse: a thin blue edge (Blizzard's own highlight layer)
    if card.CreateTexture and Once(card, "frhover") then
        Edge(card, "HIGHLIGHT", 1, { BLUE[1], BLUE[2], BLUE[3], 0.9 }, 1)
    end
end


-- ------------------------------------------
-- Map quest log: tracker-style quest icons, navy track boxes, Aether
-- blue background (decided Nov 25 10:55 / 11:10, mock/maplog_icons.py,
-- mock/maplog_bg2.py)
-- ------------------------------------------
local poi = weak()
local function PoiLook(b)
    local o = poi[b]
    if o then return o end
    o = {}
    o.disc = Tex(b, "ARTWORK", 6, MEDIA .. "trk_disc", { NAVY[1], NAVY[2], NAVY[3], 1 })
    o.ring = Tex(b, "ARTWORK", 7, MEDIA .. "trk_ring", GOLD)
    o.dots = Tex(b, "OVERLAY", 6, MEDIA .. "trk_dots", GOLD)
    o.mark = b:CreateFontString(nil, "OVERLAY")
    if not (H.FontFile and pcall(o.mark.SetFont, o.mark, H.FontFile("Bold"), 11, "")) then o.mark:SetFontObject("GameFontNormal") end
    o.mark:SetPoint("CENTER", b, "CENTER", 0.5, 0); o.mark:SetText("?")
    o.mark:SetTextColor(GOLD[1], GOLD[2], GOLD[3])
    for _, k in ipairs({ "disc", "ring", "dots" }) do
        o[k]:ClearAllPoints(); o[k]:SetSize(18, 18); o[k]:SetPoint("CENTER", b, "CENTER")
    end
    o.mark:Hide()
    poi[b] = o
    return o
end
-- the picked (super-tracked) quest: colors inverted, gold disc with a navy
-- ring and navy mark (user Dec 1: clicking a marker showed no selection,
-- because Blizzard's "-SuperTracked" art is one of the pieces we hide)
local function PoiSelect(o, sel)
    local fg = sel and NAVY or GOLD
    if sel then o.disc:SetVertexColor(GOLD[1], GOLD[2], GOLD[3], 1)
    else o.disc:SetVertexColor(NAVY[1], NAVY[2], NAVY[3], 1) end
    o.ring:SetVertexColor(fg[1], fg[2], fg[3], 1)
    o.dots:SetVertexColor(fg[1], fg[2], fg[3], 1)
    o.mark:SetTextColor(fg[1], fg[2], fg[3])
    o.sel = sel
end
P3.PoiSelect = PoiSelect
P3.PoiLook = PoiLook
local function PoiButton(t)     -- the icon sits in .Display inside the button
    local d = t.GetParent and t:GetParent()
    local b = d and d.GetParent and d:GetParent()
    return b and b.CreateTexture and b or nil
end
function P3.MapLogRule(t, a)
    -- plain and recurring (daily) quests alike
    if a:find("^UI%-QuestPoi%a*%-QuestNumber") then
        t:SetAlpha(0)
        local b = t.GetParent and t:GetParent()
        if b and b.CreateTexture then
            local o = PoiLook(b)
            local sel = a:find("SuperTracked", 1, true) and true or false
            if o.sel ~= sel then PoiSelect(o, sel) end
        end
        return true
    end
    if a:find("^UI%-QuestPoi%a*%-%a+Glow$") then
        Tint(t, BLUE, 0.5); return true
    end
    if a == "Quest-In-Progress-Icon-yellow" or a == "UI-QuestIcon-TurnIn-Normal" or a == "UI-QuestPoiRecurring-QuestBangTurnIn" then
        t:SetAlpha(0)
        local b = PoiButton(t)
        if b then
            local o = PoiLook(b)
            local turnIn = (a ~= "Quest-In-Progress-Icon-yellow")
            o.dots:SetShown(not turnIn); o.mark:SetShown(turnIn)
        end
        return true
    end
    if a == "QuestLog-icon-ticksquare" then
        t:SetAlpha(0)
        local cb = t.GetParent and t:GetParent()
        if cb and cb.CreateTexture and Once(cb, "tickbox") then
            local f = Tex(cb, "BACKGROUND", 7, WHITE, { NAVY[1], NAVY[2], NAVY[3], 1 })
            f:SetSize(12, 12); f:SetPoint("CENTER", cb, "CENTER")
            local e = CreateFrame("Frame", nil, cb)
            e:SetSize(12, 12); e:SetPoint("CENTER", cb, "CENTER")
            Edge(e, "BORDER", 1, { BLUE[1], BLUE[2], BLUE[3], 1 }, 0)
        end
        return true
    end
    -- quest details page (B, user Nov 25 11:58, mock/maplog_details.py):
    -- flat Aether blue like the list, navy strips and rewards box
    if a == "QuestDetailsBackgrounds" then
        Ours(t, nil, { PAGE[1], PAGE[2], PAGE[3], 1 }, nil, nil, WHITE)
        local par = t.GetParent and t:GetParent()
        if par and Once(t, "detailsedge") then
            local f = CreateFrame("Frame", nil, par)
            f:SetPoint("TOPLEFT", t, "TOPLEFT"); f:SetPoint("BOTTOMRIGHT", t, "BOTTOMRIGHT")
            Edge(f, "BORDER", 3, { 0.24, 0.43, 0.69, 0.9 }, 0)
        end
        return true
    end
    if a == "QuestLog-reward-top-frame" or a == "QuestLog-reward-bottom" or a == "QuestLog-reward-header-top"
       or a == "QuestLog-reward-tile-vertical" then
        Ours(t, nil, { NAVY[1], NAVY[2], NAVY[3], 1 }, nil, nil, WHITE)
        return true
    end
    if a == "QuestLog-main-background" then
        Ours(t, nil, { PAGE[1], PAGE[2], PAGE[3], 1 }, nil, nil, WHITE)
        return true
    end
    return false
end

-- ------------------------------------------
-- Professions and Legacy Tree on the three layers (user Nov 25 12:11-12:21,
-- mock/profs_flat.py; dumps ProfessionsFrame_*, LegacySystemFrame_Tree)
-- ------------------------------------------
local boxEdge = weak()
local function BoxEdge(t, col)
    local par = t.GetParent and t:GetParent()
    if not par or boxEdge[t] then return end
    local f = CreateFrame("Frame", nil, par)
    f:SetPoint("TOPLEFT", t, "TOPLEFT"); f:SetPoint("BOTTOMRIGHT", t, "BOTTOMRIGHT")
    boxEdge[t] = Edge(f, "BORDER", 3, col or { 0.24, 0.43, 0.69, 0.9 }, 0)
    -- Legacy reward cards: the level badge sits on the card's top edge, and
    -- our edge (on a frame above the card) ran straight through it (user
    -- Nov 27, Progress Track). The top edge stops short of the badge on
    -- both sides; the badge is centered on the card.
    if T(par, "LevelSquare") then
        local G = 24
        local top = boxEdge[t][1]
        top:ClearAllPoints()
        top:SetPoint("TOPLEFT", f, "TOPLEFT", 0, 0); top:SetPoint("TOPRIGHT", f, "TOP", -G, 0)
        local top2 = Tex(f, "BORDER", 3, WHITE, col or { 0.24, 0.43, 0.69, 0.9 })
        top2:SetHeight(1)
        top2:SetPoint("TOPLEFT", f, "TOP", G, 0); top2:SetPoint("TOPRIGHT", f, "TOPRIGHT", 0, 0)
        boxEdge[t][#boxEdge[t] + 1] = top2
    end
    -- the edge shows only while its texture does (Legacy cards keep hidden
    -- tiled pieces: their edges drew extra lines across the card, Nov 25)
    local function Sync() f:SetShown(Shown(t)) end
    if hooksecurefunc then
        for _, m in ipairs({ "Show", "Hide", "SetShown" }) do
            if t[m] then pcall(hooksecurefunc, t, m, Sync) end
        end
    end
    Sync()
end
local NAVYC = { NAVY[1], NAVY[2], NAVY[3], 1 }
local TRACK = { 0.055, 0.1, 0.18, 1 }
-- whole-page backgrounds: page blue instead of near-black (user, 14:00)
local PAGEBG = { ["Profession-Background-Overview"] = true, ["Profession-Background-Template2"] = true,
    ["Legacy-Tree-Frame-background"] = true, ["Legacy-Challenge-BG"] = true, ["Legacy-Rewards-Tracker-background"] = true,
    ["groupfinder-background"] = true, ["UI-Character-Info-Stat-BG"] = true }
local FADE3 = { ["spec-background"] = true,
    ["Legacy-Challenge-Cards-Ribbon-Blue"] = true, ["Legacy-Challenge-Cards-Ribbon-Blue-Disable"] = true }
function P3.MoreRule(t, a)
    if FADE3[a] or a:find("^Skillbar_Flare_") then t:SetAlpha(0); return true end
    if PAGEBG[a] then Ours(t, nil, { PAGE[1], PAGE[2], PAGE[3], 1 }, nil, nil, WHITE); return true end
    -- Legacy Tree rank box (dump 14:42): Blizzard's box drew as an empty dark
    -- square over the node's corner; ours is a small blue-edged pill behind
    -- the rank text, like the talent ranks
    if a == "Talents-Square-Box-c60" then
        local b = t.GetParent and t:GetParent()
        local sb = b and T(b, "StateBorder")
        local sa = sb and Atlas(sb)
        if sa and sa:find("^Legacy%-Tree%-Frame%-icon%-frame") then
            t:SetAlpha(0)
            local fs = T(b, "SpendText")
            if fs and PH.PillOn and Once(b, "legacyrank") then pcall(PH.PillOn, b, fs, BLUE, "ARTWORK") end
            return true
        end
    end
    -- the class picture behind the stats list: gone, the stats read on plain page blue
    local cls = a:match("^UI%-Character%-Info%-(%a+)%-BG$")
    if cls and cls ~= "General" and cls ~= "Stat" then t:SetAlpha(0); return true end
    -- Legacy reward cards and the Group Finder roles strip: navy boxes
    if a:find("^Legacy%-Rewards%-Tracker%-Cards") then
        Ours(t, nil, a:find("Disable") and { 0.047, 0.055, 0.075, 1 } or NAVYC, nil, nil, WHITE); BoxEdge(t); return true
    end
    if a == "groupfinder-roles-background" then Ours(t, nil, NAVYC, nil, nil, WHITE); return true end
    -- Spellbook pages: page blue, brighter than the frame (user, Nov 25 12:57)
    if a == "spellbook-Page-Left-C60" or a == "spellbook-Page-Right-C60" then
        Ours(t, nil, { PAGE[1], PAGE[2], PAGE[3], 1 }, nil, nil, WHITE); return true
    end
    -- boxes: navy with a blue edge
    -- Professions overview cards: black like the pages, blue edges kept
    -- (user, Nov 25 15:27, option A of mock/prof_black.py)
    if a:find("^Profession%-overview%-[Cc]ard") then
        Ours(t, nil, { PAGE[1], PAGE[2], PAGE[3], 1 }, nil, nil, WHITE); BoxEdge(t); return true
    end
    if a == "Legacy-Tree-Frame-Card" then
        Ours(t, nil, NAVYC, nil, nil, WHITE); BoxEdge(t); return true
    end
    if a == "Professions-background-summarylist" or a == "Legacy-Tree-Frame-Points-Bar" then
        Ours(t, nil, NAVYC, nil, nil, WHITE); return true
    end
    -- the recipe you read: page blue
    if a:find("^Profession%-background%-card%-") then
        Ours(t, nil, { PAGE[1], PAGE[2], PAGE[3], 1 }, nil, nil, WHITE); BoxEdge(t); return true
    end
    -- skill bars: dark track, gold fill, blue frame
    if a == "Profession-ProgressBar-BG" or a == "Professions-skillbar-bg" then
        Ours(t, nil, TRACK, nil, nil, WHITE); return true
    end
    if a:find("^Skillbar_Fill_Flipbook_") then Tint(t, GOLD); return true end
    if a == "Profession-ProgressBar-frame" or a == "Professions-skillbar-frame" or a == "Professions-Slot-Frame"
       or a == "auctionhouse-itemicon-border-white" or a == "Legacy-Tree-Frame-divider-Vertical" then
        Tint(t, BLUE, 0.9); return true
    end
    if a == "Professions-Slot-bg" or a == "Legacy-Tree-Frame-level-circle" then Tint(t, NAVY, 1); return true end
    -- recipe list: picked row blue, hover softer
    if a == "Professions_Recipe_Active" then Tint(t, BLUE, 0.45); return true end
    if a == "Professions_Recipe_Hover" then Tint(t, BLUE, 0.2); return true end
    -- Legacy Tree: gold rings round the tree pictures, blue glow on the open one
    if a == "Legacy-Tree-Frame-Card-Ring" or a == "Legacy-Tree-Frame-Ring-big" or a == "charactercreate-ring-select" then
        Tint(t, GOLD); return true
    end
    if a == "Legacy-Tree-Frame-Card-Glow" then Tint(t, BLUE, 0.5); return true end
    -- Legacy Challenges: navy cards (not yet earned: frame-dark), picked
    -- card blue; category rows navy, the open one blue
    if a == "Legacy-Challenge-Cards-selected" then Tint(t, BLUE, 0.3); return true end
    if a == "Legacy-Challenge-Cards-Date-BG" then Tint(t, NAVY, 1); return true end
    if a:find("^Legacy%-Challenge%-Cards") then
        local off = a:lower():find("disable")
        Ours(t, nil, off and { 0.047, 0.055, 0.075, 1 } or NAVYC, nil, nil, WHITE)
        if not a:find("tiled") then BoxEdge(t) end          -- one edge per card
        return true
    end
    if a == "Legacy-Challenge-Left-Sub-Tab" then Tint(t, { 0.2, 0.36, 0.62 }, 1); return true end
    if a == "Legacy-Challenge-Left-Sub-Tab-selected" then Tint(t, BLUE, 0.45); return true end
    if a == "Legacy-Tree-Frame-icon-frame" then Tint(t, BLUE, 0.9); return true end
    if a == "worldquest-tracker-checkmark" then Tint(t, GOLD); return true end
    if a == "Legacy-Tree-Frame-icon-frame-disable" then Tint(t, { 0.43, 0.59, 0.82 }, 1); return true end
    return false
end

-- ------------------------------------------
-- Collections (dumps CollectionsJournal_Mounts/Pets/Toys/Appearances,
-- user Nov 25 12:27): model backdrops and item pages page blue, list rows
-- navy, Blizzard's shadows and corner flourishes gone
-- ------------------------------------------
local SHADOW_IDS = { ["423809"] = true, ["423810"] = true, ["423811"] = true, ["423812"] = true, ["423813"] = true }
function P.ExtraID(t, id)
    if id == "651761" or id == "651762" then            -- mount / pet model backdrop
        Ours(t, nil, { PAGE[1], PAGE[2], PAGE[3], 1 }, nil, nil, WHITE); BoxEdge(t); return true
    end
    if SHADOW_IDS[id] then                              -- only inside the model's shadow frame
        local par = t.GetParent and t:GetParent()
        local gp = par and par.GetParent and par:GetParent()
        if gp and T(gp, "ShadowOverlay") == par then t:SetAlpha(0); return true end
        return false
    end
    if id == "130975" then                              -- the "Total Mounts" count pill
        local par = t.GetParent and t:GetParent()
        if par and (T(par, "Count") or T(par, "Label")) then Tint(t, { 0.24, 0.43, 0.69 }, 1); return true end
        return false
    end
    return false
end
local COLL_FADE = { ["collections-background-shadow-large"] = true, ["collections-background-shadow-small"] = true,
    ["collections-background-corner"] = true }
function P3.CollRule(t, a)
    if COLL_FADE[a] then t:SetAlpha(0); return true end
    if a == "collections-background-tile" then Ours(t, nil, { PAGE[1], PAGE[2], PAGE[3], 1 }, nil, nil, WHITE); return true end
    if a == "PetList-ButtonBackground" then
        -- one box around icon and name: Blizzard's row starts right of the
        -- icon, so the icon looked outside it (user, Nov 25 12:57)
        local o = Ours(t, nil, NAVYC, nil, nil, WHITE)
        local b = t.GetParent and t:GetParent()
        local ic = b and T(b, "icon")
        -- a mount you can't use yet: Blizzard paints its icon dark red; ours
        -- is a light gray instead, easy to see (user, Nov 25 13:43)
        if ic and ic.SetVertexColor and Once(ic, "mounticon") then
            local busy
            local function Lift(self, r, g, bb)
                if busy or type(r) ~= "number" or type(g) ~= "number" then return end
                if r > 0.6 and g < 0.45 then
                    busy = true; self:SetVertexColor(0.78, 0.8, 0.84, 1)
                    if self.SetDesaturated then self:SetDesaturated(true) end
                    busy = false
                elseif r > 0.9 and g > 0.9 and self.SetDesaturated then self:SetDesaturated(false) end
            end
            if hooksecurefunc then pcall(hooksecurefunc, ic, "SetVertexColor", Lift) end
            local okc, r, g, bb = pcall(ic.GetVertexColor, ic)
            if okc then Lift(ic, r, g, bb) end
        end
        if o and ic then
            o:ClearAllPoints()
            o:SetPoint("TOPRIGHT", t, "TOPRIGHT"); o:SetPoint("BOTTOMRIGHT", t, "BOTTOMRIGHT"); o:SetPoint("LEFT", ic, "LEFT", -4, 0)
            if not boxEdge[t] and b then
                local f = CreateFrame("Frame", nil, b)
                f:SetPoint("TOPRIGHT", t, "TOPRIGHT"); f:SetPoint("BOTTOMRIGHT", t, "BOTTOMRIGHT"); f:SetPoint("LEFT", ic, "LEFT", -4, 0)
                boxEdge[t] = Edge(f, "BORDER", 3, { 0.24, 0.43, 0.69, 0.9 }, 0)
            end
        else BoxEdge(t) end
        return true
    end
    if a == "PetList-ButtonSelect" then Tint(t, BLUE, 0.45); return true end
    if a == "PetList-ButtonHighlight" then Tint(t, BLUE, 0.2); return true end
    if a == "collections-itemborder-collected" or a == "transmog-wardrobe-border-collected" then Tint(t, BLUE, 0.9); return true end
    if a == "collections-itemborder-uncollected" then Tint(t, { 0.3, 0.33, 0.4 }, 1); return true end
    if a == "transmog-wardrobe-border-highlighted" then Tint(t, BLUE, 0.5); return true end
    if a == "transmog-wardrobe-border-selected" or a == "transmog-nav-slot-selected" then Tint(t, GOLD); return true end
    return false
end

-- The Group Finder's three windows sit inside a parent that owns the side
-- tabs, the round portrait and the red close button (user, Nov 25 14:35:
-- Blizzard's eye and red X were still showing).
local GF_PAGES = { { "LFGWhoListFrame", "gl_people" }, { "LFGBrowseFrame", "gl_search" }, { "LFGListingFrame", "gl_eyeball" } }
local gfCrest = weak()
function P.LooseParent(c)
    if not c or Forbidden(c) then return end
    local pc = T(c, "PortraitContainer")
    local portrait = pc and (T(pc, "portrait") or T(pc, "Portrait"))
    if portrait then
        local x = gfCrest[c]
        if not x then
            x = {}
            x.disc = Tex(pc, "OVERLAY", 5, MEDIA .. "disc_plain", NAVY); x.disc:SetSize(60, 60); x.disc:SetPoint("CENTER", portrait, "CENTER")
            x.glyph = Tex(pc, "OVERLAY", 6, MEDIA .. "gl_eyeball", GOLD); x.glyph:SetSize(36, 36); x.glyph:SetPoint("CENTER", portrait, "CENTER")
            gfCrest[c] = x
            for _, pg in ipairs(GF_PAGES) do
                local f = _G[pg[1]]
                if f and f.HookScript then f:HookScript("OnShow", function() pcall(P.LooseParent, c) end) end
            end
        end
        portrait:SetAlpha(0)
        for _, pg in ipairs(GF_PAGES) do
            local f = _G[pg[1]]
            if f and f.IsShown and f:IsShown() then x.glyph:SetTexture(MEDIA .. pg[2]); break end
        end
    end
    local cb = T(c, "CloseButton")
    if cb and W.H and W.H.Close and not W.done[cb] then pcall(W.H.Close, cb) end
end

function P.ExtraRule(t, a)
    if P3.CollRule(t, a) then return true end
    if P3.MapLogRule(t, a) then return true end
    if P3.MoreRule(t, a) then return true end
    -- vendor buttons
    local v = VENDOR[a]
    if v then
        local b = t.GetParent and t:GetParent()
        local nm = b and b.GetName and b:GetName()
        if nm == "MerchantGuildBankRepairButton" then v = "btn_guild" end
        local o = Ours(t, v, GOLD, 26)
        -- gray when there's nothing to repair or sell (user, Nov 25).
        -- Repair item is never disabled by Blizzard, and repair all may
        -- not be refreshed after repairing, so the repair cost decides too.
        if o and b and b.HookScript and Once(b, "vendortip") then
            -- a disabled button gets no mouse-over unless asked (user, 13:43:
            -- the gray buttons still showed nothing)
            if b.SetMotionScriptsWhileDisabled then pcall(b.SetMotionScriptsWhileDisabled, b, true) end
            -- A gray button says why it's gray, on all three buttons, in Aether
            -- gold (user, Nov 25 12:46 and 15:22: Repair an Item and Sell All
            -- Junk show Blizzard's own tooltip, so the note goes under it).
            b:HookScript("OnEnter", function(self)
                local tt = GameTooltip
                if not tt then return end
                local junk = nm == "MerchantSellAllJunkButton"
                local idle
                if junk then
                    idle = self.IsEnabled and not self:IsEnabled()
                    if C_MerchantFrame and C_MerchantFrame.GetNumJunkItems then
                        local ok, n = pcall(C_MerchantFrame.GetNumJunkItems)
                        if ok and type(n) == "number" then idle = n == 0 end
                    end
                else
                    local ok, cost = pcall(GetRepairAllCost)
                    idle = not (ok and type(cost) == "number" and cost > 0)
                end
                if not idle then return end
                local why = junk and "No junk to sell" or "Nothing needs repair"
                local has = tt.IsShown and tt:IsShown() and tt.NumLines and tt:NumLines() > 0
                if not has then
                    local title
                    if junk then title = _G.SELL_ALL_JUNK_ITEMS or "Sell All Junk Items"
                    elseif nm == "MerchantGuildBankRepairButton" then title = _G.GUILDBANK_REPAIR or "Guild Repair"
                    elseif nm == "MerchantRepairItemButton" then title = _G.REPAIR_AN_ITEM or "Repair an Item"
                    else title = _G.REPAIR_ALL_ITEMS or "Repair All Items" end
                    tt:SetOwner(self, "ANCHOR_RIGHT")
                    tt:SetText(title, GOLD[1], GOLD[2], GOLD[3])
                else
                    -- don't add it twice (Blizzard may refresh its tooltip)
                    local last = _G["GameTooltipTextLeft" .. tt:NumLines()]
                    if last and last.GetText and last:GetText() == why then return end
                end
                tt:AddLine(why, GOLD[1], GOLD[2], GOLD[3])
                local first = _G.GameTooltipTextLeft1      -- title gold too, every button
                if first and first.SetTextColor then first:SetTextColor(GOLD[1], GOLD[2], GOLD[3]) end
                tt:Show()
            end)
        end
        if o and b then
            local repair = nm and nm:find("Repair")
            Usable(b, o, function()
                if not repair or not GetRepairAllCost then return true end
                local ok, cost = pcall(GetRepairAllCost)
                return ok and type(cost) == "number" and cost > 0
            end, GOLD)
        end
        return true
    end
    -- scroll bars: beveled gold thumb, dark navy track, gold chevrons
    local part = a:match("^minimal%-scrollbar%-.*thumb%-(%a+)")
    if part then
        local f = (part == "top" and "sb_thumb_top") or (part == "bottom" and "sb_thumb_bot") or "sb_thumb_mid"
        Ours(t, f, { 1, 1, 1, 1 })
        return true
    end
    if a:find("^!?minimal%-scrollbar%-track") then
        if t.SetDesaturated then t:SetDesaturated(true) end
        t:SetVertexColor(0.1, 0.18, 0.32, 1)
        return true
    end
    local dir = a:match("^minimal%-scrollbar%-arrow%-(%a+)")
    if dir then
        local o = Ours(t, (dir == "top") and "chev3d_up" or "chev3d_down", { 1, 1, 1, 1 }, 14)
        -- gray at the end of the list (user, Nov 25)
        local b = t.GetParent and t:GetParent()
        if o and b and b.IsEnabled then Usable(b, o) end
        return true
    end
    -- quest and gossip pages
    if a == "QuestBG-Parchment" then Page(t); return true end
    -- Friends: our own navy card (Blizzard's art is near-black once tinted);
    -- the mouse-over highlight a soft blue; the picked card (Blizzard locks
    -- its highlight) brighter, with a gold notch and a blue edge
    if a == "friends-card-selected" then
        Tint(t, BLUE, 0.18)
        FriendSelected(t)
        return true
    end
    if a:find("^friends%-card%-") then
        local dim = a:find("disabled") or a:find("offline")
        local c = dim and { 0.047, 0.055, 0.075, 1 } or { NAVY[1], NAVY[2], NAVY[3], 1 }
        local o = Ours(t, nil, c, nil, nil, WHITE)
        local card = t.GetParent and t:GetParent()
        if card then cardFill[card] = { o = o, c = c } ; FriendCardSel(card) end
        return true
    end
    return false
end

-- ------------------------------------------
-- Text: gold quest headings, blue gossip choices
-- ------------------------------------------
local HEADINGS = { "QuestInfoTitleHeader", "QuestInfoDescriptionHeader", "QuestInfoObjectivesHeader",
    "QuestInfoRewardsFrameHeader", "QuestProgressTitleText", "QuestProgressRequiredItemsText",
    "QuestInfoRewardsHeader", "QuestFrameGreetingTitleText", "CurrentQuestsText", "AvailableQuestsText" }
local BODY = { "QuestInfoDescriptionText", "QuestInfoObjectivesText", "QuestInfoRewardText",
    "QuestProgressText", "GreetingText", "QuestFrameGreetingText" }
function P3.Headings()
    for _, n in ipairs(HEADINGS) do
        local fs = _G[n]
        if type(fs) == "table" and fs.SetTextColor then P.KeepColor(fs, GOLD) end
    end
    local rf = _G.QuestInfoRewardsFrame
    if rf and T(rf, "Header") then P.KeepColor(rf.Header, GOLD) end
    -- map quest details: "Rewards" label
    local qm = _G.QuestMapFrame
    local qf = qm and T(qm, "QuestsFrame")
    local d = (qf and T(qf, "DetailsFrame")) or (qm and T(qm, "DetailsFrame"))
    local c = d and T(d, "RewardsFrameContainer")
    local r = c and T(c, "RewardsFrame")
    if r and T(r, "Label") then P.KeepColor(r.Label, GOLD) end
    -- Dec 7 (user 17:19, "Pocket Litter" from an item): the quest's own
    -- text stayed black on our dark page. Kept light, like the headings
    -- are kept gold (also when Blizzard sets it again).
    for _, n in ipairs(BODY) do
        local fs = _G[n]
        if type(fs) == "table" and fs.SetTextColor then P.KeepColor(fs, TEXT) end
    end
    if rf then
        for _, k in ipairs({ "ItemChooseText", "ItemReceiveText" }) do
            if T(rf, k) then P.KeepColor(rf[k], TEXT) end
        end
    end
end
-- ...and again every time Blizzard fills a quest page (the text can be
-- inked through its font, which no fontstring hook sees)
local function Again()
    pcall(P3.Headings)
    if C_Timer and C_Timer.After then C_Timer.After(0, function() pcall(P3.Headings) end) end
end
if hooksecurefunc then
    for _, fn in ipairs({ "QuestInfo_Display", "QuestFrameDetailPanel_OnShow", "QuestFrameProgressPanel_OnShow",
                          "QuestFrameRewardPanel_OnShow", "QuestFrameGreetingPanel_OnShow" }) do
        if type(_G[fn]) == "function" then pcall(hooksecurefunc, fn, Again) end
    end
end
for _, n in ipairs({ "QuestFrameDetailPanel", "QuestFrameProgressPanel", "QuestFrameRewardPanel", "QuestFrameGreetingPanel" }) do
    local f = _G[n]
    if f and f.HookScript then pcall(f.HookScript, f, "OnShow", Again) end
end

-- the map's quest list and details page take turns; whichever was hidden
-- when the map was walked gets styled when it first shows
function P3.MapPages(root)
    if not (root and root == _G.WorldMapFrame) then return end
    local qm = _G.QuestMapFrame
    local qf = qm and T(qm, "QuestsFrame")
    for _, f in ipairs({ qf and T(qf, "DetailsFrame"), _G.QuestScrollFrame, qm and T(qm, "MapLegend"), qm and T(qm, "EventsFrame") }) do
        if f and f.HookScript and Once(f, "mappage") then
            f:HookScript("OnShow", function() pcall(W.Contents, root); pcall(P3.Headings) end)
        end
    end
end

-- Blizzard writes quest names in the gossip list as black text INSIDE the
-- string (NORMAL_QUEST_DISPLAY "|cff000000%s|r"), meant for parchment; on
-- our dark page they were unreadable (user Nov 27, Umarak "Khan Hratha").
-- The code is dropped so the gold color shows.
local gossipBusy = setmetatable({}, { __mode = "k" })
local function NoBlack(fs)
    if gossipBusy[fs] then return end
    local ok, txt = pcall(fs.GetText, fs)
    if not ok or type(txt) ~= "string" or (issecretvalue and issecretvalue(txt)) then return end
    local clean = txt:gsub("|[cC][fF][fF]000000", "")
    if clean ~= txt then gossipBusy[fs] = true; fs:SetText(clean); gossipBusy[fs] = nil end
end
P3.GossipNoBlack = NoBlack
local function GossipChoice(f, root)
    if not (root and root.GetName and root:GetName() == "GossipFrame") then return end
    if not (T(f, "Icon") and f.GetFontString) then return end
    local ok, fs = pcall(f.GetFontString, f)
    if not (ok and fs and fs.SetTextColor) then return end
    P.KeepColor(fs, GOLD)   -- gold (user, Nov 25 12:44)
    if Once(fs, "gossipcode") and hooksecurefunc then
        for _, m in ipairs({ "SetText", "SetFormattedText" }) do
            if fs[m] then pcall(hooksecurefunc, fs, m, NoBlack) end
        end
    end
    NoBlack(fs)
end

-- ------------------------------------------
-- Corner grip: drag to scale a window, right-click to reset
-- ------------------------------------------
local NO_GRIP = { QuestFrame = true, GossipFrame = true, QuestLogPopupDetailFrame = true }
local MIN_S, MAX_S = 0.7, 1.5
local function DB()
    AetherSkinsDB = AetherSkinsDB or {}
    AetherSkinsDB.scale = AetherSkinsDB.scale or {}
    return AetherSkinsDB.scale
end
function P3.ApplyScale(win)
    local name = win.GetName and win:GetName()
    local s = name and DB()[name]
    if s and not (InCombatLockdown and InCombatLockdown()) then pcall(win.SetScale, win, s) end
end
local gripped = weak()      -- windows that have a grip, for Reset Window Sizes
-- Windows whose content is a list that stretches with the window: their grip
-- changes the window's width and height and keeps the text size (user,
-- Dec 3: "window resizing resizes the interface and font size, not the
-- window size"). Every other window is a fixed panel, and its grip still
-- scales it. Sizes are saved per window in AetherSkinsDB.size; the smallest
-- is Blizzard's own size, the largest the screen.
local RESIZE = {
    PVEFrame = true, LFGBrowseFrame = true, LFGListingFrame = true,   -- Looking For Group
    QuestLogFrame = true,                                             -- quest log
    MacroFrame = true, MacroPopupFrame = true,                        -- macros and their icon picker (Dec 7)
    FriendsFrame = true,                                              -- friends list (taller only, below)
}
-- Windows whose list reaches the bottom edge but whose columns are fixed:
-- the grip makes them taller only (Dec 7 audit: Blizzard's Friends list
-- ScrollBox is anchored to the Inset's bottom; the Who columns are not).
local TALL_ONLY = { FriendsFrame = true }
-- No more scaling (user, Dec 7 06:12: "I don't like how all the windows
-- resize with text and interface getting larger instead of allowing the user
-- to view more content"): only windows on the list above (or that ask with
-- win.aetherResize) get a grip, and it always shows more, never bigger text.
-- Fixed panels have no grip. Old saved scales are dropped once (P3.RetireScales).
-- Windows that keep their own anchor (the icon picker hangs off the macro window).
local KEEP_ANCHOR = { MacroPopupFrame = true }
-- After a size change, windows whose parts sit at fixed places get laid out
-- again: the list grows into the new room and its grid gets more columns.
local LAYOUT = {}
-- A ScrollBox selector (macro slots, icons): one more column per button width
-- of extra room, from Blizzard's own column count at its own size.
local strideBase = weak()
local function Restride(sel, extraW)
    if not (sel and sel.SetCustomStride and sel.GetStride) then return end
    strideBase[sel] = strideBase[sel] or sel:GetStride()
    local bw = (sel.GetButtonWidth and sel:GetButtonWidth()) or 36
    local hs = select(5, sel:GetPadding()) or 10
    local stride = math.max(1, strideBase[sel] + math.floor(math.max(0, extraW) / (bw + hs)))
    if stride == sel:GetStride() then return end
    sel:SetCustomStride(stride)
    local sb = T(sel, "ScrollBox")
    local view = sb and sb.GetView and sb:GetView()
    if view and view.SetStride then view:SetStride(stride) end
    if sel.initialized and sel.UpdateSelections then pcall(sel.UpdateSelections, sel) end
end
P3.Restride = Restride
local function Place(region, point, rel, relPoint, x, y)
    if not (region and region.ClearAllPoints) then return end
    region:ClearAllPoints(); region:SetPoint(point, rel, relPoint, x, y)
end
-- Macro window (Blizzard 338x424): the macro slots take the new room, so the
-- selected macro, its text and the buttons move down with the bottom edge;
-- the text box gets the new width.
LAYOUT.MacroFrame = function(win, dw, dh)
    local sel = T(win, "MacroSelector")
    if sel and sel.SetSize then sel:SetSize(319 + dw, 146 + dh) end
    Place(_G.MacroHorizontalBarLeft, "TOPLEFT", win, "TOPLEFT", 2, -210 - dh)
    if _G.MacroHorizontalBarLeft and _G.MacroHorizontalBarLeft.SetWidth then _G.MacroHorizontalBarLeft:SetWidth(256 + dw) end
    Place(_G.MacroFrameSelectedMacroBackground, "TOPLEFT", win, "TOPLEFT", 5, -218 - dh)
    -- the box behind the macro text is pinned to the window's top: it moves
    -- with the text (user Dec 7 06:56 video: it stayed behind the macro slots,
    -- so the text box seemed to disappear)
    local tb = _G.MacroFrameTextBackground
    Place(tb, "TOPLEFT", win, "TOPLEFT", 6, -289 - dh)
    if tb and tb.SetWidth then tb:SetWidth(322 + dw) end
    for _, n in ipairs({ "MacroFrameScrollFrame", "MacroFrameText", "MacroFrameTextButton" }) do
        local f = _G[n]
        if f and f.SetWidth then f:SetWidth(286 + dw) end
    end
    Restride(sel, dw)
end
-- Icon picker (Blizzard 525x495): the icon grid takes all the new room.
LAYOUT.MacroPopupFrame = function(win, dw, dh)
    local sel = T(win, "IconSelector")
    if sel and sel.SetSize then sel:SetSize(494 + dw, 361 + dh) end
    local bb = T(win, "BorderBox")
    local drag = bb and T(bb, "IconDragArea")
    if drag and drag.SetSize then drag:SetSize(499 + dw, 391 + dh) end
    Restride(sel, dw)
end
local function SizeDB()
    AetherSkinsDB = AetherSkinsDB or {}
    AetherSkinsDB.size = AetherSkinsDB.size or {}
    return AetherSkinsDB.size
end
local baseSize = weak()     -- Blizzard's own size, the smallest we allow
local function Base(win)
    if not baseSize[win] then
        local w, h = win:GetWidth(), win:GetHeight()
        if not (w and h and w > 0 and h > 0) then return end
        baseSize[win] = { w, h }
    end
    return baseSize[win]
end
local function SetBox(win, w, h)
    if InCombatLockdown and InCombatLockdown() then return end
    if win.SetResizable then pcall(win.SetResizable, win, true) end
    pcall(win.SetSize, win, w, h)
    local name = win.GetName and win:GetName()
    local lay = name and LAYOUT[name]
    local b = baseSize[win]
    if lay and b then pcall(lay, win, w - b[1], h - b[2]) end
end
P3.SetBox = SetBox
-- Scales saved before Dec 7 go once, so every window is back at its normal size.
function P3.RetireScales()
    AetherSkinsDB = AetherSkinsDB or {}
    if AetherSkinsDB.scalesRetired then return end
    AetherSkinsDB.scale = {}
    AetherSkinsDB.scalesRetired = true
end
function P3.ApplySize(win)
    local name = win.GetName and win:GetName()
    local sz = name and SizeDB()[name]
    if not (sz and Base(win)) then return end
    local b = baseSize[win]
    SetBox(win, math.max(b[1], sz[1]), math.max(b[2], sz[2]))
end
function P3.ResetScales()
    if InCombatLockdown and InCombatLockdown() then return end
    for win in pairs(gripped) do
        pcall(win.SetScale, win, 1)
        local b = baseSize[win]
        if b then SetBox(win, b[1], b[2]) end
    end
    local sz = SizeDB(); for k in pairs(sz) do sz[k] = nil end
end
function P3.Grip(win)
    local name = win.GetName and win:GetName()
    if not name or NO_GRIP[name] then return end
    local resize = RESIZE[name] or win.aetherResize
    if not resize then return end          -- fixed panels: no grip (no more scaling)
    if not Once(win, "grip") then return end
    gripped[win] = true
    local g = CreateFrame("Button", nil, win)
    g:SetPoint("BOTTOMRIGHT", win, "BOTTOMRIGHT", 2, -2)   -- on the corner, clear of scroll bars
    g:SetFrameLevel((win.GetFrameLevel and win:GetFrameLevel() or 1) + 20)
    -- The blue grip AetherHub and AetherMeter use (user, Dec 3 04:29: one
    -- grip look everywhere, the blue one; the gold strokes are gone).
    g:SetSize(16, 16)
    if g.SetNormalTexture then
        g:SetNormalTexture("Interface\\ChatFrame\\UI-ChatIM-SizeGrabber-Up")
        g:SetHighlightTexture("Interface\\ChatFrame\\UI-ChatIM-SizeGrabber-Highlight")
        g:SetPushedTexture("Interface\\ChatFrame\\UI-ChatIM-SizeGrabber-Down")
    end
    g:RegisterForClicks("RightButtonUp")
    g:SetScript("OnClick", function()
        if InCombatLockdown and InCombatLockdown() then return end
        if resize then
            SizeDB()[name] = nil
            local b = baseSize[win]
            if b then SetBox(win, b[1], b[2]) end
        else
            DB()[name] = nil; pcall(win.SetScale, win, 1)
        end
    end)
    g:SetScript("OnMouseDown", function(self, btn)
        if btn ~= "LeftButton" or (InCombatLockdown and InCombatLockdown()) then return end
        local cx, cy = GetCursorPosition()
        local s0, w0, h0 = win:GetScale() or 1, win:GetWidth() or 400, win:GetHeight() or 400
        if resize then Base(win) end
        self:SetScript("OnUpdate", function()
            local x, y = GetCursorPosition()
            if resize then
                -- the top-left corner stays put; the grip follows the cursor
                local k = win:GetEffectiveScale() or 1
                local b = baseSize[win] or { w0, h0 }
                local maxW = (UIParent:GetWidth() or 2000) / (win:GetScale() or 1)
                local maxH = (UIParent:GetHeight() or 1200) / (win:GetScale() or 1)
                local w = TALL_ONLY[name] and b[1] or math.max(b[1], math.min(maxW, w0 + (x - cx) / k))
                local h = math.max(b[2], math.min(maxH, h0 - (y - cy) / k))
                local l, t = win:GetLeft(), win:GetTop()
                SetBox(win, w, h)
                if l and t and not KEEP_ANCHOR[name] and not (UIPanelWindows and UIPanelWindows[name]) then   -- Blizzard places its panels itself
                    -- keep the top-left where it was, whatever the anchor
                    win:ClearAllPoints()
                    win:SetPoint("TOPLEFT", UIParent, "BOTTOMLEFT", l, t)
                end
                SizeDB()[name] = { math.floor(w + 0.5), math.floor(h + 0.5) }
                return
            end
            local ui = (UIParent and UIParent:GetEffectiveScale()) or 1
            local d = ((x - cx) - (y - cy)) / 2 / ui           -- right and down grow it
            local s = math.max(MIN_S, math.min(MAX_S, s0 * (1 + d / (w0 * s0))))
            pcall(win.SetScale, win, s)
            DB()[name] = math.floor(s * 100 + 0.5) / 100
        end)
    end)
    g:SetScript("OnMouseUp", function(self) self:SetScript("OnUpdate", nil) end)
    g:SetScript("OnEnter", function(self)
        if not GameTooltip then return end
        GameTooltip:SetOwner(self, "ANCHOR_RIGHT")
        GameTooltip:SetText(resize and "Drag to resize the window" or "Drag to resize", GOLD[1], GOLD[2], GOLD[3])
        GameTooltip:AddLine(resize and "The text stays the same size." or "Scales the whole window, text too.", 1, 1, 1)
        GameTooltip:AddLine("Right-click: normal size", 1, 1, 1)
        GameTooltip:Show()
    end)
    g:SetScript("OnLeave", function() if GameTooltip then GameTooltip:Hide() end end)
    if resize then
        Base(win)
        -- Blizzard sets some of these sizes again when they open: ours after
        if win.HookScript then win:HookScript("OnShow", function()
            Base(win)
            P3.ApplySize(win)
            if C_Timer then C_Timer.After(0, function() P3.ApplySize(win) end) end
        end) end
        P3.ApplySize(win)
    else
        if win.HookScript then win:HookScript("OnShow", function() P3.ApplyScale(win) end) end
        P3.ApplyScale(win)
    end
end
-- Aether's own windows ask for the same grip (they are fixed panels: scale).
function AetherSkins_Grip(win)
    if win then pcall(P3.Grip, win) end
end

-- ------------------------------------------
-- Wiring: after the second pass's walk of each window
-- ------------------------------------------
local afterWalk = W.AfterWalk
-- Mounts and Pets: the list side on page blue like the model side (user,
-- Nov 25 13:43: "navy or blue on the left"; rows stay navy on it)
local function ListSides(root)
    if root ~= _G.CollectionsJournal then return end
    for _, inset in ipairs({ _G.MountJournal and T(_G.MountJournal, "LeftInset"), _G.PetJournalLeftInset }) do
        if inset and inset.CreateTexture and Once(inset, "listside") then
            local f = Tex(inset, "BACKGROUND", -5, WHITE, { PAGE[1], PAGE[2], PAGE[3], 1 })
            f:SetPoint("TOPLEFT", inset, "TOPLEFT", 3, -3); f:SetPoint("BOTTOMRIGHT", inset, "BOTTOMRIGHT", -3, 3)
        end
    end
end
function W.AfterWalk(root)
    if afterWalk then pcall(afterWalk, root) end
    pcall(ListSides, root)
    pcall(P3.Crest, root)
    pcall(P3.Grip, root)
    pcall(P3.MapPages, root)
    pcall(P3.Headings)
end
-- Map quest log titles: Blizzard's difficulty colors, lifted for the blue
-- page (user, Nov 25 13:02, mock/maplog_red.py right): red and orange a
-- little lighter, yellow becomes Aether gold, all with a dark shadow
local titleBusy = weak()
local function LiftColor(fs, r, g, b)
    if titleBusy[fs] or type(r) ~= "number" or type(g) ~= "number" or type(b) ~= "number" then return end
    local nr, ng, nb
    if r > 0.9 and g < 0.2 then nr, ng, nb = 1, 0.376, 0.345                 -- far above you: lighter red (user kept it, 14:30)
    elseif r > 0.9 and g > 0.4 and g < 0.6 and b < 0.4 then nr, ng, nb = 1, 0.588, 0.329   -- hard
    elseif r > 0.9 and g > 0.75 and b < 0.2 then nr, ng, nb = GOLD[1], GOLD[2], GOLD[3]    -- your level
    end
    if nr then titleBusy[fs] = true; fs:SetTextColor(nr, ng, nb); titleBusy[fs] = nil end
end
local function QuestTitle(f, root)
    if not (root and root == _G.WorldMapFrame) then return end
    if not (T(f, "Checkbox") and T(f, "TagTexture")) then return end
    local fs = T(f, "Text")
    if not (fs and fs.SetTextColor) or not Once(fs, "questtitle") then return end
    if fs.SetShadowColor then fs:SetShadowColor(0, 0, 0, 0.9); fs:SetShadowOffset(1, -1) end
    if hooksecurefunc then pcall(hooksecurefunc, fs, "SetTextColor", LiftColor) end
    local ok, r, g, b = pcall(fs.GetTextColor, fs)
    if ok then LiftColor(fs, r, g, b) end
end
local visit = W.Visit
function W.Visit(f, root)
    if visit then visit(f, root) end
    if not Forbidden(f) then pcall(GossipChoice, f, root); pcall(QuestTitle, f, root) end
end
