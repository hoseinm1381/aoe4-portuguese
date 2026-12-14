# Portuguese 0.8.0 Standard playtest

Built on 2026-12-14 from the local Content Editor installation. The packaged mod is a local test artifact. No public binary release or in-game publication was made.

| Offline check | Result |
| --- | --- |
| Source audit | 230 local records and 124 distinct official ancestor IDs. No English EBPS or SBPS in the checked roster and parent references. |
| Native tuning validator | 0 errors and 0 warnings. One informational summary for external game references. |
| Future Kingdoms Editor 4.9.0 MCP | 234 XML inputs checked, 0 errors. This check skips runtime behavior. |
| Icons and progression | 35 PNGs, 17 unit tiers, 7 tier upgrades, 7 technologies, 8 buildings, 3 active abilities. Checked the age gates and competing landmark choices. |
| Economy | Lua 5.1 and 5.4 simulations passed, including selection visibility, repayment, reservations, cap and permanent defenses. |
| SCAR | No static errors. The isolated combat module warns about PLAYERS. Its entry point imports cardinal.scar first. AoE4 MCP flags Entity_GetWeaponBlueprint and Entity_RemoveUpgrade as documented calls without indexed official examples. |
| Essence Editor | Exit 0, fresh SGA. 278 members verified, including all 7 SCAR sources, the compiled blueprint paths, UI textures, mode and localization. |

Local SGA SHA-256 is `b81afdd75e3e1320011335cc44ad84bc15b589abc2e4eae2ee4bc686921c4256`.

## Native match checks still required

- Start a fresh standard Dark Age match with a human English slot and English AI. The mod converts the starting army in place. It leaves an incompatible starting setup unchanged.
- Verify Feitoria deposits, arrow activation, placement preview, production queue gating and refunds. When the completion event lacks a producer, the script reconciles queue changes and uses the oldest outstanding reservation to break a tie.
- Check the indicator from another player's perspective as vision changes. Verify that the economic bonuses and income match the HUD.
- Check fast melee and projectile impacts. Monteiro uses the active hardpoint and a distance fallback when the event lacks projectile identity. Test the throw at short range and avoid assuming the slow is exact before this check.
- Verify late-game upgrade behavior, including Lead Shot, landmark repair, relic capacity, Palmela choices and team-game synchronization. Save restoration is unconfirmed.

See [the Persian checklist](PLAYTEST_FA.md) for the test sequence.
