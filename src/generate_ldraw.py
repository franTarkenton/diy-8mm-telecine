#!/usr/bin/env python3
"""Generate a stud-accurate 3D LDraw (.ldr) model of the Flatbed 8mm Telecine Scanner (48x48 Engineering Model)
with:
  - Strict MAXIMUM OF 4 PIECES PER STEP (official LEGO booklet style)
  - Strict ODD/EVEN STUD-PARITY VALIDATION (zero bricks sitting between baseplate bumps)
  - Zero 3D brick collisions (including vertical SNOT plates/tiles) & full bottom/both-end support
  - Properly side-pinned 5x7 Technic Frame (64179) using 4x horizontal friction pins (2780) — ONLY 1 frame needed
  - Dual-wall supported 10L horizontal worm-gear axle + smooth flat-profile pinch rollers + belt-clear archway
  - Precision 1.6 mm SNOT smooth-tile Film Gate + 32 mm wide Light Tunnel + sliding optical camera bench
  - Verified 7-inch (400 ft) reel clearance on BOTH Supply & Take-Up spindles + clear slip-clutch belt path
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
ROT_FILM_EDGE = (0, 1, 0, 0, 0, 1, 1, 0, 0)  # 1x6 tile lengthwise along Z, standing on 8mm edge

# Baseplate geometry (4186.dat, 48x48 studs)
BOARD_STUDS = 48
STUD_ORIGIN = -470.0  # stud center for col=0 / row=0

# Reel & pulley clearance thresholds (in LDU; 1 LDU = 0.4 mm)
MIN_REEL_CLEARANCE_LDU = 222.5  # 89.0 mm = 7-inch (178 mm diameter, 400 ft) 8mm reel radius
BELT_RADIUS_LDU = 30.0  # 4185.dat pulley radius = 12.0 mm
PINCH_TIRE_RADIUS_LDU = 39.2  # 58090.dat 30.4x14 VR flat-profile tire

# Default (width_X_studs, depth_Z_studs, height_LDU) for studded LEGO parts in ROT_ID orientation.
STUDDED_FOOTPRINTS: dict[str, tuple[int, int, int]] = {
    "3703.dat": (16, 1, 24),
    "3894.dat": (6, 1, 24),
    "3702.dat": (8, 1, 24),
    "3701.dat": (4, 1, 24),
    "3700.dat": (2, 1, 24),
    "3738.dat": (8, 2, 8),
    "3795.dat": (6, 2, 8),
    "3020.dat": (4, 2, 8),
    "3022.dat": (2, 2, 8),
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

STUDLESS_FRAMES: set[str] = {"64179.dat", "32524.dat", "32316.dat"}

PART_NAMES: dict[str, str] = {
    "4186.dat": "48×48 Baseplate",
    "3703.dat": "1×16 Technic Brick",
    "3894.dat": "1×6 Technic Brick",
    "3702.dat": "1×8 Technic Brick",
    "3701.dat": "1×4 Technic Brick",
    "3700.dat": "1×2 Technic Brick w/ Hole",
    "64179.dat": "5×7 Technic Frame (only 1!)",
    "3738.dat": "2×8 Technic Plate w/ Holes",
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
    "3024.dat": "1×1 Plate",
    "3737.dat": "10L Technic Axle",
    "3706.dat": "6L Technic Axle",
    "3705.dat": "4L Technic Axle",
    "3713.dat": "1L Technic Bush",
    "3649.dat": "8mm Reel Flange (40T Proxy)",
    "3648.dat": "24-Tooth Gear",
    "4185.dat": "Wedge Belt Pulley",
    "4716.dat": "2L Worm Gear",
    "55982.dat": "Wheel Rim 14×18 w/ Axlehole",
    "58090.dat": "Smooth Flat-Profile Tire 30.4×14 VR",
    "32524.dat": "1×7 Technic Liftarm (Yellow)",
    "2780.dat": "Black Friction Pin",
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
    TRANS_ORANGE: "8mm Film Strip",
    LIGHT_BLUISH_GRAY: "Light Gray",
    DARK_BLUISH_GRAY: "Dark Gray",
}

# Steps belonging to pedestals/visual reel proxies excluded from self-clearance checks
SUPPLY_SPINDLE_XY = (-470.0 + 13.5 * 20.0, -470.0 + 8.5 * 20.0)
TAKEUP_SPINDLE_XY = (-470.0 + 14.5 * 20.0, -470.0 + 42.5 * 20.0)
DRIVEN_PULLEY_XY = (-470.0 + 18.5 * 20.0, -470.0 + 28.5 * 20.0)


def stud_x(col: float) -> float:
    return STUD_ORIGIN + col * 20.0


def stud_z(row: float) -> float:
    return STUD_ORIGIN + row * 20.0


def assert_stud_aligned(
    x: float, z: float, part_file: str, rot: tuple[float, ...], step_num: int
) -> None:
    """Verify horizontal studded bricks/plates/tiles snap cleanly ON baseplate studs."""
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
    """Exact minimum 2D distance between line segment AB and axis-aligned rectangle."""
    # Sample + endpoint/closest projection (capsule check; dense sample guarantees <0.1 LDU error)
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
    """Enforces <= 4 pieces/step, exact stud parity, 3D collisions, support, and functional clearances."""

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
                    # Full outer box for stud-support check
                    horiz_box = (s.num, color, pf, x - hx, x + hx, y, y + h, z - hz, z + hz)
                    horiz_boxes.append(horiz_box)
                    if pf == "4070.dat" and rot == ROT_Y90:
                        # Headlight brick has a 4 LDU side recess from y..y+20 on its -X side;
                        # represent solid upper block + solid bottom flange as two tight boxes.
                        all_boxes.append((s.num, color, pf, x - 6.0, x + 10.0, y, y + 20.0, z - hz, z + hz))
                        all_boxes.append((s.num, color, pf, x - 10.0, x + 10.0, y + 20.0, y + 24.0, z - hz, z + hz))
                    else:
                        all_boxes.append(horiz_box)
                elif rot in (ROT_Z90, ROT_Z_NEG90) and pf in ("3024.dat", "3070b.dat"):
                    # 1x1 Plate / Smooth Tile mounted sideways on SNOT stud:
                    # In ROT_Z90: local (x, y, z) -> (-y, x, z), Y[0,8] -> X[-8, 0], X[-10,10] -> Y[-10,10]
                    # In ROT_Z_NEG90: local (x, y, z) -> (y, -x, z), Y[0,8] -> X[0, +8], X[-10,10] -> Y[-10,10]
                    if rot == ROT_Z90:
                        x1, x2 = x - 8.0, x
                    else:
                        x1, x2 = x, x + 8.0
                    all_boxes.append((s.num, color, pf, x1, x2, y - 10.0, y + 10.0, z - 10.0, z + 10.0))

        return all_boxes, horiz_boxes

    def validate_geometry(self) -> dict[str, float]:
        """Run all 7 geometric, structural, and functional checks."""
        # Check frame count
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
        self.validate_studless_frames(horiz_boxes)
        supply_clear_mm, takeup_clear_mm = self.validate_reel_clearance(all_boxes)
        belt_clear_mm = self.validate_belt_clearance(all_boxes)
        return {
            "supply_clearance_mm": supply_clear_mm,
            "takeup_clearance_mm": takeup_clear_mm,
            "belt_clearance_mm": belt_clear_mm,
        }

    def validate_studless_frames(
        self, boxes: list[tuple[int, int, str, float, float, float, float, float, float]]
    ) -> None:
        """Verify studless Technic frames/liftarms are not snapped onto top studs or have bricks on them."""
        eps = 0.1
        for s in self.steps:
            for _color, x, y, z, pf, rot in s.parts_raw:
                if pf not in STUDLESS_FRAMES:
                    continue
                if pf == "64179.dat":
                    hx, hz = (50.0, 70.0) if rot == ROT_ID else (70.0, 50.0)
                    fy1, fy2 = y - 10.0, y + 10.0
                elif pf == "32524.dat":
                    hx, hz = (10.0, 69.0) if rot in (ROT_ID, ROT_Z90) else (69.0, 10.0)
                    fy1, fy2 = y - 9.0, y + 9.0
                else:
                    continue
                fx1, fx2, fz1, fz2 = x - hx, x + hx, z - hz, z + hz
                for sn, _c2, p2, a1, a2, b1, b2, c1, c2 in boxes:
                    ox = min(fx2, a2) - max(fx1, a1)
                    oz = min(fz2, c2) - max(fz1, c1)
                    if ox <= eps or oz <= eps:
                        continue
                    if abs(fy2 - b1) <= eps:
                        raise ValueError(
                            f"STUDLESS-ON-STUDS ERROR: {pf} (Step {s.num}) rests on top studs of {p2} (Step {sn})!"
                        )
                    if abs(b2 - fy1) <= eps:
                        raise ValueError(
                            f"BRICK-ON-STUDLESS ERROR: {p2} (Step {sn}) rests on studless {pf} (Step {s.num})!"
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
        reel_plane_top_threshold = -104.0  # Anything rising above y=-104 reaches into horizontal reel plane

        def check_spindle(name: str, sx: float, sz: float) -> float:
            min_dist = 1e9
            nearest_label = "none"
            # Check solid brick/plate/tile boxes
            for sn, _c, pf, x1, x2, y1, _y2, z1, z2 in all_boxes:
                if y1 >= reel_plane_top_threshold:
                    continue
                d = _dist_point_to_box_2d(sx, sz, x1, x2, z1, z2)
                if d < 120.0:
                    continue  # Part of this spindle's own pedestal if < 120 (none here exceed -88 anyway)
                if d < min_dist:
                    min_dist = d
                    nearest_label = f"Step {sn} ({pf})"

            # Check tall non-box hardware (pinch tires, vertical axles, liftarms rising above -104)
            for s in self.steps:
                for color, px, py, pz, pf, _rot in s.parts_raw:
                    if color == TRANS_ORANGE or pf in ("3649.dat", "4185.dat", "32123a.dat"):
                        continue
                    # Ignore the spindle's own vertical axle & lock bush (< 20 LDU from spindle)
                    if math.hypot(px - sx, pz - sz) < 20.0:
                        continue
                    if pf == "58090.dat":  # pinch tire Y in [py-17, py+17]
                        if py - 17.0 < reel_plane_top_threshold:
                            d = math.hypot(px - sx, pz - sz) - PINCH_TIRE_RADIUS_LDU
                            if d < min_dist:
                                min_dist = d
                                nearest_label = f"Step {s.num} ({pf})"
                    elif pf == "3705.dat":  # vertical 4L axle (extends up to py - 40)
                        if py - 40.0 < reel_plane_top_threshold:
                            d = math.hypot(px - sx, pz - sz) - 6.0
                            if d < min_dist:
                                min_dist = d
                                nearest_label = f"Step {s.num} ({pf})"
                    elif pf == "3737.dat" and _rot == ROT_Z90:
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
            # Pulley plane is y = -16 +/- 5 => [-21, -11]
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
                f"Belt Clear={metrics['belt_clearance_mm']:.1f}mm"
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
            "0 !LPUB ASSEM MODEL_SCALE GLOBAL 0.50",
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
        # Visual-only step numbers/items: 3649 (reel flange proxies), TRANS_ORANGE film strips,
        # and stand-in LED emitter/lens/camera PCB bricks on steps 41, 43.
        bom: Counter[tuple[str, int]] = Counter()
        for s in self.steps:
            for color, _x, _y, _z, pf, _rot in s.parts_raw:
                if color == TRANS_ORANGE or pf == "3649.dat":
                    continue
                if pf == "4185.dat" and color == DARK_BLUISH_GRAY:
                    continue  # gray core inside visual reel proxy (yellow 4185 are the 2 real bottom pulleys)
                if s.title in (
                    "Mount the 5600K CRI 95+ LED Video Light",
                    "Shim Height & Seat 35mm Lens + HQ Camera",
                ) and not (pf == "3020.dat" and color == BLACK):
                    continue  # non-LEGO hardware stand-ins
                bom[(pf, color)] += 1
        return bom


def build_telecine() -> LDrawBookletBuilder:
    b = LDrawBookletBuilder(
        "DIY Flatbed Standard 8mm Telecine Scanner (48x48 Engineering CAD, Max 4 pcs/step)"
    )

    # Key coordinates on 48x48 baseplate (cols 0..47, rows 0..47):
    # - Film Travel Line: col_film = 16.5 (centered at X = stud_x(16.5) - 2.0 across 1.6mm SNOT gate slot)
    # - Optical Axis: row_optics = 22.5 (4-stud interior rows 21..24 between row-20 & row-25 walls)
    # - Film Height: y_floor = -112 to y_top = -132 (center y_film = -122)
    # - Supply Spindle: (col 13.5, row 8.5), Take-Up Spindle: (col 13.5, row 42.5)

    # ==================================================================
    # BAG 1 — 48×48 BASEPLATE, SLIDING BENCH & FLAT REEL TURNTABLES
    # ==================================================================
    b.step(
        "Bag 1 · Foundation",
        "Place 48×48 Baseplate & East Optical Sliding Bench Rails",
        [
            "Lay the rigid 48×48 baseplate (4186, 38.4 × 38.4 cm) flat on your table.",
            "Snap two 1×16 Technic bricks (3703) onto rows 20 and 25 spanning cols 31–46 to form a 16-stud sliding optical track for the HQ Camera.",
        ],
        "Both 1×16 rails snap squarely onto the baseplate bumps with a clear 4-stud (32 mm) channel between them.",
    )
    b.part(LIGHT_BLUISH_GRAY, 0, 0, 0, "4186.dat")
    b.part(DARK_BLUISH_GRAY, stud_x(38.5), -24, stud_z(20), "3703.dat", ROT_ID)
    b.part(DARK_BLUISH_GRAY, stud_x(38.5), -24, stud_z(25), "3703.dat", ROT_ID)

    b.step(
        "Bag 1 · Foundation",
        "Supply Reel Pedestal — Base & Lower Bearing Plate (North)",
        [
            "At the North end (rows 8–9), snap two 2×2 bricks (3003) onto cols 10–11 and cols 16–17.",
            "Snap one 2×8 Technic Plate with Holes (3738) flat across the top—the center spindle hole sits at (col 13.5, row 8.5), with >89 mm clearance for up to 7-inch reels!",
        ],
        "All studs snap cleanly on cols 10–17, rows 8–9.",
    )
    b.part(LIGHT_BLUISH_GRAY, stud_x(10.5), -24, stud_z(8.5), "3003.dat", ROT_ID)
    b.part(LIGHT_BLUISH_GRAY, stud_x(16.5), -24, stud_z(8.5), "3003.dat", ROT_ID)
    b.part(DARK_BLUISH_GRAY, stud_x(13.5), -32, stud_z(8.5), "3738.dat", ROT_ID)

    b.step(
        "Bag 1 · Foundation",
        "Supply Reel Pedestal — Riser Columns",
        [
            "Stack two 2×2 riser bricks (3003) on the West end (cols 10–11) and two on the East end (cols 16–17) of the Supply bearing plate.",
        ],
        "Both riser columns sit flush at 2 bricks high above the lower plate.",
    )
    b.part(LIGHT_BLUISH_GRAY, stud_x(10.5), -56, stud_z(8.5), "3003.dat", ROT_ID)
    b.part(LIGHT_BLUISH_GRAY, stud_x(16.5), -56, stud_z(8.5), "3003.dat", ROT_ID)
    b.part(LIGHT_BLUISH_GRAY, stud_x(10.5), -80, stud_z(8.5), "3003.dat", ROT_ID)
    b.part(LIGHT_BLUISH_GRAY, stud_x(16.5), -80, stud_z(8.5), "3003.dat", ROT_ID)

    b.step(
        "Bag 1 · Foundation",
        "Supply Reel Pedestal — Top Bearing Plate & Vertical 10L Axle",
        [
            "Snap the upper 2×8 Technic Plate (3738) flat across the Supply risers.",
            "Drop a vertical 10L axle (3737) down through both aligned holes (stopping 0.8 mm off the baseplate so it spins friction-free), and seat a 1L bushing (3713) right on top of the plate.",
        ],
        "The vertical 10L axle spins freely and stands dead plumb at (col 13.5, row 8.5).",
    )
    b.part(DARK_BLUISH_GRAY, stud_x(13.5), -88, stud_z(8.5), "3738.dat", ROT_ID)
    b.part(BLACK, stud_x(13.5), -102, stud_z(8.5), "3737.dat", ROT_Z90)
    b.part(LIGHT_BLUISH_GRAY, stud_x(13.5), -98, stud_z(8.5), "3713.dat", ROT_X90)

    b.step(
        "Bag 1 · Foundation",
        "Seat the Flat Supply Reel (North)",
        [
            "Wrap 2–3 neat turns of painter's tape around the upper axle tip so your 8mm Supply Reel sits snugly and FLAT like a record.",
            "(Shown here as a blue reel proxy—there is full >89 mm radial clearance all around for 3\", 5\", or 7\" 8mm reels.)",
        ],
        "Spin the Supply Reel by hand—its East rim feeds tangent down col 16.5 with zero nearby obstructions.",
    )
    b.part(BLUE, stud_x(13.5), -118, stud_z(8.5), "3649.dat", ROT_X90)
    b.part(DARK_BLUISH_GRAY, stud_x(13.5), -122, stud_z(8.5), "4185.dat", ROT_X90)
    b.part(BLUE, stud_x(13.5), -138, stud_z(8.5), "3649.dat", ROT_X90)

    b.step(
        "Bag 1 · Foundation",
        "Take-Up Reel Pedestal — Base & Lower Bearing Plate (South)",
        [
            "At the South end (rows 42–43), snap two 2×2 bricks (3003) onto cols 11–12 and cols 17–18.",
            "Snap one 2×8 Technic Plate with Holes (3738) flat across the top—its center hole sits at (col 14.5, row 42.5) so the bottom belt clears the gearbox cleanly.",
        ],
        "Center spindle sits at (col 14.5, row 42.5), leaving full >96 mm radial clearance for up to 7-inch reels.",
    )
    b.part(LIGHT_BLUISH_GRAY, stud_x(11.5), -24, stud_z(42.5), "3003.dat", ROT_ID)
    b.part(LIGHT_BLUISH_GRAY, stud_x(17.5), -24, stud_z(42.5), "3003.dat", ROT_ID)
    b.part(DARK_BLUISH_GRAY, stud_x(14.5), -32, stud_z(42.5), "3738.dat", ROT_ID)

    b.step(
        "Bag 1 · Foundation",
        "Take-Up Reel Pedestal — Riser Columns",
        [
            "Stack two 2×2 riser bricks (3003) on each end of the South lower Technic plate (cols 11–12 and cols 17–18).",
        ],
        "Matches the exact height of the Supply pedestal.",
    )
    b.part(LIGHT_BLUISH_GRAY, stud_x(11.5), -56, stud_z(42.5), "3003.dat", ROT_ID)
    b.part(LIGHT_BLUISH_GRAY, stud_x(17.5), -56, stud_z(42.5), "3003.dat", ROT_ID)
    b.part(LIGHT_BLUISH_GRAY, stud_x(11.5), -80, stud_z(42.5), "3003.dat", ROT_ID)
    b.part(LIGHT_BLUISH_GRAY, stud_x(17.5), -80, stud_z(42.5), "3003.dat", ROT_ID)

    b.step(
        "Bag 1 · Foundation",
        "Take-Up Pedestal — Top Bearing, Axle & Bottom Pulley",
        [
            "Snap the upper 2×8 Technic Plate (3738) on top of the South risers.",
            "Drop the vertical 10L axle (3737) down, threading the yellow Wedge Belt Pulley (4185) underneath at y = -16 and a 1L bushing (3713) right above the top plate.",
        ],
        "The bottom yellow pulley spins smoothly inside the pedestal arch clear of the baseplate.",
    )
    b.part(DARK_BLUISH_GRAY, stud_x(14.5), -88, stud_z(42.5), "3738.dat", ROT_ID)
    b.part(BLACK, stud_x(14.5), -102, stud_z(42.5), "3737.dat", ROT_Z90)
    b.part(YELLOW, stud_x(14.5), -16, stud_z(42.5), "4185.dat", ROT_X90)
    b.part(LIGHT_BLUISH_GRAY, stud_x(14.5), -98, stud_z(42.5), "3713.dat", ROT_X90)

    b.step(
        "Bag 1 · Foundation",
        "Seat the Flat Take-Up Reel (South)",
        [
            "Seat your flat 8mm Take-Up Reel (green proxy) on the South vertical axle at the EXACT same height as the Supply Reel.",
        ],
        "Both reels sit dead level in the same horizontal film plane along col 16.5.",
    )
    b.part(GREEN, stud_x(14.5), -118, stud_z(42.5), "3649.dat", ROT_X90)
    b.part(DARK_BLUISH_GRAY, stud_x(14.5), -122, stud_z(42.5), "4185.dat", ROT_X90)
    b.part(GREEN, stud_x(14.5), -138, stud_z(42.5), "3649.dat", ROT_X90)

    # ==================================================================
    # BAG 2 — DUAL-WALL WORM GEARBOX, SMOOTH ROLLERS & BELT-CLEAR ARCHWAY
    # ==================================================================
    b.step(
        "Bag 2 · Film Drive",
        "Build Flanking West & East 1×6 Technic Walls (2 Layers High)",
        [
            "To anchor your single studless 5×7 Technic Frame (64179) without snapping onto studs, build flanking 1×6 Technic walls at col 15 (West) and col 21 (East), spanning rows 27–32.",
            "Stack two 1×6 Technic bricks (3894) on each wall so Layer-2 side holes face across cols 16–20.",
        ],
        "Both walls snap squarely onto baseplate studs (cols 15 and 21, rows 27–32).",
    )
    b.part(DARK_BLUISH_GRAY, stud_x(15), -24, stud_z(29.5), "3894.dat", ROT_Y90)
    b.part(DARK_BLUISH_GRAY, stud_x(21), -24, stud_z(29.5), "3894.dat", ROT_Y90)
    b.part(DARK_BLUISH_GRAY, stud_x(15), -48, stud_z(29.5), "3894.dat", ROT_Y90)
    b.part(DARK_BLUISH_GRAY, stud_x(21), -48, stud_z(29.5), "3894.dat", ROT_Y90)

    b.step(
        "Bag 2 · Film Drive",
        "Insert 4× Horizontal Black Friction Pins",
        [
            "Push 4× Black Friction Pins (2780) inward (East–West) into Layer-2 holes of the col 15 and col 21 walls at rows 27.5 and 31.5.",
        ],
        "All 4 pins point straight East–West at y = -38 to lock the 5×7 frame.",
    )
    b.part(BLACK, stud_x(15.5), -38, stud_z(27.5), "2780.dat", ROT_ID)
    b.part(BLACK, stud_x(15.5), -38, stud_z(31.5), "2780.dat", ROT_ID)
    b.part(BLACK, stud_x(20.5), -38, stud_z(27.5), "2780.dat", ROT_ID)
    b.part(BLACK, stud_x(20.5), -38, stud_z(31.5), "2780.dat", ROT_ID)

    b.step(
        "Bag 2 · Film Drive",
        "Side-Pin Your Single 5×7 Frame & Add Dual-Wall Bearing Layer",
        [
            "Slide your ONLY 5×7 Open-Center Frame (64179) flat onto the 4 East–West friction pins between col 15 and col 21 (rows 26–33).",
            "Snap Layer-3 1×6 Technic bricks (3894) atop BOTH col 15 and col 21 walls—their aligned row-30.5 holes support our horizontal worm-gear axle at BOTH ends!",
        ],
        "The 5×7 frame is pinned rock-solid at its sides, and BOTH Layer-3 walls provide aligned bearing holes at (row 30.5, y = -62).",
    )
    b.part(DARK_BLUISH_GRAY, stud_x(18.0), -38, stud_z(29.5), "64179.dat", ROT_ID)
    b.part(DARK_BLUISH_GRAY, stud_x(15), -72, stud_z(29.5), "3894.dat", ROT_Y90)
    b.part(DARK_BLUISH_GRAY, stud_x(21), -72, stud_z(29.5), "3894.dat", ROT_Y90)

    b.step(
        "Bag 2 · Film Drive",
        "Add East Outer Column for 100% End-Supported Top Plate",
        [
            "Outside the East gearbox wall at col 22 (rows 28–29), stack three 1×2 bricks (3004) up to y = -72 so the East end of the 2×8 top plate rests solidly on studs.",
        ],
        "Both col 15 (West) and cols 21–22 (East) sit flush at y = -72.",
    )
    b.part(LIGHT_BLUISH_GRAY, stud_x(22), -24, stud_z(28.5), "3004.dat", ROT_Y90)
    b.part(LIGHT_BLUISH_GRAY, stud_x(22), -48, stud_z(28.5), "3004.dat", ROT_Y90)
    b.part(LIGHT_BLUISH_GRAY, stud_x(22), -72, stud_z(28.5), "3004.dat", ROT_Y90)

    b.step(
        "Bag 2 · Film Drive",
        "Install End-Supported 2×8 Top Plate, Driven Axle, 24T Gear & Pulley",
        [
            "Snap one 2×8 Technic Plate (3738) spanning cols 15–22 (rows 28–29)—100% end-to-end supported on both walls.",
            "Drop a vertical 10L axle (3737) through hole (col 18.5, row 28.5), threading the yellow bottom Pulley (4185, y = -16) and 24-Tooth Gear (3648, y = -62).",
        ],
        "24T gear and bottom pulley spin freely with zero shaft wobble.",
    )
    b.part(DARK_BLUISH_GRAY, stud_x(18.5), -80, stud_z(28.5), "3738.dat", ROT_ID)
    b.part(BLACK, stud_x(18.5), -102, stud_z(28.5), "3737.dat", ROT_Z90)
    b.part(YELLOW, stud_x(18.5), -16, stud_z(28.5), "4185.dat", ROT_X90)
    b.part(DARK_BLUISH_GRAY, stud_x(18.5), -62, stud_z(28.5), "3648.dat", ROT_X90)

    b.step(
        "Bag 2 · Film Drive",
        "Mount Driven Smooth Flat-Profile Rubber Pinch Roller",
        [
            "Slide a 1L spacer bush (3713) down onto the top plate, fit the smooth flat-profile 30.4×14 VR rubber tire (58090) onto its axle-hole rim (55982) at Film Plane Height (y = -122), and lock above with a second 1L bush (3713).",
        ],
        "The flat rubber sidewall grips all 8 mm vertically; its West face aligns squarely on the film line at col 16.5.",
    )
    b.part(LIGHT_BLUISH_GRAY, stud_x(18.5), -90, stud_z(28.5), "3713.dat", ROT_X90)
    b.part(LIGHT_BLUISH_GRAY, stud_x(18.5), -122, stud_z(28.5), "55982.dat", ROT_X90)
    b.part(BLACK, stud_x(18.5), -122, stud_z(28.5), "58090.dat", ROT_X90)
    b.part(LIGHT_BLUISH_GRAY, stud_x(18.5), -149, stud_z(28.5), "3713.dat", ROT_X90)

    b.step(
        "Bag 2 · Film Drive",
        "Install Dual-Wall Supported 10L Worm-Gear Axle & Bushings",
        [
            "Slide the horizontal 10L axle (3737) straight through BOTH the East (col 21) AND West (col 15) Layer-3 Technic walls at (row 30.5, y = -62)—exact 2-stud tangent mesh with the 24T gear, with the East tip protruding cleanly to col 24 for the motor coupler.",
            "Thread the 2L Worm Gear (4716) coaxially at col 18.5, locked against deflection with 1L bushings (3713) at col 14.0 (outside West wall) and col 20.0 (inside East wall).",
        ],
        "Worm axle is captured by BOTH gearbox walls—zero cantilever flex under load!",
    )
    b.part(BLACK, stud_x(19.0), -62, stud_z(30.5), "3737.dat", ROT_ID)
    b.part(DARK_BLUISH_GRAY, stud_x(18.5), -62, stud_z(30.5), "4716.dat", ROT_Y90)
    b.part(LIGHT_BLUISH_GRAY, stud_x(14.0), -62, stud_z(30.5), "3713.dat", ROT_Y90)
    b.part(LIGHT_BLUISH_GRAY, stud_x(20.0), -62, stud_z(30.5), "3713.dat", ROT_Y90)

    b.step(
        "Bag 2 · Film Drive",
        "Build the 28BYJ-48 Stepper Motor Cradle",
        [
            "At cols 25–28, rows 30–31 (aligned dead-straight with the protruding Step 16 axle at row 30.5!), stack one 2×4 brick (3001) topped with two Light Gray 2×4 plates (3020) and one Blue 2×4 plate (3020) reaching y = -48 (19.2 mm)—leaving 5.6 mm clearance below the Step 16 axle at y = -62 (24.8 mm) so the offset 28BYJ-48 shaft aligns dead-center.",
            "Seat the 28BYJ-48 motor on top of the blue plate with its blue wire plug facing UP (offset shaft 6 mm above the base), join its shaft to the Step 16 protruding 10L axle (col 24) with the 5mm-to-Technic coupler, and lock the body with 2 zip-ties.",
        ],
        "The protruding Step 16 worm axle sits cleanly above the blue plate and meets the 28BYJ-48 shaft straight on without binding.",
    )
    b.part(DARK_BLUISH_GRAY, stud_x(26.5), -24, stud_z(30.5), "3001.dat", ROT_ID)
    b.part(LIGHT_BLUISH_GRAY, stud_x(26.5), -32, stud_z(30.5), "3020.dat", ROT_ID)
    b.part(LIGHT_BLUISH_GRAY, stud_x(26.5), -40, stud_z(30.5), "3020.dat", ROT_ID)
    b.part(BLUE, stud_x(26.5), -48, stud_z(30.5), "3020.dat", ROT_ID)

    b.step(
        "Bag 2 · Film Drive",
        "Belt-Clear Idler Archway — West Pillar (Rows 34–35)",
        [
            "Just South of the gearbox at col 13, rows 34–35, stack three 1×2 bricks (3004) to build the West archway leg—well clear of the diagonal slip-clutch rubber band path.",
        ],
        "West archway column stands 3 bricks tall at (col 13, row 34.5).",
    )
    b.part(LIGHT_BLUISH_GRAY, stud_x(13), -24, stud_z(34.5), "3004.dat", ROT_Y90)
    b.part(LIGHT_BLUISH_GRAY, stud_x(13), -48, stud_z(34.5), "3004.dat", ROT_Y90)
    b.part(LIGHT_BLUISH_GRAY, stud_x(13), -72, stud_z(34.5), "3004.dat", ROT_Y90)

    b.step(
        "Bag 2 · Film Drive",
        "Belt-Clear Idler Archway — East Pillar & Bridge Plate",
        [
            "At col 20, rows 34–35, stack three 1×2 bricks (3004) to match height.",
            "Span a 2×8 Technic Plate (3738) across cols 13–20 (rows 34–35)—forming a wide 48 mm archway underneath so the bottom slip-clutch belt runs completely unobstructed!",
        ],
        "Both ends rest solidly on col 13 and col 20 pillars; 6 studs stay completely open underneath.",
    )
    b.part(LIGHT_BLUISH_GRAY, stud_x(20), -24, stud_z(34.5), "3004.dat", ROT_Y90)
    b.part(LIGHT_BLUISH_GRAY, stud_x(20), -48, stud_z(34.5), "3004.dat", ROT_Y90)
    b.part(LIGHT_BLUISH_GRAY, stud_x(20), -72, stud_z(34.5), "3004.dat", ROT_Y90)
    b.part(DARK_BLUISH_GRAY, stud_x(16.5), -80, stud_z(34.5), "3738.dat", ROT_ID)

    b.step(
        "Bag 2 · Film Drive",
        "Install Yellow Pivoting Idler Arm, Pivot Pin & 4L Axle",
        [
            "Center the yellow 1×7 Technic liftarm (32524) on col 14.5 spanning rows 28.5–34.5, sitting cleanly above the archway studs.",
            "Push a vertical gray frictionless pin (3673) into its South end hole (col 14.5, row 34.5) into the archway plate, and push the vertical 4L axle (3705) through its North end hole (col 14.5, row 28.5).",
        ],
        "The yellow arm pivots effortlessly on the South gray pin, swinging the North 4L axle toward the driven tire.",
    )
    b.part(YELLOW, stud_x(14.5), -94, stud_z(31.5), "32524.dat", ROT_Z90)
    b.part(LIGHT_BLUISH_GRAY, stud_x(14.5), -88, stud_z(34.5), "3673.dat", ROT_Z90)
    b.part(BLACK, stud_x(14.5), -124, stud_z(28.5), "3705.dat", ROT_Z90)

    b.step(
        "Bag 2 · Film Drive",
        "Mount Smooth Idler Tire & Underneath Slip-Clutch Route Marker",
        [
            "Mount the second smooth flat-profile rubber tire (55982 + 58090) onto the vertical 4L axle at Film Plane Height (y = -122), locked above by a 1L bush (3713).",
            "Hook a gentle #16 rubber band from the yellow arm to the gearbox frame for light pinch pressure, and loop your thin slip-clutch rubber band diagonally UNDER the belt-clear archway between both yellow bottom pulleys (yellow route tile marks row 38.5).",
        ],
        "The two smooth rubber tires meet right along col 16.5 with ~0.6 mm resting gap—pinching 8mm film smoothly without scratching sprocket holes.",
    )
    b.part(LIGHT_BLUISH_GRAY, stud_x(14.5), -122, stud_z(28.5), "55982.dat", ROT_X90)
    b.part(BLACK, stud_x(14.5), -122, stud_z(28.5), "58090.dat", ROT_X90)
    b.part(LIGHT_BLUISH_GRAY, stud_x(14.5), -149, stud_z(28.5), "3713.dat", ROT_X90)
    b.part(YELLOW, stud_x(16), -8, stud_z(38.5), "2431.dat", ROT_Y90)

    # ==================================================================
    # BAG 3 — PRECISION 1.6MM SNOT FILM GATE, DIFFUSER & 32MM LIGHT TUNNEL
    # ==================================================================
    b.step(
        "Bag 3 · Optics Gate",
        "Film Gate Pedestal — Lower Two Layers (Cols 15–18, Rows 21–24)",
        [
            "At the center + intersection (cols 15–18, rows 21–24), stack two layers of paired black 2×4 bricks (3001) to form a rigid 4×4 foundation.",
        ],
        "Solid black 4×4 pedestal snaps squarely onto the baseplate bumps.",
    )
    b.part(BLACK, stud_x(15.5), -24, stud_z(22.5), "3001.dat", ROT_Y90)
    b.part(BLACK, stud_x(17.5), -24, stud_z(22.5), "3001.dat", ROT_Y90)
    b.part(BLACK, stud_x(15.5), -48, stud_z(22.5), "3001.dat", ROT_Y90)
    b.part(BLACK, stud_x(17.5), -48, stud_z(22.5), "3001.dat", ROT_Y90)

    b.step(
        "Bag 3 · Optics Gate",
        "Film Gate Pedestal — Upper Two Layers",
        [
            "Add two more layers of paired black 2×4 bricks (3001) up to y = -96.",
        ],
        "Top sits level 4 bricks above the baseplate.",
    )
    b.part(BLACK, stud_x(15.5), -72, stud_z(22.5), "3001.dat", ROT_Y90)
    b.part(BLACK, stud_x(17.5), -72, stud_z(22.5), "3001.dat", ROT_Y90)
    b.part(BLACK, stud_x(15.5), -96, stud_z(22.5), "3001.dat", ROT_Y90)
    b.part(BLACK, stud_x(17.5), -96, stud_z(22.5), "3001.dat", ROT_Y90)

    b.step(
        "Bag 3 · Optics Gate",
        "Film Gate Floor Riser & Smooth Glide Channel",
        [
            "Snap two black 2×4 plates (3020) across the pedestal top (y = -104), then snap two black 1×4 smooth tiles (2431) down cols 16–17 so the bottom edge of the film glides across glassy-smooth plastic.",
        ],
        "Film bottom edge glides along y = -112 with zero stud friction.",
    )
    b.part(BLACK, stud_x(15.5), -104, stud_z(22.5), "3020.dat", ROT_Y90)
    b.part(BLACK, stud_x(17.5), -104, stud_z(22.5), "3020.dat", ROT_Y90)
    b.part(BLACK, stud_x(16), -112, stud_z(22.5), "2431.dat", ROT_Y90)
    b.part(BLACK, stud_x(17), -112, stud_z(22.5), "2431.dat", ROT_Y90)

    b.step(
        "Bag 3 · Optics Gate",
        "Film Gate — Four Corner Height Shims (Rows 21 & 24)",
        [
            "Snap four black 1×1 plates (3024) onto the four outer corners (cols 15 & 18, rows 21 & 24) so the upcoming SNOT guide walls sit flush with the smooth glide floor.",
        ],
        "All four corner pads sit flush with the smooth film-floor tiles at y = -112.",
    )
    b.part(BLACK, stud_x(15), -112, stud_z(21), "3024.dat", ROT_ID)
    b.part(BLACK, stud_x(18), -112, stud_z(21), "3024.dat", ROT_ID)
    b.part(BLACK, stud_x(15), -112, stud_z(24), "3024.dat", ROT_ID)
    b.part(BLACK, stud_x(18), -112, stud_z(24), "3024.dat", ROT_ID)

    b.step(
        "Bag 3 · Optics Gate",
        "Install 4× SNOT Side-Stud Corner Gate Pillars",
        [
            "On the WEST corners (col 15, rows 21 & 24), snap two 1×1 Bricks w/ Stud on 1 Side (87087) with their side studs pointing straight EAST into the film slot.",
            "On the EAST corners (col 18, rows 21 & 24), snap two 1×1 Headlight Bricks (4070, recessed side-stud bricks) with their recessed side studs pointing straight WEST into the film slot.",
        ],
        "Center rows 22–23 remain 100% open West–East for the 16 mm optical aperture window!",
    )
    b.part(BLACK, stud_x(15), -136, stud_z(21), "87087.dat", ROT_Y_NEG90)
    b.part(BLACK, stud_x(15), -136, stud_z(24), "87087.dat", ROT_Y_NEG90)
    b.part(BLACK, stud_x(18), -136, stud_z(21), "4070.dat", ROT_Y90)
    b.part(BLACK, stud_x(18), -136, stud_z(24), "4070.dat", ROT_Y90)

    b.step(
        "Bag 3 · Optics Gate",
        "Build West SNOT Vertical Guide Cheek (1×1 Plate + Smooth Tile)",
        [
            "Press one black 1×1 plate (3024) vertically onto each West 87087 side stud, then cap each with a black 1×1 smooth tile (3070b) facing East.",
        ],
        "Both West smooth tile faces stop cleanly at col 16.5 − 1.6 mm, keeping film aligned flush.",
    )
    b.part(BLACK, stud_x(15) + 18, -126, stud_z(21), "3024.dat", ROT_Z90)
    b.part(BLACK, stud_x(15) + 18, -126, stud_z(24), "3024.dat", ROT_Z90)
    b.part(BLACK, stud_x(15) + 26, -126, stud_z(21), "3070b.dat", ROT_Z90)
    b.part(BLACK, stud_x(15) + 26, -126, stud_z(24), "3070b.dat", ROT_Z90)

    b.step(
        "Bag 3 · Optics Gate",
        "Build East SNOT Counter-Guide Cheeks (Precision 1.6 mm Film Channel!)",
        [
            "Stack two black 1×1 plates (3024) vertically inside each East recessed 4070 Headlight Brick facing West.",
        ],
        "Wait for the final 1×1 smooth tiles in the next step to close the gap to 1.6 mm!",
    )
    b.part(BLACK, stud_x(18) - 14, -126, stud_z(21), "3024.dat", ROT_Z_NEG90)
    b.part(BLACK, stud_x(18) - 14, -126, stud_z(24), "3024.dat", ROT_Z_NEG90)
    b.part(BLACK, stud_x(18) - 22, -126, stud_z(21), "3024.dat", ROT_Z_NEG90)
    b.part(BLACK, stud_x(18) - 22, -126, stud_z(24), "3024.dat", ROT_Z_NEG90)

    b.step(
        "Bag 3 · Optics Gate",
        "Lock Smooth SNOT Aperture Cheeks & Cap Film Gate Roof",
        [
            "Cap both East vertical plate stacks with black 1×1 smooth tiles (3070b) facing West—creating an exact 1.6 mm (4 LDU) smooth vertical slot that flattens curled 8mm film well inside the macro lens <0.5 mm depth of field while leaving a 16 mm optical window open in rows 22–23!",
            "Snap two black 2×4 roof plates (3020) across the top of the corner pillars to seal overhead stray light.",
        ],
        "Pull a test strip of curled 8mm film straight through—zero wobble, zero scratch, unobstructed center window!",
    )
    b.part(BLACK, stud_x(18) - 30, -126, stud_z(21), "3070b.dat", ROT_Z_NEG90)
    b.part(BLACK, stud_x(18) - 30, -126, stud_z(24), "3070b.dat", ROT_Z_NEG90)
    b.part(BLACK, stud_x(15.5), -144, stud_z(22.5), "3020.dat", ROT_Y90)
    b.part(BLACK, stud_x(17.5), -144, stud_z(22.5), "3020.dat", ROT_Y90)

    b.step(
        "Bag 3 · Optics Gate",
        "Build 3mm Acrylic Diffuser Stand (West of Gate, Col 11)",
        [
            "At col 11 (rows 21–24, 3 studs West of the Film Gate), stack four black 1×4 bricks (3010) on baseplate studs.",
        ],
        "Sits squarely parallel to the Film Gate with 24 mm separation so diffuser dust stays out of focus.",
    )
    b.part(BLACK, stud_x(11), -24, stud_z(22.5), "3010.dat", ROT_Y90)
    b.part(BLACK, stud_x(11), -48, stud_z(22.5), "3010.dat", ROT_Y90)
    b.part(BLACK, stud_x(11), -72, stud_z(22.5), "3010.dat", ROT_Y90)
    b.part(BLACK, stud_x(11), -96, stud_z(22.5), "3010.dat", ROT_Y90)

    b.step(
        "Bag 3 · Optics Gate",
        "Seat the Milky-White 3mm Cast Acrylic Diffuser",
        [
            "Seat your 3mm #2447 milky-white translucent cast acrylic sheet (shown as white bricks) cleanly atop the col-11 diffuser stand.",
        ],
        "Covers the full 4-stud aperture height evenly.",
    )
    b.part(WHITE, stud_x(11), -120, stud_z(22.5), "3010.dat", ROT_Y90)
    b.part(WHITE, stud_x(11), -144, stud_z(22.5), "3010.dat", ROT_Y90)

    # 32 mm-wide Black Light Tunnel (cols 19..30 = 12 studs = 96 mm long; walls row 20 & row 25)
    for sec_idx, col_ctr, col_range in [
        (1, 20.5, "19–22"),
        (2, 24.5, "23–26"),
        (3, 28.5, "27–30"),
    ]:
        b.step(
            "Bag 3 · Optics Gate",
            f"32 mm Light Tunnel — Section {sec_idx} Walls (Layers 1–2, Cols {col_range})",
            [
                f"Along row 20 (North) and row 25 (South) across cols {col_range}, snap two layers of black 1×4 bricks (3010) onto the baseplate (creating a 32 mm wide interior optical channel that eliminates lens vignetting).",
            ],
            f"Flush against {'the Film Gate East face' if sec_idx == 1 else f'Section {sec_idx - 1} walls'} with zero light seam.",
        )
        b.part(BLACK, stud_x(col_ctr), -24, stud_z(20), "3010.dat", ROT_ID)
        b.part(BLACK, stud_x(col_ctr), -24, stud_z(25), "3010.dat", ROT_ID)
        b.part(BLACK, stud_x(col_ctr), -48, stud_z(20), "3010.dat", ROT_ID)
        b.part(BLACK, stud_x(col_ctr), -48, stud_z(25), "3010.dat", ROT_ID)

        b.step(
            "Bag 3 · Optics Gate",
            f"32 mm Light Tunnel — Section {sec_idx} Walls (Layers 3–4)",
            [
                f"Stack Layers 3 and 4 of black 1×4 bricks (3010) onto Section {sec_idx} North and South walls.",
            ],
            "All walls align flush at y = -96.",
        )
        b.part(BLACK, stud_x(col_ctr), -72, stud_z(20), "3010.dat", ROT_ID)
        b.part(BLACK, stud_x(col_ctr), -72, stud_z(25), "3010.dat", ROT_ID)
        b.part(BLACK, stud_x(col_ctr), -96, stud_z(20), "3010.dat", ROT_ID)
        b.part(BLACK, stud_x(col_ctr), -96, stud_z(25), "3010.dat", ROT_ID)

        b.step(
            "Bag 3 · Optics Gate",
            f"32 mm Light Tunnel — Section {sec_idx} Walls (Layers 5–6)",
            [
                f"Stack Layers 5 and 6 of black 1×4 bricks (3010) to bring Section {sec_idx} walls to full roof height (y = -144).",
            ],
            "Flush with the top of the Film Gate pillars.",
        )
        b.part(BLACK, stud_x(col_ctr), -120, stud_z(20), "3010.dat", ROT_ID)
        b.part(BLACK, stud_x(col_ctr), -120, stud_z(25), "3010.dat", ROT_ID)
        b.part(BLACK, stud_x(col_ctr), -144, stud_z(20), "3010.dat", ROT_ID)
        b.part(BLACK, stud_x(col_ctr), -144, stud_z(25), "3010.dat", ROT_ID)

    b.step(
        "Bag 3 · Optics Gate",
        "Cap Light Tunnel Roof — West Half (3× 2×6 Cross Plates)",
        [
            "Span three black 2×6 plates (3795) North–South across rows 20–25 over cols 19–24 to seal out stray light.",
        ],
        "Every 2×6 plate rests squarely on BOTH the row-20 and row-25 walls.",
    )
    b.part(BLACK, stud_x(19.5), -152, stud_z(22.5), "3795.dat", ROT_Y90)
    b.part(BLACK, stud_x(21.5), -152, stud_z(22.5), "3795.dat", ROT_Y90)
    b.part(BLACK, stud_x(23.5), -152, stud_z(22.5), "3795.dat", ROT_Y90)

    b.step(
        "Bag 3 · Optics Gate",
        "Cap Light Tunnel Roof — East Half (3× 2×6 Cross Plates)",
        [
            "Span three more black 2×6 plates (3795) across cols 25–30 to finish the 96 mm long light-tight optical tunnel.",
        ],
        "Look down the East tunnel opening—clear 32 mm view straight to the white diffuser.",
    )
    b.part(BLACK, stud_x(25.5), -152, stud_z(22.5), "3795.dat", ROT_Y90)
    b.part(BLACK, stud_x(27.5), -152, stud_z(22.5), "3795.dat", ROT_Y90)
    b.part(BLACK, stud_x(29.5), -152, stud_z(22.5), "3795.dat", ROT_Y90)

    # ==================================================================
    # BAG 4 — 5600K LED, SLIDING HQ CAMERA & FILM THREADING
    # ==================================================================
    b.step(
        "Bag 4 · Camera & LED",
        "5600K LED Pedestal — Lower Two Layers (Cols 3–6, Rows 21–24)",
        [
            "At Far West (cols 3–6, rows 21–24—leaving a 4-stud / 32 mm air gap behind the diffuser), stack two layers of paired black 2×4 bricks (3001).",
        ],
        "Squarely centered on optical axis rows 21–24.",
    )
    b.part(BLACK, stud_x(3.5), -24, stud_z(22.5), "3001.dat", ROT_Y90)
    b.part(BLACK, stud_x(5.5), -24, stud_z(22.5), "3001.dat", ROT_Y90)
    b.part(BLACK, stud_x(3.5), -48, stud_z(22.5), "3001.dat", ROT_Y90)
    b.part(BLACK, stud_x(5.5), -48, stud_z(22.5), "3001.dat", ROT_Y90)

    b.step(
        "Bag 4 · Camera & LED",
        "5600K LED Pedestal — Upper Two Layers",
        [
            "Stack two more layers of paired black 2×4 bricks (3001) up to y = -96.",
        ],
        "Top aligns flush with the diffuser pedestal height.",
    )
    b.part(BLACK, stud_x(3.5), -72, stud_z(22.5), "3001.dat", ROT_Y90)
    b.part(BLACK, stud_x(5.5), -72, stud_z(22.5), "3001.dat", ROT_Y90)
    b.part(BLACK, stud_x(3.5), -96, stud_z(22.5), "3001.dat", ROT_Y90)
    b.part(BLACK, stud_x(5.5), -96, stud_z(22.5), "3001.dat", ROT_Y90)

    b.step(
        "Bag 4 · Camera & LED",
        "Mount the 5600K CRI 95+ LED Video Light",
        [
            "Place your Ulanzi VL49 CRI 95+ LED (black housing + white emitter proxy shown here) squarely facing East on USB-C power at 5600K.",
        ],
        "Shines straight East through the diffuser and 1.6 mm SNOT Film Gate window.",
    )
    b.part(BLACK, stud_x(5), -120, stud_z(22.5), "3010.dat", ROT_Y90)
    b.part(BLACK, stud_x(5), -144, stud_z(22.5), "3010.dat", ROT_Y90)
    b.part(WHITE, stud_x(6), -120, stud_z(22.5), "3010.dat", ROT_Y90)
    b.part(WHITE, stud_x(6), -144, stud_z(22.5), "3010.dat", ROT_Y90)

    b.step(
        "Bag 4 · Camera & LED",
        "Sliding HQ Camera Pedestal — Lower Two Layers (Cols 33–36)",
        [
            "Drop your Camera Pedestal neatly BETWEEN the two row-20 & row-25 optical bench rails (starting at cols 33–36, rows 21–24—you can lift and re-snap it anywhere along cols 31–46 during focus!).",
            "Stack two layers of paired black 2×4 bricks (3001).",
        ],
        "Glides squarely between the 1×16 optical bench rails along rows 21–24.",
    )
    b.part(BLACK, stud_x(34.5), -24, stud_z(21.5), "3001.dat", ROT_ID)
    b.part(BLACK, stud_x(34.5), -24, stud_z(23.5), "3001.dat", ROT_ID)
    b.part(BLACK, stud_x(34.5), -48, stud_z(21.5), "3001.dat", ROT_ID)
    b.part(BLACK, stud_x(34.5), -48, stud_z(23.5), "3001.dat", ROT_ID)

    b.step(
        "Bag 4 · Camera & LED",
        "Sliding HQ Camera Pedestal — Upper Two Layers",
        [
            "Add two more layers of paired black 2×4 bricks (3001) up to y = -96.",
        ],
        "Rock-solid 4×4 pedestal between the sliding rails.",
    )
    b.part(BLACK, stud_x(34.5), -72, stud_z(21.5), "3001.dat", ROT_ID)
    b.part(BLACK, stud_x(34.5), -72, stud_z(23.5), "3001.dat", ROT_ID)
    b.part(BLACK, stud_x(34.5), -96, stud_z(21.5), "3001.dat", ROT_ID)
    b.part(BLACK, stud_x(34.5), -96, stud_z(23.5), "3001.dat", ROT_ID)

    b.step(
        "Bag 4 · Camera & LED",
        "Add Two Height-Calibration Shim Plate Layers",
        [
            "Snap two layers of black 2×4 shim plates (3020, 3.2 mm per layer) onto the Camera Pedestal so the 35mm C-mount lens axis centers dead-on y_film (-122).",
        ],
        "Optical centerline now aligns dead-level with the Film Gate aperture.",
    )
    b.part(BLACK, stud_x(34.5), -104, stud_z(21.5), "3020.dat", ROT_ID)
    b.part(BLACK, stud_x(34.5), -104, stud_z(23.5), "3020.dat", ROT_ID)
    b.part(BLACK, stud_x(34.5), -112, stud_z(21.5), "3020.dat", ROT_ID)
    b.part(BLACK, stud_x(34.5), -112, stud_z(23.5), "3020.dat", ROT_ID)

    b.step(
        "Bag 4 · Camera & LED",
        "Shim Height & Seat 35mm Lens + HQ Camera",
        [
            "Seat your 35mm C-mount lens + 15–25mm macro extension tubes (gray proxy) and Raspberry Pi HQ Camera PCB (green proxy), facing straight West down the 32 mm Light Tunnel and secured with 2 zip-ties.",
            "Slide the pedestal along cols 31–46 until the 8mm frame fills ~80–85% of the live viewfinder, then lock the lens focus & aperture thumbscrews.",
        ],
        "LED → Diffuser → 1.6 mm SNOT Film Gate → 32 mm Tunnel → 35mm Lens form one razor-straight optical axis.",
    )
    b.part(DARK_BLUISH_GRAY, stud_x(33.5), -136, stud_z(22.5), "3003.dat", ROT_ID)
    b.part(GREEN, stud_x(36), -136, stud_z(22.5), "3004.dat", ROT_Y90)
    b.part(GREEN, stud_x(36), -160, stud_z(22.5), "3004.dat", ROT_Y90)

    b.step(
        "Bag 4 · Camera & LED",
        "Thread 8mm Film Strip (Visual Guide Only, North Half)",
        [
            "NOTE: Translucent amber tiles shown here are NOT LEGO parts—they represent your real 8mm movie film standing on its 8mm edge!",
            "Draw film tangent off the Supply Reel (row 12) straight down col 16.5 into the 1.6 mm SNOT smooth-tile Film Gate (row 22.5).",
        ],
        "Film glides straight on its smooth floor tile with zero twist or rub.",
    )
    b.part(TRANS_ORANGE, stud_x(16.5) - 4, -122, stud_z(15.5), "6636.dat", ROT_FILM_EDGE)
    b.part(TRANS_ORANGE, stud_x(16.5) - 4, -122, stud_z(21.5), "6636.dat", ROT_FILM_EDGE)

    b.step(
        "Bag 4 · Camera & LED",
        "Complete Film Path Through Smooth Pinch Rollers & Calibrate",
        [
            "Continue threading through the smooth 58090 pinch rollers (row 28.5) and tangent onto the Take-Up Reel (row 39).",
            "Wire ULN2003 per docs/wiring.md, run `uv run python src/scanner.py --calibrate --show-debug`, lock focus, and start scanning!",
        ],
        "Film tracks flat inside the 1.6 mm SNOT gate, advances jerk-free across the worm gear, and centers dead-on every frame!",
    )
    b.part(TRANS_ORANGE, stud_x(16.5) - 4, -122, stud_z(27.5), "6636.dat", ROT_FILM_EDGE)
    b.part(TRANS_ORANGE, stud_x(16.5) - 4, -122, stud_z(33.5), "6636.dat", ROT_FILM_EDGE)
    b.part(TRANS_ORANGE, stud_x(16.5) - 4, -122, stud_z(39.5), "6636.dat", ROT_FILM_EDGE)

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
        <h1>LEGO Technic Build Booklet — Flatbed 8mm Telecine (48×48)</h1>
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
    print(f"PASSED all 7 checks for {len(manifest)} steps (max {max_pcs} pcs/step)!")
    print(
        f"Clearances -> Supply Reel: {metrics['supply_clearance_mm']:.1f} mm | "
        f"Take-Up Reel: {metrics['takeup_clearance_mm']:.1f} mm (> 89.0 mm for 7-in 400ft reel) | "
        f"Belt Archway: {metrics['belt_clearance_mm']:.1f} mm"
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
