# Shopping List — DIY Technic Standard 8mm Telecine Film Scanner

This shopping list covers every component in [PROJECT_SPEC.md](../PROJECT_SPEC.md), plus the small beginner essentials (power supplies, cables, SD card, and motor-to-Technic coupler) so you don't get stuck mid-build.

Vendors are ordered by preference: **Canadian Distributors first → AliExpress → Amazon.ca / Other**.

> **Estimated Total Budget (CAD, before shipping & tax):** **~\$386 – \$590 CAD** *(or **~\$301 – \$460 CAD** if you already own an external USB 3.0 SSD)*.

---

## 1. Raspberry Pi Compute & Camera (Canadian Distributor)

Buy these together from **PiShop.ca** (official Canadian Raspberry Pi distributor, ships from Ottawa, ON) to save on shipping:

| Item | Notes for Beginners | Where to Buy | Est. CAD |
| :--- | :--- | :--- | :--- |
| **Raspberry Pi 5 (4GB)** *(recommended for speed & future projects)* **or Pi 4 (4GB)** | Pi 5 is 2–3× faster and adds a power button + PCIe header, requiring the Pi 5 camera cable and Active Cooler below. Pi 4 uses the standard ribbon cable included with the HQ Camera. | [PiShop.ca — Pi 5 4GB](https://www.pishop.ca/search.php?search_query=Raspberry+Pi+5+4GB) / [PiShop.ca — Pi 4 4GB](https://www.pishop.ca/search.php?search_query=Raspberry+Pi+4+4GB) | \$75 – \$85 |
| **Official Raspberry Pi USB-C Power Supply** | Get the **27W (5V 5A)** for Pi 5, or **15W (5V 3A)** for Pi 4. Avoid phone chargers—they cause undervoltage warnings with an SSD attached. | [PiShop.ca — Power Supplies](https://www.pishop.ca/search.php?search_query=Official+Power+Supply+USB-C) | \$12 – \$18 |
| **32GB+ microSD Card (Class 10 / A1)** | Holds Raspberry Pi OS and `src/scanner.py`. (Or grab a Pi Starter Kit if you also need a micro-HDMI cable.) | [PiShop.ca — microSD](https://www.pishop.ca/search.php?search_query=microSD+32GB) | \$12 – \$15 |
| **Raspberry Pi High Quality (HQ) Camera (C/CS-mount, IMX477)** | Make sure you get the **C/CS-mount** version (NOT the M12 version). Includes the C-to-CS adapter ring and a 15-pin ribbon cable. | [PiShop.ca — HQ Camera](https://www.pishop.ca/search.php?search_query=High+Quality+Camera) | \$70 – \$75 |
| *(Pi 5 Only)* **Camera Cable for Raspberry Pi 5 (22-pin to 15-pin, 300mm)** | Only needed if you chose Raspberry Pi 5. | [PiShop.ca — Pi 5 Camera Cable](https://www.pishop.ca/search.php?search_query=Camera+Cable+for+Raspberry+Pi+5) | \$0 – \$5 |
| *(Pi 5 Only)* **Official Raspberry Pi 5 Active Cooler** | Snap-on heatsink + quiet PWM fan for sustained multi-hour scanning & FFmpeg encoding; leaves the 40-pin GPIO header completely unobstructed. | [PiShop.ca — Pi 5 Active Cooler](https://www.pishop.ca/search.php?search_query=Raspberry+Pi+5+Active+Cooler) | \$0 – \$8 |
| **Section 1 Subtotal** | *(Low = Pi 4; High = Pi 5 + cable + cooler)* | | **\$169 – \$206** |

---

## 2. Macro Optics (C-Mount Lens & Extension Tubes)

Standard 8mm frames are tiny (4.5 mm × 3.3 mm). A fixed 35mm C-mount CCTV lens + macro extension tubes lets you fill ~80–85% of the HQ Camera sensor sharply.

| Item | What to Look For | Where to Buy | Est. CAD |
| :--- | :--- | :--- | :--- |
| **35mm f/1.6 or f/1.7 C-Mount Manual CCTV Lens** | Look for manual focus + manual iris with **locking thumbscrews** (e.g., Fujinon, Computar, or generic 35mm C-mount industrial/machine-vision lens). | **AliExpress:** [35mm C-mount lens](https://www.aliexpress.com/wholesale?SearchText=35mm+c+mount+lens+cctv+locking)<br>**Amazon.ca:** [35mm C-mount CCTV lens](https://www.amazon.ca/s?k=35mm+C-mount+CCTV+lens+f1.7) | \$25 – \$55 |
| **C-Mount Macro Extension Tube Ring Set (5mm / 10mm / 20mm)** | Aluminum C-mount (1"-32 TPI) spacer rings. You will typically stack ~15mm–25mm between the lens and the HQ Camera to focus close enough for 8mm film. | **AliExpress:** [C-mount macro extension rings](https://www.aliexpress.com/wholesale?SearchText=c+mount+macro+extension+tube+ring+set)<br>**Amazon.ca:** [C-mount extension tube](https://www.amazon.ca/s?k=C+mount+macro+extension+tube+5mm+10mm+20mm) | \$10 – \$20 |
| **Section 2 Subtotal** | | | **\$35 – \$75** |

---

## 3. Motion Control & Solderless Wiring

| Item | Notes for Beginners | Where to Buy | Est. CAD |
| :--- | :--- | :--- | :--- |
| **28BYJ-48 5V Stepper Motor + ULN2003 Driver Board** | Buy the **5V** version bundled with the green/blue **ULN2003** breakout board. Buying a 2-pack or 5-pack is cheap and gives you a spare. | **Canadian:** [BC Robotics (motor SKU `ROB-004`)](https://bc-robotics.com/?s=stepper+motor+5v) · [X2 Robotics](https://www.x2robotics.ca/)<br>**AliExpress:** [28BYJ-48 + ULN2003](https://www.aliexpress.com/wholesale?SearchText=28BYJ-48+ULN2003+5V+stepper+motor)<br>**Amazon.ca:** [28BYJ-48 + ULN2003 kit](https://www.amazon.ca/s?k=28BYJ-48+ULN2003+stepper+motor+driver) | \$5 – \$15 |
| **Female-to-Female DuPont Jumper Wires (20cm, 40-pin ribbon)** | You need 6 wires for the ULN2003 (`IN1–IN4`, `5V`, `GND`). Peel off what you need from a 40-pin ribbon. | **Canadian:** [BC Robotics](https://bc-robotics.com/?s=dupont+jumper+wires) · [Elmwood Electronics](https://elmwoodelectronics.ca/search?q=female+to+female+jumper+wires) · [Universal-Solder](https://universal-solder.ca/?s=dupont+jumper+wires)<br>**AliExpress:** [Female-to-Female DuPont](https://www.aliexpress.com/wholesale?SearchText=female+to+female+dupont+jumper+wires+20cm) | \$4 – \$8 |
| **Dedicated 5V Motor Power Adapter (Recommended)** | Keeps motor noise off the Pi's 5V rail while writing to the USB 3.0 SSD. Easiest solderless setup: a **5V 2A barrel power supply** + **DC barrel-to-screw-terminal adapter** + **Male-to-Female DuPont wires** (or a 5V MB102 breadboard power module). | **Canadian:** [BC Robotics](https://bc-robotics.com/?s=5v+power+supply) · [Elmwood Electronics](https://elmwoodelectronics.ca/search?q=breadboard+power+supply)<br>**Amazon.ca:** [MB102 5V breadboard power module](https://www.amazon.ca/s?k=MB102+breadboard+power+supply+5V) | \$8 – \$15 |
| **5mm × 5mm Flexible Aluminum Shaft Coupler** *(for 28BYJ-48 to Step 16 `10L` axle)* | Clamps directly onto both the `5.0 mm` 28BYJ-48 flat motor shaft and the `4.8 mm` LEGO `10L` cross-axle while flexing to absorb slight alignment error. **DIY hardware-store alternative (~$1):** push `~25 mm` of **`3/16"` (`4.8 mm`) ID clear vinyl tubing** over both shafts and cinch 2 small zip-ties. | **Canadian:** [BC Robotics](https://bc-robotics.com/?s=5mm+shaft+coupler)<br>**Amazon.ca:** [5mm to 5mm flexible shaft coupler](https://www.amazon.ca/s?k=5mm+to+5mm+flexible+shaft+coupler)<br>**AliExpress:** [5mm to 5mm flexible shaft coupler](https://www.aliexpress.com/wholesale?SearchText=5mm+to+5mm+flexible+shaft+coupler) | \$3 – \$8 |
| **Section 3 Subtotal** | | | **\$19 – \$46** |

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

Our `32×32` + Plate-Outrigger engineering CAD ([cad/telecine_flatbed.ldr](../cad/telecine_flatbed.ldr) & [docs/telecine_lego_booklet.pdf](telecine_lego_booklet.pdf)) uses a standard **`32×32` baseplate (`3811`)** extended with sturdy `2×12` & `2×8` outrigger plates (`>= 4` studs anchored onto the baseplate) so you don't need to buy a `48×48` sheet—while still guaranteeing **zero brick collisions, full 7-inch (400 ft) horizontal reel clearance, a precision 1.6 mm smooth SNOT film gate, dual-wall worm-axle support, and only 1× `5×7` Technic Frame (`64179`)**.

You have two ways to source the Technic structure:
- **Option A — Exact part-by-part match, fast Canadian shipping (BrickLink):** Create a wanted list on [BrickLink.com](https://www.bricklink.com/) using the exact part numbers below and filter stores by **Seller Country: Canada**. *(For a complete piece-by-piece count by color, see [docs/lego_build_guide.md](lego_build_guide.md).)*
- **Option B — Lowest cost bulk + singles (AliExpress):** Order a bulk Technic liftarm/brick kit plus the specific smooth `58090`/`55982` rollers and SNOT gate parts (`87087`/`4070`).

| Component | Exact Verified LEGO Parts & Qty | Where to Buy | Est. CAD |
| :--- | :--- | :--- | :--- |
| **`32×32` Baseplate + Plate Outriggers** | `1× 3811` (`32×32` Baseplate, `25.6 × 25.6 cm`) + `3× 2445` (`2×12` Plate, East Camera deck) + `2× 3034` (`2×8` Plate, South Take-Up outriggers) + `4× 3022` (`2×2` Plate height compensation) + thin `~1.3 mm` cardboard shims under overhangs | **Use your existing `32×32` baseplate!** · Plates via **BrickLink (CA)** / bulk stash | \$6 – \$12 |
| **Core Technic Frame, Axles, Gears & Pulleys** | **`1× 64179`** (`5×7` Frame — *only 1 needed!*), `1× 4716` (2L Worm Gear), `1× 3648` (24T Gear), `1× 4185` (Driven Pulley), `4× 3737` (10L Axles), `1× 3705` (4L Axle), `8× 3713` (1L Bush — `7×` gray + `1×` yellow for `~2:1` Take-Up overdrive), `5× 2780` (Black Pins — `4×` frame + `1×` moving arm tension pin), **`2× 32002`** (Tan `3/4` Technic Pin — snug fit for thin `3738` plates!), `1× 32524` (`1×7` Liftarm) | **BrickLink (CA):** Search exact IDs (`64179`, `32002`, `4716`, `3648`, `3737`, etc.)<br>**AliExpress:** Technic gear/axle/pin pack | \$15 – \$25 |
| **Technic Bricks & Bearing Plates** | `2× 3895` (`1×12` East Camera Track Rails), `6× 3894` (`1×6` Gearbox Walls), `6× 3738` (`2×8` Technic Plates w/ Holes) | **BrickLink (CA)** / **AliExpress** | \$10 – \$18 |
| **Smooth Flat-Profile Pinch Rollers (2×)** | `2× 58090` (Flat-Sidewall `30.4×14 VR` Rubber Tires) + `2× 55982` (`14×18` Axle-Hole Wheel Rims) + thin `#16` silicone rubber bands | **BrickLink (CA):** `58090` + `55982` | \$4 – \$8 |
| **Precision 1.6 mm SNOT Film Gate + Black Light Tunnel** | **SNOT Gate:** `2× 87087`, `2× 4070`, `10× 3024`, `4× 3070b`, `2× 2431` (All Black)<br>**Pedestals & 32 mm Tunnel:** `25× 3001` (`24×` Black, `1×` Dark Gray), `40× 3010` (Black `1×4`), `11× 3003` (`2×2` Gray), `8× 3004` (`1×2` Gray), `6× 3795` (Black `2×6` Plate), `9× 3020` (`6×` Black, `2×` Light Gray, `1×` Blue `2×4` Plate) | **BrickLink (CA):** Filter by Color: Black + Light/Dark Bluish Gray<br>**AliExpress:** Black bricks/plates + SNOT bricks | \$18 – \$30 |
| **Section 6 Subtotal** | *(Total mechanical structure: 173 real LEGO pieces + 2 diffuser stand-in slots)* | | **\$53 – \$93** |

---

## Cost Summary (CAD, before shipping & tax)

| Category | Est. Low (CAD) | Est. High (CAD) |
| :--- | ---: | ---: |
| 1. Raspberry Pi Compute & HQ Camera | \$169 | \$206 |
| 2. Macro Optics (35mm C-Mount + Tubes) | \$35 | \$75 |
| 3. Motion Control & Solderless Wiring | \$19 | \$46 |
| 4. Illumination & Diffuser | \$25 | \$40 |
| 5. External USB 3.0 SSD (500GB – 1TB) | \$85 | \$130 |
| 6. Mechanical Frame (Exact Verified Technic Parts) | \$53 | \$93 |
| **Grand Total** | **\$386** | **\$590** |
| *Grand Total (if you already own an SSD)* | *\$301* | *\$460* |

---

## Suggested Order Strategy for a First-Time Builder

1. **Order AliExpress items first** (Technic parts, 35mm C-mount lens, macro extension rings, and 5mm-to-Technic coupler) since they take 2–3 weeks to arrive in Canada.
2. **Order your Canadian electronics bundle** from **PiShop.ca** (Raspberry Pi 4/5, HQ Camera, power supply, microSD) + **BC Robotics / Elmwood Electronics** (28BYJ-48 + ULN2003, DuPont wires).
3. **Grab the LED light and USB 3.0 SSD** from **Amazon.ca / Canada Computers** once you're ready to assemble, and cut your `~35 × 25 mm` diffuser square from a clean white milk jug.
