-- AetherHub: the starting settings for a fresh install of Aether, taken
-- from Soup's own setup (2026-11-29). tools/gen_hub_defaults.py; don't edit by hand.
-- Used only for an addon that has no saved settings yet; Hub > Help & Debug
-- > Restore Aether Default Settings... puts them back. Class and profession
-- choices and anything the addons set up themselves are left out.
AetherHub_Defaults = {
    from = "Soup",
    screen = { 1706.67, 960 },   -- UI units (UIParent) of the screen they came from
    -- Blizzard Edit Mode layout (export string) for the first-run popup; nil
    -- until it's been captured (AetherHubDB.editModeExport, Hub 1.17.0+).
    editMode = nil,
    editModeName = nil,
    data = {
        ["AetherBars"] = {
            ["align"] = {
                ["BagsBar"] = { 871, 8.28 },
                ["MainActionBar"] = { 353.8, 9.7 },
                ["MicroMenu"] = { 1079.4, 5.7 },
                ["MultiBarBottomLeft"] = { 353.8, 57.7 },
                ["MultiBarBottomRight"] = { 815.4, 57.7 },
                ["PetActionBar"] = { 353.8, 105.7 },
            },
            ["alignCenter"] = true,
            ["alpha"] = 1,
            ["combat"] = true,
            ["edgeAlpha"] = 0,
            ["hideArt"] = true,
            ["hideMacro"] = true,
            ["mouseover"] = true,
            ["readyGlow"] = true,
            ["size"] = "all",
            ["trim"] = true,
            ["xp"] = {
                ["bottom"] = 114.33,
                ["h"] = 9.67,
                ["left"] = 685.01,
                ["w"] = 583.34,
            },
        },
        ["AetherChat"] = {
            ["copyButton"] = true,
            ["fit"] = true,
            ["hideButtons"] = true,
            ["slimEdit"] = true,
            ["trim"] = true,
        },
        ["AetherCoords"] = {
            ["decimals"] = 1,
            ["minimap"] = true,
            ["popup"] = true,
        },
        ["AetherFrames"] = {
            ["aggroFade"] = true,
            ["alpha"] = 0.5,
            ["buffs"] = true,
            ["centered"] = true,
            ["classGlow"] = true,
            ["combatAlpha"] = 0.2,
            ["enabled"] = true,
            ["fade20"] = true,
            ["fadeFaces"] = false,
            ["hitGlow"] = true,
            ["hitNumbers"] = false,
            ["levelGlow"] = true,
            ["locked"] = true,
            ["myBuffs"] = false,
            ["party"] = true,
            ["portrait3d"] = true,
            ["portraitTune"] = {
                ["all"] = {
                    ["x"] = 0,
                    ["y"] = -2,
                    ["zoom"] = 1.3,
                },
                ["player"] = {
                    ["x"] = 6,
                    ["y"] = 2,
                    ["zoom"] = 1.8,
                },
            },
            ["pos"] = {
                ["party"] = { 22, 919 },
                ["pet"] = { 703.68, 235.41 },
                ["player"] = { 648.68, 339.05 },
                ["target"] = { 976.43, 339.05 },
                ["tot"] = { 976.43, 235.41 },
            },
            ["scale"] = 0.9,
            ["threat"] = true,
            ["tot"] = true,
        },
        ["AetherHub"] = {
            ["minimapAngle"] = 239.14,
            ["panels"] = {
                ["opacityInCombat"] = 0.8,
                ["opacityOutCombat"] = 0.2,
            },
            ["size"] = { 741, 754 },
        },
        ["AetherItemID"] = {
            ["delay"] = 0.5,
            ["enabled"] = true,
        },
        ["AetherLedger"] = {
            ["suggest"] = true,
        },
        ["AetherMarks"] = {
            ["others"] = 1,
            ["quest"] = true,
            ["radar"] = true,
            ["radarDistance"] = "45.000000",
            ["rare"] = true,
            ["rareSound"] = true,
        },
        ["AetherMeter"] = {
            ["combinedH"] = 170,
            ["combinedW"] = 401,
            ["dock"] = true,
            ["locked"] = false,
            ["metrics"] = "dps",
            ["opacityInCombat"] = 0.8,
            ["opacityOutCombat"] = 0.2,
            ["positions"] = {
                ["hps"] = {
                    ["left"] = 990.8,
                    ["top"] = 557.38,
                },
                ["main"] = {
                    ["left"] = 722.8,
                    ["top"] = 557.38,
                },
            },
            ["singleH"] = 143,
            ["singleW"] = 267,
            ["split"] = false,
        },
        ["AetherPack"] = {
            ["backpackCount"] = true,
            ["bagPos"] = {
                { 1043.89, 468.57 },
                { 1044.56, 468.87 },
                { 1045.22, 468.87 },
                { 1045.23, 470.21 },
                { 1038.56, 469.85 },
            },
            ["collapsed"] = {
                ["ammo"] = false,
                ["empty"] = true,
            },
            ["columns"] = 10,
            ["deposit"] = true,
            ["depositPulse"] = "item",
            ["pos"] = { 1245.63, 803.93 },
            ["replace"] = true,
            ["scale"] = 1,
        },
        ["AetherPathfinder"] = {
            ["filters"] = {
                ["auction"] = true,
                ["bank"] = false,
                ["battle"] = false,
                ["class"] = false,
                ["flight"] = true,
                ["food"] = false,
                ["general"] = true,
                ["inn"] = false,
                ["mail"] = true,
                ["repair"] = true,
            },
            ["minimap"] = true,
            ["otherFaction"] = false,
            ["useSeed"] = true,
        },
        ["AetherSkins"] = {
            ["minimap"] = true,
            ["scale"] = {
                ["CharacterFrame"] = 1.06,
                ["ProfessionsFrame"] = 1.04,
            },
            ["windows"] = true,
        },
    },
}
