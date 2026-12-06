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
- **Never overlap two Technic pins inside the same 1-stud hole (`DOUBLE-PIN COLLISION`):** A `2L` friction pin (`2780`) spans `2` full studs (`1` stud each side of its center flange). Pushing one `2780` UP and a second `2780` DOWN into the same `1`-stud hole (`48989`, `32523`, etc.) is physically impossible! Whenever joining a **3-layer stack** (`Lower Beam + Middle Block + Upper Beam`), use **one continuous `3L` pin (`6558`)** oriented with its stop collar sitting flush between two beams (in LDraw `6558.dat`: `x = -30..-10` is the `1`-stud tail, collar at `-10`, `x = -10..+30` is the `2`-stud shaft; `ROT_Z_NEG90` points the `1`-stud tail DOWN `+Y` and the `2`-stud shaft UP `-Y`).
- **Never add a floating/unpinned Technic beam or axleless gear in a step:**
  - **Pins-first or same-step pinning:** Never place a lower horizontal beam floating beneath a `48989` cross block or upright in Step N and wait until Step N+1 to push pins up from underneath! Always either (a) push pins in first / assemble beam + pins together **in the same step (`<= 4` pcs/step)** so every newly added beam immediately snaps onto real pins or axles, or (b) press upper beams straight DOWN onto already-protruding vertical pins.
  - **No axleless gears:** Never place gears (`3648`, `3647`), pulleys (`4185`), or rollers (`55982`, `58090`) into thin air before their shaft/axle exists—add them in the same step as (or after) their supporting axle.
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
Before rendering any `.ldr` file, the Python generator (`src/generate_ldraw.py`) MUST run and pass all programmatic assertions:
1. **Stud-parity check (`assert_stud_aligned`):** Every horizontal studded brick/plate/tile has odd-stud dimensions on integer stud centers (`coord % 20 == 10`) and even-stud dimensions on half-integer centers (`coord % 20 == 0`).
2. **3D AABB brick-collision check (`validate_geometry`):** No two solid bricks/plates/tiles—including sideways SNOT plates/tiles (`3024.dat`, `3070b.dat`)—have overlapping `(X, Y, Z)` bounding boxes.
3. **No studless-on-studs & 3D Technic beam collision check (`validate_studless_frames`, `validate_technic_beams`):** Zero flexing Technic plates (`3738`, `32001`, `3709b`), zero 3D beam-vs-brick or beam-vs-beam intersections, and studless Technic frames/liftarms are never placed directly onto studs or bricks.
4. **Technic pin collision & hole-occupancy check (`validate_technic_pins`):** No two `2780`/`6558` pins (or `48989` integral pins) occupy the same 1-stud hole cell along the same axis, every `2780` (`2L`) pin engages 2 aligned Technic holes (`except` `40T` reel spoke drive pins), and every `6558` (`3L`) pin engages 3 aligned Technic holes.
5. **Step build-order attachment check (`validate_step_attachments`):** Every step placing a studless Technic beam/cross-block (`32523`..`32526`, `40490`, `48989`, `64179`) must physically connect it via pins/axles present by the end of that step (zero floating unpinned beams!).
6. **Max pieces per step (`MAX_PIECES_PER_STEP = 4`) & `64179` limit (`<= 1`):** Every `0 STEP` adds at most 4 pieces, and at most 1× `64179` frame is used.
7. **Vertical & end-to-end support check (`validate_support`):** Every horizontal brick/plate above `y=0` must rest on real supporting studs underneath, and every spanning plate (`3738`, `3020`, `3795`) must be supported at BOTH ends (`west_sup` & `east_sup`, or `north_sup` & `south_sup`).
8. **Horizontal 7-inch reel clearance (`validate_reel_clearance`):** Every brick, roller, and tall axle rising above reel bottom height (`y1 < -104 LDU`) must stay strictly farther than `222.5 LDU` (`89.0 mm`, 7-inch / 400 ft 8mm reel radius) horizontally from BOTH Supply and Take-Up spindle centers.
9. **Slip-clutch belt archway clearance (`validate_belt_clearance`):** No brick box at bottom pulley height (`y ≈ -16 LDU`) may intersect the `30.0 LDU`-radius capsule connecting the Driven bottom pulley to the Take-Up bottom pulley.
10. **Axle clearance (`validate_axle_clearance`):** Vertical and horizontal Technic axles pass only through legitimate bearing holes and never intersect solid bricks.
