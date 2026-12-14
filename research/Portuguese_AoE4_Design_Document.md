# The Portuguese — Age of Empires IV Custom Civilization Design Document

**Version:** 1.1 (Design Draft for Review)  
**Development Roadmap:**
1. **Phase 1:** Standard Game Mode + Tuning Pack (Attribute Editor XML + SCAR)
2. **Phase 2:** Independent Civilization Migration via Garrison (Native Civilization Dropdown, Custom 3D Assets, Voices & Music)

---

## 1. Civilization Overview & Identity

- **Civilization Name:** The Portuguese
- **Historical Span:** c. 868–1580 CE *(County of Portugal → Kingdom & Reconquista → Age of Discovery → Estado da Índia)*
- **Core Gameplay Identity:** **Feitoria Expansion • Exploration & Naval Agility • Agile Iberian Skirmishers • Early Gunpowder**
- **Wonder:** **Batalha Monastery** *(Mosteiro da Batalha)*

### Playstyle Summary
The Portuguese are a map-control, economic-expansion, and early-gunpowder civilization built around **Feitorias** — fortified global drop-off compounds constructed away from the Capital Town Center. Active resource collection at Feitorias fuels scaling passive income (weighted toward Gold), unlocks permanent defensive arrow emplacements, and funds the training of elite defensive **Ordenança** halberdiers. This Gold-rich economy powers a fast, distinctive Portuguese military roster featuring Feudal **Frontier Riders** and **Monteiro** ambushers, healing **Knights of Christ**, and Castle Age gunpowder (**Espingardeiros**, **Organ Guns**, and **War Naus**).

### Starting Resources & Civilization Bonuses
- **Starting Resources:** `200 Food` / `200 Wood` / `100 Gold` *(+50 Wood above standard)*
- **Age of Discovery:** Scouts and Fishing Boats have **`+3` Line of Sight**.
- **Atlantic Mariners:** Fishing Boats move **`+30%` faster**.
- **Gunpowder Pioneers:** Access to gunpowder land and naval units starting in **Age III (Castle Age)** (`Espingardeiro`, `Organ Gun`, and `War Nau`).
- **Feitoria Network:** Signature fortified drop-off and scaling passive economy building (detailed below).

---

## 2. Signature Mechanic: **Feitoria**

Historically, *Feitorias* were fortified royal trading factories established along distant frontiers and coastlines. In AoE4, they reward expanding across the map on both land and hybrid/water maps.

| Attribute | Specification |
| :--- | :--- |
| **Role** | Fortified Global Drop-off Point (Food, Wood, Gold, Stone) & Passive Economy Hub |
| **Footprint** | `4×4` tiles *(same footprint as a Town Center)* |
| **Cost** | `250 Wood`, `50 Gold` |
| **Hit Points** | `1,750 HP` |
| **Population** | Provides `+10` Population Capacity |
| **Garrison** | `8` Garrison Slots |
| **Placement Rules** | Must be placed at least **`6` tiles** away from the Main Town Center and at least **`6` tiles** away from other Feitorias |
| **Building Cap** | Age I: `1` \| Age II: `2` \| Age III: `3` \| Age IV: `4`. After researching **Royal Charters** (available in Age III), the cap is `5` in Age III and `6` in Age IV. |
| **Influence Aura** | Economic buildings within `2` tiles of the Feitoria gain **`+40%` Hit Points** |

### Passive Income Scaling & Permanent Fortification Tiers
- **Base Starting Passive:** Every newly constructed Feitoria starts immediately with **`20` passive resources/min**.
- **Resource Drop-off Scaling:** Every **`10` resources dropped off** at a Feitoria increases that Feitoria's passive income by **`+0.5` resources/min**.
- **Resource Distribution:** **`50%` Gold / `25%` Food / `25%` Wood**.
- **Passive Cap & Auto-Unlocked Arrow Emplacements:**
  - **Tier 1 (`50` res/min):** Automatically unlocks **Arrow Emplacement 1** *(600 resources dropped off)*
  - **Tier 2 (`100` res/min):** Automatically unlocks **Arrow Emplacement 2** *(1,600 resources dropped off)*
  - **Tier 3 (`150` res/min — Base Cap):** Automatically unlocks **Arrow Emplacement 3** *(2,600 resources dropped off)*
  - *Rule:* Arrow Emplacement tiers remain **permanently unlocked** on that Feitoria even if passive income is subsequently spent to train units.
- **Garrison Training Mechanic:** Players may spend **`12` passive/min** from a Feitoria to train **1 `Ordenança`** (`15s` train time, no unit cap, consumes standard population).
- **Active Ability — Bell of the Feitoria** *(Cooldown: `60s`)*: For **`10` seconds**, increases the Feitoria's **Arrow Emplacement range** and **Line of Sight** by **`+30%`**, and increases its **Arrow damage** by **`+50%`**.

---

## 3. Unique Units (6 Land + 1 Naval)

### 3.1 **Ordenança** *(Feitoria — Ages I–IV)*
- **Role:** Heavy Defensive Halberdier & Feitoria Garrison *(auto-upgrades each Age)*
- **Unit Class:** `Heavy Melee Infantry`
- **Cost:** `12` Feitoria passive/min *(Reconquista value: `120`)* | **Train Time:** `15s`
- **Movement Speed:** `1.25` | **Attack Speed:** `1.875s` *(improved to `1.25s` via Age III `Ordenança Drill`)*
- **Feitoria Proximity Bonus:** Gains **`+4` Damage** and **`+1/+1` Armor** while fighting near a Feitoria.
- **Ability:** **Brace** *(negates Cavalry charge and deals bonus damage vs. Cavalry)*.

| Age | HP | Armor (M/R) | Base Damage | Near Feitoria | Brace vs. Cavalry |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Age I (Dark)** | 85 | 2/2 | 8 | 12 dmg, 3/3 armor | +2 |
| **Age II (Feudal)** | 110 | 3/3 | 11 | 15 dmg, 4/4 armor | +3 |
| **Age III (Castle)** | 140 | 4/4 | 14 | 18 dmg, 5/5 armor | +4 |
| **Age IV (Imperial)** | 170 | 5/5 | 17 | 21 dmg, 6/6 armor | +5 |

---

### 3.2 **Frontier Rider** *(Archery Range — Ages II–IV, Additional Unit)*
- **Role:** Light Mounted Javelin Skirmisher *(Anti-Ranged & Map Control)*
- **Unit Class:** `Light Ranged Cavalry`
- **Cost:** `50 Food`, `50 Wood`
- **Movement Speed:** `1.56` | **Attack Speed:** `1.625s` | **Range:** `4.5` tiles

| Age | HP | Armor (M/R) | Damage |
| :--- | :---: | :---: | :---: |
| **Age II (Feudal)** | 70 | 0/2 | `5` (`+5` vs. Ranged) |
| **Age III (Castle)** | 85 | 0/3 | `7` (`+7` vs. Ranged) |
| **Age IV (Imperial)** | 100 | 0/4 | `9` (`+9` vs. Ranged) |

---

### 3.3 **Monteiro** *(Barracks — Ages II–IV, Additional Unit)*
- **Role:** Fast, Unarmored Royal Mountain Ambusher *(Opening Anti-Cavalry Javelin Throw with Movement Slow)*
- **Unit Class:** `Light Melee Infantry`
- **Cost:** `30 Food`, `60 Gold`
- **Movement Speed:** `1.375` | **Attack Speed:** `1.375s` | **Armor:** `0/0`
- **Passive Weapon:** Uses the native **Donso / Earl's Guard** passive thrown-weapon mechanic; the thrown javelin deals bonus damage vs. Cavalry (**thrown weapon only**) and **slows the hit target's movement speed by `15%` for `3` seconds** *(similar to Sengoku Shinobi)*.

| Age | HP | Armor (M/R) | Melee Damage | Thrown Effect |
| :--- | :---: | :---: | :---: | :---: |
| **Age II (Feudal)** | 110 | 0/0 | 10 | +15 vs. Cav & 15% Slow (3s) |
| **Age III (Castle)** | 130 | 0/0 | 13 | +18 vs. Cav & 15% Slow (3s) |
| **Age IV (Imperial)** | 160 | 0/0 | 16 | +21 vs. Cav & 15% Slow (3s) |

---

### 3.4 **Knight of Christ** *(Stable — Ages III–IV, Replaces Knight)*
- **Role:** Fast, Agile Order of Christ Knight with Combat Support Healing
- **Unit Class:** `Heavy Melee Cavalry`
- **Cost:** `80 Food`, `110 Gold`
- **Movement Speed:** `1.69` | **Attack Speed:** `1.625s`
- **Passive Ability:** Every melee attack heals nearby friendly units within **`2` tiles** for **`+1 HP`**.
- **Active Ability — Vow of the Order** *(Cooldown: `45s`)*: For **`8` seconds**, doubles melee aura healing (**`+1 → +2 HP`** within `2` tiles) and grants **`+1/+1` Armor**.

| Age | HP | Armor (M/R) | Base Damage | Charge Damage |
| :--- | :---: | :---: | :---: | :---: |
| **Age III (Castle)** | 180 | 4/4 | 20 | 30 |
| **Age IV (Imperial)** | 220 | 5/5 | 25 | 35 |

---

### 3.5 **Espingardeiro** *(Archery Range — Ages III–IV, Replaces Handcannoneer)*
- **Role:** Agile, Early-Access Glass-Cannon Gunpowder Infantry
- **Unit Class:** `Light Ranged Gunpowder Infantry`
- **Cost:** `90 Food`, `110 Gold`
- **Movement Speed:** `1.25` | **Attack Speed:** `2.25s` | **Range:** `4.5` tiles | **Armor:** `0/0`

| Age | HP | Base Damage |
| :--- | :---: | :---: |
| **Age III (Castle)** | 90 | 23 |
| **Age IV (Imperial)** | 120 | 32 |

---

### 3.6 **Organ Gun** *(Siege Workshop — Ages III–IV, Replaces Ribauldequin; Springald and Mangonel Retained)*
- **Role:** Close-to-Mid-Range Multi-Barrel Anti-Infantry Gunpowder Battery
- **Standard Siege:** The Portuguese retain the Castle Age **Springald** and **Mangonel** at the Siege Workshop.
- **Unit Class:** `Siege / Gunpowder`
- **Cost:** `250 Wood`, `250 Gold`
- **Range:** `4.25` tiles *(both Ages)*

| Age | HP | Armor (M/R) | Volley Damage | Reload Time |
| :--- | :---: | :---: | :---: | :---: |
| **Age III (Castle)** | 140 | 12/0 | `6 × 18` | `4.0s` |
| **Age IV (Imperial)** | 175 | 16/0 | `6 × 24` | `3.75s` |

---

### 3.7 **War Nau** *(Dock — Age III, Additional Gunpowder Warship)*
- **Role:** Fast, Maneuverable Castle Age Gunpowder Warship *(Portuguese counterpart to the French Galleass and Ottoman Grand Galley, emphasizing mobility and rapid multi-shot volleys)*
- **Unit Class:** `Gunpowder Warship`
- **Cost:** `120 Food`, `220 Wood`, `160 Gold`
- **Stats:** `550 HP` | `0/6` Armor | `1.65` Movement Speed | `8.5` Range
- **Weapon:** Fires a rapid **3-shot gunpowder broadside volley** (`3 × 24` damage, `+10` vs. Ships/Buildings per shot, `3.75s` reload). Benefits from `Nau Broadsides`.
- **Active Ability — Anchored Broadside** *(Cooldown: `90s`)*: For **`15` seconds**, reduces movement speed by **`-30%`** (`1.65 → ~1.15`) in exchange for **`+25%` Range** (`8.5 → ~10.6` tiles).

---

## 4. Unique Technologies (7)

In the infographic, active abilities use purple icon tiles under their owners, and researched upgrades use green icon tiles under the units or structures they affect. Shared upgrades name all affected units.

| Technology | Building | Age | Cost | Effect |
| :--- | :--- | :-: | :--- | :--- |
| **Aljubarrota Marksmen** | Feitoria | II | `50W, 125G` | Archers and Crossbowmen gain **`+2` Ranged Armor** and **`+15%` Attack Speed** near a Feitoria. |
| **Light Cavalry Charter** | Stable | II | `50F, 125G` | **Horsemen** cost **`-10` Food** (`90F / 20W`) and gain **`+1` Damage**. |
| **Ordenança Drill** | Feitoria | III | `150F, 350G` | Improves **Ordenança** attack speed from **`1.875s` to `1.25s`**. |
| **Feitoria Trade Routes** | Feitoria | III | `100W, 250G` | **Traders** and **Trade Ships** gain **`+5%` Movement Speed** per constructed Feitoria. |
| **Montante** | Barracks | III | `150F, 350G` *(60s)* | Equips **Man-at-Arms** with a greatsword: **`+3` Damage** and a **small AoE cleave** *(~half Landsknecht cleave radius / similar to Iron Pagoda)*. |
| **Royal Charters** | Feitoria | III | `200W, 500G` | Increases the **Feitoria** building cap by **`+2`** (`3 → 5` in Age III, `4 → 6` in Age IV). |
| **Nau Broadsides** | Dock | IV | `150W, 350G` | **Gunpowder Warships** (`War Nau`, Carracks/Cannon Ships) gain **`+15%` Attack Speed** and **`+20%` HP**. |

---

## 5. Landmarks

### Age II — Feudal Age
1. **Aveiro Saltworks**
   - Aveiro’s saltworks are documented in Mumadona Dias’s testament in **959 CE**. [Municipality of Aveiro](https://www.cm-aveiro.pt/municipio/historia/aveiro)
   - Functions as an **additional Feitoria** *(does not count toward the Feitoria building limit)*.
   - Starts immediately with **`40` passive resources/min**.
   - Spawns **1 free `Ordenança`** upon construction completion.
2. **Guimarães Armory**
   - Functions as a **Barracks**.
   - Reduces the cost of all Barracks infantry units across **all Barracks by `10%`** and increases their training speed across **all Barracks by `+10%`**.

### Age III — Castle Age
1. **Alcobaça Monastery** *(Mosteiro de Alcobaça)*
   - Functions as a **Monastery** *(holds up to **`3` Relics**)*.
   - **Global Relic Synergy:** Each garrisoned Relic increases the passive income (and cap) of **all Feitorias globally by `+5%`** *(up to `+15%` with 3 Relics, raising a maxed Feitoria from `150/min` to `172.5/min`)*.
2. **Palmela Castle** *(Reconquista)*
   - Functions as a **light Keep (Mini-Keep)**.
   - **Reconquista Meter (1:10 Value Ratio):** Accumulates `10%` of the resource value of all enemy units killed. Whenever enough value is accumulated to match the player's selected Portuguese unique land unit *(excluding Siege)*, one unit spawns automatically (`Frontier Rider`: 1,000 killed value | `Monteiro`: 900 | `Ordenança`: 1,200 | `Knight of Christ`: 1,900 | `Espingardeiro`: 2,000).

### Age IV — Imperial Age
1. **Portas da Cruz Foundry** *(Tercenas das Portas da Cruz)*
   - Inspired by the early-sixteenth-century artillery workshops established in Lisbon under Manuel I.
   - Functions as a **Siege Workshop**.
   - Reduces the **Wood cost** of all siege units across **all Siege Workshops by `50%`** and increases siege training speed across **all Siege Workshops by `+30%`**.
2. **Sintra Palace** *(Palácio de Sintra)*
   - Functions as a **University**.
   - Permanently increases **Feitoria passive income by `+1%` for every technology/upgrade** researched by the player.

---

## 6. Implementation Plan

1. **Phase 1 — Standard Game Mode + Tuning Pack:**
   - Select donor civilization architecture and initialize `.aoe4mod` project.
   - Implement starting resources, passive Scout/Fishing Boat bonuses, and base roster overrides.
   - Build the `Feitoria` vertical slice (4×4 building, placement rules, +40% eco HP influence, SCAR drop-off tracker, `50/100/150` passive scaling & permanent Arrow Emplacements, `Ordenança` training).
   - Implement the remaining 5 land unique units, `War Nau`, and all 7 unique technologies.
   - Implement all 6 Landmarks and their SCAR hooks (`Aveiro Saltworks` Feitoria exemption, starting income and free Ordenança, `Palmela Castle` 1:10 kill-value meter + toggle, `Alcobaça Monastery` global +5%/Relic Feitoria buff, `Portas da Cruz Foundry` -50% Wood / +30% speed, `Sintra Palace` +1% per tech).
   - Playtest and tune numbers.
2. **Phase 2 — Garrison Independent Civilization:**
   - Migrate to Garrison native civilization dropdown (`Tuning Pack = None`).
   - Author custom Blender 3D models/visuals, UI flags/badges, and scripted Portuguese unit voices & music.
