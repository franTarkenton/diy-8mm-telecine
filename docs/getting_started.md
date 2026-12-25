# Getting Started — From Unboxing to Your First 8mm Scan

This walkthrough covers everything from opening your boxes to scanning your first Standard 8mm reel—no soldering, no custom firmware, and zero guesswork.

> **Before you start:** Make sure you have everything from [docs/shopping_list.md](shopping_list.md). Always **power off and unplug the Raspberry Pi** before plugging or unplugging the camera ribbon cable or GPIO jumper wires.

---

## Phase 1 — Boot the Raspberry Pi 5 (~15 min)

1. **Install the Active Cooler:** Snap the Official Raspberry Pi 5 Active Cooler onto the Pi 5 PCB using its two spring pins and plug its tiny 4-pin fan connector into the `FAN` header on the board.
2. **Seat the Pi in the bottom case half:** Drop the Pi 5 into the bottom shell of the clear case and **leave the top lid off** so your GPIO DuPont wires and camera ribbon cable have clean, unpinched access.
3. **Insert the microSD card:**
   * If you bought the CanaKit kit, the Samsung EVO+ microSD card already has **Raspberry Pi OS** pre-flashed.
   * If you're flashing a blank card on your PC/Mac, use the free [Raspberry Pi Imager](https://www.raspberrypi.com/software/) and choose **Raspberry Pi OS (64-bit, Desktop)** for Raspberry Pi 5.
4. **Connect peripherals & power on:**
   * Plug your **micro-HDMI** cable into `HDMI0` (closest to the USB-C power port) and your monitor.
   * Plug in a USB keyboard and mouse.
   * Plug in the **27W / 45W USB-C PD power supply** last.
5. **Finish the setup wizard:** Connect to your **5 GHz Wi-Fi**, set your username/password, and let it update packages.
   * *(Optional)* Enable **SSH** and **VNC / Raspberry Pi Connect** in **Preferences → Raspberry Pi Configuration → Interfaces** so you can control the Pi from your main laptop later without needing a monitor attached.

---

## Phase 2 — Bench-Test Camera & Stepper Motor on Your Desk (~15 min)

Always test the camera and motor loose on your desk before putting them into LEGO—troubleshooting is 10× easier when everything is right in front of you.

### 2A. Test the Camera (`IMX477` HQ Camera + 16mm Lens)
1. **Shut down & unplug** the Raspberry Pi 5.
2. **Connect the Pi 5 Camera Cable (`22-pin` to `15-pin`):**
   * On the **Pi 5**, lift the latch on **`CAM/DISP 0`**, slide the narrow 22-pin end in with the **metal contacts facing the Ethernet/USB ports** (away from the HDMI ports), and press the latch down snugly.
   * On the **Arducam `B0D3WYQF2Q` / Official HQ Camera**, lift the black latch, slide the wider 15-pin end in with **metal contacts facing the PCB**, and press the latch down.
3. **Assemble the optical stack (finger-tight):**
   * Camera CS-mount → included **5mm C-to-CS adapter ring** → **`10mm` + `5mm` C-mount macro extension rings** → **Official 16mm 10MP C-mount lens** (unscrew the lens cap!).
4. **Boot the Pi 5** and open a Terminal.
5. **Enable the IMX477 overlay (if using Arducam `B0D3WYQF2Q`):**
   ```bash
   sudo nano /boot/firmware/config.txt
   ```
   Under `[all]` at the bottom, make sure you have (include `,cam0` when plugged into `CAM/DISP 0` on Pi 5, or omit `,cam0` if using `CAM/DISP 1`):
   ```ini
   camera_auto_detect=0
   dtoverlay=imx477,cam0
   ```
   Save (`Ctrl+O`, `Enter`, `Ctrl+X`) and reboot (`sudo reboot`).
6. **Verify live video:**
   ```bash
   rpicam-hello -t 0
   ```
   *(If you're connected remotely over **Raspberry Pi Connect** or **VNC** without a monitor attached, run `rpicam-hello -t 0 --qt-preview` so the preview renders in a normal desktop window.)*
   Hold a textured object (like a printed page or coin) ~25–30 mm in front of the 16mm lens—you should see a sharp live preview window! Press `Ctrl+C` to stop.

### 2B. Test the Stepper Motor (`28BYJ-48` + `ULN2003`)
1. **Shut down & unplug** the Raspberry Pi 5.
2. **Plug the motor's white 5-pin connector** into the white socket on the green **ULN2003** driver board (it only fits one way).
3. **Connect 6 Female-to-Female DuPont wires** between the Pi 5 GPIO pins and the ULN2003 board per [docs/wiring.md](wiring.md) *(visual diagram: [docs/wiring_diagram.html](wiring_diagram.html))*:
   * `IN1` → **GPIO 17** (Physical Pin 11)
   * `IN2` → **GPIO 27** (Physical Pin 13)
   * `IN3` → **GPIO 22** (Physical Pin 15)
   * `IN4` → **GPIO 23** (Physical Pin 16)
   * `+` (`5V`) → **5V Power** (Physical Pin 2 or 4)
   * `-` (`GND`) → **Ground** (Physical Pin 6 or 9)
4. **Boot the Pi 5** and run the quick bench-test command in [docs/wiring.md](wiring.md) — you should see the 4 red LEDs on the ULN2003 chase in sequence and feel/see the metal motor shaft turn smoothly.

---

## Phase 3 — Install the Scanner Software on the Pi (~5 min)

Open a Terminal on the Pi 5 and run:

```bash
# Install uv (fast Python environment manager)
curl -LsSf https://astral.sh/uv/install.sh | sh
source ~/.local/bin/env

# Clone this project
git clone https://github.com/franTarkenton/diy-8mm-telecine.git
cd diy-8mm-telecine

# Install system camera + GPIO bindings (picamera2/libcamera/lgpio come via apt)
sudo apt update
sudo apt install -y python3-picamera2 python3-opencv python3-gpiozero python3-lgpio
```

Verify the script starts cleanly in dry-run mode (`uv run` automatically creates `.venv` and syncs dependencies):
```bash
uv run python src/scanner.py --dry-run --max-frames 5
```

---

## Phase 4 — Build the LEGO Flatbed & Drop In Hardware (~1–2 hrs)

1. Follow the 73-page visual PDF booklet: **[docs/telecine_lego_booklet.pdf](telecine_lego_booklet.pdf)** *(and cross-reference part IDs in [docs/lego_build_guide.md](lego_build_guide.md))*.
2. Follow the illustrated **[Non-LEGO Hardware Integration Guide](hardware_integration_guide.md)** to mount the HQ Camera + 16mm lens, 28BYJ-48 motor + `5mm × 5mm` coupler, Ulanzi VL49 + milk-jug diffuser, `40T` turntable reel hubs + `24T → 8T` Supply brake, and the Zero-Cantilever 3-Rail Full-Box 3-Roller Omega-Wrap (`G1 → M → G2`) capstan threading + uncrossed Take-Up belt.

---

## Phase 5 — One-Time Focus & Sprocket Calibration (~15 min)

Launch calibration mode with a live preview window:

```bash
uv run python src/scanner.py --calibrate --show-debug
```

1. **Framing:** Slide the camera sled East/West on its LEGO track rails until **one full Standard 8mm frame + its adjacent sprocket hole** fills ~80–85% of the view.
2. **Focus & Aperture:**
   * Open the 16mm lens aperture to **f/1.4** so focus snaps clearly, twist the focus ring until the **film grain** is razor-sharp, then stop the aperture down to **f/5.6 – f/8**.
   * Tighten both **locking thumbscrews** on the 16mm lens so focus and aperture can't drift mid-reel.
3. **Sprocket ROI:** Confirm the on-screen alignment box cleanly highlights the bright backlit sprocket hole as you advance a few test frames.

---

## Phase 6 — Scan & Offload to Your Main Computer

Start a capture run:

```bash
uv run python src/scanner.py --output-dir ./captures/reel_01
```

* `scanner.py` steps the film forward frame-by-frame, centers the sprocket hole, waits `0.35 s` for zero vibration, releases motor coils, captures a full-res 12-bit RAW `.dng` frame, and loops automatically until the end of the reel (or `Ctrl+C`).
* **Planned Phase 2 Software Upgrade (Wi-Fi Offloader):** Once your first test reel looks great, we'll add a lightweight background offloader process on the Pi that copies each verified `.dng` over Wi-Fi to your main PC/NAS and deletes the local copy automatically—so you can scan unlimited reels using just the microSD card as a rolling buffer, then assemble final 16/18 fps movies on your faster computer.
