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

## 3. Verified LDraw Local Axes (Check Before Rotating!)
- **Baseplate (`3811.dat` 32×32):** `Y = 0` is top surface; negative `Y` goes UP (`1 stud = 20 LDU`, `1 plate = 8 LDU`, `1 brick = 24 LDU`).
- **Technic Axles (`3737`, `3706`, `3705`):** Default axis is **X** (horizontal). Use `ROT_Z90` for vertical (`Y`) axles; `ROT_ID` for horizontal (`X`) axles.
- **Gears, Pulleys & Wheels (`3648`, `3649`, `4185`, `6014`, `61254`):** Default axle hole is **Z**. Use `ROT_X90` to lie flat on a vertical (`Y`) axle.
- **Worm Gear (`4716`):** Default axis is **Y**. Use `ROT_Z90` for horizontal (`X`).
- **Technic Liftarms (`32524`):** Default pin holes run along **X**. Use `ROT_Z90` for vertical (`Y`) pin holes.

## 4. Instruction Booklet Standards
- **Maximum 4 pieces per step** (`MAX_PIECES_PER_STEP = 4`, enforced programmatically in `src/generate_ldraw.py`).
- **Always visually inspect rendered LPub3D PDF pages / LeoCAD PNGs** with `read_file` after any edit to confirm exact stud alignment, zero collisions, real Technic pin connections, and crisp framing before presenting to the user.

## 5. Mandatory Automated Pre-Render Checks (Enforced in Code)
Before rendering any `.ldr` file, the Python generator (`src/generate_ldraw.py`) MUST run and pass all four programmatic assertions:
1. **Stud-parity check (`assert_stud_aligned`):** Every studded brick/plate/tile has odd-stud dimensions on integer stud centers (`coord % 20 == 10`) and even-stud dimensions on half-integer centers (`coord % 20 == 0`).
2. **3D AABB brick-collision check (`assert_no_brick_collisions`):** No two solid studded bricks/plates/tiles have overlapping `(X, Y, Z)` bounding boxes (strict interior overlap > 0 LDU).
3. **No studless-on-studs check (`assert_no_studless_on_studs`):** Studless Technic frames/liftarms (`64179`, `32524`, `32316`) are never placed resting directly on top of studded bricks (`y_bottom == brick_top_y`) without horizontal pin/axle connections, and no studded bricks are stacked directly on top of a studless Technic frame.
4. **Max pieces per step (`MAX_PIECES_PER_STEP = 4`):** Every `0 STEP` adds at most 4 pieces.
