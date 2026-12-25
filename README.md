# DIY Technic Standard 8mm Telecine Film Scanner

A solderless, frame-by-frame Standard 8mm (Regular 8) film scanner built with compatible LEGO Technic bricks, a Raspberry Pi 4/5 + 12.3 MP HQ Camera (IMX477), a 35mm C-mount macro lens, and a 28BYJ-48 stepper motor with OpenCV sprocket-hole alignment.

![3D LEGO CAD Model — Flatbed 8mm Telecine](docs/images/steps/complete_3d.png)

## Documentation & Build Guides
- **[Getting Started Walkthrough](docs/getting_started.md)** — End-to-end guide from unboxing the Pi 5 to bench-testing camera & motor, calibrating focus, and scanning your first reel.
- **[Non-LEGO Hardware Integration Guide](docs/hardware_integration_guide.md)** · **[90° Camera U-Cradle Diagram](docs/camera_cradle_diagram.html)** · **[LED & Diffuser Diagram](docs/led_diffuser_diagram.html)** — Illustrated guides for mounting the Arducam HQ Camera + 16mm lens (90° sideways self-centering LEGO U-cradle), 28BYJ-48 stepper + 5mm coupler, Ulanzi VL49 + milk-jug diffuser, `40T` reel hubs + `24T → 8T` Supply brake, and 3-Roller Omega-Wrap (`G1 → M → G2`) capstan threading.
- **[Project Specification](PROJECT_SPEC.md)** — Optical architecture, hardware BOM, and software goals.
- **[Shopping List (Canada / AliExpress)](docs/shopping_list.md)** — Full parts list with verified CanaKit / Canadian distributor / Amazon.ca / AliExpress links, subtotals, and CAD estimates.
- **[73-Page Printable LEGO Instruction Booklet (PDF)](docs/telecine_lego_booklet.pdf)** — Step-by-step LPub3D build manual (`<= 4` pieces/step, `32×32` baseplate + outriggers, Zero-Technic-Plate 3-Rail Full-Box Cage enclosing all 3 rollers `G1`, `M`, and `G2` top & bottom + `40T` turntable hubs).
- **[Printable LEGO Build Guide](docs/lego_build_guide.md)** — Master BrickLink part IDs (`245` real LEGO pieces + `2` diffuser slots) and 4-Bag build summary.
- **[ULN2003 GPIO Wiring Guide](docs/wiring.md)** & **[Visual Wiring Diagram](docs/wiring_diagram.html)** — Solderless Raspberry Pi 4/5 pin-to-pin diagram (`BCM 17, 27, 22, 23`), power guidance, and `gpiozero` bench test.

## 3D CAD & Software
- **[`cad/telecine_flatbed.ldr`](cad/telecine_flatbed.ldr)** — Stud-accurate 73-step LDraw 3D model (open with `leocad -l /usr/share/ldraw cad/telecine_flatbed.ldr` or BrickLink Studio).
- **[`src/generate_ldraw.py`](src/generate_ldraw.py)** — Python generator and 12-check structural/beam/pin/attachment/clearance/axle validator for the 73-step LDraw model.
- **[`src/scanner.py`](src/scanner.py)** — Raspberry Pi `picamera2` + OpenCV sprocket-hole detection and 12-bit DNG capture controller (`--calibrate`, `--dry-run`, `--show-debug`).
