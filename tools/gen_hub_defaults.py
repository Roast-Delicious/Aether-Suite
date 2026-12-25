# Builds AetherHub/AetherHub_Defaults.lua: the user's own Aether settings as
# the starting settings for a fresh install (user, Nov 29: "save my current
# layout as the default for Aether"; 08:17: all settings except class and
# profession ones and anything we set automatically; Soup wins over Jay).
# Dec 15 (user): Roast's settings are the default now, with its Edit Mode
# layout for the first-run popup:
#   python3 gen_hub_defaults.py <...AetherHub.lua> Roast- 1705.6 1066
#
#   python3 gen_hub_defaults.py <WTF ...\SavedVariables\AetherHub.lua> [char] [width height]
#
# The snapshot comes from AetherHubCharsDB (taken at each login and logout).
# width/height: the user's screen in UI units (UIParent), so other screens
# can be fitted. Nov 29: 1706.67 x 960 (Meter's dockSpot right edge 1696 +
# 6 + 4 = UIParent width; 2560x1440 at 1.5 px per unit -> 960 tall).
import sys, json, datetime
from lupa import LuaRuntime

# Never part of the defaults (kept in step with DEFAULTS_SKIP in AetherHub.lua):
# class/profession picks, values the addons set themselves, one-time markers.
SKIP = {
    "AetherItemID": ["@statPicks", "statPicks", "statWeights"],
    "AetherPack": ["locked"],          # your own locked items (Dec 15)
    "AetherPathfinder": ["trainerClass", "mine", "allTypes", "mineMigrated", "fishSpots",
                         # NPC types that follow your class and professions (Auto)
                         "filters.mytrainer", "filters.classpet", "filters.stable", "filters.ammo",
                         "filters.weapons", "filters.prof", "filters.supplies"],
    "AetherFrames": ["petPower", "petPowerBy", "portraitPose", "portraitTune.pet"],   # set for his own pets
    "AetherHub": ["interests", "charState"],
    "AetherChat": ["fontSize"],
    "AetherBars": ["noDim191", "sideFix1134", "alignUndo", "alignXPUndo", "cdLearned", "heldBars"],
    "AetherMeter": ["dockSpot"],
}

def main():
    path = sys.argv[1]
    char = sys.argv[2] if len(sys.argv) > 2 else "Soup-"
    w = float(sys.argv[3]) if len(sys.argv) > 3 else 1706.67
    h = float(sys.argv[4]) if len(sys.argv) > 4 else 960.0
    lua = LuaRuntime(unpack_returned_tuples=True)
    lua.execute(open(path, encoding="utf-8").read())
    ltype = lua.globals().type

    def py(v):
        if ltype(v) == "table":
            keys = list(v.keys())
            if keys and all(isinstance(k, int) for k in keys) and sorted(keys) == list(range(1, len(keys) + 1)):
                return [py(v[k]) for k in sorted(keys)]
            return {k: py(v[k]) for k in keys}
        return v

    snap = py(lua.globals().AetherHubCharsDB)["chars"][char]
    data = {}
    for addon, d in sorted(snap["data"].items()):
        skip = set(SKIP.get(addon, []))
        data[addon] = {k: v for k, v in d.items() if k not in skip and not str(k).startswith("@")}
        for path in skip:                       # "filters.prof": a key inside a table
            if "." in path:
                top, sub = path.split(".", 1)
                if isinstance(data[addon].get(top), dict): data[addon][top].pop(sub, None)

    def ser(v, ind):
        pad = "    " * ind
        if isinstance(v, dict):
            if not v: return "{}"
            items = []
            for k in sorted(v, key=lambda k: (not isinstance(k, int), str(k))):
                key = "[%d]" % k if isinstance(k, int) else '["%s"]' % k
                items.append(pad + "    " + key + " = " + ser(v[k], ind + 1))
            return "{\n" + ",\n".join(items) + ",\n" + pad + "}"
        if isinstance(v, list):
            if all(not isinstance(x, (dict, list)) for x in v):
                return "{ " + ", ".join(ser(x, ind) for x in v) + " }"
            return "{\n" + ",\n".join(pad + "    " + ser(x, ind + 1) for x in v) + ",\n" + pad + "}"
        if isinstance(v, bool): return "true" if v else "false"
        if isinstance(v, float):
            r = round(v, 2)
            return str(int(r)) if r == int(r) else repr(r)
        if isinstance(v, int): return str(v)
        if v is None: return "nil"
        return json.dumps(v)

    name = char.split("-")[0]
    out = [
        "-- AetherHub: the starting settings for a fresh install of Aether, taken",
        "-- from %s's own setup (%s). tools/gen_hub_defaults.py; don't edit by hand." % (name, datetime.date.today()),
        "-- Used only for an addon that has no saved settings yet; Hub > Help & Debug",
        "-- > Restore Aether Default Settings... puts them back. Class and profession",
        "-- choices and anything the addons set up themselves are left out.",
        "AetherHub_Defaults = {",
        "    from = %s," % json.dumps(name),
        "    screen = { %s, %s },   -- UI units (UIParent) of the screen they came from" % (ser(w, 0), ser(h, 0)),
        "    -- Blizzard Edit Mode layout (export string) for the first-run popup",
        "    -- (from the character's snapshot; nil if it had none).",
        "    editMode = %s," % ser(snap.get("editMode"), 1),
        "    editModeName = %s," % ser(snap.get("editModeName"), 1),
        "    data = " + ser(data, 1) + ",",
        "}",
        "",
    ]
    open(sys.argv[5] if len(sys.argv) > 5 else "/home/claude/brand/AetherHub/AetherHub_Defaults.lua", "w").write("\n".join(out))
    print("wrote defaults for", ", ".join(sorted(data)))

main()
