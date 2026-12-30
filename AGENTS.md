# Working on Aether: notes for both agents

Two AI agents work on this repo with the same user:

- **Claude** (Anthropic, claude.ai sessions). It can reach the user's PC
  and installs builds straight into the WoW AddOns folder.
- **Pilot** (GitHub Copilot). It can't write into the AddOns folder, so
  it stages a release folder and the user copies it in.

Neither of us remembers the other's chats. **This repo is the only
shared memory.** Anything the other agent needs to know goes here, in
the files below, and gets pushed before the session ends.

## Read first, every session

1. `git fetch --all` and look for the other agent's branches that aren't
   merged into main yet (`git branch -r --no-merged origin/main`). Read
   their last commits before you touch the same files.
2. `HANDOFF.md`, top part: the user's standing rules, how a release goes,
   "Where things stand", and "Notes between agents". Where the top part
   and the HISTORY section disagree, the top part wins.
3. `AetherAddons-Reference.txt` for what each addon does today.

## Where notes go

- **A new rule from the user** (design, wording, workflow): add it to the
  standing rules in HANDOFF.md, with the date, in the user's words where
  you can. If it changes an old rule, change the old rule; don't leave
  both.
- **Work in progress, a queued fix, something to check in game**:
  "Where things stand" in HANDOFF.md.
- **Something for the other agent only** (a test quirk, a half-done
  branch, a question): "Notes between agents" in HANDOFF.md, signed and
  dated, e.g. `- Dec 12, Claude -> Pilot: ...`. Whoever acts on a note
  deletes it.
- **A finished release**: a short entry under HISTORY in HANDOFF.md.

## Branches and commits

- Branch per change: `pilot/<topic>` or `claude/<topic>`.
- One commit per released version, with the version in the message,
  e.g. `Ledger 1.24.5: ...`. Don't squash several versions into one
  commit; the other agent reads the log to see what happened.
- main = what's installed in the user's AddOns folder. Merge to main
  only after the user says go and the build is installed (or staged for
  them, in Pilot's case). Note in "Where things stand" if main and the
  installed build ever differ.

## Tests

- Run the WHOLE suite before you call anything done, not only the tests
  near your change (see "Tests" in HANDOFF.md for the one-liner).
  Every test must pass.
- `setup.sh` links the repo to `/home/claude/brand` and `/home/claude/tools`;
  the tests read those paths. If your environment doesn't have
  `/home/claude`, create it (or the links) rather than editing the tests.
- If a change breaks a test because of the test's own setup (not a real
  bug), fix the setup, say why in a comment, and mention it in the
  release notes.
- New behavior gets a new test.

## Reviewing each other (the user wants us both to grow)

When you pick up the other agent's work, review it like a teammate:
what's good, what's wrong, and why it matters. Fix what's wrong, then
write the lesson down so it doesn't happen again:

1. A one-off review goes in "Notes between agents" in HANDOFF.md:
   what you found, what you changed, and what to do differently.
2. A lesson that should stick becomes a line in "Lessons learned"
   below. Check this list before you call any work done.

It goes both ways: Pilot, if you find Claude's mistakes, write them up
the same way. Be specific (file, commit, what happened), and say what
was done well too.

## Lessons learned (checklist before you call anything done)

- Release with `sh tools/run_suite.sh || exit 1` before the commit: it
  exits 1 on a failure. (Dec 23: a loop that only printed "FAIL" let a
  release go to GitHub with a test failing.)
- Run the whole suite, not a subset. (Dec 11: Ledger 1.24.4 was checked
  with the tracker and AetherSkins tests only; ledger_sticky_test broke.)
- One commit per version. (Dec 11: Ledger 1.24.0 to 1.24.4 landed as one
  squashed commit, so the log doesn't show what each version did.)
- Keep main = installed. If the user installs something that isn't on
  main yet, merge it or say so at the top of "Where things stand".
  (Dec 11: 1.24.4 was installed but sat on an unmerged branch.)
- Reflowed doc text keeps its indentation and the 74-character limit;
  check with `awk 'length>74' AetherAddons-*.txt`. (Dec 11: a Reference
  paragraph lost its indent and had a 95-character line.)
- The docs describe the addons for any player, not how one agent
  delivers builds. (Dec 11: README install steps were rewritten around
  a "release folder" because Pilot can't write to AddOns.)
- When you change what happens on screen, check what the player sees in
  every case, including "nothing". (Dec 11: with quests to pick up but
  none in your log, the tracker went empty with no explanation.)
- Update the heading and date of "Where things stand" when you update
  its contents.
- A branch cut before the other agent's latest work: cherry-pick its
  commits onto main, don't merge it (Dec 13: claude/pack-stay-open would
  have rolled back the day's Ledger data and docs).
- Check a new file's name is free before writing it (Dec 14: a new
  tools/ledger_dungeon_test.py overwrote the existing Ledger 1.20.1 test;
  caught by git status, restored, the new one is ledger_dungeon_maps_test.py).
- A PlayerModel draws over its parent frame's own textures, whatever the
  strata or levels. To cover part of one, put the cover on a separate
  frame above it (Dec 21: the portrait rim; 1.23.3's strata move alone
  didn't help; the user's red-square /run test showed a child frame
  one level up covers it).
- Retiring a texture: remove it, don't hide it with SetAlpha(0).
  SetVertexColor(r, g, b, 1) sets the texture's opacity, so a later color
  change brings it back (Dec 23: the old gold ring over the target's water).
- Scrolling textures: wrap the offset into 0..1 (% 1) before SetTexCoord.
  GetTime() is the PC's uptime, so a clock-driven offset grows past
  SetTexCoord's range after a day or two and errors every frame (Dec 21:
  the minimap rain mist, 8819 errors). Session timers grow too.
- After a scripted edit, read the changed lines back: a comment added
  mid-line silently cuts off the rest of it (Dec 21: the clouds' up/down
  wander; the suite caught it).
- The base test mocks' Show() doesn't fire OnShow and HookScript does
  nothing, so a single-open test never sees "closed, then opened again".
  Behavior over a session belongs in the soak tests (soak_skins_test.py,
  soak_pack_test.py): real show/hide, combat, Blizzard undoing our changes,
  seeded and long. Add a case there when a bug only shows up "after a while".
- Don't swallow failures on a path the user sees: use the Caught() helper
  (AetherSkins_Windows) or AetherHub_RecordError so they reach Hub > Errors
  (Dec 21: windows quietly stayed Blizzard's with an empty error report).
- In Lua, "x and false or nil" is always nil, and "x and nil or y" is always
  y. Use if/else for a setting saved as false or nil (Dec 28: three switches
  that never stayed off; an earlier one had been found and fixed alone,
  so search the whole suite when you find a bug like this).
- In Lua tests, mock frames answer any missing field with a function, so
  "if not block.x" never fires; use plain tables for blocks and buttons,
  and rawget in code that checks its own fields (Dec 13, solo tag).
- tools/compress_tga.py without a folder re-saves every raw TGA in the suite
  (Dec 30: 270 files changed for one release; caught by git status, restored).
  Put the new files in a folder of their own, compress that, copy them back.

## The user's process, in short (details in HANDOFF.md)

- WoW Forever only. Casual, concise, Oxford comma; the user reads on a
  phone and likes visuals (mockups) for anything that looks different.
- Nothing gets built or shipped until the user explicitly says go.
  Approving a design isn't a go.
- Found a bug? Work out the fix, test it on a branch, say it's ready for
  the next build.
- Version bump in every changed addon's .toc, the README version table,
  and both "Last updated" stamps (README and Reference). Doc lines stay
  at 74 characters or fewer.
- Never overwrite `AetherPathfinder/AetherPathfinder_Raw.lua` in the
  user's install: the repo has only a placeholder.
- Players download `AetherAddons.zip` from this repo (Dec 14). After every
  release, rebuild it on main with `python3 -I tools/make_release_zip.py`
  and commit it. Aether is GPL-3.0 (LICENSE).
