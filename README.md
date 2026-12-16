# Portuguese for Age of Empires IV

**0.9.18 playtest candidate.** Standard game mode with bundled tuning. Choose **Portuguese | Standard** and select **English** as a human player. English AI keeps its own roster. Use a new match.

The editable project is under `mod/Portuguese`. The design draft in `research` and the original PNGs in `assets/infographic/icons` are development inputs. The game and its official archives are required locally and are excluded from this repository.

## 0.9.18 changes

- Aveiro Saltworks retains its garrison commands and Bell without the Town Center's Delete Building command. Ordinary Feitorias remain deletable.
- Feitoria and Aveiro now check a 10-tile radius (40 meters) against the owner's Capital Town Center, Feitorias and Aveiro. The displayed clearance remains 8 tiles.

## 0.9.17 changes

- Feitoria and Aveiro Saltworks have 7 tiles of range for permanent arrows and 6 for garrison arrows before Bell. The first arrow uses the native naval Arrowslits action to activate slot 0 without adding the land version's extra tile. Town Centers keep their original weapons.
- Within 6 tiles, Feitoria Guard grants Ordenança +1, +2, +3 or +4 damage in Ages I through IV. Both armor bonuses stay at +1. Training, passive and active descriptions follow the unit tier, including reward variants.
- Aveiro now checks housing alongside income before queuing the free guard. A completed landmark at full health can grant housing even if its active flag is late. The next economy tick prints the cap before and after the grant under `PORTUGUESE_AVEIRO`. Confirm the cap in a fresh match.

## 0.9.16 changes

- Aveiro Saltworks contributes 10 Population through a single player modifier while the landmark is operational. The normal landmark completion tree handles age advancement. The match population ceiling stays unchanged.
- The one-time free Ordenança trains in Aveiro's own queue for 45 seconds. Regular training still takes 15 seconds and Palmela's Reconquista rewards take 3 seconds. On completion the guard uses the player's current Age.

## 0.9.15 changes

- The six age-up landmarks use the game's localized age and role labels. Aveiro is Economic, Guimarães Military, Alcobaça Religious, Palmela Defensive, Portas da Cruz Military and Sintra Technology.

## 0.9.14 changes

- Age of Discovery adds 3 tiles of normal Scout sight in the tuning pack. The Portuguese Scout blueprint sets the outer radius to 53 metres (13.25 tiles), up from the standard 41 metres (10.25 tiles). Starting and trained Scouts share this blueprint.
- Fishing Boats now get 11.25 tiles of sight (up from 8.25) and move at 1.875 tiles per second (+25%) through tuning. Both units inherit their normal detection settings. Removed the corresponding SCAR modifiers.
- Aveiro Saltworks uses the native housing landmark completion tree to provide 10 Population when complete. The free Ordenança still occupies one population slot.

## 0.9.13 changes

- Floating activation messages use built-in artwork for Vow of the Order, Anchored Broadside and Bell of the Feitoria. Their buttons and active-effect cards retain the Portuguese icons.

## 0.9.12 changes

- Knight of Christ costs 80 Food and 120 Gold. Regular attacks take 1.75 seconds. Castle and Imperial melee damage is 19 and 24, with 29 and 34 on charge. Palmela still awards a Knight at 1,900 accumulated enemy resource value.
- Monteiro has 95, 115 and 145 Health in Ages II, III and IV. Melee, charge and opening javelin deal 9, 12 and 15 base damage. The cavalry bonus and slow are unchanged.
- Ordenança uses the native Lochaber Axe name for regular attacks, charges and braces.
- Montante deals 30%, 20% and 10% damage to nearby secondary targets from nearest to farthest. Its radius, primary damage and +3 modifier stay the same.

## 0.9.11 changes

- Monteiro uses the Sengoku Kanabō model for melee and charge at all three tiers, including Palmela rewards. Its opening throw keeps the Mansa javelin. The original throwing animations and combat values are unchanged. Check hand placement and the switch back to the club in a new match.

## 0.9.10 changes

- Feitoria Guard shows a five-shield crest and Aljubarrota Marksmen shows paired arrows while active. Feitoria Influence keeps the gold plus on the source and on buildings receiving the Health bonus.
- Vow of the Order, Bell of the Feitoria and Anchored Broadside use their own icons in activation notices. Check these floating icons in a fresh match.

## 0.9.9 changes

- Hover over Healing Strike in the second column beside Vow of the Order to preview its 2-tile radius. The Knight uses the Abbey King's native passive reticule settings with an 8-metre centre-based range. Normal and Palmela reward Knights share the same passive at both tiers. The healing logic is unchanged.

## 0.9.8 changes

- Six Active cards use a native display requirement on the receiving entity. Each hidden marker is separate from the command, the player's research and the permanent description. The same simulation checks control the bonus and the marker. Test with the unit selected throughout expiry.
- Vow lasts 8 seconds, Bell lasts 10 and Anchored Broadside lasts 15. Feitoria Guard and Aljubarrota check 24 metres from the site centre every second. Civilian Influence checks the recipient centre against the nearest edge of the site footprint, up to 8 metres away.
- Healing Strike checks the live friendly rosters on each successful hit. The exact 8-metre circle includes other Knights and allied land units. It excludes the attacker. This costs more work per hit in large allied armies. Verify +1 Health normally and +2 during Vow.
- A previous owner's aura cleanup preserves an identical active marker on a converted unit. An inactive Feitoria or Aveiro clears its Bell effects.

## 0.9.7 changes

- Selecting a Feitoria or Aveiro could crash the game even before Bell was activated. Both now use the same five text bindings and resource icons as the idle 0.9.3 panel. The separate timer bar and its hidden controls have been removed.
- During Bell, the arrow line also shows the seconds remaining. The static label over the building, 10-second duration, modifiers and 0.9.6 simulation optimizations are unchanged. Verify selection first, then activation in a fresh match.

## 0.9.6 changes

- Bell applies its gameplay effects immediately. Its status card and static world label appear on the next 125 ms update. The selected building keeps the same UI panel throughout the 10-second countdown. This addresses the suspected crash path. Confirm in a fresh match.
- Healing Strike queries nearby units per friendly player and rechecks the exact two-tile radius. It excludes only the attacking Knight among eligible Knights. The original scan remains available if the native group query is unavailable.
- A sorted snapshot shared across systems reads each live entity blueprint once per second. Events still check live identities. Direct delivery targets resolve by ID. Ambiguous unloads check the list of drop-off buildings.
- Workers check the last carried resource first, retain the hint while empty and switch on a new positive reading. The 125 ms sampling interval is unchanged.
- Civilian Influence reuses distance results until a source or recipient changes. Moving units still have their position checked each second. A 30-second sweep retires invalid worker and research records while preserving site totals and credit.

## 0.9.5 changes

- The 14 buildings eligible for Feitoria Influence show a native tooltip row describing the 40% maximum Health bonus within 2 tiles. The active status card still appears only while the bonus applies.
- Removed French discount text from the Keep, Archery Range, Stable and Guimarães Armory. The Armory and Portas da Cruz Foundry now use their Portuguese descriptions without French landmark formatting.
- Clarified Ordenança income reservations, free unit queues and which bonuses include Aveiro Saltworks. Gameplay values are unchanged.

## 0.9.4 changes

- Monteiro uses the Mansa Javelin Thrower's javelin in hand and in flight. The original impact, damage and slow are unchanged.
- Bell now counts down over each active Feitoria and Aveiro. The selected building shows a gold timer bar. Both the economy and fast timers clear the marker when the 10-second effect ends.
- The Feitoria tooltip explains how deposits raise income, when arrows unlock and what training costs. All seven capacity checks share one warning.

## 0.9.3 changes

- The 65 Portuguese squads use the native squad flag field and the historical five-shield icon. Buildings, the lobby and the scoreboard use their default flags.
- Bell displays a marker and a gold countdown while active. Bell, Vow and Anchored Broadside have temporary status cards. Range bonuses add a separate card to affected units and buildings.
- Selecting Sintra Palace shows completed eligible research and its contribution to Feitoria income and capacity. The percentage excludes the separate Alcobaça bonus.
- Landmark help and basic stats no longer have duplicate cards. Research benefits appear on the relevant recipients after completion. The Feitoria tooltip is shorter and the seven unique units list their strengths and weaknesses.
- Monteiro's melee labels now match its existing held javelin models. All 17 custom ranged attack variants have zero cooldown in their inherited data.

## 0.9.2 changes

- Each Monteiro hit with an opening javelin refreshes one 15% slow on the target. Repeated hits do not multiply the penalty. The unit wears light Templar spearman clothing on the throwing rig.
- A simulation rule checks expiry every 125 ms and removes the modifiers for Opening Javelin (3 s), Vow of the Order (8 s), Bell of the Feitoria (10 s) and Anchored Broadside (15 s). Permanent research bonuses have separate handles.
- Sintra uses the Palace of Swabia model, foundation and selection footprint. It offers eight University technologies. Emplacements grant no Feitoria bonus.
- Elite Organ Gun now adds a tier to the inherited siege unit. Knight of Christ uses the inherited Knight tier and requirement identifiers.
- Passive descriptions appear beside the selection card. Active commands keep their hotkeys. The six landmark icons use simplified shading from the original illustrations.
- Portuguese unit and building cards request the original five-shield flag. The override only targets this mod's private blueprints. Lobby and scoreboard flags remain tied to the English slot.
- Palmela groups with Keeps, the Foundry with Siege Workshops, and Aveiro with Feitorias. Guimarães uses the Burgrave Palace selection shortcuts. Run `python -B tests/unit_selection.py` after generation to compare building and unit selection classes with the installed references.

## 0.9.1 changes

- Atlantic Mariners appears as a Dock enhancement. Fishing Boat keeps its Q slot. Nau Broadsides moves to row 1, column 2 of naval research.
- The standard Hulk (Springald Ship) replaces the French War Cog. Training costs 110 Food, 200 Wood and 30 Gold.
- Palmela starts with all 27 hardpoints disabled. The native landmark Keep completion tree handles age advancement and default arrow activation.
- Monteiro uses the Donso spear and javelin animations in Ages II–IV, including units trained by Palmela. Spearwall remains disabled.

## 0.9.0 changes

- Feitoria and Aveiro keep their original building throughout the match. At 50, 100 and 150 base income, a local upgrade activates another arrow while training and research continue. Like the Japanese Town Center, each site has dormant slots. The three common Outpost upgrade branches enable ordinary arrows in the first three slots. Keep garrison logic uses slots 8–15. Check `PORTUGUESE_SLOTS` in a new match for the earned and active counts.
- Native placement requirements count unfinished Feitorias. Delivery checks reconcile each worker's unload and deposit counters separately. Cancellation events reconcile guard orders before another site completes training when the engine provides the event.
- Aveiro queues a free Ordenança for three seconds and uses its rally point. Paid guards still cost 12 income per minute and train in 15 seconds. Regular and reward guards carry the Scottish Lochaber axe. Brace is unchanged.
- Fishing Boats move at 1.875 tiles per second (+25%) and have +3 sight. The Dock explains both bonuses. Nau Broadsides uses row 3, column 4 of naval research. War Nau has no age bars.
- Sintra uses the university preview with the foundation ghost enabled. Selection groups, district hints, the Feitoria minimap marker and research classification now match Portuguese roles.
- Native timers govern Bell, Vow and Anchored Broadside. Reward units use their normal combat identity and kill value from their first tick. Switching Palmela rewards updates the population warning immediately.

## 0.8.7 changes

- Feitoria uses the Ottoman Han Caravanserai courtyard and scaffolding at native scale. All four defensive stages match the Town Center's 4×4 footprint. The building retains its own economy, eight garrison slots and placement rules.
- Frontier Rider uses the Genitour's 0.625 s release timing in all three ages. The first projectile leaves 0.25 s later than in 0.8.6. A shorter reload keeps the interval between consecutive throws at 1.625 s including the simulation tick. Verify visual alignment in a fresh match.

## 0.8.6 changes

- Light Cavalry Charter sits below Horseman in Stable row 3, column 1 (Z).
- Ordenança uses shieldless Scottish infantry in Ages I and II and armored Earl's Guard models in III and IV. Palmela rewards use the same appearance.
- Feitoria uses the Western Vassal Settlement from single-player at 125% scale on a 5×5 footprint. Drop-off detection and civilian influence follow the new perimeter. The eight-tile placement rule and six-tile military aura remain unchanged. Aveiro retains its original model and 4×4 footprint.

## 0.8.5 changes

- Montante uses paired entity and squad conversions following the Musofadi upgrade. Both training buildings switch to the upgraded unit. Its passive describes the sword-only +3 bonus and 50%, 25%, 20% cleave across a 0.375-tile radius. Verify current and maximum health in a fresh match.
- Alcobaça now uses the native religious landmark schema. Compare its relic deposit command with a regular Monastery and check PORTUGUESE_RELIC in the game log.
- Move Organ Gun beside Bombard and its Elite research to the second row and column of the siege research panel. All seven manual unit upgrades now have distinct icons.
- Monteiro uses a shieldless spy model with a short sword and throwing dagger. Palmela displays the UTF-8 name Ordenança.

## 0.8.4 changes

- Restore Standard lobby options and the standard paid Blacksmith melee damage research. Later starting ages use the game's age unlocks, without granting skipped landmarks.
- Select a Reconquista reward from Palmela's bottom row. Its read-only tracker appears on selection. Accepted rewards take three seconds of training time and cannot be cancelled. Overflow stays available. Palmela has 4,000 base Health, standard Keep arrows and garrison, Springald in Age III and Cannon in Age IV.
- Sample worker cargo at drop-off alongside the existing counters. Check the first load and unload in the game log. Update resource icons, civilian influence, the Aveiro indicator and Bell activation.
- Match selection cards to production cards, including Organ Gun. Allow for a 0.125-second engine tick in the seven unique units' normal attacks and release Frontier Rider attacks earlier.
- Monteiro uses Serjeant body and shield models with the native throwing animation. Javelin damage matches melee at 10/13/16, with 15/18/21 extra against cavalry. Removed Spearwall from all three tiers.
- Alcobaça uses the cathedral model, a full native Monk training command and the monastery selection panel. It accepts three Relics with the standard gold multiplier. Its Feitoria bonus is 5% per Relic.
- The Knight of Christ uses Templar and campaign Grand Master art. The Feudal Frontier Rider and Elite Espingardeiro use alternate native models. Reward and trained units share the same art. The 35 UI icons use smaller artwork and shadows, with a gold border on landmarks and the Wonder.

## 0.8.3 changes

- Fix the startup error in `PT_EconInit` when the runtime omits `GE_ResourceDroppedOff`. Register the optional handler only for a numeric event ID and remove it only after successful registration. Worker and building counters remain active in both cases.
- The offline economy test now rejects missing event IDs and covers startup, delivery tracking and teardown with and without the optional event. Verify actual worker deliveries in a fresh match.

## 0.8.2 changes

- Feitoria and Aveiro use an eight-tile placement restriction, two-tile economic influence and six-tile military range. The income panel shows Food, Wood and Gold per minute.
- Track the worker's cumulative deliveries and last destination alongside the building counter and native drop-off event. Compare cumulative observations at each site to avoid crediting the same reported resources twice. The exact native event fields still require a live check.
- Use separate building profiles for zero through three permanent arrows. Verify that upgrading a busy site preserves its queue and garrison.
- Restore Palmela and Sintra landmark presentation and show the Reconquista selection as a standard text button.
- Assign grid bindings and multi-cast options. Place Vow and Healing Strike side by side. Healing Strike checks entity IDs, heals nearby injured allies and displays a short healing indicator. Ability activations use a temporary native notification.

## 0.8.1 changes

- Convert localized labels to Lua strings before combining them with Feitoria income, arrow counts, or Palmela rewards. This fixes the reported fatal error on Feitoria selection in 0.8.0.
- Place Montante in row 3, column 2 under Man-at-Arms at both the Barracks and Guimarães Armory.
- Retest by selecting a completed Feitoria, delivering resources and switching selection. Check Palmela at full population in the Castle Age.

## Build from source

Use Windows, Python 3.12 with Pillow and Brotli, and an installed AoE IV Content Editor. Set `AOE4_EDITOR_ROOT` to the installation folder containing EssenceEditor.exe and cardinal/archives. Run from the repository root.

```powershell
python -B tools/icons.py
python -B tools/generate.py
python -B tests/check_icons.py
python -B tests/audit.py
./tools/build.ps1 -EditorRoot $env:AOE4_EDITOR_ROOT
python -B tests/package.py
```

The Python generators read the locally installed ReferenceAttributes archive and regenerate editable XML under the mod's attrib/instances directory. Change the generators for persistent tuning edits. Keep existing keys in tools/ids.json stable across updates. The build writes a single playable archive under `output/editor-build/extension/Portuguese/Portuguese.sga`. No Garrison installation is needed.

From the repository root, run `lua tests/index.lua`, `lua tests/deliveries.lua`, `lua tests/economy.lua`, `lua tests/combat.lua`, `lua tests/palmela_ui.lua` and `lua tests/montante.lua`. The archive audit compares every packaged SCAR file to its source and checks compiled paths. It cannot establish what happens in a live match.

## Playtest coverage

See the [Persian playtest checklist](tests/PLAYTEST_FA.md). Priorities include human and AI English in the same lobby, all three landmark pairs, naval production, population limits, simultaneous Ordenança queues, income while selected under shared vision, and multiplayer synchronization. The game uses English text, including in the template's Spanish fallback table.

This build uses native models and Portuguese icons. The independent Garrison port follows acceptance of the Standard version.
