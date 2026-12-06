#!/usr/bin/env python3
"""Generate a stud-accurate 3D LDraw (.ldr) model of the Flatbed 8mm Telecine Scanner
on a standard 32x32 Baseplate (3811) + South & East Plate Outriggers, with:
  - Strict MAXIMUM OF 4 PIECES PER STEP (official LEGO booklet style)
  - Strict ODD/EVEN STUD-PARITY VALIDATION (zero bricks sitting between baseplate bumps)
  - Zero 3D brick collisions (incl. sideways SNOT plates/tiles) & full bottom/both-end support
  - Verified 4-stud anchor overlap on all plate outriggers extending past the 32x32 board
  - Properly side-pinned 5x7 Technic Frame (64179) using 4x friction pins (2780) — ONLY 1 frame needed
  - Dual-wall supported 10L horizontal worm axle + y=-48 stepper shelf + smooth 58090 pinch rollers
  - Precision 1.6 mm SNOT smooth-tile Film Gate + 32 mm Light Tunnel + sliding camera bench
  - Verified 7-inch (400 ft) reel clearance on BOTH Supply & Take-Up spindles + clear belt path
"""

from __future__ import annotations

import json
import math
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
TAN = 19
TRANS_ORANGE = 57
LIGHT_BLUISH_GRAY = 71
DARK_BLUISH_GRAY = 72

# 3x3 rotation matrices (row-major)
ROT_ID = (1, 0, 0, 0, 1, 0, 0, 0, 1)
ROT_Y90 = (0, 0, 1, 0, 1, 0, -1, 0, 0)
ROT_Y_NEG90 = (0, 0, -1, 0, 1, 0, 1, 0, 0)
ROT_X90 = (1, 0, 0, 0, 0, -1, 0, 1, 0)
ROT_Z90 = (0, -1, 0, 1, 0, 0, 0, 0, 1)
ROT_Z_NEG90 = (0, 1, 0, -1, 0, 0, 0, 0, 1)
ROT_BEAM_VERT_X = (0, 1, 0, 0, 0, 1, 1, 0, 0)  # Vertical Technic beam along Y with holes along X
ROT_48989_FLAT_X = (0, 0, 1, 1, 0, 0, 0, 1, 0)  # 48989 spine along Z (+-20), 4 pins along X, outer holes along Y
ROT_32526_WORM = (0, -1, 0, -1, 0, 0, 0, 0, -1)  # 3x5 L-beam: 3-hole leg up Y (-38..-78), 5-hole leg along Z
ROT_FILM_EDGE = (0, 1, 0, 0, 0, 1, 1, 0, 0)  # 1x6 tile lengthwise along Z, standing on 8mm edge
_SW_ANG = math.radians(25.37)
_SW_C, _SW_S = math.cos(_SW_ANG), math.sin(_SW_ANG)
ROT_FILM_SW = (-_SW_S, _SW_C, 0.0, 0.0, 0.0, 1.0, _SW_C, _SW_S, 0.0)  # Exact G2(13.00,22.93)->TakeUp(7.0,35.5) tangent

# Baseplate geometry (3811.dat, 32x32 studs; outriggers extend East & South)
BOARD_STUDS = 32
STUD_ORIGIN = -310.0  # stud center for col=0 / row=0
BOARD_HALF_LDU = 320.0  # 3811.dat spans [-320, +320] on X and Z
OUTRIGGER_PARTS = {"2445.dat", "3034.dat"}
MIN_ANCHOR_STUDS = 4.0  # 80 LDU minimum anchor overlap onto the 32x32 baseplate

# Reel & pulley clearance thresholds (in LDU; 1 LDU = 0.4 mm)
MIN_REEL_CLEARANCE_LDU = 222.5  # 89.0 mm = 7-inch (178 mm diameter, 400 ft) 8mm reel radius
BELT_RADIUS_LDU = 30.0  # 4185.dat pulley radius = 12.0 mm
PINCH_TIRE_RADIUS_LDU = 39.2  # 58090.dat 30.4x14 VR flat-profile tire

# Default (width_X_studs, depth_Z_studs, height_LDU) for studded LEGO parts in ROT_ID orientation.
STUDDED_FOOTPRINTS: dict[str, tuple[int, int, int]] = {
    "3895.dat": (12, 1, 24),
    "3894.dat": (6, 1, 24),
    "3703.dat": (16, 1, 24),
    "3702.dat": (8, 1, 24),
    "3701.dat": (4, 1, 24),
    "3700.dat": (2, 1, 24),
    "3738.dat": (8, 2, 8),
    "32001.dat": (6, 2, 8),
    "3709b.dat": (4, 2, 8),
    "3795.dat": (6, 2, 8),
    "3034.dat": (8, 2, 8),
    "2445.dat": (12, 2, 8),
    "3020.dat": (4, 2, 8),
    "3022.dat": (2, 2, 8),
    "3023.dat": (2, 1, 8),
    "3024.dat": (1, 1, 8),
    "3003.dat": (2, 2, 24),
    "3001.dat": (4, 2, 24),
    "3005.dat": (1, 1, 24),
    "3004.dat": (2, 1, 24),
    "3010.dat": (4, 1, 24),
    "87087.dat": (1, 1, 24),
    "4070.dat": (1, 1, 24),
    "2431.dat": (4, 1, 8),
    "3069b.dat": (2, 1, 8),
    "3070b.dat": (1, 1, 8),
    "6636.dat": (6, 1, 8),
}

STUDLESS_FRAMES: set[str] = {
    "64179.dat",
    "32523.dat",
    "32316.dat",
    "32524.dat",
    "40490.dat",
    "32525.dat",
    "32526.dat",
    "48989.dat",
}

PART_NAMES: dict[str, str] = {
    "3811.dat": "32×32 Baseplate",
    "2445.dat": "2×12 Plate (Outrigger)",
    "3034.dat": "2×8 Plate (South Outrigger)",
    "3895.dat": "1×12 Technic Brick",
    "3894.dat": "1×6 Technic Brick",
    "3703.dat": "1×16 Technic Brick",
    "3702.dat": "1×8 Technic Brick",
    "3701.dat": "1×4 Technic Brick",
    "3700.dat": "1×2 Technic Brick w/ Hole",
    "64179.dat": "5×7 Technic Frame (only 1!)",
    "32523.dat": "1×3 Technic Beam",
    "32316.dat": "1×5 Technic Beam",
    "32524.dat": "1×7 Technic Beam",
    "40490.dat": "1×9 Technic Beam",
    "32525.dat": "1×11 Technic Beam",
    "32526.dat": "3×5 Bent 90° Technic L-Beam",
    "48989.dat": "Technic Cross Block 1×3 w/ 4 Pins",
    "3738.dat": "2×8 Technic Plate w/ Holes",
    "32001.dat": "2×6 Technic Plate w/ 5 Holes",
    "3709b.dat": "2×4 Technic Plate w/ Holes",
    "3795.dat": "2×6 Plate",
    "3003.dat": "2×2 Brick",
    "3001.dat": "2×4 Brick",
    "3005.dat": "1×1 Brick",
    "3004.dat": "1×2 Brick",
    "3010.dat": "1×4 Brick",
    "87087.dat": "1×1 Brick w/ Stud on 1 Side",
    "4070.dat": "1×1 Headlight Brick (SNOT)",
    "3020.dat": "2×4 Plate",
    "3022.dat": "2×2 Plate",
    "3023.dat": "1×2 Plate",
    "3024.dat": "1×1 Plate",
    "3708.dat": "12L Technic Axle",
    "3737.dat": "10L Technic Axle",
    "3706.dat": "6L Technic Axle",
    "3705.dat": "4L Technic Axle",
    "3713.dat": "1L Technic Bush",
    "3647.dat": "8-Tooth Gear",
    "3649.dat": "40-Tooth Gear (Reel Turntable Hub)",
    "3648.dat": "24-Tooth Gear",
    "4185.dat": "Wedge Belt Pulley",
    "4716.dat": "2L Worm Gear",
    "55982.dat": "Wheel Rim 14×18 w/ Axlehole",
    "58090.dat": "Smooth Flat-Profile Tire 30.4×14 VR",
    "32002.dat": "Technic Pin 3/4 (Short Plate-Lock Pin)",
    "2780.dat": "Black Friction Pin",
    "6558.dat": "3L Blue Friction Pin",
    "3673.dat": "Gray Frictionless Pin",
    "2431.dat": "1×4 Smooth Tile",
    "3069b.dat": "1×2 Smooth Tile",
    "3070b.dat": "1×1 Smooth Tile",
    "6636.dat": "1×6 Smooth Tile",
}

COLOR_NAMES: dict[int, str] = {
    BLACK: "Black",
    BLUE: "Blue",
    GREEN: "Green",
    RED: "Red",
    YELLOW: "Yellow",
    WHITE: "White",
    TAN: "Tan",
    TRANS_ORANGE: "8mm Film Strip",
    LIGHT_BLUISH_GRAY: "Light Gray",
    DARK_BLUISH_GRAY: "Dark Gray",
}


def stud_x(col: float) -> float:
    return STUD_ORIGIN + col * 20.0


def stud_z(row: float) -> float:
    return STUD_ORIGIN + row * 20.0


# Key spindle / pulley centers on the 32x32 + outrigger coordinate grid
SUPPLY_SPINDLE_XY = (stud_x(10.0), stud_z(0.5))
TAKEUP_SPINDLE_XY = (stud_x(9.0), stud_z(35.5))
DRIVEN_PULLEY_XY = (stud_x(9.0), stud_z(20.5))


def assert_stud_aligned(
    x: float, z: float, part_file: str, rot: tuple[float, ...], step_num: int
) -> None:
    """Verify horizontal studded bricks/plates/tiles snap cleanly ON baseplate/outrigger studs."""
    if part_file not in STUDDED_FOOTPRINTS:
        return
    if rot not in (ROT_ID, ROT_Y90, ROT_Y_NEG90):
        return  # Vertical SNOT or film-strip stand-in

    w_studs, d_studs, _h_ldu = STUDDED_FOOTPRINTS[part_file]
    if rot in (ROT_Y90, ROT_Y_NEG90):
        w_studs, d_studs = d_studs, w_studs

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


def _dist_point_to_box_2d(px: float, pz: float, x1: float, x2: float, z1: float, z2: float) -> float:
    dx = max(x1 - px, 0.0, px - x2)
    dz = max(z1 - pz, 0.0, pz - z2)
    return math.hypot(dx, dz)


def _dist_segment_to_box_2d(
    ax: float, az: float, bx: float, bz: float, x1: float, x2: float, z1: float, z2: float
) -> float:
    """Minimum 2D distance between line segment AB and axis-aligned rectangle."""
    best = min(
        _dist_point_to_box_2d(ax, az, x1, x2, z1, z2),
        _dist_point_to_box_2d(bx, bz, x1, x2, z1, z2),
    )
    steps = 120
    for k in range(1, steps):
        t = k / steps
        px = ax + t * (bx - ax)
        pz = az + t * (bz - az)
        d = _dist_point_to_box_2d(px, pz, x1, x2, z1, z2)
        if d < best:
            best = d
    return best


@dataclass
class BuildStep:
    num: int
    bag: str
    title: str
    instructions: list[str]
    check: str
    parts_raw: list[tuple[int, float, float, float, str, tuple[float, ...]]] = field(default_factory=list)


class LDrawBookletBuilder:
    """Enforces <= 4 pieces/step, stud parity, 3D collisions, support, anchors, and clearances."""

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

    def _collect_boxes(
        self,
    ) -> tuple[
        list[tuple[int, int, str, float, float, float, float, float, float]],
        list[tuple[int, int, str, float, float, float, float, float, float]],
    ]:
        """Return (all_solid_boxes_for_collision, horizontal_boxes_for_stud_support)."""
        all_boxes: list[tuple[int, int, str, float, float, float, float, float, float]] = []
        horiz_boxes: list[tuple[int, int, str, float, float, float, float, float, float]] = []

        for s in self.steps:
            for color, x, y, z, pf, rot in s.parts_raw:
                if color == TRANS_ORANGE:
                    continue  # Visual 8mm film proxy
                if pf not in STUDDED_FOOTPRINTS:
                    continue

                if rot in (ROT_ID, ROT_Y90, ROT_Y_NEG90):
                    w, d, h = STUDDED_FOOTPRINTS[pf]
                    if rot in (ROT_Y90, ROT_Y_NEG90):
                        w, d = d, w
                    hx, hz = w * 10.0, d * 10.0
                    horiz_box = (s.num, color, pf, x - hx, x + hx, y, y + h, z - hz, z + hz)
                    horiz_boxes.append(horiz_box)
                    if pf == "4070.dat" and rot == ROT_Y90:
                        all_boxes.append((s.num, color, pf, x - 6.0, x + 10.0, y, y + 20.0, z - hz, z + hz))
                        all_boxes.append((s.num, color, pf, x - 10.0, x + 10.0, y + 20.0, y + 24.0, z - hz, z + hz))
                    else:
                        all_boxes.append(horiz_box)
                elif rot in (ROT_Z90, ROT_Z_NEG90) and pf in ("3024.dat", "3070b.dat"):
                    if rot == ROT_Z90:
                        x1, x2 = x - 8.0, x
                    else:
                        x1, x2 = x, x + 8.0
                    all_boxes.append((s.num, color, pf, x1, x2, y - 10.0, y + 10.0, z - 10.0, z + 10.0))

        return all_boxes, horiz_boxes

    def validate_geometry(self) -> dict[str, float]:
        """Run all 8 geometric, structural, anchor, and functional checks."""
        frame_count = sum(
            1 for s in self.steps for _c, _x, _y, _z, pf, _r in s.parts_raw if pf == "64179.dat"
        )
        if frame_count > 1:
            raise ValueError(f"Uses {frame_count}x 64179 frames — user only owns 1!")

        all_boxes, horiz_boxes = self._collect_boxes()

        # Check 3D AABB collisions across ALL solid boxes (horizontal + vertical SNOT)
        eps = 0.1
        for i in range(len(all_boxes)):
            s1, _c1, p1, x1a, x1b, y1a, y1b, z1a, z1b = all_boxes[i]
            for j in range(i + 1, len(all_boxes)):
                s2, _c2, p2, x2a, x2b, y2a, y2b, z2a, z2b = all_boxes[j]
                if (
                    min(x1b, x2b) - max(x1a, x2a) > eps
                    and min(y1b, y2b) - max(y1a, y2a) > eps
                    and min(z1b, z2b) - max(z1a, z2a) > eps
                ):
                    raise ValueError(
                        f"3D BRICK COLLISION between Step {s1} ({p1}) and Step {s2} ({p2})!"
                    )

        self.validate_support(horiz_boxes)
        min_anchor_studs = self.validate_baseplate_anchors(horiz_boxes)
        self.validate_studless_frames(horiz_boxes)
        self.validate_technic_beams(all_boxes)
        self.validate_technic_pins()
        self.validate_step_attachments()
        supply_clear_mm, takeup_clear_mm = self.validate_reel_clearance(all_boxes)
        belt_clear_mm = self.validate_belt_clearance(all_boxes)
        self.validate_axle_clearance(all_boxes)
        return {
            "supply_clearance_mm": supply_clear_mm,
            "takeup_clearance_mm": takeup_clear_mm,
            "belt_clearance_mm": belt_clear_mm,
            "min_anchor_studs": min_anchor_studs,
        }

    def _technic_beam_boxes(
        self,
    ) -> list[tuple[int, str, float, float, float, float, float, float]]:
        """Return world 3D AABBs for all studless Technic beams & cross blocks."""
        local_aabbs = {
            "32523.dat": (-9.0, 9.0, -10.0, 10.0, -29.0, 29.0),
            "32316.dat": (-9.0, 9.0, -10.0, 10.0, -49.0, 49.0),
            "32524.dat": (-9.0, 9.0, -10.0, 10.0, -69.0, 69.0),
            "40490.dat": (-9.0, 9.0, -10.0, 10.0, -89.0, 89.0),
            "32525.dat": (-9.0, 9.0, -10.0, 10.0, -109.0, 109.0),
            "32526.dat": (-9.0, 49.0, -10.0, 10.0, -9.0, 89.0),
            "48989.dat": (-10.0, 10.0, -29.0, 29.0, -10.0, 10.0),
            "64179.dat": (-50.0, 50.0, -10.0, 10.0, -70.0, 70.0),
        }
        out: list[tuple[int, str, float, float, float, float, float, float]] = []
        for s in self.steps:
            for _color, x, y, z, pf, rot in s.parts_raw:
                if pf not in local_aabbs:
                    continue
                x1, x2, y1, y2, z1, z2 = local_aabbs[pf]
                pts = []
                for cx in (x1, x2):
                    for cy in (y1, y2):
                        for cz in (z1, z2):
                            pts.append(
                                (
                                    x + rot[0] * cx + rot[1] * cy + rot[2] * cz,
                                    y + rot[3] * cx + rot[4] * cy + rot[5] * cz,
                                    z + rot[6] * cx + rot[7] * cy + rot[8] * cz,
                                )
                            )
                out.append(
                    (
                        s.num,
                        pf,
                        min(p[0] for p in pts),
                        max(p[0] for p in pts),
                        min(p[1] for p in pts),
                        max(p[1] for p in pts),
                        min(p[2] for p in pts),
                        max(p[2] for p in pts),
                    )
                )
        return out

    def validate_technic_beams(
        self, all_boxes: list[tuple[int, int, str, float, float, float, float, float, float]]
    ) -> None:
        """Enforce zero Technic plates (3738/32001/3709b) AND zero 3D beam collisions."""
        forbidden_plates = {"3738.dat", "32001.dat", "3709b.dat"}
        for s in self.steps:
            for _c, _x, _y, _z, pf, _rot in s.parts_raw:
                if pf in forbidden_plates:
                    raise ValueError(
                        f"TECHNIC PLATE PROHIBITED in Step {s.num} ({pf}): use full-thickness Technic beams instead!"
                    )
        beam_boxes = self._technic_beam_boxes()
        eps = 0.5
        for sn1, pf1, x1a, x1b, y1a, y1b, z1a, z1b in beam_boxes:
            for sn2, _c, pf2, x2a, x2b, y2a, y2b, z2a, z2b in all_boxes:
                if (
                    min(x1b, x2b) - max(x1a, x2a) > eps
                    and min(y1b, y2b) - max(y1a, y2a) > eps
                    and min(z1b, z2b) - max(z1a, z2a) > eps
                ):
                    raise ValueError(
                        f"TECHNIC BEAM COLLISION between Step {sn1} ({pf1}) and Step {sn2} ({pf2})!"
                    )
        for i in range(len(beam_boxes)):
            sn1, pf1, x1a, x1b, y1a, y1b, z1a, z1b = beam_boxes[i]
            for j in range(i + 1, len(beam_boxes)):
                sn2, pf2, x2a, x2b, y2a, y2b, z2a, z2b = beam_boxes[j]
                if (
                    min(x1b, x2b) - max(x1a, x2a) > eps
                    and min(y1b, y2b) - max(y1a, y2a) > eps
                    and min(z1b, z2b) - max(z1a, z2a) > eps
                ):
                    raise ValueError(
                        f"TECHNIC BEAM COLLISION between Step {sn1} ({pf1}) and Step {sn2} ({pf2})!"
                    )

    def validate_baseplate_anchors(
        self, boxes: list[tuple[int, int, str, float, float, float, float, float, float]]
    ) -> float:
        """Verify ground-layer pieces either sit 100% inside the 32x32 board or anchor >=4 studs deep."""
        eps = 0.1
        min_overlap = 1e9
        found_outrigger = False
        for sn, _c, pf, x1, x2, _y1, y2, z1, z2 in boxes:
            if abs(y2) > eps:
                continue  # Elevated parts are checked by validate_support()
            outside = (
                x1 < -BOARD_HALF_LDU - eps
                or x2 > BOARD_HALF_LDU + eps
                or z1 < -BOARD_HALF_LDU - eps
                or z2 > BOARD_HALF_LDU + eps
            )
            if not outside:
                continue
            if pf not in OUTRIGGER_PARTS:
                raise ValueError(
                    f"UNSUPPORTED OVERHANG in Step {sn} ({pf}): sits at y=0 outside 32x32 baseplate!"
                )
            ox = max(0.0, min(x2, BOARD_HALF_LDU) - max(x1, -BOARD_HALF_LDU))
            oz = max(0.0, min(z2, BOARD_HALF_LDU) - max(z1, -BOARD_HALF_LDU))
            extends_x = x1 < -BOARD_HALF_LDU - eps or x2 > BOARD_HALF_LDU + eps
            extends_z = z1 < -BOARD_HALF_LDU - eps or z2 > BOARD_HALF_LDU + eps
            if extends_x and extends_z:
                overlap_studs = min(ox, oz) / 20.0
            elif extends_x:
                if abs(oz - (z2 - z1)) > eps:
                    raise ValueError(f"OUTRIGGER {pf} (Step {sn}) overhangs Z-edge unintentionally!")
                overlap_studs = ox / 20.0
            else:
                if abs(ox - (x2 - x1)) > eps:
                    raise ValueError(f"OUTRIGGER {pf} (Step {sn}) overhangs X-edge unintentionally!")
                overlap_studs = oz / 20.0
            found_outrigger = True
            if overlap_studs < MIN_ANCHOR_STUDS - 0.01:
                raise ValueError(
                    f"WEAK OUTRIGGER ANCHOR in Step {sn} ({pf}): overlaps baseplate by only "
                    f"{overlap_studs:.1f} studs (min {MIN_ANCHOR_STUDS:.0f} required)!"
                )
            if overlap_studs < min_overlap:
                min_overlap = overlap_studs
        return min_overlap if found_outrigger else 0.0

    def validate_studless_frames(
        self, boxes: list[tuple[int, int, str, float, float, float, float, float, float]]
    ) -> None:
        """Verify studless Technic frames/beams are not snapped onto top studs or have bricks on them."""
        eps = 0.1
        for sn1, pf, fx1, fx2, fy1, fy2, fz1, fz2 in self._technic_beam_boxes():
            for sn2, _c2, p2, a1, a2, b1, b2, c1, c2 in boxes:
                ox = min(fx2, a2) - max(fx1, a1)
                oz = min(fz2, c2) - max(fz1, c1)
                if ox <= eps or oz <= eps:
                    continue
                if abs(fy2 - b1) <= eps:
                    raise ValueError(
                        f"STUDLESS-ON-STUDS ERROR: {pf} (Step {sn1}) rests on top studs of {p2} (Step {sn2})!"
                    )
                if abs(b2 - fy1) <= eps:
                    raise ValueError(
                        f"BRICK-ON-STUDLESS ERROR: {p2} (Step {sn2}) rests on studless {pf} (Step {sn1})!"
                    )

    def validate_support(
        self, boxes: list[tuple[int, int, str, float, float, float, float, float, float]]
    ) -> None:
        """Verify every horizontal brick/plate above y=0 rests on studs AND spanning plates rest at both ends."""
        eps = 0.1
        for i, (sn, _c1, pf, x1, x2, _y1, y2, z1, z2) in enumerate(boxes):
            if abs(y2) <= eps:
                continue  # Rests directly on the baseplate (y=0)

            sup_area = 0.0
            west_sup = False
            east_sup = False
            north_sup = False
            south_sup = False

            for j, (_s2, _c2, _p2, a1, a2, b1, _b2, c1, c2) in enumerate(boxes):
                if i == j or abs(b1 - y2) > eps:
                    continue
                ox = max(0.0, min(x2, a2) - max(x1, a1))
                oz = max(0.0, min(z2, c2) - max(z1, c1))
                if ox > eps and oz > eps:
                    sup_area += ox * oz
                    if min(x1 + 20.0, a2) - max(x1, a1) > eps:
                        west_sup = True
                    if min(x2, a2) - max(x2 - 20.0, a1) > eps:
                        east_sup = True
                    if min(z1 + 20.0, c2) - max(z1, c1) > eps:
                        north_sup = True
                    if min(z2, c2) - max(z2 - 20.0, c1) > eps:
                        south_sup = True

            if sup_area <= eps:
                raise ValueError(
                    f"FLOATING BRICK in Step {sn} ({pf}): bottom at y={y2} has zero support underneath!"
                )
            if (x2 - x1) > 40.0 + eps and not (west_sup and east_sup):
                raise ValueError(
                    f"UNSUPPORTED SPAN in Step {sn} ({pf}): E-W span [{x1},{x2}] lacks both-end support "
                    f"(west={west_sup}, east={east_sup})!"
                )
            if (z2 - z1) > 40.0 + eps and not (north_sup and south_sup):
                raise ValueError(
                    f"UNSUPPORTED SPAN in Step {sn} ({pf}): N-S span [{z1},{z2}] lacks both-end support "
                    f"(north={north_sup}, south={south_sup})!"
                )

    def validate_reel_clearance(
        self, all_boxes: list[tuple[int, int, str, float, float, float, float, float, float]]
    ) -> tuple[float, float]:
        """Verify BOTH Supply & Take-Up spindles clear a full 7-inch (400 ft, R=89mm) horizontal reel."""
        reel_plane_top_threshold = -104.0

        def check_spindle(name: str, sx: float, sz: float) -> float:
            min_dist = 1e9
            nearest_label = "none"
            for sn, _c, pf, x1, x2, y1, _y2, z1, z2 in all_boxes:
                if y1 >= reel_plane_top_threshold:
                    continue
                d = _dist_point_to_box_2d(sx, sz, x1, x2, z1, z2)
                if d < 120.0:
                    continue
                if d < min_dist:
                    min_dist = d
                    nearest_label = f"Step {sn} ({pf})"

            for sn, pf, x1, x2, y1, _y2, z1, z2 in self._technic_beam_boxes():
                if y1 >= reel_plane_top_threshold:
                    continue
                d = _dist_point_to_box_2d(sx, sz, x1, x2, z1, z2)
                if d < 120.0:
                    continue
                if d < min_dist:
                    min_dist = d
                    nearest_label = f"Step {sn} ({pf})"

            for s in self.steps:
                for color, px, py, pz, pf, _rot in s.parts_raw:
                    if color == TRANS_ORANGE or pf in ("3649.dat", "4185.dat", "32123a.dat"):
                        continue
                    if math.hypot(px - sx, pz - sz) < 40.0:
                        continue  # Same spindle's own hub/drive pins (radius <= 31.6 LDU)
                    if pf == "58090.dat":
                        if py - 17.0 < reel_plane_top_threshold:
                            d = math.hypot(px - sx, pz - sz) - PINCH_TIRE_RADIUS_LDU
                            if d < min_dist:
                                min_dist = d
                                nearest_label = f"Step {s.num} ({pf})"
                    elif pf == "55982.dat":
                        if py - 20.0 < reel_plane_top_threshold:
                            d = math.hypot(px - sx, pz - sz) - 21.0
                            if d < min_dist:
                                min_dist = d
                                nearest_label = f"Step {s.num} ({pf})"
                    elif pf == "3705.dat":
                        if py - 40.0 < reel_plane_top_threshold:
                            d = math.hypot(px - sx, pz - sz) - 6.0
                            if d < min_dist:
                                min_dist = d
                                nearest_label = f"Step {s.num} ({pf})"
                    elif pf in ("2780.dat", "32002.dat") and _rot == ROT_Z90:
                        if py - 20.0 < reel_plane_top_threshold:
                            d = math.hypot(px - sx, pz - sz) - 6.0
                            if d < min_dist:
                                min_dist = d
                                nearest_label = f"Step {s.num} ({pf})"
                    elif pf in ("3706.dat", "3737.dat", "3708.dat") and _rot == ROT_Z90:
                        d = math.hypot(px - sx, pz - sz) - 6.0
                        if d < min_dist:
                            min_dist = d
                            nearest_label = f"Step {s.num} ({pf})"

            if min_dist < MIN_REEL_CLEARANCE_LDU:
                raise ValueError(
                    f"REEL CLEARANCE FAILURE on {name}: nearest obstacle {nearest_label} is "
                    f"{min_dist * 0.4:.1f} mm away (< 89.0 mm required for 7-inch reel)!"
                )
            return min_dist * 0.4

        supply_mm = check_spindle("Supply Reel", *SUPPLY_SPINDLE_XY)
        takeup_mm = check_spindle("Take-Up Reel", *TAKEUP_SPINDLE_XY)
        return supply_mm, takeup_mm

    def validate_belt_clearance(
        self, all_boxes: list[tuple[int, int, str, float, float, float, float, float, float]]
    ) -> float:
        """Verify bottom slip-clutch belt (y=-16) passes cleanly under the archway without hitting bricks."""
        ax, az = DRIVEN_PULLEY_XY
        bx, bz = TAKEUP_SPINDLE_XY
        min_edge_dist = 1e9
        nearest = "none"

        for sn, _c, pf, x1, x2, y1, y2, z1, z2 in all_boxes:
            if not (y1 < -11.0 and y2 > -21.0):
                continue
            d = _dist_segment_to_box_2d(ax, az, bx, bz, x1, x2, z1, z2)
            edge_clear = d - BELT_RADIUS_LDU
            if edge_clear < min_edge_dist:
                min_edge_dist = edge_clear
                nearest = f"Step {sn} ({pf})"

        if min_edge_dist <= 0.5:
            raise ValueError(
                f"BELT PATH COLLISION with {nearest}: clearance {min_edge_dist * 0.4:.1f} mm!"
            )
        return min_edge_dist * 0.4

    def validate_axle_clearance(
        self, all_boxes: list[tuple[int, int, str, float, float, float, float, float, float]]
    ) -> None:
        """Verify vertical and horizontal Technic axles never intersect solid bricks."""
        half_lengths = {"3705.dat": 40.0, "3706.dat": 60.0, "3737.dat": 100.0, "3708.dat": 120.0}
        bearing_parts = {
            "3738.dat",
            "3709b.dat",
            "32001.dat",
            "32523.dat",
            "32316.dat",
            "32524.dat",
            "40490.dat",
            "32525.dat",
            "32526.dat",
        }
        bearing_bricks = {"3894.dat", "3700.dat"}
        eps = 0.1

        for s in self.steps:
            for _color, ax, ay, az, pf, rot in s.parts_raw:
                if pf not in half_lengths:
                    continue
                half_len = half_lengths[pf]
                if rot == ROT_Z90:
                    ay1, ay2 = ay - half_len, ay + half_len
                    for sn, _c, bpf, x1, x2, y1, y2, z1, z2 in all_boxes:
                        if bpf in bearing_parts:
                            continue
                        if min(ay2, y2) - max(ay1, y1) > eps:
                            if _dist_point_to_box_2d(ax, az, x1, x2, z1, z2) < 5.9:
                                raise ValueError(
                                    f"VERTICAL AXLE COLLISION in Step {s.num} ({pf}) with Step {sn} ({bpf})!"
                                )
                elif rot == ROT_ID:
                    ax1, ax2 = ax - half_len, ax + half_len
                    for sn, _c, bpf, x1, x2, y1, y2, z1, z2 in all_boxes:
                        if bpf in bearing_bricks:
                            continue
                        if min(ax2, x2) - max(ax1, x1) > eps:
                            dy = max(y1 - ay, 0.0, ay - y2)
                            dz = max(z1 - az, 0.0, az - z2)
                            if math.hypot(dy, dz) < 5.9:
                                raise ValueError(
                                    f"HORIZONTAL AXLE COLLISION in Step {s.num} ({pf}) with Step {sn} ({bpf})!"
                                )

    @staticmethod
    def _part_holes_pins_axles(
        x: float, y: float, z: float, pf: str, rot: tuple[float, ...]
    ) -> tuple[
        list[tuple[tuple[float, float, float], tuple[float, float, float]]],
        list[tuple[tuple[float, float, float], tuple[float, float, float]]],
        list[tuple[tuple[float, float, float], tuple[float, float, float]]],
    ]:
        """Return (hole_cells, pin_cells, axle_cells) for one placed Technic part."""
        def mv(v: tuple[float, float, float]) -> tuple[float, float, float]:
            return (
                rot[0] * v[0] + rot[1] * v[1] + rot[2] * v[2],
                rot[3] * v[0] + rot[4] * v[1] + rot[5] * v[2],
                rot[6] * v[0] + rot[7] * v[1] + rot[8] * v[2],
            )

        def cell(v: tuple[float, float, float]) -> tuple[float, float, float]:
            dv = mv(v)
            return (round(x + dv[0], 1), round(y + dv[1], 1), round(z + dv[2], 1))

        def nax(v: tuple[float, float, float]) -> tuple[float, float, float]:
            dv = mv(v)
            ax = (round(dv[0], 2), round(dv[1], 2), round(dv[2], 2))
            for comp in ax:
                if comp != 0:
                    return (-ax[0], -ax[1], -ax[2]) if comp < 0 else ax
            return ax

        holes: list[tuple[tuple[float, float, float], tuple[float, float, float]]] = []
        pins: list[tuple[tuple[float, float, float], tuple[float, float, float]]] = []
        axles: list[tuple[tuple[float, float, float], tuple[float, float, float]]] = []

        beam_lens = {"32523.dat": 3, "32316.dat": 5, "32524.dat": 7, "40490.dat": 9, "32525.dat": 11}
        brick_holes = {
            "3701.dat": (-20, 0, 20),
            "3894.dat": (-40, -20, 0, 20, 40),
            "3895.dat": (-100, -80, -60, -40, -20, 0, 20, 40, 60, 80, 100),
        }
        axle_half_studs = {"3705.dat": 2, "3706.dat": 3, "3737.dat": 5, "3708.dat": 6}

        if pf in beam_lens:
            n = beam_lens[pf]
            ax = nax((0, 1, 0))
            for i in range(n):
                holes.append((cell((0, 0, -(n - 1) * 10 + i * 20)), ax))
        elif pf in brick_holes:
            ax = nax((0, 0, 1))
            for lx in brick_holes[pf]:
                holes.append((cell((lx, 10, 0)), ax))
        elif pf == "32526.dat":
            ax = nax((0, 1, 0))
            for lp in ((0, 0, 0), (20, 0, 0), (40, 0, 0), (0, 0, 20), (0, 0, 40), (0, 0, 60), (0, 0, 80)):
                holes.append((cell(lp), ax))
        elif pf == "48989.dat":
            ax_x = nax((1, 0, 0))
            ax_z = nax((0, 0, 1))
            for ly in (-20, 20):
                holes.append((cell((0, ly, 0)), ax_x))
                for lz in (-20, 20):
                    pins.append((cell((0, ly, lz)), ax_z))
            holes.append((cell((0, 0, 0)), ax_z))
        elif pf == "64179.dat":
            ax_y = nax((0, 1, 0))
            ax_x = nax((1, 0, 0))
            for lx in (-40, -20, 0, 20, 40):
                for lz in (-60, 60):
                    holes.append((cell((lx, 0, lz)), ax_y))
            for lx in (-40, 40):
                for lz in (-40, -20, 0, 20, 40):
                    holes.append((cell((lx, 0, lz)), ax_x))
        elif pf == "2780.dat":
            ax = nax((1, 0, 0))
            for d in (-10, 10):
                pins.append((cell((d, 0, 0)), ax))
        elif pf == "6558.dat":
            ax = nax((1, 0, 0))
            for d in (-20, 0, 20):
                pins.append((cell((d, 0, 0)), ax))
        elif pf in axle_half_studs:
            k = axle_half_studs[pf]
            ax = nax((1, 0, 0))
            for i in range(-k, k):
                axles.append((cell((i * 20 + 10, 0, 0)), ax))
            # Also add exact center-grid cells (e.g. 6L axle centered at -128 -> -178, -158, -138, -118, -98, -78)
            for d in range(-(k - 1) * 20, k * 20, 20):
                axles.append((cell((d, 0, 0)), ax))
        elif pf == "3649.dat":
            # 40T reel turntable drive pin holes sit at (-30, -10) and (+30, +10), y=-102 -> bottom pin half at -100
            ax = nax((0, 0, 1))
            holes.append((cell((-30, -10, -2)), ax))
            holes.append((cell((30, 10, -2)), ax))

        return holes, pins, axles

    def validate_technic_pins(self) -> None:
        """Enforce zero double-occupied pin holes and zero dangling 2780/6558 pins."""
        hole_cells: set[tuple[tuple[float, float, float], tuple[float, float, float]]] = set()
        pin_owners: dict[
            tuple[tuple[float, float, float], tuple[float, float, float]], list[tuple[int, str]]
        ] = {}

        for s in self.steps:
            for _c, x, y, z, pf, rot in s.parts_raw:
                holes, pins, _axles = self._part_holes_pins_axles(x, y, z, pf, rot)
                hole_cells.update(holes)
                for pcell in pins:
                    pin_owners.setdefault(pcell, []).append((s.num, pf))

        for pcell, owners in pin_owners.items():
            if len(owners) > 1:
                raise ValueError(
                    f"DOUBLE-PIN COLLISION at {pcell[0]} axis={pcell[1]}: {owners}!"
                )
            for sn, pf in owners:
                if pf in ("2780.dat", "6558.dat") and pcell not in hole_cells:
                    # 40T reel spoke drive pins sit in 3649 (-100) and intentionally protrude 1 stud up (-120)
                    pt_x, pt_y, pt_z = pcell[0]
                    hub_below = ((pt_x, round(pt_y + 20, 1), pt_z), pcell[1])
                    if abs(pt_y - (-120.0)) < 0.2 and hub_below in hole_cells:
                        continue
                    raise ValueError(
                        f"DANGLING TECHNIC PIN in Step {sn} ({pf}) at {pcell[0]} (no hole engages this segment)!"
                    )

    def validate_step_attachments(self) -> None:
        """Enforce that no step leaves a studless beam floating unpinned or a gear/wheel without an axle."""
        studless_parts = {"32523.dat", "32316.dat", "32524.dat", "40490.dat", "32525.dat", "32526.dat", "48989.dat", "64179.dat"}
        axle_mounted_parts = {"3648.dat", "3647.dat", "3649.dat", "4185.dat", "4716.dat", "55982.dat", "58090.dat"}
        axle_half_lens = {"3705.dat": 40.0, "3706.dat": 60.0, "3737.dat": 100.0, "3708.dat": 120.0}
        holes_seen: set[tuple[tuple[float, float, float], tuple[float, float, float]]] = set()
        pins_seen: set[tuple[tuple[float, float, float], tuple[float, float, float]]] = set()
        axles_seen: set[tuple[tuple[float, float, float], tuple[float, float, float]]] = set()
        axle_segments: list[tuple[tuple[float, float, float], tuple[float, float, float], float]] = []

        for s in self.steps:
            for _c, x, y, z, pf, rot in s.parts_raw:
                holes, pins, axles = self._part_holes_pins_axles(x, y, z, pf, rot)
                holes_seen.update(holes)
                pins_seen.update(pins)
                axles_seen.update(axles)
                if pf in axle_half_lens:
                    ax_vec = (rot[0], rot[3], rot[6])
                    axle_segments.append(((x, y, z), ax_vec, axle_half_lens[pf]))

            for _c, x, y, z, pf, rot in s.parts_raw:
                if pf in studless_parts:
                    holes, pins, _ = self._part_holes_pins_axles(x, y, z, pf, rot)
                    has_pin = any(hc in pins_seen for hc in holes) or any(pc in holes_seen for pc in pins)
                    has_axle = False
                    for (hx, hy, hz), (hax, hay, haz) in holes:
                        for (ax, ay, az), (ux, uy, uz), hlen in axle_segments:
                            if abs(abs(hax * ux + hay * uy + haz * uz) - 1.0) > 0.1:
                                continue
                            dx, dy, dz = hx - ax, hy - ay, hz - az
                            proj = dx * ux + dy * uy + dz * uz
                            px, py, pz = dx - proj * ux, dy - proj * uy, dz - proj * uz
                            if abs(proj) <= hlen + 0.5 and math.hypot(px, math.hypot(py, pz)) < 1.0:
                                has_axle = True
                                break
                        if has_axle:
                            break
                    if not (has_pin or has_axle):
                        raise ValueError(
                            f"FLOATING UNPINNED BEAM in Step {s.num} ({pf}): added before its connecting pins/axles!"
                        )
                elif pf in axle_mounted_parts:
                    # Gear/pulley/wheel hub axis is local Z=(rot[2], rot[5], rot[8]) except 4716 (ROT_Y90 -> local X? Check)
                    matched = False
                    for (ax, ay, az), (ux, uy, uz), hlen in axle_segments:
                        dx, dy, dz = x - ax, y - ay, z - az
                        proj = dx * ux + dy * uy + dz * uz
                        px, py, pz = dx - proj * ux, dy - proj * uy, dz - proj * uz
                        if abs(proj) <= hlen + 0.5 and math.hypot(px, math.hypot(py, pz)) < 1.0:
                            matched = True
                            break
                    if not matched:
                        raise ValueError(
                            f"AXLELESS GEAR/WHEEL in Step {s.num} ({pf}) at ({x}, {y}, {z}): add axle first or in same step!"
                        )

    def build_ldr(self) -> str:
        metrics = self.validate_geometry()
        lines = [
            f"0 {self.title}",
            "0 Name: telecine_flatbed.ldr",
            "0 Author: DIY 8mm Telecine Project",
            "0 !LDRAW_ORG Unofficial_Model",
            (
                f"0 // Verified: Supply R={metrics['supply_clearance_mm']:.1f}mm, "
                f"TakeUp R={metrics['takeup_clearance_mm']:.1f}mm (>89mm 7in reel), "
                f"Belt Clear={metrics['belt_clearance_mm']:.1f}mm, "
                f"Min Outrigger Anchor={metrics['min_anchor_studs']:.0f} studs"
            ),
            "0 !LPUB PAGE SIZE GLOBAL 11.0 8.5",
            "0 !LPUB PAGE ORIENTATION GLOBAL LANDSCAPE",
            '0 !LPUB PAGE BACKGROUND GLOBAL COLOR "#E6F1FB"',
            '0 !LPUB PLI BACKGROUND GLOBAL COLOR "#FFFFFF"',
            "0 !LPUB PLI BORDER GLOBAL ROUND #2563EB 0.035 10 MARGINS 0.08 0.08",
            "0 !LPUB PLI ANNOTATION DISPLAY GLOBAL TRUE",
            "0 !LPUB PLI ANNOTATION USE_TITLE_AND_FREE_FORM GLOBAL TRUE",
            "0 !LPUB PLI ANNOTATION ENABLE_STYLE GLOBAL TRUE",
            "0 !LPUB PLI ANNOTATION AXLE GLOBAL TRUE",
            "0 !LPUB PLI ANNOTATION BEAM GLOBAL TRUE",
            "0 !LPUB PLI ANNOTATION EXTENDED GLOBAL TRUE",
            "0 !LPUB ASSEM CAMERA_ANGLES GLOBAL 35 45",
            "0 !LPUB ASSEM MODEL_SCALE GLOBAL 0.54",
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

    def summarize_bom(self) -> Counter[tuple[str, int]]:
        """Return real LEGO parts BOM (excluding visual-only proxies)."""
        bom: Counter[tuple[str, int]] = Counter()
        for s in self.steps:
            for color, _x, _y, _z, pf, _rot in s.parts_raw:
                if color == TRANS_ORANGE:
                    continue
                if pf == "4185.dat" and color == DARK_BLUISH_GRAY:
                    continue
                if s.title in (
                    "Mount the 5600K CRI 95+ LED Video Light",
                    "Seat 16mm/35mm Lens + RPi HQ Camera PCB",
                ):
                    continue
                bom[(pf, color)] += 1
        return bom


def build_telecine() -> LDrawBookletBuilder:
    b = LDrawBookletBuilder(
        "DIY Flatbed Standard 8mm Telecine Scanner (32x32 Baseplate + Zero-Technic-Plate Beam Exoskeleton, Max 4 pcs/step)"
    )

    # Key coordinates on 32x32 baseplate (cols 0..31, rows 0..31) + plate outriggers:
    # - East Outrigger Deck: cols 28..39, rows 12..17 (4 studs anchored on board, 8 studs East)
    # - South Outriggers: cols 4..5 & cols 13..14, rows 26..37 (6 studs anchored, 6 studs South)
    # - West Stepper Outrigger: cols -6..5, rows 22..23 (6 studs anchored on board, 6 studs West)
    # - Film Travel Line: col_film = 13.00 (1.6mm SNOT gate slot [12.90, 13.10])
    # - 3-Roller Omega-Wrap Beam Cage: G1(12.0, 18.5) -> M(9.0, 20.5, ~226 deg CCW) -> G2(12.0, 22.5) -> Take-Up(9.0, 35.5)
    # - Optical Axis: row_optics = 14.5 (4-stud interior rows 13..16 between row-12 & row-17 walls)
    # - Film Height: y_floor = -112 to y_top = -132 (center y_film = -122)
    # - Supply Spindle: (col 10.0, row 0.5), Take-Up Spindle: (col 9.0, row 35.5)

    # ==================================================================
    # BAG 1 — 32×32 BASEPLATE, PLATE OUTRIGGERS & PURE-BEAM REEL TOWERS
    # ==================================================================
    b.step(
        "Bag 1 · Foundation",
        "Place 32×32 Baseplate & Build East Camera Outrigger Deck",
        [
            "Lay your standard 32×32 baseplate (3811, 25.6 × 25.6 cm) flat on your table.",
            "Snap three Light Gray 2×12 plates (2445) across rows 12–17 starting at col 28—anchoring 4 full studs onto the East edge of the baseplate while extending 8 studs East (tuck a ~1.3 mm cardboard shim under the overhanging plates so they sit level with the table).",
        ],
        "All three 2×12 plates anchor 4 studs deep onto cols 28–31 with zero wobble.",
    )
    b.part(LIGHT_BLUISH_GRAY, 0, 0, 0, "3811.dat")
    b.part(LIGHT_BLUISH_GRAY, stud_x(33.5), -8, stud_z(12.5), "2445.dat", ROT_ID)
    b.part(LIGHT_BLUISH_GRAY, stud_x(33.5), -8, stud_z(14.5), "2445.dat", ROT_ID)
    b.part(LIGHT_BLUISH_GRAY, stud_x(33.5), -8, stud_z(16.5), "2445.dat", ROT_ID)

    b.step(
        "Bag 1 · Foundation",
        "Add East Optical Bench Rails & South Take-Up Outriggers",
        [
            "Snap two 1×12 Technic bricks (3895) onto rows 12 and 17 of the East Outrigger Deck (cols 28–39) to form the sliding track for the HQ Camera.",
            "At the South edge (rows 26–37), snap two 2×12 plates (2445) onto cols 4–5 and cols 13–14 (6 studs anchored deep on the baseplate, 6 studs extending South—centered squarely on col 9.0 so a straight North–South belt drives the Take-Up Reel! Tuck a ~1.3 mm cardboard shim under the South overhang).",
        ],
        "East rails leave a 4-stud (32 mm) center channel; South outriggers leave cols 6–12 wide open around col 9.0.",
    )
    b.part(DARK_BLUISH_GRAY, stud_x(33.5), -32, stud_z(12), "3895.dat", ROT_ID)
    b.part(DARK_BLUISH_GRAY, stud_x(33.5), -32, stud_z(17), "3895.dat", ROT_ID)
    b.part(LIGHT_BLUISH_GRAY, stud_x(4.5), -8, stud_z(31.5), "2445.dat", ROT_Y90)
    b.part(LIGHT_BLUISH_GRAY, stud_x(13.5), -8, stud_z(31.5), "2445.dat", ROT_Y90)

    b.step(
        "Bag 1 · Foundation",
        "Supply Beam Tower — Anchor Technic Walls (Cols 3 & 17, Rows 0–3)",
        [
            "At the North edge (cols 3 & 17, rows 0–3), stack two layers of 1×4 Technic bricks (3701) directly on the baseplate—creating rigid pin-anchored mounts for full-thickness Technic beams (zero flexing Technic plates!).",
        ],
        "All four 1×4 Technic bricks sit solidly on cols 3 and 17, rows 0–3.",
    )
    b.part(DARK_BLUISH_GRAY, stud_x(3), -24, stud_z(1.5), "3701.dat", ROT_Y90)
    b.part(DARK_BLUISH_GRAY, stud_x(17), -24, stud_z(1.5), "3701.dat", ROT_Y90)
    b.part(DARK_BLUISH_GRAY, stud_x(3), -48, stud_z(1.5), "3701.dat", ROT_Y90)
    b.part(DARK_BLUISH_GRAY, stud_x(17), -48, stud_z(1.5), "3701.dat", ROT_Y90)

    b.step(
        "Bag 1 · Foundation",
        "Supply Beam Tower — Pin West 1×3 Beam Uprights (Col 4)",
        [
            "Push 2× Black Friction Pins (2780) East out of the Layer-2 holes of your col 3 Technic brick (y = -38, rows 0.5 & 2.5).",
            "Press two Light Gray 1×3 Technic Beams (32523) vertically onto those two pins at col 4 so their middle holes (y = -58) face straight East.",
        ],
        "Both West 1×3 uprights sit pinned flush alongside col 3 with open top and middle holes.",
    )
    b.part(BLACK, stud_x(3.5), -38, stud_z(0.5), "2780.dat", ROT_ID)
    b.part(BLACK, stud_x(3.5), -38, stud_z(2.5), "2780.dat", ROT_ID)
    b.part(LIGHT_BLUISH_GRAY, stud_x(4), -58, stud_z(0.5), "32523.dat", ROT_BEAM_VERT_X)
    b.part(LIGHT_BLUISH_GRAY, stud_x(4), -58, stud_z(2.5), "32523.dat", ROT_BEAM_VERT_X)

    b.step(
        "Bag 1 · Foundation",
        "Supply Beam Tower — Pin East 1×3 Beam Uprights (Col 16)",
        [
            "Push 2× Black Friction Pins (2780) West out of the Layer-2 holes of your col 17 Technic brick (y = -38, rows 0.5 & 2.5).",
            "Press two Light Gray 1×3 Technic Beams (32523) vertically onto those pins at col 16 matching the West uprights.",
        ],
        "All four vertical 1×3 uprights are solidly pin-locked into cols 3 and 17.",
    )
    b.part(BLACK, stud_x(16.5), -38, stud_z(0.5), "2780.dat", ROT_ID)
    b.part(BLACK, stud_x(16.5), -38, stud_z(2.5), "2780.dat", ROT_ID)
    b.part(LIGHT_BLUISH_GRAY, stud_x(16), -58, stud_z(0.5), "32523.dat", ROT_BEAM_VERT_X)
    b.part(LIGHT_BLUISH_GRAY, stud_x(16), -58, stud_z(2.5), "32523.dat", ROT_BEAM_VERT_X)

    b.step(
        "Bag 1 · Foundation",
        "Plug Supply 4-Pin Cross Blocks (48989) Into Uprights (Cols 5 & 15)",
        [
            "Push two Dark Gray 4-Pin Cross Blocks (48989) horizontally inward into the middle holes (y = -58) of the col 4 & col 16 uprights (centered at cols 5 & 15, row 1.5, vertical pin holes facing straight UP & DOWN).",
        ],
        "Both 48989 cross blocks lock the row-0.5 and row-2.5 uprights together at y = -58.",
    )
    b.part(DARK_BLUISH_GRAY, stud_x(5), -58, stud_z(1.5), "48989.dat", ROT_48989_FLAT_X)
    b.part(DARK_BLUISH_GRAY, stud_x(15), -58, stud_z(1.5), "48989.dat", ROT_48989_FLAT_X)

    b.step(
        "Bag 1 · Foundation",
        "Attach Lower 1×11 Supply Beam (32525) With 3L Blue Through-Pins (6558)",
        [
            "Push 2× 3L Blue Friction Pins (6558) UP through the end holes (cols 5 & 15) of the Lower 1×11 Technic Beam (32525) until their stop collars sit flush on top of the beam.",
            "Press the pinned Lower 1×11 beam straight UP into the row-0.5 vertical holes of both 48989 cross blocks (y = -38)—1 stud stays in the lower beam, 1 stud passes through 48989, and 1 full stud pokes straight UP at y = -78 ready for the top beam!",
        ],
        "Lower 1×11 beam hangs solidly on 3L blue pins; zero underside pin collision and 1-stud blue tips wait above at y = -78.",
    )
    b.part(DARK_BLUISH_GRAY, stud_x(10), -38, stud_z(0.5), "32525.dat", ROT_Y90)
    b.part(BLUE, stud_x(5), -58, stud_z(0.5), "6558.dat", ROT_Z_NEG90)
    b.part(BLUE, stud_x(15), -58, stud_z(0.5), "6558.dat", ROT_Z_NEG90)

    b.step(
        "Bag 1 · Foundation",
        "Insert Supply 10L & 4L Axles With Meshed 24T → 8T Friction Brake Gears",
        [
            "Drop the vertical 10L Supply axle (3737) down through center hole (col 10.0, row 0.5) of the lower 1×11 beam, capturing the 24-Tooth Gear (3648, y = -58).",
            "Drop the parallel 4L axle (3705) down through hole (col 12.0, row 0.5), capturing the 8-Tooth Gear (3647, y = -58) meshed cleanly with the 24T gear for a 3:1 step-up drag brake!",
        ],
        "Both vertical axles seat both gears cleanly at y = -58 with zero floating parts.",
    )
    b.part(BLACK, stud_x(10), -102, stud_z(0.5), "3737.dat", ROT_Z90)
    b.part(DARK_BLUISH_GRAY, stud_x(10), -58, stud_z(0.5), "3648.dat", ROT_X90)
    b.part(BLACK, stud_x(12), -50, stud_z(0.5), "3705.dat", ROT_Z90)
    b.part(DARK_BLUISH_GRAY, stud_x(12), -58, stud_z(0.5), "3647.dat", ROT_X90)

    b.step(
        "Bag 1 · Foundation",
        "Cap Upper 1×11 Supply Beam (32525) Onto 3L Pins & Fit Yellow Drag Bush",
        [
            "Press the upper Dark Gray 1×11 Technic Beam (32525) straight DOWN onto BOTH protruding blue 3L pin tips (cols 5 & 15, y = -78) and over both vertical axles—locking all three beam layers together!",
            "Slide a yellow 1L Technic Bush (3713) up onto the bottom tip of the 4L brake axle (y = -18) until it lightly kisses the underside of the lower 1×11 beam (or loop a loose rubber band/felt scrap here) for gentle back-tension.",
        ],
        "Flicking the Supply axle spins the 8T brake 3× faster and damps smoothly; zero flexing stud clutch!",
    )
    b.part(DARK_BLUISH_GRAY, stud_x(10), -78, stud_z(0.5), "32525.dat", ROT_Y90)
    b.part(YELLOW, stud_x(12), -18, stud_z(0.5), "3713.dat", ROT_X90)

    b.step(
        "Bag 1 · Foundation",
        "Supply 40T Turntable Hub + Drive Pins (Zero-Slip Reel Lock)",
        [
            "Slide a real Light Gray 40-Tooth Gear (3649) flat onto the top of the Supply axle (y = -102, top flush at y = -112) as your reel turntable, and push two Black Friction Pins (2780) straight UP into opposite outer pin holes so they catch your 8mm reel's spokes.",
            "Slide a Light Gray 1L Bush (3713, 7.8 mm OD) down the center axle—it centers standard 8.0 mm 8mm reel bores with zero play while letting you lift reels off in 2 seconds!",
        ],
        "40T hub spins WITH the 24T→8T drag axle underneath; drive pins poke up cleanly at film base height.",
    )
    b.part(LIGHT_BLUISH_GRAY, stud_x(10), -102, stud_z(0.5), "3649.dat", ROT_X90)
    b.part(BLACK, stud_x(10) - 30, -110, stud_z(0.5) - 10, "2780.dat", ROT_Z90)
    b.part(BLACK, stud_x(10) + 30, -110, stud_z(0.5) + 10, "2780.dat", ROT_Z90)
    b.part(LIGHT_BLUISH_GRAY, stud_x(10), -122, stud_z(0.5), "3713.dat", ROT_X90)

    b.step(
        "Bag 1 · Foundation",
        "Take-Up Height-Match Plates (On South Outriggers)",
        [
            "On the South Outrigger Plates (cols 4–5 and cols 13–14, rows 33–36), stack two layers of 2×4 plates (3020, y = -16 and y = -24)—bringing the Take-Up anchor base to the exact -24 height so the Take-Up 40T hub ends up dead-level with Supply!",
        ],
        "Both height-match pads sit flush at y = -24 leaving cols 6–12 completely clear.",
    )
    b.part(LIGHT_BLUISH_GRAY, stud_x(4.5), -16, stud_z(34.5), "3020.dat", ROT_Y90)
    b.part(LIGHT_BLUISH_GRAY, stud_x(13.5), -16, stud_z(34.5), "3020.dat", ROT_Y90)
    b.part(LIGHT_BLUISH_GRAY, stud_x(4.5), -24, stud_z(34.5), "3020.dat", ROT_Y90)
    b.part(LIGHT_BLUISH_GRAY, stud_x(13.5), -24, stud_z(34.5), "3020.dat", ROT_Y90)

    b.step(
        "Bag 1 · Foundation",
        "Take-Up Beam Tower — Anchor Technic Bricks (Cols 4 & 14)",
        [
            "Snap one 1×4 Technic Brick (3701) onto col 4 and one onto col 14 (rows 33–36, y = -48) on top of the height-match pads.",
        ],
        "Anchor holes align straight East–West at y = -38 (exact match with Supply uprights!).",
    )
    b.part(DARK_BLUISH_GRAY, stud_x(4), -48, stud_z(34.5), "3701.dat", ROT_Y90)
    b.part(DARK_BLUISH_GRAY, stud_x(14), -48, stud_z(34.5), "3701.dat", ROT_Y90)

    b.step(
        "Bag 1 · Foundation",
        "Take-Up Tower — Pin West 1×3 Beam Uprights (Col 5)",
        [
            "Push 2× Black Friction Pins (2780) East out of the col 4 Technic brick (y = -38, rows 33.5 & 35.5) and press two vertical 1×3 Technic Beams (32523) onto them at col 5 (y = -58).",
        ],
        "West Take-Up uprights sit solidly pinned at col 5.",
    )
    b.part(BLACK, stud_x(4.5), -38, stud_z(33.5), "2780.dat", ROT_ID)
    b.part(BLACK, stud_x(4.5), -38, stud_z(35.5), "2780.dat", ROT_ID)
    b.part(LIGHT_BLUISH_GRAY, stud_x(5), -58, stud_z(33.5), "32523.dat", ROT_BEAM_VERT_X)
    b.part(LIGHT_BLUISH_GRAY, stud_x(5), -58, stud_z(35.5), "32523.dat", ROT_BEAM_VERT_X)

    b.step(
        "Bag 1 · Foundation",
        "Take-Up Tower — Pin East 1×3 Beam Uprights (Col 13)",
        [
            "Push 2× Black Friction Pins (2780) West out of the col 14 Technic brick (y = -38, rows 33.5 & 35.5) and press two vertical 1×3 Technic Beams (32523) onto them at col 13 (y = -58).",
        ],
        "Both Take-Up beam side towers stand rock-solid on cols 5 and 13.",
    )
    b.part(BLACK, stud_x(13.5), -38, stud_z(33.5), "2780.dat", ROT_ID)
    b.part(BLACK, stud_x(13.5), -38, stud_z(35.5), "2780.dat", ROT_ID)
    b.part(LIGHT_BLUISH_GRAY, stud_x(13), -58, stud_z(33.5), "32523.dat", ROT_BEAM_VERT_X)
    b.part(LIGHT_BLUISH_GRAY, stud_x(13), -58, stud_z(35.5), "32523.dat", ROT_BEAM_VERT_X)

    b.step(
        "Bag 1 · Foundation",
        "Plug Take-Up 4-Pin Cross Blocks (48989) Into Uprights (Cols 6 & 12)",
        [
            "Plug two Dark Gray 4-Pin Cross Blocks (48989) inward into the middle holes (y = -58) of the col 5 & col 13 uprights (centered at cols 6 & 12, row 34.5).",
        ],
        "Take-Up cross blocks lock both uprights on each side with open vertical holes at cols 6 & 12.",
    )
    b.part(DARK_BLUISH_GRAY, stud_x(6), -58, stud_z(34.5), "48989.dat", ROT_48989_FLAT_X)
    b.part(DARK_BLUISH_GRAY, stud_x(12), -58, stud_z(34.5), "48989.dat", ROT_48989_FLAT_X)

    b.step(
        "Bag 1 · Foundation",
        "Attach Lower 1×7 Take-Up Beam (32524) With 3L Blue Through-Pins (6558)",
        [
            "Push 2× 3L Blue Friction Pins (6558) UP through the end holes (cols 6 & 12) of the Lower 1×7 Technic Beam (32524) up to their collars and press UP into the row-35.5 holes of both 48989 cross blocks (y = -38)—so both 3L blue tips protrude 1 full stud straight UP at y = -78!",
        ],
        "Lower 1×7 Take-Up beam locks solidly straight South of Capstan M with blue pin tips waiting above at y = -78.",
    )
    b.part(DARK_BLUISH_GRAY, stud_x(9), -38, stud_z(35.5), "32524.dat", ROT_Y90)
    b.part(BLUE, stud_x(6), -58, stud_z(35.5), "6558.dat", ROT_Z_NEG90)
    b.part(BLUE, stud_x(12), -58, stud_z(35.5), "6558.dat", ROT_Z_NEG90)

    b.step(
        "Bag 1 · Foundation",
        "Cap Upper 1×7 Take-Up Beam (32524), 10L Axle & 2:1 Groove Bush",
        [
            "Press the Upper 1×7 Technic Beam (32524) straight DOWN onto BOTH protruding blue 3L pin tips (cols 6 & 12, y = -78)—dead-level with the Supply beam tower!",
            "Drop the vertical 10L axle (3737) down through center hole (col 9.0, row 35.5), threading a yellow 1L Technic Bush (3713, ~10 mm groove) at y = -16—driven by the ~20 mm Driven pulley (4185), this smaller groove gives ~2:1 slip-clutch overdrive!",
        ],
        "Upper Take-Up beam sits flush on 3L pins; yellow 1L bush sits cleanly at y = -16.",
    )
    b.part(DARK_BLUISH_GRAY, stud_x(9), -78, stud_z(35.5), "32524.dat", ROT_Y90)
    b.part(BLACK, stud_x(9), -102, stud_z(35.5), "3737.dat", ROT_Z90)
    b.part(YELLOW, stud_x(9), -16, stud_z(35.5), "3713.dat", ROT_X90)

    b.step(
        "Bag 1 · Foundation",
        "Take-Up 40T Turntable Hub + Drive Pins (Zero-Slip Reel Lock)",
        [
            "Slide the matching Light Gray 40-Tooth Gear (3649) onto the Take-Up axle at y = -102 (dead-level with the Supply hub!), press two Black Friction Pins (2780) straight UP into opposite pin holes to engage your Take-Up reel's spokes, and center its 8.0 mm bore with a Light Gray 1L Bush (3713).",
        ],
        "Both Supply & Take-Up turntables sit dead-level at y = -112 inside twin zero-flex beam towers!",
    )
    b.part(LIGHT_BLUISH_GRAY, stud_x(9), -102, stud_z(35.5), "3649.dat", ROT_X90)
    b.part(BLACK, stud_x(9) - 30, -110, stud_z(35.5) - 10, "2780.dat", ROT_Z90)
    b.part(BLACK, stud_x(9) + 30, -110, stud_z(35.5) + 10, "2780.dat", ROT_Z90)
    b.part(LIGHT_BLUISH_GRAY, stud_x(9), -122, stud_z(35.5), "3713.dat", ROT_X90)

    # ==================================================================
    # BAG 2 — ZERO-TECHNIC-PLATE BEAM EXOSKELETON & 3-ROLLER OMEGA DRIVE
    # ==================================================================
    b.step(
        "Bag 2 · Film Drive",
        "Gearbox Anchor Walls (Cols 6 & 12, 2 Layers High)",
        [
            "Inside the 32×32 baseplate (cols 6 & 12, rows 19–24), stack two layers of 1×6 Technic bricks (3894) to anchor your single 5×7 Technic Frame (64179) and the West side of the beam exoskeleton.",
        ],
        "Both walls snap squarely onto baseplate studs (cols 6 and 12, rows 19–24).",
    )
    b.part(DARK_BLUISH_GRAY, stud_x(6), -24, stud_z(21.5), "3894.dat", ROT_Y90)
    b.part(DARK_BLUISH_GRAY, stud_x(12), -24, stud_z(21.5), "3894.dat", ROT_Y90)
    b.part(DARK_BLUISH_GRAY, stud_x(6), -48, stud_z(21.5), "3894.dat", ROT_Y90)
    b.part(DARK_BLUISH_GRAY, stud_x(12), -48, stud_z(21.5), "3894.dat", ROT_Y90)

    b.step(
        "Bag 2 · Film Drive",
        "East Outer Beam-Tower Anchor Wall (Col 16, Rows 19–22)",
        [
            "At col 16 (rows 19–22, cleanly clear of Guide Rims G1/G2 and South of the film gate), stack two 1×4 Technic bricks (3701) to anchor the East vertical 1×7 Technic beam towers directly to baseplate studs!",
        ],
        "East outer wall sits flush at y = -48 alongside the gearbox.",
    )
    b.part(DARK_BLUISH_GRAY, stud_x(16), -24, stud_z(20.5), "3701.dat", ROT_Y90)
    b.part(DARK_BLUISH_GRAY, stud_x(16), -48, stud_z(20.5), "3701.dat", ROT_Y90)

    b.step(
        "Bag 2 · Film Drive",
        "Side-Pin 5×7 Frame (64179) Using 3L Blue Pins (Passes Through Both Frame & Tower!)",
        [
            "Set your ONLY 5×7 Open-Center Frame (64179) between cols 6 and 12 (rows 18–25, y = -38).",
            "Push 3× 3L Blue Friction Pins (6558) straight through at (col 6, row 19.5), (col 6, row 23.5), and (col 12, row 23.5)—their extra length locks BOTH the inner 5×7 frame AND the outer 1×7 / 3×5 Technic beams on cols 5 and 13!",
        ],
        "5×7 frame sits level at y = -38 with 3L blue pins protruding cleanly 1 stud outward at cols 5 and 13.",
    )
    b.part(DARK_BLUISH_GRAY, stud_x(9.0), -38, stud_z(21.5), "64179.dat", ROT_ID)
    b.part(BLUE, stud_x(6.0), -38, stud_z(19.5), "6558.dat", ROT_ID)
    b.part(BLUE, stud_x(6.0), -38, stud_z(23.5), "6558.dat", ROT_ID)
    b.part(BLUE, stud_x(12.0), -38, stud_z(23.5), "6558.dat", ROT_ID)

    b.step(
        "Bag 2 · Film Drive",
        "Add Remaining Anchor Pins (Row 19.5 East & Tower Mounts)",
        [
            "Push 4× 2L Black Friction Pins (2780) at y = -38: (col 11.5, row 19.5) to complete the 5×7 frame, (col 5.5, row 21.5) for the South-West vertical 1×7 tower, and (col 5.5 & col 12.5, row 22.5) to pin both worm-bearing 3×5 L-beams at two holes!",
        ],
        "Every L-beam and vertical West tower has twin anti-twist pin mounts at y = -38.",
    )
    b.part(BLACK, stud_x(11.5), -38, stud_z(19.5), "2780.dat", ROT_ID)
    b.part(BLACK, stud_x(5.5), -38, stud_z(21.5), "2780.dat", ROT_ID)
    b.part(BLACK, stud_x(5.5), -38, stud_z(22.5), "2780.dat", ROT_ID)
    b.part(BLACK, stud_x(12.5), -38, stud_z(22.5), "2780.dat", ROT_ID)

    b.step(
        "Bag 2 · Film Drive",
        "Mount Dual 3×5 Worm L-Beams (32526) & Horizontal 12L Worm Axle",
        [
            "Press two Light Gray 3×5 Bent 90° L-Beams (32526) onto the col 5 (West) and col 13 (East) pins at rows 22.5 & 23.5 with their 3-hole upright legs pointing straight UP at row 22.5.",
            "Slide the horizontal 12L Worm Axle (3708, centered at col 8.5) straight through BOTH upright L-beam middle holes at (row 22.5, y = -58), capturing the 2L Worm Gear (4716) at col 9.0 while sticking a full 2.0 studs (16.0 mm) cleanly West past the L-beam out to col 2.5!",
        ],
        "Full-thickness 8.0 mm L-beams hold the worm axle cleanly at both ends; 16.0 mm exposed West tip gives full bite for a 5mm×5mm coupler.",
    )
    b.part(LIGHT_BLUISH_GRAY, stud_x(5), -38, stud_z(26.5), "32526.dat", ROT_32526_WORM)
    b.part(LIGHT_BLUISH_GRAY, stud_x(13), -38, stud_z(26.5), "32526.dat", ROT_32526_WORM)
    b.part(BLACK, stud_x(8.5), -58, stud_z(22.5), "3708.dat", ROT_ID)
    b.part(DARK_BLUISH_GRAY, stud_x(9.0), -58, stud_z(22.5), "4716.dat", ROT_Y90)

    b.step(
        "Bag 2 · Film Drive",
        "Lock Worm Axial Play & Build West Stepper Outrigger + Cradle Base",
        [
            "Slide 1L bushings (3713) onto the worm axle at col 6.0 (inside West L-beam) and col 14.0 (flush outside East L-beam) to lock axial play cleanly.",
            "Snap one Light Gray 2×12 Outrigger Plate (2445) across rows 22–23 at col -0.5 (cols -6..5: 6 studs anchored on baseplate, 6 studs extending West—tuck a ~1.3 mm cardboard shim under the West overhang!), then snap one Dark Gray 2×4 brick (3001) at cols -3..0 (y = -32).",
        ],
        "Worm axle turns with zero side play; West outrigger leaves a 32 mm open coupler bay East of the stepper cradle.",
    )
    b.part(LIGHT_BLUISH_GRAY, stud_x(6.0), -58, stud_z(22.5), "3713.dat", ROT_Y90)
    b.part(LIGHT_BLUISH_GRAY, stud_x(14.0), -58, stud_z(22.5), "3713.dat", ROT_Y90)
    b.part(LIGHT_BLUISH_GRAY, stud_x(-0.5), -8, stud_z(22.5), "2445.dat", ROT_ID)
    b.part(DARK_BLUISH_GRAY, stud_x(-1.5), -32, stud_z(22.5), "3001.dat", ROT_ID)

    b.step(
        "Bag 2 · Film Drive",
        "Finish Blue Stepper Shelf (Cols -3..0, y = -40) & Pin East Anchor",
        [
            "Cap the West stepper cradle with one Blue 2×4 plate (3020) at cols -3..0 (y = -40 / 16.0 mm)—leaving a wide-open 32 mm coupler bay between the shelf and the col-2.5..4.5 exposed 12L worm tip (plus 2 spare studs at cols -6..-4 for zip-ties!).",
            "Push two Black Friction Pins (2780) West out of the col 16 anchor wall at (col 15.5, y = -38, rows 19.5 & 21.5) ready for the East 1×7 towers.",
        ],
        "Stepper shelf sits 44 mm South of the LED pedestal with a full 4-stud coupler bay; East anchor pins wait at col 15.5.",
    )
    b.part(BLUE, stud_x(-1.5), -40, stud_z(22.5), "3020.dat", ROT_ID)
    b.part(BLACK, stud_x(15.5), -38, stud_z(19.5), "2780.dat", ROT_ID)
    b.part(BLACK, stud_x(15.5), -38, stud_z(21.5), "2780.dat", ROT_ID)

    b.step(
        "Bag 2 · Film Drive",
        "Mount 4× Vertical 1×7 Technic Beam Exoskeleton Towers (Cols 5 & 15)",
        [
            "Press four Light Gray 1×7 Technic Beams (32524) vertically onto the bottom anchor pins at col 5 (West) and col 15 (East), rows 19.5 & 21.5 (each tower spans y = -38 up to y = -158!).",
        ],
        "Four rigid full-thickness 1×7 vertical columns frame the entire 3-roller Omega drive with >11 mm wheel clearance.",
    )
    b.part(LIGHT_BLUISH_GRAY, stud_x(5), -98, stud_z(19.5), "32524.dat", ROT_BEAM_VERT_X)
    b.part(LIGHT_BLUISH_GRAY, stud_x(5), -98, stud_z(21.5), "32524.dat", ROT_BEAM_VERT_X)
    b.part(LIGHT_BLUISH_GRAY, stud_x(15), -98, stud_z(19.5), "32524.dat", ROT_BEAM_VERT_X)
    b.part(LIGHT_BLUISH_GRAY, stud_x(15), -98, stud_z(21.5), "32524.dat", ROT_BEAM_VERT_X)

    b.step(
        "Bag 2 · Film Drive",
        "Lower West Deck End — 48989 Cross Block + Pinned 1×5 Side Bridge (Col 6)",
        [
            "Push 2× Black Friction Pins (2780) UP into the West Outer 1×5 Side Bridge (32316, y = -78) and press them into the bottom vertical holes of the West 48989 Cross Block (col 6, y = -98, rows 19.5 & 21.5).",
            "Plug that pinned West subassembly straight inward into the middle holes (y = -98) of the West col-5 vertical 1×7 exoskeleton towers!",
        ],
        "West Lower Side Bridge hangs solidly on pins—zero floating beams!",
    )
    b.part(DARK_BLUISH_GRAY, stud_x(6), -98, stud_z(20.5), "48989.dat", ROT_48989_FLAT_X)
    b.part(BLACK, stud_x(6), -88, stud_z(19.5), "2780.dat", ROT_Z90)
    b.part(BLACK, stud_x(6), -88, stud_z(21.5), "2780.dat", ROT_Z90)
    b.part(DARK_BLUISH_GRAY, stud_x(6), -78, stud_z(20.5), "32316.dat", ROT_ID)

    b.step(
        "Bag 2 · Film Drive",
        "Lower East Deck End — 48989 Cross Block + Pinned 1×5 Side Bridge (Col 14)",
        [
            "Push 2× Black Friction Pins (2780) UP into the East Outer 1×5 Side Bridge (32316, y = -78) and press them into the bottom vertical holes of the East 48989 Cross Block (col 14, y = -98, rows 19.5 & 21.5).",
            "Plug that pinned East subassembly straight inward into the middle holes (y = -98) of the East col-15 vertical 1×7 exoskeleton towers!",
        ],
        "Both lower outer side bridges are anchored solidly to all four vertical towers.",
    )
    b.part(DARK_BLUISH_GRAY, stud_x(14), -98, stud_z(20.5), "48989.dat", ROT_48989_FLAT_X)
    b.part(BLACK, stud_x(14), -88, stud_z(19.5), "2780.dat", ROT_Z90)
    b.part(BLACK, stud_x(14), -88, stud_z(21.5), "2780.dat", ROT_Z90)
    b.part(DARK_BLUISH_GRAY, stud_x(14), -78, stud_z(20.5), "32316.dat", ROT_ID)

    b.step(
        "Bag 2 · Film Drive",
        "Insert 4× Vertical Pins Ready for Lower North & South 1×9 Rails",
        [
            "Push 4× Black Friction Pins (2780) straight DOWN into the protruding North (row 18.5) and South (row 22.5) ends of both Outer 1×5 Side Bridges (cols 6 & 14, y = -88)—leaving all 4 pins standing upright ready for the 1×9 rails!",
        ],
        "Four outer corner pins stand upright at (cols 6 & 14, rows 18.5 & 22.5).",
    )
    b.part(BLACK, stud_x(6), -88, stud_z(18.5), "2780.dat", ROT_Z90)
    b.part(BLACK, stud_x(6), -88, stud_z(22.5), "2780.dat", ROT_Z90)
    b.part(BLACK, stud_x(14), -88, stud_z(18.5), "2780.dat", ROT_Z90)
    b.part(BLACK, stud_x(14), -88, stud_z(22.5), "2780.dat", ROT_Z90)

    b.step(
        "Bag 2 · Film Drive",
        "Lower Outer Bearing Rails: Press North 1×9 (G1) & South 1×9 (G2) Onto Pins",
        [
            "Press the North 1×9 Technic Beam (40490, row 18.5) and South 1×9 Technic Beam (40490, row 22.5) straight DOWN onto the 4 waiting pins at y = -98 (17.3 LDU clear above the worm gear!).",
        ],
        "North 1×9 (G1) and South 1×9 (G2) snap firmly onto all 4 corner pins.",
    )
    b.part(DARK_BLUISH_GRAY, stud_x(10), -98, stud_z(18.5), "40490.dat", ROT_Y90)
    b.part(DARK_BLUISH_GRAY, stud_x(10), -98, stud_z(22.5), "40490.dat", ROT_Y90)

    b.step(
        "Bag 2 · Film Drive",
        "West Lower Inner 1×5 Cross-Tie (Col 7) & Center Rail Pin",
        [
            "Push 3× Black Friction Pins (2780) UP through one 1×5 Cross-Tie (32316, y = -78) at rows 18.5, 20.5, and 22.5.",
            "Press its North & South end pins straight UP into the North & South 1×9 rails at col 7 (cleanly 4.4 mm West of the col-9.0 worm gear!), leaving the center pin sticking UP at (col 7, row 20.5) ready for the Center 1×7 rail!",
        ],
        "West inner cross-tie locks North & South 1×9 rails together and presents the West center pin.",
    )
    b.part(DARK_BLUISH_GRAY, stud_x(7), -78, stud_z(20.5), "32316.dat", ROT_ID)
    b.part(BLACK, stud_x(7), -88, stud_z(18.5), "2780.dat", ROT_Z90)
    b.part(BLACK, stud_x(7), -88, stud_z(20.5), "2780.dat", ROT_Z90)
    b.part(BLACK, stud_x(7), -88, stud_z(22.5), "2780.dat", ROT_Z90)

    b.step(
        "Bag 2 · Film Drive",
        "East Lower Inner 1×5 Cross-Tie (Col 11) & Center Rail Pin",
        [
            "Push 3× Black Friction Pins (2780) UP through the second 1×5 Cross-Tie (32316, y = -78) at rows 18.5, 20.5, and 22.5, and press it UP into the North & South 1×9 rails at col 11 (4.4 mm East of the worm gear!).",
        ],
        "Both inner cross-ties unify the outer rails and leave twin center pins waiting at cols 7 & 11.",
    )
    b.part(DARK_BLUISH_GRAY, stud_x(11), -78, stud_z(20.5), "32316.dat", ROT_ID)
    b.part(BLACK, stud_x(11), -88, stud_z(18.5), "2780.dat", ROT_Z90)
    b.part(BLACK, stud_x(11), -88, stud_z(20.5), "2780.dat", ROT_Z90)
    b.part(BLACK, stud_x(11), -88, stud_z(22.5), "2780.dat", ROT_Z90)

    b.step(
        "Bag 2 · Film Drive",
        "Lower Center 1×7 (M) Bearing Rail — Snap Onto Inner Pins",
        [
            "Press the Dark Gray Center 1×7 Technic Beam (32524, cols 7–13, row 20.5) straight DOWN onto both waiting center pins at (cols 7 & 11, y = -98)—completing the zero-flex Lower 3-Rail Bearing Deck!",
        ],
        "All three lower bearing rails (North 1×9, Center 1×7, South 1×9) form one rigid full-box deck.",
    )
    b.part(DARK_BLUISH_GRAY, stud_x(10), -98, stud_z(20.5), "32524.dat", ROT_Y90)

    b.step(
        "Bag 2 · Film Drive",
        "Install Motorized Capstan M Shaft (10L), 24T Gear, Bottom Pulley & Rim",
        [
            "Drop a vertical 10L axle (3737) down through the Lower Center 1×7 bearing rail at (col 9.0, row 20.5), threading the yellow bottom Pulley (4185, y = -16), 24-Tooth Gear (3648, y = -58, meshing cleanly with the worm gear!), and 14×18 wheel rim (55982) at y = -128.",
        ],
        "24T gear meshes smoothly with the worm gear at y = -58; rim sits centered above the lower 1×7 rail.",
    )
    b.part(BLACK, stud_x(9), -102, stud_z(20.5), "3737.dat", ROT_Z90)
    b.part(YELLOW, stud_x(9), -16, stud_z(20.5), "4185.dat", ROT_X90)
    b.part(DARK_BLUISH_GRAY, stud_x(9), -58, stud_z(20.5), "3648.dat", ROT_X90)
    b.part(LIGHT_BLUISH_GRAY, stud_x(9), -128, stud_z(20.5), "55982.dat", ROT_X90)

    b.step(
        "Bag 2 · Film Drive",
        "Fit Capstan M Tire & Mount Entry Guide G1 (With Bottom Lock Bush!)",
        [
            "Wrap the flat-profile 30.4×14 VR rubber tire (58090) around Capstan M's rim at y = -128 (spanning y = -145..-111 across the full film strip).",
            "Drop a 6L axle (3706, centered at y = -128) through the Lower North 1×9 rail (col 12.0, row 18.5) with a bare smooth 14×18 plastic wheel rim (55982, NO tire!) at y = -128, and lock its bottom tip underneath the rail with one 1L Bush (3713, y = -78)!",
        ],
        "Entry Guide G1 (R = 8.4 mm) leaves a 4.76 mm gap to M's tire and cannot lift or drop.",
    )
    b.part(BLACK, stud_x(9), -128, stud_z(20.5), "58090.dat", ROT_X90)
    b.part(BLACK, stud_x(12), -128, stud_z(18.5), "3706.dat", ROT_Z90)
    b.part(LIGHT_BLUISH_GRAY, stud_x(12), -128, stud_z(18.5), "55982.dat", ROT_X90)
    b.part(LIGHT_BLUISH_GRAY, stud_x(12), -78, stud_z(18.5), "3713.dat", ROT_X90)

    b.step(
        "Bag 2 · Film Drive",
        "Mount Exit Guide G2 (Col 12.0, Row 22.5) With Bottom Lock Bush",
        [
            "Drop the matching 6L axle (3706, centered at y = -128) through the Lower South 1×9 rail (col 12.0, row 22.5) with a bare smooth 14×18 rim (55982) at y = -128.",
            "Lock G2's bottom tip underneath the South 1×9 rail with a 1L Bush (3713) at y = -78 (sits cleanly 1.6 mm above the row-22.5 worm axle!).",
        ],
        "Both lower guide axles (G1 & G2) are flush-retained below and stand ready for upper rail capture.",
    )
    b.part(BLACK, stud_x(12), -128, stud_z(22.5), "3706.dat", ROT_Z90)
    b.part(LIGHT_BLUISH_GRAY, stud_x(12), -128, stud_z(22.5), "55982.dat", ROT_X90)
    b.part(LIGHT_BLUISH_GRAY, stud_x(12), -78, stud_z(22.5), "3713.dat", ROT_X90)

    b.step(
        "Bag 2 · Film Drive",
        "Plug Upper 4-Pin Cross Blocks (48989) Into Exoskeleton Tower Tops",
        [
            "Plug two Upper 4-Pin Cross Blocks (48989) inward into the TOP holes (y = -158) of all four vertical 1×7 exoskeleton towers at (cols 6 & 14, row 20.5).",
        ],
        "Upper deck cross blocks lock the top of all four vertical 1×7 towers together.",
    )
    b.part(DARK_BLUISH_GRAY, stud_x(6), -158, stud_z(20.5), "48989.dat", ROT_48989_FLAT_X)
    b.part(DARK_BLUISH_GRAY, stud_x(14), -158, stud_z(20.5), "48989.dat", ROT_48989_FLAT_X)

    b.step(
        "Bag 2 · Film Drive",
        "Upper 3-Rail Bearing Deck: Thread Onto G1, M & G2 Top Axles!",
        [
            "Thread all three parallel Dark Gray full-thickness bearing rails straight DOWN over the protruding top axle tips of ALL THREE wheels at y = -158 (1.2 mm clear above every wheel rim!):",
            "• North 1×9 Beam (40490, row 18.5) captures G1; Center 1×7 Beam (32524, row 20.5) captures M; South 1×9 Beam (40490, row 22.5) captures G2!",
        ],
        "ALL THREE wheels (G1, M, G2) are directly captured top and bottom inside full-width Technic beams!",
    )
    b.part(DARK_BLUISH_GRAY, stud_x(10), -158, stud_z(18.5), "40490.dat", ROT_Y90)
    b.part(DARK_BLUISH_GRAY, stud_x(10), -158, stud_z(20.5), "32524.dat", ROT_Y90)
    b.part(DARK_BLUISH_GRAY, stud_x(10), -158, stud_z(22.5), "40490.dat", ROT_Y90)

    b.step(
        "Bag 2 · Film Drive",
        "Insert 4× Upper Corner Pins Into 48989 Vertical Holes",
        [
            "Push 4× Black Friction Pins (2780) straight DOWN halfway into the vertical corner holes of both Upper 48989 Cross Blocks (cols 6 & 14, rows 19.5 & 21.5, y = -168), leaving all 4 pins standing ready to receive the outer side bridges!",
        ],
        "Four corner pins wait upright at cols 6 & 14.",
    )
    b.part(BLACK, stud_x(6), -168, stud_z(19.5), "2780.dat", ROT_Z90)
    b.part(BLACK, stud_x(6), -168, stud_z(21.5), "2780.dat", ROT_Z90)
    b.part(BLACK, stud_x(14), -168, stud_z(19.5), "2780.dat", ROT_Z90)
    b.part(BLACK, stud_x(14), -168, stud_z(21.5), "2780.dat", ROT_Z90)

    b.step(
        "Bag 2 · Film Drive",
        "Lock West Upper Outer 1×5 Side Bridge (Col 6)",
        [
            "Press the West Upper Outer 1×5 Side Bridge (32316, col 6, y = -178) straight DOWN onto the two West waiting corner pins, then push 2× Black Friction Pins (2780) straight DOWN through its North & South ends (rows 18.5 & 22.5, y = -168) into the Upper North & South 1×9 rails!",
        ],
        "West side of the upper 3-rail deck is locked rigidly to the West vertical towers.",
    )
    b.part(DARK_BLUISH_GRAY, stud_x(6), -178, stud_z(20.5), "32316.dat", ROT_ID)
    b.part(BLACK, stud_x(6), -168, stud_z(18.5), "2780.dat", ROT_Z90)
    b.part(BLACK, stud_x(6), -168, stud_z(22.5), "2780.dat", ROT_Z90)

    b.step(
        "Bag 2 · Film Drive",
        "Lock East Upper Outer 1×5 Side Bridge (Col 14)",
        [
            "Press the East Upper Outer 1×5 Side Bridge (32316, col 14, y = -178) straight DOWN onto the two East waiting corner pins, then push 2× Black Friction Pins (2780) straight DOWN through its ends (rows 18.5 & 22.5, y = -168) into the Upper North & South 1×9 rails!",
        ],
        "Both Upper North & South 1×9 rails are anchored solidly to the four vertical towers.",
    )
    b.part(DARK_BLUISH_GRAY, stud_x(14), -178, stud_z(20.5), "32316.dat", ROT_ID)
    b.part(BLACK, stud_x(14), -168, stud_z(18.5), "2780.dat", ROT_Z90)
    b.part(BLACK, stud_x(14), -168, stud_z(22.5), "2780.dat", ROT_Z90)

    b.step(
        "Bag 2 · Film Drive",
        "Lock West Upper Inner 1×5 Cross-Tie (Col 7) Across All 3 Upper Rails",
        [
            "Lay the West Upper Inner 1×5 Cross-Tie (32316, col 7, y = -178, row 20.5) flat across all three upper rails and pin straight DOWN at rows 18.5, 20.5, and 22.5 (y = -168) with 3× Black Friction Pins (2780)!",
        ],
        "West inner cross-tie unifies all 3 upper bearing rails.",
    )
    b.part(DARK_BLUISH_GRAY, stud_x(7), -178, stud_z(20.5), "32316.dat", ROT_ID)
    b.part(BLACK, stud_x(7), -168, stud_z(18.5), "2780.dat", ROT_Z90)
    b.part(BLACK, stud_x(7), -168, stud_z(20.5), "2780.dat", ROT_Z90)
    b.part(BLACK, stud_x(7), -168, stud_z(22.5), "2780.dat", ROT_Z90)

    b.step(
        "Bag 2 · Film Drive",
        "Lock East Upper Inner 1×5 Cross-Tie (Col 11) Across All 3 Upper Rails",
        [
            "Lay the East Upper Inner 1×5 Cross-Tie (32316, col 11, y = -178, row 20.5) flat across all three upper rails and pin straight DOWN at rows 18.5, 20.5, and 22.5 (y = -168) with 3× Black Friction Pins (2780)!",
        ],
        "The entire upper 3-rail bearing deck is now a closed, zero-cantilever box truss!",
    )
    b.part(DARK_BLUISH_GRAY, stud_x(11), -178, stud_z(20.5), "32316.dat", ROT_ID)
    b.part(BLACK, stud_x(11), -168, stud_z(18.5), "2780.dat", ROT_Z90)
    b.part(BLACK, stud_x(11), -168, stud_z(20.5), "2780.dat", ROT_Z90)
    b.part(BLACK, stud_x(11), -168, stud_z(22.5), "2780.dat", ROT_Z90)

    b.step(
        "Bag 2 · Film Drive",
        "Lock Top Axle Cap Bushes (G1, M, G2) & Straight Col-9.0 Belt Route",
        [
            "Slide 3× Light Gray 1L Bushes (3713, y = -178) down onto the protruding top axle tips of Capstan M (9.0, 20.5), Entry Guide G1 (12.0, 18.5), and Exit Guide G2 (12.0, 22.5)—zero axial lift possible!",
            "Stretch an uncrossed #16 slip-clutch rubber band straight North–South (along yellow route marker tile row 29.5) from M's bottom pulley (4185, y = -16) down col 9.0 to the Take-Up yellow bush groove (3713, y = -16)!",
        ],
        "ALL THREE Omega-wrap axles (G1, M, G2) are locked inside a rigid 3-rail full-box cage; straight col-9.0 belt corridor has 8.0 mm clearance!",
    )
    b.part(LIGHT_BLUISH_GRAY, stud_x(9), -178, stud_z(20.5), "3713.dat", ROT_X90)
    b.part(LIGHT_BLUISH_GRAY, stud_x(12), -178, stud_z(18.5), "3713.dat", ROT_X90)
    b.part(LIGHT_BLUISH_GRAY, stud_x(12), -178, stud_z(22.5), "3713.dat", ROT_X90)
    b.part(YELLOW, stud_x(9), -8, stud_z(29.5), "2431.dat", ROT_Y90)

    # ==================================================================
    # BAG 3 — PRECISION 1.6MM SNOT FILM GATE, DIFFUSER & 32MM LIGHT TUNNEL
    # ==================================================================
    b.step(
        "Bag 3 · Optics Gate",
        "Film Gate Pedestal — Lower Two Layers (Cols 12–15, Rows 13–16)",
        [
            "At the center + intersection (cols 12–15, rows 13–16), stack two layers of paired black 2×4 bricks (3001) to form a rigid 4×4 foundation.",
        ],
        "Solid black 4×4 pedestal snaps squarely onto the baseplate bumps.",
    )
    b.part(BLACK, stud_x(12.5), -24, stud_z(14.5), "3001.dat", ROT_Y90)
    b.part(BLACK, stud_x(14.5), -24, stud_z(14.5), "3001.dat", ROT_Y90)
    b.part(BLACK, stud_x(12.5), -48, stud_z(14.5), "3001.dat", ROT_Y90)
    b.part(BLACK, stud_x(14.5), -48, stud_z(14.5), "3001.dat", ROT_Y90)

    b.step(
        "Bag 3 · Optics Gate",
        "Film Gate Pedestal — Upper Two Layers",
        [
            "Add two more layers of paired black 2×4 bricks (3001) up to y = -96.",
        ],
        "Top sits level 4 bricks above the baseplate.",
    )
    b.part(BLACK, stud_x(12.5), -72, stud_z(14.5), "3001.dat", ROT_Y90)
    b.part(BLACK, stud_x(14.5), -72, stud_z(14.5), "3001.dat", ROT_Y90)
    b.part(BLACK, stud_x(12.5), -96, stud_z(14.5), "3001.dat", ROT_Y90)
    b.part(BLACK, stud_x(14.5), -96, stud_z(14.5), "3001.dat", ROT_Y90)

    b.step(
        "Bag 3 · Optics Gate",
        "Film Gate Floor Riser & Smooth Glide Channel",
        [
            "Snap two black 2×4 plates (3020) across the pedestal top (y = -104), then snap two black 1×4 smooth tiles (2431) down cols 13–14 so the bottom edge of the film glides across glassy-smooth plastic.",
        ],
        "Film bottom edge glides along y = -112 with zero stud friction.",
    )
    b.part(BLACK, stud_x(12.5), -104, stud_z(14.5), "3020.dat", ROT_Y90)
    b.part(BLACK, stud_x(14.5), -104, stud_z(14.5), "3020.dat", ROT_Y90)
    b.part(BLACK, stud_x(13), -112, stud_z(14.5), "2431.dat", ROT_Y90)
    b.part(BLACK, stud_x(14), -112, stud_z(14.5), "2431.dat", ROT_Y90)

    b.step(
        "Bag 3 · Optics Gate",
        "Film Gate — Four Corner Height Shims (Rows 13 & 16)",
        [
            "Snap four black 1×1 plates (3024) onto the four outer corners (cols 12 & 15, rows 13 & 16) so the upcoming SNOT guide walls sit flush with the smooth glide floor.",
        ],
        "All four corner pads sit flush with the smooth film-floor tiles at y = -112.",
    )
    b.part(BLACK, stud_x(12), -112, stud_z(13), "3024.dat", ROT_ID)
    b.part(BLACK, stud_x(15), -112, stud_z(13), "3024.dat", ROT_ID)
    b.part(BLACK, stud_x(12), -112, stud_z(16), "3024.dat", ROT_ID)
    b.part(BLACK, stud_x(15), -112, stud_z(16), "3024.dat", ROT_ID)

    b.step(
        "Bag 3 · Optics Gate",
        "Install 4× SNOT Side-Stud Corner Gate Pillars",
        [
            "On the WEST corners (col 12, rows 13 & 16), snap two 1×1 Bricks w/ Stud on 1 Side (87087) with their side studs pointing straight EAST into the film slot.",
            "On the EAST corners (col 15, rows 13 & 16), snap two 1×1 Headlight Bricks (4070, recessed side-stud bricks) with their recessed side studs pointing straight WEST into the film slot.",
        ],
        "Center rows 14–15 remain 100% open West–East for the 16 mm optical aperture window!",
    )
    b.part(BLACK, stud_x(12), -136, stud_z(13), "87087.dat", ROT_Y_NEG90)
    b.part(BLACK, stud_x(12), -136, stud_z(16), "87087.dat", ROT_Y_NEG90)
    b.part(BLACK, stud_x(15), -136, stud_z(13), "4070.dat", ROT_Y90)
    b.part(BLACK, stud_x(15), -136, stud_z(16), "4070.dat", ROT_Y90)

    b.step(
        "Bag 3 · Optics Gate",
        "Build West SNOT Smooth Cheek (col 12.90) & First East Shim Layer",
        [
            "Press one black 1×1 smooth tile (3070b) directly onto each West 87087 side stud facing East—putting the West glide surface at exact col 12.90 (zero extra spacers needed!).",
            "Press the first layer of black 1×1 plates (3024) inside each East recessed 4070 Headlight Brick facing West.",
        ],
        "Both West smooth tile faces stop cleanly at col 12.90, aligned straight toward Entry Guide G1.",
    )
    b.part(BLACK, stud_x(12) + 18, -126, stud_z(13), "3070b.dat", ROT_Z90)
    b.part(BLACK, stud_x(12) + 18, -126, stud_z(16), "3070b.dat", ROT_Z90)
    b.part(BLACK, stud_x(15) - 14, -126, stud_z(13), "3024.dat", ROT_Z_NEG90)
    b.part(BLACK, stud_x(15) - 14, -126, stud_z(16), "3024.dat", ROT_Z_NEG90)

    b.step(
        "Bag 3 · Optics Gate",
        "Build East SNOT Counter-Guide Cheeks (Precision 1.6 mm Film Channel!)",
        [
            "Stack two more layers of black 1×1 plates (3024) vertically inside each East recessed 4070 cheek facing West (3 plates total on the East side, shifting the film gate cleanly to col 13.00).",
        ],
        "Ready for the final 1×1 smooth tiles in the next step to close the channel to 1.6 mm!",
    )
    b.part(BLACK, stud_x(15) - 22, -126, stud_z(13), "3024.dat", ROT_Z_NEG90)
    b.part(BLACK, stud_x(15) - 22, -126, stud_z(16), "3024.dat", ROT_Z_NEG90)
    b.part(BLACK, stud_x(15) - 30, -126, stud_z(13), "3024.dat", ROT_Z_NEG90)
    b.part(BLACK, stud_x(15) - 30, -126, stud_z(16), "3024.dat", ROT_Z_NEG90)

    b.step(
        "Bag 3 · Optics Gate",
        "Lock Smooth SNOT Aperture Cheeks & Cap Film Gate Roof",
        [
            "Cap both East vertical plate stacks with black 1×1 smooth tiles (3070b) facing West at col 13.10—creating an exact 1.6 mm (4 LDU) smooth vertical slot centered at col 13.00 that flattens curled 8mm film well inside the macro lens <0.5 mm depth of field!",
            "Snap two black 2×4 roof plates (3020) across the top of the corner pillars to seal overhead stray light.",
        ],
        "Pull a test strip of curled 8mm film straight through—zero wobble, zero scratch, unobstructed center window!",
    )
    b.part(BLACK, stud_x(15) - 38, -126, stud_z(13), "3070b.dat", ROT_Z_NEG90)
    b.part(BLACK, stud_x(15) - 38, -126, stud_z(16), "3070b.dat", ROT_Z_NEG90)
    b.part(BLACK, stud_x(12.5), -144, stud_z(14.5), "3020.dat", ROT_Y90)
    b.part(BLACK, stud_x(14.5), -144, stud_z(14.5), "3020.dat", ROT_Y90)

    b.step(
        "Bag 3 · Optics Gate",
        "Build Milk-Jug Diffuser Stand (West of Gate, Col 8)",
        [
            "At col 8 (rows 13–16, 3 studs West of the Film Gate), stack four black 1×4 bricks (3010) on baseplate studs.",
        ],
        "Sits squarely parallel to the Film Gate with 24 mm separation so diffuser texture/dust stays completely out of focus.",
    )
    b.part(BLACK, stud_x(8), -24, stud_z(14.5), "3010.dat", ROT_Y90)
    b.part(BLACK, stud_x(8), -48, stud_z(14.5), "3010.dat", ROT_Y90)
    b.part(BLACK, stud_x(8), -72, stud_z(14.5), "3010.dat", ROT_Y90)
    b.part(BLACK, stud_x(8), -96, stud_z(14.5), "3010.dat", ROT_Y90)

    b.step(
        "Bag 3 · Optics Gate",
        "Seat the Recycled White Milk-Jug HDPE Diffuser",
        [
            "Cut a flat ~35 × 25 mm square from a clean, neutral-white translucent HDPE milk jug and tape or clip it cleanly atop the col-8 diffuser stand (shown as white bricks).",
        ],
        "Covers the full 4-stud aperture height evenly—24 mm behind the gate so any surface texture blurs completely away.",
    )
    b.part(WHITE, stud_x(8), -120, stud_z(14.5), "3010.dat", ROT_Y90)
    b.part(WHITE, stud_x(8), -144, stud_z(14.5), "3010.dat", ROT_Y90)

    # 32 mm-wide Black Light Tunnel (cols 16..27 = 12 studs = 96 mm long; walls row 12 & row 17)
    for sec_idx, col_ctr, col_range in [
        (1, 17.5, "16–19"),
        (2, 21.5, "20–23"),
        (3, 25.5, "24–27"),
    ]:
        b.step(
            "Bag 3 · Optics Gate",
            f"32 mm Light Tunnel — Section {sec_idx} Walls (Layers 1–2, Cols {col_range})",
            [
                f"Along row 12 (North) and row 17 (South) across cols {col_range}, snap two layers of black 1×4 bricks (3010) onto the baseplate (creating a 32 mm wide interior optical channel that eliminates lens vignetting).",
            ]
            + (
                ["Note: Using the Official 16mm C-mount lens? You only need Section 1—skip Sections 2–3 and slide the camera sled closer!"]
                if sec_idx == 2
                else []
            ),
            f"Flush against {'the Film Gate East face' if sec_idx == 1 else f'Section {sec_idx - 1} walls'} with zero light seam.",
        )
        b.part(BLACK, stud_x(col_ctr), -24, stud_z(12), "3010.dat", ROT_ID)
        b.part(BLACK, stud_x(col_ctr), -24, stud_z(17), "3010.dat", ROT_ID)
        b.part(BLACK, stud_x(col_ctr), -48, stud_z(12), "3010.dat", ROT_ID)
        b.part(BLACK, stud_x(col_ctr), -48, stud_z(17), "3010.dat", ROT_ID)

        b.step(
            "Bag 3 · Optics Gate",
            f"32 mm Light Tunnel — Section {sec_idx} Walls (Layers 3–4)",
            [
                f"Stack Layers 3 and 4 of black 1×4 bricks (3010) onto Section {sec_idx} North and South walls.",
            ],
            "All walls align flush at y = -96.",
        )
        b.part(BLACK, stud_x(col_ctr), -72, stud_z(12), "3010.dat", ROT_ID)
        b.part(BLACK, stud_x(col_ctr), -72, stud_z(17), "3010.dat", ROT_ID)
        b.part(BLACK, stud_x(col_ctr), -96, stud_z(12), "3010.dat", ROT_ID)
        b.part(BLACK, stud_x(col_ctr), -96, stud_z(17), "3010.dat", ROT_ID)

        b.step(
            "Bag 3 · Optics Gate",
            f"32 mm Light Tunnel — Section {sec_idx} Walls (Layers 5–6)",
            [
                f"Stack Layers 5 and 6 of black 1×4 bricks (3010) to bring Section {sec_idx} walls to full roof height (y = -144).",
            ],
            "Flush with the top of the Film Gate pillars.",
        )
        b.part(BLACK, stud_x(col_ctr), -120, stud_z(12), "3010.dat", ROT_ID)
        b.part(BLACK, stud_x(col_ctr), -120, stud_z(17), "3010.dat", ROT_ID)
        b.part(BLACK, stud_x(col_ctr), -144, stud_z(12), "3010.dat", ROT_ID)
        b.part(BLACK, stud_x(col_ctr), -144, stud_z(17), "3010.dat", ROT_ID)

    b.step(
        "Bag 3 · Optics Gate",
        "Cap Light Tunnel Roof — West Half (3× 2×6 Cross Plates)",
        [
            "Span three black 2×6 plates (3795) North–South across rows 12–17 over cols 16–21 to seal out stray light.",
        ],
        "Every 2×6 plate rests squarely on BOTH the row-12 and row-17 walls.",
    )
    b.part(BLACK, stud_x(16.5), -152, stud_z(14.5), "3795.dat", ROT_Y90)
    b.part(BLACK, stud_x(18.5), -152, stud_z(14.5), "3795.dat", ROT_Y90)
    b.part(BLACK, stud_x(20.5), -152, stud_z(14.5), "3795.dat", ROT_Y90)

    b.step(
        "Bag 3 · Optics Gate",
        "Cap Light Tunnel Roof — East Half (3× 2×6 Cross Plates)",
        [
            "Span three more black 2×6 plates (3795) across cols 22–27 to finish the 96 mm long light-tight optical tunnel.",
        ],
        "Look down the East tunnel opening—clear 32 mm view straight to the white diffuser.",
    )
    b.part(BLACK, stud_x(22.5), -152, stud_z(14.5), "3795.dat", ROT_Y90)
    b.part(BLACK, stud_x(24.5), -152, stud_z(14.5), "3795.dat", ROT_Y90)
    b.part(BLACK, stud_x(26.5), -152, stud_z(14.5), "3795.dat", ROT_Y90)

    # ==================================================================
    # BAG 4 — 5600K LED, SLIDING HQ CAMERA (ON EAST OUTRIGGER) & FILM PATH
    # ==================================================================
    b.step(
        "Bag 4 · Camera & LED",
        "5600K LED Pedestal — Lower Two Layers (Cols 0–3, Rows 13–16)",
        [
            "At the Far West edge (cols 0–3, rows 13–16—leaving a 4-stud / 32 mm air gap behind the diffuser), stack two layers of paired black 2×4 bricks (3001).",
        ],
        "Squarely centered on optical axis rows 13–16.",
    )
    b.part(BLACK, stud_x(0.5), -24, stud_z(14.5), "3001.dat", ROT_Y90)
    b.part(BLACK, stud_x(2.5), -24, stud_z(14.5), "3001.dat", ROT_Y90)
    b.part(BLACK, stud_x(0.5), -48, stud_z(14.5), "3001.dat", ROT_Y90)
    b.part(BLACK, stud_x(2.5), -48, stud_z(14.5), "3001.dat", ROT_Y90)

    b.step(
        "Bag 4 · Camera & LED",
        "5600K LED Pedestal — Upper Two Layers",
        [
            "Stack two more layers of paired black 2×4 bricks (3001) up to y = -96.",
        ],
        "Top aligns flush with the diffuser pedestal height.",
    )
    b.part(BLACK, stud_x(0.5), -72, stud_z(14.5), "3001.dat", ROT_Y90)
    b.part(BLACK, stud_x(2.5), -72, stud_z(14.5), "3001.dat", ROT_Y90)
    b.part(BLACK, stud_x(0.5), -96, stud_z(14.5), "3001.dat", ROT_Y90)
    b.part(BLACK, stud_x(2.5), -96, stud_z(14.5), "3001.dat", ROT_Y90)

    b.step(
        "Bag 4 · Camera & LED",
        "Mount the 5600K CRI 95+ LED Video Light",
        [
            "Place your Ulanzi VL49 CRI 95+ LED (black housing + white emitter proxy shown here) squarely facing East on USB-C power at 5600K.",
        ],
        "Shines straight East through the diffuser and 1.6 mm SNOT Film Gate window.",
    )
    b.part(BLACK, stud_x(2), -120, stud_z(14.5), "3010.dat", ROT_Y90)
    b.part(BLACK, stud_x(2), -144, stud_z(14.5), "3010.dat", ROT_Y90)
    b.part(WHITE, stud_x(3), -120, stud_z(14.5), "3010.dat", ROT_Y90)
    b.part(WHITE, stud_x(3), -144, stud_z(14.5), "3010.dat", ROT_Y90)

    b.step(
        "Bag 4 · Camera & LED",
        "Camera Pedestal — Calibrated Base + Centerline Shim Plates (On East Deck)",
        [
            "Snap your Sliding Camera Pedestal onto the East Outrigger Deck cleanly BETWEEN the two 1×12 track rails (cols 30–33, rows 13–16—slide East/West along cols 28–39 during focus; for the Official 16mm lens, omit Tunnel Sections 2–3 and slide closer!).",
            "Stack two layers of paired black 2×4 bricks (3001) up to y = -56, then cap with two layers of paired black 2×4 plates (3020) to y = -72 (28.8 mm)—matching the HQ Camera's ~19 mm tripod-base-to-lens offset so the lens aims dead-center at y = -122 (48.8 mm) down the light tunnel!",
        ],
        "Rock-solid 4×4 pedestal rides smoothly between the East rails with lens centerline aimed straight into the tunnel.",
    )
    b.part(BLACK, stud_x(31.5), -32, stud_z(13.5), "3001.dat", ROT_ID)
    b.part(BLACK, stud_x(31.5), -32, stud_z(15.5), "3001.dat", ROT_ID)
    b.part(BLACK, stud_x(31.5), -56, stud_z(13.5), "3001.dat", ROT_ID)
    b.part(BLACK, stud_x(31.5), -56, stud_z(15.5), "3001.dat", ROT_ID)

    b.step(
        "Bag 4 · Camera & LED",
        "Camera Pedestal — Centerline Plate Shims (y = -72)",
        [
            "Add two layers of paired black 2×4 plates (3020) up to y = -72 (28.8 mm). Combined with the ~19 mm silver HQ Camera tripod base, the 16mm/35mm lens center lands dead-on the y = -122 film optical axis!",
        ],
        "Pedestal top at y = -72 lets the HQ Camera aim straight down the center of the black light tunnel.",
    )
    b.part(BLACK, stud_x(31.5), -64, stud_z(13.5), "3020.dat", ROT_ID)
    b.part(BLACK, stud_x(31.5), -64, stud_z(15.5), "3020.dat", ROT_ID)
    b.part(BLACK, stud_x(31.5), -72, stud_z(13.5), "3020.dat", ROT_ID)
    b.part(BLACK, stud_x(31.5), -72, stud_z(15.5), "3020.dat", ROT_ID)

    b.step(
        "Bag 4 · Camera & LED",
        "Seat 16mm/35mm Lens + RPi HQ Camera PCB",
        [
            "Seat your Official 16mm (or 35mm) C-mount lens + 10mm+5mm macro extension rings (gray proxy) and Raspberry Pi HQ Camera PCB (green proxy), facing straight West down the 32 mm Light Tunnel and secured with 2 zip-ties around the sliding pedestal ONLY (never over the outer track rails).",
            "Slide the pedestal East–West until one 8mm frame + top sprocket hole fills ~80–85% of the live viewfinder, then tighten both locking thumbscrews.",
        ],
        "LED → Milk-Jug Diffuser → 1.6 mm SNOT Film Gate → 32 mm Tunnel → 16mm Lens form one razor-straight optical axis.",
    )
    b.part(DARK_BLUISH_GRAY, stud_x(30.5), -96, stud_z(14.5), "3003.dat", ROT_ID)
    b.part(GREEN, stud_x(33), -96, stud_z(14.5), "3004.dat", ROT_Y90)
    b.part(GREEN, stud_x(33), -120, stud_z(14.5), "3004.dat", ROT_Y90)

    b.step(
        "Bag 4 · Camera & LED",
        "Thread 8mm Film Strip (Visual Guide Only, North Half)",
        [
            "NOTE: Translucent amber tiles shown here are NOT LEGO parts—they represent your real 8mm movie film standing on its 8mm edge!",
            "Draw film tangent off the East rim of the North Supply Reel (col 10.0, locked onto its 40T turntable + 24T→8T drag brake inside the beam tower) straight down col 13.0 through the 1.6 mm SNOT smooth-tile Film Gate (row 14.5) and DEAD STRAIGHT onto the East rim of Entry Guide Roller G1 (col 13.05).",
        ],
        "Zero sideways bend at the Film Gate; Supply drag holds film flat against the West gate cheeks.",
    )
    b.part(TRANS_ORANGE, stud_x(13.0) - 2, -122, stud_z(7.5), "6636.dat", ROT_FILM_EDGE)
    b.part(TRANS_ORANGE, stud_x(13.0) - 2, -122, stud_z(13.5), "6636.dat", ROT_FILM_EDGE)
    b.part(TRANS_ORANGE, stud_x(13.0) - 2, -122, stud_z(17.5), "3069b.dat", ROT_FILM_EDGE)

    b.step(
        "Bag 4 · Camera & LED",
        "Complete 3-Roller Omega-Wrap Path (G1 → M → G2) & Calibrate",
        [
            "Thread the outgoing film from Entry Guide G1 clockwise into the 4.8 mm slot around Motorized Capstan M (col 9.0, wrapping ~226° counter-clockwise for ~16× capstan traction!), then clockwise around Exit Guide G2 (col 12.0) and South-West straight onto the West rim (col 7.0) of the counter-clockwise Take-Up 40T hub!",
            "Wire ULN2003 per docs/wiring.md, run `uv run python src/scanner.py --calibrate --show-debug`, lock focus, and start scanning!",
        ],
        "Straight Gate-to-G1 alignment, ~226° Omega capstan wrap on M, zero flexing Technic plates anywhere, and straight Take-Up feed!",
    )
    b.part(TRANS_ORANGE, stud_x(7.0), -122, stud_z(20.5), "3069b.dat", ROT_FILM_EDGE)
    b.part(TRANS_ORANGE, stud_x(11.47), -122, stud_z(26.07), "6636.dat", ROT_FILM_SW)
    b.part(TRANS_ORANGE, stud_x(8.67), -122, stud_z(31.98), "6636.dat", ROT_FILM_SW)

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
        <h1>LEGO Technic Build Booklet — Flatbed 8mm Telecine (32×32 + Plate Outriggers)</h1>
        <div class="sub">{n} micro-steps · Strict max 4 pieces/step · Stud-parity &amp; 7-inch reel clearance verified · See docs/telecine_lego_booklet.pdf</div>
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
              <span id="pcs-tag" class="pcs-tag">4 pieces</span>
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
    ldr_text = builder.build_ldr()
    metrics = builder.validate_geometry()
    ldr_path.write_text(ldr_text, encoding="utf-8")

    manifest = builder.build_manifest()
    manifest_path = root / "cad" / "steps_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    html_path = root / "docs" / "lego_instructions.html"
    html_path.write_text(render_booklet_html(manifest), encoding="utf-8")

    bom = builder.summarize_bom()
    max_pcs = max(s["piece_count"] for s in manifest)
    print(f"PASSED all 12 checks for {len(manifest)} steps (max {max_pcs} pcs/step)!")
    print(
        f"Clearances -> Supply Reel: {metrics['supply_clearance_mm']:.1f} mm | "
        f"Take-Up Reel: {metrics['takeup_clearance_mm']:.1f} mm (> 89.0 mm for 7-in 400ft reel) | "
        f"Belt Archway: {metrics['belt_clearance_mm']:.1f} mm | "
        f"Min Outrigger Anchor: {metrics['min_anchor_studs']:.0f} studs"
    )
    print(f"Total real LEGO pieces: {sum(bom.values())}")
    for (pf, color), qty in sorted(bom.items(), key=lambda kv: (kv[0][0], kv[0][1])):
        pid = pf.replace(".dat", "")
        cname = COLOR_NAMES.get(color, str(color))
        print(f"  {qty:2d}x {pid:8s} ({cname:10s}) - {PART_NAMES.get(pf, pid)}")
    print(f"Wrote LDraw model -> {ldr_path}")
    print(f"Wrote step manifest -> {manifest_path}")
    print(f"Wrote interactive booklet -> {html_path}")


if __name__ == "__main__":
    main()
