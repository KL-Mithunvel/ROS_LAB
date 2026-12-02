# tunnel_rig on a Raspberry Pi 5 (`klmpi`)

Replaces the ESP32: the Pi drives the same Cytron MDD3A and speaks the **same UDP protocol**
(`"<seq>:<cmd>"` -> `"<seq>,<rssi>,<speed>,<last>"`, port 4210), so `control_panel.py` works unchanged.
The Pi is wired to the router by Ethernet (no Wi-Fi hop). Status: **written + unit-tested on the PC;
not yet run on the Pi** (the Pi was unreachable when this was written).

## Wiring (Pi 5 40-pin header -> MDD3A signal header)

| Pi pin | GPIO (BCM) | MDD3A | Role |
|---|---|---|---|
| 32 | GPIO12 | M1A | Left forward PWM |
| 33 | GPIO13 | M1B | Left reverse PWM |
| 34 | GND | GND | Common ground (required) |
| 35 | GPIO19 | M2A | Right forward PWM |
| 36 | GPIO16 | M2B | Right reverse PWM |

Battery -> MDD3A POWER (+ via fuse, - direct), 470-1000 uF across the battery terminals. Left motors in
parallel on M1A/M1B, right on M2A/M2B. The MDD3A has no 5 V output: power the Pi from its own supply.
Boot-time pulls on these GPIOs are low, so the motors stay off while the Pi starts.

## Deploy (from the PC, with the Pi reachable; the Tile notes list `192.168.1.11` on the D-Link LAN)

```
ssh klm@192.168.1.11 "mkdir -p ~/tunnel_rig_pi"
scp pi/rig_logic.py pi/rig_server.py pi/rig_config.yaml pi/requirements.txt pi/tunnel-rig.service klm@192.168.1.11:tunnel_rig_pi/
ssh klm@192.168.1.11
  sudo apt install -y python3-gpiozero python3-lgpio python3-yaml
  cd ~/tunnel_rig_pi && python3 rig_server.py        # try by hand first, wheels off the ground
```

Then in `panel_config.yaml` set `host: 192.168.1.11` and run the panel. Once happy, enable on boot:

```
sudo cp ~/tunnel_rig_pi/tunnel-rig.service /etc/systemd/system/
sudo systemctl daemon-reload && sudo systemctl enable --now tunnel-rig
```

## USB camera (optional, `cam_server.py`)

A USB webcam on the Pi, streamed as MJPEG to the panel's **USB camera** box (**Camera on**). It runs as its own
process, so a camera fault can never stop the motor failsafe in `rig_server.py`.

```
scp pi/cam_logic.py pi/cam_server.py pi/cam_config.yaml pi/tunnel-cam.service klm@192.168.1.11:tunnel_rig_pi/
ssh klm@192.168.1.11
  sudo apt install -y python3-opencv v4l-utils
  v4l2-ctl --list-devices                         # set `device` in cam_config.yaml to the /dev/videoN number
  cd ~/tunnel_rig_pi && python3 cam_server.py     # check http://192.168.1.11:8081/stream in a browser
  sudo cp tunnel-cam.service /etc/systemd/system/ && sudo systemctl daemon-reload && sudo systemctl enable --now tunnel-cam
```

Settings in `cam_config.yaml`: `width`, `height`, `fps` (15), `jpeg_quality` (70; lower = less bandwidth),
`http_port` (8081, must match `usb_camera_port` in the panel). Stop it with Ctrl+C / `systemctl stop`, not a hard
kill: cheap UVC cameras can wedge until replugged.

## Notes

- `gpiozero` + `lgpio` is required on the Pi 5 (`RPi.GPIO` does not work). PWM is software (1 kHz).
- Direction: flip `invert_left` / `invert_right` in `rig_config.yaml` if a side runs backwards.
- Failsafe: no drive command for 500 ms stops the motors; SIGTERM / Ctrl+C also zero all outputs.
- `rssi_report` is a fixed value because the link is wired.
- Tests (PC): `cd tunnel_rig && .venv\Scripts\python -m pytest`.
