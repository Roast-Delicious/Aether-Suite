# WoW Forever quest data: three-source comparison (Dec 13, 2026)

Analysis scripts, not part of the addons or the test suite. Findings and the
open decisions are in HANDOFF.md ("Where things stand").

Get the sources (each in its own folder outside the repo):

    git clone --depth 1 https://github.com/Questie/QuestieDB /tmp/src/qdb
    (cd /tmp/src/qdb && lua5.1 tools/export-forever.lua --include-authored)
    git clone --depth 1 https://github.com/foreverfraddons/forever-db /tmp/src/fdb
    # DonData: CurseForge file id -> mediafilez.forgecdn.net/files/<id/1000>/<id%1000>/<name>.zip
    # unzip to /tmp/dl/dondata/x

Then, from a scratch folder:

    python3 -I load_qdb.py  /tmp/src/qdb/data/Forever qdb.json   # Classic base only (what our tools read)
    python3 -I load_qdb2.py /tmp/src/qdb qdb2.json                # merged Forever data + layers + trace XP
    python3 -I load_fdb.py  /tmp/src/fdb/ForeverDB fdb_base.json quest,qx,qg,qe,rew,qrw,qgone,qnoclient,qflag,qrep,meta,qinfo,qmiss,qsrc
    python3 -I load_fdb.py  /tmp/src/fdb/ForeverDB_Full fdb_full.json src
    python3 -I load_don.py  /tmp/dl/dondata/x/DonData don.json
    python3 -I load_don_extra.py /tmp/dl/dondata/x/DonData don_extra.json
    python3 -I compare.py   # prints the report, writes results.json

results.json here is the Dec 13 run.
    python3 -I merge.py     # one list from all sources -> merged.json, merged_report.json

merged.json: [questID] = {name, level, game_level, minLevel, faction, prereqs, next,
exclusive, xp, money, choice, fixed, items, items_seen_in_game, flags, in, src}. src says
which sources back each value; rules are at the top of merge.py.

Fourth source (lowest priority): Warcraft Wiki via
github.com/danielalanbates/wow-completionist-data, data under CC BY-SA 4.0 (clone it to
/tmp/src/wcd, or set WIKI_DIR to its data/forever/quests). It votes on min level, faction and
chains; where it lists another chain, merged.json keeps it as prereqs_wiki for review.
Credit Warcraft Wiki and wow-completionist-data (CC BY-SA 4.0) if wiki-backed values ship.
