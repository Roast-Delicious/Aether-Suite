# Boss lists for WoW Forever's dungeons and raids, from AllTheThings' Forever
# database (MIT): .contrib/.db/forever/dungeons & raids/*.lua, plus levels from
# ForeverDB's npc table (GPL-3.0). Usage:
#   python3 -I att_bosses.py <ATT forever dungeons folder> <ForeverDB folder> out.json
import os, re, sys, json
SKIP = re.compile(r'^(QUESTS|RARES|VENDORS|TREASURES|ZONE_DROPS|COMMON_BOSS_DROPS|COMMON_VENDOR_ITEMS|ACHIEVEMENTS|SPECIAL|FLIGHT_PATHS|PROFESSIONS|EVENT_.*|HOLIDAY.*|WORLD_QUESTS|DROPS|COMMON.*|REWARDS)$')
LINE = re.compile(r'^(\t+)(e|n)\(([A-Za-z0-9_]+),\s*\{\s*(?:--\s*(.*))?$')
# entries ATT files beside the bosses that the game never treats as one (checked by hand, Dec 14)
NOT_BOSSES = {"Scarlet Trainee", "Arugal's Voidwalker", "Razorfen Spearhide", "Henry Stern", "Remains of a Paladin",
              "Scarshield Warlock", "Stratholme Courier", "Atiesh", "Black Guard Swordsmith", "Crimson Hammersmith",
              "Fel Steed/Shadow Charger", "Fel Steed", "Weegli Blastfuse", "Sergeant Bly", "Ruuzlu", "Verek"}
def npcs(fdb):
    t = {}
    for f in os.listdir(fdb):
        if f.startswith('ForeverDB') and f.endswith('.lua'):
            for m in re.finditer(r'^t\[(\d+)\]=\{"((?:[^"\\]|\\.)*)",(nil|"(?:[^"\\]|\\.)*"),(\d+),(\d+),(\d+)', open(os.path.join(fdb, f), errors='replace').read(), re.M):
                t.setdefault(int(m.group(1)), (m.group(2), int(m.group(4)), int(m.group(5)), int(m.group(6))))
    return t
def wing_name(const):
    w = re.sub(r'_HEADER$', '', const)
    return w
def parse(path, NPC):
    lines = open(path, errors='replace').read().split('\n')
    root = None
    for l in lines:
        m = re.match(r'^instanceroot\((\d+),\s*\{\s*--\s*(.+)$', l)
        if m: root = m.group(2).strip(); break
    bosses, skip_at, boss_at, wing, wing_at = [], None, None, None, None
    for k, l in enumerate(lines):
        ind = len(l) - len(l.lstrip('\t'))
        if l.strip() == '': continue
        if skip_at is not None and ind <= skip_at and l.strip().startswith(('}', 'n(', 'e(', 'i(', 'q(')): 
            if ind <= skip_at and not l.strip().startswith('}'): skip_at = None
        if l.strip().startswith('})') or l.strip().startswith('}),'):
            if skip_at is not None and ind == skip_at: skip_at = None
            if boss_at is not None and ind == boss_at: boss_at = None
            if wing_at is not None and ind == wing_at: wing, wing_at = None, None
            continue
        m = LINE.match(l)
        if not m or skip_at is not None or boss_at is not None: continue
        kind, arg, com = m.group(2), m.group(3), (m.group(4) or '').strip()
        if not arg.isdigit():
            if SKIP.match(arg): skip_at = ind
            elif arg.endswith('_HEADER'): wing, wing_at = wing_name(arg), ind
            continue
        nid = int(arg)
        if kind == 'e':
            for j in range(k + 1, min(k + 6, len(lines))):
                c = re.search(r'creatureID\s*=\s*(\d+)', lines[j]) or re.search(r'crs\s*=\s*\{\s*(\d+)', lines[j])
                if c: nid = int(c.group(1)); break
            else: nid = None
        name = re.sub(r'\s*<[^>]*>\s*$', '', com).strip() or (NPC.get(nid, ('?',))[0] if nid else '?')
        if nid in NPC: name = NPC[nid][0].replace(chr(92) + chr(34), chr(34))           # the game's own spelling (ATT: "Shade of Erankikus")
        if name in NOT_BOSSES: continue
        lv = NPC.get(nid, (None, None, None))[1:3] if nid else (None, None)
        bosses.append({'name': name, 'npc': nid, 'level': lv[1] if lv else None, 'wing': wing})
        boss_at = ind
    return root, bosses
if __name__ == '__main__':
    folder, fdb, out = sys.argv[1:4]
    NPC = npcs(fdb)
    res = {}
    for f in sorted(os.listdir(folder)):
        if not f.endswith('.lua') or f.startswith('0.'): continue
        root, b = parse(os.path.join(folder, f), NPC)
        if root and b: res[root] = b
    json.dump(res, open(out, 'w'), indent=1)
    for k, v in res.items(): print(k, len(v), ', '.join(x['name'] + ('[' + x['wing'] + ']' if x['wing'] else '') for x in v)[:300])
