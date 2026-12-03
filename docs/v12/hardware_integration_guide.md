# Non-LEGO Hardware Assembly & Integration Guide

Once you finish building the 54-step LEGO Technic frame from [docs/telecine_lego_booklet.pdf](telecine_lego_booklet.pdf), use this guide to install all the **non-LEGO hardware** onto the flatbed:

1. **HQ Camera (`IMX477`) + C-Mount Rings + Official 16mm Lens**
2. **28BYJ-48 Stepper Motor + `5mm × 5mm` Shaft Coupler**
3. **Ulanzi VL49 LED Light + Recycled Milk-Jug Diffuser**
4. **Pinch-Roller Tension Band & Take-Up Slip-Clutch Belt**
5. **Raspberry Pi 5 & Solderless GPIO Wiring**

> **Safety reminder:** Always **power off and unplug the Raspberry Pi 5** before connecting or disconnecting the camera ribbon cable or GPIO jumper wires.

---

## 1. Mounting the HQ Camera & 16mm Lens (No Tripod Needed!)

The black `4×4` sliding LEGO pedestal on the East Outrigger Deck (`cols 28–39`) replaces a mini tripod—it glides smoothly East–West between the two dark-gray `1×12` Technic track rails so you can frame your 8mm film cleanly.

![HQ Camera & 16mm Lens Mounted on Sliding LEGO Pedestal](images/telecine_camera_mounted.jpg)

### Assembly Steps
1. **Screw the optical stack together (finger-tight):**
   * Arducam `B0D3WYQF2Q` (or Official `SC0261`) CS-mount → included **5mm C-to-CS adapter ring** → **`10mm` + `5mm` C-mount macro extension rings** → **Official 16mm 10MP Telephoto C-Mount Lens** (remove the front lens cap).
2. **Connect the Pi 5 camera ribbon cable** (`CBL-CAM-MINI-200`, 22-pin to 15-pin):
   * **Camera end (15-pin):** Lift the black latch, slide the ribbon in with **metal contacts facing the green PCB**, and press the latch down.
   * **Pi 5 end (22-pin):** Lift the latch on **`CAM/DISP 0`**, slide the narrow end in with **metal contacts facing the Ethernet/USB ports**, and press the latch down.
3. **Height & tunnel adjustment for the 16mm lens:**
   * **Pop off 1 black brick layer** from the sliding camera pedestal so the 16mm lens barrel aims **dead-center inside the dark square opening** of the black LEGO light tunnel *(the illustration above shows the full 4-brick height; removing 1 brick drops the lens right onto the film centerline)*.
   * Because the 16mm lens focuses closer (`~25–30 mm` working distance) than a 35mm lens, **leave off 2 of the 3 black light-tunnel sections** (keep just the 1 section closest to the film gate) and slide the camera pedestal closer along the East rails.
4. **Secure the camera to the sliding pedestal:**
   * Set the camera's flat silver aluminum tripod block squarely on top of the black `4×4` LEGO pedestal.
   * Secure it with **2 small black zip-ties wrapped ONLY around the black sliding pedestal** (do *not* wrap over the outer dark-gray `1×12` track rails!)—or use a thin strip of double-sided mounting tape under the aluminum block—so the pedestal slides freely East–West during focus calibration.

---

## 2. Installing the 28BYJ-48 Stepper Motor & `5mm × 5mm` Shaft Coupler

1. **Prepare the motor shelf (Step 19):** The blue `2×4` plate shelf at `cols 22–25, rows 22–23` (`y = -48`, `19.2 mm` tall) sits just South-East of the gearbox and places the 28BYJ-48's offset `5.0 mm` shaft inline with the Step 16 `10L` worm axle (`y = -62`, `24.8 mm`). *(See Pages 16–19 of [docs/telecine_lego_booklet.pdf](telecine_lego_booklet.pdf) for the unobstructed view of the worm axle and blue motor shelf before the light tunnel is built.)*
2. **Couple the two shafts:**
   * Slide one end of your **`5mm × 5mm` flexible aluminum shaft coupler** onto the flat `5.0 mm` metal shaft of the 28BYJ-48 and tighten its set screws (with the included Allen key) against the flat sides of the shaft.
   * Slide the other end onto the protruding East tip of the black LEGO `10L` worm axle (`3737`) and tighten the set screws gently (snug, not crushed).
   * *(Hardware-store fallback: push `~25 mm` of `3/16"` ID clear vinyl tubing over both shafts and cinch 2 small zip-ties.)*
3. **Anchor the motor body:**
   * Seat the cylindrical 28BYJ-48 body onto the blue shelf so the shaft spins freely without binding.
   * Loop **2 small zip-ties** (or a rubber band) around the motor body/mounting ears and the LEGO shelf bricks so the motor housing cannot twist when turning the worm gear.
   * Fine-tune height by adding or removing a single LEGO plate (`3.2 mm`) if needed.

---

## 3. Installing the Ulanzi VL49 LED & Recycled Milk-Jug Diffuser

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

## 4. Installing the Rubber Bands (Pinch Tension & Take-Up Slip-Clutch)

Use thin `#16` silicone rubber bands (or standard small office rubber bands):

1. **Pinch-roller tension band (Steps 22–24):**
   * Loop **one `#16` rubber band** between the **moving black pin (`2780`)** on the yellow `1×7` idler arm (`col 11.5, row 23.5`) and the **stationary Tan `3/4` anchor pin (`32002`)** on the gearbox plate (`col 15.5, row 26.5`).
   * This pulls the idler rubber wheel gently East against the driven rubber wheel, pinching the 8mm film edge-to-edge without crushing or slipping.
2. **Take-Up Reel slip-clutch belt (Steps 10–11 & 24):**
   * Stretch **one straight, uncrossed `#16` rubber band** directly North–South down the `col 15.5` corridor under the archway:
     * North end: wrapped in the groove of the yellow `4185` Driven pulley (`~20 mm` diameter) at the bottom of the Driven Pinch Roller shaft.
     * South end: wrapped in the groove of the yellow `3713` `1L` Technic Bush (`~10 mm` diameter) at the bottom of the South Take-Up Reel shaft.
   * Because the Take-Up pulley is smaller (`~2:1` overdrive) and the belt is uncrossed, the Take-Up Reel spins **counter-clockwise** slightly faster than the film feed and **slips gently** as the reel fills—keeping the film taut from an empty 3" core all the way to a full 7" reel!
3. **Cantilevered overhang shims:**
   * Tuck a small scrap of **`~1.3 mm` cardboard/cardstock** underneath the outer ends of the cantilevered East and South outrigger plates so they rest solidly on your table.

---

## 5. Connecting the Raspberry Pi 5 & ULN2003 Driver

1. Set your **Raspberry Pi 5** (in the bottom half of its clear case with the **Active Cooler** attached and top lid left off) on the desk just to the right of the East camera outrigger deck.
2. Plug the 28BYJ-48's white 5-pin connector into the white socket on the green **ULN2003** driver board.
3. Connect **6 Female-to-Female DuPont wires** between the Pi 5 GPIO header and the ULN2003 per **[docs/wiring.md](wiring.md)** (`BCM 17, 27, 22, 23` + `5V` + `GND`).
4. Power on the Pi 5 and continue to **Phase 5 (One-Time Focus & Sprocket Calibration)** in **[docs/getting_started.md](getting_started.md)**!
