# LEGO Technic Build Guide — Flatbed Standard 8mm Telecine Scanner (`32×32` + Plate Outriggers)

This manual uses a **Flatbed Layout** (like a Steenbeck film editor): both 8mm reels lie **flat (horizontal)** on vertical Technic axles anchored to a standard **`32×32` baseplate (`3811`)** extended with sturdy **South and East plate outriggers** (eliminating the need for a `48×48` baseplate). The film travels off the Supply Reel **dead straight down `col 13.5`** on its 8mm edge through a **`1.6 mm` smooth SNOT film gate**, stays dead straight into a **3-Roller "Omega-Wrap" (`G1 → M → G2`) Capstan Drive** (Entry Guide `G1` `(12.5, 18.5)` → **`225.8°` counter-clockwise** around Motorized Capstan `M` `(9.5, 20.5)` → Exit Guide `G2` `(12.5, 22.5)` for **`~15.8×` capstan grip** with zero sideways gate pull!), and feeds onto the **West rim** of the counter-clockwise Take-Up Reel `(col 9.5, row 35.5)`.

> **Canonical 60-Step LEGO PDF Booklet (Max 4 pcs/step, with part length×width labels):** Open [telecine_lego_booklet.pdf](telecine_lego_booklet.pdf) for the official LPub3D printable manual! Also inspect [cad/telecine_flatbed.ldr](../cad/telecine_flatbed.ldr) in LeoCAD.

---

## Verified Engineering Guarantees (Checked in `src/generate_ldraw.py`)

1. **`32×32` + 4–6-Stud-Anchored Plate Outriggers:** All main optics, gearbox, film gate, LED, West stepper cradle, and Supply Reel sit squarely on the `32×32` baseplate (`3811`); five `2×12` plates (`2445`: `3×` East anchored **4 studs deep**, `2×` South anchored **6 studs deep**) extend the Take-Up and Camera decks cleanly, with height-matching `2×2` / `2×4` plates keeping both reels and the HQ Camera dead-level. *(Tuck a `~1.3 mm` piece of cardboard/cereal-box cardstock under the cantilevered South and East plate ends so they never flex.)*
2. **Full 3", 5" & 7" (400 ft) Reel Clearance:** Supply `(col 10.5, row 0.5)` has **`96.3 mm`** radial clearance and Take-Up `(col 9.5, row 35.5)` ALSO has **`96.3 mm`** (`> 89.0 mm` required for a 7-inch reel).
3. **3-Roller Omega-Wrap Capstan (`G1 → M → G2`) + Dual-Captured Overhead Bridge:** Film exits the `col 13.5` Film Gate dead straight onto the East rim (`col 13.55`) of bare smooth plastic Entry Guide `G1` `(col 12.5, row 18.5)`, curves `112.9°` CW into the `4.76 mm` slot around Motorized Capstan `M` `(col 9.5, row 20.5)` for a **`225.8°` CCW rubber-tire wrap (`~15.8×` capstan grip!)**, exits around bare smooth plastic Exit Guide `G2` `(col 12.5, row 22.5)`, and glides smoothly onto the West rim of the Take-Up Reel. Lower `32001` (`2×6` Technic plate) + `3738` and Upper `3738` + `4× 3023` step-out corbels + `2× 3709b` caps lock **all three axles (`G1`, `M`, `G2`) top-and-bottom** with zero tilting, zero jamming, and zero axle-to-brick collisions!
4. **Pure-LEGO Turntable + Drive-Pin Reel Hubs + `24T → 8T` Supply Friction Brake:** Both Supply and Take-Up reels drop straight onto real `40T` (`3649`) turntables fitted with `2× 2780` drive pins (catch the reel spokes for zero axle slip) and a `7.8 mm` `3713` centering bush (snug fit inside standard `8.0 mm` 8mm bores). Underneath the Supply pedestal sits a `24T → 8T` (`3:1` step-up) gear brake with a tunable yellow `3713` drag bush so film stays lightly taut flat against the West gate cheeks!
5. **Straight Uncrossed `~2:1` Slip-Clutch Take-Up Drive:** The Take-Up spindle `(col 9.5, row 35.5)` sits **directly South** of the Motorized Capstan shaft `(col 9.5, row 20.5)` (`120.0 mm` apart). Driving a `~10 mm` `1L` bush (`3713`) from the `~20 mm` Driven pulley (`4185`) with an uncrossed thin rubber band winds the Take-Up Reel smoothly **counter-clockwise** at `~2:1` overdrive—receiving film tangentially onto its **West rim** (`4.0 mm` belt clearance).
6. **Precision `1.6 mm` (`4 LDU`) SNOT Film Gate & West-Protruding Dual-Wall Worm Axle:** SNOT corner bricks (`87087` West + `4070` East) + vertical smooth black tiles (`3070b`) flatten curled film at focus (`16 mm` open window), and the `10L` worm axle (`3737`) spans **both** `col 6` & `col 12` Layer-3 walls, protruding West to `col 4.0` right above the `19.2 mm` Step 20 blue stepper cradle (`cols 0–3, rows 22–23`).
7. **Strictly 1× `64179` Frame (`5×7`):** Side-pinned horizontally with `4× 2780` friction pins into flanking studded `1×6` Technic walls—zero studless-on-studs stacking.

---

## Exact Verified Master Parts List (202 Real LEGO Pieces + 2 Diffuser Slot Stand-Ins)

*(Excludes the translucent amber film strip visual guide, LED stand-in bricks, and 16mm/35mm lens/camera PCB bricks in `cad/telecine_flatbed.ldr`.)*

| Qty | Part ID | Part Name | Color | Role |
| :---: | :---: | :--- | :--- | :--- |
| 1 | `3811` | Baseplate `32×32` (`25.6 × 25.6 cm`) | Light Gray / Any | Core rigid optical & gearbox foundation |
| 5 | `2445` | Plate `2×12` | Light Gray / Any | `3×` East Camera deck (4-stud anchor) + `2×` South Take-Up outriggers (6-stud anchor, `cols 8–11` open) |
| 1 | `64179` | Technic Frame `5×7` Open Center *(only 1!)* | Dark Gray / Any | Side-pinned gearbox core (`cols 6–12`) |
| 2 | `3895` | Technic Brick `1×12` w/ Holes | Dark Gray / Black | East sliding camera track rails |
| 6 | `3894` | Technic Brick `1×6` w/ Holes | Dark Gray / Any | Dual gearbox bearing walls (`cols 6 & 12`) |
| 6 | `3738` | Technic Plate `2×8` w/ Holes | Dark Gray / Any | Supply (2×), Take-Up (2×), Lower Gearbox (1×), Overhead `M` Bridge (1×) |
| 1 | `32001` | Technic Plate `2×6` w/ 5 Holes | Dark Gray / Any | Lower Omega carrier for Entry Guide `G1` & Exit Guide `G2` (`cols 12–13`) |
| 2 | `3709b` | Technic Plate `2×4` w/ Holes | Dark Gray / Any | Top capture plates locking `G1` & `G2` to the Overhead Bridge (`y = -184`) |
| 4 | `3737` | Technic Axle `10L` | Black | Supply, Take-Up, Driven Capstan `M` & West-protruding dual-wall Worm shafts |
| 2 | `3706` | Technic Axle `6L` | Black | Vertical shafts for Entry Guide `G1` & Exit Guide `G2` |
| 1 | `3705` | Technic Axle `4L` | Black | Vertical Supply `8T` friction-brake shaft |
| 15 | `3713` | Technic Bush `1L` | 13× Light Gray, 2× Yellow | Spindle/worm/bridge locks (`G1, M, G2`) + `7.8 mm` reel centering + Take-Up groove + Supply drag bush |
| 1 | `4716` | Technic Worm Gear `2L` | Dark Gray | Self-locking drive worm |
| 2 | `3648` | Technic Gear 24-Tooth | Dark Gray | Driven capstan gear (1×) + Supply drag brake (1×) |
| 1 | `3647` | Technic Gear 8-Tooth | Dark Gray | Supply `3:1` step-up friction brake gear |
| 2 | `3649` | Technic Gear 40-Tooth | Light Gray / Any | Supply & Take-Up reel turntable hubs |
| 1 | `4185` | Technic Wedge Belt Pulley | Yellow / Any | Driven shaft bottom pulley (`~20 mm` groove) |
| 1 | `58090` | Flat-Sidewall Rubber Tire `30.4×14 VR` | Black | Motorized Capstan `M` (`col 9.5`) grip tire |
| 3 | `55982` | Wheel Rim `14×18` w/ Axlehole | Light Gray / Any | `1×` Inside `58090` on `M` + `2×` bare smooth `16.8 mm` Omega Guides (`G1` & `G2` at `col 12.5`) |
| 8 | `2780` | Technic Friction Pin | Black | Frame side-pins (4×) + reel spoke drive pins (4×) |
| 2 | `87087` | Brick `1×1` w/ Stud on 1 Side (SNOT) | **Black** | Film Gate West vertical cheek mounts |
| 2 | `4070` | Brick `1×1` Headlight (SNOT) | **Black** | Film Gate East recessed cheek mounts |
| 10 | `3024` | Plate `1×1` | **Black** | 4× Gate floor corners + 6× SNOT shims |
| 4 | `3070b` | Tile `1×1` Smooth | **Black** | Precision `1.6 mm` SNOT Film Gate glide faces |
| 3 | `2431` | Tile `1×4` Smooth | 2× **Black**, 1× Yellow | 2× Gate floor glide + 1× straight `col 9.5` belt marker |
| 21 | `3001` | Brick `2×4` | 20× **Black**, 1× Dark Gray | Film Gate (8×), LED (8×), Camera (4×) & West Stepper cradle (1×) |
| 40 | `3010` | Brick `1×4` | **Black** | Diffuser stand (4×) + `32 mm` Light Tunnel (36×) |
| 4 | `3003` | Brick `2×2` | Light Gray / Any | Take-Up pedestal risers (`cols 6–7 & 12–13`) |
| 21 | `3004` | Brick `1×2` | Light Gray / Any | Supply open-window (6×), Gearbox col 13 (3×), `32001` North support (3×), West & East overhead towers (`cols 6 & 15`, 9×) |
| 6 | `3795` | Plate `2×6` | **Black** | `32 mm` Light Tunnel roof |
| 7 | `3022` | Plate `2×2` | Light Gray / Any | Take-Up height shims (4×) + Overhead corbels (3×) |
| 6 | `3023` | Plate `1×2` | Light Gray / Any | Lower `32001` N/S shims (2×) + Overhead `G1`/`G2` step-out corbels (`cols 11 & 14`, 4×) |
| 11 | `3020` | Plate `2×4` | 8× **Black**, 2× Light Gray, 1× Blue | Gate floor/roof (4×), Camera centerline shims (4×) & West Stepper shelf (3×) |
| 1 | — | **`5mm × 5mm` Flexible Shaft Coupler** *(or `3/16"` ID vinyl tubing + 2 zip-ties)* | Silver / Clear | Joins 28BYJ-48 `5mm` shaft to Step 19 West `10L` worm axle |
| — | `#16` Bands & Zip-ties | Small Silicone Rubber Bands, Cable Ties & `~1.3 mm` Cardboard Shims | Any | Take-up slip-clutch belt, optional Supply drag rubber band, motor/camera mounts & overhang support |

*(Note: The `2× White 3010` bricks in Steps 40–41 mark where your **recycled white milk-jug HDPE diffuser (`~35 × 25 mm`)** sits—tape or clip it across the col-8 stand; the amber `3069b`/`6636` tiles in Steps 59–60 are a **visual film-path guide**, not LEGO parts.)*

---

## Step-by-Step Build Summary (Matches `docs/telecine_lego_booklet.pdf`)

1. **Steps 1–12 (Bag 1 · Foundation & Turntable Reel Towers):** Lay the `32×32` baseplate, anchor `3× 2×12` East Camera deck plates + `1×12` track rails (`cols 28–39`), anchor `2× 2×12` South Take-Up outriggers (`cols 6–7` & `12–13`, `rows 26–37`, leaving `cols 8–11` open), tuck `~1.3 mm` cardboard under overhangs, build the North Supply `(col 10.5, row 0.5)` open-window pedestal with its **`24T → 8T` (`3:1`) friction drag brake** + yellow drag bush, build the height-matched South Take-Up `(col 9.5, row 35.5)` pedestal with its yellow `3713` overdrive bush, and top **both** reels with `40T` (`3649`) turntables + `2× 2780` drive pins + `7.8 mm` centering bushes.
2. **Steps 13–31 (Bag 2 · 3-Roller Omega-Wrap Capstan & Dual-Captured Bridge):** Build the `cols 6 & 12` gearbox walls + `col 13` East lower column, side-pin your **only `64179` (`5×7`) frame**, install the `2×8` lower plate (`cols 6–13`), mount Motorized Capstan `M` (`24T` gear + `55982`/`58090` rubber tire) at `(col 9.5, row 20.5)`, capture the `10L` worm axle across **both** Layer-3 walls protruding West to `col 4.0`, build the `19.2 mm` blue stepper cradle on the West edge (`cols 0–3, rows 22–23`), mount Lower `32001` (`cols 12–13, rows 18–23`) and drop the twin bare smooth `55982` Guide Rims **`G1` `(12.5, 18.5)`** and **`G2` `(12.5, 22.5)`** on `6L` axles, build the West (`col 6`) & East (`col 15`) Overhead Bridge towers + corbel shims, lock `M` into Overhead `3738` (`cols 7–14`), snap the `4× 3023` step-out corbels (`cols 11 & 14`), lock **`G1` & `G2`** into `2× 3709b` top capture plates + `3713` bushes, and stretch the straight uncrossed slip-clutch belt down `col 9.5`.
3. **Steps 32–52 (Bag 3 · Optics Gate):** Build the black Film Gate pedestal (`cols 12–15, rows 13–16`), lay the smooth `2431` film floor, mount `87087` West and `4070` East SNOT bricks + vertical `3024` shims + vertical `3070b` smooth tiles for the **`1.6 mm` film channel**, cap the gate roof, place the `col 8` diffuser stand, and build the `32 mm` wide Light Tunnel *(build just Section 1 if using the Official 16mm lens, or all 3 sections for a 35mm lens)*.
4. **Steps 53–60 (Bag 4 · Camera, LED & 3-Roller Omega Film Thread):** Build the Far West LED pedestal (`cols 0–3, rows 13–16`), build the calibrated Sliding HQ Camera Pedestal (`y = -72` between the `1×12` rails, aiming dead-center down the tunnel), wire ULN2003 per [docs/wiring.md](wiring.md), thread the film dead straight down `col 13.5` onto **`G1`** `(12.5, 18.5)` → `~226°` CCW Omega-wrap around **`M`** `(9.5, 20.5)` → **`G2`** `(12.5, 22.5)` → South-West onto the West rim of the CCW Take-Up `40T` hub, and calibrate:
   ```bash
   uv run python src/scanner.py --calibrate --show-debug
   ```
