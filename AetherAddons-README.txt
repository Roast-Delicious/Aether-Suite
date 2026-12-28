AETHER ADDONS FOR WOW FOREVER
=============================
Last updated: December 28, 2026 (15:30)

Aether is a set of thirteen addons for World of Warcraft: Forever that
share one look and one settings window. You get a damage meter, cleaner
action bars, coordinates and waypoints, service NPCs on your maps, quest
and rare mob highlights, item details, a quest route planner, tidy bags,
a fitted chat, new unit frames, macros made from your spells, and an
Aether look for Blizzard's windows.

You only need to remember one command: /hub. It opens AetherHub, where
every setting lives. The first time on each character it opens to Start
here: copy a setup you already made, the settings most people change,
and a link to every other page. Can't find a setting? Type a word in
the search field at the top of the Hub's sidebar (or /hub find fade):
click a match and the Hub takes you to it. The Legend page explains
every color and mark the addons use.

  Addon              Version   What it does
  -----------------  --------  -----------------------------------------
  AetherHub          1.72.1    The settings window. The other addons
                               need it, so keep it installed.
  AetherMeter        1.13.16   Damage and healing meter
  AetherBars         1.18.1    Clean action bars, a cooldown glow,
                               range-colored key numbers, and one-click
                               bar alignment
  AetherCoords       1.12.1    Coordinates and your own map waypoints
  AetherPathfinder   1.25.1    Trainers, vendors, flight masters and
                               mailboxes on your maps
  AetherMarks        1.7.2     Colors quest and rare mobs, and alerts
                               you to rares
  AetherItemID       1.3.3     Shows what an item is for when you
                               hover it
  AetherLedger       1.35.2    Plans your quest route, tells you where
                               to train and skin, and maps dungeons
  AetherPack         1.12.8    Your bags in one window, sorted into
                               sections
  AetherChat         1.1.6     Chat with the Aether look, fitted beside
                               your bars
  AetherFrames       1.31.0    Player, pet, target and party frames
  AetherSkins        1.31.1    The Aether look for Blizzard's windows
                               and the minimap, and a breath bubble
  AetherMacros       1.1.5     Makes a macro from one of your spells

Two more files come with this one:
  - AetherAddons-Reference.txt: every addon in detail, with all its
    commands.
  - AetherAddons-NPC-Refresh.txt: an optional Windows task that keeps
    the NPC locations up to date. Most people don't need it.


INSTALL
-------
Get AetherAddons.zip from https://github.com/Roast-Delicious/Aether-Suite
(click AetherAddons.zip in the file list, then the download button).
It always holds the latest release.

1. Close WoW.
2. Unzip AetherAddons.zip into your WoW Forever AddOns folder. It's
   usually:
       C:\Program Files (x86)\World of Warcraft\_forever_\Interface\AddOns
   That gives you the thirteen Aether folders and four text files.
3. Check that the folders sit directly in AddOns, not inside another
   folder. Otherwise WoW won't find them.
4. Start WoW. On the character screen, click AddOns and make sure the
   Aether addons are ticked.
5. Log in and type /hub.

To update from a full release: close WoW and replace the old Aether
folders, rather than merging them. This removes obsolete files. Leave
any other addons and the WTF folder alone. Your settings are kept.
If you use the optional Pathfinder NPC updater, save
AetherPathfinder\AetherPathfinder_Raw.lua before replacing the folders
and restore it afterward; the release ships a placeholder.


YOUR FIRST FIVE MINUTES
-----------------------
The first time you log in, Aether changes most of your screen. Here's
what you'll notice.

  - Action bars sit on blue panels with gold corners, and Blizzard's
    gryphon art is gone. A button glows orange after you use it and
    turns green when it's ready again.
  - Your frames (you, your pet, your target and your party) have round
    portraits.
  - The minimap's ring is made of light: sunlight yellow by day,
    moonlight by night, with rays streaming out of it, a sunset at
    dusk, and rain, snow or sand when the weather turns. Your
    coordinates sit underneath, and the Aether logo
    on its edge: Bobby, a little gold flame spirit on a blue orbit who
    bobs and blinks now and then. Click him to open AetherHub.
  - When a piece of gear needs repair, a gray outline of your own race
    appears left of the coordinates, with your weapon beside it, and
    that piece burns: gold flames when it's damaged, red when it's
    broken. A piece that just got worse flares up for a moment. Hover
    it for every piece's durability; click it to open your character.
  - Chat sits beside your action bars, and the meter sits on the other
    side.
  - Mob names are colored: blue for quest mobs, purple for named quest
    mobs, and orange for rares. The badge by your target's name says
    how it feels about you: a waving hand, scales, or crossed swords.
  - Your bags open as one window, sorted into sections. Press B to try
    it.
  - The world map shows trainers, vendors, flight masters and
    mailboxes.
  - Hovering an item in your bags opens a small window: which quests
    need it, which professions use it, or that it's safe to sell.
  - Blizzard's windows (spellbook, character, and others) get the
    Aether look.
  - The macro window (/macro) has a From Spell... button: pick one of
    your spells and a recipe, and it writes the macro for you.

Don't like something? Open /hub, find it, and untick it. Changes apply
right away.


AETHERHUB
---------
Open it three ways: click the Aether logo on the minimap, type /hub, or
set a key under Esc > Options > Keybindings > AddOns.

The tabs are grouped by what you see on screen, not by addon. Hover any
setting for a short explanation.

  Tab               What you set there
  ----------------  ------------------------------------------------
  Your Character    You, live in your gear; your professions; and
                    everything that follows your class and
                    professions
  Action Bar Area   Bars, their panels, the XP bar, chat, the meter and
                    macros
  Unit Frames       Your, your pet's, your target's and your party's
                    frames
  Map & Waypoints   Coordinates, waypoints, which NPCs show on your
                    maps, and dungeon maps
  Quests & Mobs     Your quest route, the quest tracker, and mob name
                    colors
  Bags & Items      The bag window and item details
  Windows & Minimap Blizzard's windows, the minimap and new-mail alerts
  Help & Debug      Error reports, copying settings between characters,
                    versions

Your Character works things out for you. Your class trainer, pet or
demon trainer, your professions' trainers and supplies, weapon masters,
quest suggestions and key stats all start on Auto: they follow your
class and professions, and change by themselves when you learn or drop
a profession. One line in chat (only you see it) says what changed.
Change one yourself and it stays that way on that character; "Back to
Auto" hands it back.

Each tab shows the settings most people change. Fine-tuning (fading,
sizes, extra switches) sits under a blue "More options" link at the end
of each section: click it and those settings open right there. Click
"Fewer options" to fold them again. The Hub remembers which ones you
left open.

At the bottom of every tab:
  - Move Frames & Meter: drag your frames, the meter, and the XP bar, then
    click Lock.
  - Reset Positions...: puts them back where they started.
  - Reload (foot of the sidebar): the same as typing /reload. A gold
    note at the bottom right says when a change needs one. Grayed out
    during combat (type /reload then).

A button name ending in "..." always asks before it does anything.


TOP TIPS
--------
1. Line up your bars in two steps. Drag them roughly into place in Edit
   Mode, then click Align Bars... on the Action Bar Area tab.
2. Get a quest route. Right-click the minimap logo and pick Show Route
   Now. Aether plans your next quest hubs, numbers them 1, 2 and 3 on
   your map, and gives you directions. It looks for worthwhile quests
   where you are first, and estimates how fast you can level by doing
   nearby quests together.
3. Get directions to a finished quest. Click the quest's icon in the
   tracker.
4. Set a waypoint. Type /way 26 42 Rok'Alim to place a star at those
   coordinates.
5. Drop an item into the first free bag slot. Drag it onto the "No
   swaps. Just drops." slot in your bag window.
6. Install the setup Aether comes with. On the Start here tab, leave
   "Copy from:" on Roast's setup (default), click Install Setup...
   (Copy Settings... once you have more characters), and type /reload.
   Then a window gives you the bar layout: press Ctrl+C, open Esc >
   Edit Mode > Layout > Import, press Ctrl+V, name it, and save it.
   Your key bindings stay as they are. To bring your own setup to an
   alt, pick your main in the same list.
7. Save a setup you like. Click Save This Setup... on the Help & Debug
   tab to keep a named copy.


TURNING THINGS OFF
------------------
  - One feature: untick it in /hub.
  - One tab's settings back to normal: click Restore Defaults... at the
    end of that tab.
  - Everything back to the starting setup: on the Help & Debug tab,
    open "More options" under Your setups and click Restore Aether
    Default Settings.... Your waypoints and learned data are kept.
  - One whole addon: on the character screen, click AddOns and untick
    it. Keep AetherHub on, because the others need it.
  - Remove Aether completely: close WoW and delete the Aether folders
    from your AddOns folder.


GETTING HELP
------------
Aether quietly records its own errors, so you don't need to turn on
WoW's error pop-ups. When it catches one, the Help & Debug tab shows a
number, like "Help & Debug (2)".

To send a report:
1. Open /hub and go to Help & Debug.
2. Click Show Error Report.
3. Click in the box, press Ctrl+A, then Ctrl+C, and paste it into your
   message.

If something looks wrong but there's no error, open Developer tools on
the same tab: its report buttons show what each addon sees. Copy Full
Report puts everything in one box.

Good to know:
  - Copying a setup also switches to its Edit Mode layout, so bar
    sizes and places match. A layout from another account shows as
    text for you to import yourself.
  - Key bindings can't change during combat. Aether waits until the
    fight ends.
  - Settings are saved per character and account-wide, so they survive
    if WoW Forever drops one copy.
  - NPC and mailbox data comes from QuestieDB
    (https://github.com/Questie/QuestieDB). Quest data is merged from
    QuestieDB, forever-db, DonData and Warcraft Wiki (see
    AetherLedger\DATA_NOTICE.txt). Recipe data comes from
    AtlasLootClassic (https://github.com/Hoizame/AtlasLootClassic). See
    the DATA_NOTICE.txt files in AetherPathfinder, AetherItemID,
    AetherLedger and AetherMarks for the sources and their credits.
  - Aether is free software under the GNU General Public License v3
    (AetherAddons-LICENSE.txt). You may use, change and share it, and
    share your changes, as long as they stay under the same license
    and keep the credits.
  - The font is Fira Sans, included under the SIL Open Font License
    (AetherHub\Media\Fonts\FiraSans-OFL.txt).
