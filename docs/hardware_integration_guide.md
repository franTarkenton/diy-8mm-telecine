# Non-LEGO Hardware Assembly & Integration Guide

Once you finish building the 73-step Zero-Technic-Plate LEGO frame from [docs/telecine_lego_booklet.pdf](telecine_lego_booklet.pdf), use this guide to install all the **non-LEGO hardware** onto the flatbed:

1. **HQ Camera (`IMX477`) + C-Mount Rings + Official 16mm Lens**
2. **28BYJ-48 Stepper Motor + `5mm × 5mm` Shaft Coupler**
3. **Ulanzi VL49 LED Light + Recycled Milk-Jug Diffuser**
4. **Reel Turntable Hubs, `24T → 8T` Supply Brake & 3-Roller Omega-Wrap (`G1 → M → G2`) Threading**
5. **Raspberry Pi 5 & Solderless GPIO Wiring**

> **Safety reminder:** Always **power off and unplug the Raspberry Pi 5** before connecting or disconnecting the camera ribbon cable or GPIO jumper wires.

---

## 1. Mounting the HQ Camera & 16mm Lens (No Tripod Needed!)

The black `4×4` sliding LEGO pedestal on the East Outrigger Deck (`cols 28–39`) replaces a mini tripod—it glides smoothly East–West between the two dark-gray `1×12` Technic track rails so you can frame your 8mm film cleanly.

![Option A — 90° Sideways Arducam IMX477 LEGO U-Cradle Mount](images/camera_cradle_diagram.svg)

> **Full-screen browser view:** Open [docs/camera_cradle_diagram.html](camera_cradle_diagram.html) for the end-on cross-section and side profile of the **90° sideways U-cradle** *(recommended for the Arducam `B0D3WYQF2Q` so the protruding black tripod mount and bottom-exit ribbon cable float 100% free in open air while aligning the `4056 px` sensor axis with the `4.5 mm` Standard 8mm frame width)*.

*(Legacy upright concept reference: [images/telecine_camera_mounted.jpg](images/telecine_camera_mounted.jpg))*

### Assembly Steps
1. **Screw the optical stack together (finger-tight):**
   * Arducam `B0D3WYQF2Q` (or Official `SC0261`) CS-mount → included **5mm C-to-CS adapter ring** → **`10mm` + `5mm` C-mount macro extension rings** → **Official 16mm 10MP Telephoto C-Mount Lens** (remove the front lens cap).
2. **Connect the Pi 5 camera ribbon cable** (`CBL-CAM-MINI-200`, 22-pin to 15-pin):
   * **Camera end (15-pin):** Lift the black latch, slide the ribbon in with **metal contacts facing the green PCB**, and press the latch down.
   * **Pi 5 end (22-pin):** Lift the latch on **`CAM/DISP 0`**, slide the narrow end in with **metal contacts facing the Ethernet/USB ports**, and press the latch down.
3. **Build the self-centering 2-stud U-cradle & shorten the tunnel for the 16mm lens:**
   * On top of the black `4×4` sliding pedestal base (2 layers of `2×4` bricks between the gray `1×12` rails on rows `13–16`), snap **two black `1×4` bricks** along the outer North (`row 13`) and South (`row 16`) edges—leaving the **center `2` studs (`16 mm`) completely open** as a self-centering V-trough!
   * *(Height fine-tune: `3` bricks total on the cheek walls centers the `Ø 39 mm` 16mm lens barrel right on the `48.8 mm` optical axis; cap each cheek with a single `1×4` plate or tile if cradling the slightly narrower `Ø 30 mm` extension rings.)*
   * Because the 16mm lens focuses closer (`~25–30 mm` working distance) than a 35mm lens, **leave off 2 of the 3 black light-tunnel sections** (keep just Section 1 closest to the film gate) and slide the camera pedestal closer along the East rails.
4. **Seat the camera 90° sideways & strap the barrel down:**
   * Rotate the Arducam **90° sideways** so its protruding black tripod block and bottom-exit ribbon cable float **100% free in open air** out to the side toward your Pi 5 (zero ribbon pinch, and aligns the `4056 px` sensor axis with the `4.5 mm` Standard 8mm frame width!), with the **two silver lens locking thumbscrews pointing UP** so you can still turn them easily.
   * Rest the round metal **lens / extension-ring barrel** inside the 2-stud open trough, letting the green PCB hang completely clear behind the East end of the sled.
   * Loop **1–2 zip-ties (or a snug rubber band)** over the barrel and under the **inner `4`-stud sliding sled ONLY** (never over the outer dark-gray `1×12` track rails!) so the entire sled still glides smoothly East–West during focus calibration.

---

## 2. Installing the 28BYJ-48 Stepper Motor & `5mm × 5mm` Shaft Coupler

1. **Prepare the motor shelf (Step 25):** The blue `2×4` plate shelf sits out on the West Stepper Outrigger (`2445`, `cols -3..0, rows 22–23`, `y = -40` / `16.0 mm` tall)—tuck a `~1.3 mm` cardboard shim under the overhanging West plate end. This leaves a **wide-open `32 mm` (`4`-stud) coupler bay** inline with the **`16.0 mm` (`2.0`-stud) exposed West end** of the `12L` (`3708`) worm axle (`cols 2.5–4.5`, `y = -58` / `23.2 mm`) plus `2` spare studs behind (`cols -6..-4`) for zip-ties! *(See Pages 23–25 of [docs/telecine_lego_booklet.pdf](telecine_lego_booklet.pdf) for the unobstructed view of the dual `3×5` L-beam worm mount, `12L` axle stub, and West outrigger shelf before the exoskeleton cage is built.)*
2. **Couple the two shafts:**
   * Slide one end of your **`5mm × 5mm` flexible aluminum shaft coupler** onto the flat `5.0 mm` metal shaft of the 28BYJ-48 (facing East) and tighten its set screws (with the included Allen key) against the flat sides of the shaft.
   * Slide the other end **`~12–15 mm` deep** onto the **`16.0 mm` exposed West end (`cols 2.5–4.5`)** of the black LEGO `12L` worm axle (`3708`) and tighten the set screws gently (snug, not crushed).
   * *(Hardware-store fallback: push `~25 mm` of `3/16"` ID clear vinyl tubing over both shafts and cinch 2 small zip-ties.)*
3. **Anchor the motor body:**
   * Seat the cylindrical 28BYJ-48 body onto the blue shelf (blue wire plug facing UP) so the shaft spins freely without binding.
   * Loop **2 small zip-ties** (or a rubber band) around the motor body/mounting ears and the LEGO shelf bricks so the motor housing cannot twist when turning the worm gear.
   * Fine-tune height by adding or removing a single LEGO plate (`3.2 mm`) if needed.

---

## 3. Installing the Ulanzi VL49 LED & Recycled Milk-Jug Diffuser

![Ulanzi VL49 LED and Milk-Jug Diffuser Mounting Diagram](images/led_diffuser_diagram.svg)

> **Full-screen browser view:** Open [docs/led_diffuser_diagram.html](led_diffuser_diagram.html) for the side profile, exact `32 mm` / `24 mm` stud gaps, and zero-tape LEGO brick-pinch diffuser detail.

![Ulanzi VL49 LED and Recycled Milk-Jug Diffuser](images/telecine_led_diffuser_mounted.jpg)

1. **Cut the diffuser (`~35 mm × 25 mm`):**
   * Cut a flat rectangular piece with ordinary scissors from a **clean, neutral-white translucent HDPE milk jug** (or white plastic bottle).
   * Hold it briefly in front of the turned-on Ulanzi VL49 to make sure it looks pure neutral white (no yellow or blue cast).
   * Tape or clip it cleanly across the **col 8** black `1×4` diffuser stand (`24 mm` West of the film gate—far enough behind the film that the macro lens's `<0.5 mm` depth of field completely blurs out any plastic texture).
2. **Set up the Ulanzi VL49 LED (`B07YSF3X8K`):**
   * Plug the VL49 into a standard **5V / 2A USB-C wall charger** (separate from the Raspberry Pi so it doesn't share Pi power).
   * Set the VL49 squarely on the **cols 0–3** Far-West black LEGO pedestal facing straight East toward the diffuser (secure with a rubber band or a small dot of poster putty if desired).
   * Flip its physical power switch **ON** and set brightness to **~40–60%**—plenty bright for macro scanning, stays cool for multi-hour reels, and runs continuously on USB-C with zero auto-shutoff.

---

## 4. Reel Hubs, Supply Friction Brake & 3-Roller Omega-Wrap (`G1 → M → G2`) Film Threading

### 4A. Zero-Slip Reel Turntable Hubs (`40T` Gear + `2× 2780` Drive Pins)
Standard 8mm reels have an **`8.0 mm` (`5/16"`)** center hole—nearly 2× wider than a `4.8 mm` LEGO axle. Instead of taping the axle every reel swap, both the North Supply and South Take-Up beam towers use a **`40T` (`3649`) turntable + `2× 2780` vertical drive pins + `7.8 mm` `3713` centering bush**:

![Standard 8mm Reel Turntable and Drive Pins Hub](images/reel_turntable_hub.jpg)

* Drop any spoked 8mm reel straight down over the vertical `10L` axle: the gray `3713` bush centers the `8.0 mm` hole while the two black `2780` pins poke straight up into the reel's spoke cutouts—locking the reel to the axle with **zero slip** and **2-second reel swaps**. *(If you ever load a solid-flange reel with no spokes, lay a tiny scrap of grippy rubber shelf liner on top of the `40T` gear and push a second `3713` bush down on top of the hub.)*

### 4B. Tunable Supply Reel `24T → 8T` Friction Drag Brake
Gentle back-tension on the North Supply Reel pulls the film **flat against the West smooth `3070b` gate tiles** on every frame so film never flutters out of f/8's ~0.3 mm depth of field:

![Supply Reel Turntable Hub and 24T-to-8T Friction Drag Brake](images/supply_reel_friction_brake.jpg)

* Inside the Supply beam tower's open window (`1×11` `32525` beams), the `24T` gear drives an `8T` gear at a **`3:1` speed step-up**.
* Nudge the **yellow `3713` drag bush** gently up until it lightly kisses the underside of the lower `1×11` beam at `y = -18` (or loop a loose rubber band / tiny felt scrap around that `8T` axle)—flicking the Supply Reel with a finger should stop smoothly instead of free-spinning, while still feeling light when you tug film off by hand.
* *(Extra curl safeguard: if curled film still bows slightly toward the camera inside the `1.6 mm` gate, stick 2–3 tiny layers of painter's tape onto the East `3070b` cheek tiles only—above/below the picture window.)*

### 4C. Take-Up Slip-Clutch Belt & 3-Roller Omega-Wrap (`G1 → M → G2`) Film Threading
*(With the Zero-Cantilever 3-Rail Full-Box Cage locking **all three axles** `G1`, `M`, and `G2` top-and-bottom inside full-thickness `8.0 mm` pinned horizontal Technic beams—with both top and bottom `3713` lock bushes on `G1` & `G2`—there is **zero flexing plate clutch**, **zero cantilevered wheel end**, **no moving hinge arm**, and **no pinch elastic** to tilt or jam! Meanwhile, the Supply and Take-Up turntables remain intentionally open on top for quick reel swaps while double-supported underneath in twin `1×11` / `1×7` beam bearings.)*

1. **Take-Up Reel slip-clutch belt:**
   * Stretch **one straight, uncrossed `#16` rubber band** directly North–South down the `col 9.0` corridor (`120.0 mm` center-to-center, `8.0 mm` clear of gearbox walls):
     * North end: wrapped in the groove of the yellow `4185` Driven pulley (`~20 mm`) under Motorized Capstan `M` `(col 9.0, row 20.5)`.
     * South end: wrapped in the groove of the yellow `3713` `1L` Technic Bush (`~10 mm`) under the Take-Up Reel `(col 9.0, row 35.5)`.
   * Because the belt is uncrossed and the Take-Up bush is half the diameter (`~2:1` overdrive), the Take-Up Reel spins **counter-clockwise** slightly faster than the film feed and **slips gently** as the reel fills—keeping the Omega tail taut from an empty 3" core to a full 7" reel!
2. **Thread the film dead-straight into the 3-Roller Omega-Wrap (`G1 → M → G2`, sprocket holes on the TOP edge):**
   * **Supply → Gate → Entry Guide `G1` (100% Straight):** Pull film tangent off the East rim of the North Supply Reel `(10.0, 0.5)` **dead straight down `col 13.00`** through the `1.6 mm` SNOT Film Gate (solid bottom edge gliding on the smooth `2431` floor tile, sprocket holes on TOP) and directly onto the **East rim (`col 13.05`) of bare plastic Entry Guide `G1` `(col 12.0, row 18.5)`**—zero sideways bend at the camera window!
   * **Omega-Wrap Around Motorized Capstan `M` (`G1` → `M`):** Curve clockwise around `G1` (`~113°`) through the `4.76 mm` threading gap onto Motorized Capstan `M` `(col 9.0, row 20.5)` and wrap **`~226°` counter-clockwise** around `M`'s rubber tire (`58090`: North → West → South rim) for **`~15.8×` capstan traction**!
   * **Exit Guide `G2` → Take-Up:** Pass back through the `4.76 mm` gap clockwise around bare plastic Exit Guide `G2` `(col 12.0, row 22.5)` and glide smoothly South-West onto the **West rim** of the counter-clockwise Take-Up `40T` hub `(9.0, 35.5)`. That gentle Take-Up pull locks the `~226°` Omega-wrap tight onto `M`'s rubber tire with zero slip and zero gate pull!
3. **Cantilevered overhang shims:**
   * Tuck small scraps of **`~1.3 mm` cardboard/cardstock** underneath the outer ends of the cantilevered East, South, and West outrigger plates so all decks rest solidly on your table.

---

## 5. Connecting the Raspberry Pi 5 & ULN2003 Driver

1. Set your **Raspberry Pi 5** (in the bottom half of its clear case with the **Active Cooler** attached and top lid left off) on the desk just to the right of the East camera outrigger deck.
2. Plug the 28BYJ-48's white 5-pin connector into the white socket on the green **ULN2003** driver board.
3. Connect **6 Female-to-Female DuPont wires** between the Pi 5 GPIO header and the ULN2003 per **[docs/wiring.md](wiring.md)** *(visual diagram: [docs/wiring_diagram.html](wiring_diagram.html))* (`BCM 17, 27, 22, 23` + `5V` + `GND`).
4. Power on the Pi 5 and continue to **Phase 5 (One-Time Focus & Sprocket Calibration)** in **[docs/getting_started.md](getting_started.md)**!
