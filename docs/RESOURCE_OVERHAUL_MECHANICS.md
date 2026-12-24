# Derpy Resource Overhaul: mechanics reference

**Current build (checked 2026-11-28):** main `5d8055f8`, uploaded to the Workshop at 2026-11-28 23:36 (item 3833299348), and the Old World submod `5a96305d`, uploaded the same morning; the IEE submod (item 3833299507) was last uploaded on 2026-11-04. The paragraphs below record when each part was first checked, and later sections carry their own dates.

Source-checked **21 October 2026**. The essential-goods and half-full starting-cargo revision is locally deployed and MCP-verified through three owner-turn cycles and exact cold reload. The processed-only Hardtack Exchange supply gap was fixed during that test. See the [native evidence and limits](sessions/LIVE_TEST_20261021_ESSENTIAL_GOODS.md). Game closed and original settings restored; that revision was not published to the Workshop. The later [service-label fix](sessions/HANDOFF_20261021_SERVICE_BENEFIT_LABELS.md) (main `e75ce0c9`, deployed and native-checked) makes the Settlements view show each service's real benefit (`-5% cost`, `+3% healing`, `+5 growth`; the healing label read `+3% replen.` until 2026-11-08) instead of labelling every service except Civic Records as control.

The later [terrain-route addition](sessions/HANDOFF_20261021_TERRAIN_TRADE_ROUTES.md) draws faction-coloured dashed paths on the 3D campaign map, around impassable terrain and across water, and since 2026-10-22 round land hostile to either party wherever a detour exists; the line size and colours are MCT choices (Campaign settings, below). Cargo indicators track existing saved shipment positions; the Vault Map draws the same roads. Since 2026-10-22 an agreement's road also decides whether it trades ([Trade reach](#trade-reach-2026-10-22)). Main `3AE6E88B`, deployed to `data/` 2026-10-23 ([route logic](sessions/HANDOFF_20261023_ROUTE_LOGIC.md)); nearby routes merge into shared corridors on both maps, carts and dashes round corners, and Small is the default line size ([current handoff](sessions/HANDOFF_20261022_TRADE_ROUTES_CURRENT.md)). Rendering is single-player only; the routes do not model army zones of control. Since 2026-11-02 an enemy army near a road stops that pair's trade for the turn without rerouting it ([Tolls and blockades](#tolls-and-blockades-2026-11-02)).

Since 2026-10-24 every store has its own price, set by how short or full it is ([Local prices](#local-prices-2026-10-24)). Selling, partner contracts and agreement trade all read it. Since the same day an agreement's goods travel the road between the two capitals as a convoy that can be seized on the way, and shipments take their road's length ([Cargo on the road](#cargo-on-the-road-2026-10-24)). Main `74088FE5`, deployed to `data/` 2026-10-24 and checked in game the same day ([live check](sessions/LIVE_TEST_20261024_LOCAL_PRICES_AND_CARGO.md)).

## Contents

1. [Purpose and current scope](#purpose-and-current-scope)
2. [Goods, production and storage](#goods-production-and-storage)
3. [Reserves, targets and forecasts](#reserves-targets-and-forecasts)
4. [Trade, duty and selling](#trade-duty-and-selling)
5. [Shipments and capture](#shipments-and-capture)
6. [Settlement consumption and spending](#settlement-consumption-and-spending)
7. [Workshop and recruitment](#workshop-and-recruitment)
8. [Processing and services](#processing-and-services)
9. [Army provisions](#army-provisions)
10. [Interface, settings and AI](#interface-settings-and-ai)
11. [Implementation status and limits](#implementation-status-and-limits)
12. [Source ownership and evidence](#source-ownership-and-evidence)

## Purpose and current scope

The mod turns trade goods into physical settlement stocks. Buildings produce goods; settlements retain them; trade, shipments and plunder move them; armies, recruitment, services and purchases consume them. Location matters for recurring settlement costs and army resupply, while several deliberate purchases can draw across the realm.

It supplements the native campaign economy. Gold income, native trade agreements, recruitment buildings and normal recruitment costs continue to exist.

```mermaid
flowchart TD
    Buildings[Local buildings] --> Stores[Settlement stores]
    Stores --> Essentials[Settlement consumption and bonuses]
    Stores --> Processing[Optional processing]
    Processing --> Stores
    Stores --> Services[Province supplies and services]
    Stores --> Movement[Trade, shipments and plunder]
    Movement --> Other[Other settlement stores]
    Stores --> Purchases[Workshop, orders and recruitment]
    Stores --> Cargo[Army provisions: optional]
    Cargo --> Meals[Army meals]
```

The numbered expansion priorities are: **#1 stock policies**, **#2 Exchange appetites**, **#3 processing**, **#4 sustained services**, **#5 army provisions**, and **#6 trade routes/contracts**. Numbers 1, 3, 4, 5 and 6 are implemented in the main pack. Number 2 is implemented in the separately deployed Exchange build; it changes demand while preserving investment fund baskets.

## Goods, production and storage

### Resource catalog

There are **58 stored goods: 41 added goods and 17 native goods**. Each belongs to one spending category. The eight **bold** goods are rare: ordinary category spending excludes them, although exact recipes and rare Workshop purchases can consume them.

| Category | Goods |
|---|---|
| Provisions | Hardtack, Grain, Salted Fish, Salted Meat, Olive Oil, Tea, Kvas, Mead, Rum, Beer, Wine, Spices, Salt, Medicine |
| Building materials | Cloth, Tools, Timber, Marble, Pottery, Glassware, **Starwood** |
| War materials | Leather, Iron, Coal, Brass, Blackpowder, Brimstone, **Gromril**, **Ithilmar**, Quicksilver, Obsidian, Whale Oil |
| Mount supplies | Warhorses, **Griffon and Pegasus Feathers**, Rhinox Hides, **Wyvern Scales**, **Dragon Bone**, **Sea Dragon Hide**, Animals, Tusks, Furs |
| Luxuries | Silk, Jade, Arabyan Carpets, Porcelain, Pearls, Amber, Lustrian Plumes, Incense, **Black Lotus**, Pipeweed, Books, Gems, Gold Idols, Dyes, Trinkets, Silver, Wool |

These categories describe what goods can pay for. They are not separate pooled currencies: a store still holds each individual good.

### Production

The mod attaches production to existing buildings using culture, location and building conditions. Farms, ports, mines, industry and specialist buildings supply different goods. It does not edit the campaign start-position map or guarantee every culture a local producer for every good. Trade and conquest therefore matter.

Existing farm chains produce Grain without homeland/climate gates; existing hunting chains produce Salted Meat without the old Ogre/Mountains of Mourn restriction. Chaos Dwarfs, Greenskins, Warriors of Chaos, Skaven, Cathay and Norsca also receive Salted Meat from ordinary main-settlement chains at **8/12/16/20/24** by chain level. These are local provision levies, not new buildings or goods. Damaged production is halved and ruined production is zero. Production on supported map-specific primary chains follows the same rule.

Ordinary output fills native settlement resource pools. Capacity limits what can be retained. Passive building production continues when optional processing is disabled. Hunting chains also supply Leather, craft chains supply Cloth, and metalworking chains supply Tools. Hardtack has no passive building source: it is made from Grain and Salt through processing, or issued once as starting army cargo. The Exchange counts a completed biscuit batch from the current or previous turn as supply, attributed to its still-current owner; an idle bakery does not create market supply.

**Troop goods for the races that had none (2026-11-20).** A count of the regions where each race can build a maker of war materials and mount supplies (§78 of TRADE_RESOURCES.md) found three gaps on Immortal Empires: Greenskins could make none in any of their 16 home regions, Cathay war goods in 7 of 46 and mounts in 3, the Warriors of Chaos 3 and 2 of 43. Five kinds of building now make them, each picked by CA's own building name: the Greenskin beast pens (Wolf Den and Boar Sty, Skarsnik's too, Squig Cages, Gloomy Hollowz) and the Warriors of Chaos' Manticore Den make Animals and Leather; the Goblin Toolbox makes Tools; Cathay's Corral and the Horse Barn make Warhorses in Cathay's and the Chaos tribes' own lands; Cathay's Nan-Gau Forge and Alchemist Tower make Blackpowder in Cathay's own lands; the Warband Camp and Tribal Garrison make Leather. All at 6/8/12 by level. The home counts became Greenskins 16/16, Cathay 46/46 and the Warriors of Chaos 43 for war goods and 17 for mounts (only Dark Fortresses have a Horse Barn).

The eight rare goods also have dedicated three-level production chains. Availability is restricted by culture and eligible geography/deposits:

| Rare good | Main eligible producers and locations |
|---|---|
| Gromril | Dwarfs; qualifying mountain deposits |
| Ithilmar | High Elves; qualifying Ulthuan deposits and Vaul's Anvil |
| Dragon Bone | Eligible cultures at specified dragon grave sites, including Caledor and the Plain of Bones |
| Sea Dragon Hide | Dark Elves; qualifying cold Naggaroth ports |
| Black Lotus | Dark Elves and Skaven; qualifying Southlands/Khuresh jungles |
| Starwood | Wood Elves; Athel Loren |
| Griffon and Pegasus Feathers | Empire and Bretonnia; qualifying mountain regions |
| Wyvern Scales | Greenskins and Ogres; qualifying Badlands/Mountains of Mourn regions |

The Vault's eligible-location view is the practical source for a particular campaign. A regional name alone does not bypass culture, building or slot requirements. Rare-building levels cost **1,000 / 2,000 / 3,000 gold**, requiring settlement tier **1 / 2 / 3** respectively. These production buildings are separate from paid Workshop settlement upgrades.

A settlement holds one building for each rare good. When you capture a settlement that already has another race's building for that good, you can't add your own beside it. Since 2026-11-21 the same rule applies to computer factions, which used to build a second one.

Main campaign support includes Immortal Empires and Realm of Chaos; `_iee` and `_oldworld` companion packs supply their map-specific compatibility data.

### Storage and culture eligibility

Capacity is **per good, per settlement**, rather than a shared warehouse total. Main-settlement tiers provide 200-unit capacity steps up to 1,000. Damage does not remove the settlement's capacity. Production cannot create unlimited overflow.

Occupation retains the settlement's remaining stocks for its new owner. Razing or abandoning removes the settlement pools. Ownership and capacity are checked again when goods arrive or actions execute.

Stores gameplay excludes Daemons of Chaos, the four monogod daemon cultures, Nagash and Beastmen. **Vampire Counts, Vampire Coast and Tomb Kings retain stores and trade but do not consume settlement or army meals** (the Tomb Kings since 2026-11-22). Their old army shortage records and penalties retire through the normal owner-turn cleanup. Production is a separate layer: an excluded owner can still possess a captured building with native production effects; that does not make all stores actions available to it.

**Daemons, undead and spirits need their land (2026-11-28).** A unit CA gives the `daemonic`, `undead`, `construct`, `bound_fire_daemon` or `elemental` attribute, and the Wood Elves' tree spirits (Dryads, Treekin, Treemen, Branchwraiths, Durthu, Drycha), eat no food wherever they serve: 641 units, emitted as `DERPY_MR_FLOWS_NO_MEALS` by `gen_mr_ui.no_meal_units()`. An army's meal is one provision for each four units that eat (`F.ration_need`), hunger weakens and removes only those units, and in a starving army a unit that eats nothing keeps what it regains and pays war goods for it as usual, unless its land has failed it (below). An army with no unit that eats carries no food and has no supply line. A unit not on the list, a modded one included, eats. Instead of food, 629 of the 641 need their land (`DERPY_MR_FLOWS_LAND_NEED`, from `gen_mr_ui.land_needs()`). The levels below are the MCT defaults. Daemons need land with at least 20 Chaos corruption, counting all five Chaos kinds together. The Verminlords need Skaven corruption, but they are characters, so the rule never touches them. The undead need 20 vampiric corruption, Nagash's counted with it. Tomb Kings units need land owned by their own faction, an ally, a defensive ally, a vassal or their overlord. Spirits need land with 20 total corruption or less. The K'daai, Cathay's statues and the Rogue Idol need nothing. At each faction's turn start `F.land_turn` checks the region the army's general stands in, for each group in the army. The group's own land refills its reserve to 5 turns, the default grace. The sea, or no region, changes nothing. Anywhere else the reserve drops by a turn. Once it is empty, every turn counts as a missed meal for that group's units only, through `F.hunger_losses`: 5% strength at two missed turns, 10% from three, never below 10%, and from five the group's weakest unit deserts each turn. From three missed turns the group's units regain nothing; the rule takes the regain back against its own record of their strength. Strong or Tempestuous Winds of Magic hold the daemons and the undead, and a Storm of Magic holds every group. The Chaos Invasion holds the daemons, and Nagash's return holds the undead and the Tomb Kings. A hold freezes the reserve and the missed count: it neither drains nor refills. Lords and heroes are never affected. Each group's state is a bundle in the army's effects list, `derpy_mr_land_<group>_<reserve|fading|held>`. Each carries one display-only effect line (`derpy_mr_effect_land_<state>`, value 1, no bonus value behind it), because a bundle with no effect is not drawn there (measured 2026-11-28). The reserve bundle shows the turns left as "Turns remaining". It is applied for one turn more than that, because a bundle applied at turn start has already lost a turn when the player sees it. The Vault's army view lists each group's land and turns left under "Land they need". The six settings in the MCT section "Daemons, undead and spirits" (`land_need`, `ai_land`, `land_events`, `land_grace`, `land_corrupt`, `land_pure`) can be changed during a campaign and apply from the next turn start. Computer armies follow the rule while both "Other factions use their stores" and "Other armies need their land" are on. The pack also makes CA's 24 Vampire Counts factions immune to vanilla's `non_vampire_territory` attrition, so the land rule takes its place; mod-added vampire factions keep vanilla's attrition as well. Be'lakor's starting army eats 2 a turn instead of 3, and its daemons first lose strength 7 turns after leaving Chaos land.

**A settlement held by Nagash, Beastmen or a daemon culture keeps its stock but makes nothing** (Workshop question, 2026-11-10). Their buildings carry no production rows, so a region they take stops producing until someone else rebuilds it. Raids, sacks and razing take goods as described under "Raiding, sacking and razing".

**Races from other mods (2026-11-11).** `F.family` decides who keeps stores and who eats, by the faction's culture first and its subculture's name second. Nearly every modded race sits under one of CA's cultures: OvN Araby, Halflings and Marienburg, and CA's own `wh_main_sc_teb_teb` (Cataph's Southern Realms), are Empire culture; OvN Albion, Fimir and Trolls are Norsca; OvN Amazons are Lizardmen; Mixu's Nippon and IEE's Primal Realms are Cathay. A few carry a culture of their own (Rhox's Marienburg) and count as living. On 2026-11-22 Rhox's campaign houses turned out to sit on the Empire's subculture; only its custom-battle factions use its own (see Kits for race mods). So Mixu's `mixer_cou_vampires` (Vampire Counts culture) eats nothing, and Mixu's `mixer_nag_nagash` keeps no stores because its name says Nagash. `F.race` gives the subculture's `_sc_` token, else its culture's, else the subculture key itself, so two unknown races never share one. Since 2026-11-22 it first checks the race-mod subcultures (`DERPY_MR_FLOWS_SUBCULTURE_TOKEN`) and Rhox's `RHOX_MAR_FACTIONS`.

**Uncharted settlements feed themselves (2026-11-11).** Production rows sit on building chains, and another mod's race usually brings its own main buildings. A settlement whose main building is none of the 175 chains we give production rows (170 before the Tomb Kings joined on 2026-11-22) (`DERPY_MR_FLOWS_CHARTED`: the main pack's settlement chains plus the IEE and Old World submods' own, read by `gen_mr_ui.charted_chains()`) grows, for any owner that eats, twice its own Normal-ration meals every turn (`F.charted`, `F.grow_food(region, held, level, 2)`): one share it eats, the other stays in the store for its armies to load and its supply carts to carry. One share alone (the first build) left the store empty, and a player's army at home ran out of its seed food and missed meals from turn 6 (final review, 2026-11-11). Everything else comes by trade. Its row in the Vault's Settlements list says so; for an owner that eats nothing, which grows no food there, the row says only that goods come by trade (since 2026-11-19). A race submod charts its own chains with `DERPY_MR_CHARTED["<chain key>"] = true`, read at call time, so load order does not matter. A chain that cannot be read counts as charted.

**Norsca's god altars (fixed 2026-11-11).** `EXCLUDE` matched the `_kho`, `_nur`, `_sla` and `_tze` inside `wh3_dlc27_settlement_nor_chaos_altar_<god>` (and its gate and port variants, 12 chains) as a daemon's chains, so a Norscan settlement dedicated to a god made none of its main building's goods. The lookbehind `(?<!chaos_altar)` gives them the undivided altar's rows level for level (+280 production, +140 store rows), and `gen_mr_ui.check_races` asserts that no chain named for a race that keeps stores matches `EXCLUDE`.

**A faction that stops eating loses its Rations edict (2026-11-11).** An older save of a race that now counts as undead or excluded (Mixu's vampires) may hold Rationing or Plenty from when it ate. `F.edict_bundles` puts no Rations bundle on a faction that does not eat, and `F.edict_turn` now reconciles every faction's edict bundles each turn, computers' included, so the bundle comes off at its next turn start.

### Spoilage (2026-11-01)

Grain rots (4% a turn) and Beer and Kvas sour (2%), on what a store holds above a **safe share** of that good's space: 25%, or 50% for Grain once the faction has built the Great Granary. The loss is `floor(exposed x rate / 100)`, so a small excess loses nothing, and every other good keeps - the preserved forms (Hardtack, salted meat and fish, Wine) are the answer. It runs at the owner's turn start, after the meals and before processing and trade, books on its own factor (Spoiled), and applies to computer factions under the same switch as their other stores actions. Vampire Counts, Vampire Coast and the Tomb Kings eat nothing, but their grain still rots. The settlement view's row tooltip gives the safe amount and next turn's expected loss, forecasts take it off the net but not the cover, since it stops at the safe share and cannot empty a store, and each good's Last turn line shows what spoiled. The ledger is kept per faction and good, so there is no per-store record of last turn's loss.

## Reserves, targets and forecasts

### Automatic defaults and per-resource overrides (#1)

**Keep** is the reserve below which an outward transfer should stop. **Target** is the amount incoming scripted trade should try to reach. Each resource can use automatic policy or explicit overrides.

Automatic policy normally reserves **five turns** of recurring demand and targets **ten turns**. Demand includes settlement food, enabled province supplies, and exact inputs of enabled processing and services. War materials and luxuries also account for the stock needed to maintain holding bonuses. Named inputs keep their identity: a Books requirement cannot be satisfied merely by importing unrelated luxuries. The calculation avoids counting the same recurring use twice.

Targets account for cargo already on its way and available storage. Rare goods can have Workshop purchase targets rather than being treated as disposable category stock. Automatic policy is recalculated as demand changes; explicit settings let the player choose a different reserve or target.

Eligible armies with Auto-refill enabled add their meal requirements to the current owned, unsieged land region's recurring food forecast, five-turn reserve and ten-turn target. Multiple visiting armies add together. Moving away, pausing Auto, embarking or losing local eligibility removes that region's army demand. Forecasts assume the current armies stay; they do not predict marching orders.

### What Keep protects

| Action | Treatment of reserves |
|---|---|
| Scripted exports, internal shipments and selling | Use removable stock above Keep, including automatic reserves for local armies |
| Army loading | An army standing in the settlement can consume the army portion of Auto Keep and all but one turn of the settlement's own (since 2026-11-20), while retaining five turns of named inputs and explicit per-resource Keep |
| Supply carts | Consume only the army portion of Auto Keep: the source keeps five turns of its own demand, named inputs and explicit Keep |
| Optional processing | Inputs must remain affordable above Keep |
| Sustained services | Preserve five turns of base essential/province-supply demand; ignore explicit Keep and named-input reservations for their own payment |
| Settlement meals, province-supply payments, recruitment, manual orders, events and Workshop purchases | Can spend held stock, including reserves |

Keep is therefore a logistics policy, not a universal spending prohibition. A large manual purchase can still leave a settlement below its preferred reserve.

Forecasts combine known production, recurring use and committed incoming cargo. They are estimates, not promises of future imports, successful processing batches or safety from plunder. Opening previews does not spend goods or advance the economy. History retains **20 turns**.

## Trade, duty and selling

### Three different trade systems

| System | What it does |
|---|---|
| Native CA trade | Continues to calculate normal trade income from agreements and production |
| Scripted stock trade | Moves actual stored goods between treaty partners to meet recipient targets |
| Optional Grand Trade Exchange | Supplies its own market, prices and investments; installed separately |

Scripted stock trade runs on the exporter's turn. For each good and partner it selects the exporter's cheapest store holding that good (the lowest local price; ties go to the one with more to spare, then the region key), then sends up to **5%** of what that store can spare by default, rounded down but never under 1 while it has any to spare (since 2026-10-30; rounded down to 0, half the computers' spare goods on open roads moved nothing). Before 2026-10-24 it took the store with the largest removable surplus, which is usually a large, comfortable capital. The recipient's target deficit and free space limit the transfer. Since 2026-10-24 a good also moves only uphill: the partner capital's local price must be at least the source store's buy price ([Local prices](#local-prices-2026-10-24)), so two comfortable stores trade nothing. A store with no price on either side moves nothing. Since 2026-10-24 the goods no longer arrive at once: they leave as a convoy that travels the road to the partner's home capital ([Cargo on the road](#cargo-on-the-road-2026-10-24)).

For example, 100 removable units permit a five-unit export at the default rate, provided the partner needs five and can store them. The calculation does not export 5% of the entire realm's combined holdings from every settlement.

The Trade tab supports per-resource import and export holds. Export holds also use production-marker effects to suppress the corresponding production available for native export; they do not delete existing stores. Import holds stop scripted partner imports and partner contract carts. Either hold also stops the faction's own carts of that good, because every cart goes through `F.ship`, which checks both: manual Send here, standing supply and army relief (flows harness: "relief respects export hold", "relief respects import hold"). Since 2026-11-10 `F.send_plan` checks them too, so Send here greys out with the reason instead of doing nothing. Import duty is paid either way.

### Trade reach (2026-10-22)

An agreement moves stored goods and import duty only while **a road joins the two home capitals that takes no more than the reach** (default **6 turns**, 1–10, at 40 hexes a turn, so 240 hexes) **and keeps off land hostile to either side**. Hostile land is a region owned by a faction at war with either partner, by rebels, or by a faction whose attitude to either partner is **-70 or worse** (the diplomacy screen's "very unfriendly"). The partners' own regions never count. The road is a hex search on the installed map's pathfinding grid (`R.reach` in `terrain_routes.lua`), with hostile land as a wall and the reach as a length limit, so one search answers both "too far" and "cut off by enemy lands"; the reason is the second when a road through hostile land would have been short enough. A map with no generated grid never stops trade.

The answer is worked out once per pair per turn by whichever partner's turn start asks first, which is the same on every machine. The Trade tab lists the partners cut off, with why, in a **Trade cut off** row under Import duty. On the 3D map an agreement that is cut off draws no line, and one that runs draws the road the trade uses. **Native CA trade income is not affected**: the engine pays it from the agreement itself, and the only lever there is the per-good, faction-wide export hold.

Timing measured offline on the Immortal Empires grid (stock Lua 5.1, no engine lookups): an open road 7 ms, a detour round enemy land 29 ms, a capital ringed by enemies 10 ms, the worst case found (a long enemy wall) 101 ms at 6 turns and 348 ms at 10. A pair further apart than the reach in a straight line is rejected before any search. In game (vanilla Immortal Empires, 2026-10-22) a search took 9-341 ms from Uzkulak and 746 ms at worst (Altdorf to Karak Norn, cut off by enemy land); 12 agreements cost 1.3 s at the player's turn start. With "goods move between other factions" on (the default) computer-to-computer agreements are judged too, and 42 of them took about 4 s of one end turn, 7.6 s in a 20-partner test. Since 2026-10-23 the native grid edges are decoded once per hex and reused, which took the same 107 pairs from 7.4 s to 4.0 s warm with identical answers. **The author decided on 2026-10-23 to keep computer-only pairs on the full rule for now.** The recorded alternatives were caching a computer-only pair's answer for a few turns, or skipping the rule between two computer factions. **On 2026-11-11 the author approved the first, together with a limit on searching** ([Turn-start limits for computer factions](#turn-start-limits-for-computer-factions-2026-11-11)).

Reach answers are dropped and worked out again the same turn when war is declared, on a positive or negative diplomatic event, and when a region changes owner (`F.invalidate_reach`, 2026-10-23). Queued route searches and the bundled road network are dropped with them. An attitude change made by script without one of those events waits for the next turn's answer.

**Kept answers (2026-10-29).** Working an answer out again no longer means searching again. `R.reach` keeps each road's answer with the verdict of every region its search looked at, and gives it again while each of those regions still judges the same (`R.unchanged`). The search depends on the terrain and those verdicts and nothing else, so a kept answer is the one a new search would give: the rule, every answer and every road are unchanged, and machines agree whatever each has kept. A war, a capture or an attitude crossing -70 searches again only the pairs whose search touched that land. The road through hostile land as well, which only names the reason, depends on terrain alone and is kept for the campaign; a pair with no road even through it answers "too far" without the walled search. Offline (the Immortal Empires grid, 120 pairs at 6 turns, a stub world): a round with nothing changed 7.7 s to 44 ms, one war changed 120 ms, a cold round (the first after a load) 9.7 s to 7.4 s, every answer and road identical. In game, on the 10-24 fixture, the computers' turn handlers went from 12.4-14.5 s to 6.2 s in the first round after a load and 4.2 s in the next. [TRADE_RESOURCES.md §53](TRADE_RESOURCES.md#53-kept-reach-answers-2026-10-29).

#### Turn-start limits for computer factions (2026-11-11)

Players on Immortal Empires Expanded reported the game stopping at the end of a turn and the map hitching after a trade agreement. Measured with their mod list ([the reports](sessions/WORKSHOP_REPORTS_20261111_RESOURCE_OVERHAUL.md#the-freezes-measured-in-game-2026-11-11)), one computer's turn start took up to 4.4 s inside one frame, and one round 54 s. Most of it was pricing: `F.price` asked the Exchange one good at a time, and each ask walked every house's diplomacy again (8.5 ms a good, 0.5 s for one faction's 58). The rest was road searches: each ran to its end at once, and a kept answer for a computer pair was searched again whenever any region along it changed its verdict. On a map with 350 factions that happens almost every turn.

- **Prices, one pass a faction.** Inside a turn start (`F.price_cache`, set by `F.on_faction_turn_start`) and inside one trade preview (`F.trade`, which wraps `F.trade_round`), a faction's prices are worked out once for all goods under one Exchange guild hold (`F.exchange_prices`: `EX.hold_guild` inside `EX.with_player`, which itself clears the hold) and kept for that pass. Exact, because the Resource Overhaul only reads the Exchange (`sell_price`, `lot`, `with_player`, `who`) and never trades on it, so no price moves inside a pass. A good the Exchange cannot price falls back to `DERPY_MR_FLOWS_SELL_RATE` alone. 58 goods: 14 ms held against 0.5 s one at a time, same prices.
- **An allowance of hexes.** A computer faction's turn start may search **10,000 hexes** of road in all (`F.SEARCH_HEXES`), about 0.12 s at 12 µs a hex in game. It covers trade reach, duty and its own carts. A search that runs out stops where it is and answers nil (`R.run`, `R.reach_jobs`, `R.journey_jobs`). The next ask for that road continues from there, whichever partner's turn it is. Until it finishes, the pair counts as out of reach: no goods, no duty. A computer's cart whose road is still being searched leaves without one, on the two-spot route it took before roads. Counted in hexes rather than seconds, so every machine stops at the same hex.
- **Kept roads trusted for five turns.** A kept answer between two computers is given again unchecked for **5 turns** (`F.REACH_KEEP`), as long as both ends keep their owners. After that it is checked as before (`R.fresh`). A war somewhere along a computer's road reaches its trade up to five turns late.
- **Players are never limited.** A pair with a player in it is worked out in full at the turn start, even during a computer's turn, and a player's kept road is checked every time.
- **The map.** Its search ('show') stops after **2,000 hexes** a call (`F.SHOW_HEXES`), for any pair. A line still being worked out stays up, and the map asks for it again on the next tick.
- **Searches nobody asks about** are dropped once they are over a turn old, when the next search starts.

- **The map's trade preview.** `R.renew_plan` previews a computer seller's whole trade once a turn (`R.plan_fresh`, cleared in `R.new_turn`) instead of every 20 ticks; only the player's own preview keeps renewing, since the player's stores move during the turn.

Measured on the reporters' list, IEE turn-6 autosave, the first round after a load: the computers' turn starts went from 12.8-53.8 s a round (worst faction 0.85-4.4 s) to 7.8 s (worst 0.18 s); on the player's turn the map's worst frame gap went from 57-85 ms every few seconds to 16 ms.

**Dragging the map (2026-10-29).** A camera move only places what is near the camera, from the last refresh's links, goods and shared stretches. The full refresh (links, cart goods from trade previews) runs on a change, and on the 2.5 s timer once the camera is still. [TRADE_RESOURCES.md §54](TRADE_RESOURCES.md#54-map-redraw-while-dragging-2026-10-29).

**The map at a war or diplomatic event (2026-10-30).** Every such event clears the reach answers and asks the map to check its roads again. Nothing is drawn differently until an answer actually moves:

- **Roads.** A shown road whose regions all still judge the same is given back unsearched (`R.path`, as `R.reach`), and a changed one keeps its old line until the new search lands.
- **Agreement lines.** An agreement whose new reach answer is still being worked out keeps its last line.
- **Network.** It is bundled again only when a road or a link really changes, and at the player's turn.
- **Cart goods.** Their trade previews are kept, and one seller is renewed every 2 s. A player's action through the panel (a trade switch, a stock rule, a sale, an order) has them all worked out again on the next tick. Since 2026-11-11 each computer seller is renewed only once in the player's turn, because its stores change only at its own turn start. A large partner's preview had cost 57-85 ms every few seconds on IEE. After that, only the player's own preview is renewed, since a recruit changes it and nothing reports that. A partner's carts to the player can therefore lag behind a recruit until the next turn.

In game, the map's share of the computers' turns fell from 9 to 12 s a round to 0.74 s, and a still camera's timed refresh from 37 to 62 ms to 10 ms at most. [TRADE_RESOURCES.md §55](TRADE_RESOURCES.md#55-route-map-during-the-computers-turns-2026-10-30).

### Local prices (2026-10-24)

Each store prices each good from its own stock. The **base** is the per-unit price Sell has always used: the Exchange's sell price when a compatible Exchange is installed, otherwise **1, 2, 3, 4 or 5 gold** by category. The base is multiplied by **25% to 175%**:

- **A bulk good this settlement uses up** (it has a recurring use for the category): cover is the category's total stock divided by its use per turn, rounded down to whole turns. Any good of the category counts, because any of them feeds that use. The multiplier is `floor(75 * imbalance / 100) + 100`, with `imbalance = clamp(floor((10 - cover) * 100 / 10), -100, 100)`. Ten turns is the import target (`F.SHIP.ai_on`).
- **Any other good** (rare, or a category the settlement does not use): `imbalance = clamp(100 - floor(held * 200 / capacity), -100, 100)`, so empty is 175%, half full 100% and full 25%.
- **No pool or no room** for the good: no price. Nothing is sold from that store, and a contract or trade that needs a price there does not move.

The five pinned points on the cover rule:

| Cover (turns) | 0 | 5 | 10 | 15 | 20 or more |
|---|---|---|---|---|---|
| Multiplier | 175% | 137% | 100% | 62% | 25% |

Prices are whole **hundredths of a gold** in the model and the save (`F.PCT = 100`): `price = floor(floor(base * 100) * mult / 100)`. A buyer pays `floor(price * 110 / 100)` and a seller gets `floor(price * 100 / 110)` (`F.SPREAD = 10`), so a round trip loses about 17%. Gold for `n` units is `floor(n * price / 100)`. A full war-materials store prices at 0.75, buyers pay 0.82, sellers get 0.68, and ten units at 0.75 are 7 gold. Nothing is stored: the price is worked out from the stock view each time it is read, so a reload cannot disagree with a live game. Every constant sits right of its operator, because the game's compiler miscompiles a literal on the left.

`F.quote(faction, region, stem)` returns `price, buy, sell, mult, base` and `cover` or `fullness`. The Resource Vault reads it and never repeats the formula: the settlement view and the good drill-down have a **Price** column, the full mark sits in the Held / Space cell, and the price tooltip reads, for example, "The price is 0.75 instead of 3.00." then "It is cheap because the stores hold 20 turns of war materials." then "You buy for 0.82 and sell for 0.68." A good's Trade rules show "Price at capital", the figure partners' stores are compared with.

Each store is priced at its own faction's base. Without the Exchange every faction's base is the same category price; with it, the houses' opinion of each faction moves its base, so an agreement's goods also lean toward the faction that values them more. The partner capitals' own prices are not shown yet (deferred to the tolls design).

Import duty, the recruitment draw, the Workshop, army provisions and escorts do not use local prices.

### Cargo on the road (2026-10-24)

At the exporter's turn start, everything it sends one partner that turn leaves together as **one convoy**. The goods are taken from the source stores at once and travel the road the [reach check](#trade-reach-2026-10-22) found between the two capitals, from the exporter's end; no new search is made. Travel time is the road's length in **hexes** at **40 a turn** (`F.ROAD_PER_TURN`), at least one turn and never more than the trade reach (default 6). A bridge (a sea or river crossing) is one point on the road but counts its whole span, as the reach search charged it (`F.road_steps`). On a map with no route grid a convoy takes one turn. What was instant is now at least one turn.

At each of the exporter's turn starts, in the order they left, each convoy:

1. **Returns** if the agreement has ended (war included) or the buyer is dead or has no settlement. The goods go back to the exporter's settlement nearest the convoy. Since 2026-11-19, what that store has no room for goes on to the next nearest, and so on (`F.homes`, `F.store_home`); before, it was lost. An exporter with no settlement loses them, and so does one whose every store is full.
2. **Takes the pair's road of the day** (since 2026-11-01, `F.convoy_on`), when the reach check has an open road for the two capitals that still leaves the exporter's end. It goes the same share of the way along that road, and its due turn stays as it was. A cut-off pair, or a road from a capital that has moved, leaves it on its own road.
3. **Is seized** if an army at war with the exporter stands within **3 hexes** (`F.SHIP.near`) of it. The goods go to the captor's nearest settlement, with the ledger lines a seized shipment gets. A convoy is checked only where it stands at the exporter's turn start, so a one-turn convoy is exposed only at the exporter's capital. There is no escort and no battle.
4. **Arrives** on its due turn, into the buyer's current capital up to its free space; the rest is lost.
5. Otherwise **moves on** to the point that share of the way along the road.

A dead exporter's convoys are removed, goods and all, at the next player's turn start. Cargo on the road counts as incoming at the buyer's capital (`F.ships_to`), so its import need, the forecasts and the next turn's trade see it, and a partner is not sent the same shortfall every turn while the first load travels. Duty is unchanged: paid on what the partner made this turn, arrived or not. Convoys are saved in `F.state.convoys`, each road packed into one string (`"x:y;x:y"`); a save from before this change loads with none, and a malformed record is dropped at load.

**Seeing it.** The Trade tab has a **Cargo on the road** row ("2 out, 1 in") whose tooltip lists the eight that land soonest, with their goods and turn, then "and N more convoys". A good's drill-down lists convoy cargo with what is coming in. The Vault Map and the 3D campaign map draw a convoy marker on the road. The 3D map draws the viewer's own convoys, those bound for the viewer, and a met faction's between two capitals the viewer can see; only near the camera, and only while shipments are shown. A road can change in the middle of a round. The 3D map then draws the marker where step 2 will move the convoy, on the pair's road as drawn that moment, so the marker never sits on yesterday's road. Corridor merging can still draw the dashes up to six tiles off that road (`R.bundle`). Several convoys at one spot on the Vault Map share one marker whose tooltip lists them, and the Vault Map stays framed on the realm. **The turn shown is when the buyer first has the goods**: a computer partner's convoy lands during that partner's turn, after the player's, so a player buying from a computer sees it a turn after the convoy's due turn (`F.convoy_due`).

### Import duty

At the payer's turn, trade partners can receive a duty based on their current production value: **10% by default**, rounded down and capped by the payer's remaining treasury. The value uses native resource trade values, not the Exchange's market quote.

Duty is a gold transfer between factions. It is based on production rather than the exact quantity of stock delivered that turn, and can apply even when a particular import target is already full. It is additional to native treaty income. A partner out of trade reach pays and receives no duty.

### Tolls and blockades (2026-11-02)

**Tolls.** Agreement trade and partner contract carts pay a toll to each faction whose lands their road crosses: the **Tolls** setting's share of the cargo's value per faction (**3% by default**), rounded down, and **at most 15%** for all of them together. The exporter pays for agreement trade; the buyer pays for a contract cart. Internal shipments pay none. These never charge: the two trading factions, rebels, a faction whose Roads edict is Open or Closed, and an ally, vassal or client state of either side. A faction whose lands the road crosses twice is paid once.

Tolls are paid in full or not at all. Agreement trade only sends a good whose price at the partner covers the buying price plus the toll, and a partner whose tolls the exporter cannot pay this turn gets nothing. Guards hired for an earlier partner's cargo count against the same treasury. A contract cart whose tolls the buyer cannot pay does not leave. The tolls are paid when the cargo leaves and are recorded on it.

**Blockades.** An army at war with either side, standing within **3 hexes** of any point of the road, stops that pair's agreement trade, its import duty and its contract carts for the turn. Cargo already on the road goes on. A blockade never reroutes a road. The Trade tab's Trade cut off row names the blocker ("Blockaded by Name"), a contract's status reads "Blockaded", and both maps stop drawing the pair's line until its trade runs again. A blockade is kept in the save for the turn it was seen and the next, so a reload shows and charges the same.

**On screen.** The Trade tab shows last turn's Tolls paid and Tolls received under Import duty, each with a line per faction in its tooltip. A cargo's tooltip lists the tolls it paid. MCT switch **Tolls and blockades** (on); off, nothing pays a toll and nothing is blockaded.

Seen in game 2026-11-02: tolls paid and blockades recorded. Design and checks: [TRADE_RESOURCES.md §64](TRADE_RESOURCES.md#64-tolls-and-blockades-2026-11-02).

### Selling excess

A sale can remove only stock above Keep **and** above half the realm's combined capacity for that good. It is not a button to liquidate every holding.

Since 2026-10-24 the sale draws from the store with the most to spare first (ties by region key), and each store's units are paid at that store's own sell price ([Local prices](#local-prices-2026-10-24)). Each store's gold is rounded down on its own, and a store whose share rounds to 0 gold sells nothing. A realm of full stores sells cheap. The Sell tooltip gives the average price a unit, names up to eight stores with their amounts and prices, then counts the rest. Selling creates gold; it does not create an internal shipment or a new diplomatic contract.

## Shipments and capture

### Internal shipments

Manual **Send here**, standing province supply and recurring named orders move goods between owned settlements. They respect source reserves, import/export holds, destination capacity and incoming commitments. Newly dispatched carts carry at most **100 gross units** and take their saved road's length in **hexes at 40 a turn, 1 to 6 owner turns**, saved at dispatch (since 2026-10-24; before, the straight-line distance). A cart with no saved road, and the panel's estimate before dispatch, use the longer of the two coordinate spans over 40, a lower bound on any road, which the panel shows as "at least N turns". Each loses **10% of its dispatched amount, rounded up**. A 100-unit dispatch therefore carries 90 units to arrival. Existing carts keep their saved due turn, with the former two-turn rule only as a fallback for missing due data.

The default simultaneous limit is **three shipments for a human faction**, configurable from one to ten, and **one for AI**. Cargo leaves the source immediately. On supported maps, new shipments save a traversable road at dispatch, preferring detours around hostile territory. At each owner turn the cargo, caravan scene and interception trigger advance to the same point along that saved road. The 3D line and Vault Map use that road too. Travel time comes from that road (above); movement is per turn, without continuous animation. Older shipments, unsupported maps and failed searches retain the former source/destination staging. A saved journey is not rerouted when diplomacy changes. Separately, up to sixteen rigid vehicles provide nearby visual traffic: minecarts on land and [low-poly boats at sea](sessions/HANDOFF_20261023_LOW_POLY_TRADE_BOATS.md). [Supplier culture chooses nine land families and 23 ship styles](sessions/HANDOFF_20261023_FACTION_TRADE_VEHICLES.md), with shared land fallbacks where needed. Each model retains only its final LOD (up to 1,909 triangles and four meshes), except the wooden, Dwarf, High Elf and Dark Elf carts, which since 2026-11-15 use CA's full-detail mesh; every model shares the total sixteen-vehicle cap, and reuses native textures and the existing movement callback. Empty returns retain their prior supplier vehicle. No FPS delta has been measured. They glide between points and turn back at endpoints; they do not represent the precise location of an interceptable shipment. Every route in view gets one vehicle before any route gets a second, return vehicle. Vehicles depart independently, keep four hexes apart along shared hexes, reverse at the destination and return within the same campaign turn. A one-way route drives no empty leg. Animation never moves stock. [Cargo selection previews the real allocator](sessions/HANDOFF_20261023_TRADE_TRAFFIC_ACCURACY.md), respecting switches, reserves, recipient demand/capacity, incoming cargo, rate/rounding and ordered shared surplus. Empty returns carry no resource icon; zero-flow agreements retain the road without vehicles. No skeletal or wheel animation is played. This display runs only in single player.

Standing supply pulls eligible category goods from owned minor settlements in the same province. It starts replenishing below five payments' worth at the capital, counting incoming cargo, and aims toward ten payments' worth. The normal shipment cap and travel loss still apply.

If the destination is lost, arriving cargo tries the owner's settlement nearest the original destination. Without a surviving recipient settlement it is lost. Capacity still limits delivery.

### Recurring named orders and paid contracts

Click a settlement resource, or open a resource's Trade rules, to choose an owned or treaty-partner source. **Create** accepts the displayed destination, named good, net stock target and gross batch cap. Edit the order under **Spending**: target steps by ten (minimum one), batch is 2–100, and each control's default is 100. Up to 50 orders per buyer; identical source/destination/good orders cannot be duplicated. Pause stops future dispatch; Cancel removes the order.

**Which goods a settlement lists (2026-11-20).** Ordering starts from a row in the settlement's stores, and a settlement lists the goods it holds or makes, a recipe's inputs (since 2026-11-12), and since 2026-11-20 every common good of a category it uses each turn that another of your settlements holds or makes (`S.needed_goods`, from `F.recurring_use`: its own meals, armies refilling there, province supplies). Before that, a settlement that held and made no food had no food row to order with, even while another settlement held grain (a Workshop report). Rare goods and goods nobody in the realm holds stay off the list, because all fourteen common provisions in every settlement buried it.

Each owner turn, an enabled order requests only `target - local stock - committed net cargo`, limited by free capacity, source Keep, holds and cart space. At most one dispatch per order per turn. A named order replaces standing category dispatch to that destination, including while paused until cancelled. Multiple sources share incoming reservations. There are no independently enabled AI purchase contracts; existing AI standing supply and army relief use the new cart bounds.

An internal order costs no gold, so a faction in debt still sends one. A **partner contract** requires a current trade agreement, a buyer-owned destination and trade reach between its own source and destination settlements (status "Too far for trade" or "Cut off by enemy lands"; cargo already on the road still arrives). Since 2026-10-24 nothing is priced at creation: **each cart is charged, at dispatch, the source store's buy price or what the goods would sell for at the buyer's destination store, whichever is more** (`F.cart_price`, [Local prices](#local-prices-2026-10-24)), saved on the cart in hundredths. A contract drawing on a store that is running low pays more for each batch. The second figure stops a loop: without it, buying a full partner store's goods at 1.37 and selling them from your own store at 4.18 made about 2.80 gold a unit every turn. The cost of that rule: a contract filling an empty store pays what the goods sell for there, up to 1.59 times the base, however full the seller is. A source with no pool for the good refuses with "No price at the source". The order's detail shows "Price per delivered unit", the last cart's price, or "Set per cart" before the first; its tooltip gives the next cart's price. Carts saved before this change keep their old whole-gold rate, converted to hundredths on load. The buyer owns the cart and escort. Its seller and recipient are saved separately.

Only a dispatched batch reserves gold: native treasury is debited once for its maximum net delivery, `floor(net * price / 100)` whole gold, with a saved escrow balance. Arrival pays the seller `min(escrow, floor(delivered * price / 100))`. Dispatch verifies both native gold and source-goods debits. The seller receives payment only for cargo actually credited at arrival. Cargo above arrival capacity is lost and its gold refunds the buyer; free general trade counts committed cargo rather than filling that same deficit twice. Existing import duty remains separate and unchanged.

Seizure refunds unpaid escrow and transfers net cargo under the normal capture rule. Cancellation, treaty loss/war, a captured destination or dead party returns remaining net cargo immediately to the seller's original owned settlement or nearest owned fallback and refunds the buyer. Capacity can destroy excess return cargo; a dead seller cannot receive cargo. A dead refund/payment recipient's gold is recorded as lost, never credited to another faction. Settlement and cargo removal are idempotent. Pause does not recall travelling cargo. Cancelling an internal order leaves its already dispatched carts travelling normally.

### Escorts and interception

Threatened shipments can trigger escort battles. Escort strength scales with cargo and campaign progress. Players can receive attack/defence choices; disabling escorts or encountering unsupported battle situations leaves the underlying seizure rules in effect.

Only **one escort battle can start in an owner's turn-start sequence**. Other threatened carts may be seized without a second battle. Escort support is therefore not a guarantee that every cart receives a playable defence.

**A raid's battle starts from the dilemma (checked 2026-11-19).** CA's forced-battle manager spawns the escort and makes its own `cm:force_attack_of_opportunity` 0.05 s later, and in game that started the battle every time, with the raider at full movement or at none. A Workshop report of a raid battle that never starts (Slize, 2026-11-19) is not explained. A first test seemed to confirm it, but the failure came from the test's own wrapper on that call (`sessions/LIVE_TEST_20261119_RO_WORKSHOP_BUGS.md`).

**A cart on its settlement cannot be raided.** A new cart sits on its sending settlement until its first step at the owner's turn start, and there is usually no tile an army can stand on within the marker's 2 hexes of a settlement. A cart on a route due in one turn arrives before it can be reached.

Seized cargo goes to the captor's nearest settlement, subject to capacity. A captor without a settlement cannot retain it.

### Bandits on the roads (2026-11-02)

**When.** Each turn a cargo moves, it can meet trouble on the stretch of road it covered that turn. This holds for agreement trade, contract carts and internal shipments alike. The chance is the stretch's threat times the **Road danger** setting, out of 10,000. At the default 20, a cargo on the most dangerous land meets trouble one turn in five, and on land half as dangerous one turn in ten. Guards halve it. Nothing happens while an army of the cargo's owner or of its buyer stands within **3 hexes** of the cargo. A garrison does not count. Cargo that ends the turn at sea meets nothing.

**Threat** runs from 0 to 100. It is CA's own banditry figure for the regions the stretch crosses, averaged. Where CA gives 0 or nothing, the land's own figure is used instead: 100 for abandoned or rebel-held land, else the region's corruption or its unrest (minus public order), whichever is higher.

**What.** Three encounters. Each comes at most once in **5 turns** to one faction.

| Encounter | When | First choice | Second choice |
|---|---|---|---|
| Bandit Ambush | Threat 30 or more | Fight them: a battle. Win and the cargo goes on; lose and all of it is lost | Let it go: half the cargo is lost, rounded down for each good |
| Highwaymen | Any threat | Pay them: a fifth of the cargo's value, never more than the treasury holds | Refuse: a battle. Lose and all of the cargo is lost |
| A Washed-out Road | Any threat | Wait: the cargo arrives a turn later | Push on: a tenth of the cargo is lost |

**Who is asked.** A player in single player is asked with a dilemma at their turn start, one encounter at a time. A second encounter while one waits for an answer is settled without asking. Computer factions and multiplayer games are never asked: an ambush takes half the cargo, highwaymen are paid and a washout waits. A player whose import from a computer faction is robbed gets the message "Cargo robbed on the road". A player's own supply cart is never asked either, since it is on the road most turns. Since 2026-11-19 the player gets the message "Trouble on a supply road", which says what the cart met: bandits took half its food, highwaymen took a fifth of its value in gold, or a washed-out road made it a turn late. Highwaymen who took no gold, because the treasury was empty, send no message.

**The battle.** The bandits are the bandit faction of the race that owns the region, or CA's Ogre bandits (its caravans' own) where that race has none or its own never come (the Chaos Dwarfs', 2026-11-03). They bring 5 units below threat 50, 8 below 70 and 10 above. The player's guards are a new army rolled from their escort units, as strong as an escort battle's in the same turn and as large as the cargo. After the battle both armies are removed. Only one battle can start in a turn start, and escort battles share that one. When a battle cannot start, the cargo is settled as if the other choice had been taken.

**Guards.** The Trade tab's **Road guards** row hires or dismisses them. While they are hired, every cart and convoy the player sends pays **5%** of its cargo's value as it leaves, and its trouble on the road is half as likely. That includes supply carts, the ones Auto-refill sends as well; since 2026-11-19 an army's Auto-refill and Send supplies tooltips say so while guards are hired. A cargo whose fee the treasury cannot cover leaves without guards. Computer factions hire guards for the turn after any of their cargo crosses land of threat 30 or more, and for that turn too.

MCT switch **Bandits on the roads** (on); off, the roads are safe and the Road guards row is hidden.

Seen in game 2026-11-03 (the Ogre bandits on Chaos Dwarf land, [§69](TRADE_RESOURCES.md#69-thinner-lines-smooth-carts-and-a-lighter-map-2026-11-03)). Design and checks: [TRADE_RESOURCES.md §65](TRADE_RESOURCES.md#65-bandits-on-the-roads-2026-11-02).

### Raiding, sacking and razing

Default plunder rates are **10% for a raid turn**, **50% for a sack** and **50% for a raze**. These take individual goods, including rare goods. A positive rate can take at least one unit from a nonempty holding.

**Sack-and-build options (2026-11-24).** Vampire Coast's "Establish a Pirate Cove" takes half a sack's share, 25% at the default rates, and books it as plundered. Skaven's "Expand Under-Empire" takes nothing. Both follow CA's own loot for those options (`building_loot_mod` 0.5 and 0 in `culture_settlement_occupation_options_tables`). The options share one decision type with the Changeling's cults, so the Pirate Cove is matched by its option id (615256079), which the generator reads from CA's table into `DERPY_MR_FLOWS_COVE`. The capture panel previews the same 25%.

**Norsca's raiders' share (2026-11-21).** Norscan raids, sacks and razes take half as much again: 15%, 75% and 75% at the default rates, and never more than the whole store (`F.RAIDERS_SHARE`, `F.plunder_pct` in `flows.lua`). The army's raid plate and the capture panel show the raised amount, the same number the take then moves. When Norscan and other armies raid one settlement, each plate counts every raider before it at that raider's own rate, so the plates still add up to what the round takes. This is Norsca's race work, a rule rather than a recipe, because Norsca's own currency (Spoils of War) is earned by pillage and goods must not buy it.

Loot is delivered to the attacker's nearest owned settlement. Excess that cannot fit is lost; there is no automatic realm-wide redistribution. Ordinary occupation instead changes ownership of the remaining local pools. Siege-battle snapshots preserve the pre-destruction stock information needed by sack/raze handling.

## Settlement consumption and spending

### Recurring consumption and holding bonuses

An eligible living settlement consumes **two common provisions per settlement level per owner turn** at Normal rations (three at Plenty, one at Rationing: see Trade edicts). Available food can be partially consumed when insufficient; the system does not create food debt or directly damage the settlement.

**On screen (2026-11-10, from a Workshop question: "what exactly consumes my food?").** The Settlements list's tooltip gives each settlement's own meals (`F.settlement_meals`, the forecast's figure). A resource's tooltip in a settlement's stores splits the "uses" figure into its parts, which add up to it: the settlement's own meals, armies refilling there, province supplies and production inputs of that category (`F.recurring_use` keeps `meals`, `army_need`, `supplied` and `named` apart).

After consumption, holdings determine these bonuses:

| Condition | Benefit |
|---|---|
| At least five more settlement meals in common provisions | +10 province growth; Chaos Dwarfs, who have no growth, get +3 control in the province instead |
| Common war materials total at least 25% of one good's local capacity | +4 melee attack and +4 melee defence for the garrison |
| Common luxuries total at least 25% of one good's local capacity | +3 province control |

These are evaluated from settlement stores. They are separate from the paid province services and the army shortage system.

### Province supplies

Each enabled supply costs **two goods per owned settlement in the province, every owner turn**, paid from the owned province capital. The whole required category payment must be affordable.

| Supply | Goods category | Benefit |
|---|---|---|
| Materials on Hand | Building materials | -25% construction cost |
| Stable Stocked | Mount supplies | -15% cavalry, monster and gyrocopter recruitment cost (CA's caste-wide monster set since 2026-11-01, so Vampire Coast is covered; gyrocopters for the Dwarfs) |
| Arms Stocked | War materials | -15% infantry/artillery recruitment cost |

The benefit is applied to owned settlements in the province. Insufficient stock removes the benefit and **switches the supply off**. Standing supply is the optional shipment order that tries to keep the capital stocked; it is not an instant transfer or a guaranteed payment.

### Realm orders

Each order consumes **200 common goods across the realm**, lasts **five turns**, and has a **ten-turn cooldown**:

| Order | Payment | Benefit |
|---|---|---|
| Festival | Luxuries | +4 province control |
| Muster | War materials | +1 recruitment rank |
| Great Works | Building materials | -20% construction cost |

### Trade edicts (2026-11-02)

Three realm policies sit at the top of the Resources tab. Each has three options, exactly one in force, and the middle one changes nothing. After a change that edict waits 10 turns before it can change again. Nothing else is paid.

| Edict | Option | Effect |
|---|---|---|
| Rations | Plenty | Settlements eat 3 provisions per level. +10 growth in every province; Chaos Dwarfs get +2 control instead |
| | Normal | 2 per level, as before |
| | Rationing | 1 per level. -2 control in every province |
| Workshops | War economy | Processing whose output is Blackpowder, Tools or Leather makes half as much again, rounded down. -10% trade income |
| | Balanced | As before |
| | Merchant | Agreement trade sends twice the MCT share. The recruitment draw takes a quarter more |
| Roads | Open | No tolls on your land. +5% trade income |
| | Tolled | The default: your land charges tolls |
| | Closed | Other factions' roads treat your land as hostile. No tolls. +1 control in every province |

Growth, control and trade income come from one faction effect bundle per non-default option; the meal size, the batch output, the trade share, the recruitment draw and the road verdict are read by the scripts. A Roads change clears the kept reach answers, since it changes the verdict on every region the faction owns. Vampire Counts, Vampire Coast and, since 2026-11-22, the Tomb Kings do not eat from the stores, so they have no Rations row and their Rations cannot change.

Computer factions choose at their turn start, before their meals, under the same cooldown: Rationing below 2 turns of realm food at Normal and Plenty above 15; War economy while at war with the owner of a region next to theirs, Merchant with three or more trade partners and no war, otherwise Balanced; Closed while at war with two or more neighbours, otherwise Tolled. Rebels never count as a war or a neighbour. This follows the "other factions use their stores" switch.

### Scripted opportunities

| Opportunity | Payment and result |
|---|---|
| Feast | 100 local provisions; +5 control and +20 growth for five turns. Not offered to Chaos Dwarfs |
| Full Rations | Chaos Dwarfs' Feast: 100 local provisions; +10 control for five turns |
| Siege Stores | 60 local provisions; siege-attrition protection for two turns |
| Tribute | 50 realm luxuries; improves relations with an eligible peaceful neighbour |
| Arsenal | 50 realm war materials; +1 rank to units in the largest army |
| Restore | 100 local building materials after an eligible capture; repairs buildings and grants +5 control for five turns |
| Enemy Shipment | Attack the shipment's escort or let it pass |
| Smugglers | A store with under 2 turns of food, or else of war materials, when the treasury can pay: 5 turns' worth (at most 100) of its cheapest good of that kind arrives at once, at half again the local buying price, with -3 control in that province for five turns. Computer factions take it too |
| Merchant Guild | A common good above three quarters of the realm's space for it: 20 a turn are sold for 10 turns at a fifth above the local selling price. The offer names the good. The sale ends early on the first turn the realm cannot fill its 20. Computer factions take it too |
| Grain Rot | A store holding 100 grain or more above its safe share, while grain spoils: pay 50 gold and lose a twentieth of that grain, or lose 30% of it. Players only |
| Caravan Master | Some of the player's cargo on a road of threat 30 or more: a twentieth of the value of all their cargo on the road buys 10 turns with no road encounters. Cargo means convoys, shipments and, since 2026-11-19, supply carts. Players only |
| Toll Dispute | The player's Roads edict is Tolled and a faction paid them 50 or more in tolls last turn: open the roads (the Roads edict becomes Open at once and then waits 10 turns) and relations with it improve, or keep the tolls and relations get worse. Players only |
| Blockade Runner | A trade partner's road is blockaded this turn and goods would go to it: a tenth of the cargo's value sends this turn's goods anyway, once a turn. Never offered for a partner this turn's goods already reached. Refused if the trade has lapsed by the answer. The partner's Blockaded line clears. Players only |

Offers have their own eligibility and timing checks. Costs are rechecked when accepted. These scripted opportunities are distinct from CA's natural random dilemmas.

The last six (2026-11-02) share the one-event-in-10-turns rule with the rest. Each needs the Store events switch and the switch of what it reads: Grain Rot needs Spoilage, Caravan Master needs Bandits on the roads, Toll Dispute needs Tolls and blockades and Trade edicts, and Blockade Runner needs Tolls and blockades. Smugglers is paid at the price when it is answered, for what fits in the store. Seen in game 2026-11-02: all six were offered to the player and answered. Design and checks: [TRADE_RESOURCES.md §66](TRADE_RESOURCES.md#66-store-events-2026-11-02).

## Workshop and recruitment

### Rare purchases and settlement upgrades

The Workshop contains **29 rare-item entries, 24 rare-unit entries and eight rare settlement upgrades**. Culture and target requirements restrict what a faction can buy.

Since 2026-11-19 each Workshop row's icon shows what it buys, not the rare good its price already shows (`gen_mr_ui.work_icons()`): an item draws CA's icon for that item, or else its category's; a unit draws its unit-group icon, as CA's unit cards do; an upgrade, an army work and a permanent work draw their bundle's icon; a currency recipe draws the currency; Rations and Drill draws CA's experience icon; Research draws CA's technology icon. The two banners and the lord and hero traits, which CA ships no picture for, keep their good's icon.

| Purchase type | Base goods price | Restrictions |
|---|---|---|
| Rare item | 40 of its rare good +150 common category goods | Each item once per campaign |
| Rare unit | 30 rare +100 common category goods | Eligible culture; pool or direct-army route; pool maximum two |
| Settlement upgrade | 60 rare +200 common category goods | Eligible owned settlement; owner-bound benefit |
| Research | 300 luxuries | Grants 400 research points; ten-turn cooldown |

Upgrades grant regional/province effects rather than adding another production chain: Gromril Gate improves defence/armour; Ithilmar Spire grants control/income; Dragon Bone Shrine grants recruit rank; Sea Dragon Moorings grants income; Black Lotus Gardens improves hero action success; Starwood Grove grants growth; Eyrie reduces recruitment cost; Wyvern Roost reduces local army upkeep by 10% and raises their melee attack by 10 (2026-11-11; before that it was upkeep -5% alone, the weakest upgrade). Their benefits are inactive for a captor who did not purchase them.

Paid pool recruits receive one resource-charge exemption when recruited later, avoiding double payment. Directly granted units do not leave an exemption for the next ordinary recruit.

### Named recipes

There are **37 named recipes**, in addition to the rare purchases above, and six more in the race-mod kits (see Kits for race mods). Exact ingredients matter; unrelated goods in the same category cannot substitute.

| Recipe | Inputs | Result |
|---|---|---|
| Chaos Dwarf conversion | 20 Coal +20 Brimstone +20 Iron | 30 Armaments |
| Skaven conversion | 10 Grain +10 Salted Fish | 4 Food (2026-11-11: was 30 + 30, three times the 5 goods a Food a recruitment shortfall charges) |
| Dwarf conversion | 30 Gold Idols +30 Silver | 30 Oathgold |
| Vampire Coast conversion | 30 Rum +30 Pearls | 50 Infamy, a victory score rather than spending money |
| Rations and Drill | 35 Grain +35 Salt +35 Beer | +1 rank to the target army's units |
| Ammunition Train | 50 Blackpowder +50 Brass | +20% ammunition for five turns |
| Field Forge | 50 Iron +50 Coal | +15 armour for five turns |
| Remounts | 50 Warhorses +50 Animals | +10% replenishment for five turns |
| Medicine Chests | 50 Medicine +50 Wine | 25% attrition resistance for five turns |
| Silk-robed | 50 Silk +50 Dyes +50 Jade | Character trait: +10 diplomacy |
| Steel-shod | 80 Iron +80 Brass | Character trait: +10 armour |
| Well-read | 80 Books +80 Glassware | Character trait: +20% experience |
| Spice-hardened | 60 Spices +60 Incense | Lord trait: +4 leadership, -5% movement |
| Furred and Booted | 60 Furs +60 Wool | Lord trait: 25% attrition resistance |
| Great Granary | 120 each Grain, Salt, Salted Meat, Pottery | Permanent faction +15 growth; grain is safe from spoiling up to half of each store. Not Chaos Dwarfs |
| Great Granary (Chaos Dwarfs) | the same | Permanent +15% Labour gained after battles; grain is safe from spoiling up to half of each store |
| Hall of Records | 150 each Books, Glassware, Silver | Permanent faction +15% research |
| Grand Bazaar | 120 each Silk, Arabyan Carpets, Dyes, Spices | Permanent faction +15% trade income. Not Greenskins |
| Loot Hoard (Greenskins) | 120 each Trinkets, Silver, Gems, Gold Idols | Permanent +15% income from sacking and looting |
| Arsenal | 150 each Iron, Coal, Brass, Blackpowder | Permanent faction -10% army upkeep |
| Royal Stables | 150 each Warhorses, Furs, Tusks, Timber | Permanent faction -20% cavalry recruitment cost. Not Dwarfs, Skaven or Vampire Coast |
| Engineers' Yard (Dwarfs) | 150 each Timber, Iron, Tools, Brass | Permanent -20% artillery recruitment cost |
| Beast Pens (Skaven) | 150 each Animals, Salted Meat, Leather, Timber | Permanent -20% monster recruitment cost |
| Bone Yard (Vampire Coast) | 150 each Tusks, Timber, Salt, Whale Oil | Permanent -20% monster recruitment cost |
| Scrap (Greenskins) | 20 Tools +20 Leather +20 Animals | 5 Scrap |
| Amber (Wood Elves) | 30 Trinkets +30 Furs | 1 Amber (CA's pool holds at most 10) |
| Slave Market (Dark Elves) | 30 Pearls +30 Silk | 80 Slaves |
| Embalming (Tomb Kings) | 20 Salt +20 Cloth +20 Incense | 10 Canopic Jars |
| Ursun's Dens (Kislev) | 150 each Kvas, Furs, Salted Fish, Warhorses | Permanent -20% upkeep for War Bear Riders and Elemental Bears |
| Gunnery School (Empire) | 150 each Blackpowder, Coal, Iron, Timber | Permanent -20% artillery recruitment cost |
| Grail Chapels (Bretonnia) | 150 each Wine, Incense, Silver, Warhorses | Permanent -20% upkeep for Knights of the Realm and Questing Knights |
| Lothern Sea Charter (High Elves) | 120 each Books, Pearls, Glassware, Timber | Permanent +15 diplomatic relations |
| Jade Workshops (Cathay) | 150 each Jade, Porcelain, Leather, Iron | Permanent -20% upkeep for Jade Warriors and Jade Warrior Crossbows |
| Trapping Grounds (Ogres) | 150 each Animals, Rhinox Hides, Leather, Marble | Permanent -20% recruitment cost for Gorgers, Sabretusk Packs, Yhetees, Blood Vultures, Thundertusks and Stonehorns |
| Tended Spawning Pools (Lizardmen) | 150 each Salted Fish, Lustrian Plumes, Gold Idols, Pearls | Permanent -20% monster recruitment cost |
| Hellforged Plate (Warriors of Chaos) | 150 each Iron, Brimstone, Coal, Gems | Permanent -20% upkeep for Chaos Warriors, Chosen, Chaos Knights and Skullcrushers |
| Grave Barrows (Vampire Counts) | 150 each Timber, Iron, Leather, Gems | Permanent -20% upkeep for Skeleton Warriors and Skeleton Spearmen |

**Faction-specific works (2026-11-01).** A race is never offered a work, stores bonus, event or supply that does nothing for it; where the general one would, it gets its own. Growth does nothing for Chaos Dwarfs (author's rule; not one of their vanilla buildings grants growth), Greenskins cannot trade (CA's `factions_without_trade` set), and Dwarfs, Skaven and Vampire Coast have no cavalry. `gen_resource_overhaul.check_reach()` checks every row against CA's tables on each build: each race reached must get at least one working effect, and no Chaos Dwarf row may carry growth. The Chaos Dwarfs' Well fed and Full Rations give control (+3, and +10 for five turns) and not CA's Labour-loss effect. That effect is a display dummy: CA's `wh3_dlc23_labour_loss.lua` takes 3% of a province's Labour a turn at control 50 and up and 5 to 20% below it. Both were seen in game on 2026-11-01.

Conversions have a one-turn wait and require the destination pooled resource to exist and have room for the full output. Army works have a five-turn cooldown per army and recipe; traits are once per character; permanent faction works are once per campaign. There is no Ogre Meat conversion.

**Rations and Drill grants ranks; it does not fill the army-provisions cargo described below.** The event named Arsenal, the permanent Arsenal work and Arms Stocked are separate purchases with different effects.

### Recruitment draw

Normal recruitment consumes resources in addition to native campaign recruitment costs. The base bill is:

`ceil(native custom-battle gold value / 100 × configured recruitment rate)`

The default rate is one. The reference value is the unit's custom-battle/multiplayer value, not its campaign recruitment price.

| Unit caste | Main resource draw |
|---|---|
| Melee/missile infantry | War materials at 1× base |
| Monstrous infantry | War materials at 1.5× base |
| Ordinary cavalry and chariots | Mount supplies at 1× base |
| Monstrous cavalry, war beasts and monsters | Mount supplies at 1.5× base |
| War machines | Half war materials, half building materials; cumulative rounding preserves the total |

Lords, heroes, unknown castes and zero-value units do not receive an invented bill. Units valued at least **1,200** can also require `ceil(value / 400)` of a culture-specific rare good. These include Gromril for Dwarfs, Ithilmar for High Elves, Starwood for Wood Elves and the matching beast goods for several mount-focused cultures. Dark Elf infantry uses Black Lotus rather than Sea Dragon Hide.

Payment draws held goods across the realm. A Chaos Dwarf shortfall first uses one Armament per two missing goods, rounded up; Skaven use one Food per five. There is no Ogre Meat recruitment charge.

**The undead pay nothing (2026-11-19).** Vampire Counts and Vampire Coast recruits, Raise Dead included, take no goods, and neither does their replenishment (`F.equips`, checked in `F.recruit_bill`). Computer settlements of theirs are not restocked for recruits either. A Workshop report of 2026-11-19 found Raise Dead units arriving at 10%, and the live test confirmed it: a Vampire Counts start holds no war goods and makes none, so every recruit arrived at the floor. The undead already ate no meals. It covers every faction `F.family` calls undead, by culture or by subculture name, so Mixu's vampires are covered too, and so are the Tomb Kings since 2026-11-22.

**What is still missing (2026-11-17).** With "Gold pays for recruits" (since 2026-11-20 "Gold pays for troops", ticked by default) off, the recruit arrives understrength: its strength is the share of the bill that goods and currency paid, and never below 10% (`F.HUNGER.recruit_min`). A recruit missing 4 of 7 goods arrives at 3/7 strength and has to regain the rest by replenishing, which costs goods too (below). A computer faction pays the shortfall in gold whatever the switch (the 2026-11-18 AI soak: 61% of its recruits arrived at about 14%). With the switch ticked, which an older save keeps, the remaining shortfall costs gold at twice the cheapest matching good's native unit trade value, capped by available treasury, and the recruit arrives whole. Neither is a debt or a cancellation. The change answers a Workshop comment of 2026-11-16: gold was the escape hatch that made the goods optional.

### Replenishment costs goods (2026-11-17)

Replenishment is the engine's, and no script call stops it, so the bill is taken afterwards (`F.repl_turn`). The script keeps each soldier unit's strength while it is below full (`F.state.repl_h[faction][unit cqi]`, in hundredths of a percent, so the save holds whole numbers; the 11-17 build's fractional `F.state.repl` and `repl_carry` are dropped on the next bill). At the owner's turn start, before the meals, and again at every faction's turn end, it compares each unit with what it kept. A unit that gained is billed "Replenishment cost" percent (default 100) of its own recruit bill for each 100% regained: a 500-gold infantry unit regaining half its strength owes 2.5 war materials. Whole goods are drawn, rounded up, and what a good pays for beyond this turn's gains is kept as credit per faction (`F.state.repl_credit_m`, in thousandths of a good), so many small gains pay what one large gain would: the 2.5 draws 3, and the next half good of gains is already paid.

**Paid before, never owed (2026-11-19).** The 11-18 build drew a whole good only once a carried debt (`F.state.repl_carry_m`) reached one. With empty stores a cheap army therefore kept its gains for a few turns and then lost a whole turn's gain when the debt came due. The live test saw Vampire Counts units gain 7.5%, then lose everything on the turn the debt crossed one good, which fits a Workshop report of armies "stuck around 7.5%". Now the next whole good is drawn up front. Empty stores mean no gain on any turn, and stocked stores pay the same total as before. The 11-18 debt is dropped at the next bill.

**Gold pays for replenishing too (2026-11-20).** Until then the replenishment bill never fell back to gold, so a race that makes none of the goods its troops need could not replenish at all: Greenskins in any of their own regions, Cathay in all but 7 of 46 (the count is in [TRADE_RESOURCES.md §78](TRADE_RESOURCES.md#78-every-race-can-pay-for-its-troops-2026-11-20)). Now the bill's shortfall goes through `F.recruit_short` as a recruit's does: the race's currency first, then gold at twice the cheapest matching good's value when "Gold pays for troops" is ticked (the default since 2026-11-20), and always for a computer faction. A treasury too small pays what it has, and the bill takes back the share of the gain it could not pay for (`F.recruit_short`'s fifth return value). A recruit still arrives whole when its gold runs short, as before. The gold is booked into the Spending tab's recruit line.

**Merged, not regained (2026-11-19).** A merge moves strength between two units of the same kind in one army, and the bill used to read the rise as replenishment. With nothing to pay, it took the rise back, and the entities that came over were lost (seen in game: two Dwarf Warriors units at 10 entities each, merged into one of 20, were back to 10 after the turn ended). Now a merge is never billed. A merge that empties a unit fires `UnitMergedAndDestroyed`, and `F.on_unit_merged` adds the strength kept for the unit that went (full if none was kept) to the unit it went into. A merge that leaves both units standing fires no event, so at the turn end (`F.repl_turn_end`) what a unit lost since the last bill first pays for a gain of the same unit key in the same army. That offset runs only at the turn end, because merges happen in the owner's turn and the engine replenishes before its turn start. A battle lost during the computers' turns therefore pays for no sibling unit's replenishment. Since 2026-11-20 a battle's losses are noted when the battle ends (below), so a battle in the owner's own turn pays for nothing at the turn end either.

**A battle is read when it ends (2026-11-20).** The kept strength used to date from the last bill, so a battle's losses were first seen at the next bill, after the engine had already regained part of them. That regain read as part of the loss and went unbilled: in the live test of 2026-11-20 Gnashrak attacked Thorgrim during the computers' turns, and the next turn start billed nothing. Now `F.repl_after_battle` runs on `BattleCompleted`. It walks CA's pending battle cache (every attacking and defending army, reinforcements included) and lowers each unit's kept strength to what the unit holds when the battle ends. It never raises one, so a heal during the battle above the old reading is still billed as a regain, and an army destroyed in the battle is passed over. The remaining gap: CA's "replenish_force_post_battle_win" bonus heals on `CharacterCompletedBattle`, and if that lands before `BattleCompleted`, its heal up to the pre-battle strength is free.

The race's currency covers a shortfall as it does a recruit's. Whatever is still unpaid is taken back from every unit that gained, in proportion: half the bill paid, each unit keeps half its gain. Lords' and heroes' units, units first seen below full, and losses are never billed. An army starving under "Hunger weakens armies" keeps nothing it regained and pays nothing. Garrisons, caravans, convoys, schemers and Ogre camps are left out, as they are for provisions.

The engine replenishes before the turn-start listeners (measured 2026-11-17), so a gain is billed at the owner's turn start, before the player sees it. The turn-end bill is a guard for strength regained during the turn. A recruit that arrives understrength has its strength kept at once, so what it regains is billed like any other gain. The bill draws from the same realm stores and under the same switches as recruitment ("Other factions use their stores" for computer factions). A Replenishment cost of 0 with hunger off turns the whole step off and clears what it kept.

## Processing and services

### Local processing (#3)

Processing adds optional batches on top of passive production. The global setting defaults on; individual player recipes must be enabled in the settlement view.

The current catalog has eleven recipes and twenty province services, plus eight services in the race-mod kits.

| Recipe | Eligible producer | One batch |
|---|---|---|
| Brewing | Dwarf taverns, Empire basic industry, Bretonnian extra farm chain | 12 Grain → 8 Beer |
| Preservation | Ogre hunting/farm chain | 8 Animals +4 Salt → 8 Salted Meat |
| Powder | Eligible Dwarf/Chaos Dwarf industry, furnace or assembly buildings; Skaven engineers' and weapon teams' chains | 8 Coal +4 Brimstone → 8 Blackpowder |
| Printing | Empire basic industry | 8 Timber +4 Dyes → 8 Books |
| Carpet weaving | Cathay Yin income chain | 8 Wool +4 Dyes → 8 Arabyan Carpets |
| Campaign biscuits | Eligible Dwarf, human and elf farms; Chaos Dwarf living quarters | 8 Grain +2 Salt → 12 Hardtack |
| Hide curing | Eligible human/elf crafts and Lizardmen, Wood Elf or Ogre farms/hunts; Norsca's Fur Stash and Beast Tanner, and its kennels | 6 Animals +2 Salt → 8 Leather |
| Plain weaving | Eligible human, High Elf, Dark Elf and Lizardmen craft chains; the Tomb Kings' Charnel Plaza | 8 Wool → 8 Cloth |
| Toolmaking | Eligible Dwarf/Chaos Dwarf, Empire and Cathay industry | 6 Iron +2 Timber → 8 Tools |
| Kvas brewing | Kislev's farmstead chain (`wh3_main_ksl_growth_xp`) | 10 Grain → 8 Kvas |
| Obsidian knapping | Lizardmen industry (Skink Favelas and up) | 8 Obsidian → 8 Tools |

Each enabled recipe runs at most once per owner turn. The settlement must still be owned, culture-eligible and have a fully healthy eligible building. All inputs must be available locally above Keep, and the entire output must fit. A blocked batch charges nothing. Ownership changes clear the local orders; eligibility is checked again before execution.

When a settlement has no undamaged building for a recipe, the recipe's tooltip names the buildings that run it, on both the settlement page and the Production tab (`S.economy_why`, since 2026-11-15). Before, the settlement page said "No workshop" and nothing else.

Processing inputs enter automatic stock policy. Its output is conditional and should not be treated as guaranteed production in a forecast.

Computer factions run a recipe or service only while two batches can be paid and the output is under its target. Since 2026-10-30, when they cannot pay two, a cart comes from the faction's fullest other store, filled toward ten batches, the way army relief ships food. Every short input must be coverable, or no cart goes. It shares the one-cart limit with relief and province supplies, and the player is never sent one ([TRADE_RESOURCES.md §56](TRADE_RESOURCES.md#56-computer-trade-and-workshop-inputs-2026-10-30)).

### Sustained province services (#4)

Services are enabled at an owned province capital, with **one selected service per province**. The global setting defaults on; player selections start off. Each full local basket buys that turn's benefit.

| Service | Culture | Per-turn payment | Benefit |
|---|---|---|---|
| Drinking Halls | Dwarfs | 4 Beer +1 Pipeweed | +2 province control |
| Civic Records | Empire | 2 Books +1 Glassware | +5 province growth |
| Tea Houses | Cathay | 3 Tea +1 Porcelain | +2 province control |
| Village feasts | Bretonnia | 3 Wine +2 Salted Meat | +2 province control |
| Scholars' halls | High Elves | 2 Books +1 Trinkets | +5 province growth |
| Factory mess | Chaos Dwarfs | 3 Salted Meat +2 Beer | +2 province control |
| Grog shops | Vampire Coast | 3 Rum +1 Salted Fish | +2 province control |
| Breeding warrens | Skaven | 4 Salted Meat | +5 province growth |
| Fight pits | Greenskins | 3 Salted Meat +1 Animals | +2 province control |
| Shrine offerings | Kislev | 3 Kvas +1 Amber | +2 province control |
| Seasonal revels | Wood Elves | 3 Wine +1 Trinkets | +5 province growth |
| Shrines of Khaine | Dark Elves | 3 Wine +1 Dyes | +2 province control |
| Gut feasts | Ogres | 3 Salted Meat +2 Spices | +2 province control |
| Temple tribute | Lizardmen | 2 Gold Idols +1 Lustrian Plumes | +5 province growth |
| Mead-hall feasts | Norsca | 3 Mead +2 Salted Meat | +2 province control |
| Altars of the Dark Gods | Warriors of Chaos | 3 Gems | +2 province control |
| Crypt rites | Vampire Counts | 3 Timber | +2 province control |
| Mortuary rites | Tomb Kings | 2 Incense +1 Salt | +2 province control |
| Builders' yards | All fifteen supported living store cultures, and since 2026-11-22 the seven living race mods | 2 Tools +1 Cloth | -5% own-province construction cost |
| Field hospitals | All fifteen supported living store cultures, and since 2026-11-22 the seven living race mods | 2 Cloth +1 Leather +1 Medicine | +3% replenishment for own armies in the province |

Services preserve five turns of base essential/province-supply demand when deciding whether payment is safe. They do not enforce the player's explicit Keep as an absolute payment floor. A missing basket removes the bonus but **leaves the service enabled**, so it can resume when goods arrive. Disabling the service or losing eligibility removes its effect.

Services, province supplies and stock-holding bonuses can coexist. They have distinct costs and shortage behaviour.

### The race kit (2026-11-21)

Every race that keeps stores has exactly one race service and exactly one race work, and both are priced only in goods that race's own buildings make in its home regions. `gen_resource_overhaul.check_race_kit()` asserts this on every build. `race_makes()` counts a good for a race when three things hold. A chain of the race carries a production row for it, CA's or this pack's. A region the race starts in on Immortal Empires has a slot template that permits that chain. For this pack's rows, the row's own source must also fire in that region: its port, its deposit and its regional condition. Home means the starting regions on Immortal Empires only, so Ogre tusks do not count (none of the 22 Ogre regions there has ivory). Five older rows are known exceptions (`KIT_IMPORTED`). The Factory mess needs Beer, which no Chaos Dwarf building brews. The Armaments conversion needs Iron, which Chaos Dwarfs get only from the Zharr Exchange's grant. The Skaven Food conversion needs Grain, because Skaven have no farm, and Salted Fish, because no Skaven home region has a harbour. The Drinking halls need Pipeweed, which the Dwarfs buy from the Moot. Each of these has to come in by trade or plunder. Crafts are not held to this floor, because one craft is one recipe for every race that has it. Two of the race kit's crafts take imported goods: Skaven powder mixing needs Brimstone, and Norsca's hide curing needs Animals and Salt, which Norsca can raid for. The race work is a currency recipe where CA gives every faction of the race the pool, which was measured on the bridge on 2026-11-21. Otherwise it is a permanent work at the shared works' strength: -20% for one unit class, -10% army-wide upkeep, or +15 for anything else (`lasting_band`). Kislev's Devotion is held by none of the six living Kislev factions, so Kislev's work is Ursun's Dens. Every other currency recipe costs 60 goods in all, once a turn (`CURRENCY_BAND`); Chaos Dwarf Armaments and Skaven Food are priced at the rate a recruitment shortfall charges instead. Norsca's race work is the raiders' share above, and the build checks that `flows.lua` still carries it (`check_kit_rules`).

| Race | Race service | Race work | Crafts added |
|---|---|---|---|
| Dwarfs | Drinking halls | Oathgold | - |
| Chaos Dwarfs | Factory mess | Armaments | - |
| Vampire Coast | Grog shops | Infamy | - |
| Skaven | Breeding warrens | Food | Powder at Clan Skryre's chains |
| Greenskins | Fight pits | Scrap | - |
| Kislev | Shrine offerings | Ursun's Dens | Kvas brewing |
| Wood Elves | Seasonal revels | Amber | - |
| Dark Elves | Shrines of Khaine | Slave Market | - |
| Empire | Civic records | Gunnery School | - |
| Bretonnia | Village feasts | Grail Chapels | - |
| High Elves | Scholars' halls | Lothern Sea Charter | - |
| Cathay | Tea houses | Jade Workshops | - |
| Ogres | Gut feasts | Trapping Grounds | - |
| Lizardmen | Temple tribute | Tended Spawning Pools | Obsidian knapping |
| Norsca | Mead-hall feasts | Raiders' share (a rule) | Hide curing |
| Warriors of Chaos | Altars of the Dark Gods | Hellforged Plate | - |
| Vampire Counts | Crypt rites | Grave Barrows | - |
| Tomb Kings | Mortuary rites | Embalming | Plain weaving at the Charnel Plaza |

The Tomb Kings joined on 2026-11-22 (the design's Phase 3). They keep stores and trade like the Vampire Counts, eat no meals and pay no goods for troops. Their kit is priced in what the Mortuary Cult embalms with. Mortuary rites costs 2 incense and 1 salt a turn for +2 control. Embalming makes 10 Canopic Jars from 20 salt, 20 cloth and 20 incense once a turn, which is one turn of a Royal Burial Chamber, CA's top Canopic Jar maker that every Tomb Kings faction can build. Two of their buildings gained production for it, each picked by its CA name and description: the Charnel Plaza (the market district) makes cloth as every craft building does, and the Mortuary House makes incense where incense grows, in the deserts of Nehekhara and Araby. Their Plain weaving runs on imported wool, because no Tomb Kings home region grows any.

### Kits for race mods (2026-11-22)

Eight race mods get a kit inside the main pack, with no production and no submod (the design's Phase 4b; Phase 4's submods were dropped). A kit opens only when its race mod is installed, with one exception: CA's own Southern Realms subculture (`wh_main_sc_teb_teb`) also reads `teb`, so the vanilla Tilea, Estalia, Border Princes, Pirates of Sartosa, Sudenburg and New World Colonies factions get the Southern Realms kit, Builders' yards and Field hospitals in every campaign. Before this they had no race kit and no essential services. A race mod's keys appear only in Lua strings and loc, never in a DB row, because a DB row naming a key that only an unloaded mod defines makes the game refuse the whole pack; `check_no_mod_keys()` fails the build if one ever does. The race is read from the faction's subculture first (`MOD_RACES`, emitted as `DERPY_MR_FLOWS_SUBCULTURE_TOKEN`) and only then from its culture, because MIXER re-declares several of these subcultures under CA cultures, and which declaration wins depends on load order. A race mod's buildings carry none of this pack's production, so `check_race_kit()` counts every good as made at home for these races, and their kits are priced in goods their homeland could trade for.

| Race mod | Race service | Race work |
|---|---|---|
| Southern Realms | Vineyard festas: 3 wine, 1 pottery, +5 growth | Condottieri Contracts: melee infantry recruitment cost -20% |
| Marienburg | Directorate banquets: 2 spices, 1 wine, +2 control | Harbour Dues: income from ports +15% |
| Fimir | Meargh's rites: 2 incense, 1 animals, +2 control | Raiders' share (a rule) |
| Araby | Spice souks: 3 spices, 1 carpets, +5 growth | Arabian Studs: cavalry upkeep -20% |
| Albion | Truthsayers' moots: 3 mead, 1 amber, +2 control | Woad Dyeing: 6 Woad from 40 dyes and 20 salt |
| Jade-Blooded Vampires | Jade tomb rites: 2 jade, 1 incense, +2 control | Masks of the Jade Court: diplomatic relations +15 |
| Gnoblars | Scavenger feasts: 3 salted meat, 1 trinkets, +2 control | Scrap Heaps: 40 Scrap from 20 iron, 20 tools and 20 trinkets |
| Hung | Kurultai feasts: 3 salted meat, 1 animals, +2 control | Raiders' share (a rule) |

The Jade-Blooded are undead like the Vampire Counts: they keep stores, eat nothing, and lose the Vampire Counts' Crypt rites for their own. The Southern Realms read as their own race, so they keep the shared Builders' yards and Field hospitals but lose the Empire's Gunnery School. The Fimir and the Hung take Norsca's raiders' share (`F.RAIDERS_SHARE`), but only while the raider holds a settlement: a horde has nowhere to carry the extra half, so it raids at the ordinary rate rather than burning more of the victim's goods. Eight of the nine Hung factions are hordes, so their kit (Kurultai feasts needs a province capital too) works only once a Hung faction holds land. Three subcultures keep a CA race's kit on purpose: the Rotbloods keep Norsca's, Van der Kraal keeps the Empire's, and the Primal Realms get none. Rhox's Marienburg keeps its campaign houses on the Empire's subculture and gives its own subculture only to custom-battle factions, so `F.race` maps the houses by faction key from that mod's own list, `RHOX_MAR_FACTIONS`, a global that exists only when the mod is loaded. Marienburg, House den Euwe, the Cult of Manann, House Fooger and House de Roelef then read as Marienburg and use its kit; the High Elf Lianllach clan in the same list stays High Elf, and no other Empire faction is touched. Without Rhox's mod, vanilla Marienburg keeps the Empire's kit. If the mod ever renames that global, its houses fall back to the Empire's kit. The two currency works pay into the race mod's own pool through the factor that mod already junctions to it (`w.factor`: Albion's `buildings`, the Gnoblars' `gnob_scrap_piles`), so no DB row of ours names their pool. When the pool is missing, because the mod renamed it or is not installed, the work is refused with `no_pool` before any goods are taken. Because the factor is another mod's key too, these two works grant first and take the goods only once the pool has actually moved; a renamed factor takes nothing and logs one `[derpy_mr_flows]` line.

## Army provisions

### Carried food and local loading (#5)

Army provisions are **on by default for new campaigns** and frozen into campaign settings. Existing saved switches stay unchanged; older saved settings missing the army switch retain its former off default. When enabled, each eligible field army has a saved cargo ledger tied to its military force. The display combines food into rations, while the ledger retains the original goods for unloading.

An army's meal is `max(1, ceil(unit count / 4))` provisions per owner turn. Normal automatic loading aims to leave **five meals after eating**, with a **ten-meal capacity**. Loading before the meal therefore aims for six meals. Manual Load fills to the ten-meal capacity, as far as the settlement has food to spare (fixed 2026-11-08; before that it stopped at five).

Caravans, convoys, Thanquol's schemers (`CHAOTIC_PLAN_SCHEMERS`) and Ogre camps (`OGRE_CAMP`) carry no provisions (`F.NO_RATIONS`). CA's own scripts treat the last two as non-armies (`wh3_dlc29_thanquol_schemers.lua`, `wh3_campaign_ogre_contracts.lua`); the schemers were a Workshop report of insufficient-supplies notices (2026-11-10). CA's other 29 force types march and fight, or belong to races that keep no stores, and eat as before. Since 2026-11-20 any force type with `CARAVAN` in its key is exempt too (`F.no_rations`), because mods add their own: Rhox's Marienburg (`MAR_CARAVAN`) and TORINUBAR caravans starved and deserted on their trips. An exempt force is never billed for replenishment either. The match is `string.find(key, "CARAVAN")` with two arguments, never the plain flag, which breaks the game's string library.

Each newly tracked eligible army receives **five meals once**, exactly half its initial capacity. Empire, Bretonnia, Dwarf, High Elf, Dark Elf, Kislev and Cathay armies receive Hardtack; other eligible cultures receive Salted Meat. The first meal is due on the next owner turn. A new twenty-unit army therefore starts with 25 goods out of 50, without debiting stores or gold. Existing cargo is preserved without a top-up. A saved force-ID registry prevents another grant after reload, duplicate creation events or ledger retirement; changing the lord does not create a new force ID. Undead and excluded forces receive none.

For a 20-unit army, a meal is five goods. Auto-loading before the meal aims for 30 carried goods, then consumption leaves 25; capacity is 50. This depends on the source settlement having enough removable food.

Loading requires the army's current region to be owned by its faction, on land and not besieged. A fleet docked in a port counts as standing in that settlement: measured in game on 2026-12-04, a Black Ark docked at Haichai reports itself at sea with no region, but its force sits in Haichai's garrison, and it loads and unloads there (Workshop report, 2026-12-04). With Army supply lines on, a player's army that has a supply line cannot load in a settlement its faction took fewer than "Turns to settle new land" turns ago (default 5); computer armies and armies the lines do not cover still can. It takes common provisions from that region, retaining one turn of the settlement's own demand (its meals, province supplies and named inputs), five turns of named inputs, and explicit Keep. The army can spend the automatic reserve allocated for army loading. Before 2026-11-20 the settlement kept five turns of its own demand, so a level-4 settlement holding under 40 food fed no army standing in it (Workshop report). A supply cart still leaves its source five turns (`F.provision_stock`'s `home` argument, false for a cart). It cannot pull from the whole realm, an ally, foreign territory or a sea region. Garrison forces, scripted shipment escorts, stores-ineligible cultures, Vampire Counts, Vampire Coast and the Tomb Kings are excluded.

The army view offers automatic loading, manual loading and unloading. Unloading returns original goods only as far as local capacity allows, retains the rest on the army, and pauses automatic loading. Local loading and unloading require an eligible local destination.

Selecting an owned army lord adds a Provisions food-icon button to the native army action bar. Its number shows food needed each turn. The tooltip gives carried/capacity, the gap to the five-meal target, missed meals and local loading availability. Clicking opens that army's existing Vault detail view. Heroes, enemy lords and garrisons do not show it; a saved-off campaign shows a disabled explanation. Food icons also mark armies in Spending and their refill details.

### Limited field purchases

An eligible army **at sea**, or belonging to a faction with **no settlements**, can buy field rations through its existing Load row (shown as **Buy rations**). The quote shows quantity and total gold. Each ration costs **10 gold**, and purchases can top up to **two meals carried**, at most once per army per turn. Actual gold payment is confirmed before cargo is credited; the purchase-turn stamp survives save/reload. At sea these goods are Salted Fish; on land they are Salted Meat.

With Auto on, an army buys its field rations before eating each turn, at the same price and turn limit as a manual Buy. This holds for players too since 2026-12-04 (before that a Black Ark or a landless horde needed a Buy click every turn, Workshop report); pausing Auto goes back to manual buying. A settled faction's army in foreign/vassal land cannot use this fallback on land, unless it is a computer faction's army under "Other armies buy rations abroad" (since 2026-11-08, on by default). Field purchases do not access settlement stock or permit remote unloading. Native Skaven Food and Ogre Meat remain separate currencies.

### Shortage and recovery

With **Hunger weakens armies** on (the default for new campaigns since 2026-11-17, `F.hunger_losses`):

| Consecutive incomplete meals | Effect |
|---|---|
| First | Warning |
| Second | "Short rations": every soldier unit loses 5% of its full strength each turn |
| Third and fourth | "Starving": 10% a turn, and the army keeps nothing it regains (see Replenishment costs goods) |
| Fifth and later | As the third, and one soldier unit deserts each turn: the cheapest of the weakest |

Hunger never takes a unit below 10% strength, and a unit already below that loses nothing more. Lords' and heroes' units are spared. The deserter is the cheapest unit (custom battle cost) among those within 10 points of the weakest, then the weaker, then the first by unit key (since 2026-12-22, `TRADE_RESOURCES.md` §92; until then the lowest reading left, ties by key, which took artillery and cavalry first). `cm:remove_unit_from_character` removes the *first* unit of that key in the army, so of two alike the one that leaves may be the stronger. The two bundles carry no effect and only name the state. The army-food message names the new rule, and a desertion turn says units deserted.

The rule exists because the old penalties were percentages that a priest's replenishment or a lord's movement skills cancelled (Workshop comment, 2026-11-16). With the switch off, which an older save keeps, the old table applies:

| Consecutive incomplete meals | Effect |
|---|---|
| First | Warning |
| Second | -5% movement |
| Third and later | -10% movement and -10% replenishment |

Partial food is consumed, but an incomplete meal still advances the shortage count. One full meal resets the count and removes the shortage penalties.

**Well fed (2026-11-17).** An army that still carries five turns of meals after eating gets the "Well fed" force bundle: leadership +4 and replenishment +5%. An army that missed a meal has eaten all it carried, so it never qualifies. It comes with "Hunger weakens armies": with that off, which an older save keeps, no army is Well fed, so a campaign started before 2026-11-17 sees none of the harder supply rules.

At sea an army retains cargo and eats it; it can buy limited field rations but cannot load or unload settlement stores, except in one of its faction's ports, where a docked fleet loads as on land. A shrinking force retains existing cargo even if it exceeds its newly reduced capacity; army composition changes do not mint food. Changing the general preserves the force's inventory. Destruction/retirement loses cargo, and ownership changes discard the old owner's cargo. Nearby armies do not automatically inherit it.

### Army supply lines (2026-11-09)

Replaces the game's own supply lines (each army after a player's first making every army cost more upkeep) with a road per army. Design: `docs/superpowers/specs/2026-11-08-resource-overhaul-supply-lines-design.md`; code: `flows.lua` (`F.supply_line`, `F.supply_force`, `F.supply_carts_turn`), `terrain_routes.lua` (`R.supply_links`).

- **Which armies.** A player's field armies whose race carries provisions. Garrisons, caravans, convoys, Black Arks, Gotrek, set-piece armies and CA's other exempt force types have no line. Races without provisions (Vampire Counts, Vampire Coast, Tomb Kings, and the daemon and no-stores races: Khorne and Beastmen among them) keep the game's own rule. Chaos Dwarfs, Bretonnia and Warriors of Chaos, whom CA never charged, do get lines (author, 2026-11-09).
- **Source.** The nearest of the faction's own settlements by straight line (three tried), on land, not besieged and **settled**: owned for at least "Turns to settle new land" turns (default 5). Captures are recorded when a region changes hands; land held when the mod first sees a save, and CA's start-of-campaign transfers, count as settled. Never an ally's or vassal's.
- **Road.** A search from the army's hex to the source within the reach (turns x 40 hexes), walled by land hostile to the army's faction (at war, or "very unfriendly" or worse). The army's own region is never a wall.
- **States.** Home (in its own settled land, no road), Supplied (road of at most half the reach), Stretched (longer, within reach), Cut (no road within reach, or an enemy army within 3 hexes of a road point more than 3 hexes from the army). Since 2026-11-10 a blocked road falls back: `F.supply_line` tries the three nearest settled sources in order and takes the first clear road; only when every road it found is blocked is the line cut, shown on the nearest blocked road with its blocker.
- **Upkeep.** A custom force bundle at the player's turn start and turn end: 0 at home or on a one-turn road, then "Upkeep for each turn of road" (5%) per extra turn, up to "Most upkeep from a road" (25%); a cut road pays the most. The player text gives the reasons (author, 2026-11-09): the longer the road, the more it costs to keep the carts moving; a cut army gets no supplies, and foraging and buying from the locals costs the most. The army still eats only what it carries. One penalty, never two: wherever the game's own rule applies (the Vanilla box ticked, Army provisions or Army supply lines off, or a race without provisions), this mod's upkeep is 0.
- **Carts.** "Send supplies" (and Auto-refill) sends the army's gap below five meals from the source down the road; it lands after the road's turns, capped at the army's capacity, the rest going home. Goods going home fill the source first, then the faction's settlements nearest it (since 2026-11-19; before, what the source had no room for was lost). It turns back on a cut road, is seized by an enemy army within 3 hexes, and settles road encounters without a choice, telling the player what happened. With Army supply lines off, the army's Vault view has no Supply cart row (since 2026-11-19). Auto-refill sends none while an enemy army stands within 3 hexes of the army (Send supplies by hand still goes); a cart refused for lack of food says which settlement has none to spare. Carts survive save and reload.
- **Where the supply cart loads (2026-11-15).** The cart tries the three nearest settled sources in order. It loads from the first one with an open road and provisions above its reserve (`F.supply_cart_line`) and travels that source's own road. The army's supply road, and so its upkeep, still runs to the nearest open source. When none of the three has food to spare, the cart row names the nearest one and tells the player to produce more food there or send it some. A Workshop player reported on 2026-11-15 that every army starved while the nearest settlement had nothing to spare.
- **Map.** One dashed road per army, pale (supplied), amber (stretched) or magenta (cut), up to 40 armies. Since 2026-11-19 the pale is an icy white (0.82/0.94/1.0), 16.5 delta E from the nearest trade line colour in any colour set and any colour-blind view. The grey before it was 10.3 from the Bright set. "Army supply roads" under Trade route lines turns them off.
- **Live checks (2026-11-09).** Upkeep x1.25 exactly on a cut road; cart sent, arrived, survived a reload and was seized; the game's turn-start listener runs through the replacement; the 8,040-call scene sweep on load costs 32 ms.

### Mortals, Mercs and Management (2026-11-11)

*Mortals, Mercs and Management* (Workshop 2815401013, `!zorbaz_kiki.pack`, script prefix `cpap_`) feeds armies from its own regional food and lets people starve when a region's food runs out. It knows no other mod, so the bridge lives here, in `flows.lua`. With Kiki absent, both functions return at their first line.

- **One feeder per army (`F.kiki_install`, `F.feeds`).** At the first tick this mod wraps Kiki's `cpap_supply.is_force_exempt`. An army this mod feeds counts as exempt to Kiki. The test is the one Army provisions uses: provisions on, a player's army or "goods move between other factions" on, a race that eats, a general, not a garrison, caravan, convoy, schemer band or Ogre camp. An army in its escort battle still counts as fed. Kiki reads the function on every call. At the owner's turn start it purges an exempt army's supply row and readiness bundle (`purge_force_row` in `mmm_supply.lua`), and its army panel hides the supply bar. Kiki keeps feeding every army this mod does not feed. A throw in the test counts as "not ours", and Kiki's own rule decides.
- **The stores feed hungry people (`F.kiki_relief`).** At each faction's turn start, after the army meals and before spoilage, a settlement whose people Kiki left short at its last count (`cpap_regions[key].food.unmet`) sends the food goods it can spare into Kiki's food reserve. It spares what a cart would: everything above every keep (`F.stock_view`). One provision is 300 of Kiki's food, from each mod's own army rule: a provision feeds 4 units a turn here, and Kiki feeds a unit a turn on 75 food (`CPAP_SUPPLY.food_per_supply`), one person for one turn each. A settlement sends no more than the shortfall and never past the reserve's free space, so Kiki spills none of it. The write goes through Kiki's own `cpap2_engine.set_food_reserve` with the reason `DERPY_RO_STORES`, and the store's history books the goods as eaten. Other factions take part when "goods move between other factions" is on. Races that eat nothing here never do.
- **Not bridged.** Kiki's food production and this mod's are separate: its farmers on the land, this mod's buildings. Settlement meals here stay a store sink with a well-fed bonus. Kiki's population does not change what a store eats or makes.

In an existing save, armies that already have a cargo ledger keep it unchanged; other eligible armies receive the one-time five-meal cargo on the first tick after loading (`F.provision_seed_all`). Previewing does not seed or refill them, and a saved turn guard prevents duplicate meals from repeated callbacks.

## Interface, settings and AI

### Resource Vault

| Tab | Purpose |
|---|---|
| Resources | Realm resource totals, individual-good details, stock policy and forecasts |
| Settlements | Local stores, production, processing and capital service controls |
| Trade | Import/export policy |
| Spending | Supplies, orders, shipments, recruitment/duty records and army provisions |
| Map | Settlement and shipment locations |
| Workshop | Rare purchases, upgrades, research and named recipes |
| Production | Every processing recipe and service the race has, realm-wide: where each runs, what it gives, which inputs each settlement is short of, and Enable/Pause (2026-10-31, [TRADE_RESOURCES.md §57](TRADE_RESOURCES.md#57-the-vaults-production-tab-2026-10-31)) |

The Vault is reached through the mod's HUD opener/hub and closes when the player ends the turn. Detail views and tooltips explain eligibility and blocked actions, one short sentence a line with no comma joining two clauses ([TRADE_RESOURCES.md §61](TRADE_RESOURCES.md#61-the-vaults-wording-and-the-turn-end-close-2026-11-01)). Its size is the MCT's Panel size, Small, Medium or Large, and on a screen past 1080p it grows to fit ([TRADE_RESOURCES.md §62](TRADE_RESOURCES.md#62-the-vaults-panel-size-2026-11-02)). The maintained layouts include a 720p testing format; validation evidence distinguishes offline previews from actual in-game checks.

### Campaign settings

| Setting | Default | Available range / meaning |
|---|---|---|
| Raid share | 10% | 0–50% |
| Sack share | 50% | 0–100% |
| Raze share | 50% | 0–100% |
| Scripted trade share | 5% | 0–25% |
| Import duty | 10% | 0–50% |
| Tolls | 3% | 0–10% for each faction whose lands the road crosses; all the tolls on one cargo together at most 15%; 0 turns tolls off |
| Trade reach | 6 turns | 1–10; no "any distance" setting, since a cut-off pair's search covers everything within reach |
| Human shipment cap | 3 | 1–10 |
| Recruitment rate | 1 | 0–5 per 100 reference gold |
| Gold pays for troops | **On** (since 2026-11-20; was "Gold pays for recruits", off) | Ticked: what the stores and the race's currency cannot cover is paid in gold, for a recruit and for replenishing alike. Off: the recruit arrives understrength, and regained strength the stores cannot pay for is taken back. A computer faction always pays in gold. Changes in a running campaign. Its MCT key is `gold_pays` since 2026-11-24, because a launch with the old off default had already stored `recruit_gold` = false |
| Hunger weakens armies | **On** | Missed meals take strength and cause desertion (see Shortage and recovery). Off: the old movement and replenishment penalties. An older save keeps it off |
| Replenishment cost | 100 | 0–200: percent of a unit's recruit bill for each 100% of strength it regains; 0 makes replenishing free. Changes in a running campaign, so an older save that froze 0 takes the MCT's value at its next turn start |
| AI stores actions | On | Enables AI participation in stores gameplay |
| Other armies fed at home, Other armies buy rations abroad | On | Computer armies only (since 2026-11-08): no missed meal in their own unbesieged settlement, and field rations anywhere away from their own settlements (see AI participation) |
| Other armies eat half, Other factions make more food | Off | Computer factions only (since 2026-11-08): half meals, rounded up, and a level's Normal meals a turn made in each settlement |
| Other factions restock for recruits | **On** | Each computer settlement is topped up every turn to 6 war materials, 3 mounts and 2 building materials per settlement level, in the good of that use it holds most of (else leather, animals, timber). A top-up, not a yield. An older save keeps it off |
| Settlement upkeep, orders, scripted opportunities, supplies, recruitment and escorts | On | Separate mechanic switches |
| Processing and sustained services | On | Global permission; individual player orders still need enabling |
| Army provisions | **On** | New campaigns; existing saved switches stay unchanged |
| Spoilage | On | Grain, Beer and Kvas spoil above a quarter of a store's space; off, nothing spoils. Filled as on into an older save |
| Trade edicts | On | The Rations, Workshops and Roads edicts on the Resources tab; off, every edict reads its default and the section is not shown. Filled as on into an older save |
| Tolls and blockades | On | Tolls on agreement trade and contract carts, and blockades by enemy armies near a road; off, neither. Filled as on into an older save |
| Road danger | 20 | 0–50: the chance in a hundred that a cargo meets trouble in a turn on the most dangerous land; half as dangerous land, half as likely; 0 turns road encounters off |
| Bandits on the roads | On | Bandits, highwaymen and washed-out roads, and the Road guards row on the Trade tab; off, the roads are safe. Filled as on into an older save |
| Vanilla supply lines | Off (Replace) | Ticked: the game's own army-count penalty stays and this mod's roads add no upkeep. Never frozen; multiplayer always unticked |
| Army supply lines | On | A supply road per player army (see Army supply lines); off, no roads, no road upkeep, no carts |
| Supply reach in turns | 5 | 1–10, at 40 hexes a turn; past half of it a road is stretched |
| Turns to settle new land | 5 | 0–10; a settlement taken more recently feeds no army |
| Upkeep for each turn of road | 5% | 0–15%, for each turn of road after the first |
| Most upkeep from a road | 25% | 0–50%; a cut road pays it |
| Disable natural random dilemmas | Off | Suppresses CA's natural random dilemmas, not all scripted/story dilemmas |
| Line size (trade route lines) | Small | Small (dashes 0.35x, cargo marker 0.7x), Normal, Large (1.5x): the dashes and the cargo marker on the campaign map |
| Line colours (trade route lines) | Default | Default (gold, blue, green, red), Bright, Pale, Colour-blind friendly: the four owner colours on the campaign map and the Vault Map |

Settings are frozen into saved campaign state when first initialized, except the Vanilla supply lines box and the two trade route line settings: they move no goods, stay open in a campaign and show at the next redraw. **Four more change in a running campaign since 2026-11-20:** Recruits use the stores, Recruitment rate, Gold pays for troops and Replenishment cost (`DERPY_MR_FLOWS_LIVE`). Workshop players whose armies could not replenish had no way out but a new campaign. `F.freeze_rates` reads those four again at every turn start, so they are what the MCT page shows, an older save's included; multiplayer and a game without MCT read the defaults, the same on every machine. Taking a change only once the player moved it was tried first and dropped: a campaign frozen with gold off then showed the box ticked (the new default) while running without it. **Two gaps closed on 2026-11-24.** MCT keeps an option's stored value over a new default, so a player who had launched once before the 11-20 default change still read "Gold pays for troops" as off; the option now has a new key, `gold_pays`, which starts at the new default. And MCT puts a lock saved in a campaign back on when that campaign loads, so an older save's four live settings could not be changed; a `MctInitialized` listener now unlocks those four, and the frozen settings stay locked. Added keys are filled once for an older save without replacing its existing settings; pre-provisions saved settings retain the former off default for that one key. Frontend changes are not a reliable way to reconfigure a campaign whose settings are already saved. Multiplayer uses defaults to avoid disagreement between client MCT values; new campaigns now include army provisions.

### AI participation

The AI uses the same physical stores and payments. It can maintain province supplies and undertake Workshop purchases. Processing and services use affordability checks for two payments/batches; Workshop purchases similarly require extra stock headroom and are limited rather than buying everything each turn. AI shipments have their own one-cart cap.

Rare-production construction also has a dedicated AI routine, spread over five-turn faction schedules and requiring treasury headroom. Do not assume every independent AI routine is controlled by the stores-action switch. Disabling AI stores actions also does not cancel player-to-AI trade or duty flows when a human participant is involved.

When army provisions are enabled, eligible AI armies also eat and refill locally, or buy capped field rations when at sea or without settlements. Since 2026-11-08 four MCT options apply to computer armies only: "Other armies fed at home" (on) means no missed meal in their own settlement while it is not besieged, "Other armies buy rations abroad" (on) lets them buy field rations anywhere away from their own settlements, "Other armies eat half" (off) halves their meals, rounded up, and "Other factions make more food" (off) gives each of their settlements a level's Normal meals a turn. AI relief dispatches existing paid shipments from other owned settlements to eligible local army regions, prioritizing consecutive shortages and then region key. Donor Keep, import/export holds, incoming commitments, capacity, cart limits, travel time and transport loss still apply. This runs after meals and before province supplies. There is no free food or immediate shipment-to-army transfer.

Relief cannot feed armies at sea or in foreign territory, and does not command the native AI to return home. Food-poor realms may lack a donor, and an army can move away before its shipment arrives. Long-campaign balance remains unresolved; the author requested the system enabled by default for new campaigns.

### Turn sequencing

The scripted owner-turn economy broadly processes a computer's edict choices, arriving shipments (each cargo that moves can meet bandits on its way), settlement consumption, army meals/refill, food for *Mortals, Mercs and Management*'s hungry people when that mod is installed, spoilage, province supplies, processing/services, partner stock trade (which pays its tolls and finds its blockades), duty and later opportunities/AI purchases. Consequently, an import arriving later in that sequence may only fund next turn's earlier payment. UI history and forecasts should be read with that ordering in mind.

## Implementation status and limits

| Mechanic | Current local status |
|---|---|
| Core production, stores, Vault, plunder, trade, duty, spending and Workshop | Implemented in main mod |
| #1 automatic stock policies with per-resource overrides | Implemented |
| #2 extra-resource Exchange appetites |41 added goods integrated and MCP-checked; processed-only Hardtack supply recognised; demand only and fund baskets unchanged |
| #3 processing and #4 services |Eleven recipes and twenty services, plus eight race-mod services, in the uploaded pack; payments, refusals and owner-turn execution were MCP-verified on the first nine recipes and eight services |
| #5 army provisions |Deployed; enabled by default for new campaigns, existing settings retained, lord-selection access and food indicators. Half-full starting cargo verified on a newly created native force and through cold reload |
| #6 trade routes/contracts | Implemented and locally deployed; MCP verifies deliveries, partial payment/refunds, cancellation/war/capture/seizure, cargo bounds and exact in-flight reload; [evidence and limits](sessions/HANDOFF_20261020_ROUTES_CONTRACTS.md) |
| Local prices (selling, contracts, agreement trade, Vault Price column) | Deployed to `data/` 2026-10-24; checked in game: quote matches the Price cell, a sale paid the quoted 104 gold, 279 agreement moves all uphill ([live check](sessions/LIVE_TEST_20261024_LOCAL_PRICES_AND_CARGO.md)) |
| Agreement cargo (convoys on the road, road-length shipments) | Deployed to `data/` 2026-10-24 (`74088FE5`); checked in game: convoys move, land, are seized and survive a save; markers on both maps, none through the shroud; a convoy that left before its road changed draws off the 3D road ([live check](sessions/LIVE_TEST_20261024_LOCAL_PRICES_AND_CARGO.md)) |

The essential-goods, nine-recipe/eight-service, half-full-cargo and41-good Exchange revision is locally deployed. Three owner-turn cycles and exact cold reload pass; see [native verification](sessions/LIVE_TEST_20261021_ESSENTIAL_GOODS.md). Earlier provision-coverage testing established all-three Chaos Dwarf recovery over five cycles. That revision was a local deployment; all of it has since shipped in the Workshop uploads (the current build is at the top of this page).

The Exchange recalculates quotes during its existing load routine. After normal campaign turns, some quotes can differ from their pre-save values even though its other saved records persist exactly; see the [content/deployment follow-up](sessions/HANDOFF_20261020_ECONOMY_CONTENT_AND_EXCHANGE.md).

Army-provisions verification includes six real campaign cycles, all shortage stages and recovery, exact save/reload comparison, sea consumption/refill refusal, native ownership changes and force-identity cases. Offline coverage includes both runtime harnesses, economy/provisions mutation checks and UI previews. These are dated results, not an automatic guarantee for future edits.

Still open: actual player-driven army merge/manual replacement UI cases, sustained AI provisioning balance, and two-machine multiplayer validation. For the map routes, the companion campaigns, FPS with sixteen vehicles and two-machine multiplayer are untested; the wool import switch that cleared once on 2026-10-23 held over four turns on 2026-10-24 with no caller. A convoy that kept the road it left on sat 17 hexes off the drawn road once ([live check](sessions/LIVE_TEST_20261024_LOCAL_PRICES_AND_CARGO.md)). Since 2026-11-01 it takes the pair's road of the day ([Cargo on the road](#cargo-on-the-road-2026-10-24), step 2). That fix has not been seen in game. Agreement trade takes 8.4 to 10.6 s a round at 18 partners against 7.6 s on 2026-10-23, nearly all of it the unchanged reach search (measured 2026-10-24; cut since by the kept reach answers of 2026-10-29 and the turn-start limits of 2026-11-11, above). There is no implemented seasonal economy or population demand model. Adding more processing/service ingredients is separate future content work.

## Source ownership and evidence

| Role | Maintained location |
|---|---|
| Goods, DB/localisation generation, Workshop catalog, rare-production AI and main pack build | [tools/gen_resource_overhaul.py](../tools/gen_resource_overhaul.py) |
| Economy, movement, payments, policies, processing/services and army provisions | [flows.lua](../Modding%20Files/source/resource_overhaul/flows.lua) |
| Vault behaviour and views | [stores_panel.lua](../Modding%20Files/source/resource_overhaul/stores_panel.lua) |
| UI generation, runtime configuration and MCT settings | [tools/gen_mr_ui.py](../tools/gen_mr_ui.py) |
| Generated campaign outputs | [staged campaign scripts](../Modding%20Files/pack/script/campaign/mod/) — generated outputs, not the preferred editing source |
| Prepared main pack | `Modding Files/Modpacks/derpy_resource_overhaul.pack` |
| Enabled main copy at latest check (2026-11-23) | Workshop item `3833299348`: `F:/SteamLibrary/steamapps/workshop/content/1142710/3833299348/derpy_resource_overhaul.pack`; there is no `data/` copy |
| Prepared optional Exchange | `Modding Files/Modpacks/derpy_zharr_exchange.pack` |
| Enabled Exchange | Workshop item `3798516851`, in its Workshop folder; separate from the prepared build |

Use [TRADE_RESOURCES](TRADE_RESOURCES.md) for the dated implementation record and native resource-table research. Its early sections contain superseded counts and culture assumptions. This reference consolidates the present behaviour without replacing the detailed evidence:

- [Stock-policy handoff](sessions/HANDOFF_20261019_RESOURCE_STOCK_TARGETS.md).
- [Exchange appetite handoff](sessions/HANDOFF_20261020_EXCHANGE_RESOURCE_APPETITES.md).
- [Processing/services handoff](sessions/HANDOFF_20261020_RESOURCE_PROCESSING_SERVICES.md) and [MCP verification](sessions/LIVE_TEST_20261020_RESOURCE_PROCESSING_SERVICES.md).
- [Army-provisions handoff](sessions/HANDOFF_20261020_ARMY_PROVISIONS.md) and [later native verification](sessions/LIVE_TEST_20261020_ARMY_PROVISIONS.md), which supersedes its initial zero-cycle test limitation.
- [Army supply planning and paid AI relief](sessions/HANDOFF_20261020_ARMY_SUPPLY_RECOVERY.md): local army demand, reserve release, paid relief arrivals and exact persistence verification in the subsequent build.
- [Routes and contracts](sessions/HANDOFF_20261020_ROUTES_CONTRACTS.md): bounded distance carts, recurring named orders, paid deliveries, refunds and verification limits.
- [Exchange deployment and content expansion](sessions/HANDOFF_20261020_ECONOMY_CONTENT_AND_EXCHANGE.md): active #2 integration, five processing recipes and six services, native payment and persistence evidence.
- [Army-bar provisions access and new-campaign defaults](sessions/HANDOFF_20261020_ARMY_BAR_PROVISIONS.md): native food icon/count, direct lord access, frozen existing settings and cold-load verification.
- [Remaining economy design](superpowers/specs/2026-10-20-resource-economy-remaining-design.md) for the approved scope and deferred expansion.

Update this document when mechanics change; keep detailed test transcripts and deployment history in dated session reports.

- [Provision culture coverage revision](sessions/HANDOFF_20261021_PROVISION_COVERAGE.md): undead meal exemptions, ordinary staples and limited field purchases; locally deployed and native-verified; see the later native report.

- [Native provision coverage test](sessions/LIVE_TEST_20261021_PROVISION_COVERAGE.md): five native cycles, undead exemption, CHD stock/recovery, sea purchases, Nakai AI and exact reload; game closed/settings restored.

### Trade route visibility and cart resources (2026-10-23)

MCT > Resource Overhaul > Trade route lines has live visibility switches for agreements, standing contracts, travelling shipments, moving carts and resource icons. Resource import/export switches filter permitted trade directions. Existing shipments still complete and remain visible unless shipment visuals are hidden. Agreement cart icons use permitted resources with available surplus; contract/shipment carts use their assigned resource. A cart keeps its icon until it arrives, even when the goods on offer change on the way, unless a trade switch stops that good (since 2026-12-22). Decorative carts do not move additional stock. Empty returns carry no icon. Both maps use the filtered roads; 3D traffic remains single player only. See [the current filters/icons record](sessions/HANDOFF_20261023_TRADE_ROUTE_FILTERS_AND_ICONS.md).

Import and export carts now keep opposite sides of the shared road. Two-way goods queue vehicles at both endpoints; straight and ordinary curved corridors permit passing. Same-direction carts keep four hexes apart along shared hexes. A cart in the opposite lane does not block, and narrow sharp bends still take one cart at a time ([many partners](sessions/HANDOFF_20261023_MANY_PARTNERS_TRAFFIC.md)). The centre dash line and economic delivery paths remain unchanged. [Lane implementation and tests](sessions/HANDOFF_20261023_TRADE_ROUTE_LANES.md).

Resource icons alternate two native scene IDs at segment joins, keeping the outgoing sprite for 100 ms while its replacement starts. The earlier prewarm-only correction was reported insufficient. [Scene handoff and continuity checks](sessions/HANDOFF_20261023_ICON_SCENE_HANDOFF.md).

Each cart model is one LOD of a CA prop, cut out by `tools/build_mr_terrain_routes.py`. It used to be the final LOD for every model. The wooden cart that most races use was then 54 triangles and drew in game as a small plain block. Since 2026-11-15, `trade_vehicles.json` gives the wooden, Dwarf, High Elf and Dark Elf carts `"lod": 0`, CA's full-detail mesh of 164 to 566 triangles. Seen in game the same day: the wooden cart now draws plank sides and wheels where it drew a plain block, and the four new models and the resource icon above them all drew solid (`Modding Files/Backup/workshop_reports_20261115_ro/live_carts_after/`). The cart textures were never missing: these v7 models name WH2-era `*_diffuse` files, which no pack holds under that name, and vanilla's own v7 props name them the same way and draw fine.
