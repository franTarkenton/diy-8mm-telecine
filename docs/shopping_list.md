# Shopping List — DIY Technic Standard 8mm Telecine Film Scanner

This shopping list covers every component in [PROJECT_SPEC.md](../PROJECT_SPEC.md), plus the small beginner essentials (power supplies, cables, SD card, and motor-to-Technic coupler) so you don't get stuck mid-build.

Vendors are ordered by preference: **Canadian Distributors first → AliExpress → Amazon.ca / Other**.

> **Estimated Total Budget (CAD, before shipping & tax):** **~\$400 – \$652 CAD** *(or **~\$315 – \$522 CAD** if you offload over Wi-Fi or already own an external USB 3.0 SSD)*.

---

## 1. Raspberry Pi Compute & Camera (Canadian Distributor)

Buy these together from **CanaKit.com** (official Canadian Raspberry Pi distributor, ships from North Vancouver, BC — switch the site currency selector to **CAD**) to save on shipping:

| Item | Notes for Beginners | Where to Buy | Est. CAD |
| :--- | :--- | :--- | :--- |
| **Raspberry Pi 5 — 2GB or 4GB** *(recommended)* | **2GB** (~\$78 CAD) runs `src/scanner.py` at full speed (`< 250 MB` RAM used). **4GB** (~\$110 CAD) gives extra headroom for future desktop/server projects. *(Pi 4 4GB also works if you already own one.)* | [CanaKit — Pi 5 2GB](https://www.canakit.com/raspberry-pi-5-2gb.html) · [CanaKit — Pi 5 4GB](https://www.canakit.com/raspberry-pi-5-4gb.html)<br>*(Alt: [CanaKit — Pi 4 4GB](https://www.canakit.com/raspberry-pi-4-4gb.html))* | \$78 – \$115 |
| **Official 27W (or CanaKit 45W) USB-C PD Power Supply** | Get the **27W (5V 5A)** or **45W PD** supply for Pi 5. Avoid phone chargers—they cause undervoltage warnings with an SSD attached. | [CanaKit — Official 27W PSU](https://www.canakit.com/official-raspberry-pi-5-power-supply-27w-usb-c.html) · [CanaKit — 45W PD PSU](https://www.canakit.com/canakit-5a-raspberry-pi-5-power-supply-with-pd-usb-c.html) | \$18 – \$24 |
| **32GB+ microSD Card (Class 10 / A1/A2)** | Holds Raspberry Pi OS and `src/scanner.py` (get 64GB–128GB if you plan to use Wi-Fi offload instead of an SSD). | [CanaKit — Samsung EVO+ microSD](https://www.canakit.com/samsung-evo-plus-microsd-card-with-raspberry-pi-os.html) | \$12 – \$16 |
| **Raspberry Pi High Quality (HQ) Camera (C/CS-mount, IMX477)** | **Verify 3 things before clicking Buy:** (1) Sensor is **12.3 MP Sony IMX477**, (2) Mount is **C/CS-mount** *(NOT M12!)*, (3) Says **for Raspberry Pi** *(NOT Jetson-only!)*. Official part `#` is **`SC0261`**. Verified drop-in equivalent: **Arducam `B0D3WYQF2Q` 12.3MP IMX477 CS-Mount for Raspberry Pi** (includes C-to-CS adapter + Pi 5 ribbon cable!). | **Verified Amazon.ca:** [Arducam 12.3MP IMX477 (`B0D3WYQF2Q`)](https://www.amazon.ca/dp/B0D3WYQF2Q)<br>**Official (`SC0261`):** [CanaKit](https://www.canakit.com/raspberry-pi-hq-camera.html) · [Newark Canada (`SC0261`)](https://canada.newark.com/search?st=SC0261) · [DigiKey Canada (`SC0261`)](https://www.digikey.ca/en/products/result?keywords=SC0261) | \$70 – \$90 |
| **Camera Cable for Raspberry Pi 5 (22-pin to 15-pin)** | Connects the HQ Camera to the Pi 5's smaller 22-pin camera connector. *(Optional if your Arducam `B0D3WYQF2Q` included cable is long enough for your layout.)* | [CanaKit — Pi 5 Camera Cable](https://www.canakit.com/raspberry-pi-5-camera-cable.html) | \$4 – \$6 |
| **Official Raspberry Pi 5 Active Cooler** | Snap-on heatsink + quiet PWM fan for sustained multi-hour scanning & FFmpeg encoding; leaves the 40-pin GPIO header completely unobstructed. | [CanaKit — Pi 5 Active Cooler](https://www.canakit.com/raspberry-pi-5-active-cooler.html) | \$8 – \$12 |
| **Section 1 Subtotal** | *(Low = Pi 5 2GB + accessories; High = Pi 5 4GB + accessories)* | | **\$190 – \$263** |

---

## 2. Macro Optics (C-Mount Lens & Extension Tubes)

Standard 8mm frames are tiny (4.5 mm × 3.3 mm). A fixed 35mm C-mount CCTV lens + macro extension tubes lets you fill ~80–85% of the HQ Camera sensor sharply.

| Item | What to Look For | Where to Buy | Est. CAD |
| :--- | :--- | :--- | :--- |
| **Official 16mm 10MP C-Mount Lens** *(sharpest)* **or 35mm f/1.7 C-Mount CCTV Lens** *(budget)* | **Best quality (~\$70–\$72 CAD):** Official **16mm 10MP C-mount** lens (1" format, flat-field sharpness, built-in locking screws; use `15 mm` of extension rings + 1 light-tunnel section).<br>**Budget (~\$20–\$35 CAD):** `35mm f/1.7` C-mount (`2/3"` format, stop down to f/5.6–f/8, tape rings to lock). | **Canadian (In Stock):** [CanaKit — Official 16mm 10MP Lens](https://www.canakit.com/raspberry-pi-hq-camera-16mm-telephoto-lens.html) · [PiShop.ca — Official 16mm Lens](https://www.pishop.ca/search.php?search_query=16mm+Telephoto+Lens)<br>**Budget (AliExpress):** [35mm C-mount lens](https://www.aliexpress.com/wholesale?SearchText=35mm+c+mount+lens+cctv+2%2F3) | \$25 – \$75 |
| **C-Mount Macro Extension Tube Ring Set (5mm / 10mm / 20mm)** | Aluminum C-mount (1"-32 TPI) spacer rings. Stack **~15 mm** (`10mm + 5mm`) for the 16mm lens, or **~20–25 mm** for a 35mm lens. | **AliExpress:** [C-mount macro extension rings](https://www.aliexpress.com/wholesale?SearchText=c+mount+macro+extension+tube+ring+set)<br>**Amazon.ca:** [C-mount extension tube](https://www.amazon.ca/s?k=C+mount+macro+extension+tube+5mm+10mm+20mm) | \$10 – \$20 |
| **Section 2 Subtotal** | | | **\$35 – \$95** |

---

## 3. Motion Control & Solderless Wiring

| Item | Notes for Beginners | Where to Buy | Est. CAD |
| :--- | :--- | :--- | :--- |
| **28BYJ-48 5V Stepper Motor + ULN2003 Driver Board** | Buy the **5V** version bundled with the green/blue **ULN2003** breakout board. Buying a 2-pack or 5-pack is cheap and gives you a spare. | **Canadian:** [BC Robotics (motor SKU `ROB-004`)](https://bc-robotics.com/?s=stepper+motor+5v) · [X2 Robotics](https://www.x2robotics.ca/)<br>**AliExpress:** [28BYJ-48 + ULN2003](https://www.aliexpress.com/wholesale?SearchText=28BYJ-48+ULN2003+5V+stepper+motor)<br>**Amazon.ca:** [28BYJ-48 + ULN2003 kit](https://www.amazon.ca/s?k=28BYJ-48+ULN2003+stepper+motor+driver) | \$5 – \$15 |
| **Female-to-Female DuPont Jumper Wires (20cm, 40-pin ribbon)** | You need 6 wires for the ULN2003 (`IN1–IN4`, `5V`, `GND`). Peel off what you need from a 40-pin ribbon. With a Pi 5 + 27W/45W power supply, you can power the ULN2003 straight off the Pi's `5V` pin—no separate motor power supply needed! | **Canadian:** [BC Robotics](https://bc-robotics.com/?s=dupont+jumper+wires) · [Universal-Solder](https://universal-solder.ca/?s=dupont+jumper+wires)<br>**AliExpress:** [Female-to-Female DuPont](https://www.aliexpress.com/wholesale?SearchText=female+to+female+dupont+jumper+wires+20cm) | \$4 – \$8 |
| **5mm × 5mm Flexible Aluminum Shaft Coupler** *(for 28BYJ-48 to Step 23 `12L` worm axle)* | Clamps directly onto both the `5.0 mm` 28BYJ-48 flat motor shaft and the `16.0 mm` exposed West end of the `4.8 mm` LEGO `12L` (`3708`) worm axle across the `32 mm` coupler bay. **DIY hardware-store alternative (~$1):** push `~25 mm` of **`3/16"` (`4.8 mm`) ID clear vinyl tubing** over both shafts and cinch 2 small zip-ties. | **Canadian:** [BC Robotics](https://bc-robotics.com/?s=5mm+shaft+coupler)<br>**Amazon.ca:** [5mm to 5mm flexible shaft coupler](https://www.amazon.ca/s?k=5mm+to+5mm+flexible+shaft+coupler)<br>**AliExpress:** [5mm to 5mm flexible shaft coupler](https://www.aliexpress.com/wholesale?SearchText=5mm+to+5mm+flexible+shaft+coupler) | \$3 – \$8 |
| **Section 3 Subtotal** | | | **\$12 – \$31** |

---

## 4. Illumination & Diffuser

| Item | What to Look For | Where to Buy | Est. CAD |
| :--- | :--- | :--- | :--- |
| **CRI 95+ Bi-Color Mini LED Video Light (USB-C)** | Look for **CRI 95+**, USB-C powered (so it can run continuously plugged into a wall charger without draining the battery), adjustable to **5600K**. Popular choice: **Ulanzi VL49 (Bi-Color or RGB)** or **VIJIM VL81**. | **Amazon.ca:** [Ulanzi VL49 LED Video Light](https://www.amazon.ca/s?k=Ulanzi+VL49)<br>**AliExpress:** [Ulanzi VL49 Bi-Color](https://www.aliexpress.com/wholesale?SearchText=Ulanzi+VL49+bi-color+CRI+95) | \$25 – \$40 |
| **DIY Milk-Jug HDPE Diffuser (`~35 mm × 25 mm`)** | Cut a flat square with scissors from a clean, neutral-white translucent HDPE milk jug (or white plastic bottle). Hold it up to the VL49 first to verify it doesn't add a yellow/blue tint. Because it sits **24 mm behind the film gate**, the macro lens's `<0.5 mm` depth of field completely blurs out any plastic texture. *(Optional upgrade: a 2"×3" `#2447` acrylic sample chip or `Lee 216` diffusion gel swatch.)* | **Recycled (Free!)** — clean white translucent HDPE milk jug | \$0 |
| **Section 4 Subtotal** | | | **\$25 – \$40** |

---

## 5. External Storage (12-Bit RAW/DNG Archive)

Each 12.3 MP 12-bit DNG frame is ~18–24 MB (~70–90 GB per 50-foot / 3,600-frame Standard 8mm reel). A fast USB 3.0 SSD is strongly recommended over writing to the microSD card.

| Item | Notes | Where to Buy | Est. CAD |
| :--- | :--- | :--- | :--- |
| **External USB 3.0 SSD (500GB – 1TB)** | Reliable options: **Crucial X6 / X9**, **Samsung T7**, or **SanDisk Extreme**. | **Canadian:** [Canada Computers](https://www.canadacomputers.com/en/search?s=external+ssd+1tb) · [Memory Express](https://www.memoryexpress.com/Search/Products?Search=external+ssd+1tb)<br>**Amazon.ca:** [1TB External USB 3.0 SSD](https://www.amazon.ca/s?k=external+USB+3.0+SSD+1TB) | \$85 – \$130 |
| **Section 5 Subtotal** | | | **\$85 – \$130** |

---

## 6. Mechanical Frame (Exact Verified LEGO / Compatible Technic Parts)

Our `32×32` + Plate-Outrigger engineering CAD ([cad/telecine_flatbed.ldr](../cad/telecine_flatbed.ldr) & [docs/telecine_lego_booklet.pdf](telecine_lego_booklet.pdf)) uses a standard **`32×32` baseplate (`3811`)** extended with sturdy `2×12` outrigger plates (`>= 4` studs anchored onto the baseplate) so you don't need to buy a `48×48` sheet—while featuring a **Zero-Technic-Plate Full-Thickness Beam Exoskeleton** (`0×` flexing Technic plates!), a **3-Roller "Omega-Wrap" (`G1 → M → G2`, `~226°` wrap) Capstan Drive**, **`40T` (`3649`) Turntable Drive-Pin Reel Hubs**, a **`24T → 8T` Supply Friction Drag Brake**, **full 7-inch (400 ft) horizontal reel clearance**, and **only 1× `5×7` Technic Frame (`64179`)**.

You have two ways to source the Technic structure:
- **Option A — Exact part-by-part match, fast Canadian shipping (BrickLink):** Create a wanted list on [BrickLink.com](https://www.bricklink.com/) using the exact part numbers below and filter stores by **Seller Country: Canada**. *(For a complete piece-by-piece count by color, see [docs/lego_build_guide.md](lego_build_guide.md).)*
- **Option B — Lowest cost bulk + singles (AliExpress):** Order a bulk Technic liftarm/brick kit plus the specific smooth `58090`/`55982` rollers and SNOT gate parts (`87087`/`4070`).

| Component | Exact Verified LEGO Parts & Qty | Where to Buy | Est. CAD |
| :--- | :--- | :--- | :--- |
| **`32×32` Baseplate + Plate Outriggers** | `1× 3811` (`32×32` Baseplate, `25.6 × 25.6 cm`) + **`6× 2445`** (`2×12` Plate: `3×` East Camera deck, `2×` South Take-Up outriggers, `1×` West Stepper outrigger) + thin `~1.3 mm` cardboard shims under overhangs | **Use your existing `32×32` baseplate!** · Plates via **BrickLink (CA)** / bulk stash | \$6 – \$12 |
| **Core Technic Frame, Axles, Gears & Turntable Hubs** | **`1× 64179`** (`5×7` Frame — *only 1 needed!*), `1× 4716` (2L Worm Gear), **`2× 3648`** (24T Gear — gearbox + Supply brake), **`1× 3647`** (8T Gear — Supply 3:1 brake), **`2× 3649`** (40T Gear — Supply & Take-Up reel turntable hubs!), `1× 4185` (Driven Pulley), **`3× 3737`** (10L Axles), **`1× 3708`** (`12L` Axle — Worm shaft protruding `16 mm` West), **`2× 3706`** (6L Axles — Smooth Guides `G1` & `G2`), `1× 3705` (4L Axle — Supply 8T brake), **`11× 3713`** (1L Bush — `9×` gray [top & bottom locks] + `2×` yellow), **`46× 2780`** (2L Black Friction Pins), **`7× 6558`** (3L Blue Friction Pins — frame + Supply/Take-Up 3-layer through-pins) | **BrickLink (CA):** Search exact IDs (`64179`, `3649`, `3647`, `4716`, `3648`, `3708`, `3737`, etc.)<br>**AliExpress:** Technic gear/axle/pin pack | \$18 – \$28 |
| **Full-Thickness Technic Beams & Cross Blocks *(Zero Technic Plates!)*** | `2× 3895` (`1×12` East Track Rails), `4× 3894` (`1×6` Gearbox Walls), `8× 3701` (`1×4` Technic Brick Tower Anchors), **`8× 32523`** (`1×3` LBG Beam — Supply & Take-Up tower uprights), **`8× 32316`** (`1×5` DBG Beam — `4×` Lower + `4×` Upper 3-rail cross-ties), **`8× 32524`** (`1×7` Beam — `4×` LBG vertical exoskeleton towers + `2×` DBG Take-Up beams + `2×` DBG Center `M` bearing rails), **`4× 40490`** (`1×9` DBG Beam — Lower & Upper North `G1` & South `G2` bearing rails), **`2× 32525`** (`1×11` DBG Beam — Supply beams), **`2× 32526`** (`3×5` Bent 90° LBG L-Beams — worm bearings), **`8× 48989`** (Cross Block `1×3` w/ 4 Pins) | **BrickLink (CA)** / **AliExpress** Technic Beam Pack | \$16 – \$26 |
| **3-Roller Omega Capstan Tire & Smooth Guide Rims** | `1× 58090` (Flat-Sidewall `30.4×14 VR` Rubber Tire on `M` at `col 9.0`) + **`3× 55982`** (`14×18` Axle-Hole Wheel Rims — `1×` inside `58090` on `M` + `2×` bare smooth `16.8 mm` Omega Guides `G1` & `G2` at `col 12.0`) + thin `#16` silicone rubber band (Take-Up slip-clutch belt) | **BrickLink (CA):** `58090` + `55982` | \$5 – \$9 |
| **Precision 1.6 mm SNOT Film Gate + Black Light Tunnel** | **SNOT Gate:** `2× 87087`, `2× 4070`, `10× 3024`, `4× 3070b`, `2× 2431` (All Black) + `1× 2431` Yellow belt marker<br>**Pedestals & 32 mm Tunnel:** `21× 3001` (`20×` Black, `1×` Dark Gray), `40× 3010` (Black `1×4`), `6× 3795` (Black `2×6` Plate), `13× 3020` (`8×` Black, `4×` Light Gray, `1×` Blue `2×4` Plate) | **BrickLink (CA):** Filter by Color: Black + Light/Dark Bluish Gray<br>**AliExpress:** Black bricks/plates + SNOT bricks | \$16 – \$28 |
| **Section 6 Subtotal** | *(Total mechanical structure: 245 real LEGO pieces + 2 diffuser stand-in slots)* | | **\$61 – \$103** |

---

## Cost Summary (CAD, before shipping & tax)

| Category | Est. Low (CAD) | Est. High (CAD) |
| :--- | ---: | ---: |
| 1. Raspberry Pi Compute & HQ Camera | \$190 | \$263 |
| 2. Macro Optics (16mm/35mm C-Mount + Tubes) | \$35 | \$95 |
| 3. Motion Control & Solderless Wiring | \$12 | \$31 |
| 4. Illumination & Diffuser | \$25 | \$40 |
| 5. External USB 3.0 SSD (500GB – 1TB) | \$85 | \$130 |
| 6. Mechanical Frame (Exact Verified Technic Parts) | \$61 | \$103 |
| **Grand Total** | **\$408** | **\$662** |
| *Grand Total (Wi-Fi offload / already own SSD)* | *\$323* | *\$532* |

---

## Optional Upgrades (Not Needed to Start)

| Item | When You'd Actually Need It | Where to Buy | Est. CAD |
| :--- | :--- | :--- | :--- |
| **Dedicated 5V Motor Power Adapter** | **Not needed on a Raspberry Pi 5 with the 27W/45W PSU** (especially if offloading frames over Wi-Fi): the 28BYJ-48 only draws `~150–250 mA` while stepping and `0 mA` during capture (`release_coils_on_capture = True`), so the Pi 5's `5V` GPIO pin handles it cleanly with just your Female-to-Female DuPont wires. Only consider adding a separate 5V 2A barrel supply + screw-terminal adapter (+ Male-to-Female wires) if you're running a **Pi 4 on a tight 15W supply with a bus-powered USB 3.0 SSD** and ever see undervoltage warnings. | **Canadian:** [BC Robotics](https://bc-robotics.com/?s=5v+power+supply)<br>**Amazon.ca:** [5V 2A barrel power supply + screw terminal](https://www.amazon.ca/s?k=5V+2A+power+supply+DC+barrel+screw+terminal) | \$10 – \$15 |

---

## Suggested Order Strategy for a First-Time Builder

1. **Order AliExpress items first** (Technic parts, 35mm C-mount lens, macro extension rings, and 5mm-to-Technic coupler) since they take 2–3 weeks to arrive in Canada.
2. **Order your Canadian electronics bundle** from **CanaKit.com** (Raspberry Pi 5 2GB/4GB, HQ Camera, Pi 5 camera cable, Active Cooler, power supply, microSD) + **BC Robotics / Elmwood Electronics** (28BYJ-48 + ULN2003, DuPont wires).
3. **Grab the LED light and USB 3.0 SSD** from **Amazon.ca / Canada Computers** once you're ready to assemble, and cut your `~35 × 25 mm` diffuser square from a clean white milk jug.
