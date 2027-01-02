-- AetherHub's pages: what each tab shows (split out of AetherHub.lua, Nov 29
-- cleanup). The builders run when a page is first opened; the window, the
-- controls (AddCheck, AddSlider...) and the settings live in AetherHub.lua,
-- which hands them over in AetherHub_Internal.
local I = AetherHub_Internal
if not I then return end
local ADDONS, AddBand, AddButtons, AddCheck, AddCheckGrid, AddChoice =
    I.ADDONS, I.AddBand, I.AddButtons, I.AddCheck, I.AddCheckGrid, I.AddChoice
local AddDefaults, AddDropdown, AddNote, AddRowButtons, AddSlider, AetherButton =
    I.AddDefaults, I.AddDropdown, I.AddNote, I.AddRowButtons, I.AddSlider, I.AetherButton
local AddMore, AddAutoCheck = I.AddMore, I.AddAutoCheck
local BUILDERS, Confirm, GetProfile, Interests, IsLoaded, Need =
    I.BUILDERS, I.Confirm, I.GetProfile, I.Interests, I.IsLoaded, I.Need
local NeedReload, NextRank, PAGE_W, PREFIX, Panels, Pct =
    I.NeedReload, I.NextRank, I.PAGE_W, I.PREFIX, I.Panels, I.Pct
local Run, Tip, Track, UpdateMinimapButton, Version =
    I.Run, I.Tip, I.Track, I.UpdateMinimapButton, I.Version
local function HubDB() return I.DB() end

-- On the other pages: where an option moved to Your Character, a short
-- line and a button that opens it (like the General pages' jump buttons).
local function AddJump(p, text)
    if text then AddNote(p, "|cff9aa0aa" .. text .. "|r") end
    AddButtons(p, {
        { "Open Your Character", function() if AetherHub_Toggle then AetherHub_Toggle("Character") end end,
          "The Your Character tab: options that follow your class and professions." },
    })
end

local LEDGER_TIPS = {
    rankUps = "When a profession's next rank opens, says which one to train and where.",
    newRecipes = "Two lines under the quest tracker when your skill opens new recipes at your trainer, until you've learned them. Point at them for the list, click for directions, right-click to hide them until the next ones. Open a trainer's window once so Ledger can learn what it teaches.",
    newSpells = "The same for your class's spells when you level up. Open your class trainer's window once so Ledger can learn what it teaches.",
    profQuests = "Quests for your professions, listed on their own.",
    classQuests = "Quests for your class, listed on their own. One you haven't picked up has a line under the quest tracker, and its popup comes back now and then: at each new level, or after two hours. Right-click the line to stop both.",
    skinning = "Zones with beasts that give skinning skill-ups at your skill.",
    manageTracker = "The objectives list on your screen follows your zone, lowest level first, and leaves out red quests.",
    trackerLook = "Aether headers, quest icons, and colors, and no All Objectives bar. Turning it off takes effect after a reload.",
}
local INTEREST_LABEL = {
    profQuests = "Profession quests", classQuests = "Class quests",
    skinning = "Where to skin for skill-ups", rankUps = "Profession rank reminders",
    newRecipes = "New recipes at your trainer", newSpells = "New spells at your class trainer",
    manageTracker = "Keep the tracker on your zone, sorted by level",
    trackerLook = "Aether look for the quest tracker",
}
-- ----- Your Character (Dec 2026) -----
-- Who you're playing, live on a stage; your professions; and every option
-- in the suite that depends on your class or professions. They're all on
-- Auto: worked out from the game and changed by themselves when you learn
-- or drop a profession. Change one and it stays that way on this character
-- ("Back to Auto" hands it back).
local function Faction(me)
    return me.faction == "Alliance" and "|cff4da6ffAlliance|r" or (me.faction == "Horde" and "|cffe04848Horde|r" or (me.faction or ""))
end

local function AddProfessionRows(p)
    local me = GetProfile()
    if #me.professions == 0 then
        AddNote(p, "No professions yet. Any trainer in a town teaches one; the ones you learn show up here by themselves.")
        return
    end
    local BAR_W = 150
    for _, prof in ipairs(me.professions) do
        local name = p:CreateFontString(nil, "OVERLAY", "AetherFontHighlight")
        name:SetPoint("TOPLEFT", p, "TOPLEFT", 6, p.y - 2)
        name:SetWidth(110); name:SetJustifyH("LEFT")
        name:SetText(prof.name)
        local track = p:CreateTexture(nil, "ARTWORK")
        track:SetColorTexture(0.07, 0.17, 0.32, 0.95)
        track:SetSize(BAR_W, 10)
        track:SetPoint("TOPLEFT", p, "TOPLEFT", 122, p.y - 4)
        local fill = p:CreateTexture(nil, "OVERLAY")
        fill:SetColorTexture(0.3, 0.65, 1, 1)
        fill:SetPoint("TOPLEFT", track, "TOPLEFT", 0, 0)
        fill:SetSize(math.max(1, BAR_W * math.min(1, (prof.rank or 0) / math.max(1, prof.max or 1))), 10)
        local nums = p:CreateFontString(nil, "OVERLAY", "AetherFontHighlightSmall")
        nums:SetPoint("LEFT", track, "RIGHT", 8, 0)
        local hint = ""
        local nextRank = NextRank(prof)
        if nextRank then
            hint = "  |cffffb000train " .. nextRank.name .. (((me.level or 0) < nextRank.level)
                and (" at level " .. nextRank.level) or " now") .. "|r"
        elseif (prof.max or 0) >= 300 and (prof.rank or 0) >= 300 then
            hint = "  |cff22e650maxed|r"
        end
        nums:SetText(string.format("%d / %d", prof.rank or 0, prof.max or 0) .. hint)
        p.y = p.y - 22
    end
    p.y = p.y - 4
end

-- ==========================================
-- START HERE (user, Dec 8 08:39-08:50; mock/hub_start_here.py)
-- ==========================================
-- 1 Bring your setup over (hidden on your very first character), 2 the
-- settings most people change (the same settings as on their own pages),
-- 3 where to find the rest (a link to each page). Serial commas in all
-- text (user, Dec 8 08:49).
local copyFromSel                 -- shared with Help & Debug's "Your setups"

-- A line of text ending in a link to another Hub page.
local function AddPageLink(p, text, pageKey, pageTitle)
    local fs = p:CreateFontString(nil, "OVERLAY", "AetherFontHighlight")
    fs:SetPoint("TOPLEFT", p, "TOPLEFT", 2, p.y)
    fs:SetJustifyH("LEFT")
    fs:SetTextColor(0.86, 0.86, 0.86)
    fs:SetText(text .. ": ")
    local b = CreateFrame("Button", nil, p)
    b:SetPoint("LEFT", fs, "RIGHT", 0, 0)
    local t = b:CreateFontString(nil, "OVERLAY", "AetherFontHighlight")
    t:SetPoint("LEFT")
    t:SetTextColor(0.3, 0.65, 1)
    t:SetText(pageTitle)
    b:SetSize((t:GetStringWidth() or 80) + 4, 18)
    b:SetScript("OnEnter", function() t:SetTextColor(0.55, 0.8, 1) end)
    b:SetScript("OnLeave", function() t:SetTextColor(0.3, 0.65, 1) end)
    b:SetScript("OnClick", function() if AetherHub_Toggle then AetherHub_Toggle(pageKey) end end)
    b.pageKey = pageKey
    p.links = p.links or {}
    p.links[#p.links + 1] = b
    p.notes = p.notes or {}
    p.notes[#p.notes + 1] = { fs = fs, y = p.y }
    p.y = p.y - 22
end

BUILDERS.Start = function(p)
    local C = AetherHub_Copy
    if C and C.Take then C.Take() end
    local others = (C and C.List) and C.List(false) or {}
    if #others == 0 then
        AddNote(p, "Welcome to Aether. These are the settings most people change first; everything else is on the pages at the left.")
    else
        local alone = #others == 1 and C.IsAether(others[1][1])     -- your first character
        AddBand(p, alone and "Install a setup" or "Bring your setup over")
        AddNote(p, alone and "Start with a finished setup: bars, frames, chat, map, and bags, all in place."
            or "Already set up another character? Copy its settings, or install the setup Aether comes with.")
        local function Has(key) for _, o in ipairs(others) do if o[1] == key then return true end end end
        if not Has(copyFromSel) then copyFromSel = C.Default() or others[1][1] end
        local function LabelOf(key)
            for _, o in ipairs(C.List(false)) do if o[1] == key then return o[2] end end
            return "None"
        end
        AddDropdown(p, "Copy from:", function() return C.List(false) end,
            function() return copyFromSel end,
            function(v) copyFromSel = v end,
            function() return LabelOf(copyFromSel) end,
            "The character or saved setup whose Aether settings you want here.")
        AddButtons(p, {
            { alone and "Install Setup..." or "Copy Settings...", function()
                Confirm(C.Ask(copyFromSel),
                    function() C.Start(copyFromSel) end)
            end, alone and "Puts every Aether setting in place (asks first; type /reload to finish), then gives you the bar layout for Blizzard's Edit Mode."
                or "Copies every Aether setting, the key bindings, and the Edit Mode layout (bar sizes and places) from that character or saved setup (asks first; type /reload to finish). Waypoints, learned NPCs, and quests stay as they are." },
        })
        AddNote(p, "|cff9aa0aaCopies bars (with their Edit Mode sizes and places), frames, chat, map, and bag settings. Class and profession choices stay with each character.|r")
    end

    AddBand(p, "The settings most people change")
    if IsLoaded("AetherBars") then
        local function db() return AetherBarsDB or {} end
        AddRowButtons(p, "Your bars:", {
            { "Open Edit Mode", function()
                if InCombatLockdown() then return end
                if EditModeManagerFrame then pcall(ShowUIPanel, EditModeManagerFrame) end
            end, "Blizzard's Edit Mode: drag your bars, the minimap, and the rest of Blizzard's UI where you want them." },
            { "Align Bars...", function()
                Confirm("Line up your action bars, bag bar, and micro menu around Action Bar 1?", function()
                    Run("AETHERBARS", "align")
                end)
            end, "Snaps your bars into neat rows around Action Bar 1 (asks first; /cb align undo puts them back)." },
        })
        AddNote(p, "|cff9aa0aaMove and size them in Edit Mode; Align Bars snaps them neatly into place.|r")
        AddSlider(p, "Bar opacity out of combat", 0, 100, 5,
            function() return Pct(db().alpha or 1) end,
            function(v) Run("AETHERBARS", "alpha " .. (v / 100)) end, "%",
            "How solid your action bars look when you're not fighting or pointing at them. At 100% they never fade. Also on Action Bar Area.")
    end
    if IsLoaded("AetherFrames") then
        local function db() return AetherFramesDB or {} end
        AddSlider(p, "Unit frame size", 60, 160, 5,
            function() return Pct(db().scale or 1) end,
            function(v) Run("AETHERFRAMES", "scale " .. (v / 100)) end, "%",
            "Makes your, your pet's, your target's, and your party's frames bigger or smaller. Also on Unit Frames.")
    end
    if IsLoaded("AetherMeter") then
        AddCheck(p, "Show the damage meter",
            function() return AetherMeterFrame and AetherMeterFrame:IsShown() end,
            function(v) Run("AETHERMETER", v and "show" or "hide") end, nil, nil, nil,
            "Shows or hides the damage and healing meter. Also on Action Bar Area.")
    end
    if IsLoaded("AetherChat") then
        local function db() return AetherChatDB or {} end
        AddSlider(p, "Chat text size", 8, 20, 1,
            function() return db().fontSize or 13 end,
            function(v) Run("AETHERCHAT", "font " .. v) end, "",
            "Size of the chat text in every chat tab. Also on Action Bar Area.")
    end
    if IsLoaded("AetherCoords") then
        local function db() return AetherCoordsDB or {} end
        AddCheck(p, "Show your coordinates under the minimap",
            function() return db().minimap end,
            function(v) Run("AETHERCOORDS", "minimap " .. (v and "on" or "off")) end,
            nil, nil, nil, "Your position, always on screen. Shift-drag it to move it anywhere. Also on Map & Waypoints.")
    end
    if IsLoaded("AetherPack") then
        local function db() return AetherPackDB or {} end
        AddCheck(p, "Use AetherPack for your bags",
            function() return db().replace end,
            function(v) Run("AETHERPACK", "replace " .. (v and "on" or "off")) end, nil, nil, nil,
            "All your bags in one window, sorted into sections. When off, B opens Blizzard's bags again. Also on Bags & Items.")
    end

    AddBand(p, "Where to find the rest")
    for _, l in ipairs({
        { "Bars, chat, the damage meter, and macros", "ActionBar", "Action Bar Area" },
        { "Your, party, and target frames", "Frames", "Unit Frames" },
        { "Map, waypoints, and NPC pins", "Map", "Map & Waypoints" },
        { "Quest route, tracker, and rare mobs", "Quests", "Quests & Mobs" },
        { "Bags, locks, and item marks", "Bags", "Bags & Items" },
        { "Window and minimap look", "Look", "Windows & Minimap" },
        { "Your class and professions", "Character", "Your Character" },
        { "Copying setups, versions, and reports", "Debug", "Help & Debug" },
    }) do AddPageLink(p, l[1], l[2], l[3]) end
end

BUILDERS.Character = function(p)
    local STAGE_W, STAGE_H = 170, 210
    local top = p.y
    local stage = AetherHub_Stage and AetherHub_Stage(p, STAGE_W, STAGE_H)
    if stage then stage:SetPoint("TOPLEFT", p, "TOPLEFT", 2, top) end
    local x = STAGE_W + 16
    local function Line(font, y, getText)
        local fs = p:CreateFontString(nil, "OVERLAY", font)
        fs:SetPoint("TOPLEFT", p, "TOPLEFT", x, top - y)
        fs:SetPoint("RIGHT", p, "RIGHT", -6, 0)
        fs:SetJustifyH("LEFT")
        Track(p, { Refresh = function() fs:SetText(getText()) end })
        return fs
    end
    Line("AetherFontNormal", 6, function() return "|cff4da6ff" .. string.upper(GetProfile().name or "") .. "|r" end)
    Line("AetherFontHighlight", 28, function()
        local me = GetProfile()
        return string.format("Level %s %s %s", me.level or "?", me.raceName or "", me.className or "")
    end)
    Line("AetherFontHighlight", 48, function() return Faction(GetProfile()) end)
    local note = Line("AetherFontHighlightSmall", 78, function()
        return "|cff9aa0aaEverything on this page follows your class and professions by itself, and changes when you learn or drop a profession. Change something and it stays that way on this character; Back to Auto hands it back.|r"
    end)
    note:SetWordWrap(true)
    p.y = top - STAGE_H - 10

    AddBand(p, "Professions", "AetherHub")
    AddProfessionRows(p)

    local pf = AetherPathfinder_API
    AddBand(p, "NPCs on your maps", "AetherPathfinder")
    if Need(p, "AetherPathfinder") and pf and pf.Shown then
        local function refresh() if pf.Refresh then pf.Refresh() end end
        local TIPS = {
            mytrainer = "Your class trainer.",
            classpet = "Your class's other trainer: pet trainers for hunters, demon trainers for warlocks, portal trainers for mages.",
            stable = "Stable masters (hunters).",
            ammo = "Ammo, bow, and gun vendors (classes with a ranged weapon).",
            weapons = "Weapon masters who teach a weapon your class can use and you haven't learned. They drop off as you learn.",
            prof = "Trainers for the professions you have. Auto is on once you have one.",
            supplies = "Supply vendors for the professions you have.",
            fishing = "Where to fish for your Fishing skill: spots for the skill range you're in, and pools you've come across. Auto is on once you have Fishing.",
        }
        for _, cat in ipairs(pf.CATEGORIES) do
            if cat.auto and (pf.Fits(cat.key) or pf.AllTypes()) then
                AddAutoCheck(p, function() return pf.LabelFor(cat.key) end,
                    function() return pf.Shown(cat.key) end,
                    function(v) pf.SetShown(cat.key, v); refresh() end,
                    function() return pf.IsAuto(cat.key) end,
                    function() pf.SetAuto(cat.key); refresh() end,
                    nil, (TIPS[cat.key] or "") .. " Shows on the world map and minimap.")
            end
        end
        AddCheck(p, "All Profession Trainers", function() return pf.Shown("profall") end,
            function(v) pf.SetShown("profall", v); refresh() end, 0, true, nil,
            "Trainers for professions you don't have, too.")
        AddCheck(p, "All Supplies & Reagents", function() return pf.Shown("supplyall") end,
            function(v) pf.SetShown("supplyall", v); refresh() end, 210, nil, nil,
            "Every supply and reagent vendor, not only your professions'.")
        AddCheck(p, "Show NPCs my class doesn't use", function() return pf.AllTypes() end,
            function(v) pf.SetAllTypes(v); refresh(); if AetherHub_RebuildPage then AetherHub_RebuildPage("Character") end end,
            nil, nil, nil, "Lists stable masters, ammo vendors, and the like even when your class doesn't use them.")
        AddDropdown(p, "Class trainers for:",
            function()
                local opts = { { "AUTO", "Auto (your character's class)" } }
                for _, token in ipairs(pf.classes) do opts[#opts + 1] = { token, pf.ClassName(token) } end
                return opts
            end,
            function() return pf.GetClassChoice() end,
            function(v) pf.SetClassChoice(v); refresh(); if AetherHub_RebuildPage then AetherHub_RebuildPage("Character") end end,
            function()
                local choice = pf.GetClassChoice()
                if choice == "AUTO" then return "Auto (" .. pf.ClassName(pf.SelectedClass()) .. ")" end
                return pf.ClassName(choice)
            end,
            "Which class's trainers to show. Auto uses your character's class.")
    end

    AddBand(p, "Quest suggestions", "AetherLedger")
    if Need(p, "AetherLedger") then
        local prof = AetherHub_Profile
        for _, key in ipairs({ "classQuests", "profQuests", "rankUps", "newRecipes", "newSpells", "skinning" }) do
            local function Changed()
                if AetherLedger_API and AetherLedger_API.Refresh then AetherLedger_API.Refresh() end
                if AetherLedger_Trainers and AetherLedger_Trainers.Changed then AetherLedger_Trainers.Changed() end
            end
            AddAutoCheck(p, INTEREST_LABEL[key],
                function() return prof.Interest(key) end,
                function(v) prof.SetInterest(key, v); Changed() end,
                function() return prof.InterestIsAuto(key) end,
                function() prof.ResetInterest(key); Changed() end, nil, LEDGER_TIPS[key])
        end
        AddButtons(p, {
            { "Show Hidden Trainer Reminders", function() Run("AETHERLEDGER", "trainers show") end,
              "Brings back the new recipes and spells you hid with a right-click." },
        })
    end

    local ks = AetherItemID_Stats
    AddBand(p, "Key stats in item tooltips", "AetherItemID")
    if Need(p, "AetherItemID") and ks then
        AddCheck(p, "Mark your key stats in item tooltips",
            function() return ks.Enabled() end,
            function(v) ks.SetEnabled(v); if p:IsShown() then p:GetScript("OnShow")(p) end end, nil, nil, nil,
            "The stats you tick below show in gold in item tooltips, and so do Equip lines that mention them.")
        AddNote(p, "|cff9aa0aaStarts with your class's usual stats.|r")
        local items = {}
        for _, st in ipairs(ks.List()) do
            items[#items + 1] = { label = st.label, get = function() return ks.IsOn(st.key) end,
                set = function(v) ks.Set(st.key, v); if AetherHub_RebuildPage then AetherHub_RebuildPage("Character") end end, enabled = ks.Enabled,
                tip = "Mark " .. st.label .. " in item tooltips (this character)." }
        end
        AddCheckGrid(p, items)
        AddMore(p, "statweights", nil, function()
            -- How much each ticked stat counts when the quest reward card
            -- judges items (user, Dec 1 06:21: High / Medium / Low)
            if ks.Weight then
                AddNote(p, "How much each of your stats counts when Ledger's reward card compares items with your gear:")
                for _, st in ipairs(ks.List()) do
                    if ks.IsOn(st.key) then
                        AddChoice(p, st.label, { { "high", "High" }, { "med", "Medium" }, { "low", "Low" } },
                            function() return ks.Weight(st.key) end,
                            function(v) ks.SetWeight(st.key, v) end,
                            "How much " .. st.label .. " counts when a quest reward is compared with what you wear (this character).")
                    end
                end
            end
        end, "How much each stat counts")
        AddButtons(p, {
            { "Reset to My Class's Stats", function()
                ks.ClassDefaults(); if AetherHub_RebuildPage then AetherHub_RebuildPage("Character") end
            end, "Back to the usual stats and weights for your class (this character)." },
        })
    end

    local pp = AetherFrames_PetPower
    local _, class = UnitClass("player")
    if pp and (class == "HUNTER" or class == "WARLOCK" or not pp.IsAuto()) then
        AddBand(p, "Your pet", "AetherFrames")
        AddAutoCheck(p, "Show numbers on your pet's mana or focus bar (needs a reload)",
            function() return pp.Get() end,
            function(v) pp.Set(v); NeedReload() end,
            function() return pp.IsAuto() end,
            function() pp.Set(nil); NeedReload() end, nil,
            "Makes the pet's mana or focus bar taller with its number on it. Auto: on for warlocks.")
        AddCheck(p, "Storm wings when your pet dies",
            function() return (AetherFramesDB or {}).petStorm ~= false end,
            function(v) Run("AETHERFRAMES", "petstorm " .. (v and "on" or "off")) end, nil, nil, nil,
            "When your pet dies, gray wings under a dark halo take its place in the portrait, with a flash of lightning now and then. Revive it and it's back. Off: the portrait stays as it is (/af petstorm).")
        if AetherFrames_PoseWindow then
            AddButtons(p, {
                { "Test Storm Wings", function() Run("AETHERFRAMES", "petstorm test") end,
                  "Shows them in your pet's portrait for 10 seconds. Your pet is fine (/af petstorm test)." },
                { "Pet Portrait Pose...", function() AetherFrames_PoseWindow() end,
                  "See every animation your pet's portrait can play, side by side, and pick the one it shows. Each pet keeps its own (/af portraits pose)." },
            })
        end
    end
end

-- ----- Action Bar Area -----
-- Option A fold (user Nov 30 16:35): each band shows what most people
-- change; the fine-tuning sits under that band's "More options" link.
BUILDERS.ActionBar = function(p)
    AddBand(p, "Action bars", "AetherBars")
    -- one switch for both panels (Nov 30 fold): bars and chat share the look
    if IsLoaded("AetherBars") or IsLoaded("AetherChat") then
        AddCheck(p, "Dark panels behind your bars and chat",
            function()
                if IsLoaded("AetherBars") then return (AetherBarsDB or {}).trim ~= false end
                return (AetherChatDB or {}).trim ~= false
            end,
            function(v)
                if IsLoaded("AetherBars") then Run("AETHERBARS", "trim " .. (v and "on" or "off")) end
                if IsLoaded("AetherChat") then Run("AETHERCHAT", "trim " .. (v and "on" or "off")) end
            end, nil, nil, nil,
            "A navy panel with a blue frame and gold corners behind each bar and behind your chat, blue button edges, and a framed XP bar.")
    end
    if Need(p, "AetherBars") then
        local function db() return AetherBarsDB or {} end
        AddCheck(p, "Cooldown glow",
            function() return db().readyGlow ~= false end,
            function(v) Run("AETHERBARS", "glow " .. (v and "on" or "off")) end, nil, nil, nil,
            "A button glows orange right after you use it and turns green as it comes off cooldown.")
        AddCheck(p, "Color key numbers by range",
            function() return db().rangeKeys ~= false end,
            function(v) Run("AETHERBARS", "keys " .. (v and "on" or "off")) end, nil, nil, nil,
            "The key number on each button turns gold when your target is in range of that spell and red when it's out of range. It stays white when range doesn't matter, like self-buffs or no target. The numbers are a little larger, with a dark outline so they read on any icon.")
        -- One switch per row (Dec 9: the long labels ran into the second
        -- column: "decorations around the bars" under "Macro names").
        AddCheck(p, "Hide the gryphons and bar art",
            function() return db().hideArt end,
            function(v)
                Run("AETHERBARS", "art " .. (v and "off" or "on"))
                if not v then NeedReload() end
            end, nil, nil, nil,
            "Removes the gryphons, the dark background behind the main bar, and the page arrows beside Action Bar 1. Showing it again needs a reload.")
        AddCheck(p, "Aether look for the bag buttons",
            function() return db().bagArt ~= false end,
            function(v) Run("AETHERBARS", "bags " .. (v and "on" or "off")) end, nil, nil, nil,
            "Gold bags on navy: the number of bags shows how big each one is, the mark on the front bag shows its kind. Quivers show arrows, ammo pouches bullets.")
        AddCheck(p, "Aether look for the game menu buttons",
            function() return db().microArt ~= false end,
            function(v) Run("AETHERBARS", "micro " .. (v and "on" or "off")) end, nil, nil, nil,
            "Navy tiles with a blue outline and gold glyphs for the menu buttons. Your portrait keeps its picture inside the same outline.")
        AddButtons(p, {
            { "Align Bars...", function()
                Confirm("Line up your action bars, bag bar, and micro menu around Action Bar 1?", function()
                    Run("AETHERBARS", "align")
                end)
            end, "Drag your bars roughly into place in Edit Mode first. Action Bar 1 stays put; the rest snap into neat rows. Asks first; /cb align undo puts them back." },
            { "Open Edit Mode", function()
                if InCombatLockdown() then return end
                if EditModeManagerFrame then pcall(ShowUIPanel, EditModeManagerFrame) end
            end, "Blizzard's Edit Mode, for action bars, the minimap, and the rest of Blizzard's UI." },
        })
        AddMore(p, "bars", 8, function()
            -- moved into the fold (Dec 9 09:14): the range-colored key
            -- numbers made the band one longer than the fold's 14
            AddCheck(p, "Macro names on buttons",
                function() return not db().hideMacro end,
                function(v) Run("AETHERBARS", "macro " .. (v and "on" or "off")) end, nil, nil, nil,
                "The small name text on macro buttons.")
            AddSlider(p, "Panel opacity in combat", 10, 100, 5,
                function() return Pct(Panels().opacityInCombat) end,
                function(v)
                    Panels().opacityInCombat = v / 100
                    if IsLoaded("AetherMeter") then Run("AETHERMETER", "opacity in " .. v) end
                end, "%", "How solid the meter and the panels are during a fight. The directions window stays dim.")
            AddSlider(p, "Panel opacity out of combat", 0, 100, 5,
                function() return Pct(Panels().opacityOutCombat) end,
                function(v)
                    Panels().opacityOutCombat = v / 100
                    if IsLoaded("AetherMeter") then Run("AETHERMETER", "opacity out " .. v) end
                end, "%", "How solid the meter and the panels are outside fights, and the directions window at all times. Everything turns solid under your mouse.")
            AddSlider(p, "Bar opacity out of combat", 0, 100, 5,
                function() return Pct(db().alpha or 1) end,
                function(v) Run("AETHERBARS", "alpha " .. (v / 100)) end, "%",
                "How solid your action bars look when you're not fighting or pointing at them. At 100% they never fade.")
            AddCheck(p, "Never fade bars in combat",
                function() return db().combat end,
                function(v) Run("AETHERBARS", "combat " .. (v and "on" or "off")) end, 0, true, nil,
                "Bars are fully visible during fights.")
            AddCheck(p, "Never fade bars under your mouse",
                function() return db().mouseover end,
                function(v) Run("AETHERBARS", "mouseover " .. (v and "on" or "off")) end, 210, nil, nil,
                "A bar turns solid while you point at it.")
            AddSlider(p, "Icon border darkness", 0, 100, 5,
                function() return Pct(db().edgeAlpha or 0.85) end,
                function(v) Run("AETHERBARS", "edge " .. (v / 100)) end, "%",
                "How dark the thin frame around each button icon is.")
            AddChoice(p, "Match button size to Action Bar 1",
                { { "bar2", "Bar 2" }, { "all", "All Bars" }, { "off", "Off" } },
                function() return db().size or "bar2" end,
                function(v) Run("AETHERBARS", "size " .. v) end,
                "Makes other bars' buttons the same size as your main bar's. The bag bar and micro menu match its height too.")
        end)
    end

    AddBand(p, "Chat", "AetherChat")
    if Need(p, "AetherChat") then
        local function db() return AetherChatDB or {} end
        AddCheck(p, "Fit chat to the left of your bars",
            function() return db().fit ~= false end,
            function(v) Run("AETHERCHAT", "fit " .. (v and "on" or "off")) end, nil, nil, nil,
            "Chat fills the space between the left edge of your screen and your bars, as tall as the bars. Off: move chat yourself in Edit Mode.")
        AddCheck(p, "Show a copy button while you hover the chat",
            function() return db().copyButton ~= false end,
            function(v) Run("AETHERCHAT", "copy " .. (v and "on" or "off")) end, nil, nil, nil,
            "A small button in the chat's top-right corner. It opens the open tab's text so you can copy it (Ctrl+A, then Ctrl+C).")
        AddMore(p, "chat", 4, function()
            AddCheck(p, "Hide the voice, channel, and emote buttons",
                function() return db().hideButtons ~= false end,
                function(v) Run("AETHERCHAT", "buttons " .. (v and "off" or "on")) end, nil, nil, nil,
                "The small buttons beside the chat. Channels and emotes still work by typing (/join, /dance).")
            AddCheck(p, "Show a slim typing line only while typing",
                function() return db().slimEdit ~= false end,
                function(v)
                    Run("AETHERCHAT", "edit " .. (v and "on" or "off"))
                    if not v then NeedReload() end
                end, nil, nil, nil,
                "Press Enter to type: a thin line appears over the bottom of the chat. Off brings Blizzard's box back after a reload.")
            AddSlider(p, "Chat text size", 8, 20, 1,
                function() return db().fontSize or 13 end,
                function(v) Run("AETHERCHAT", "font " .. v) end, "",
                "Size of the chat text in every chat tab.")
            AddButtons(p, {
                { "Copy Chat", function() Run("AETHERCHAT", "copy") end, "Opens the text of the chat tab you're on, ready to copy." },
            })
        end)
    end

    AddBand(p, "Meter", "AetherMeter")
    if Need(p, "AetherMeter") then
        local function db() return AetherMeterDB or {} end
        AddCheck(p, "Show the damage meter",
            function() return AetherMeterFrame and AetherMeterFrame:IsShown() end,
            function(v) Run("AETHERMETER", v and "show" or "hide") end, nil, nil, nil,
            "Shows or hides the damage and healing meter.")
        -- one choice instead of "Lock" + "Docks right of your bars" (Nov 29
        -- cleanup: locking did nothing while docked)
        AddChoice(p, "Meter position",
            { { "dock", "Beside Bars" }, { "free", "Free" }, { "locked", "Locked" } },
            function()
                if db().dock ~= false then return "dock" end
                return db().locked and "locked" or "free"
            end,
            function(v)
                if v == "dock" then
                    Run("AETHERMETER", "dock on")
                else
                    Run("AETHERMETER", "dock off")
                    Run("AETHERMETER", v == "locked" and "lock" or "unlock")
                end
            end,
            "Beside Bars fills the space between your bars and the right edge of the screen (needs the panel behind your bars). Free: drag a window to move it, or its corner to resize it. Locked keeps it where it is.")
        AddChoice(p, "Meter shows",
            { { "both", "DPS and HPS" }, { "dps", "DPS only" }, { "hps", "HPS only" } },
            function() return db().metrics or "both" end,
            function(v) Run("AETHERMETER", "show " .. v) end,
            "Show both damage (DPS) and healing (HPS), or just one of them.")
        AddMore(p, "meter", 2, function()
            AddCheck(p, "Split DPS and HPS into two windows",
                function() return db().split end,
                function(v) Run("AETHERMETER", v and "split" or "join") end,
                nil, nil, function() return (db().metrics or "both") == "both" end,
                "Two separate windows you can place apart. Only when showing both.")
            AddButtons(p, {
                { "Show a Sample Meter", function() Run("AETHERMETER", "test") end, "Fills the meter with sample numbers so you can see how it looks." },
            })
        end)
    end

    if IsLoaded("AetherBars") then
        local function db() return AetherBarsDB or {} end
        AddBand(p, "XP bar", "AetherBars")
        local function xpw()
            local x = db().xp or {}
            local bar = _G.MainStatusTrackingBarContainer
            return x.w or (bar and bar.GetWidth and bar:GetWidth()) or 800
        end
        local function xph()
            local x = db().xp or {}
            local bar = _G.MainStatusTrackingBarContainer
            return x.h or (bar and bar.GetHeight and bar:GetHeight()) or 10
        end
        AddMore(p, "xp", 2, function()
            AddSlider(p, "XP bar width", 200, 2000, 10,
                function() return math.floor(xpw() + 0.5) end,
                function(v) Run("AETHERBARS", "xp width " .. v) end, "",
                "How wide the XP bar is. To move it, use Move Frames & Meter at the bottom of the Hub.")
            AddSlider(p, "XP bar height", 3, 40, 1,
                function() return math.floor(xph() + 0.5) end,
                function(v) Run("AETHERBARS", "xp height " .. v) end, "",
                "How tall the XP bar is.")
        end, "Size")
    end
    AddBand(p, "Macros", "AetherMacros")
    if Need(p, "AetherMacros") then
        local function db() return AetherMacrosDB or {} end
        -- all folded: the Action Bar page is at its 14 showing controls (fold rule, Nov 30)
        AddMore(p, "macros", 4, function()
            AddCheck(p, "Macro maker in the macro window",
                function() return db().enabled ~= false end,
                function(v) Run("AETHERMACROS", v and "on" or "off") end, nil, nil, nil,
                "Pick one of your spells and a recipe, and it writes the macro for you. Open it with /macro.")
            AddChoice(p, "Save new macros as", { { "general", "General" }, { "character", "Character" } },
                function() return db().saveTo or "general" end,
                function(v) Run("AETHERMACROS", v) end,
                "General macros work on all your characters; character macros only on this one.")
            AddCheck(p, "Start each macro with #showtooltip",
                function() return db().tooltip ~= false end,
                function(v) Run("AETHERMACROS", "tooltip " .. (v and "on" or "off")) end, nil, nil, nil,
                "The macro's button then shows the spell's icon and tooltip.")
            AddButtons(p, {
                { "Open the Macro Maker", function() Run("AETHERMACROS", "show") end, "Opens the macro window with the From Spell panel." },
            })
        end)
    end
    AddDefaults(p, "Action Bar Area", { "AetherBars", "AetherChat", "AetherMeter", "AetherMacros" }, { "panels" }, function()
        if IsLoaded("AetherMacros") then Run("AETHERMACROS", "defaults") end
        if IsLoaded("AetherBars") then Run("AETHERBARS", "reset") end
        if IsLoaded("AetherChat") then Run("AETHERCHAT", "reset") end
        if IsLoaded("AetherMeter") then Run("AETHERMETER", "defaults") end
        local pn = Panels(); pn.opacityInCombat, pn.opacityOutCombat = 0.8, 0.3
    end)
end

-- ----- Unit Frames -----
BUILDERS.Frames = function(p)
    AddBand(p, "Frames", "AetherFrames")
    if not Need(p, "AetherFrames") then return end
    local function db() return AetherFramesDB or {} end
    local function onoff(key, cmd, reload)
        return function() return db()[key] ~= false end,
               function(v) Run("AETHERFRAMES", cmd .. " " .. (v and "on" or "off")); if reload then NeedReload() end end
    end
    local g, s = function() return db().enabled ~= false end,
                 function(v) Run("AETHERFRAMES", v and "on" or "off"); NeedReload() end
    AddCheck(p, "Use Aether frames for you, your pet, and your target (needs a reload)", g, s, nil, nil, nil,
        "Turn it off to get Blizzard's frames back.")
    g, s = onoff("party", "party", true)
    AddCheck(p, "Use Aether party frames (needs a reload)", g, s, nil, nil, nil,
        "Your party in small crests down the left side, with class medallions and debuffs.")
    g, s = onoff("tot", "tot", true)
    AddCheck(p, "Show your target's target (needs a reload)", g, s, nil, nil, nil,
        "Who your target is targeting, in a small crest under its frame.")
    g, s = onoff("castStrip", "cast", true)
    AddCheck(p, "Smoke cast bar over your frame and your target's (needs a reload)", g, s, nil, nil, nil,
        "While you or your target cast, smoke in the spell's color is blown along the top of the frame, showing how far the cast has got. Blizzard's own cast bar is hidden.")
    g, s = onoff("buffs", "buffs")
    AddCheck(p, "Show your target's buffs and debuffs", g, s, nil, nil, nil,
        "Under its frame: its debuffs (yours included) and buffs, each with its time left.")
    g, s = onoff("mobBadge", "badge")
    AddCheck(p, "Badge by your target's name: how it feels about you", g, s, nil, nil, nil,
        "A waving hand: friendly. Scales: neutral, it won't attack first. Crossed swords: hostile. The name then says why it matters: purple for a one-of-a-kind quest mob, blue for a quest mob, orange for a rare, white for any other. Off: the name is red for hostile, gold for the rest.")
    AddCheck(p, "Your own buffs in your frame",
        function() return db().myBuffs end,
        function(v) Run("AETHERFRAMES", "mybuffs " .. (v and "on" or "off")) end, nil, nil, nil,
        "Off: your buffs stay top right, where Blizzard shows them, and the space under your frame is for hawk and totem timers.")
    g, s = onoff("liquidBars", "liquid")
    AddCheck(p, "Liquid health and power bars", g, s, nil, nil, nil,
        "Health is blood that sloshes and splashes when you're hit; mana, rage, energy and focus each have their own liquid. Off: plain colored bars.")
    AddButtons(p, {
        { "Line Up Frames", function()
            if InCombatLockdown() then print(PREFIX .. "can't move things in combat."); return end
            Run("AETHERFRAMES", "lineup center")
        end, "Your target levels with your frame, your pet's and the target of target's line up under them, and the group slides to the middle of the screen at the same height." },
    })
    AddMore(p, "frames", 2, function()
        AddSlider(p, "Unit frame size", 60, 160, 5,
            function() return Pct(db().scale or 1) end,
            function(v) Run("AETHERFRAMES", "scale " .. (v / 100)) end, "%",
            "Makes all of AetherFrames' frames bigger or smaller.")
        AddJump(p, "Numbers on your pet's mana or focus bar follow your class, on Your Character.")
    end)

    AddBand(p, "Portraits")
    AddChoice(p, "Portraits",
        { { true, "3D" }, { false, "Flat" } },
        function() return db().portrait3d ~= false end,
        function(v) Run("AETHERFRAMES", "portraits " .. (v and "3d" or "2d")) end,
        "Live 3D faces on drifting storm clouds, or the game's flat portraits on still ones.")
    g, s = onoff("pvp", "pvp")
    AddCheck(p, "Show the PvP swords and time left", g, s, nil, nil, nil,
        "While you're flagged for PvP, the minimap's flame swords sit by your portrait. When the flag is wearing off, the time left shows in front of them. A flagged player you target gets the swords too.")
    AddButtons(p, {
        { "Test PvP Swords", function() Run("AETHERFRAMES", "pvptest") end,
            "Shows the swords with a 5:00 countdown, without flagging you. Click again to stop (/af pvptest)." },
    })
    AddMore(p, "portraits", 6, function()
        g, s = onoff("threat", "threat")
        AddCheck(p, "Show threat on the rims and the target's hex", g, s, nil, nil, nil,
            "The dark ring around your face (your pet's, your party's) shows where you stand: a slow amber pulse when you're close to pulling, a fast amber-to-red pulse when the next hit may come your way, one bright flash and solid red when it's on you, a dark-red pulse when you're losing it, and a blue flash when it's gone. The hex by your target's face fills with your threat and shows it as a percent.")
        g, s = onoff("classGlow", "classglow")
        AddCheck(p, "Class color behind players' portraits", g, s, nil, nil, nil,
            "Players and friendly NPCs (target, target of target, party) get clouds in their class color behind the face.")
        g, s = onoff("levelGlow", "levelglow")
        AddCheck(p, "Color the clouds behind an enemy by its level", g, s, nil, nil, nil,
            "When you target an enemy, the clouds behind its portrait take its level color.")
        g, s = onoff("rareGlow", "rareglow")
        AddCheck(p, "Glowing star on rare mobs' skulls", g, s, nil, nil, nil,
            "The blood star on a rare's skull slowly heats up until it burns, then cools again. Off: it stays painted.")
        g, s = onoff("hitGlow", "hits")
        AddCheck(p, "Red flash when hit", g, s, 0, true, nil,
            "A quick red flash around a crest when that unit is hit.")
        AddCheck(p, "Damage numbers",
            function() return db().hitNumbers end,
            function(v) Run("AETHERFRAMES", "hitnumbers " .. (v and "on" or "off")) end, 210, nil, nil,
            "The damage, floating up over the portrait.")
    end)

    AddDefaults(p, "Unit Frames", { "AetherFrames" }, nil, function() Run("AETHERFRAMES", "defaults") end)
    AddNote(p, "Click a frame to target, right-click for its menu. Hunters see their pet's happiness at 3 o'clock on the pet's crest.")
end

-- ----- Map & Waypoints -----
-- The NPC types that don't depend on your class or professions (those are
-- on Your Character). Each character keeps its own ticks.
local PFM_CATEGORIES = {
    { "flight", "Flight Master" }, { "mail", "Mailbox" }, { "general", "General Goods" },
    { "repair", "Repair" }, { "food", "Food & Drink" }, { "inn", "Innkeeper" },
    { "bank", "Banker" }, { "auction", "Auctioneer" }, { "battle", "Battlemaster" },
    { "transmog", "Transmogrifier" }, { "barber", "Barber" }, { "class", "Other Class Trainer" },
}

-- Your waypoints, one row each, with a red x to remove one.
local WP_ROWS = 8
local function AddWaypointList(p)
    local box = CreateFrame("Frame", nil, p, "BackdropTemplate")
    box:SetPoint("TOPLEFT", p, "TOPLEFT", 4, p.y)
    box:SetPoint("RIGHT", p, "RIGHT", -4, 0)
    if box.SetBackdrop then
        box:SetBackdrop({ bgFile = "Interface\\Buttons\\WHITE8x8", edgeFile = "Interface\\Buttons\\WHITE8x8", edgeSize = 1 })
        box:SetBackdropColor(0.04, 0.043, 0.055, 1)
        box:SetBackdropBorderColor(0.18, 0.41, 0.63, 1)
    end
    if AetherHub_Round then AetherHub_Round(box, 5) end
    local rows = {}
    for i = 1, WP_ROWS do
        local fs = box:CreateFontString(nil, "OVERLAY", "AetherFontHighlight")
        fs:SetPoint("TOPLEFT", box, "TOPLEFT", 10, -6 - (i - 1) * 22)
        fs:SetPoint("RIGHT", box, "RIGHT", -34, 0)
        fs:SetJustifyH("LEFT"); fs:SetWordWrap(false)
        local x = AetherButton(box, nil, true)
        x:SetSize(18, 18); x:SetText("x")
        x:SetPoint("TOPRIGHT", box, "TOPRIGHT", -8, -4 - (i - 1) * 22)
        if x.SetBackdropBorderColor then x:SetBackdropBorderColor(0.85, 0.3, 0.25, 0.9) end
        Tip(x, "Remove this waypoint.")
        x:SetScript("OnClick", function()
            Run("AETHERWAY", "remove " .. (x.index or 0))
            if p:IsShown() then p:GetScript("OnShow")(p) end
        end)
        rows[i] = { fs = fs, x = x }
    end
    local more = box:CreateFontString(nil, "OVERLAY", "AetherFontHighlightSmall")
    more:SetTextColor(0.6, 0.62, 0.68)
    local top = p.y
    -- room for the waypoints you have now (the page is rebuilt when that changes)
    local function Count() return #((type(AetherCoordsDB) == "table" and AetherCoordsDB.waypoints) or {}) end
    local built = math.max(1, math.min(Count(), WP_ROWS))
    p.y = p.y - (built * 22 + 10 + (Count() > WP_ROWS and 16 or 0) + 6)
    local function Zone(mapID)
        local info = mapID and C_Map and C_Map.GetMapInfo and C_Map.GetMapInfo(mapID)
        return info and info.name or "?"
    end
    Track(p, { Refresh = function()
        local list = type(AetherCoordsDB) == "table" and AetherCoordsDB.waypoints or {}
        local dec = (AetherCoordsDB or {}).decimals or 1
        local f = "%." .. dec .. "f, %." .. dec .. "f"
        local n = #list
        for i, r in ipairs(rows) do
            local wp = list[i]
            r.fs:SetShown(wp ~= nil); r.x:SetShown(wp ~= nil); r.x.index = i
            if wp then
                r.fs:SetText(string.format("|cff9aa0aa%d.|r  |cffffffff%s|r  |cffffb000" .. f .. "|r  %s",
                    i, Zone(wp.map), (wp.x or 0) * 100, (wp.y or 0) * 100, wp.note or ""))
            end
        end
        local shown = math.max(1, math.min(n, WP_ROWS))
        if shown ~= built and AetherHub_RebuildPage then C_Timer.After(0, function() AetherHub_RebuildPage("Map") end); return end
        box:SetHeight(shown * 22 + 10 + (n > WP_ROWS and 16 or 0))
        more:ClearAllPoints(); more:SetPoint("BOTTOMLEFT", box, "BOTTOMLEFT", 10, 4)
        more:SetShown(n > WP_ROWS)
        more:SetText(n > WP_ROWS and ("and " .. (n - WP_ROWS) .. " more (/way list)") or "")
        if n == 0 then rows[1].fs:Show(); rows[1].fs:SetText("|cff9aa0aaNo waypoints yet.|r") end
    end })
    return top
end

BUILDERS.Map = function(p)
    AddBand(p, "Coordinates", "AetherCoords")
    if Need(p, "AetherCoords") then
        local function db() return AetherCoordsDB or {} end
        AddCheck(p, "Show your coordinates under the minimap",
            function() return db().minimap end,
            function(v) Run("AETHERCOORDS", "minimap " .. (v and "on" or "off")) end,
            nil, nil, nil, "Your position, always on screen. Shift-drag it to move it anywhere.")
        AddCheck(p, "Cursor coordinates on the world map",
            function() return db().popup end,
            function(v) Run("AETHERCOORDS", "popup " .. (v and "on" or "off")) end,
            nil, nil, nil, "The map spot under your mouse, shown on the world map.")
        AddCheck(p, "Quest shields on the continent map",
            function() return db().badges ~= false end,
            function(v) Run("AETHERCOORDS", "badges " .. (v and "on" or "off")) end,
            nil, nil, nil, "A mark on each zone's shield, the most useful one: gold ? = something to hand in, gold ! = quests to pick up (within 2 levels of yours), green ? = only quests in progress. Hover for how many and each quest; click for the zone's map.")
        AddCheck(p, "Zone levels on the continent map",
            function() return db().zoneLevels ~= false end,
            function(v) Run("AETHERCOORDS", "levels " .. (v and "on" or "off")) end,
            nil, nil, nil, "A flag on each zone, colored for your level: gray = below you, green = your level, gold = 1 to 4 levels up, red = 5 or more up. It hangs from the zone's shield; a blank shield has no quests for you. Hover for the zone's levels.")
        AddCheck(p, "Banners on the zone shields sway in the wind",
            function() return db().flagWind ~= false end,
            function(v) Run("AETHERCOORDS", "wind " .. (v and "on" or "off")) end,
            nil, nil, nil, "The banner under each zone's shield moves a little while the map is open. Off: they hang still.")
        AddMore(p, "coords", 1, function()
            AddChoice(p, "Decimal places",
                { { 0, "45, 68" }, { 1, "45.2, 68.1" }, { 2, "45.23, 68.10" } },
                function() return db().decimals or 1 end,
                function(v) Run("AETHERCOORDS", "decimals " .. v) end,
                "How precise the numbers are.")
        end)

        AddBand(p, "Waypoints", "AetherCoords")
        AddWaypointList(p)
        AddNote(p, "Double-click a zone map to add one, or type /way 26 42 note. Right-click a pin to remove it.")
        AddButtons(p, {
            { "Clear All Waypoints...", function()
                Confirm("Remove all your waypoints?", function() Run("AETHERWAY", "clear") end)
            end, "Removes every waypoint (asks first)." },
        })
    end

    AddBand(p, "NPCs on your maps", "AetherPathfinder")
    if Need(p, "AetherPathfinder") then
        local api = AetherPathfinder_API
        -- Find an NPC (Dec 16): search by name or job, nearest first, with directions
        AddButtons(p, {
            { "Find an NPC...", function() if AetherPathfinder_Find then AetherPathfinder_Find() end end,
              "Search every NPC on your maps by name or job (\"stable\", \"Jen'shan\", \"arrows\"), nearest first, and get directions there. Also: /pfm find, or click an NPC's icon on the world map." },
        })
        local function get(key) return api and api.Shown and api.Shown(key) end
        local function set(key, v) if api and api.SetShown then api.SetShown(key, v); api.Refresh() end end
        local items = {}
        for _, cat in ipairs(PFM_CATEGORIES) do
            local key = cat[1]
            items[#items + 1] = {
                label = cat[2],
                get = function() return get(key) end,
                set = function(v) set(key, v) end,
                tip = "Show " .. cat[2]:lower() .. " markers on the world map and minimap (this character).",
            }
        end
        AddCheckGrid(p, items)
        AddJump(p, "Your class's trainers, your professions' trainers and supplies, and weapon masters follow your character, on Your Character.")
        AddMore(p, "npcs", 7, function()
            local function setAll(v)
                for _, cat in ipairs(PFM_CATEGORIES) do set(cat[1], v) end
            end
            AddButtons(p, {
                { "Show All NPC Types", function() setAll(true) end, "Tick every kind of NPC." },
                { "Hide All NPC Types", function() setAll(false) end, "Untick every kind of NPC." },
            })
            local function opt(key) return type(AetherPathfinderDB) == "table" and AetherPathfinderDB[key] end
            local function setOpt(key) return function(v)
                if type(AetherPathfinderDB) == "table" then AetherPathfinderDB[key] = v end
                if api then api.Refresh() end
            end end
            AddCheck(p, "NPCs you haven't met yet (built-in list)", function() return opt("useSeed") end,
                setOpt("useSeed"), nil, nil, nil, "About 1,550 NPCs from QuestieDB, so markers show before you've met them.")
            AddCheck(p, "Show the other faction's NPCs", function() return opt("otherFaction") end,
                setOpt("otherFaction"), nil, nil, nil, "Also show Alliance NPCs (or Horde, if you're Alliance).")
            AddCheck(p, "Show NPC markers on the minimap", function() return opt("minimap") end,
                setOpt("minimap"), 0, nil, nil, "Shows nearby NPCs on your minimap.")
            AddCheck(p, "Skill needed on herbs and ore", function() return opt("nodeSkill") ~= false end,
                setOpt("nodeSkill"), nil, nil, nil,
                "Point at a herb or an ore vein, on the minimap or in the world, to see the skill it needs next to yours. Red: you can't gather it yet. Orange, gold, and green: it can give you a skill point, less often each time. Gray: no more points. Only for the gathering professions you have.")
            AddCheck(p, "Your trainers glow", function() return opt("trainerGlow") ~= false end,
                setOpt("trainerGlow"), nil, nil, nil,
                "A glow on both maps around your trainers: your class trainer in your class color, and your profession trainers in royal blue. When one has something for you, a recipe, a spell, or your profession's next rank, the glow slowly breathes, and pointing at the icon says what. For that, open each profession's window once, so Aether knows your recipes, and your class trainer's once for spells. Needs AetherLedger.")
        end)
        -- Your own arrow (Pathfinder 1.23.0, user Dec 27)
        AddCheck(p, "Lightning arrow for you on the minimap and world map",
            function() return type(AetherPathfinderDB) ~= "table" or AetherPathfinderDB.arrow ~= false end,
            function(v) if type(AetherPathfinderDB) == "table" then AetherPathfinderDB.arrow = v and true or false end end, nil, nil, nil,
            "A black arrow with lightning running around its edge, on top of the NPC icons so you can always see yourself. Off: the game's own arrow. In dungeons you may see the game's arrow either way.")
        AddSlider(p, "Seconds for the lightning to go around", 0.8, 3, 0.1,
            function() return type(AetherPathfinderDB) == "table" and AetherPathfinderDB.arrowLap or 1.3 end,
            function(v) if type(AetherPathfinderDB) == "table" then AetherPathfinderDB.arrowLap = v end end, " s",
            "Lower is faster.")
    end
    -- Dungeon maps (Ledger 1.27.0, user Dec 14: design D, path to a boss, learning)
    AddBand(p, "Dungeon maps", "AetherLedger")
    if Need(p, "AetherLedger") then
        local function on(key) return (AetherLedgerDB or {})[key] ~= false end
        AddCheck(p, "Show the dungeon's map when you open the map in a dungeon",
            function() return on("dungeonMap") end,
            function(v) Run("AETHERLEDGER", "dungeon map " .. (v and "on" or "off")) end, nil, nil, nil,
            "The real layout, the bosses numbered in the usual order, the entrance, and your quests there. Click a boss: gold arrows show the way from your last kill. Drawn so far: Wailing Caverns (more to come).")
        AddCheck(p, "Boss checklist under the quest tracker in dungeons",
            function() return on("bossList") end,
            function(v) Run("AETHERLEDGER", "dungeon list " .. (v and "on" or "off")) end, nil, nil, nil,
            "Every dungeon's bosses: the ones you've killed this run are checked and gray, the next one is in bold. Click one to see the way on the map.")
        AddCheck(p, "Learn where bosses are and which areas connect",
            function() return on("dungeonLearn") end,
            function(v) Run("AETHERLEDGER", "dungeon learn " .. (v and "on" or "off")) end, nil, nil, nil,
            "From your runs, on every character: the area each boss dies in, which areas lead to which, your kill order (it picks the next boss), and bosses missing from the list.")
        AddButtons(p, {
            { "Clear Dungeon Learning...", function()
                Confirm("Forget what your dungeon runs taught (boss areas, connections, kill order)?",
                    function() Run("AETHERLEDGER", "dungeon forget") end)
            end, "Forgets the boss areas, connections and kill order learned from your runs (asks first)." },
        })
    end
    AddDefaults(p, "Map & Waypoints", { "AetherCoords", "AetherPathfinder" }, nil, function()
        if IsLoaded("AetherCoords") then Run("AETHERCOORDS", "defaults") end
        if IsLoaded("AetherPathfinder") then Run("AETHERPATHFINDER", "defaults") end
        if IsLoaded("AetherLedger") and type(AetherLedgerDB) == "table" then
            AetherLedgerDB.dungeonMap, AetherLedgerDB.bossList, AetherLedgerDB.dungeonLearn = nil, nil, nil
            if AetherLedger_Dungeon then AetherLedger_Dungeon.Refresh() end
        end
    end)
end

-- ----- Quests & Mobs -----
local function InterestCheck(p, key, x, sameRow)
    AddCheck(p, INTEREST_LABEL[key],
        function() return AetherHub_Profile.Interest(key) end,
        function(v)
            AetherHub_Profile.SetInterest(key, v)
            if AetherLedger_API and AetherLedger_API.Refresh then AetherLedger_API.Refresh() end
            if v and key == "manageTracker" and AetherLedger_API and AetherLedger_API.SortTracker then
                AetherLedger_API.SortTracker()
            end
            if v and key == "trackerLook" and AetherLedger_TrackerLook then AetherLedger_TrackerLook.Install() end
        end, x, sameRow, nil, LEDGER_TIPS[key])
end

BUILDERS.Quests = function(p)
    local function api() return AetherLedger_API or {} end
    -- Lay the page out again when a live list (stops, class quests) needs more
    -- or less room than it was given; at most once a second, so a list that
    -- measures differently while hidden can't loop.
    local function Reflow(page)
        local now = GetTime and GetTime() or 0
        if not (page.name and AetherHub_RebuildPage) or now - (AetherHub_lastReflow or -10) < 1 then return end
        AetherHub_lastReflow = now
        C_Timer.After(0, function() AetherHub_RebuildPage(page.name) end)
    end
    -- Option A fold (Nov 30): the switches up front; your route, class and
    -- profession quests, professions and the details each fold away.
    AddBand(p, "Route", "AetherLedger")
    if Need(p, "AetherLedger") then
        AddCheck(p, "Suggest your next quest hub when this one is nearly done",
            function() return api().Suggesting and api().Suggesting() end,
            function(v) Run("AETHERLEDGER", v and "suggest on" or "suggest off") end, nil, nil, nil,
            "When your zone is used up, a small window offers a few plans (the fastest-leveling zones, any continent, travel not counted). Once you pick one, no more zone suggestions until it runs out.")
        AddCheck(p, "Number your quest stops on the map",
            function() return (AetherLedgerDB or {}).routeMarkers ~= false end,
            function(v) Run("AETHERLEDGER", "markers " .. (v and "on" or "off")) end, nil, nil, nil,
            "Gold numbers 1, 2, and 3 on the world map; hub 1 on your minimap too (on its edge when it's further away). Click one for directions.")
        AddButtons(p, {
            { "Show Route Now", function() if api().Check then api().Check() end end,
              "Plans right away and shows the route window, with the plans you can pick: the fastest-leveling zones on any continent (travel time not counted)." },
            { "Directions", function() if api().Directions then api().Directions() end end,
              "Brings back the directions window. Finished or ended ones are planned again from where you are. Also /ledger dir, or Directions on the quest tracker (until you end the trip)." },
        })
        AddJump(p, "Class and profession quests, rank reminders, and skinning spots follow your character, on Your Character.")
        AddMore(p, "route", nil, function()
            -- Your quest stops (Dec 4; was "the next three hubs" since Nov 28): every
            -- hub in your zone with quests at your level, in the order you pick
            -- (Nearest / Most quests). Go on any stop makes it your next one.
            -- The list stays put until Plan Again.
            local ROWS = 5                                  -- stops shown at most
            local orderBtns = {}
            local Fill
            -- Your plan (user, Dec 10: "the plan button doesn't seem to do
            -- anything"): which zone the stops follow, and Change Plan for
            -- the other zones (they used to be only in the route window).
            local PLAN_ROW = 26
            local function MapLabel(map)
                local info = map and C_Map and C_Map.GetMapInfo and C_Map.GetMapInfo(map)
                return info and info.name or "?"
            end
            local function PlanState()
                local plan = api().Plan and api().Plan()
                local route = api().Route and (api().Route())
                local opts = (route and route.options) or {}
                local open = AetherHub_planListOpen or (plan == nil and route ~= nil and route.needsPick and #opts > 0) or false
                local n = open and (#opts + (plan and 1 or 0)) or 0
                return plan, route, opts, open, n
            end
            local _, _, _, _, planN0 = PlanState()
            local planLine = p:CreateFontString(nil, "OVERLAY", "AetherFontHighlight")
            planLine:SetPoint("TOPLEFT", p, "TOPLEFT", 4, p.y - 6)
            planLine:SetPoint("RIGHT", p, "RIGHT", -130, 0)
            planLine:SetJustifyH("LEFT")
            local change = AetherButton(p)
            change:SetSize(112, 20)
            change:SetPoint("TOPRIGHT", p, "TOPRIGHT", -8, p.y - 2)
            Tip(change, "The zones you can make your plan: most leveling per hour first (travel not counted), any continent.")
            change:SetScript("OnClick", function()
                AetherHub_planListOpen = not select(4, PlanState())
                if p.name and AetherHub_RebuildPage then AetherHub_RebuildPage(p.name) end
            end)
            local planRows = {}
            for i = 1, planN0 do
                local row = CreateFrame("Frame", nil, p)
                row:SetPoint("TOPLEFT", p, "TOPLEFT", 16, p.y - 28 - (i - 1) * PLAN_ROW)
                row:SetPoint("RIGHT", p, "RIGHT", -8, 0)
                row:SetHeight(PLAN_ROW - 4)
                row.text = row:CreateFontString(nil, "OVERLAY", "AetherFontHighlightSmall")
                row.text:SetPoint("LEFT", row, "LEFT", 0, 0)
                row.text:SetPoint("RIGHT", row, "RIGHT", -70, 0)
                row.text:SetJustifyH("LEFT")
                if row.text.SetWordWrap then row.text:SetWordWrap(false) end
                row.go = AetherButton(row, nil, true)
                row.go:SetSize(60, 20)
                row.go:SetPoint("RIGHT", row, "RIGHT", 0, 0)
                row.go:SetScript("OnClick", function(self)
                    AetherHub_planListOpen = false
                    if self.map then
                        if api().PickPlan then api().PickPlan(self.map) end
                    elseif api().ClearPlan then
                        api().ClearPlan()
                    end
                    if p.name and AetherHub_RebuildPage then AetherHub_RebuildPage(p.name) end
                end)
                planRows[i] = row
            end
            local function FillPlan()
                local plan, route, opts, open, n = PlanState()
                if plan then
                    planLine:SetText("Your plan: |cffffb000" .. MapLabel(plan) .. "|r")
                elseif route and route.needsPick then
                    planLine:SetText((route.hereName and ("No suitable quests found in " .. route.hereName .. ". ") or "") .. "Pick a plan:")
                else
                    planLine:SetText("No plan: your stops follow the zone you're in.")
                end
                change:SetText(open and "Hide Plans" or (plan and "Change Plan" or "Pick a Plan"))
                change:SetShown(#opts > 0 or plan ~= nil)
                local P = AetherLedger_Planner
                local i = 0
                for _, o in ipairs(opts) do
                    i = i + 1
                    local row = planRows[i]
                    if row then
                        local words = (P and P.OptionText and P.OptionText(o)) or o.name
                        row.text:SetText((o.map == plan and "|cffffb000" or "") .. words .. (o.map == plan and "|r" or ""))
                        row.go.map = o.map
                        row.go:SetText(o.map == plan and "Yours" or "Pick")
                        row.go:SetEnabled(o.map ~= plan)
                        local tip = words .. ". Make this your plan to follow its quest stops."
                        if o.groupPerHour then
                            tip = tip .. string.format(" Group quests separately: about %.1f levels an hour.", o.groupPerHour)
                        end
                        Tip(row.go, tip)
                        row:Show()
                    end
                end
                if plan then
                    i = i + 1
                    local row = planRows[i]
                    if row then
                        row.text:SetText("No plan: your stops follow the zone you're in")
                        row.go.map = nil
                        row.go:SetText("Pick"); row.go:SetEnabled(true)
                        Tip(row.go, "Drop your plan: the quest stops follow the zone you're in again.")
                        row:Show()
                    end
                end
                for k = i + 1, #planRows do planRows[k]:Hide() end
                return n
            end
            p.y = p.y - 28 - planN0 * PLAN_ROW
            local label = p:CreateFontString(nil, "OVERLAY", "AetherFontHighlightSmall")
            label:SetPoint("TOPLEFT", p, "TOPLEFT", 4, p.y - 6)
            label:SetTextColor(0.59, 0.61, 0.67)
            label:SetText("Order:")
            local prevBtn
            for _, o in ipairs({ { "nearest", "Nearest" }, { "most", "Most Quests" } }) do
                local b = AetherButton(p)
                b:SetText(o[2])
                b:SetSize(math.max(80, b:GetFontString():GetStringWidth() + 24), 20)
                if prevBtn then b:SetPoint("LEFT", prevBtn, "RIGHT", 6, 0) else b:SetPoint("LEFT", label, "RIGHT", 8, 0) end
                b.mode = o[1]
                Tip(b, o[1] == "nearest" and "Closest stop first, then the closest from there."
                    or "The stop with the most quests at your level first.")
                b:SetScript("OnClick", function(self)
                    if api().SetOrder then Fill(api().SetOrder(self.mode)) end
                end)
                orderBtns[#orderBtns + 1] = b
                prevBtn = b
            end
            local function ShowOrder()
                local mode = api().Order and api().Order() or "nearest"
                for _, b in ipairs(orderBtns) do
                    local fs = b:GetFontString()
                    if b.mode == mode then fs:SetTextColor(1, 0.69, 0) else fs:SetTextColor(1, 1, 1) end
                end
            end
            p.y = p.y - 30
            local steps
            if AetherLedger_Planner and AetherLedger_Planner.NewSteps then
                steps = AetherLedger_Planner.NewSteps(p, false, function(row)
                    local go = AetherButton(row, nil, true)
                    go:SetSize(60, 22)
                    go:SetText("Go")
                    Tip(go, "Make this your next stop: waypoint on its main quest giver, plus step-by-step directions.")
                    go:SetScript("OnClick", function(self)
                        if api().GoStop then api().GoStop(self.stop or 1) end
                        if Fill and api().Route then Fill(api().Route()) end
                    end)
                    return go
                end, ROWS)
                steps:SetPoint("TOPLEFT", p, "TOPLEFT", 4, p.y - 4)
                steps:SetPoint("RIGHT", p, "RIGHT", -8, 0)
            end
            local empty = p:CreateFontString(nil, "OVERLAY", "AetherFontHighlight")
            empty:SetPoint("TOPLEFT", p, "TOPLEFT", 4, p.y - 6)
            empty:SetTextColor(0.7, 0.72, 0.78)
            -- Only the room the stops need (user, Dec 10: "a lot of empty
            -- space"): measured now, and the page is laid out again when
            -- the list grows or shrinks (Reflow).
            local function Need(route)
                local h = (steps and route and route[1]) and steps:SetRoute(route) or nil
                return math.ceil(h or 24) + 12
            end
            local reserved = Need(api().Route and (api().Route()) or nil)
            p.y = p.y - reserved
            local again = AetherButton(p)
            again:SetText("Plan Again")
            again:SetSize(math.max(90, again:GetFontString():GetStringWidth() + 24), 22)
            again:SetPoint("TOPLEFT", p, "TOPLEFT", 4, p.y)
            Tip(again, "Builds your quest stops again from where you are. Until you press this the list stays put: finished stops just drop off.")
            local est = p:CreateFontString(nil, "OVERLAY", "AetherFontHighlightSmall")
            est:SetPoint("RIGHT", p, "RIGHT", -12, 0)
            est:SetPoint("TOP", again, "TOP", 0, -5)
            est:SetTextColor(0.59, 0.61, 0.67)
            est:SetText("Levels are estimates")
            Fill = function(route)
                ShowOrder()
                if FillPlan() ~= planN0 then Reflow(p) end
                local has = route and route[1] ~= nil
                if steps then steps:SetShown(has) end
                local need = Need(has and route or nil)
                empty:SetShown(not has)
                empty:SetText("No quests for your level nearby right now.")
                if math.abs(need - reserved) > 4 then Reflow(p) end
            end
            again:SetScript("OnClick", function() Fill(api().PlanAgain and api().PlanAgain()) end)
            Track(p, { Refresh = function() Fill(api().Route and api().Route()) end })
            p.y = p.y - 30
        end, "Your route")
        AddMore(p, "special", nil, function()
            -- Class & profession quests (Nov 29, design "A"): one row each, with
            -- the profession in blue, the giver and place under it, and Go. They
            -- used to show only once, in the popup.
            local SPECIAL_ROWS, ROW_H = 4, 42
            local srows = {}
            for i = 1, SPECIAL_ROWS do
                local row = CreateFrame("Frame", nil, p)
                row:SetPoint("TOPLEFT", p, "TOPLEFT", 4, p.y - (i - 1) * ROW_H)
                row:SetPoint("RIGHT", p, "RIGHT", -8, 0)
                row:SetHeight(ROW_H)
                row.lv = row:CreateFontString(nil, "OVERLAY", "AetherFontHighlight")
                row.lv:SetPoint("TOPLEFT", row, "TOPLEFT", 0, -2)
                row.lv:SetTextColor(0.59, 0.61, 0.67)
                row.name = row:CreateFontString(nil, "OVERLAY", "AetherFontHighlight")
                row.name:SetPoint("TOPLEFT", row, "TOPLEFT", 30, -2)
                row.name:SetJustifyH("LEFT")
                row.where = row:CreateFontString(nil, "OVERLAY", "AetherFontHighlightSmall")
                row.where:SetPoint("TOPLEFT", row.name, "BOTTOMLEFT", 0, -5)
                row.where:SetTextColor(0.59, 0.61, 0.67)
                row.where:SetJustifyH("LEFT")
                row.go = AetherButton(row, nil, true)
                row.go:SetSize(60, 22)
                row.go:SetPoint("TOPRIGHT", row, "TOPRIGHT", 0, 0)
                row.go:SetText("Go")
                Tip(row.go, "Waypoint on the quest giver, plus step-by-step directions.")
                row.go:SetScript("OnClick", function() if row.id and api().GoQuest then api().GoQuest(row.id) end end)
                srows[i] = row
            end
            local snote = p:CreateFontString(nil, "OVERLAY", "AetherFontHighlightSmall")
            snote:SetPoint("TOPLEFT", p, "TOPLEFT", 4, p.y - 4)
            snote:SetPoint("RIGHT", p, "RIGHT", -8, 0)
            snote:SetJustifyH("LEFT")
            snote:SetTextColor(0.59, 0.61, 0.67)
            local y0 = p.y
            local made = math.min(#(api().Special and api().Special() or {}), SPECIAL_ROWS)   -- rows the page has room for
            Track(p, { Refresh = function()
                local list = api().Special and api().Special() or {}
                for i, row in ipairs(srows) do
                    local q = list[i]
                    row.id = q and q.id
                    row:SetShown(q ~= nil)
                    if q then
                        row.lv:SetText("[" .. q.level .. "]")
                        row.name:SetText("|cffffffff" .. q.name .. "|r  |cff4da6ff" .. q.what .. "|r")
                        row.where:SetText(q.giver .. ", " .. q.place .. (q.soon and ("  |cffffb000" .. q.soon .. "|r") or ""))
                    end
                end
                local shown = math.min(#list, SPECIAL_ROWS)
                snote:ClearAllPoints()
                snote:SetPoint("TOPLEFT", p, "TOPLEFT", 4, y0 - shown * ROW_H - 4)
                snote:SetPoint("RIGHT", p, "RIGHT", -8, 0)
                if #list == 0 then
                    snote:SetText("None open for you right now.")
                elseif #list > SPECIAL_ROWS then
                    snote:SetText("...and " .. (#list - SPECIAL_ROWS) .. " more (/ledger zones lists them all). Also in the route window (Show Route Now).")
                else
                    snote:SetText("Also in the route window (Show Route Now) and /ledger check.")
                end
                if shown ~= made then Reflow(p) end
            end })
            p.y = p.y - made * ROW_H - 24
        end, "Class & profession quests")

        AddBand(p, "Quest tracker", "AetherLedger")
        AddCheck(p, "Click a quest's icon in the tracker for directions",
            function() return (AetherLedgerDB or {}).turnInDirections ~= false end,
            function(v) Run("AETHERLEDGER", "turnin " .. (v and "on" or "off")) end, nil, nil, nil,
            "Click a quest's round icon: a finished quest gets a waypoint and directions to the NPC who takes it; one still in progress gets a waypoint to its area on your map.")
        AddCheck(p, "Suggest your Hearthstone in directions",
            function() return (AetherLedgerDB or {}).hearth ~= false end,
            function(v) Run("AETHERLEDGER", "hearth " .. (v and "on" or "off")) end, nil, nil, nil,
            "When hearthing to your inn would be faster, the directions offer it as a second route (Walk and fly | Hearthstone), even while the stone is cooling down: it says how long you'd wait.")
        AddCheck(p, "Show a quest's rewards when you point at it in the tracker",
            function() return (AetherLedgerDB or {}).rewardCard ~= false end,
            function(v) Run("AETHERLEDGER", "rewards " .. (v and "on" or "off")) end, nil, nil, nil,
            "A card beside the tracker: experience, money, the items you get or choose from, and how far the quest's chain goes.")
        AddCheck(p, "Offer quests to drop when your quest log is nearly full",
            function() return (AetherLedgerDB or {}).cleanupNearFull ~= false end,
            function(v) Run("AETHERLEDGER", "cleanup auto " .. (v and "on" or "off")) end, nil, nil, nil,
            "With 5 or fewer free slots left, the cleanup window opens by itself (once each time it fills up), if there's anything to drop.")
        AddButtons(p, {
            { "Clean Up Quest Log", function() if api().Cleanup then api().Cleanup() end end,
              "Gray quests, and green ones that lead nowhere, each with an Abandon button. Green ones still give some XP: your call." },
        })
        AddMore(p, "tracker", 10, function()
            AddCheck(p, "Show gates where your trip enters and leaves a zone",
                function() return (AetherLedgerDB or {}).gates ~= false end,
                function(v) Run("AETHERLEDGER", "gates " .. (v and "on" or "off")) end, nil, nil, nil,
                "While you follow directions, each zone's map has a stone gate where you come in and where you leave. Blue mist: a zone. Any other color: a capital. Point at a gate to see where it goes.")
            AddCheck(p, "Show small gates at every way out of a zone",
                function() return (AetherLedgerDB or {}).exits ~= false end,
                function(v) Run("AETHERLEDGER", "exits " .. (v and "on" or "off")) end, nil, nil, nil,
                "Trip or not, each zone's map shows the exits Ledger knows, small and dim. Point at one to see where it goes. A new one appears when you walk it. Zones with an open border between them have none.")
            -- Soloable dungeons (Ledger 1.26.0, user Dec 13, design B + C)
            AddCheck(p, "Tell me when a dungeon gets soloable",
                function() return (AetherLedgerDB or {}).soloDungeons ~= false end,
                function(v) Run("AETHERLEDGER", "solo " .. (v and "on" or "off")) end, nil, nil, nil,
                "When you level up into a dungeon you can likely do alone, a notice opens beside the tracker with your quests there. Those quests come back to the tracker with a blue \"solo\" tag.")
            AddSlider(p, "Soloable at this many levels above a dungeon's top level", 5, 25, 1,
                function() return (AetherLedger_Tracker and AetherLedger_Tracker.SoloMargin and AetherLedger_Tracker.SoloMargin()) or 15 end,
                function(v) Run("AETHERLEDGER", "solo margin " .. v) end, nil,
                "Lower it if your class solos well (or you're well geared); raise it if dungeons still feel tough. The Deadmines tops out at 26: at 15, it counts as soloable from level 41.")
            AddNote(p, "", function()
                local t = AetherLedger_Solo and AetherLedger_Solo.ListText and AetherLedger_Solo.ListText() or ""
                return "|cff4da6ffSoloable for you now:|r " .. t
            end, 2)
            AddButtons(p, {
                { "Show Again", function() Run("AETHERLEDGER", "solo show") end,
                  "Opens the soloable-dungeon notice again (the last one, or the highest dungeon you can solo)." },
            })
            InterestCheck(p, "manageTracker")
            InterestCheck(p, "trackerLook")
            AddCheck(p, "Show tooltips beside the meter, not in the corner",
                function() return (AetherLedgerDB or {}).tooltipSpot ~= false end,
                function(v)
                    if ((AetherLedgerDB or {}).tooltipSpot ~= false) ~= v then Run("AETHERLEDGER", "tooltip") end
                end, nil, nil, nil,
                "Tooltips open just left of the meter, above the XP bar, instead of in the corner.")
            AddButtons(p, {
                { "Sort Tracker Now", function() Run("AETHERLEDGER", "sort") end, "Sorts the quest tracker now." },
                { "Stop Directions", function() Run("AETHERLEDGER", "stop") end, "Ends the directions you're following." },
            })
        end)
    end

    AddBand(p, "Mob names", "AetherMarks")
    if Need(p, "AetherMarks") then
        local function db() return AetherMarksDB or {} end
        local function setter(key, command)
            return function(v) if (db()[key] and true or false) ~= v then Run("AETHERMARKS", command) end end
        end
        AddCheck(p, "Quest mobs: |cff8acff0blue|r name, |cffa335eepurple|r if named",
            function() return db().quest end, setter("quest", "quest"), nil, nil, nil,
            "Mobs you still need for a quest. Named quest mobs (\"Hogger slain: 0/1\") are purple. The mobs that drop a quest item are known from the start, and any other one is learned the first time it drops the item, for all your characters.")
        AddCheck(p, "Rare mobs: |cffff8000orange|r name",
            function() return db().rare end, setter("rare", "rare"), nil, nil, nil,
            "Rare mobs, on your target, focus, and tooltip, and with Rare Radar over their heads.")
        AddCheck(p, "Rare Radar: spot rares by their nameplates",
            function() return db().radar end, setter("radar", "radar"), nil, nil, nil,
            "Needs enemy nameplates on (V). Rares get a glowing beacon over their heads. Not in dungeons.")
        AddMore(p, "marks", 2, function()
            AddCheck(p, "Sound, screen flash, and alert when a rare appears",
                function() return db().rareSound end, setter("rareSound", "sound"), nil, nil, nil,
                "Once per rare per session.")
            AddSlider(p, "Other mobs' names with Rare Radar on", 0, 100, 10,
                function() return Pct(db().others or 1) end,
                function(v) Run("AETHERMARKS", "names " .. v) end, "%",
                "How visible ordinary mobs' names are with Rare Radar. 0 hides them.")
        end)
    end
    AddDefaults(p, "Quests & Mobs", { "AetherLedger", "AetherMarks" }, nil, function()
        if IsLoaded("AetherLedger") then Run("AETHERLEDGER", "defaults") end
        if IsLoaded("AetherMarks") then Run("AETHERMARKS", "defaults") end
        wipe(Interests())
    end)
    -- last on the page: it can run long, and nothing sits below it
    if IsLoaded("AetherLedger") then
        AddBand(p, "Details", "AetherLedger")
        AddMore(p, "details", nil, function()
            AddNote(p, "", function() return api().HubReport and api().HubReport() or "" end)
        end, "Training and skinning details")
    end
end

-- ----- Bags & Items -----
BUILDERS.Bags = function(p)
    AddBand(p, "Bags", "AetherPack")
    if Need(p, "AetherPack") then
        local function db() return AetherPackDB or {} end
        AddCheck(p, "Use AetherPack for your bags",
            function() return db().replace end,
            function(v) Run("AETHERPACK", "replace " .. (v and "on" or "off")) end, nil, nil, nil,
            "B and the bag buttons open AetherPack. When off, they open Blizzard's bags again and /pack opens AetherPack.")
        AddCheck(p, "Show free bag slots on the backpack",
            function() return db().backpackCount ~= false end,
            function(v) Run("AETHERPACK", "count " .. (v and "on" or "off")) end, nil, nil, nil,
            "A small number on your backpack button: green, gold when you're getting full, red when nearly full.")
        AddCheck(p, "Show a drop slot",
            function() return db().deposit ~= false end,
            function(v) Run("AETHERPACK", "deposit " .. (v and "on" or "off")) end, nil, nil, nil,
            "A slot at the end of your bags: drop an item on it and it goes into the first free space.")
        AddCheck(p, "Alt-click an item to lock it so it can't be sold",
            function() return db().locks ~= false end,
            function(v) Run("AETHERPACK", "lock " .. (v and "on" or "off")) end, nil, nil, nil,
            "Locked items get a gold padlock. At a vendor they can't be sold by a click, a drag, or Sell junk. Alt-click again to unlock.")
        AddCheck(p, "Mark soulbound, can't-use, locked, and special-bag items",
            function() return db().marks ~= false end,
            function(v) Run("AETHERPACK", "marks " .. (v and "on" or "off")) end, nil, nil, nil,
            "Soulbound: a thin blue line just inside the frame. Can't use: the art tinted red. Locked: a soft gold wash. In a special bag: a gold letter, top right (R reagent, S soul, A quiver or ammo pouch, H herb, E enchanting, and so on).")
        AddCheck(p, "Explain marks in tooltips (bags, map, quest tracker)",
            function() return db().markTips ~= false end,
            function(v)
                Run("AETHERPACK", "marktips " .. (v and "on" or "off"))
                -- the map's shields, the tracker's icons (Dec 8). Not "(not v) and false or nil": that's always nil (Dec 28)
                if v then HubDB().markTips = nil else HubDB().markTips = false end
            end, nil, nil, nil,
            "Hover a marked item, a zone's shield, or a quest's icon: a short line says what its colors and marks mean.")
        AddButtons(p, {
            { "Open Bags", function() Run("AETHERPACK", "") end, "Open or close the AetherPack bag window." },
            { "Tidy Bags", function() Run("AETHERPACK", "tidy") end, "Moves soul shards, ammo, and crafting reagents into free slots of the bags made for them (soul bags, quivers and ammo pouches, your reagent bag). Nothing else moves. The pack shows a Tidy button when there's something to move." },
            { "List Locked Items", function() Run("AETHERPACK", "locks") end, "Lists your locked items in chat." },
            { "Unlock All...", function()
                Confirm("Unlock every item you've locked?", function() Run("AETHERPACK", "unlockall") end)
            end, "Unlocks every item you've locked." },
        })
        AddNote(p, "To replace a bag, drop the new bag on the old one (bag bar or its window): its things move to your other bags first.")
        AddCheck(p, "Line up bag windows beside the pack",
            function() return db().bagLineup ~= false end,
            function(v) Run("AETHERPACK", "lineup " .. (v and "on" or "off")) end, nil, nil, nil,
            "The windows you open from the bag bar stack neatly beside AetherPack, in bag bar order, all the same width. Drag any of them to move them all. When off, each window stays wherever you drag it.")
        AddButtons(p, {
            { "Line Up Bag Windows", function() Run("AETHERPACK", "lineup") end,
                "Puts the bag windows back beside the pack after you've dragged them somewhere else." },
        })
        AddMore(p, "bags", 4, function()
            AddChoice(p, "Icons per row in bag windows",
                { { 4, "4" }, { 5, "5" }, { 6, "6" } },
                function() return db().bagCols or 5 end,
                function(v) Run("AETHERPACK", "bagcols " .. v) end,
                "How wide the windows you open from the bag bar are. Every one is the same width; a bigger bag is just taller.")
            AddChoice(p, "Pulse the drop slot's number",
                { { "item", "While Holding an Item" }, { "always", "Always" }, { "off", "Never" } },
                function() return db().depositPulse or "item" end,
                function(v) Run("AETHERPACK", "pulse " .. v) end,
                "When the free-slot number on that slot pulses.")
            AddSlider(p, "Icons per row", 6, 16, 1,
                function() return db().columns or 10 end,
                function(v) Run("AETHERPACK", "columns " .. v) end, "",
                "How wide the window is.")
            AddSlider(p, "Bag window size", 60, 150, 5,
                function() return Pct(db().scale or 1) end,
                function(v) Run("AETHERPACK", "scale " .. (v / 100)) end, "%",
                "Makes AetherPack's whole window bigger or smaller.")
        end)
    end
    AddBand(p, "Item details", "AetherItemID")
    if Need(p, "AetherItemID") then
        local function db() return AetherItemIDDB or {} end
        AddCheck(p, "Show item details when you hover an item",
            function() return db().enabled ~= false end,
            function(v) Run("AETHERITEMID", v and "on" or "off") end, nil, nil, nil,
            "In your bags and bank, the loot window, vendors, quest rewards, and your gear: quests that need the item (or \"safe to discard\"), professions that use it, soulbound, how many you have, and its vendor price.")
        AddNote(p, "Open each of your profession windows once so it learns your recipes.")
        AddMore(p, "itemid", 1, function()
            AddSlider(p, "Hover delay", 0.25, 3, 0.25,
                function() return db().delay or 1 end,
                function(v) Run("AETHERITEMID", "delay " .. v) end, "s",
                "How long to hover an item before its details open.")
        end)
        AddJump(p, "Your key stats in item tooltips start from your class, on Your Character.")
    end
    AddDefaults(p, "Bags & Items", { "AetherPack", "AetherItemID" }, nil, function()
        if IsLoaded("AetherPack") then Run("AETHERPACK", "defaults") end
        if IsLoaded("AetherItemID") then Run("AETHERITEMID", "reset") end
        HubDB().markTips = nil
    end)
end

-- ----- Window Look -----
BUILDERS.Look = function(p)
    local function db() return AetherSkinsDB or {} end
    -- the mist in every window's body (B3, user Dec 15 08:18-08:20)
    AddBand(p, "Every window")
    AddChoice(p, "Mist in the windows",
        { { "drift", "Drifting" }, { "still", "Still" }, { "off", "Off" } },
        function() return AetherHub_MistMode and AetherHub_MistMode() or "drift" end,
        function(v)
            HubDB().mist = (v ~= "drift") and v or nil
            if AetherHub_MistApply then AetherHub_MistApply() end
        end,
        "A faint cool haze in every solid window, Aether's and Blizzard's, flowing around the text. Drifting: it floats slowly right to left, only while a window is open. Still: the same haze, holding still. Off: plain dark windows.")
    AddBand(p, "Blizzard's windows", "AetherSkins")
    if Need(p, "AetherSkins") then
        AddCheck(p, "Restyle Blizzard's windows (needs a reload)",
            function() return db().windows ~= false end,
            function(v) Run("AETHERSKINS", "windows " .. (v and "on" or "off")); NeedReload() end, nil, nil, nil,
            "Character, Reputation, Friends, Talents, the world map, and the rest: the Aether frame, navy buttons, gold checks, and Aether gold.")
        AddNote(p, "List windows (macros, icons, quest log, friends, Group Finder) have a blue corner grip: drag it to see more, right-click it for normal size. Text never gets bigger.")
        AddButtons(p, {
            { "Reset Window Sizes...", function()
                Confirm("Put every window you resized back to its normal size?", function() Run("AETHERSKINS", "sizes") end)
            end, "Puts every window you resized back to its normal size (asks first)." },
        })
        AddNote(p, "A window that wasn't restyled: point at it and type /skins this.")
    end
    AddBand(p, "Minimap", "AetherSkins")
    if IsLoaded("AetherSkins") then
        AddCheck(p, "Restyle the minimap (needs a reload)",
            function() return db().minimap ~= false end,
            function(v) Run("AETHERSKINS", "minimap " .. (v and "on" or "off")); NeedReload() end, nil, nil, nil,
            "A ring of light (a thin gold ring when the glow is off), the sun or moon and the tracking button on the ring, and the zone and clock in a pill underneath.")
        AddCheck(p, "Glow around the minimap",
            function() return db().minimapGlow ~= false end,
            function(v) Run("AETHERSKINS", "glow " .. (v and "on" or "off")) end, nil, nil,
            function() return db().minimap ~= false end,
            "Makes the ring out of light, with a wide, see-through glow and rays streaming out of it: sunlight yellow and shimmering like heat by day, soft moonlight by night, warming and cooling at dawn and dusk. Off: a thin solid gold ring.")
        -- weather on the minimap (user, Dec 2 08:38)
        AddCheck(p, "Weather on the minimap",
            function() return db().minimapWeather ~= false end,
            function(v) Run("AETHERSKINS", "weather " .. (v and "on" or "off")) end, nil, nil,
            function() return db().minimap ~= false end,
            "Rain turns the ring steel blue with drops running down it and dripping off underneath; snow turns it frosty white with drifting flakes; a sandstorm turns it dusty amber with sand streaming past. A small badge joins the sun or moon. Stronger weather, stronger look.")
        -- the armor figure left of the pills (user, Dec 2-3)
        AddCheck(p, "Armor figure by the minimap",
            function() return db().armorFigure ~= false end,
            function(v) Run("AETHERSKINS", "armor " .. (v and "on" or "off")) end, nil, nil,
            function() return db().minimap ~= false end,
            "Your own race and sex, outlined in gray, in place of Blizzard's durability figure. A piece that needs repair burns: gold flames when it's damaged, red when it's broken. Your weapon stands beside it. A piece that just got worse flares up for a moment. Hover it for every piece's durability; click it to open your character. It shows only while something needs repair. /skins armor test shows some damage.")
        AddCheck(p, "Keep the armor figure up even when nothing needs repair",
            function() return db().armorAlways == true end,
            function(v) Run("AETHERSKINS", v and "armor always" or "armor damaged") end, nil, nil,
            function() return db().minimap ~= false and db().armorFigure ~= false end,
            "Off (the default): like Blizzard's, it appears only while a piece is damaged or broken. On: the gray figure stays up all the time.")
        -- the mail envelope's animations (user, Nov 30 08:59)
        AddCheck(p, "Animate new mail",
            function() return db().mailFly ~= false end,
            function(v) Run("AETHERSKINS", "mail fly " .. (v and "on" or "off")) end, nil, nil,
            function() return db().minimap ~= false end,
            "When new mail comes in (or you log in with unread mail), a gold envelope pops up above the middle of the screen and flies to its spot beside the zone pill, turning blue. Not after a /reload. Waits until combat ends.")
        AddCheck(p, "Mail reminder glow every 20 minutes",
            function() return db().mailRemind ~= false end,
            function(v) Run("AETHERSKINS", "mail remind " .. (v and "on" or "off")) end, nil, nil,
            function() return db().minimap ~= false end,
            "While you have unread mail, a soft gold glow sweeps in onto the envelope every 20 minutes, then fades. Waits until combat ends.")
        AddMore(p, "minimap", 2, function()
            -- lightning (user Dec 30 16:28)
            AddCheck(p, "Lightning in the rain clouds",
                function() return db().minimapLightning ~= false end,
                function(v) Run("AETHERSKINS", "lightning " .. (v and "on" or "off")) end, nil, nil,
                function() local d = db(); return d.minimap ~= false and d.minimapGlow ~= false and d.minimapWeather ~= false end,
                "While it rains, one of the storm clouds round the minimap flashes from inside every 10 to 25 seconds, the clouds near it catch the light, and often a bolt comes out of it. Type /skins rain to see it for 30 seconds.")
            AddChoice(p, "Sun or moon by the minimap",
                { { "auto", "Follow the Game" }, { "day", "Day" }, { "night", "Night" } },
                function() return AetherSkins_Light or "auto" end,
                function(v) Run("AETHERSKINS", v) end,
                "The sun or moon on the minimap ring follows the game's clock, or stays on day or night until you change it back.")
        end)
    end
    AddCheck(p, "AetherHub button on the minimap",
        function() return not HubDB().minimapHidden end,
        function(v) HubDB().minimapHidden = not v; UpdateMinimapButton() end, nil, nil, nil,
        "The Aether button on the edge of your minimap: left-click opens this window, right-click for shortcuts, drag to move it.")
    AddCheck(p, "Animate Bobby, the Aether mascot",
        function() return HubDB().wispBlink ~= false end,
        function(v) if v then HubDB().wispBlink = nil else HubDB().wispBlink = false end end, nil, nil, nil,
        "Bobby, the little flame spirit in the corner of this window, on your minimap button, and in the Legend, blinks every few seconds, bobs gently, and now and then glances aside, each on his own timing. Off: he holds still.")
    if IsLoaded("AetherSkins") then
        AddBand(p, "Underwater", "AetherSkins")
        AddCheck(p, "Show your breath as a bubble",
            function() return db().breath ~= false end,
            function(v) Run("AETHERSKINS", "breath " .. (v and "on" or "off")) end, nil, nil, nil,
            "You look up at the sun as you sink. The ring is the air you have left, with the time inside. Your bubbles thin out, a skull comes out of the dark, and it turns red when you're almost out. The number blinks in the last 10 seconds. Fatigue and Feign Death get an Aether bar in the same spot. It goes where Blizzard's bar is, so move or resize that in Edit Mode. Off: Blizzard's bar. /skins breath test shows it.")
        if AetherSkins_TooltipLook then
            AddBand(p, "Tooltips", "AetherSkins")
            AddCheck(p, "Tooltips in the Aether look",
                function() return AetherSkins_TooltipLook() end,
                function(v) Run("AETHERSKINS", "tooltip " .. (v and "on" or "off")) end, nil, nil, nil,
                "Navy tooltips with a blue edge, and a gold name for people and creatures (foes stay red).")
        end
    end
    AddDefaults(p, "Windows & Minimap", { "AetherSkins" }, { "minimapHidden", "minimapAngle", "mist" }, function()
        if IsLoaded("AetherSkins") then Run("AETHERSKINS", "defaults") end
        HubDB().minimapHidden = nil; UpdateMinimapButton()
        HubDB().wispBlink = nil
        HubDB().mist = nil; if AetherHub_MistApply then AetherHub_MistApply() end
    end)
end

-- ----- Help & Debug -----
-- Every addon's report in one place, with the output in a box you can copy
-- (chat can't be copied), and one button that builds a full report.
local REPORTS = {     -- label, addon, slash key, command, row
    { "Bars",         "AetherBars",       "AETHERBARS",       "debug",   "Report:" },
    { "Chat",         "AetherChat",       "AETHERCHAT",       "debug",   "Report:" },
    { "Marks",        "AetherMarks",      "AETHERMARKS",      "debug",   "Report:" },
    { "Pathfinder",   "AetherPathfinder", "AETHERPATHFINDER", "debug",   "Report:" },
    { "Skins",        "AetherSkins",      "AETHERSKINS",      "debug",   "Report:" },
    { "Ledger",       "AetherLedger",     "AETHERLEDGER",     "status",  "Report:" },
    { "Zones",        "AetherLedger",     "AETHERLEDGER",     "zones",   "Ledger:" },
    { "Tracker",      "AetherLedger",     "AETHERLEDGER",     "tracker", "Ledger:" },
    { "NPC Counts",   "AetherPathfinder", "AETHERPATHFINDER", "stats",   "Pathfinder:" },
    { "Flight Paths", "AetherPathfinder", "AETHERPATHFINDER", "flights", "Pathfinder:" },
}

-- Lines the addons print while we run their command are caught here too.
local capture
if DEFAULT_CHAT_FRAME and hooksecurefunc then
    hooksecurefunc(DEFAULT_CHAT_FRAME, "AddMessage", function(_, text)
        if capture and type(text) == "string" then capture[#capture + 1] = text end
    end)
end
local function Plain(text)            -- color codes and icons out: it's for pasting
    text = tostring(text or "")
    text = text:gsub("|c%x%x%x%x%x%x%x%x", ""):gsub("|r", ""):gsub("|T.-|t", ""):gsub("|A.-|a", "")
    text = text:gsub("|H.-|h(.-)|h", "%1")
    return text
end
local function Capture(fn)
    local lines = {}
    capture = lines
    local ok, err = pcall(fn)
    capture = nil
    if not ok then lines[#lines + 1] = "(error: " .. tostring(err) .. ")" end
    for i, t in ipairs(lines) do lines[i] = Plain(t) end
    return lines
end

local function MemoryLines()
    local out, total = {}, 0
    if collectgarbage then collectgarbage("collect") end
    if UpdateAddOnMemoryUsage then pcall(UpdateAddOnMemoryUsage) end
    local list = { "AetherHub" }
    for _, n in ipairs(ADDONS) do list[#list + 1] = n end
    for _, n in ipairs(list) do
        if IsLoaded(n) and GetAddOnMemoryUsage then
            local ok, kb = pcall(GetAddOnMemoryUsage, n)
            if ok and kb then
                total = total + kb
                out[#out + 1] = string.format("%-18s %6d KB", n, math.floor(kb + 0.5))
            end
        end
    end
    out[#out + 1] = string.format("%-18s %6d KB", "Total", math.floor(total + 0.5))
    return out
end

local function VersionLines()
    local out = { "AetherHub " .. Version("AetherHub") }
    for _, n in ipairs(ADDONS) do
        out[#out + 1] = n .. " " .. (IsLoaded(n) and Version(n) or "not loaded")
    end
    return out
end

-- Copy from: the pick survives a rebuild of the page (Save / Delete redo it).

-- ==========================================
-- LEGEND (user, Dec 8 15:44, look F1): every mark in the suite, with its
-- real picture and one line on what it means.
-- ==========================================
local LEG_MEDIA = "Interface\\AddOns\\AetherHub\\Media\\"
local function LegendRow(p, draw, text)
    local f = CreateFrame("Frame", nil, p)
    f:SetPoint("TOPLEFT", p, "TOPLEFT", 8, p.y)
    f:SetSize(34, 34)
    -- marks go on a layer above Bobby (he's his own little frame)
    f.top = CreateFrame("Frame", nil, f)
    f.top:SetAllPoints()
    f.top:SetFrameLevel((f:GetFrameLevel() or 1) + 3)
    local function T(layer, sub, file, r, g, b, a)
        local t = f.top:CreateTexture(nil, layer, nil, sub)
        if file then t:SetTexture(file) end
        if r then t:SetVertexColor(r, g, b, a or 1) end
        return t
    end
    local function Color(layer, sub, r, g, b, a)
        local t = f.top:CreateTexture(nil, layer, nil, sub)
        t:SetColorTexture(r, g, b, a or 1)
        return t
    end
    draw(f, T, Color)
    local fs = p:CreateFontString(nil, "OVERLAY", "AetherFontHighlight")
    fs:SetPoint("LEFT", f, "RIGHT", 14, 0)
    fs:SetPoint("RIGHT", p, "RIGHT", -8, 0)
    fs:SetJustifyH("LEFT")
    fs:SetText(text)
    p.legendRows = (p.legendRows or 0) + 1
    p.y = p.y - 42
end
-- a bag slot: Bobby on navy (Dec 8 16:11: he replaces the red question
-- mark, each on his own timing), with a frame of lines (outer color, inner
-- line color); tint: the can't-use red
local function Slot(f, T, Color, outer, inner, tint)
    local bg = f:CreateTexture(nil, "BACKGROUND")
    bg:SetAllPoints(); bg:SetColorTexture(0.063, 0.078, 0.125, 1)
    if AetherHub_MakeWisp then
        local w = AetherHub_MakeWisp(f, 30, true, true)
        w:SetPoint("CENTER")
        w:SetFrameLevel((f:GetFrameLevel() or 1) + 1)
        if tint then w.body:SetVertexColor(tint[1], tint[2], tint[3]) end
        f.bobby = w
    end
    local function Box(inset, r, g, b, a)
        for _, side in ipairs({ "TOP", "BOTTOM", "LEFT", "RIGHT" }) do
            local t = Color("OVERLAY", 6, r, g, b, a)
            if side == "TOP" or side == "BOTTOM" then
                t:SetPoint(side .. "LEFT", f, side .. "LEFT", inset, side == "TOP" and -inset or inset)
                t:SetPoint(side .. "RIGHT", f, side .. "RIGHT", -inset, side == "TOP" and -inset or inset); t:SetHeight(1)
            else
                t:SetPoint("TOP" .. side, f, "TOP" .. side, side == "LEFT" and inset or -inset, -inset)
                t:SetPoint("BOTTOM" .. side, f, "BOTTOM" .. side, side == "LEFT" and inset or -inset, inset); t:SetWidth(1)
            end
        end
    end
    Box(0, outer[1], outer[2], outer[3], 1)
    if inner then Box(1, 0.03, 0.04, 0.06, 1); Box(2, inner[1], inner[2], inner[3], 1) end
end
local SILVER, AETHER_BLUE = { 0.78, 0.8, 0.84 }, { 0.3, 0.65, 1 }
local function TrackerIcon(f, T, mark)
    local d = T("ARTWORK", 0, LEG_MEDIA .. "trk_disc", 0.043, 0.075, 0.137, 0.96); d:SetSize(26, 26); d:SetPoint("CENTER")
    local r = T("ARTWORK", 1, LEG_MEDIA .. "trk_ring", 1, 0.69, 0); r:SetSize(26, 26); r:SetPoint("CENTER")
    if mark == "?" then
        local q = f.top:CreateFontString(nil, "OVERLAY", "AetherFontNormal"); q:SetPoint("CENTER", 0.5, 0); q:SetText("?")
    else
        local m = T("OVERLAY", 2, LEG_MEDIA .. mark, mark == "trk_dots" and 1 or 1, mark == "trk_dots" and 1 or 0.69, mark == "trk_dots" and 1 or 0)
        m:SetSize(26, 26); m:SetPoint("CENTER")
    end
end

BUILDERS.Legend = function(p)
    AddBand(p, "Bags (AetherPack)")
    LegendRow(p, function(f, T, C) Slot(f, T, C, SILVER) end, "Silver frame: a plain item. |cff1eff00Green|r, |cff0070ddblue|r, and |cffa335eepurple|r frames: its quality.")
    LegendRow(p, function(f, T, C) Slot(f, T, C, SILVER, AETHER_BLUE) end, "|cff4da6ffBlue inner line:|r soulbound.")
    LegendRow(p, function(f, T, C) Slot(f, T, C, SILVER, nil, { 1, 0.35, 0.35 }) end, "|cffff5959Red tint:|r you can't use it yet.")
    LegendRow(p, function(f, T, C)
        Slot(f, T, C, SILVER)
        local w = C("OVERLAY", 1, 1, 0.69, 0, 0.22); w:SetAllPoints()
        local l = T("OVERLAY", 7, LEG_MEDIA .. "pack_lockbadge"); l:SetSize(14, 14); l:SetPoint("TOPLEFT", 1, -1)
    end, "|cffffb000Gold padlock and wash:|r locked, so it can't be sold. Alt-click to lock or unlock.")
    LegendRow(p, function(f, T, C)
        Slot(f, T, C, SILVER)
        local r = T("OVERLAY", 7, LEG_MEDIA .. "pack_rbadge"); r:SetSize(14, 14); r:SetPoint("TOPRIGHT", -1, -1)
    end, "|cffffb000R:|r it's in your reagent bag.")
    LegendRow(p, function(f, T, C)
        Slot(f, T, C, SILVER)
        local r = T("OVERLAY", 7, LEG_MEDIA .. "pack_badge_s"); r:SetSize(14, 14); r:SetPoint("TOPRIGHT", -1, -1)
    end, "|cffffb000Other letters:|r the special bag it's in. |cffffb000S|r soul bag, |cffffb000A|r quiver or ammo pouch, |cffffb000H|r herb bag, |cffffb000E|r enchanting bag, |cffffb000M|r mining bag, |cffffb000T|r engineering toolbox, |cffffb000L|r leatherworking bag, |cffffb000J|r gem bag, and |cffffb000I|r inscription bag.")
    LegendRow(p, function(f, T, C)
        Slot(f, T, C, SILVER)
        local k = T("OVERLAY", 7, LEG_MEDIA .. "pack_knownbadge"); k:SetSize(14, 14); k:SetPoint("TOPRIGHT", -1, -1)
    end, "|cffaab0bbCheck:|r a recipe or book you already know.")
    LegendRow(p, function(f, T, C)
        Slot(f, T, C, SILVER)
        local n = f.top:CreateFontString(nil, "OVERLAY", "AetherFontHighlightSmall"); n:SetPoint("BOTTOMRIGHT", -2, 2)
        local file, size = n:GetFont(); if file then pcall(n.SetFont, n, file, size, "OUTLINE") end
        n:SetText("|cffff5959125|r")
    end, "|cffff5959Red number:|r the skill you need to learn that recipe.")

    AddBand(p, "Maps (AetherCoords)")
    local side = UnitFactionGroup and UnitFactionGroup("player") == "Horde" and "h" or "a"
    for _, a in ipairs({ { "gray", "|cff9d9d9dGray flag:|r a zone you've outleveled (it only shows while you have quests there)." }, { "green", "|cff1eff00Green flag:|r a zone in your level range." },
                         { "gold", "|cffffb000Gold flag:|r a zone that starts 1-4 levels above you." }, { "red", "|cffff5959Red flag:|r a zone that starts 5 or more levels above you." } }) do
        LegendRow(p, function(f, T)
            local t = T("ARTWORK", 0, LEG_MEDIA .. "zm_shield_" .. side .. "_" .. a[1])
            t:SetTexCoord(0, 112 / 128, 0, 126 / 128); t:SetSize(36, 40.5); t:SetPoint("CENTER")
        end, a[2])
    end
    for _, a in ipairs({ { "?", 1, 0.69, 0, "|cffffb000Gold ?:|r something to hand in there. It comes first; hover for everything else. (A city's flag is plain.)" },
                         { "!", 1, 0.69, 0, "|cffffb000Gold !:|r quests to pick up there, within 2 levels of yours." },
                         { "?", 40 / 255, 215 / 255, 85 / 255, "|cff28d755Green ?:|r only quests in progress there." },
                         { "", 1, 1, 1, "Blank shield: no quests for you there. Hover it to see when they open." } }) do
        LegendRow(p, function(f, T)
            local t = T("ARTWORK", 0, LEG_MEDIA .. "zm_shield_" .. side .. "_city")
            t:SetTexCoord(0, 112 / 128, 0, 126 / 128); t:SetSize(36, 40.5); t:SetPoint("CENTER")
            local m = f.top:CreateFontString(nil, "OVERLAY", "AetherFontHighlight")
            local file = m:GetFont(); if file then pcall(m.SetFont, m, file, 12, "OUTLINE") end
            m:SetPoint("CENTER", f, "CENTER", 0, 4.5); m:SetTextColor(a[2], a[3], a[4]); m:SetText(a[1])
        end, a[5])
    end

    AddBand(p, "Quest tracker (AetherLedger)")
    LegendRow(p, function(f, T) TrackerIcon(f, T, "trk_dots") end, "Dots: in progress. Click for directions to the quest's area.")
    LegendRow(p, function(f, T) TrackerIcon(f, T, "?") end, "|cffffb000?:|r ready to turn in. Click for directions to the turn-in.")
    LegendRow(p, function(f, T) TrackerIcon(f, T, "trk_check") end, "Check: ready, and you turn it in in another zone.")
    LegendRow(p, function(f, T)
        local g = T("BACKGROUND", 0, LEG_MEDIA .. "trk_disc", 1, 0.69, 0, 0.35); g:SetSize(34, 34); g:SetPoint("CENTER"); g:SetBlendMode("ADD")
        TrackerIcon(f, T, "trk_dots")
    end, "Gold glow: the quest you're following.")
    for _, a in ipairs({ { "gate_eyes", "Stone gate on a zone's map: your trip comes into the zone there, or leaves it. Hover it to see which. A small, dim one is another way out of the zone." },
                         { "gate_undercity", "Mist of another color: the gate to a capital. Each has its own (this one's Undercity)." } }) do
        LegendRow(p, function(f, T)                       -- one frame of the animation, eyes open
            local t = T("ARTWORK", 0, LEG_MEDIA .. a[1])
            t:SetTexCoord(0, 1 / 8, 5 / 16, 6 / 16); t:SetSize(36, 36); t:SetPoint("CENTER")
        end, a[2])
    end

    AddBand(p, "Unit frames (AetherFrames)")
    for _, a in ipairs({ { "friendly", "Waving hand by your target's name: friendly." }, { "neutral", "Scales: neutral. It won't attack first." }, { "hostile", "Crossed swords: hostile." } }) do
        LegendRow(p, function(f, T) local t = T("ARTWORK", 0, LEG_MEDIA .. "mood_" .. a[1]); t:SetSize(28, 28); t:SetPoint("CENTER") end, a[2])
    end
    LegendRow(p, function(f, T)
        for i, c in ipairs({ { 0.73, 0.41, 1 }, { 0.54, 0.81, 0.94 }, { 1, 0.5, 0 } }) do
            local t = f.top:CreateTexture(nil, "ARTWORK"); t:SetColorTexture(c[1], c[2], c[3], 1); t:SetSize(8, 8); t:SetPoint("CENTER", (i - 2) * 11, 0)
        end
    end, "Its name: |cffba69ffpurple|r is a one-of-a-kind quest mob, |cff8acff0blue|r a quest mob, |cffff8000orange|r a rare, and white any other.")
    LegendRow(p, function(f, T)
        for i, file in ipairs({ "mm_sword_x_gold", "mm_sword_x_silver" }) do
            local t = T("ARTWORK", i, LEG_MEDIA .. file)
            local c = (i == 2) and 9 or 0
            local r, col = math.floor(c / 5), c % 5
            t:SetTexCoord(col * 200 / 1024, (col + 1) * 200 / 1024, r * 200 / 1024, (r + 1) * 200 / 1024)
            t:SetSize(40, 40); t:SetPoint("CENTER", 0, -2)
        end
    end, "Burning swords by your portrait: you're flagged for PvP. The number is the time left; none means you stay flagged (PvP on, or a PvP zone).")
    AddNote(p, "|cff9aa0aaHover any of these in the game for the same explanation (Bags & Items: \"Explain marks in tooltips\").|r")
end

BUILDERS.Debug = function(p)
    local box   -- the output box, made below
    local function Show(title, lines)
        local text = "== " .. title .. " ==\n" .. table.concat(lines, "\n")
        box:SetText(text)
        box:SetCursorPosition(0)
        box.scroll:SetVerticalScroll(0)
    end
    local function RunOne(d)
        if not IsLoaded(d[2]) then Show(d[1], { d[2] .. " isn't loaded." }); return end
        Show(d[2] .. " " .. d[4], Capture(function() Run(d[3], d[4]) end))
    end

    -- Option A fold (Nov 30): errors and your setups first; the reports,
    -- memory, window dump and learned data fold under Developer tools.
    AddBand(p, "Errors", "All addons")
    AddNote(p, "", function()
        local n = AetherHub_Errors and AetherHub_Errors.Count() or 0
        if n == 0 then return "No errors caught. Aether records its own errors quietly, nothing pops up." end
        return n .. (n == 1 and " error" or " errors") .. " caught. Show Error Report lists them, ready to copy into a message."
    end)
    AddButtons(p, {
        { "Show Error Report", function() Show("Error report", AetherHub_Errors and AetherHub_Errors.Lines(true) or {}) end,
          "Lists the errors and blocked actions Aether caught, newest first, ready to copy. Clears the count on this tab." },
        { "Clear Errors...", function()
            Confirm("Forget the errors Aether caught?", function() if AetherHub_Errors then AetherHub_Errors.Clear() end end)
        end, "Forgets the caught errors (asks first)." },
    })

    -- Settings from another character (user, Nov 28); saved setups (Nov 30).
    AddBand(p, "Your setups", "AetherHub")
    local C = AetherHub_Copy
    C.Take()     -- so this character is in the lists right away
    local function Redo() if C_Timer then C_Timer.After(0, function() AetherHub_RebuildPage("Debug") end) end end
    local function SaveSetup()
        I.AskName("Name this setup (settings, key bindings, Edit Mode layout):", C.DefaultName(), function(words)
            local name = C.Clean(words)
            if name == "" then return end
            local function Do()
                local key = C.Save(name)
                if key then
                    copyFromSel = key
                    print(PREFIX .. 'setup saved as "' .. name .. '". Any character can copy it from Help & Debug.')
                end
                Redo()
            end
            if C.Exists(name) then Confirm('Replace the saved setup "' .. name .. '" with your settings as they are now?', Do)
            else Do() end
        end)
    end
    local saveBtn = { "Save This Setup...", SaveSetup,
        "Saves a named copy of this character's Aether settings, key bindings, and Edit Mode layout (asks for a name). Any character can copy it later; it stays as it is until you save over it or delete it." }
    local others = C.List(false)
    if #others == 0 then
        AddNote(p, "|cff888888No other characters or saved setups yet. A character shows up here after it logs in once.|r")
        AddButtons(p, { saveBtn })
    else
        local function Has(key) for _, o in ipairs(others) do if o[1] == key then return true end end end
        if not Has(copyFromSel) then copyFromSel = C.Default() or others[1][1] end
        local function LabelOf(key, list)
            for _, o in ipairs(list) do if o[1] == key then return o[2] end end
            return "None"
        end
        AddDropdown(p, "Copy from:", function() return C.List(false) end,
            function() return copyFromSel end,
            function(v)
                local was = C.IsSaved(copyFromSel)
                copyFromSel = v
                if C.IsSaved(v) ~= was then Redo() end   -- Delete Saved Setup... comes and goes
            end,
            function() return LabelOf(copyFromSel, C.List(false)) end,
            "The character or saved setup whose Aether settings you want here.")
        local row = {
            { "Copy Settings...", function()
                Confirm(C.Ask(copyFromSel),
                    function() C.Start(copyFromSel) end)
            end, "Copies every Aether setting, the key bindings, and the Edit Mode layout (bar sizes and places) from that character or saved setup (asks first; type /reload to finish). A layout this account doesn't have opens as text to import. Waypoints, learned NPCs and quests, and your tracker pins stay as they are." },
            saveBtn,
        }
        if C.IsSaved(copyFromSel) then
            row[#row + 1] = { "Delete Saved Setup...", function()
                Confirm("Delete " .. C.Who(copyFromSel) .. "? Characters keep the settings they have.", function()
                    C.Delete(copyFromSel); copyFromSel = nil; Redo()
                end)
            end, "Removes the saved setup picked in Copy from (asks first). No character's settings change." }
        end
        AddButtons(p, row)
    end
    local hasAether = AetherHub_Defaults_API.HasAetherEditMode()
    AddMore(p, "setups", hasAether and 4 or 3, function()
        AddDropdown(p, "New characters start with:", function()
                local list = { { false, "Their own (no copy)" } }
                for _, o in ipairs(AetherHub_Copy.List(true)) do list[#list + 1] = o end
                return list
            end,
            function() return AetherHub_Copy.GetNewFrom() or false end,
            function(v) AetherHub_Copy.SetNewFrom(v or nil) end,
            function()
                local key = AetherHub_Copy.GetNewFrom()
                if not key then return "Their own (no copy)" end
                for _, o in ipairs(AetherHub_Copy.List(true)) do if o[1] == key then return o[2] end end
                return key
            end,
            "A brand-new character copies the Aether settings of the character or saved setup picked here the first time it logs in.")
        AddNote(p, "Edit Mode and key bindings are Blizzard's: use an Account layout in Edit Mode, and untick Character Specific Key Bindings.")

        AddNote(p, "Restore puts every Aether setting back to how Aether starts. Class and profession choices, learned data, and waypoints stay.")
        local defButtons = {
            { "Restore Aether Default Settings...", function()
                Confirm("Put every Aether setting back to the Aether defaults? You'll type /reload to finish. Learned data, waypoints, and class and profession choices stay.",
                    function() AetherHub_Defaults_API.Restore() end)
            end, "Every Aether addon back to how Aether starts (asks first; type /reload to finish)." },
        }
        if AetherHub_Defaults_API.HasAetherEditMode() then
            defButtons[#defButtons + 1] = { "Show Aether Edit Mode Layout", function() AetherHub_Defaults_API.ShowAether() end,
                "The Aether action bar and chat layout, to import in Blizzard's Edit Mode." }
        end
        defButtons[#defButtons + 1] = { "Show My Edit Mode Layout", function() AetherHub_Defaults_API.ShowMine() end,
            "Your own Edit Mode layout as text, to copy and share." }
        AddButtons(p, defButtons)

    end)

    AddBand(p, "Versions")
    local names = { "AetherHub" }
    for _, n in ipairs(ADDONS) do names[#names + 1] = n end
    local half = math.ceil(#names / 2)
    for i, n in ipairs(names) do
        local col, row = (i <= half) and 0 or 1, (i <= half) and (i - 1) or (i - half - 1)
        local a = p:CreateFontString(nil, "OVERLAY", "AetherFontHighlight")
        a:SetPoint("TOPLEFT", p, "TOPLEFT", 6 + col * 210, p.y - row * 18)
        a:SetText(n)
        local v = p:CreateFontString(nil, "OVERLAY", "AetherFontHighlight")
        v:SetPoint("TOPRIGHT", p, "TOPLEFT", 6 + col * 210 + 190, p.y - row * 18)
        v:SetText(IsLoaded(n) and ("|cffffb000" .. Version(n) .. "|r") or "|cff888888not loaded|r")
    end
    p.y = p.y - half * 18 - 8

    -- Dec 8 (E): the developer tools only while "Show developer tools" is on
    if HubDB().devTools then
    AddBand(p, "Developer tools")
    AddMore(p, "dev", nil, function()
        if IsLoaded("AetherPathfinder") then
            AddNote(p, "", function()
                local total, maps = 0, 0
                local db = AetherPathfinderDB
                if type(db) == "table" and type(db.npcs) == "table" then
                    for _, list in pairs(db.npcs) do
                        maps = maps + 1
                        for _ in pairs(list) do total = total + 1 end
                    end
                end
                return "NPCs: " .. total .. " learned across " .. maps .. " maps (every NPC you talk to is added)."
            end)
            AddButtons(p, {
                { "Clear NPCs in This Zone...", function()
                    Confirm("Forget every NPC AetherPathfinder learned in this zone?", function()
                        Run("AETHERPATHFINDER", "clearzone")
                    end)
                end, "Forgets the NPCs it learned in the zone you're in (asks first)." },
                { "Clear All Learned NPCs...", function()
                    Confirm("Forget every NPC AetherPathfinder has learned?", function()
                        Run("AETHERPATHFINDER", "reset")
                    end)
                end, "Forgets every learned NPC; built-in ones stay (asks first)." },
            })
        end
        if IsLoaded("AetherLedger") then
            AddNote(p, "", function()
                return "Quests: " .. (AetherLedger_Learn and AetherLedger_Learn.Summary() or "")
            end)
            AddCheck(p, "Say in chat when a new quest is learned",
                function() return (AetherLedgerDB or {}).learnNotice ~= false end,
                function(v) Run("AETHERLEDGER", "learnchat " .. (v and "on" or "off")) end, nil, nil, nil,
                "\"AetherLedger learned a new quest: ...\" the first time any of your characters learns one.")
            AddButtons(p, {
                { "Clear Learned Quests...", function()
                    Confirm("Forget every quest AetherLedger has learned, for all your characters?", function()
                        Run("AETHERLEDGER", "clearlearned")
                    end)
                end, "Forgets the quests your characters taught Ledger; its built-in quest data stays (asks first)." },
            })
        end
        if IsLoaded("AetherItemID") then
            AddNote(p, "", function()
                local n = 0
                local db = AetherItemIDDB
                local key = (UnitName("player") or "?") .. "-" .. (GetRealmName and GetRealmName() or "")
                local mine = type(db) == "table" and type(db.known) == "table" and (db.known[key] or db.known[UnitName("player") or "?"])
                for _ in pairs(type(mine) == "table" and mine or {}) do n = n + 1 end
                return "Recipes: " .. n .. " learned for this character (open each profession window once)."
            end)
            AddButtons(p, {
                { "Clear Learned Recipes...", function()
                    Confirm("Forget the recipes AetherItemID learned from your profession windows?", function() Run("AETHERITEMID", "reset recipes") end)
                end, "Forgets learned recipes; open your profession windows to learn them again (asks first)." },
            })
        end

        for _, row in ipairs({ "Report:", "Ledger:", "Pathfinder:" }) do
            local list = {}
            for _, d in ipairs(REPORTS) do
                if d[5] == row then
                    list[#list + 1] = { d[1], function() RunOne(d) end, "Runs /" .. d[4] .. " for " .. d[2] .. " and shows what it says below." }
                end
            end
            AddRowButtons(p, row, list)
        end
        AddButtons(p, {
            { "Check Memory", function() Show("Memory", MemoryLines()) end,
              "Cleans up first, then shows how much memory each Aether addon really uses." },
            { "Show Window Dump", function()
                local t = AetherSkinsDB and AetherSkinsDB.lastTree
                if t then Show("Window dump: " .. tostring(t.name), t.lines)
                else Show("Window dump", { "Nothing saved yet. Point at a Blizzard window and type /skins tree, then click this again." }) end
            end, "Shows the window structure /skins tree saved (point at a window and type /skins tree first)." },
            { "Play Mail Fly-In", function() Run("AETHERSKINS", "mail fly") end, "Plays the new-mail fly-in now, to see it." },
            { "Play Mail Reminder", function() Run("AETHERSKINS", "mail glow") end, "Plays the 20-minute reminder glow now, to see it." },
        })
        if IsLoaded("AetherItemID") then
            AddCheck(p, "Explain item checks in chat while hovering (ItemID)",
                function() return AetherItemID_Debugging end,
                function(v) if (AetherItemID_Debugging and true or false) ~= v then Run("AETHERITEMID", "debug") end end, nil, nil, nil,
                "While on, hovering an item prints what AetherItemID detects. Turns off when you reload.")
        end
        AddNote(p, "Window dump: point at a window, type /skins tree, then Show Window Dump.")
    end, "Reports, memory, window dump, learned data")
    end

    AddBand(p, "Output")
    AddNote(p, "Click in the box, press Ctrl+A, then Ctrl+C to copy.")
    local frame = CreateFrame("Frame", nil, p, "BackdropTemplate")
    frame:SetPoint("TOPLEFT", p, "TOPLEFT", 4, p.y)
    frame:SetPoint("RIGHT", p, "RIGHT", -4, 0)
    frame:SetHeight(190)
    if frame.SetBackdrop then
        frame:SetBackdrop({ bgFile = "Interface\\Buttons\\WHITE8x8", edgeFile = "Interface\\Buttons\\WHITE8x8", edgeSize = 1 })
        frame:SetBackdropColor(0.03, 0.045, 0.085, 1)
        frame:SetBackdropBorderColor(0.3, 0.65, 1, 0.8)
    end
    if AetherHub_Round then AetherHub_Round(frame, 5) end
    local scroll = CreateFrame("ScrollFrame", nil, frame)
    scroll:SetPoint("TOPLEFT", 6, -6)
    scroll:SetPoint("BOTTOMRIGHT", -6, 6)
    box = CreateFrame("EditBox", nil, scroll)
    box:SetMultiLine(true)
    box:SetAutoFocus(false)
    box:SetFontObject("AetherFontHighlightSmall")
    box:SetWidth(PAGE_W - 24)
    box:SetText("Pick a report above, or Copy Full Report.")
    box:SetScript("OnEscapePressed", function(self) self:ClearFocus() end)
    box:SetScript("OnTextChanged", function() scroll:UpdateScrollChildRect() end)
    scroll:SetScrollChild(box)
    scroll:EnableMouseWheel(true)
    scroll:SetScript("OnMouseWheel", function(self, delta)
        local range = self:GetVerticalScrollRange() or 0
        self:SetVerticalScroll(math.max(0, math.min(range, self:GetVerticalScroll() - delta * 30)))
    end)
    frame:EnableMouse(true)
    frame:SetScript("OnMouseDown", function() box:SetFocus() end)
    box.scroll = scroll
    p.debugBox = box
    p.y = p.y - 198

    AddButtons(p, {
        { "Copy Full Report", function()
            local all = {}
            local function Add(title, lines)
                all[#all + 1] = "== " .. title .. " =="
                for _, l in ipairs(lines) do all[#all + 1] = l end
                all[#all + 1] = ""
            end
            local who = (UnitName and UnitName("player") or "?") .. ", level " .. (UnitLevel and UnitLevel("player") or "?")
            Add("Aether report", { (date and date("%Y-%m-%d %H:%M") or "") .. "  " .. who })
            Add("Versions", VersionLines())
            Add("Memory", MemoryLines())
            for _, d in ipairs(REPORTS) do
                if IsLoaded(d[2]) then Add(d[2] .. " " .. d[4], Capture(function() Run(d[3], d[4]) end)) end
            end
            local t = AetherSkinsDB and AetherSkinsDB.lastTree
            if t then Add("Window dump: " .. tostring(t.name), t.lines) end
            box:SetText(table.concat(all, "\n"))
            box:SetCursorPosition(0)
            scroll:SetVerticalScroll(0)
            box:SetFocus()
            box:HighlightText()
        end, "Versions, memory, and every report above in one go, selected and ready to copy (Ctrl+C)." },
        { "Clear", function() box:SetText("") end, "Empties the box." },
    })
    AddCheck(p, "Show developer tools",
        function() return HubDB().devTools end,
        function(v) HubDB().devTools = v or nil; if AetherHub_RebuildPage then AetherHub_RebuildPage("Debug") end end, nil, nil, nil,
        "Reports, memory, window dumps, clearing learned NPCs, quests, and recipes, and the mail animation tests. Off keeps this page short; turn it on when I ask you for a report or a window dump.")
end
