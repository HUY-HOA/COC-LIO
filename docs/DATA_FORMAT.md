# JSON export format and implementation notes

This document records the rules used by COC-LIO. The in-game JSON is treated as a point-in-time snapshot, not a live connection to the village.

## Verified top-level fields

- `tag`: Player Tag, expected to start with `#`.
- `timestamp`: Unix timestamp for the export. COC-LIO accepts both seconds and millisecond timestamps and normalizes milliseconds to seconds.
- `buildings`, `traps`, `units`, `siege_machines`, `heroes`, `spells`, `pets`, `equipment`, `squads`, `helpers`: Home Village groups.
- Groups with a `2` suffix, such as `buildings2`, `traps2`, `units2`, and `heroes2`: Builder Base groups.

## Entry fields

- `data`: game data identifier.
- `lvl`: current level in the exported snapshot.
- `cnt`: number of idle copies at that level.
- `timer`: seconds remaining for one instance currently upgrading. Its expected finish moment is `timestamp + timer`. COC-LIO keeps this field in seconds exactly as exported by the game.
- `helper_cooldown`: helper cooldown information; it is not a building upgrade timer.
- `gear_up`: flag used for a defence gear-up. A row with both `gear_up` and `timer` is a Master Builder gear-up and must not be reported as a normal level upgrade.
- `types` and nested `modules`: crafted-defence/module details; each module carries its own ID and level.

A row with `timer` and no `cnt` is interpreted as one running instance. A row with `cnt` is interpreted as idle instances. The application preserves the raw export and keeps unknown IDs instead of silently dropping them.

## Comparison rules

1. The first import for a tag creates a baseline; there is no earlier state to compare.
2. Later imports for the same tag are compared with the newest earlier snapshot.
3. A timer appearing where no matching timer existed is a possible upgrade start.
4. A timer disappearing alone is not enough to claim completion. COC-LIO looks for the corresponding next-level idle entry before marking completion.
5. Gear-ups are displayed separately and excluded from normal upgrade detection.
6. The countdown uses the export's timestamp plus the timer. When it reaches zero, a fresh game export is still required to confirm the new state.

## Known limits

- The export does not contain current Gold, Elixir, Dark Elixir or Gem balances.
- It does not provide a live online/offline status.
- It does not update itself after the player returns to the game; a new export must be imported.
- Game updates may add identifiers, levels or fields. Unknown identifiers remain visible as numeric IDs until the mapping is verified.
- Catalog rows marked `supercharge: true` are separated into Supercharge tiers and are never mixed into ordinary level sequences, normal maximum-level calculations or normal upgrade totals. COC-LIO can display Supercharge tier stats, requirements, costs and time independently. The village export is still treated as the authority for the player's actual state; the catalogue alone does not prove which Supercharge tiers a player has completed.
- The export is a snapshot. A book, potion, snack, helper, Clock Tower boost, Gold Pass boost, or other game action after export can make the estimate differ from the current in-game timer. Import a fresh JSON after those actions. The game timer is the reference.

## References

- ClashClock, How ClashClock Works: https://clashclock.com/guides/how-it-works
- ClashClock, Import Your Village: https://clashclock.com/guides/user-guide/import-your-village
- ClashClock, When a Timer Looks Wrong: https://clashclock.com/guides/user-guide/fixing-a-wrong-timer
- Community mapping of JSON export data IDs: https://gist.github.com/rahulkhatri137/a8449943df45100c5f1e1359cd9ec67a
- Game data and images dataset (MIT package): https://github.com/chiefpansancolt/clash-of-clans-data

These are independent community references, not official Supercell API documentation. Their mappings can lag a game release or contain uncertain labels. Where the current JSON differs, the exported data is retained and should be checked against a fresh in-game export.


## Additional fields now surfaced by COC-LIO

- `decos`, `obstacles`, `house_parts`, `skins`, `sceneries` and the matching `decos2`, `obstacles2`, `skins2`, `sceneries2` arrays are parsed into individual entries, including numeric data IDs, optional levels and counts. Home Village and Builder Base entries are kept separate.
- `boosts` entries are listed with their raw values.
- Unknown fields on known item objects and unknown top-level JSON fields are retained and shown as extra metadata. The full raw JSON remains stored as before.
- If a cosmetic or scenery ID has no verified localized name or image mapping, the app shows its category and numeric ID instead of inventing a name or icon.

## Level badge display

- The imported JSON entry field `lvl` is the only source for an item's current numeric level badge.
- COC-LIO renders one reusable, compact badge over the bottom-right corner of each corresponding game icon for all parsed `VillageItem` sections: Home Village and Builder Base buildings, traps, troops, siege machines, heroes, spells, pets, guardians, equipment, squads and helpers.
- The badge is UI-only. It does not alter the raw JSON, add synthetic fields, or require a Clash of Clans API request or a separate image for every level.
- Missing, null, zero or invalid levels do not produce a badge. Unknown item IDs are not assigned invented names or artwork; a valid exported level may still be shown as a data-derived badge.
- Existing level-specific building/trap artwork remains unchanged; the numeric badge is a shared overlay used consistently across icon categories.

## Upgrade notifications and widgets

- Upgrade completion notifications and the floating bubble show the village name, base, section, localized item name and expected level transition. Numeric `dataId` values remain internal for matching and scheduling; they are not displayed. Unknown item names use a generic label without exposing the numeric ID. A large icon is attached only when a matching asset can be downloaded.
- The notification offers a direct game-launch action only when Android resolves the Clash of Clans launch activity. Opening the notification itself opens COC-LIO.
- Upgrade reminder notifications are configured to expire after 25 seconds. Alarm-style notifications use an approximately 10-second vibration pattern. Android controls the heads-up banner duration, and actual alarm sound playback still depends on the selected system alarm sound, notification-channel settings, Do Not Disturb and device software.
- An expired JSON countdown is an estimated finish time, not proof that the game upgrade has completed. Import a fresh JSON to confirm the actual level.
- The upgrade progress view starts at 0% at the JSON timestamp, advances with elapsed time, and transitions from red through yellow to green. The widget keeps its existing static RGB gradient border; Android RemoteViews widgets do not provide the same continuously animated Compose LED effect used inside the app.


## Catalog ID lookup and integrity

- `dataId` is the canonical game object key. The text `id` slug is descriptive and can be repeated across villages or bases; use `dataId` (and base when needed) for exact identity.
- The in-app ID lookup searches numeric IDs, English source names, Vietnamese localized names without requiring diacritics, aliases, category and base.
- Localized names and image paths are validated against the complete local upgrade catalogue. Unknown cosmetic or future IDs remain visible with their numeric ID; the app does not fabricate a name or an image.
- The CI validation script checks duplicate IDs, normal-level and Supercharge-level collisions, max-level consistency, local supplemental-catalog data, and missing Vietnamese-name or image mappings.
- Supercharge is a separate progression track. Its costs and times are reported separately from ordinary upgrades and must not be added to ordinary level totals.


## Squad collection

- `squads` is an optional Home Village group. COC-LIO maps the 12 known Squad entries to their game IDs `4000195`–`4000206`.
- Squad ownership and current level are shown only when the export contains the corresponding `squads` entries. A missing `squads` array in an older export is not treated as proof that every Squad is owned; the catalogue remains available and labels absent entries as not present in that export.
- Each Squad detail shows its troop composition, housing space, Squad Barracks requirement, Barracks upgrade cost/time and the Squad level's own research costs/time. The two progression costs are displayed separately.
- Super Troop variants are listed as variants of their base troops. The village export does not reliably identify which Super Troop is currently activated, so COC-LIO does not invent an active/owned flag for those variants.
- Heroic Spell is included in the standard spell catalogue; when a legacy export does not contain its entry, it appears as not owned/level unknown until a newer export confirms it.


## Current game catalogue source notes

The local base snapshot is from 2026-11-15. Missing TH19 level rows and current maximum levels for Home/Builder troops, siege machines, heroes, spells, pets and guardians were compared against the community-maintained ClashKing game-data snapshot dated 2026-11-16/17. Squad additions and some special items use separate supplemental references listed in `app/src/main/assets/coc_upgrade/source.json`. Older cost/time values were not wholesale re-priced after every TH19 balance adjustment; totals for older levels can therefore need in-game confirmation. Epic equipment ore values also retain the 2026-11-15 snapshot pending Supercell's announced staged cost changes. These sources are not an official Supercell API.
