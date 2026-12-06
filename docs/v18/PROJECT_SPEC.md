# Project: DIY Technic-Built Standard 8mm Telecine Film Scanner

## Project Goal
Build a high-quality, solderless, frame-by-frame Standard 8mm (Regular 8) film scanner using compatible LEGO Technic bricks, a Raspberry Pi, and a high-resolution macro camera setup to digitize a large archive of home movie reels.

## Architecture & Optical Design
- **Direct-to-Sensor Capture:** No projection screen. A backlit film frame is photographed directly by a macro lens through a light-tight black brick tunnel.
- **Film Transport (Sprocketless 3-Roller Omega-Wrap `G1 → M → G2` Capstan inside Zero-Cantilever 3-Rail Full-Box Beam Cage):** Smooth flat LEGO SNOT tiles guide the film edges; a gentle `24T → 8T` gear friction brake on the `40T` Supply turntable `(10.0, 0.5)` keeps the film flat against the West gate cheeks, while the film exits the gate dead-straight down `col 13.00` onto bare smooth plastic Entry Guide `G1` `(12.0, 18.5)`, wraps `~226°` counter-clockwise around Motorized Capstan `M` `(9.0, 20.5)` (`58090` rubber tire) for `~15.8×` capstan traction, routes smoothly around Exit Guide `G2` `(12.0, 22.5)`—with **ALL THREE axles (`G1`, `M`, `G2`)** enclosed top and bottom directly inside three parallel full-thickness `8.0 mm` Technic rails (`North 1×9 [G1]`, `Center 1×7 [M]`, `South 1×9 [G2]`, pinned across `4× 1×5` cross-ties with `0×` flexing Technic plates, `3L` `6558` blue through-pins on 3-layer tower stacks, zero pin collisions, and top/bottom `3713` lock bushes!)—and winds onto the `40T` Take-Up hub `(9.0, 35.5)` via an uncrossed `~2:1` slip-clutch rubber band (`8.0 mm` belt clearance).
- **Light Path:** High-CRI LED backlight -> translucent white HDPE milk-jug diffuser -> black brick aperture mask (illuminating only 1 frame + adjacent sprocket hole) -> film gate -> light-tight black brick lens tunnel -> macro lens -> camera sensor.

## Approved Hardware Bill of Materials (BOM)
- **Camera:** Raspberry Pi High Quality (HQ) Camera (C/CS-mount, 12.3 MP Sony IMX477, electronic shutter).
- **Optics:** Official Raspberry Pi 16mm 10MP C-mount telephoto lens *(recommended, with locking focus/iris screws)* or 35mm C-mount CCTV lens + C-mount macro extension tube ring set (`1mm / 2mm / 5mm / 10mm`).
- **Compute & Storage:** Raspberry Pi 4 (4GB) or Raspberry Pi 5 (4GB) + external USB 3.0 SSD for storing 12-bit RAW/DNG frames.
- **Motion Control (Solderless):** 28BYJ-48 5V stepper motor + ULN2003 driver board + Female-to-Female DuPont jumper wires to Raspberry Pi GPIO.
- **Illumination:** CRI 95+ bi-color mini LED video light (USB-C powered, set to 5600K) + recycled translucent white HDPE milk-jug diffuser (`~35 × 25 mm` cut with scissors).
- **Mechanical Frame:** Compatible Technic baseplate (32x32 or 48x48), Technic liftarms for A-frame reel towers, axles with bushings (sized for 8mm / 5/16" Standard 8mm reel holes), worm gear + 24-tooth gear, rubber rollers, black bricks, and smooth studless tiles.

## Software Requirements & Next Artifacts Needed
1. **GPIO Wiring Guide (`docs/wiring.md`):** Pin-out diagram connecting the ULN2003 driver board to the Raspberry Pi GPIO header.
2. **Capture & Alignment Script (`src/scanner.py`):** Python script using `picamera2` and `OpenCV` that:
   - Advances the 28BYJ-48 stepper motor incrementally.
   - Monitors the live preview to detect when the sprocket hole centers in the frame.
   - Pauses briefly for vibration damping, captures a full-res 12-bit DNG/RAW frame to the external SSD, and loops automatically.
3. **Post-Processing Script (`src/compile_video.sh`):** FFmpeg workflow to assemble captured frames into an archival video file at 16 fps or 18 fps.
4. **Build Checklist (`task.md`):** Step-by-step assembly, calibration, and focus-locking procedure.
