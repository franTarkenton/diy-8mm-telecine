---
name: ldraw-lego-cad
description: >-
  Use whenever generating, editing, or rendering LEGO Technic LDraw (.ldr) CAD
  models or build instructions in this project. Enforces zero brick collisions,
  verified LDraw part orientations, physical mechanical validity, max 4 pieces
  per step, and visual render inspection before sharing.
---

# LEGO / LDraw CAD Quality & Collision Rules

Follow these rules whenever creating or modifying LDraw (`.ldr`) models or LEGO build instructions:

## 1. Zero Brick Collisions, Exact Stud Parity & Real Connections
- **Exact Odd/Even Stud Parity (NEVER place bricks between baseplate bumps!):**
  - On a baseplate where stud centers are odd multiples of 10 LDU (`-310 + col*20` for integer `col`):
    - Any **ODD-stud** dimension (`1, 3, 5, 7, ...`) MUST have an **integer** center (`col = int`, so `x % 20 == 10`).
    - Any **EVEN-stud** dimension (`2, 4, 6, 8, 16, ...`) MUST have a **half-integer** center (`col = int + 0.5`, so `x % 20 == 0`).
  - Enforce this programmatically with a stud-parity validator in `src/generate_ldraw.py`.
- **Never snap studless Technic liftarms/frames onto top studs:** Studless parts like the `5×7` frame (`64179`) have no bottom tubes—always **side-pin** them with horizontal Technic friction pins (`2780`) into flanking studded Technic bricks (`3701`/`3702`/`3703`) at exact pin-hole height (`10 LDU` below the brick's top surface), and snap any upper bricks onto the studded flanking bricks.
- **Never place two bricks in the same 3D volume** (e.g., two perpendicular bricks crossing at the same `y` layer, or duplicate bricks stacked at the same `(x, y, z)`).
- Always butt-joint perpendicular rails cleanly using shorter bricks (e.g., `1×6` `3894.dat` fitting strictly between two `1×16` rails) or offset them onto different vertical layers.
- Never leave bricks floating in mid-air—every brick must rest solidly on studs, plates, or pinned Technic supports below it.

## 2. Physical & Mechanical Validity
- **Reels & film paths:** Film reels must always lie in-plane with the film travel direction (exact tangent unwinding, zero sideways twist).
- **Pinch rollers:** Rubber pinch rollers must roll *along* the flat faces of the film (flat horizontal tires on vertical axles for a flatbed layout).
- **Gears:** Worm gear (`4716`) and 24-tooth gear (`3648`) must sit on perpendicular axles at exact meshing distance without phantom intermediate gears.
- **Visual stand-ins:** Any non-LEGO proxy (e.g., translucent amber film strip, motor body, PCB) must be explicitly labeled as a visual stand-in so the builder never tries to snap it onto studs.

## 3. Verified LDraw Local Axes (Measured Recursively From `/usr/share/ldraw/parts/`)
- **Baseplate (`3811.dat` 32×32 or `4186.dat` 48×48):** `Y = 0` is top surface; negative `Y` goes UP (`1 stud = 20 LDU`, `1 plate = 8 LDU`, `1 brick = 24 LDU`). Use `4186.dat` (`48×48`) for any telecine layout supporting real 5"–7" horizontal 8mm reels.
- **Technic Axles (`3737`, `3706`, `3705`) & Pins (`2780`, `3673`):** Default axis is **X**.
  - Along **X** (East–West): `ROT_ID`
  - Along **Y** (Vertical): `ROT_Z90`
  - Along **Z** (North–South): `ROT_Y90`
- **3/4 Technic Pin (`32002`):** Default axis is **X** (`X[-20, +10]`: the `10 LDU` short plate-lock side is `+X`; the `20 LDU` full shaft is `-X`). Use `ROT_Z90` to point the short `10 LDU` side **down (`+Y`)** into thin `8 LDU` Technic plates (`3738`) and the `20 LDU` shaft **up (`-Y`)** into a liftarm with zero vertical play.
- **Worm Gear (`4716`), Bushings (`3713`), Gears (`3648`, `3649`), Pulleys (`4185`) & Wheels/Tires (`6014`, `61254`, `55982`, `58090`):** Default axis is **Z**.
  - Along **Z** (North–South): `ROT_ID`
  - Along **Y** (Vertical / flat on vertical axle): `ROT_X90`
  - Along **X** (Horizontal East–West): `ROT_Y90`
- **Technic Liftarms (`32524`):** Default `ROT_ID` is **ALREADY flat lengthwise along Z (`[-69, +69]`) with vertical (`Y`, `[-10, +10]`) pin holes** (`peghole.dat` at `Y = ±10`). NEVER apply `ROT_Z90` when mounting flat (applying `ROT_Z90` flips the liftarm 90° onto its edge with horizontal holes)! Use `ROT_Y90` for flat along X with vertical holes.
- **Gear Meshing Geometry:** A horizontal worm gear (`4716`, radius ~12 LDU) meshing with a flat horizontal 24T gear (`3648`, radius ~30 LDU) MUST sit **2 studs (40 LDU) offset** from the 24T gear's vertical shaft centerline (never aimed through the center of the vertical shaft!).
- **Technic Brick Hole Offset:** Side pin holes on studded Technic bricks (`3894`, `3701`, `3702`, `3703`) sit **half a stud between the studs** (`col = int + 0.5`). Center any side-pinned Technic frame (`64179`) on a half-integer column so all 5 side holes align dead-center with the flanking Technic bricks!

## 4. Instruction Booklet Standards
- **Maximum 4 pieces per step** (`MAX_PIECES_PER_STEP = 4`, enforced programmatically in `src/generate_ldraw.py`).
- **Always visually inspect rendered LPub3D PDF pages / LeoCAD PNGs** with `read_file` after any edit to confirm exact stud alignment, zero collisions, real Technic pin connections, and crisp framing before presenting to the user.

## 5. Mandatory Automated Pre-Render Checks (Enforced in Code)
Before rendering any `.ldr` file, the Python generator (`src/generate_ldraw.py`) MUST run and pass all seven programmatic assertions:
1. **Stud-parity check (`assert_stud_aligned`):** Every horizontal studded brick/plate/tile has odd-stud dimensions on integer stud centers (`coord % 20 == 10`) and even-stud dimensions on half-integer centers (`coord % 20 == 0`).
2. **3D AABB brick-collision check (`validate_geometry`):** No two solid bricks/plates/tiles—including sideways SNOT plates/tiles (`3024.dat`, `3070b.dat`)—have overlapping `(X, Y, Z)` bounding boxes.
3. **No studless-on-studs check (`validate_studless_frames`):** Studless Technic frames/liftarms (`64179`, `32524`, `32316`) are never placed resting directly on top of studded bricks without horizontal pin/axle connections, and no studded bricks are stacked directly on top of a studless Technic frame.
4. **Max pieces per step (`MAX_PIECES_PER_STEP = 4`) & `64179` limit (`<= 1`):** Every `0 STEP` adds at most 4 pieces, and at most 1× `64179` frame is used.
5. **Vertical & end-to-end support check (`validate_support`):** Every horizontal brick/plate above `y=0` must rest on real supporting studs underneath, and every spanning plate (`3738`, `3020`, `3795`) must be supported at BOTH ends (`west_sup` & `east_sup`, or `north_sup` & `south_sup`).
6. **Horizontal 7-inch reel clearance (`validate_reel_clearance`):** Every brick, roller, and tall axle rising above reel bottom height (`y1 < -104 LDU`) must stay strictly farther than `222.5 LDU` (`89.0 mm`, 7-inch / 400 ft 8mm reel radius) horizontally from BOTH Supply and Take-Up spindle centers.
7. **Slip-clutch belt archway clearance (`validate_belt_clearance`):** No brick box at bottom pulley height (`y ≈ -16 LDU`) may intersect the `30.0 LDU`-radius capsule connecting the Driven bottom pulley to the Take-Up bottom pulley.
