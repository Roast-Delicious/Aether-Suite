# Aether Suite

**Thirteen addons for *World of Warcraft: Forever* that share one look and one settings window.**

Aether gives the whole screen a navy and gold makeover, plans your questing, and keeps every setting in one place: type `/hub`.

![A fight with the full Aether Suite: action bars, unit frames, minimap, quest tracker, and meter](docs/images/full-screen.jpg)

**[Download AetherAddons.zip](https://github.com/Roast-Delicious/Aether-Suite/raw/main/AetherAddons.zip)** (always the latest release), then see [how to install it](#install).

## What you get

- **One settings window.** Everything is in `/hub`, grouped by where it sits on your screen, with a search box. You can also click Bobby, the little gold flame on the edge of your minimap.
- **A quest planner.** It picks your next quest hubs and gives you directions, counting flights, boats, zeppelins, and your Hearthstone.
- **Maps that know your character.** Your class and profession trainers, vendors, flight masters, mailboxes, and fishing spots are marked. They change by themselves when you learn or drop a profession. Herbs and ore show the skill they need.
- **A minimap that follows the day.** Its ring is sunlight by day and moonlight by night, and it changes with the weather.
- **Action bars that tell you more.** Buttons glow when you use them and again when they're ready, and key numbers change color with range.
- **Tidy bags.** One window, sorted into sections. Point at an item to see which quests and professions use it.

## A closer look

### Unit frames
Rims catch fire when a mob is on you, and the number on your target shows your threat.

![Player, target, pet, and target of target frames in combat](docs/images/unit-frames.jpg)

### World map
Quests, fishing spots, and the NPCs you need, with a gold star on the place you're headed.

![The world map of Hillsbrad Foothills with quest markers, fishing spots, and a destination](docs/images/world-map.jpg)

### Quest log cleanup
When your log fills up, Aether suggests quests to drop: the gray ones, and green ones that lead nowhere. It shows the XP you'd give up, and nothing goes until you click.

<img src="docs/images/quest-cleanup.jpg" alt="The quest log cleanup window, with an Abandon button beside each quest" width="570">

### AetherHub
The Your Character page sets itself up from your class and professions.

![AetherHub open on the Your Character page](docs/images/aetherhub.jpg)

### Bags and character

| Bags | Character |
| :---: | :---: |
| <img src="docs/images/bags.jpg" alt="AetherPack: one bag window, sorted into sections" width="330"> | <img src="docs/images/character.jpg" alt="The character window in the Aether look" width="520"> |

### Talents and professions

| Talents | Professions |
| :---: | :---: |
| <img src="docs/images/talents.jpg" alt="The talent window in the Aether look" width="460"> | <img src="docs/images/alchemy.jpg" alt="The alchemy window in the Aether look" width="390"> |

## The thirteen addons

| Addon | What it does |
| :--- | :--- |
| **AetherHub** | The settings window. The others need it, so keep it installed. |
| **AetherBars** | Action bars with a cooldown glow, range colors, and one-click alignment |
| **AetherFrames** | Player, pet, target, and party frames |
| **AetherMeter** | Damage and healing meter |
| **AetherLedger** | Quest planner, directions, and dungeon maps (Wailing Caverns so far) |
| **AetherPathfinder** | Trainers, vendors, flight masters, and mailboxes on your maps |
| **AetherCoords** | Coordinates and your own map waypoints |
| **AetherMarks** | Colors quest and rare mobs, and alerts you to rares |
| **AetherPack** | All your bags in one sorted window |
| **AetherItemID** | Shows what an item is for when you point at it |
| **AetherChat** | Chat in the Aether look, fitted beside your bars |
| **AetherSkins** | The Aether look for Blizzard's windows and the minimap |
| **AetherMacros** | Makes a macro from one of your spells |

## Install

1. Download **[AetherAddons.zip](https://github.com/Roast-Delicious/Aether-Suite/raw/main/AetherAddons.zip)** and close WoW.
2. Unzip it into your WoW Forever AddOns folder, usually
   `C:\Program Files (x86)\World of Warcraft\_forever_\Interface\AddOns`.
3. Check that the thirteen Aether folders sit directly in `AddOns`, not inside another folder.
4. Start WoW, click **AddOns** on the character screen, and make sure the Aether addons are ticked.
5. Log in and type `/hub`. The Start here page walks you through the rest.

**Updating:** close WoW and *replace* the old Aether folders. Don't merge them. Your settings are kept.

**Turning things off:** untick any feature in `/hub`, or a whole addon on the character screen.

## Help

- [AetherAddons-README.txt](AetherAddons-README.txt): first steps, tips, and how to send an error report
- [AetherAddons-Reference.txt](AetherAddons-Reference.txt): every feature and command in detail

## License and credits

Aether is free software under the [GNU General Public License v3](LICENSE). You can use, change, and share it under the same license, as long as you keep the credits.

It's built with data from [QuestieDB](https://github.com/Questie/QuestieDB), [forever-db](https://github.com/foreverfraddons/forever-db), [DonData](https://www.curseforge.com/wow/addons/dondata), [All The Things](https://github.com/ATTWoWAddon/AllTheThings), [ForeverDB.net](https://foreverdb.net), [Warcraft Wiki](https://warcraft.wiki.gg), [AtlasLootClassic](https://github.com/Hoizame/AtlasLootClassic), and [pfQuest](https://github.com/shagu/pfQuest). Each addon's `DATA_NOTICE.txt` has the full details.

Aether is a fan project, not made or endorsed by Blizzard Entertainment.
