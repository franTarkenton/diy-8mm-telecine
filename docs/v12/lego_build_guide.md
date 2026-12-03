# LEGO Technic Build Guide — Flatbed Standard 8mm Telecine Scanner (`32×32` + Plate Outriggers)

This manual uses a **Flatbed Layout** (like a Steenbeck film editor): both 8mm reels lie **flat (horizontal)** on vertical Technic axles anchored to a standard **`32×32` baseplate (`3811`)** extended with sturdy **South and East plate outriggers** (eliminating the need for a `48×48` baseplate). The film travels in **one straight horizontal line (`col 13.5`)** on its 8mm edge—never twisting, never sagging, and staying cleanly inside the `<0.5 mm` macro depth of field through a **`1.6 mm` smooth SNOT film gate**.

> **Canonical 54-Step LEGO PDF Booklet (Max 4 pcs/step, with part length×width labels):** Open [telecine_lego_booklet.pdf](telecine_lego_booklet.pdf) for the official LPub3D printable manual! Also inspect [cad/telecine_flatbed.ldr](../cad/telecine_flatbed.ldr) in LeoCAD.

---

## Verified Engineering Guarantees (Checked in `src/generate_ldraw.py`)

1. **`32×32` + 4-Stud-Anchored Plate Outriggers:** All main optics, gearbox, film gate, LED, and Supply Reel sit squarely on the `32×32` baseplate (`3811`); two outriggers (`3× 2445` `2×12` plates East + `2× 3034` `2×8` plates South) anchor **4 full studs deep** onto the baseplate edge, with height-matching `2×2` / `2×4` plates keeping both reels and the HQ Camera dead-level. *(Tuck a `~1.3 mm` piece of cardboard/cereal-box cardstock under the cantilevered South and East plate ends so they never flex.)*
2. **Full 3", 5" & 7" (400 ft) Reel Clearance:** Supply `(col 10.5, row 0.5)` has **`96.3 mm`** radial clearance and Take-Up `(col 15.5, row 34.5)` has **`91.2 mm`** (`> 89.0 mm` required for a 7-inch reel).
3. **Straight Uncrossed `~2:1` Slip-Clutch Take-Up Drive:** The Take-Up spindle `(col 15.5, row 34.5)` sits **directly South** of the Driven shaft `(col 15.5, row 20.5)`. Driving a `~10 mm` `1L` bush (`3713`) from the `~20 mm` Driven pulley (`4185`) with an uncrossed thin rubber band winds the Take-Up Reel smoothly counter-clockwise at `~2:1` overdrive—keeping even tiny empty 3" cores taut while slipping effortlessly up to full 7" reels (`4.0 mm` archway clearance).
4. **Dedicated 2-Pin Pinch-Roller Tensioner:** The yellow `1×7` pivoting arm (`32524`) lies **flat** on a snug Tan `3/4` Technic Pin (`32002`, short end locked into the thin `3738` archway plate), while a vertical Black Friction Pin (`2780`) on the arm (`col 11.5, row 23.5`) and a second Tan `3/4` pin (`32002`) on the archway (`col 15.5, row 26.5`) hold a light `#12`/`#16` rubber band completely below the tires and film plane.
5. **Precision `1.6 mm` (`4 LDU`) SNOT Film Gate & Dual-Wall Worm Axle:** SNOT corner bricks (`87087` West + `4070` East) + vertical smooth black tiles (`3070b`) flatten curled film at focus (`16 mm` open window), and the `10L` worm axle (`3737`) spans **both** `col 12` & `col 18` Layer-3 walls above the `19.2 mm` Step 19 blue motor shelf.
6. **Strictly 1× `64179` Frame (`5×7`):** Side-pinned horizontally with `4× 2780` friction pins into flanking studded `1×6` Technic walls—zero studless-on-studs stacking.

---

## Exact Verified Master Parts List (173 Real LEGO Pieces + 2 Diffuser Slot Stand-Ins)

*(Excludes the translucent amber film strip visual guide, LED stand-in bricks, 35mm lens/camera PCB bricks, and the 40T visual reel flange proxies in `cad/telecine_flatbed.ldr`.)*

| Qty | Part ID | Part Name | Color | Role |
| :---: | :---: | :--- | :--- | :--- |
| 1 | `3811` | Baseplate `32×32` (`25.6 × 25.6 cm`) | Light Gray / Any | Core rigid optical & gearbox foundation |
| 3 | `2445` | Plate `2×12` | Light Gray / Any | East Camera Outrigger Deck (4-stud anchor) |
| 2 | `3034` | Plate `2×8` | Light Gray / Any | South Take-Up Outriggers (`cols 14–17` open) |
| 1 | `64179` | Technic Frame `5×7` Open Center *(only 1!)* | Dark Gray / Any | Side-pinned gearbox core |
| 2 | `3895` | Technic Brick `1×12` w/ Holes | Dark Gray / Black | East sliding camera track rails |
| 6 | `3894` | Technic Brick `1×6` w/ Holes | Dark Gray / Any | Dual gearbox bearing walls |
| 6 | `3738` | Technic Plate `2×8` w/ Holes | Dark Gray / Any | Reel towers (4×), gearbox top (1×), belt archway (1×) |
| 4 | `3737` | Technic Axle `10L` | Black | Supply, Take-Up, Driven & dual-wall Worm shafts |
| 1 | `3705` | Technic Axle `4L` | Black | Vertical Idler pinch roller shaft |
| 8 | `3713` | Technic Bush `1L` | 7× Light Gray, 1× Yellow | Spindle/worm locks + `2:1` Take-Up overdrive groove |
| 1 | `4716` | Technic Worm Gear `2L` | Dark Gray | Self-locking drive worm |
| 1 | `3648` | Technic Gear 24-Tooth | Dark Gray | Vertical driven roller gear |
| 1 | `4185` | Technic Wedge Belt Pulley | Yellow / Any | Driven shaft bottom pulley (`~20 mm` groove) |
| 2 | `58090` | Flat-Sidewall Rubber Tire `30.4×14 VR` | Black | Driven & Idler pinch rollers |
| 2 | `55982` | Wheel Rim `14×18` w/ Axlehole | Light Gray / Any | Hubs for `58090` pinch tires |
| 1 | `32524` | Technic Liftarm `1×7` Thick | Yellow / Any | Spring-loaded pivoting idler arm (flat) |
| 5 | `2780` | Technic Friction Pin | Black | Frame pins (4×) + moving arm tension pin (1×) |
| 2 | `32002` | Technic Pin `3/4` (Short Plate-Lock) | Tan | Snug idler arm pivot + stationary tension anchor in `3738` |
| 2 | `87087` | Brick `1×1` w/ Stud on 1 Side (SNOT) | **Black** | Film Gate West vertical cheek mounts |
| 2 | `4070` | Brick `1×1` Headlight (SNOT) | **Black** | Film Gate East recessed cheek mounts |
| 10 | `3024` | Plate `1×1` | **Black** | 4× Gate floor corners + 6× SNOT shims |
| 4 | `3070b` | Tile `1×1` Smooth | **Black** | Precision `1.6 mm` SNOT Film Gate glide faces |
| 3 | `2431` | Tile `1×4` Smooth | 2× **Black**, 1× Yellow | 2× Gate floor glide + 1× straight belt marker |
| 25 | `3001` | Brick `2×4` | 24× **Black**, 1× Dark Gray | Film Gate, LED, Camera & Stepper pedestals |
| 40 | `3010` | Brick `1×4` | **Black** | Diffuser stand (4×) + `32 mm` Light Tunnel (36×) |
| 11 | `3003` | Brick `2×2` | Light Gray / Any | Supply (6×), Take-Up (4×) & Archway corbel (1×) |
| 8 | `3004` | Brick `1×2` | Light Gray / Any | Gearbox outer col (3×) + Archway pillars (5×) |
| 6 | `3795` | Plate `2×6` | **Black** | `32 mm` Light Tunnel roof |
| 4 | `3022` | Plate `2×2` | Light Gray / Any | Take-Up pedestal height-match shims |
| 9 | `3020` | Plate `2×4` | 6× **Black**, 2× Light Gray, 1× Blue | Gate floor/roof, Camera shim & adjustable Motor shelf |
| 1 | — | **`5mm × 5mm` Flexible Shaft Coupler** *(or `3/16"` ID vinyl tubing + 2 zip-ties)* | Silver / Clear | Joins 28BYJ-48 `5mm` shaft to Step 18 `10L` worm axle |
| — | `#16` Bands & Zip-ties | Small Silicone Rubber Bands, Cable Ties & `~1.3 mm` Cardboard Shims | Any | Pinch tension, slip-clutch belt, motor mount & overhang support |

*(Note: The `2× White 3010` bricks in Steps 33–34 mark where your **recycled white milk-jug HDPE diffuser (`~35 × 25 mm`)** sits—tape or clip it across the col-8 stand; the `5× Amber 6636` tiles in Steps 53–54 are a **visual film-path guide**, not LEGO parts.)*

---

## Step-by-Step Build Summary (Matches `docs/telecine_lego_booklet.pdf`)

1. **Steps 1–11 (Bag 1 · Foundation & Outriggers):** Lay the `32×32` baseplate, anchor the 3× `2×12` East Camera deck + `1×12` track rails (`cols 28–39`), anchor the 2× `2×8` South Take-Up outriggers (`cols 12–13` & `18–19`, leaving `cols 14–17` open), tuck `~1.3 mm` cardboard under both overhangs, and build the North Supply `(col 10.5, row 0.5)` and height-matched South Take-Up `(col 15.5, row 34.5)` pedestals with the yellow `3713` `1L` bottom overdrive bush.
2. **Steps 12–24 (Bag 2 · Film Drive):** Build the `cols 12 & 18` gearbox walls, side-pin your **only `64179` (`5×7`) frame** with `4× 2780` friction pins, mount the `24T` gear + `55982`/`58090` smooth pinch roller, capture the `10L` worm axle across **both** Layer-3 walls, build the `19.2 mm` adjustable motor shelf (`cols 22–25`), build the corbel belt-clear archway (`cols 10 & 17–18, rows 26–27`), mount the yellow idler arm (`32524`) + moving tension pin (`2780`) + second smooth roller, place the stationary tension anchor pin (`2780`) to loop the pinch rubber band, and stretch the straight uncrossed bottom belt down `col 15.5`.
3. **Steps 25–45 (Bag 3 · Optics Gate):** Build the black Film Gate pedestal (`cols 12–15, rows 13–16`), lay the smooth `2431` film floor, mount `87087` West and `4070` East SNOT bricks + vertical `3024` shims + vertical `3070b` smooth tiles for the **`1.6 mm` film channel**, cap the gate roof, place the `col 8` diffuser stand, and build the `96 mm × 32 mm` wide Light Tunnel (`cols 16–27, rows 12 & 17`) capped with `2×6` plates (`3795`).
4. **Steps 46–54 (Bag 4 · Camera, LED & Film Thread):** Build the Far West LED pedestal (`cols 0–3`), drop the Sliding HQ Camera Pedestal onto the East Outrigger Deck between the `1×12` track rails (`cols 30–33`), wire ULN2003 per [docs/wiring.md](wiring.md), thread film along `col 13.5` onto the West rim of the Take-Up Reel, and calibrate:
   ```bash
   uv run python src/scanner.py --calibrate --show-debug
   ```
