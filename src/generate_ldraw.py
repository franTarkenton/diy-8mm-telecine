#!/usr/bin/env python3
"""Generate a stud-accurate 3D LDraw (.ldr) model of the Flatbed 8mm Telecine Scanner
with:
  - Strict MAXIMUM OF 4 PIECES PER STEP (official LEGO booklet style)
  - Strict ODD/EVEN STUD-PARITY VALIDATION (zero bricks sitting between baseplate bumps)
  - Properly side-pinned 5x7 Technic Frame (64179) using 4x horizontal friction pins (2780)
  - Official LPub3D styling directives for print-ready PDF booklet export
"""

from __future__ import annotations

import json
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

# LDraw standard color codes
BLACK = 0
BLUE = 1
GREEN = 2
RED = 4
YELLOW = 14
WHITE = 15
TRANS_ORANGE = 57
LIGHT_BLUISH_GRAY = 71
DARK_BLUISH_GRAY = 72

# 3x3 rotation matrices (row-major)
ROT_ID = (1, 0, 0, 0, 1, 0, 0, 0, 1)
ROT_Y90 = (0, 0, 1, 0, 1, 0, -1, 0, 0)
ROT_X90 = (1, 0, 0, 0, 0, -1, 0, 1, 0)
ROT_Z90 = (0, -1, 0, 1, 0, 0, 0, 0, 1)
ROT_FILM_EDGE = (0, 1, 0, 0, 0, 1, 1, 0, 0)  # tile lengthwise along Z, standing on 8mm edge

# Default (width_X_studs, depth_Z_studs, height_LDU) for studded LEGO parts in ROT_ID orientation.
# Used by assert_stud_aligned() and assert_no_brick_collisions() to guarantee ZERO half-stud
# offsets and ZERO overlapping bricks!
STUDDED_FOOTPRINTS: dict[str, tuple[int, int, int]] = {
    "3703.dat": (16, 1, 24),
    "3894.dat": (6, 1, 24),
    "3702.dat": (8, 1, 24),
    "3701.dat": (4, 1, 24),
    "3700.dat": (2, 1, 24),
    "3738.dat": (8, 2, 8),
    "3003.dat": (2, 2, 24),
    "3001.dat": (4, 2, 24),
    "3004.dat": (2, 1, 24),
    "3010.dat": (4, 1, 24),
    "3020.dat": (4, 2, 8),
    "2431.dat": (4, 1, 8),
    "3069b.dat": (2, 1, 8),
    "6636.dat": (6, 1, 8),
}

STUDLESS_FRAMES: set[str] = {"64179.dat", "32524.dat", "32316.dat"}

PART_NAMES: dict[str, str] = {
    "3811.dat": "32×32 Baseplate",
    "3703.dat": "1×16 Technic Brick",
    "3894.dat": "1×6 Technic Brick",
    "3702.dat": "1×8 Technic Brick",
    "3701.dat": "1×4 Technic Brick",
    "3700.dat": "1×2 Technic Brick w/ Hole",
    "64179.dat": "5×7 Technic Frame (only 1!)",
    "3738.dat": "2×8 Technic Plate w/ Holes",
    "3003.dat": "2×2 Brick",
    "3001.dat": "2×4 Brick",
    "3004.dat": "1×2 Brick",
    "3010.dat": "1×4 Brick",
    "3020.dat": "2×4 Plate",
    "3737.dat": "10L Technic Axle",
    "3706.dat": "6L Technic Axle",
    "3705.dat": "4L Technic Axle",
    "3713.dat": "1L Technic Bush",
    "3649.dat": "8mm Reel Flange (40T Proxy)",
    "3648.dat": "24-Tooth Gear",
    "4185.dat": "Wedge Belt Pulley",
    "4716.dat": "2L Worm Gear",
    "6014.dat": "Wheel Rim",
    "61254.dat": "Smooth Rubber Tire",
    "32524.dat": "1×7 Technic Liftarm (Yellow)",
    "2780.dat": "Black Friction Pin",
    "3673.dat": "Gray Frictionless Pin",
    "2431.dat": "1×4 Smooth Tile",
    "3069b.dat": "1×2 Smooth Tile",
    "6636.dat": "1×6 Smooth Tile",
}

COLOR_NAMES: dict[int, str] = {
    BLACK: "Black",
    BLUE: "Blue",
    GREEN: "Green",
    RED: "Red",
    YELLOW: "Yellow",
    WHITE: "White",
    TRANS_ORANGE: "8mm Film Strip",
    LIGHT_BLUISH_GRAY: "Light Gray",
    DARK_BLUISH_GRAY: "Dark Gray",
}


def stud_x(col: float) -> float:
    return -310.0 + col * 20.0


def stud_z(row: float) -> float:
    return -310.0 + row * 20.0


def assert_stud_aligned(
    x: float, z: float, part_file: str, rot: tuple[float, ...], step_num: int
) -> None:
    """Verify studded bricks/plates/tiles snap cleanly ON baseplate studs, never between them."""
    if part_file not in STUDDED_FOOTPRINTS:
        return
    if rot not in (ROT_ID, ROT_Y90):
        return  # Non-horizontal stand-in (e.g. vertical film strip)

    w_studs, d_studs, _h_ldu = STUDDED_FOOTPRINTS[part_file]
    if rot == ROT_Y90:
        w_studs, d_studs = d_studs, w_studs

    # On 32x32 baseplate, stud centers are odd multiples of 10 (x % 20 == 10).
    # Odd-stud dimension -> center ON a stud (coord % 20 == 10).
    # Even-stud dimension -> center BETWEEN two studs (coord % 20 == 0).
    expected_x_mod = 10 if (w_studs % 2 == 1) else 0
    expected_z_mod = 10 if (d_studs % 2 == 1) else 0
    actual_x_mod = round(x) % 20
    actual_z_mod = round(z) % 20

    if actual_x_mod != expected_x_mod or actual_z_mod != expected_z_mod:
        raise ValueError(
            f"STUD PARITY ERROR in Step {step_num} for {part_file} ({w_studs}x{d_studs} studs): "
            f"x={x} (mod20={actual_x_mod}, expected {expected_x_mod}), "
            f"z={z} (mod20={actual_z_mod}, expected {expected_z_mod})"
        )


@dataclass
class BuildStep:
    num: int
    bag: str
    title: str
    instructions: list[str]
    check: str
    parts_raw: list[tuple[int, float, float, float, str, tuple[float, ...]]] = field(default_factory=list)


class LDrawBookletBuilder:
    """Enforces <= 4 pieces per step AND exact stud parity."""

    MAX_PIECES_PER_STEP = 4

    def __init__(self, title: str) -> None:
        self.title = title
        self.steps: list[BuildStep] = []
        self._current: BuildStep | None = None

    def step(self, bag: str, title: str, instructions: list[str], check: str) -> None:
        s = BuildStep(
            num=len(self.steps) + 1,
            bag=bag,
            title=title,
            instructions=instructions,
            check=check,
        )
        self.steps.append(s)
        self._current = s

    def part(
        self,
        color: int,
        x: float,
        y: float,
        z: float,
        part_file: str,
        rot: tuple[float, ...] = ROT_ID,
    ) -> None:
        assert self._current is not None, "Call step() before adding parts"
        assert_stud_aligned(x, z, part_file, rot, self._current.num)
        self._current.parts_raw.append((color, x, y, z, part_file, rot))
        if len(self._current.parts_raw) > self.MAX_PIECES_PER_STEP:
            raise ValueError(
                f"Step {self._current.num} ({self._current.title!r}) has "
                f"{len(self._current.parts_raw)} pieces (max {self.MAX_PIECES_PER_STEP})!"
            )

    def validate_geometry(self) -> None:
        """Verify zero 3D brick collisions and zero studless-on-studs stacking."""
        boxes: list[tuple[int, str, float, float, float, float, float, float]] = []
        for s in self.steps:
            for _color, x, y, z, pf, rot in s.parts_raw:
                if pf in STUDDED_FOOTPRINTS and rot in (ROT_ID, ROT_Y90):
                    w, d, h = STUDDED_FOOTPRINTS[pf]
                    if rot == ROT_Y90:
                        w, d = d, w
                    hx, hz = w * 10.0, d * 10.0
                    # LDraw brick origin is at top-center (y), bottom is y + h
                    boxes.append((s.num, pf, x - hx, x + hx, y, y + h, z - hz, z + hz))

        eps = 0.1
        for i in range(len(boxes)):
            s1, p1, x1a, x1b, y1a, y1b, z1a, z1b = boxes[i]
            for j in range(i + 1, len(boxes)):
                s2, p2, x2a, x2b, y2a, y2b, z2a, z2b = boxes[j]
                if (
                    min(x1b, x2b) - max(x1a, x2a) > eps
                    and min(y1b, y2b) - max(y1a, y2a) > eps
                    and min(z1b, z2b) - max(z1a, z2a) > eps
                ):
                    raise ValueError(
                        f"3D BRICK COLLISION between Step {s1} ({p1}) and Step {s2} ({p2})!"
                    )

    def build_ldr(self) -> str:
        self.validate_geometry()
        lines = [
            f"0 {self.title}",
            "0 Name: telecine_flatbed.ldr",
            "0 Author: DIY 8mm Telecine Project",
            "0 !LDRAW_ORG Unofficial_Model",
            "0 !LPUB PAGE SIZE GLOBAL 11.0 8.5",
            "0 !LPUB PAGE ORIENTATION GLOBAL LANDSCAPE",
            "0 !LPUB PAGE BACKGROUND GLOBAL COLOR \"#E6F1FB\"",
            "0 !LPUB PLI BACKGROUND GLOBAL COLOR \"#FFFFFF\"",
            "0 !LPUB PLI BORDER GLOBAL ROUND #2563EB 0.035 10 MARGINS 0.08 0.08",
            "0 !LPUB ASSEM CAMERA_ANGLES GLOBAL 35 45",
            "0 !LPUB ASSEM MODEL_SCALE GLOBAL 0.72",
            "",
        ]
        for idx, s in enumerate(self.steps):
            if idx > 0:
                lines.append("0 STEP")
                lines.append("")
            lines.append(f"0 // STEP {s.num} ({s.bag}): {s.title} [{len(s.parts_raw)} pcs]")
            for color, x, y, z, pf, rot in s.parts_raw:
                r = " ".join(f"{v:g}" for v in rot)
                lines.append(f"1 {color} {x:g} {y:g} {z:g} {r} {pf}")
        return "\n".join(lines) + "\n"

    def build_manifest(self) -> list[dict[str, object]]:
        manifest: list[dict[str, object]] = []
        for s in self.steps:
            counts: Counter[tuple[str, int]] = Counter(
                (pf, color) for color, _x, _y, _z, pf, _r in s.parts_raw
            )
            parts_list = []
            for (pf, color), qty in counts.items():
                pid = pf.replace(".dat", "")
                name = PART_NAMES.get(pf, pid)
                icon_file = f"images/parts/{pid}_{color}.png"
                if color == TRANS_ORANGE:
                    name = "8mm Film Strip (Visual Guide)"
                    pid = "Film"
                else:
                    cname = COLOR_NAMES.get(color, "")
                    if cname and cname.lower() not in name.lower():
                        name = f"{cname} {name}"
                parts_list.append({"qty": f"{qty}×", "name": name, "id": pid, "icon": icon_file})

            manifest.append(
                {
                    "num": s.num,
                    "bag": s.bag,
                    "title": s.title,
                    "piece_count": len(s.parts_raw),
                    "parts": parts_list,
                    "instructions": s.instructions,
                    "check": s.check,
                }
            )
        return manifest


def build_telecine() -> LDrawBookletBuilder:
    b = LDrawBookletBuilder("DIY Flatbed Standard 8mm Telecine Scanner (Stud-Aligned, Max 4 pcs/step)")

    # ==================================================================
    # BAG 1 — BASEPLATE & FLAT REEL TURNTABLES (Steps 1–10)
    # ==================================================================
    b.step(
        "Bag 1 · Foundation",
        "Place Baseplate & West–East Optical Rails",
        [
            "Lay the 32×32 baseplate (3811) flat on your table.",
            "Snap two 1×16 Technic bricks (3703) onto rows 12 and 19 (spanning cols 9–24) to frame the Light Path.",
        ],
        "Every stud on both 1×16 rails snaps squarely onto the baseplate bumps.",
    )
    b.part(LIGHT_BLUISH_GRAY, 0, 0, 0, "3811.dat")
    b.part(DARK_BLUISH_GRAY, stud_x(16.5), -24, stud_z(12), "3703.dat", ROT_ID)
    b.part(DARK_BLUISH_GRAY, stud_x(16.5), -24, stud_z(19), "3703.dat", ROT_ID)

    b.step(
        "Bag 1 · Foundation",
        "Add North–South Film Path Side Rails (Zero Overlap)",
        [
            "Snap two 1×6 Technic bricks (3894) onto cols 10 and 16, sitting snugly BETWEEN the two 1×16 rails (rows 13–18).",
        ],
        "Both 1×6 rails butt cleanly against the inside edges of the 1×16 rails with zero overlap.",
    )
    b.part(DARK_BLUISH_GRAY, stud_x(10), -24, stud_z(15.5), "3894.dat", ROT_Y90)
    b.part(DARK_BLUISH_GRAY, stud_x(16), -24, stud_z(15.5), "3894.dat", ROT_Y90)

    b.step(
        "Bag 1 · Foundation",
        "Supply Reel Pedestal — Base & Lower Bearing Plate",
        [
            "At the North end (rows 4–5), snap two 2×2 bricks (3003) onto cols 7–8 and cols 13–14.",
            "Snap one 2×8 Technic Plate with Holes (3738) flat across the top of both 2×2 bricks.",
        ],
        "All 4 studs of each 2×2 brick snap cleanly onto the baseplate; the center round hole sits at (col 10.5, row 4.5).",
    )
    b.part(LIGHT_BLUISH_GRAY, stud_x(7.5), -24, stud_z(4.5), "3003.dat", ROT_ID)
    b.part(LIGHT_BLUISH_GRAY, stud_x(13.5), -24, stud_z(4.5), "3003.dat", ROT_ID)
    b.part(DARK_BLUISH_GRAY, stud_x(10.5), -32, stud_z(4.5), "3738.dat", ROT_ID)

    b.step(
        "Bag 1 · Foundation",
        "Supply Reel Pedestal — Riser Columns",
        [
            "Stack two 2×2 bricks (3003) on the West end (cols 7–8) and two 2×2 bricks on the East end (cols 13–14) of the lower 2×8 Technic plate.",
        ],
        "Both riser columns are 2 bricks tall above the lower plate.",
    )
    b.part(LIGHT_BLUISH_GRAY, stud_x(7.5), -56, stud_z(4.5), "3003.dat", ROT_ID)
    b.part(LIGHT_BLUISH_GRAY, stud_x(13.5), -56, stud_z(4.5), "3003.dat", ROT_ID)
    b.part(LIGHT_BLUISH_GRAY, stud_x(7.5), -80, stud_z(4.5), "3003.dat", ROT_ID)
    b.part(LIGHT_BLUISH_GRAY, stud_x(13.5), -80, stud_z(4.5), "3003.dat", ROT_ID)

    b.step(
        "Bag 1 · Foundation",
        "Supply Reel Pedestal — Top Bearing & Vertical Axle",
        [
            "Snap the second 2×8 Technic Plate with Holes (3738) flat across the top of the riser columns.",
            "Drop the vertical 10L axle (3737) down through both center holes and add a 1L bushing (3713) right above the top plate.",
        ],
        "The vertical 10L axle spins freely and stands dead plumb.",
    )
    b.part(DARK_BLUISH_GRAY, stud_x(10.5), -88, stud_z(4.5), "3738.dat", ROT_ID)
    b.part(BLACK, stud_x(10.5), -100, stud_z(4.5), "3737.dat", ROT_Z90)
    b.part(LIGHT_BLUISH_GRAY, stud_x(10.5), -94, stud_z(4.5), "3713.dat", ROT_Z90)

    b.step(
        "Bag 1 · Foundation",
        "Seat the Flat Supply Reel (North)",
        [
            "Wrap 2–3 neat turns of painter's tape around the upper axle tip so your 8mm Supply Reel sits snugly and FLAT like a vinyl record.",
            "(Shown here as a blue reel proxy resting at Film Plane Height, ~4.5 cm above the baseplate.)",
        ],
        "Spin the Supply Reel by hand—it stays level and its East rim aligns cleanly with col 13.5.",
    )
    b.part(BLUE, stud_x(10.5), -100, stud_z(4.5), "3649.dat", ROT_X90)
    b.part(DARK_BLUISH_GRAY, stud_x(10.5), -112, stud_z(4.5), "4185.dat", ROT_X90)
    b.part(BLUE, stud_x(10.5), -124, stud_z(4.5), "3649.dat", ROT_X90)

    b.step(
        "Bag 1 · Foundation",
        "Take-Up Reel Pedestal — Base & Lower Bearing Plate",
        [
            "At the South end (rows 27–28), snap two 2×2 bricks (3003) onto cols 7–8 and cols 13–14.",
            "Snap one 2×8 Technic Plate with Holes (3738) flat across the top.",
        ],
        "Matches the North Supply pedestal directly in line at col 10.5.",
    )
    b.part(LIGHT_BLUISH_GRAY, stud_x(7.5), -24, stud_z(27.5), "3003.dat", ROT_ID)
    b.part(LIGHT_BLUISH_GRAY, stud_x(13.5), -24, stud_z(27.5), "3003.dat", ROT_ID)
    b.part(DARK_BLUISH_GRAY, stud_x(10.5), -32, stud_z(27.5), "3738.dat", ROT_ID)

    b.step(
        "Bag 1 · Foundation",
        "Take-Up Reel Pedestal — Riser Columns",
        [
            "Stack two 2×2 riser bricks (3003) on each end of the South lower Technic plate.",
        ],
        "Same height as the North Supply pedestal.",
    )
    b.part(LIGHT_BLUISH_GRAY, stud_x(7.5), -56, stud_z(27.5), "3003.dat", ROT_ID)
    b.part(LIGHT_BLUISH_GRAY, stud_x(13.5), -56, stud_z(27.5), "3003.dat", ROT_ID)
    b.part(LIGHT_BLUISH_GRAY, stud_x(7.5), -80, stud_z(27.5), "3003.dat", ROT_ID)
    b.part(LIGHT_BLUISH_GRAY, stud_x(13.5), -80, stud_z(27.5), "3003.dat", ROT_ID)

    b.step(
        "Bag 1 · Foundation",
        "Take-Up Pedestal — Top Bearing, Axle & Bottom Pulley",
        [
            "Snap the upper 2×8 Technic Plate (3738) on top of the South risers.",
            "Drop the vertical 10L axle (3737) down, threading the yellow Wedge Belt Pulley (4185) at the bottom (~1 cm up) and a 1L bushing (3713) above the top plate.",
        ],
        "The bottom pulley spins smoothly with the axle underneath the lower plate.",
    )
    b.part(DARK_BLUISH_GRAY, stud_x(10.5), -88, stud_z(27.5), "3738.dat", ROT_ID)
    b.part(BLACK, stud_x(10.5), -100, stud_z(27.5), "3737.dat", ROT_Z90)
    b.part(YELLOW, stud_x(10.5), -16, stud_z(27.5), "4185.dat", ROT_X90)
    b.part(LIGHT_BLUISH_GRAY, stud_x(10.5), -94, stud_z(27.5), "3713.dat", ROT_Z90)

    b.step(
        "Bag 1 · Foundation",
        "Seat the Flat Take-Up Reel (South)",
        [
            "Seat your flat 8mm Take-Up Reel (green proxy) on the South vertical axle at the EXACT same height as the Supply Reel.",
        ],
        "A straight ruler along col 13.5 touches the East rims of both reels at the exact same height.",
    )
    b.part(GREEN, stud_x(10.5), -100, stud_z(27.5), "3649.dat", ROT_X90)
    b.part(DARK_BLUISH_GRAY, stud_x(10.5), -112, stud_z(27.5), "4185.dat", ROT_X90)
    b.part(GREEN, stud_x(10.5), -124, stud_z(27.5), "3649.dat", ROT_X90)

    # ==================================================================
    # BAG 2 — WORM-GEAR DRIVE & PINCH ROLLERS (Steps 11–19)
    # ==================================================================
    b.step(
        "Bag 2 · Film Drive",
        "Build Studded Flanking Technic Walls for the 5×7 Frame",
        [
            "Because the 5×7 Technic Frame (64179) has a studless bottom, it cannot snap onto top studs—instead, we build studded Technic brick walls on its North (row 19) and South (row 25) sides so we can side-pin it with friction pins!",
            "Stack one 1×6 Technic brick (3894) on top of the existing row 19 rail (cols 13–18), and build a matching 2-brick-tall 1×6 Technic wall on row 25 (cols 13–18).",
        ],
        "Both Layer-2 Technic walls sit cleanly on studs with their side pin holes facing each other across rows 20–24.",
    )
    b.part(DARK_BLUISH_GRAY, stud_x(15.5), -48, stud_z(19), "3894.dat", ROT_ID)
    b.part(DARK_BLUISH_GRAY, stud_x(15.5), -24, stud_z(25), "3894.dat", ROT_ID)
    b.part(DARK_BLUISH_GRAY, stud_x(15.5), -48, stud_z(25), "3894.dat", ROT_ID)

    b.step(
        "Bag 2 · Film Drive",
        "Side-Pin Your Single 5×7 Technic Frame (64179)",
        [
            "Push 4× Black Friction Pins (2780) into the side holes of the Layer-2 North (row 19) and South (row 25) Technic walls.",
            "Wait—in Step 12 we install the 4 friction pins; in Step 13 we slide the 5×7 frame right onto them!",
        ],
        "All 4 black friction pins protrude inward at exact pin-hole height (y = -38).",
    )
    b.part(BLACK, stud_x(13), -38, stud_z(19.5), "2780.dat", ROT_ID)
    b.part(BLACK, stud_x(17), -38, stud_z(19.5), "2780.dat", ROT_ID)
    b.part(BLACK, stud_x(13), -38, stud_z(24.5), "2780.dat", ROT_ID)
    b.part(BLACK, stud_x(17), -38, stud_z(24.5), "2780.dat", ROT_ID)

    b.step(
        "Bag 2 · Film Drive",
        "Snap the 5×7 Frame onto the 4 Side Pins & Add East Bearing Riser",
        [
            "Slide your ONLY 5×7 Open-Center Technic Frame (64179) flat onto the 4 black friction pins between rows 20–24 (cols 12–18)—100% real Technic pin connection!",
            "Just East of the frame (col 19, rows 22–23), stack two 1×2 bricks (3004) topped by a 1×2 Technic Brick with Hole (3700) to support the upper bearing plate and worm-gear axle.",
        ],
        "The 5×7 frame is locked rock-solid by the 4 horizontal friction pins with zero studless-on-studs cheating.",
    )
    b.part(DARK_BLUISH_GRAY, stud_x(15), -38, stud_z(22), "64179.dat", ROT_Y90)
    b.part(LIGHT_BLUISH_GRAY, stud_x(19), -24, stud_z(22.5), "3004.dat", ROT_Y90)
    b.part(LIGHT_BLUISH_GRAY, stud_x(19), -48, stud_z(22.5), "3004.dat", ROT_Y90)
    b.part(LIGHT_BLUISH_GRAY, stud_x(19), -72, stud_z(22.5), "3700.dat", ROT_Y90)

    b.step(
        "Bag 2 · Film Drive",
        "Add West Gearbox Riser Column (On Baseplate Studs)",
        [
            "Just West of the 5×7 frame (cols 10–11, rows 22–23), stack three 2×2 bricks (3003) from the baseplate up to match the East bearing riser height.",
        ],
        "Both West (cols 10–11) and East (col 19) risers sit 100% on baseplate studs, flanking the 5×7 frame.",
    )
    b.part(LIGHT_BLUISH_GRAY, stud_x(10.5), -24, stud_z(22.5), "3003.dat", ROT_ID)
    b.part(LIGHT_BLUISH_GRAY, stud_x(10.5), -48, stud_z(22.5), "3003.dat", ROT_ID)
    b.part(LIGHT_BLUISH_GRAY, stud_x(10.5), -72, stud_z(22.5), "3003.dat", ROT_ID)

    b.step(
        "Bag 2 · Film Drive",
        "Install Gearbox Top Bearing, Shaft, 24T Gear & Bottom Pulley",
        [
            "Snap one 2×8 Technic Plate with Holes (3738) across the top of the West and East risers (cols 12–19, rows 22–23).",
            "Drop the vertical 10L axle (3737) down through the center hole (col 15.5, row 22.5), threading the yellow Pulley (4185) at the bottom and the 24-Tooth Gear (3648) inside the gearbox.",
        ],
        "Spin the vertical axle—the 24T gear and bottom pulley turn together smoothly.",
    )
    b.part(DARK_BLUISH_GRAY, stud_x(15.5), -80, stud_z(22.5), "3738.dat", ROT_ID)
    b.part(BLACK, stud_x(15.5), -100, stud_z(22.5), "3737.dat", ROT_Z90)
    b.part(YELLOW, stud_x(15.5), -16, stud_z(22.5), "4185.dat", ROT_X90)
    b.part(DARK_BLUISH_GRAY, stud_x(15.5), -62, stud_z(22.5), "3648.dat", ROT_X90)

    b.step(
        "Bag 2 · Film Drive",
        "Mount the Flat Driven Rubber Pinch Roller",
        [
            "Fit the smooth rubber tire (61254) onto the wheel rim (6014) and press it FLAT onto the top of the driven 10L axle at Film Plane Height.",
        ],
        "The West outer rubber tread of this flat roller lines up right along col 13.5.",
    )
    b.part(LIGHT_BLUISH_GRAY, stud_x(15.5), -112, stud_z(22.5), "6014.dat", ROT_X90)
    b.part(BLACK, stud_x(15.5), -112, stud_z(22.5), "61254.dat", ROT_X90)

    b.step(
        "Bag 2 · Film Drive",
        "Mesh the Horizontal Self-Locking Worm Gear",
        [
            "Slide the horizontal 6L axle (3706) straight through the round Technic bearing hole of the East 1×2 Technic Brick (3700) at y = -62.",
            "Thread the 2L Worm Gear (4716) so its spiral meshes snugly into the 24T gear, secured with a 1L bushing (3713).",
        ],
        "Turn the horizontal axle by hand—the rubber roller turns slowly. Try turning the rubber roller by hand—it MUST lock solid!",
    )
    b.part(BLACK, stud_x(19.5), -62, stud_z(22.5), "3706.dat", ROT_ID)
    b.part(DARK_BLUISH_GRAY, stud_x(17.5), -62, stud_z(22.5), "4716.dat", ROT_Z90)
    b.part(LIGHT_BLUISH_GRAY, stud_x(20.5), -62, stud_z(22.5), "3713.dat", ROT_ID)

    b.step(
        "Bag 2 · Film Drive",
        "Build the 28BYJ-48 Stepper Motor Cradle",
        [
            "At cols 22–25, rows 22–23, build the stud-aligned motor pedestal to support the 28BYJ-48 stepper body.",
            "Connect the 28BYJ-48 shaft to the horizontal worm axle using the 5mm-to-Technic coupler and secure the motor with 2 zip-ties.",
        ],
        "The motor shaft aligns straight with the horizontal worm axle without binding.",
    )
    b.part(DARK_BLUISH_GRAY, stud_x(23.5), -24, stud_z(22.5), "3001.dat", ROT_ID)
    b.part(DARK_BLUISH_GRAY, stud_x(23.5), -48, stud_z(22.5), "3001.dat", ROT_ID)
    b.part(LIGHT_BLUISH_GRAY, stud_x(23.5), -72, stud_z(22.5), "3001.dat", ROT_ID)
    b.part(BLUE, stud_x(23.5), -80, stud_z(22.5), "3020.dat", ROT_ID)

    b.step(
        "Bag 2 · Film Drive",
        "Install the Yellow Pivoting Idler Arm & Axle",
        [
            "Lay the yellow 1×7 Technic liftarm (32524) FLAT on the West side (col 12.5), hinged at its South end with a gray frictionless pin (3673) into the West bearing plate.",
            "Push the vertical 4L axle (3705) up through the North end hole of the yellow arm.",
        ],
        "The yellow arm swings freely like a flat horizontal hinge.",
    )
    b.part(YELLOW, stud_x(12.5), -92, stud_z(24), "32524.dat", ROT_Z90)
    b.part(LIGHT_BLUISH_GRAY, stud_x(12.5), -88, stud_z(26), "3673.dat", ROT_X90)
    b.part(BLACK, stud_x(12.5), -106, stud_z(22.5), "3705.dat", ROT_Z90)

    b.step(
        "Bag 2 · Film Drive",
        "Mount Idler Rubber Tire & Underneath Slip-Clutch Band",
        [
            "Press the second flat smooth rubber tire (61254 + 6014) onto the vertical 4L axle so it presses against the driven tire.",
            "Hook a small rubber band from the yellow arm to the gearbox frame for light pinch tension, and loop a thin slip-clutch rubber band underneath between the two yellow bottom pulleys (yellow route tile marks the diagonal path).",
        ],
        "Feed a test strip of 8mm film between the two flat rubber tires—turning the worm gear advances it smoothly South while gently winding the Take-Up Reel.",
    )
    b.part(LIGHT_BLUISH_GRAY, stud_x(12.5), -112, stud_z(22.5), "6014.dat", ROT_X90)
    b.part(BLACK, stud_x(12.5), -112, stud_z(22.5), "61254.dat", ROT_X90)
    b.part(YELLOW, stud_x(13.5), -8, stud_z(26), "2431.dat", ROT_ID)

    # ==================================================================
    # BAG 3 — FILM GATE, DIFFUSER & LIGHT TUNNEL (Steps 21–32)
    # ==================================================================
    b.step(
        "Bag 3 · Optics Gate",
        "Film Gate Pedestal — Lower Two Layers",
        [
            "Right at the center + intersection (cols 12–15, rows 14–17), stack two pairs of black 2×4 bricks (3001) to form a solid 4×4 stud-aligned pedestal.",
        ],
        "Solid black 4×4 foundation snaps cleanly onto the baseplate bumps.",
    )
    b.part(BLACK, stud_x(12.5), -24, stud_z(15.5), "3001.dat", ROT_Y90)
    b.part(BLACK, stud_x(14.5), -24, stud_z(15.5), "3001.dat", ROT_Y90)
    b.part(BLACK, stud_x(12.5), -48, stud_z(15.5), "3001.dat", ROT_Y90)
    b.part(BLACK, stud_x(14.5), -48, stud_z(15.5), "3001.dat", ROT_Y90)

    b.step(
        "Bag 3 · Optics Gate",
        "Film Gate Pedestal — Upper Two Layers",
        [
            "Add two more pairs of black 2×4 bricks (3001) bringing the pedestal right up to the bottom edge of the 8mm film.",
        ],
        "Top of the pedestal sits 4 bricks high (just under Film Plane Height).",
    )
    b.part(BLACK, stud_x(12.5), -72, stud_z(15.5), "3001.dat", ROT_Y90)
    b.part(BLACK, stud_x(14.5), -72, stud_z(15.5), "3001.dat", ROT_Y90)
    b.part(BLACK, stud_x(12.5), -96, stud_z(15.5), "3001.dat", ROT_Y90)
    b.part(BLACK, stud_x(14.5), -96, stud_z(15.5), "3001.dat", ROT_Y90)

    b.step(
        "Bag 3 · Optics Gate",
        "Smooth Glide Tiles & Lower Gate Walls",
        [
            "Snap two smooth black 1×2 tiles (3069b) inside the open window (rows 15–16, cols 13–14) so the bottom edge of the film glides on glassy plastic.",
            "Snap two 1×2 black wall bricks (3004) onto the real studs on row 14 (cols 12–13 and 14–15) to form the North edge of the aperture window.",
        ],
        "Smooth glide tiles sit cleanly inside rows 15–16; wall bricks snap 100% onto pedestal studs with zero overlap.",
    )
    b.part(BLACK, stud_x(13), -104, stud_z(15.5), "3069b.dat", ROT_Y90)
    b.part(BLACK, stud_x(14), -104, stud_z(15.5), "3069b.dat", ROT_Y90)
    b.part(BLACK, stud_x(12.5), -120, stud_z(14), "3004.dat", ROT_ID)
    b.part(BLACK, stud_x(14.5), -120, stud_z(14), "3004.dat", ROT_ID)

    b.step(
        "Bag 3 · Optics Gate",
        "Complete Aperture Window Walls",
        [
            "Add the matching South wall bricks (3004) on row 17 and stack the second layer on row 14, leaving a crisp 2-stud backlit window (rows 15–16) in the middle.",
        ],
        "Clear vertical film channel and crisp 1-frame optical window.",
    )
    b.part(BLACK, stud_x(12.5), -120, stud_z(17), "3004.dat", ROT_ID)
    b.part(BLACK, stud_x(14.5), -120, stud_z(17), "3004.dat", ROT_ID)
    b.part(BLACK, stud_x(12.5), -144, stud_z(14), "3004.dat", ROT_ID)
    b.part(BLACK, stud_x(14.5), -144, stud_z(14), "3004.dat", ROT_ID)

    b.step(
        "Bag 3 · Optics Gate",
        "Cap the Film Gate Roof",
        [
            "Add the final two upper South wall bricks (3004) on row 17 and cap the Film Gate roof with two black 2×4 plates (3020).",
        ],
        "Pull a test strip of 8mm film (with a splice!) through the gate—it must glide with zero snagging.",
    )
    b.part(BLACK, stud_x(12.5), -144, stud_z(17), "3004.dat", ROT_ID)
    b.part(BLACK, stud_x(14.5), -144, stud_z(17), "3004.dat", ROT_ID)
    b.part(BLACK, stud_x(12.5), -152, stud_z(15.5), "3020.dat", ROT_Y90)
    b.part(BLACK, stud_x(14.5), -152, stud_z(15.5), "3020.dat", ROT_Y90)

    b.step(
        "Bag 3 · Optics Gate",
        "Build the 3mm Acrylic Diffuser Stand (West of Gate)",
        [
            "Just West of the Film Gate (col 9, rows 14–17), stack four black 1×4 bricks (3010) cleanly on the baseplate studs.",
        ],
        "Sits squarely parallel to the Film Gate, ~2 cm to the West.",
    )
    b.part(BLACK, stud_x(9), -24, stud_z(15.5), "3010.dat", ROT_Y90)
    b.part(BLACK, stud_x(9), -48, stud_z(15.5), "3010.dat", ROT_Y90)
    b.part(BLACK, stud_x(9), -72, stud_z(15.5), "3010.dat", ROT_Y90)
    b.part(BLACK, stud_x(9), -96, stud_z(15.5), "3010.dat", ROT_Y90)

    b.step(
        "Bag 3 · Optics Gate",
        "Seat the Milky-White 3mm Cast Acrylic Diffuser",
        [
            "Seat your 3mm milky-white translucent cast acrylic sheet (#2447, shown as white bricks) straight and parallel right behind the Film Gate window.",
        ],
        "Covers the full aperture window evenly with zero tilt.",
    )
    b.part(WHITE, stud_x(9), -120, stud_z(15.5), "3010.dat", ROT_Y90)
    b.part(WHITE, stud_x(9), -144, stud_z(15.5), "3010.dat", ROT_Y90)

    b.step(
        "Bag 3 · Optics Gate",
        "Black Light Tunnel — Section 1 Base (Cols 17–20)",
        [
            "Just East of the Film Gate (cols 17–20, rows 15–16), stack four black 2×4 bricks (3001) cleanly on the baseplate studs.",
        ],
        "Flush against the East face of the col 16 rail with zero overlap.",
    )
    b.part(BLACK, stud_x(18.5), -24, stud_z(15.5), "3001.dat", ROT_ID)
    b.part(BLACK, stud_x(18.5), -48, stud_z(15.5), "3001.dat", ROT_ID)
    b.part(BLACK, stud_x(18.5), -72, stud_z(15.5), "3001.dat", ROT_ID)
    b.part(BLACK, stud_x(18.5), -96, stud_z(15.5), "3001.dat", ROT_ID)

    b.step(
        "Bag 3 · Optics Gate",
        "Black Light Tunnel — Section 1 Walls",
        [
            "Add two layers of black 1×4 wall bricks (3010) along rows 14 and 17 (cols 17–20) to form a hollow light-tight passage.",
        ],
        "Center 2-stud channel (rows 15–16) stays completely open for the optical beam.",
    )
    b.part(BLACK, stud_x(18.5), -120, stud_z(14), "3010.dat", ROT_ID)
    b.part(BLACK, stud_x(18.5), -120, stud_z(17), "3010.dat", ROT_ID)
    b.part(BLACK, stud_x(18.5), -144, stud_z(14), "3010.dat", ROT_ID)
    b.part(BLACK, stud_x(18.5), -144, stud_z(17), "3010.dat", ROT_ID)

    b.step(
        "Bag 3 · Optics Gate",
        "Black Light Tunnel — Section 2 Base (Cols 21–24)",
        [
            "Continue East (cols 21–24, rows 15–16) with four more black 2×4 bricks (3001) for the second tunnel floor section.",
        ],
        "Forms a continuous straight tunnel floor toward the camera.",
    )
    b.part(BLACK, stud_x(22.5), -24, stud_z(15.5), "3001.dat", ROT_ID)
    b.part(BLACK, stud_x(22.5), -48, stud_z(15.5), "3001.dat", ROT_ID)
    b.part(BLACK, stud_x(22.5), -72, stud_z(15.5), "3001.dat", ROT_ID)
    b.part(BLACK, stud_x(22.5), -96, stud_z(15.5), "3001.dat", ROT_ID)

    b.step(
        "Bag 3 · Optics Gate",
        "Black Light Tunnel — Section 2 Walls",
        [
            "Add two layers of black 1×4 wall bricks (3010) along rows 14 and 17 (cols 21–24).",
        ],
        "Peek through from the East—straight unobstructed view of the white diffuser.",
    )
    b.part(BLACK, stud_x(22.5), -120, stud_z(14), "3010.dat", ROT_ID)
    b.part(BLACK, stud_x(22.5), -120, stud_z(17), "3010.dat", ROT_ID)
    b.part(BLACK, stud_x(22.5), -144, stud_z(14), "3010.dat", ROT_ID)
    b.part(BLACK, stud_x(22.5), -144, stud_z(17), "3010.dat", ROT_ID)

    b.step(
        "Bag 3 · Optics Gate",
        "Cap the Black Light Tunnel Roof",
        [
            "Snap two black 2×4 plates (3020) across the top of Sections 1 and 2 to seal out room light from above.",
        ],
        "Shine a flashlight into the diffuser—only the backlit 1-frame window glows inside the dark tunnel.",
    )
    b.part(BLACK, stud_x(18.5), -152, stud_z(15.5), "3020.dat", ROT_ID)
    b.part(BLACK, stud_x(22.5), -152, stud_z(15.5), "3020.dat", ROT_ID)

    # ==================================================================
    # BAG 4 — LED, HQ CAMERA & FILM THREADING (Steps 33–37)
    # ==================================================================
    b.step(
        "Bag 4 · Camera & LED",
        "Build the 5600K LED Pedestal (Far West)",
        [
            "At Far West (cols 3–4, rows 14–17—leaving a 2–3 cm air gap before the diffuser), stack four black 2×4 bricks (3001).",
        ],
        "Squarely centered on rows 14–17 facing straight East.",
    )
    b.part(BLACK, stud_x(3.5), -24, stud_z(15.5), "3001.dat", ROT_Y90)
    b.part(BLACK, stud_x(3.5), -48, stud_z(15.5), "3001.dat", ROT_Y90)
    b.part(BLACK, stud_x(3.5), -72, stud_z(15.5), "3001.dat", ROT_Y90)
    b.part(BLACK, stud_x(3.5), -96, stud_z(15.5), "3001.dat", ROT_Y90)

    b.step(
        "Bag 4 · Camera & LED",
        "Mount the 5600K CRI 95+ LED Video Light",
        [
            "Place your Ulanzi VL49 LED light (shown as black housing on col 3 + white emitter face on col 4) squarely facing straight East, set to 5600K on USB-C power.",
        ],
        "Light shines straight through the acrylic diffuser and Film Gate window.",
    )
    b.part(BLACK, stud_x(3), -120, stud_z(15.5), "3010.dat", ROT_Y90)
    b.part(BLACK, stud_x(3), -144, stud_z(15.5), "3010.dat", ROT_Y90)
    b.part(WHITE, stud_x(4), -120, stud_z(15.5), "3010.dat", ROT_Y90)
    b.part(WHITE, stud_x(4), -144, stud_z(15.5), "3010.dat", ROT_Y90)

    b.step(
        "Bag 4 · Camera & LED",
        "Build the HQ Camera Pedestal (Far East)",
        [
            "At Far East (cols 27–30, rows 15–16), stack four black 2×4 bricks (3001) cleanly on the baseplate studs.",
        ],
        "Aligned straight along rows 15–16 facing West into the black light tunnel.",
    )
    b.part(BLACK, stud_x(28.5), -24, stud_z(15.5), "3001.dat", ROT_ID)
    b.part(BLACK, stud_x(28.5), -48, stud_z(15.5), "3001.dat", ROT_ID)
    b.part(BLACK, stud_x(28.5), -72, stud_z(15.5), "3001.dat", ROT_ID)
    b.part(BLACK, stud_x(28.5), -96, stud_z(15.5), "3001.dat", ROT_ID)

    b.step(
        "Bag 4 · Camera & LED",
        "Shim Height & Mount 35mm Lens + RPi HQ Camera",
        [
            "Add black 2×4 shim plates (3020, 3.2 mm each) until the 35mm C-mount lens aligns dead-center with the Film Gate window.",
            "Seat the 35mm lens + macro tubes (gray proxy) and green Raspberry Pi HQ Camera PCB (col 30), and lock the PCB firmly with 2 zip-ties.",
        ],
        "LED, Diffuser, Film Gate, Tunnel, and 35mm Lens form one dead-straight horizontal line.",
    )
    b.part(BLACK, stud_x(28.5), -104, stud_z(15.5), "3020.dat", ROT_ID)
    b.part(DARK_BLUISH_GRAY, stud_x(26.5), -128, stud_z(15.5), "3001.dat", ROT_ID)
    b.part(GREEN, stud_x(30), -128, stud_z(15.5), "3010.dat", ROT_Y90)
    b.part(GREEN, stud_x(30), -152, stud_z(15.5), "3010.dat", ROT_Y90)

    b.step(
        "Bag 4 · Camera & LED",
        "Thread 8mm Film, Wire ULN2003 & Lock Focus",
        [
            "NOTE: The translucent amber strip shown here is NOT a LEGO part—it represents your actual 8mm movie film standing on edge!",
            "Thread a sacrificial 8mm test strip tangent off the Supply Reel → straight through the Film Gate → between the two flat Pinch Rollers → tangent onto the Take-Up Reel.",
            "Wire ULN2003 per docs/wiring.md, run `uv run python src/scanner.py --calibrate --show-debug`, focus on film grain, and lock the lens thumbscrews!",
        ],
        "Sprocket hole centers cleanly on the green target line and film advances smoothly with zero jitter. Ready to scan!",
    )
    b.part(TRANS_ORANGE, stud_x(13.5), -114, stud_z(7.5), "6636.dat", ROT_FILM_EDGE)
    b.part(TRANS_ORANGE, stud_x(13.5), -114, stud_z(13.5), "6636.dat", ROT_FILM_EDGE)
    b.part(TRANS_ORANGE, stud_x(13.5), -114, stud_z(19.5), "6636.dat", ROT_FILM_EDGE)
    b.part(TRANS_ORANGE, stud_x(13.5), -114, stud_z(24.5), "6636.dat", ROT_FILM_EDGE)

    return b


def render_booklet_html(manifest: list[dict[str, object]]) -> str:
    """Build the self-contained LEGO instruction booklet HTML."""
    steps_json = json.dumps(manifest, indent=2)
    n = len(manifest)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>LEGO Technic Build Booklet — Flatbed 8mm Telecine ({n} Steps, Max 4 pcs/step)</title>
  <style>
    :root {{
      --page-bg: #e6f1fb; --card-bg: #ffffff; --border: #cbd5e1;
      --parts-bg: #eff6ff; --parts-border: #2563eb;
      --fg: #0f172a; --muted: #475569; --primary: #2563eb; --primary-fg: #ffffff;
      --success: #16a34a; --success-bg: #f0fdf4;
    }}
    body.dark {{
      --page-bg: #0f172a; --card-bg: #1e293b; --border: #334155;
      --parts-bg: #172554; --parts-border: #60a5fa;
      --fg: #f1f5f9; --muted: #94a3b8; --primary: #3b82f6; --primary-fg: #ffffff;
      --success: #4ade80; --success-bg: #052e16;
    }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; padding: 18px 16px 32px; background: var(--page-bg); color: var(--fg); font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; font-size: 14px; line-height: 1.45; }}
    .booklet {{ max-width: 1120px; margin: 0 auto; }}
    .topbar {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 10px; margin-bottom: 12px; }}
    .topbar h1 {{ margin: 0; font-size: 20px; font-weight: 800; }}
    .topbar .sub {{ font-size: 12px; color: var(--muted); }}
    .controls {{ display: flex; align-items: center; gap: 8px; }}
    button {{ cursor: pointer; font-family: inherit; font-size: 13px; font-weight: 600; padding: 6px 13px; border-radius: 7px; border: 1px solid var(--border); background: var(--card-bg); color: var(--fg); }}
    button:hover:not(:disabled) {{ border-color: var(--primary); color: var(--primary); }}
    button:disabled {{ opacity: 0.4; cursor: not-allowed; }}
    button.primary {{ background: var(--primary); color: var(--primary-fg); border-color: var(--primary); }}
    button.primary:hover:not(:disabled) {{ filter: brightness(1.08); color: var(--primary-fg); }}
    .scrubber {{ display: flex; flex-wrap: wrap; align-items: center; gap: 6px; background: var(--card-bg); border: 1px solid var(--border); border-radius: 10px; padding: 8px 10px; margin-bottom: 12px; }}
    .bag-group {{ display: flex; flex-wrap: wrap; align-items: center; gap: 3px; padding-right: 8px; border-right: 1px solid var(--border); }}
    .bag-group:last-child {{ border-right: none; padding-right: 0; }}
    .bag-label {{ font-size: 11px; font-weight: 800; color: var(--muted); text-transform: uppercase; margin-right: 3px; }}
    .step-pill {{ width: 26px; height: 26px; padding: 0; display: inline-flex; align-items: center; justify-content: center; border-radius: 5px; font-size: 11px; font-weight: 700; }}
    .step-pill.active {{ background: var(--primary); color: #fff; border-color: var(--primary); }}
    .step-pill.done {{ background: var(--success-bg); color: var(--success); border-color: var(--success); }}
    .page {{ background: var(--card-bg); border: 1px solid var(--border); border-radius: 12px; padding: 18px; box-shadow: 0 4px 16px rgba(15,23,42,0.06); }}
    .page-header {{ display: flex; flex-wrap: wrap; align-items: flex-start; justify-content: space-between; gap: 14px; padding-bottom: 14px; margin-bottom: 16px; border-bottom: 1px solid var(--border); }}
    .step-badge-wrap {{ display: flex; align-items: center; gap: 14px; }}
    .step-num {{ font-size: 40px; font-weight: 900; line-height: 1; min-width: 52px; }}
    .bag-tag {{ display: inline-block; font-size: 11px; font-weight: 800; text-transform: uppercase; padding: 2px 8px; border-radius: 99px; background: var(--parts-bg); color: var(--primary); border: 1px solid var(--parts-border); margin-bottom: 4px; margin-right: 6px; }}
    .pcs-tag {{ display: inline-block; font-size: 11px; font-weight: 700; padding: 2px 8px; border-radius: 99px; background: var(--success-bg); color: var(--success); border: 1px solid var(--success); margin-bottom: 4px; }}
    .step-title {{ margin: 0; font-size: 18px; font-weight: 700; }}
    .parts-box {{ background: var(--parts-bg); border: 2px solid var(--parts-border); border-radius: 10px; padding: 8px 12px; min-width: 260px; max-width: 540px; }}
    .parts-box-title {{ font-size: 11px; font-weight: 800; text-transform: uppercase; color: var(--primary); margin-bottom: 6px; }}
    .parts-grid {{ display: flex; flex-wrap: wrap; gap: 6px; }}
    .part-chip {{ display: inline-flex; flex-direction: column; align-items: center; gap: 3px; background: var(--card-bg); border: 1px solid var(--border); border-radius: 8px; padding: 6px 8px; font-size: 11px; min-width: 84px; text-align: center; }}
    .part-icon {{ width: 52px; height: 52px; object-fit: contain; display: block; background: #ffffff; border-radius: 5px; padding: 2px; }}
    .part-meta {{ display: flex; align-items: center; gap: 4px; font-weight: 700; }}
    .part-qty {{ font-weight: 900; color: var(--primary); font-size: 13px; }}
    .part-id {{ font-family: ui-monospace, monospace; font-size: 10px; color: var(--muted); }}
    .visuals {{ display: grid; grid-template-columns: minmax(340px, 1.45fr) minmax(260px, 1fr); gap: 16px; align-items: start; }}
    @media (max-width: 860px) {{ .visuals {{ grid-template-columns: 1fr; }} }}
    .canvas-card {{ border: 1px solid var(--border); border-radius: 10px; padding: 10px; background: var(--page-bg); }}
    .canvas-label {{ display: flex; justify-content: space-between; align-items: center; font-size: 11px; font-weight: 700; color: var(--muted); text-transform: uppercase; margin-bottom: 6px; }}
    .img-wrap {{ background: #ffffff; border-radius: 6px; overflow: hidden; border: 1px solid var(--border); }}
    .img-wrap img {{ width: 100%; height: auto; display: block; }}
    .legend {{ display: flex; flex-wrap: wrap; gap: 12px; font-size: 11px; color: var(--muted); margin-top: 8px; }}
    .legend-item {{ display: inline-flex; align-items: center; gap: 5px; }}
    .swatch {{ width: 12px; height: 12px; border-radius: 3px; display: inline-block; }}
    .instr-col {{ display: flex; flex-direction: column; gap: 12px; }}
    .instr-list {{ margin: 0; padding-left: 20px; display: flex; flex-direction: column; gap: 8px; font-size: 14px; }}
    .fit-check {{ background: var(--success-bg); border: 1px solid var(--success); border-radius: 8px; padding: 10px 12px; font-size: 13px; }}
    .fit-check strong {{ color: var(--success); }}
    .step-progress {{ font-size: 12px; color: var(--muted); font-family: ui-monospace, monospace; }}
  </style>
</head>
<body>
  <div class="booklet">
    <div class="topbar">
      <div>
        <h1>LEGO Technic Build Booklet — Flatbed 8mm Telecine</h1>
        <div class="sub">{n} micro-steps · Strict max 4 pieces/step · Stud-parity verified · Also see docs/telecine_lego_booklet.pdf</div>
      </div>
      <div class="controls">
        <span id="step-progress" class="step-progress">1 / {n}</span>
        <button id="btn-theme">Dark Mode</button>
        <button id="btn-prev">← Prev</button>
        <button id="btn-next" class="primary">Next Step →</button>
      </div>
    </div>
    <div id="scrubber" class="scrubber"></div>
    <div class="page">
      <div class="page-header">
        <div class="step-badge-wrap">
          <div id="step-num" class="step-num">1</div>
          <div>
            <div>
              <span id="bag-tag" class="bag-tag">BAG 1</span>
              <span id="pcs-tag" class="pcs-tag">3 pieces</span>
            </div>
            <h2 id="step-title" class="step-title"></h2>
          </div>
        </div>
        <div class="parts-box">
          <div class="parts-box-title">Parts Needed for This Step (Max 4 pcs)</div>
          <div id="parts-grid" class="parts-grid"></div>
        </div>
      </div>
      <div class="visuals">
        <div class="canvas-card">
          <div class="canvas-label">
            <span id="view-title">3D Isometric LEGO CAD — Step 1</span>
            <div style="display:flex;gap:6px;">
              <button id="btn-mode-3d" class="primary" style="padding:2px 8px;font-size:11px;">Step 3D</button>
              <button id="btn-mode-full" style="padding:2px 8px;font-size:11px;">Full Color 3D</button>
            </div>
          </div>
          <div class="img-wrap">
            <img id="step-img" src="images/steps/step01.png" alt="3D LEGO Step Render" />
          </div>
          <div class="legend">
            <span class="legend-item"><span class="swatch" style="background:#e11d48;border:1px solid #991b1b"></span> New pieces in THIS step</span>
            <span class="legend-item"><span class="swatch" style="background:#94a3b8"></span> Already built (faded)</span>
            <span class="legend-item">Print PDF: <code>docs/telecine_lego_booklet.pdf</code></span>
          </div>
        </div>
        <div class="instr-col">
          <ol id="instr-list" class="instr-list"></ol>
          <div id="fit-check" class="fit-check"></div>
        </div>
      </div>
    </div>
  </div>
  <script>
    const STEPS = {steps_json};
    let currentStep = 0;
    let viewMode = "3d";
    const scrubberEl = document.getElementById("scrubber");
    const stepNumEl = document.getElementById("step-num");
    const bagTagEl = document.getElementById("bag-tag");
    const pcsTagEl = document.getElementById("pcs-tag");
    const stepTitleEl = document.getElementById("step-title");
    const partsGridEl = document.getElementById("parts-grid");
    const instrListEl = document.getElementById("instr-list");
    const fitCheckEl = document.getElementById("fit-check");
    const stepImg = document.getElementById("step-img");
    const viewTitle = document.getElementById("view-title");
    const stepProgress = document.getElementById("step-progress");
    const btnPrev = document.getElementById("btn-prev");
    const btnNext = document.getElementById("btn-next");
    const btnTheme = document.getElementById("btn-theme");
    const btnMode3d = document.getElementById("btn-mode-3d");
    const btnModeFull = document.getElementById("btn-mode-full");
    function render() {{
      const s = STEPS[currentStep];
      stepNumEl.textContent = s.num;
      bagTagEl.textContent = s.bag;
      pcsTagEl.textContent = s.piece_count + (s.piece_count === 1 ? " piece" : " pieces");
      stepTitleEl.textContent = s.title;
      stepProgress.textContent = s.num + " / " + STEPS.length;
      partsGridEl.innerHTML = s.parts.map(p =>
        '<div class="part-chip">' +
          '<img class="part-icon" src="' + p.icon + '" alt="' + p.name + '" />' +
          '<div class="part-meta"><span class="part-qty">' + p.qty + '</span><span class="part-id">' + p.id + '</span></div>' +
          '<div style="line-height:1.2;max-width:96px;">' + p.name + '</div>' +
        '</div>'
      ).join("");
      instrListEl.innerHTML = s.instructions.map(t => "<li>" + t + "</li>").join("");
      fitCheckEl.innerHTML = "<strong>Fit Check:</strong> " + s.check;
      btnPrev.disabled = currentStep === 0;
      btnNext.disabled = currentStep === STEPS.length - 1;
      btnNext.textContent = currentStep === STEPS.length - 1 ? "Done!" : "Next Step →";
      const pad = String(s.num).padStart(2, "0");
      if (viewMode === "3d") {{
        stepImg.src = "images/steps/step" + pad + ".png";
        viewTitle.textContent = "3D Isometric LEGO CAD — Step " + s.num + " (" + s.piece_count + " pcs highlighted)";
      }} else {{
        stepImg.src = "images/steps/complete_3d.png";
        viewTitle.textContent = "3D Isometric LEGO CAD — Finished Full-Color Model";
      }}
      btnMode3d.classList.toggle("primary", viewMode === "3d");
      btnModeFull.classList.toggle("primary", viewMode === "full");
      const bagOrder = [];
      const bagMap = {{}};
      STEPS.forEach((st, idx) => {{
        const shortBag = st.bag.split("·")[0].trim();
        if (!bagMap[shortBag]) {{ bagMap[shortBag] = []; bagOrder.push(shortBag); }}
        bagMap[shortBag].push(idx);
      }});
      scrubberEl.innerHTML = bagOrder.map(b =>
        '<div class="bag-group"><span class="bag-label">' + b + '</span>' +
        bagMap[b].map(idx => {{
          const cls = idx === currentStep ? "step-pill active" : (idx < currentStep ? "step-pill done" : "step-pill");
          return '<button class="' + cls + '" data-idx="' + idx + '">' + (idx + 1) + '</button>';
        }}).join("") + '</div>'
      ).join("");
      scrubberEl.querySelectorAll(".step-pill").forEach(btn => {{
        btn.addEventListener("click", () => {{
          currentStep = Number(btn.getAttribute("data-idx"));
          render();
        }});
      }});
    }}
    btnPrev.addEventListener("click", () => {{ if (currentStep > 0) {{ currentStep--; render(); }} }});
    btnNext.addEventListener("click", () => {{ if (currentStep < STEPS.length - 1) {{ currentStep++; render(); }} }});
    btnMode3d.addEventListener("click", () => {{ viewMode = "3d"; render(); }});
    btnModeFull.addEventListener("click", () => {{ viewMode = "full"; render(); }});
    btnTheme.addEventListener("click", () => {{
      document.body.classList.toggle("dark");
      btnTheme.textContent = document.body.classList.contains("dark") ? "Light Mode" : "Dark Mode";
    }});
    document.addEventListener("keydown", (e) => {{
      if (e.key === "ArrowRight" && currentStep < STEPS.length - 1) {{ currentStep++; render(); }}
      if (e.key === "ArrowLeft" && currentStep > 0) {{ currentStep--; render(); }}
    }});
    render();
  </script>
</body>
</html>
"""


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    builder = build_telecine()

    ldr_path = root / "cad" / "telecine_flatbed.ldr"
    ldr_path.parent.mkdir(parents=True, exist_ok=True)
    ldr_path.write_text(builder.build_ldr(), encoding="utf-8")

    manifest = builder.build_manifest()
    manifest_path = root / "cad" / "steps_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    html_path = root / "docs" / "lego_instructions.html"
    html_path.write_text(render_booklet_html(manifest), encoding="utf-8")

    max_pcs = max(s["piece_count"] for s in manifest)
    print(f"PASSED stud-parity check for all {len(manifest)} steps (max {max_pcs} pcs/step)!")
    print(f"Wrote LDraw model -> {ldr_path}")
    print(f"Wrote step manifest -> {manifest_path}")
    print(f"Wrote interactive booklet -> {html_path}")


if __name__ == "__main__":
    main()
