# LEGO Technic Build Guide — Flatbed Standard 8mm Telecine Scanner (48×48 Engineering Edition)

This manual uses a **Flatbed Layout** (like a Steenbeck film editor): both 8mm reels lie **flat (horizontal)** on vertical Technic axles anchored to a rigid **`48×48` baseplate (`4186`)**. The film travels in **one straight horizontal line (`col 16.5`)** on its 8mm edge—never twisting, never sagging, and staying cleanly inside the `<0.5 mm` macro depth of field through a **1.6 mm smooth SNOT film gate**.

> **Canonical 51-Step LEGO PDF Booklet (Max 4 pcs/step):** Open [telecine_lego_booklet.pdf](telecine_lego_booklet.pdf) for the official LPub3D printable manual with full 3D visual callouts! Also see [cad/telecine_flatbed.ldr](../cad/telecine_flatbed.ldr) in LeoCAD.

---

## Verified Engineering Guarantees (Checked in `src/generate_ldraw.py`)

1. **Full 3", 5" & 7" (400 ft) Reel Clearance:** Both Supply `(col 13.5, row 8.5)` and Take-Up `(col 14.5, row 42.5)` spindles have **`96.3 mm` (`> 89.0 mm`)** radial clearance to the nearest obstacle at film-plane height.
2. **Precision `1.6 mm` (`4 LDU`) SNOT Film Gate:** SNOT corner bricks (`87087` West + `4070` East) holding vertical `1×1` smooth black tiles (`3070b`) flatten curled Standard 8mm film right at the focal plane while leaving an unobstructed `16 mm` optical aperture window across `rows 22–23`.
3. **Dual-Wall Supported Worm-Gear Axle:** A `10L` horizontal axle (`3737`) passes through **both** West (`col 15`) and East (`col 21`) Layer-3 `1×6` Technic walls (`3894`), locked axially with `1L` bushings (`3713`) so the `2L` worm gear cannot deflect away from the `24T` gear.
4. **Belt-Clear Idler Archway & Smooth Pinch Rollers:** Smooth flat-profile `30.4×14 VR` tires (`58090` on `55982` rims) meet dead-center along `col 16.5`, and a `48 mm` archway (`cols 13–20, rows 34–35`) leaves clear path underneath for the slip-clutch rubber belt.
5. **Strictly 1× `64179` Frame (`5×7`):** Side-pinned horizontally with `4× 2780` friction pins into flanking studded `1×6` Technic walls—zero studless-on-studs stacking.

---

## Exact Verified Master Parts List (166 Real LEGO Pieces + 2 Acrylic Slot Stand-Ins)

*(Excludes the translucent amber film strip visual guide, LED emitter bricks, 35mm lens/camera PCB bricks, and the 40T visual reel flange proxies in `cad/telecine_flatbed.ldr`.)*

| Qty | Part ID | Part Name | Color | Role |
| :---: | :---: | :--- | :--- | :--- |
| 1 | `4186` | Baseplate `48×48` (`38.4 × 38.4 cm`) | Light Gray / Any | Rigid optical & reel foundation |
| 1 | `64179` | Technic Frame `5×7` Open Center *(only 1!)* | Dark Gray / Any | Side-pinned gearbox core |
| 2 | `3703` | Technic Brick `1×16` w/ Holes | Dark Gray / Black | East sliding camera bench rails |
| 6 | `3894` | Technic Brick `1×6` w/ Holes | Dark Gray / Any | Dual gearbox bearing walls |
| 6 | `3738` | Technic Plate `2×8` w/ Holes | Dark Gray / Any | Reel towers (4×), gearbox top (1×), belt archway (1×) |
| 4 | `3737` | Technic Axle `10L` | Black | Supply, Take-Up, Driven & dual-wall Worm shafts |
| 1 | `3705` | Technic Axle `4L` | Black | Vertical Idler pinch roller shaft |
| 7 | `3713` | Technic Bush `1L` | Light Gray | Spindle & axial worm-gear locks |
| 1 | `4716` | Technic Worm Gear `2L` | Dark Gray | Self-locking drive worm |
| 1 | `3648` | Technic Gear 24-Tooth | Dark Gray | Vertical driven roller gear |
| 2 | `4185` | Technic Wedge Belt Pulley | Yellow / Any | Bottom slip-clutch drive pulleys |
| 2 | `58090` | Smooth-Sidewall Rubber Tire `30.4×14 VR` | Black | Driven & Idler pinch rollers |
| 2 | `55982` | Wheel Rim `14×18` w/ Axlehole | Light Gray / Any | Hubs for `58090` pinch tires |
| 1 | `32524` | Technic Liftarm `1×7` Thick | Yellow / Any | Spring-loaded pivoting idler arm |
| 4 | `2780` | Technic Friction Pin | Black | Side-pins `64179` into `3894` walls |
| 1 | `3673` | Technic Frictionless Pin | Light Gray | Free-swinging idler arm pivot |
| 2 | `87087` | Brick `1×1` w/ Stud on 1 Side (SNOT) | **Black** | Film Gate West vertical cheek mounts |
| 2 | `4070` | Brick `1×1` Headlight (SNOT) | **Black** | Film Gate East recessed cheek mounts |
| 10 | `3024` | Plate `1×1` | **Black** | 4× Gate floor corners + 6× SNOT shims |
| 4 | `3070b` | Tile `1×1` Smooth | **Black** | Precision `1.6 mm` SNOT Film Gate glide faces |
| 3 | `2431` | Tile `1×4` Smooth | 2× **Black**, 1× Yellow | 2× Gate floor glide + 1× belt route marker |
| 25 | `3001` | Brick `2×4` | 24× **Black**, 1× Dark Gray | Film Gate, LED, Camera & Stepper pedestals |
| 40 | `3010` | Brick `1×4` | **Black** | Diffuser stand (4×) + `32 mm` Light Tunnel (36×) |
| 12 | `3003` | Brick `2×2` | Light Gray / Any | Supply & Take-Up pedestal risers |
| 9 | `3004` | Brick `1×2` | Light Gray / Any | Gearbox outer col (3×) + Belt archway pillars (6×) |
| 6 | `3795` | Plate `2×6` | **Black** | `32 mm` Light Tunnel roof |
| 11 | `3020` | Plate `2×4` | 8× **Black**, 2× Light Gray, 1× Blue | Gate floor/roof, Camera shims & adjustable Motor shelf |
| 1 | — | **`5mm × 5mm` Flexible Shaft Coupler** *(or `3/16"` ID vinyl tubing + 2 zip-ties)* | Silver / Clear | Joins 28BYJ-48 `5mm` shaft to Step 16 `10L` worm axle |
| — | `#16` Bands & Zip-ties | Small Silicone Rubber Bands & Cable Ties | Any | Pinch tension, slip-clutch belt & motor mount |

*(Note: The `2× White 3010` bricks in Steps 30–31 mark where your **3 mm milky-white cast acrylic (#2447)** diffuser sits; the `5× Amber 6636` tiles in Steps 50–51 are a **visual film-path guide**, not LEGO parts.)*

---

## Step-by-Step Build Summary (Matches `docs/telecine_lego_booklet.pdf`)

1. **Steps 1–9 (Bag 1 · Foundation):** Lay the `48×48` baseplate, snap the `1×16` East sliding camera track rails (`rows 20 & 25, cols 31–46`), and build the North Supply `(col 13.5, row 8.5)` and South Take-Up `(col 14.5, row 42.5)` reel pedestals with vertical `10L` axles and bottom yellow pulley.
2. **Steps 10–21 (Bag 2 · Film Drive):** Build the `cols 15 & 21` gearbox walls, side-pin your **only `64179` (`5×7`) frame** with `4× 2780` friction pins, mount the `24T` gear + `55982`/`58090` smooth pinch roller, capture the `10L` worm-gear axle across **both** Layer-3 walls, build the `cols 25–28` stepper motor cradle, build the `48 mm` belt-clear archway (`rows 34–35`), and install the yellow pivoting idler arm (`32524`) with the second smooth roller.
3. **Steps 22–42 (Bag 3 · Optics Gate):** Build the black Film Gate pedestal (`cols 15–18, rows 21–24`), lay the smooth `2431` film floor, mount `87087` West and `4070` East SNOT bricks + vertical `3024` shims + vertical `3070b` smooth tiles for the **`1.6 mm` film channel**, cap the gate roof, place the `col 11` diffuser stand, and build the `96 mm × 32 mm` wide Light Tunnel (`cols 19–30, rows 20 & 25`) capped with `2×6` plates (`3795`).
4. **Steps 43–51 (Bag 4 · Camera, LED & Film Thread):** Build the Far West LED pedestal (`cols 3–6`), drop the Sliding HQ Camera Pedestal between the `1×16` track rails (`cols 33–36`), adjust focus by sliding East–West until an 8mm frame fills ~80–85% of the view, thread film along `col 16.5`, wire ULN2003 per [docs/wiring.md](wiring.md), and calibrate:
   ```bash
   uv run python src/scanner.py --calibrate --show-debug
   ```
