#!/bin/sh
# Rebuild AetherLedger's quest data (AetherLedger_Data.lua, AetherLedger_Plan.lua) from the merged
# sources (Ledger 1.25.0, Dec 13). Needs: QuestieDB clone at $QDB (run its tools/export-forever.lua
# --include-authored first), Questie clone at $QUESTIE (Database/Corrections), DonData unzipped at
# $DON, and tools/datasources/merged.json (see tools/datasources/README.md to refresh it).
set -e
QDB=${QDB:-/tmp/src/qdb}; QUESTIE=${QUESTIE:-/tmp/src/questie}; DON=${DON:-/tmp/dl/dondata/x/DonData}
REPO=$(cd "$(dirname "$0")/.." && pwd); W=${W:-/tmp/qm}
mkdir -p "$W"
cp "$QDB"/src/corrections/Forever/combined/forever*DB.lua "$W"/
cp "$QDB"/support/Zones/areaIdToUiMapId.lua "$QDB"/support/Zones/dungeons.lua "$W"/
cp "$QUESTIE"/Database/Corrections/QuestieQuestBlacklist.lua "$W"/blacklist.lua
python3 -I "$REPO"/tools/datasources/don_pos.py "$DON" "$W"/don_pos.json
QDB_DIR="$W" MERGED="$REPO"/tools/datasources/merged.json DON_POS="$W"/don_pos.json python3 -I "$REPO"/tools/extract_ledger.py
QDB_DIR="$W" python3 -I "$REPO"/tools/gen_ledger_data.py
python3 -I "$REPO"/tools/apply_exclusive.py "$QDB"
python3 -I "$REPO"/tools/extract_planner.py "$W"
DON="$DON" python3 -I "$REPO"/tools/extract_dungeon_quests.py "$W"
python3 -I "$REPO"/tools/fix_quest_spots.py
