"""Class quests that come in several lines, one for each race or city (user Dec
30 17:30: Soup, an Undead warlock who had done Piercing the Veil, Halgar's
Summons, and The Binding, was still offered Vile Familiars and Gan'rul's
Summons, the Orc and Troll line). Two faults in the merged data:
 1. RACES: errands open to every Horde warlock although what they lead to isn't,
    and Gan'rul's own quests open to Orcs only (Trolls get them too in Forever).
 2. OWN: QuestieDB lists every line's quest as "one of these first" for each
    line's next step, so finishing one line opened the others' second steps.
    DonData and the wiki name only the step's own line; so do we.
Merged into AetherLedger_Data.lua (fields 9 and 13). Run after
apply_exclusive.py. Usage: python3 tools/apply_class_lines.py [--write]"""
import re, sys
P = "AetherLedger/AetherLedger_Data.lua"
ORC, UNDEAD, TROLL = 2, 16, 128
RACES = {1470: UNDEAD, 1478: UNDEAD,                                   # Piercing the Veil, Halgar's Summons
         1485: ORC + TROLL, 1499: ORC + TROLL, 1506: ORC + TROLL,      # Vile Familiars (2), Gan'rul's Summons
         1501: ORC + TROLL, 1504: ORC + TROLL}                         # Creature of the Void, The Binding
OWN = {1499: 1485,                                                     # warlock: Vile Familiars
       1502: 1498, 1820: 1819, 1821: 1820,                             # warrior, Horde: Uzzek's, Dillinger's
       1640: 1639, 1680: 1678, 1681: 1680, 1686: 1683,                 # warrior, Alliance: Bartleby's, Muren's, Elanaria's
       1517: 1516, 1518: 1517, 1520: 1519, 1521: 1520,                 # shaman, Call of Earth: Canaga's, Seer Ravenfeather's,
       92467: 92466, 92468: 92467, 94374: 94373, 94375: 94374}         #   Windshaper Boro's, Teo Hammerstorm's
src = open(P, encoding="utf-8", newline="").read(); n = 0
ROW = r'(?m)^(\[%d\]=\{"(?:[^"\\]|\\.)*",\d+,\d+,\d+,[\d.]+,[\d.]+,"(?:[^"\\]|\\.)*","[AH]*",)(\d+)(,\d+,\d+,\d+)(,nil|,\{[-\d,]*\})?'
for q in sorted(set(RACES) | set(OWN)):
    m = re.search(ROW % q, src); assert m, q
    new = m.group(1) + str(RACES.get(q, m.group(2))) + m.group(3) + (",{%d}" % OWN[q] if q in OWN else m.group(4) or "")
    if new != m.group(0): n += 1; print(q, m.group(0)[len(m.group(1)):], "->", new[len(m.group(1)):]); src = src[:m.start()] + new + src[m.end():]
if "--write" in sys.argv: open(P, "w", encoding="utf-8", newline="").write(src)
print(n, "quests changed" if "--write" in sys.argv else "quests to change (--write)")
