# LEGO Technic Build Guide — Flatbed Standard 8mm Telecine Scanner (`32×32` + Plate Outriggers)

This manual uses a **Flatbed Layout** (like a Steenbeck film editor): both 8mm reels lie **flat (horizontal)** on vertical Technic axles anchored to a standard **`32×32` baseplate (`3811`)** extended with sturdy **South and East plate outriggers** (eliminating the need for a `48×48` baseplate)—with **100% full-thickness `8.0 mm` Studless Technic Beams** (`0×` flexing Technic plates anywhere!). The film travels off the Supply Reel `(col 10.0, row 0.5)` **dead straight down `col 13.00`** on its 8mm edge through a **`1.6 mm` smooth SNOT film gate**, stays dead straight into a **3-Roller "Omega-Wrap" (`G1 → M → G2`) Capstan Drive** inside a **Zero-Cantilever 3-Rail Full-Box Beam Cage**—enclosing **ALL THREE rollers (`G1`, `M`, and `G2`) top and bottom** directly inside full-width horizontal Technic bearing rails (`North 1×9 [G1]`, `Center 1×7 [M]`, `South 1×9 [G2]`, locked at 4 stations by `1×5` cross-ties with both top and bottom `3713` lock bushes on `G1` & `G2`!)—for **`~15.8×` capstan grip** with zero sideways gate pull, and feeds onto the **West rim** of the counter-clockwise Take-Up Reel `(col 9.0, row 35.5)`. *(Note: the Supply and Take-Up reel turntables remain intentionally open on top so 8mm film reels can drop on and off, while supported underneath inside twin `1×11` / `1×7` full-thickness beam bearings.)*

> **Canonical 73-Step LEGO PDF Booklet (Max 4 pcs/step, with part length×width labels):** Open [telecine_lego_booklet.pdf](telecine_lego_booklet.pdf) for the official LPub3D printable manual! Also inspect [cad/telecine_flatbed.ldr](../cad/telecine_flatbed.ldr) in LeoCAD.

---

## Verified Engineering Guarantees (12 Automated Checks in `src/generate_ldraw.py`)

1. **`32×32` + 4–6-Stud-Anchored Plate Outriggers:** All main optics, gearbox, film gate, LED, and Supply Reel sit squarely on the `32×32` baseplate (`3811`); six `2×12` plates (`2445`: `3×` East Camera deck anchored **4 studs deep**, `2×` South Take-Up outriggers anchored **6 studs deep**, and **`1×` West Stepper outrigger** anchored **6 studs deep**) extend the Camera, Take-Up, and Stepper decks cleanly, with height-matching `2×4` plates keeping both reels, the HQ Camera, and the stepper shelf dead-level. *(Tuck a `~1.3 mm` piece of cardboard/cereal-box cardstock under the cantilevered East, South, and West plate ends so they never flex.)*
2. **Full 3", 5" & 7" (400 ft) Reel Clearance:** Supply `(col 10.0, row 0.5)` has **`96.7 mm`** radial clearance and Take-Up `(col 9.0, row 35.5)` has **`98.3 mm`** (`> 89.0 mm` required for a 7-inch reel).
3. **Zero-Technic-Plate Beam Exoskeleton (`G1 → M → G2` Omega-Wrap):** Every single rotating shaft bearing in Bag 1 and Bag 2 uses full-thickness **`8.0 mm` Studless Technic Beams** (`32523` `1×3`, `32316` `1×5`, `32524` `1×7`, `40490` `1×9`, `32525` `1×11`, `32526` `3×5` L-beams) pinned rigidly with `48989` 4-Pin Cross Blocks and `2780`/`6558` friction pins—**zero `3.2 mm` Technic plates (`0× 3738`, `0× 32001`, `0× 3709b`)** anywhere in the machine, so reel-after-reel film tension cannot flex or work stud clutch loose!
4. **Pure-LEGO Turntable + Drive-Pin Reel Hubs + `24T → 8T` Supply Friction Brake:** Both Supply and Take-Up reels drop straight onto real `40T` (`3649`) turntables fitted with `2× 2780` drive pins (catch the reel spokes for zero axle slip) and a `7.8 mm` `3713` centering bush (snug fit inside standard `8.0 mm` 8mm bores). Inside the `1×11` beam Supply tower sits a `24T → 8T` (`3:1` step-up) gear brake with a tunable yellow `3713` drag bush so film stays lightly taut flat against the West gate cheeks!
5. **Straight Uncrossed `~2:1` Slip-Clutch Take-Up Drive:** The Take-Up spindle `(col 9.0, row 35.5)` sits **directly South** of the Motorized Capstan shaft `(col 9.0, row 20.5)` (`120.0 mm` apart). Driving a `~10 mm` `1L` bush (`3713`) from the `~20 mm` Driven pulley (`4185`) with an uncrossed thin rubber band winds the Take-Up Reel smoothly **counter-clockwise** at `~2:1` overdrive—receiving film tangentially onto its **West rim** (**`8.0 mm`** belt clearance!).
6. **Precision `1.6 mm` (`4 LDU`) SNOT Film Gate & Extended `12L` Worm Axle:** SNOT corner bricks (`87087` West + `4070` East) + vertical smooth black tiles (`3070b`) center the `1.6 mm` film channel at exact `col 13.00`, while twin `3×5` Bent 90° Technic L-Beams (`32526` at `cols 5 & 13`) carry the horizontal `12L` worm axle (`3708`, `y = -58`) projecting **`16.0 mm` (`2.0` full studs)** cleanly West past `col 4.5` into a wide-open `32 mm` coupler bay above the `y = -40` West Outrigger stepper shelf (`cols -3..0, rows 22–23`).
7. **Strictly 1× `64179` Frame (`5×7`):** Side-pinned horizontally with `3× 6558` (`3L` blue pins) + `1× 2780` into flanking `1×6` Technic walls and outer Technic beams—zero studless-on-studs stacking.

---

## Exact Verified Master Parts List (245 Real LEGO Pieces + 2 Diffuser Slot Stand-Ins)

*(Excludes the translucent amber film strip visual guide, LED stand-in bricks, and 16mm/35mm lens/camera PCB bricks in `cad/telecine_flatbed.ldr`.)*

| Qty | Part ID | Part Name | Color | Role |
| :---: | :---: | :--- | :--- | :--- |
| 1 | `3811` | Baseplate `32×32` (`25.6 × 25.6 cm`) | Light Gray / Any | Core rigid optical & gearbox foundation |
| 6 | `2445` | Plate `2×12` | Light Gray / Any | `3×` East Camera deck (4-stud anchor) + `2×` South Take-Up outriggers + `1×` West Stepper outrigger (6-stud anchors) |
| 1 | `64179` | Technic Frame `5×7` Open Center *(only 1!)* | Dark Gray / Any | Side-pinned gearbox core (`cols 6–12`) |
| 2 | `3895` | Technic Brick `1×12` w/ Holes | Dark Gray / Black | East sliding camera track rails |
| 4 | `3894` | Technic Brick `1×6` w/ Holes | Dark Gray / Any | Base gearbox anchor walls (`cols 6 & 12`, Layers 1–2) |
| 8 | `3701` | Technic Brick `1×4` w/ Holes | Dark Gray / Any | Pure-beam tower anchors (`4×` Supply, `2×` Take-Up, `2×` East exoskeleton `col 16`) |
| 8 | `32523` | Technic Beam `1×3` | Light Gray | Vertical tower uprights (`8×` Supply & Take-Up) |
| 8 | `32316` | Technic Beam `1×5` | Dark Gray | `4×` Lower (`cols 6, 7, 11, 14`) & `4×` Upper (`cols 6, 7, 11, 14`) 3-rail cross-ties |
| 8 | `32524` | Technic Beam `1×7` | `4×` Light Gray, `4×` Dark Gray | `4×` LBG vertical exoskeleton towers (`cols 5 & 15`) + `2×` DBG Take-Up beams + `2×` DBG Lower & Upper Center `M` bearing rails |
| 4 | `40490` | Technic Beam `1×9` | Dark Gray | Lower & upper North (`G1`, `row 18.5`) and South (`G2`, `row 22.5`) full-width bearing rails (`cols 6–14`) |
| 2 | `32525` | Technic Beam `1×11` | Dark Gray | Supply lower & upper bearing beams (`cols 5–15`) |
| 2 | `32526` | Technic Beam `3×5` Bent 90° | Light Gray | Twin worm-axle bearing L-beams (`cols 5 & 13`) |
| 8 | `48989` | Technic Cross Block `1×3` w/ 4 Pins | Dark Gray | Rigid corner joints (`2×` Supply, `2×` Take-Up, `4×` Omega exoskeleton corners) |
| 46 | `2780` | Technic Friction Pin `2L` | Black | Pin-locks across 2-layer beam joints & 3-rail cross-ties + `4×` reel spoke drive pins |
| 7 | `6558` | Technic Friction Pin `3L` | **Blue** | `3×` Frame + L-beam/tower through-pins + `2×` Supply `1×11` & `2×` Take-Up `1×7` 3-layer through-pins (collar flush on top of lower beam!) |
| 3 | `3737` | Technic Axle `10L` | Black | Supply, Take-Up & Driven Capstan `M` vertical shafts |
| 1 | `3708` | Technic Axle `12L` | Black | Horizontal Worm drive shaft (projects `16.0 mm` / `2.0` studs West for coupler!) |
| 2 | `3706` | Technic Axle `6L` | Black | Vertical shafts for Entry Guide `G1` & Exit Guide `G2` |
| 1 | `3705` | Technic Axle `4L` | Black | Vertical Supply `8T` friction-brake shaft |
| 11 | `3713` | Technic Bush `1L` | `9×` Light Gray, `2×` Yellow | Top & bottom axial locks (`G1, G2`), top lock (`M`), worm locks + `7.8 mm` reel centering + Take-Up groove + Supply drag bush |
| 1 | `4716` | Technic Worm Gear `2L` | Dark Gray | Self-locking drive worm |
| 2 | `3648` | Technic Gear 24-Tooth | Dark Gray | Driven capstan gear (`1×`) + Supply drag brake (`1×`) |
| 1 | `3647` | Technic Gear 8-Tooth | Dark Gray | Supply `3:1` step-up friction brake gear |
| 2 | `3649` | Technic Gear 40-Tooth | Light Gray / Any | Supply & Take-Up reel turntable hubs |
| 1 | `4185` | Technic Wedge Belt Pulley | Yellow / Any | Driven shaft bottom pulley (`~20 mm` groove) |
| 1 | `58090` | Flat-Sidewall Rubber Tire `30.4×14 VR` | Black | Motorized Capstan `M` (`col 9.0`) grip tire |
| 3 | `55982` | Wheel Rim `14×18` w/ Axlehole | Light Gray / Any | `1×` Inside `58090` on `M` + `2×` bare smooth `16.8 mm` Omega Guides (`G1` & `G2` at `col 12.0`) |
| 2 | `87087` | Brick `1×1` w/ Stud on 1 Side (SNOT) | **Black** | Film Gate West vertical cheek mounts |
| 2 | `4070` | Brick `1×1` Headlight (SNOT) | **Black** | Film Gate East recessed cheek mounts |
| 10 | `3024` | Plate `1×1` | **Black** | `4×` Gate floor corners + `6×` East SNOT shims (`col 13.00` gate center) |
| 4 | `3070b` | Tile `1×1` Smooth | **Black** | Precision `1.6 mm` SNOT Film Gate glide faces |
| 3 | `2431` | Tile `1×4` Smooth | `2×` **Black**, `1×` Yellow | `2×` Gate floor glide + `1×` straight `col 9.0` belt marker |
| 21 | `3001` | Brick `2×4` | `20×` **Black**, `1×` Dark Gray | Film Gate (`8×`), LED (`8×`), Camera (`4×`) & West Stepper cradle (`1×`) |
| 40 | `3010` | Brick `1×4` | **Black** | Diffuser stand (`4×`) + `32 mm` Light Tunnel (`36×`) |
| 6 | `3795` | Plate `2×6` | **Black** | `32 mm` Light Tunnel roof |
| 13 | `3020` | Plate `2×4` | `8×` **Black**, `4×` Light Gray, `1×` Blue | Gate floor/roof (`4×`), Camera centerline shims (`4×`), Take-Up pads (`4×`) & West Stepper shelf (`1×`) |
| 1 | — | **`5mm × 5mm` Flexible Shaft Coupler** *(or `3/16"` ID vinyl tubing + 2 zip-ties)* | Silver / Clear | Joins 28BYJ-48 `5mm` shaft to Step 23 West `12L` worm axle (`16.0 mm` exposed tip) |
| — | `#16` Bands & Zip-ties | Small Silicone Rubber Bands, Cable Ties & `~1.3 mm` Cardboard Shims | Any | Take-up slip-clutch belt, optional Supply drag rubber band, motor/camera mounts & overhang support |

*(Note: The `2× White 3010` bricks in Steps 53–54 mark where your **recycled white milk-jug HDPE diffuser (`~35 × 25 mm`)** sits—tape or clip it across the col-8 stand; the amber `3069b`/`6636` tiles in Steps 72–73 are a **visual film-path guide**, not LEGO parts.)*

---

## Step-by-Step Build Summary (Matches `docs/telecine_lego_booklet.pdf`)

1. **Steps 1–18 (Bag 1 · Foundation & Pure-Beam Reel Towers):** Lay the `32×32` baseplate, anchor `3× 2×12` East Camera deck + `1×12` rails (`cols 28–39`), anchor `2× 2×12` South Take-Up outriggers (`cols 4–5` & `13–14`, `rows 26–37`, 6-stud anchor), tuck `~1.3 mm` cardboard under overhangs, build the North Supply `(col 10.0, row 0.5)` beam tower (`3701` walls → `32523` uprights → `48989` blocks → Lower `1×11` `32525` locked with `3L` blue `6558` through-pins → `10L` & `4L` axles + `24T → 8T` brake → Upper `1×11` capped down onto the `6558` tips + yellow drag bush), build the height-matched South Take-Up `(col 9.0, row 35.5)` beam tower (`3020` pads → `3701` → `32523` uprights → `48989` blocks → Lower `1×7` `32524` locked with `3L` blue `6558` through-pins → Upper `1×7` + `10L` axle + yellow `3713` overdrive bush), and top **both** reels with `40T` (`3649`) turntables + `2× 2780` drive pins + `7.8 mm` centering bushes.
2. **Steps 19–44 (Bag 2 · Zero-Cantilever 3-Rail Full-Box Cage):** Build the `cols 6 & 12` `1×6` walls + `col 16` `1×4` East anchor wall, side-pin your **only `64179` (`5×7`) frame** with `3× 6558` `3L` blue pins + `2780` pins, mount twin `32526` `3×5` worm L-beams (`cols 5 & 13`) supporting the West-protruding **`12L` (`3708`) worm axle** (`16.0 mm` exposed tip at `col 2.5–4.5, y = -58`) above the West `2×12` outrigger + `y = -40` blue stepper shelf (`cols -3..0, rows 22–23`, leaving a `32 mm` coupler bay!), raise the `4×` vertical `1×7` Exoskeleton Towers (`cols 5 & 15`), assemble the pinned **Lower 3-Rail Deck** (`48989` + `1×5` side bridges → waiting pins → `North 1×9 [G1]`, `South 1×9 [G2]` → inner `1×5` ties → `Center 1×7 [M]`), install Capstan `M` (`9.0, 20.5`), Entry Guide `G1` (`12.0, 18.5` + bottom `3713` bush), and Exit Guide `G2` (`12.0, 22.5` + bottom `3713` bush), thread and lock the mirror **Upper 3-Rail Deck** (`48989` + `North 1×9 [G1]`, `Center 1×7 [M]`, `South 1×9 [G2]` + `4× 1×5` cross-ties + top `3713` cap bushes on all three wheels), and stretch the straight uncrossed slip-clutch belt down `col 9.0`.
3. **Steps 45–65 (Bag 3 · Optics Gate):** Build the black Film Gate pedestal (`cols 12–15, rows 13–16`), lay the smooth `2431` film floor, mount `87087` West (`0` spacer plates) and `4070` East (`3` spacer plates) + `3070b` smooth tiles centering the **`1.6 mm` film channel at exact `col 13.00`**, cap the gate roof, place the `col 8` diffuser stand, and build the `32 mm` wide Light Tunnel *(build just Section 1 if using the Official 16mm lens, or all 3 sections for a 35mm lens)*.
4. **Steps 66–73 (Bag 4 · Camera, LED & 3-Roller Omega Film Thread):** Build the Far West LED pedestal (`cols 0–3, rows 13–16`), build the calibrated Sliding HQ Camera Pedestal (`y = -72` between the `1×12` rails), wire ULN2003 per [docs/wiring.md](wiring.md), thread the film dead straight down `col 13.00` onto **`G1`** `(12.0, 18.5)` → `~226°` CCW Omega-wrap around **`M`** `(9.0, 20.5)` → **`G2`** `(12.0, 22.5)` → South-West onto the West rim of the CCW Take-Up `40T` hub, and calibrate:
   ```bash
   uv run python src/scanner.py --calibrate --show-debug
   ```
