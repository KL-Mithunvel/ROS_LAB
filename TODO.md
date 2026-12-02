# TODO

## In Progress

- [ ] Run `setup/install.sh` on a clean Ubuntu 22.04 and 24.04 VM/container; fix whatever breaks (only syntax + `--dry-run` checked so far)

- [ ] Work through `learn/foundations/01-linux-and-shell.md` and practice each command in a real terminal
- [ ] Verify the Track B guides against a live ROS 2 Jazzy + Gazebo Harmonic environment
      (written against docs/source, not yet run end to end — no Linux box in this session)

### Beetle patrol app (2026-10-28)

Code: `beetle_patrol/` (pure logic done, 35 pytest tests pass: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest beetle_patrol`).
Robot 192.168.0.154 (`veerobot`, key `~/.ssh/beetlebot_ed25519`, creds in gitignored `beetle_patrol/secrets.env`).

- [x] Robot: fixed OpenCV (moved user-site NumPy 2.5.3 to `~/.local/numpy2_backup`); built `explore_lite` in `~/patrol_ws`; installed `ros-jazzy-compressed-image-transport`
- [x] Logic: `heatmap.py`, `priority.py`, `motion.py`, `fusion.py`, `config.py` + `patrol.yaml`/`zones.yaml`
- [x] `patrol/engine.py`, `patrol/bag.py`, `patrol_node.py` written (46 tests pass; the node compiles but has NOT been run end to end - needs map + Nav2 on the robot)
- [x] Laptop <-> robot comms verified (Humble <-> Jazzy, domain 155): scan/imu/camera/odom/tf received; arm/disarm services answer
- [x] Diagnosed `/lyra/armed` flapping: domain 155 is **shared with another BeetleBot** (all nodes doubled, 4 publishers). Moved my robot to private domain **154** (`~/patrol_logs/start_base.sh`). Earlier arm/disarm calls on 155 may have hit the other robot
- [x] Rebooted robot (2026-10-28), started ONE stack on domain 154: 13 nodes, no duplicates; arm/disarm verified (`/lyra/armed` True 40/43 after arm, one flip, then steady; all False after disarm). **No motion command sent yet**
- [x] Motion test (2026-10-28, domain 154): arm -> 0.1 m/s on `/cmd_vel_nav` for 1 s -> disarm. Gate passed it to `/cmd_vel` (26 msgs, max 0.100); robot stopped, odom vx ~0, `/lyra/armed` False. **Odometry reported only 0.027 m (peak 0.049 m/s) for ~0.10 m commanded** - check by eye / tape measure whether the robot or the odometry is short
- [ ] Robot rebooted a 2nd time at 07:15 with no sudo/cron entry (clean shutdown, power OK) - find out if someone did it
- [ ] `/etc/systemd/system/lyra_base.service` ExecStart is mangled (restart loop, ~600 restarts) - ask before fixing
- [x] Settings retuned for the **3 m x 3 m test area** (3x3 zones of 1 m, visit radius 0.5, max_age 120 s ...); grid validation added (risk/blocked cells outside the grid now error); 48 tests pass
- [ ] After the first map: check `zones.yaml` `origin` (assumes robot starts mid-room) and fix it
- [ ] Nav2 on the robot: `robot_radius` 0.15 is smaller than the robot (~0.26 half-diagonal), `desired_linear_vel` 0.4 is fast for 3 m - decide whether to override for the test (not changed)
- [x] README written: `beetle_patrol/README.md`
- [ ] Camera streams ~56 Hz x 29 KB (~1.6 MB/s) - throttle on the robot or in the node before patrolling over Wi-Fi
- [ ] Robot log noise: EKF "failed to meet update rate", wheel-odom "Encoder spike" warnings while stationary; odom shows v=-0.02 at rest
- [ ] Humble CLI prints "sequence size exceeds remaining buffer" against Jazzy (harmless for rclpy; `ros2 topic hz` unreliable) - consider Jazzy on the laptop
- [ ] Control test with motion (needs clear floor + you present), then run SLAM + explore_lite, then patrol
- [ ] `sim/` fake robot + warehouse, then `beetle_gui.py` (heatmap, warnings, decision panel, E-STOP)
- [ ] Robot-side launch file for patrol (SLAM/Nav2/camera + `~/patrol_ws` sourcing)
- [ ] Laptop has ROS **Humble**, robot **Jazzy** - verify topics/msgs interoperate; `explore_lite` never run yet
- [ ] Later: ORB-SLAM hook; line-of-sight visit check; set real zones after the lab map is made

### Waypoint mission (Acrux) — verify in the lab (planned 2026-10-12)

Plan: `waypoint_mission/GUIDE.md`; code: `waypoint_mission/`; record: `waypoint_mission/LAB-RECORD.md`. The state
machine is pytest-tested; **everything ROS-side is written but never run.** Open items are
tracked with a result column in guide §14 — fill them in there as you go.

- [x] Built the offline tooling (2026-10-13): `lab_preflight.py`, `survey_spots.py`,
      `launch/localization.launch.py`; 87 pytest tests pass. Lab steps below now just *run* them.
- [ ] Run `python3 lab_preflight.py` on the robot — answers the next four items in one go
- [ ] **Check the robot's ROS distro** (`printenv ROS_DISTRO`) — not known yet; repo says Humble
- [ ] Confirm what provides `map → odom` with `exploration:=False` (is AMCL launched at all?)
- [ ] Confirm the real `cmd_vel` chain (`ros2 topic info /cmd_vel -v`) and wire the collision monitor
- [ ] Test the Intel RealSense (`/camera/points`): stable? sees what LiDAR misses? CPU cost? (guide §9)
- [ ] Make the lab map; survey home + 4 waypoints; set `surveyed: true` in `waypoints.yaml`
- [ ] Gazebo run (`--sim`), then robot with wheels lifted, then cardboard obstacles, then rehearsal
- [ ] Decide laptop setup (native Ubuntu vs WSL2 mirrored networking) and install `nav2_simple_commander`
- [ ] Later: status lights; optional camera-based target detection (guide §15)

### Tunnel rig (ESP32 + Cytron MDD3A, 4-motor tank drive, Wi-Fi/UDP via in-tunnel router) — 2026-11-11

Code: `tunnel_rig/` (sketch, PC panel, `WIFI-PLAN.md`). Bluetooth dropped out inside the tunnel, so control moved to Wi-Fi: ESP32 -> router (D-Link DIR-825, in the tunnel) -> Ethernet -> laptop; the PoE camera (192.168.1.250) hangs off a PoE switch on the same router.

- [x] MDD3A PWM-PWM drive, F/B/L/R/G/I/H/J/S + 0-9 speed, 500 ms failsafe, both invert flags `true` (flashed + motors tested over Bluetooth: forward/turns OK)
- [x] Wi-Fi/UDP firmware (fixed IP 192.168.1.60, udp/4210, replies carry RSSI, stops on Wi-Fi loss) - compiles; **not flashed yet** (needs `secrets.h`)
- [x] PC panel: UDP link, comm-health bar (RSSI/RTT/loss score, LINK LOST), Open camera button; 56 pytest tests pass; tested against a fake rig on localhost
- [ ] Router: confirm 2.4 GHz Wi-Fi is on, note SSID/password (planned SSID `TileLine`, never verified)
- [ ] Copy `tunnel_rig/secrets.h.example` -> `secrets.h`, fill in, flash COM3, check serial prints `[WiFi] up ... udp/4210`
- [ ] `ping 192.168.1.60` from the laptop; confirm the address is free; panel Connect -> health bar green
- [ ] Failsafe test: kill the router / Wi-Fi -> panel shows LINK LOST and the wheels stop
- [ ] Wire/fix: left side does not move on reverse -> check GPIO25 -> M1A jumper (or move `PIN_L_A` to GPIO27)
- [ ] Check each pair's combined stall current is within the MDD3A's ~3 A/channel rating
- [ ] Tunnel range test: fill the RSSI/RTT/loss table in `tunnel_rig/WIFI-PLAN.md`; decide router placement
- [ ] Power the ESP32 from battery (buck converter to VIN) once bench tests pass
- [x] 2026-11-12: ESP32 flashed OK (needed `upload.speed=115200`) but never joined Wi-Fi: the D-Link's 2.4 GHz radio still shows a blank SSID on channel 7, no `TileLine` (router config not applied)
- [x] 2026-11-12: Pi 5 (`klmpi`) alternative written in `tunnel_rig/pi/` (same UDP protocol, wired Ethernet); logic tested on the PC (69 tests pass in `tunnel_rig/`)
- [x] 2026-12-02: USB camera view: `pi/cam_server.py` (MJPEG on 8081, own systemd unit) + panel **Camera on** box (`video_logic.py`); 83 tests pass on the PC
- [ ] Camera on the Pi: install `python3-opencv`, set `device`, enable `tunnel-cam.service`, confirm the stream in the panel
- [x] Pi reachable at 192.168.1.11 (hostname tile-pi, key SSH works), code deployed to ~/tunnel_rig_pi, UDP ping/stop/speed smoke-tested 2026-11-12; `panel_config.yaml` host now the Pi
- [ ] Pi: **fix the burned GND wire / battery - to MDD3A POWER - and add a 5-7 A fuse before driving again**; re-test the swapped pin map (left=GPIO19/16, right=GPIO12/13, `invert_right: false`) wheels-off; then install the systemd service
- [x] Panel: Start/Stop Pi server buttons (SSH, key login)
- [ ] Laptop: Wi-Fi `LRL-Home` and the D-Link both use 192.168.1.0/24 - Ethernet up kills Wi-Fi/internet; use the iPhone hotspot meanwhile (or /32 host routes for .11/.250)

### Coin-D6 TOF lidar — live plot (2026-10-20)

Code: `coin_d6/` (`plot_live.py`, `coin_d6.py`). The parser is tested on synthetic frames only;
the packet format is **unconfirmed** (no public datasheet; default `ld06` profile is a guess).

- [ ] **Get the lidar spinning.** On 2026-10-20 the motor did not rotate and COM3 (CP210x) gave 0 bytes at
      230400/115200/460800/921600/128000/153600 baud, all DTR/RTS combinations. Check 5 V supply (direct
      USB port, short cable), connector pinout, the motor-control pin, adapter jumpers. Record: ________
- [ ] Run `python plot_live.py --sniff --sniff-all-bauds` once it spins; note baud + header guess
- [ ] Get the vendor protocol PDF / SDK (Guoke Optics / MENGJIE download package), then fill
      `coin_d6/profile_example.yaml` and run with `--profile-file`; set `verified: true`
- [ ] Run `python plot_live.py` and confirm the plot matches the room (front = top, clockwise)

### UNO Smart Robot Car Kit — hardware bring-up tests (kit not in hand yet, 2026-09-24)

The PID line-follower + obstacle-avoid sketch is **compiled but never run on hardware**. Do
these in order; sketches are in `uno_car/line_follow_obstacle_avoid/` (moved from `docs/` 2026-10-18).
Tests 1-7 use `Hardware_Test/Hardware_Test.ino` (Serial Monitor 9600 baud, type the menu
letter + Enter, any key aborts). Put the bot on a stand, **wheels off the ground**, for motor tests.

- [ ] **0. Upload works.** Earlier upload failed (`unable to open port COM6`, `not in sync`) —
      that was the port/driver/cable, not the code (compile was fine). Check Device Manager
      for the port + CH340 driver, close any Serial Monitor, Tools → Board = Arduino Uno.
      Note: the Arduino IDE wants each sketch in a folder of the same name — copy each
      `.ino` into its own folder (e.g. `Line_Follow_Obstacle_Avoid_Car/`) if the IDE complains.
- [ ] **1. IR sensors (menu `1`).** For each of L/M/R: black tape under it → `on-line=1`,
      white floor → `on-line=0` (`raw` is the inverse). Confirm the *physically left* sensor
      is the one labelled L (pin 2) and the right is R (pin 10). If a sensor flickers or never
      triggers, turn the trim-pot on that module and re-test. Record: ________
- [ ] **2. Ultrasonic (menu `2`).** Ruler at 10 / 20 / 50 cm — readings within about ±2 cm;
      `0` means no echo. Record: ________
- [ ] **3. Servo (menu `3`).** Which physical side does the sensor face at angle 10 and at 180?
      The sketch assumes **10 = right, 180 = left** (if reversed, swap the two `myservo.write`
      probe angles in `avoidObstacle()`). Record: ________
- [ ] **4/5. Single motors (menu `4` then `5`).** Which wheel spins for Motor A, which for B,
      and does "forward" turn it forward? Sketch assumes **Motor A = right wheel, Motor B =
      left wheel**. Record: A = ________  B = ________
- [ ] **6. Drive sequence (menu `6`).** Forward must go forward, back backward, "pivot left"
      counter-clockwise, "pivot right" clockwise. Forward/back reversed → press `i`
      (invert). Pivots mirrored but forward/back right → press `w` (swap sides). Repeat `6`
      until all four are right, then copy the final values into `INVERT_MOTOR_DIRECTION` and
      `SWAP_SIDES` in `Line_Follow_Obstacle_Avoid_Car.ino`. Record: invert=___ swap=___
- [ ] **7. Minimum PWM (menu `7`).** First PWM value at which each wheel actually turns (repeat
      once on the floor with the bot's weight). Set `BASE_SPEED` at least ~30 above the higher
      of the two. Record: A=___ B=___
- [ ] **8. PID dry run (main sketch, wheels off ground).** Slide black under one sensor at a
      time and read `E:`/`SL:`/`SR:` in the Serial Monitor. Expect: L only → `E:-2`, `SL` < `SR`;
      R only → `E:2`, `SL` > `SR`; M only → `E:0`, `SL` = `SR`; none → keeps last direction, then
      stops after 2 s. If the signs are wrong, fix wiring/`SWAP_SIDES`, not the PID.
- [ ] **9. Track test.** Gentle curve, then a tight left curve (the case that failed before).
      Tune in this order: `BASE_SPEED` down until it holds the line → raise `KP` until it just
      starts to weave → raise `KD` to damp it → only then touch `KI`. Record final KP/KD/BASE_SPEED.
- [ ] **10. Obstacle avoidance.** Box ~15 cm ahead on the line: does it detect (`D:` in the
      log), pick a side, get round, and re-find the line? Tune `AVOID_TURN_MS`,
      `AVOID_FORWARD_MS` (these were written for speed 170, now 130), `LINE_SEARCH_TIMEOUT_MS`.
      Also check the both-sides-blocked case (walls both sides → it should back off, not hit).

## Done

### Portfolio page source saved (2026-11-09, commit: _pending_)

- [x] Saved the published artifact "Mithunvel ROS 2 Portfolio" (https://claude.ai/artifact/95mdeAT51U9ifLwxFLowbr) as `showcase/portfolio.html` - self-contained, images/video embedded, 4.4 MB. Source was not in either repo before.
- [ ] Decide whether to keep editing the HTML here and republish to the same artifact URL, or keep the artifact as the master

### Figures added to AMR lab record (2026-10-27, commit: _pending_)

- [x] `docs/AMR_Lab_Record_23BMH1029.md`: inserted all 106 images (117 references) from the Downloads zip; images in `docs/AMR_Lab_Record_23BMH1029_images/`
- [ ] Eyeball the cover pages and multi-image steps — placement was automatic

### robot_calc and uno_car moved to root as experiments 6–7 (2026-10-18, commit: _pending_)

- [x] `practice/robot_calc/` → `robot_calc/`; `docs/UNO Smart Robot Car Kit/` → `uno_car/` (whole folder, unedited); `practice/` removed
- [x] Fixed references (setup scripts/docs, README, learn/, CLAUDE.md, TODO); recreated `robot_calc/.venv`, `pytest` 14 passed
- [x] Wrote `robot_calc/LAB-RECORD.md`, `uno_car/LAB-RECORD.md`, `lab-manual/06-…`, `lab-manual/07-…`; front matter updated

### Install script + setup docs (2026-10-18, commit: _pending_)

- [x] Added `setup/INSTALL.md` and `setup/install.sh` — bare-machine install (distro auto-pick, component flags, `--dry-run`, re-runnable)

### Acrux experiment reorganised, lab record and lab manual (2026-10-18, commit: _pending_)

- [x] Moved `practice/acrux_greeter/`, `tools/acrux/`, `learn/build/09-…` into root `waypoint_mission/`
- [x] Renamed guest/greeter/gift vocabulary to waypoint terms (files, identifiers, topic `/waypoint/command`); 60 tests pass
- [x] Wrote `waypoint_mission/LAB-RECORD.md` (timeline 2026-10-12 → now; result tables blank until run)
- [x] Wrote `lab-manual/` — front matter + experiments 1–5

### Waypoint mission (Acrux) — plan + code (2026-10-12, commit: _pending_)

- [x] Wrote `waypoint_mission/GUIDE.md` (was `learn/build/09-acrux-greeter-mission.md`) — requirements, architecture (laptop brain,
      robot-side safety), state machine, live commands, 5 safety layers, localization pitfalls
      found in `bots/acrux`, RealSense test plan, mapping/survey steps, runbook, risks, open items
- [x] Added `waypoint_mission/` (was `practice/acrux_greeter/`) — `mission.py` + `waypoint_config.py` (60 pytest tests pass),
      `mission_node.py`, `waypoints.yaml` (placeholders), collision-monitor config + safety launch
- [x] Linked into `learn/README.md` and `.CLAUDE/CLAUDE.md`

### UNO Smart Robot Car Kit — PID line following + bring-up test sketch (2026-09-24, commit: _pending_)

- [x] Rewrote line following as a PID loop over the 3 binary IR sensors (error -2..+2, x2
  scale, lost-line = keep turning to last-seen side, stop after 2 s), with per-wheel PWM so
  it curves instead of hard-pivoting. Motion helpers (`setWheels`, `forward/back/left/right`)
  now share one implementation, with `INVERT_MOTOR_DIRECTION` and `SWAP_SIDES` constants.
- [x] Lowered speeds (`BASE_SPEED` 110, `carSpeed` 170 → 130) for controllability.
- [x] Fixed loop latency that made it overshoot: ultrasonic now pings every 100 ms (not every
  loop) with a 6 ms `pulseIn` timeout (was 30 ms, blocking on every no-echo ping), needs 2
  consecutive close pings to react, and the Serial diagnostics are rate-limited to 200 ms.
- [x] Added `Hardware_Test/Hardware_Test.ino` — interactive Serial menu for sensors,
  ultrasonic, servo, single motors, drive sequence, PWM ramp, and runtime toggles for the
  invert/swap constants. Both sketches compile clean for the Uno (avr-g++, real core).
- [ ] Run the bring-up checklist above once the kit is in hand.

### Documented Lab 4 — colour detection node (2026-09-23, commit: _pending_)

- [x] kl mithunvel added `docs/color_detection_beetlebot` (own `rclpy` node: camera → HSV
  threshold → `/cmd_vel_nav`, green/red/blue = forward/stop/backward) in commit `2db5c3f`.
- [x] Wrote `learn/lab/05-lab4-color-detection.md` — deployment checklist (same shape as
  Lab 3's), colour-decision logic explained, shutdown-safety difference vs. the
  obstacle-avoidance node's `SIGINT` handler called out, viva checklist.
- [x] Mapped it into `learn/lab/00-course-and-lab-map.md` (table + study path,
  linked to syllabus Experiment 5) and `learn/README.md` (Track A table).
- [x] Flagged in `.CLAUDE/CLAUDE.md` Known Technical Debt (#8): the source file sits in
  `docs/`, which is otherwise read-only handouts — parked as-is per kl mithunvel
  (a broader documentation-format reformat is planned that will likely move it into
  its own root experiment folder later, matching `robot_calc/`'s shape).
- [ ] *(future)* relocate `docs/color_detection_beetlebot` into a root experiment folder with its own
  `.venv`/`requirements.txt`/`tests/`, as part of the planned reformat pass.

### UNO Smart Robot Car Kit — merged line-follow + obstacle-avoidance sketch (2026-09-23, commit: _pending_)

- [x] Merged `Line_tracking_car.ino` + `Obstacle_Avoidance_Car.ino` into a new state-machine
  sketch: follows the line by default, stops and steers around an obstacle (<20 cm ahead)
  via the servo/ultrasonic — probes left first, falls back to right if left is blocked,
  backs off and re-scans if both are blocked — then reacquires the line and resumes.
- [x] Found + fixed a real bug: the two original sketches use opposite motor pin polarity
  for their `forward()`/`back()` (line-tracking sketch's names were swapped relative to
  its own comments). Standardized on the obstacle-avoidance sketch's (correct) mapping.
- [x] Moved both originals into a new subfolder (`git mv`, history preserved) and added the
  merge there: `docs/UNO Smart Robot Car Kit/line_follow_obstacle_avoid/` now holds
  `Line_tracking_car.ino`, `Obstacle_Avoidance_Car.ino`, and
  `Line_Follow_Obstacle_Avoid_Car.ino`.
- [ ] *(kl mithunvel)* flash + tune on the real kit — `OBSTACLE_DISTANCE_CM`, `AVOID_TURN_MS`,
  `AVOID_FORWARD_MS`, `LINE_SEARCH_TIMEOUT_MS`, `carSpeed` are untested estimates.

### bots/ restructure + Rhino + ros-scripts vendoring (2026-09-08, commit: _pending_)

- [x] Added `VEEROBOT/rhino` as a git submodule (another 4-wheel AMR, ROS 2 Humble).
- [x] Moved all five robot submodules into `bots/` (`git mv` for BeetleBot/jetbot/acrux/wolf,
  fresh add for rhino) — root was getting crowded. `.gitmodules` paths + `.git/config` +
  each submodule's `.git` gitdir all updated; `git submodule status` clean.
- [x] Vendored `VEEROBOT/ros-scripts` `ROS2Install/` → `docs/ros-install/` (3 install
  scripts + upstream README + `SOURCE.md`; no upstream LICENSE, `install_ros2_jazzy.sh`
  is Apache-2.0).
- [x] Copied the repo's netplan examples (`ros2_network_yaml/`) into `docs/beetlebot/net/`
  and `docs/wolf/net/` with a README each — **WiFi password redacted** to
  `<your-wifi-password>` (repo rule: no credentials in tracked files), nameservers
  de-duplicated, a stray TAB in `70-wolf-net.yaml` fixed.
- [x] Wrote `learn/index.md` — index of every upstream repo + document (original links,
  pinned commits).
- [x] Updated all path references: `.gitignore`, `README.md`, `.CLAUDE/CLAUDE.md`,
  `learn/build/01`, `learn/foundations/01` + `03`. (CLAUDE-LOG history left as-is.)

### `practice/robot_calc/` — mechatronics calculator (2026-09-08, commit: _pending_)

- [x] Built a menu-driven CLI mechatronics calculator under `practice/robot_calc/`
  (own `.venv`, `requirements.txt` = PyYAML + pytest), on the `klm_menu` engine
  (copied verbatim from github.com/KL-Mithunvel/menu), same shape as `Furnace_simulation`.
- [x] **5 grouped calculation sets**, each runs its whole group and shows a results table
  or the full working: (1) tractive effort — acceleration, all forces, wheel + motor
  torque, traction margin/verdict/max-climb-angle; (2) speed, wheel rpm & gearing;
  (3) battery runtime, range & drive power; (4) diff-drive kinematics (forward + inverse);
  (5) diff-drive dynamics (straight-line accel + pure spin). Sets 4–5 reproduce the
  `docs/Kinematics and Dynamics_AMR_Problems.pdf` worked answers.
  *(Started as 20 tiny one-output calcs; kl mithunvel asked to combine them into sets.)*
- [x] `params.yaml` holds all parameters as `{value, unit, desc, confirm}`; BeetleBot
  seed values from `docs/beetlebot/01-introduction.md`, estimates flagged `confirm: true`.
  Edit in-app (all params, or just the ones a calc uses) and save back to YAML.
- [x] `tests/test_calculations.py` — 14 pytest cases: per-set numeric checks,
  PDF-handout fidelity (Problems 1-4), slip verdict, error paths, bad-YAML handling,
  renderer output, "every parameter used by some set". All green; `py_compile` clean.
- [x] Error-handling pass: clean exit on EOF / Ctrl-C, missing/malformed `params.yaml`
  caught with a message, resolve() errors caught, Save asks before overwriting, menu
  hotkeys reviewed (no collisions). `make_sample_output.py` + `SAMPLE_OUTPUT.md` added.
- [x] Updated `.CLAUDE/CLAUDE.md` (Key Modules, Project-Specific Overrides, Project TODO).
- [ ] *(kl mithunvel)* replace `confirm: true` params with real BeetleBot figures;
  list + add the remaining calculations wanted.

### Vendored VEEROBOT tutorial docs into `docs/` (2026-09-08, commit: _pending_)

- [x] Copied `beetle bot/` → `docs/beetlebot/` and `wolf robot/` → `docs/wolf/` verbatim from
  <https://github.com/SMARTS-LAB/Documention> (MIT, commit `c9eb011`). 16 `.md` chapters +
  README + images each. Added `SOURCE.md` (provenance + MIT text) to each folder.
- [x] Updated `.CLAUDE/CLAUDE.md` (Architecture table, Data Files, Development Rule 2) and
  `README.md` to record these as third-party reference docs, distinct from the read-only
  instructor handouts. Wolf docs target ROS 2 **Foxy / Ubuntu 20.04** (noted).
- [x] Track Wolf as a git submodule — committed `bfd3ad0`, then moved to `bots/wolf/` (below).
- [ ] *(future)* add Wolf + Rhino to the `learn/build/` robot comparisons and the ROS-distro
  tables (both code repos target ROS 2 Humble; `docs/wolf/` tutorial text targets Foxy)

### `learn/` restructure + Track B build-out (2026-09-07, commit: _pending_)

Reorganised `learn/` into `foundations/` + `lab/` (Track A) + `build/` (Track B) and built
Track B out so it covers building a ROS 2 autonomy stack for any robot — description, sim,
control, localization, SLAM, path planning, navigation. All 11 phases complete:

- [x] **Phase 1 — reorg** — `learn/{foundations,lab,build}/` created, 10 guides `git mv`'d in
      with per-folder numbering, all cross-links fixed, `learn/README.md` written, root
      `README.md` + `.CLAUDE/CLAUDE.md` + `TODO.md` + `CLAUDE-LOG.md` updated
- [x] **Phase 2 — reworked `foundations/01-linux-and-shell.md`** — retitled; added SSH keys/
      `~/.ssh/config`, `rsync`, `tmux`, `systemd`/`journalctl`, `udev` rules, `rosdep`/`vcs`,
      `git` for workspaces, DDS discovery/multicast/firewall, users/groups; folded in the
      user's own early Linux notes (`rmdir`/`cp`/`mv`/`rm`/`less`/`find`/`man`/`which`/`chown`
      + tab-completion/history); kept BeetleBot examples + a "lab quick reference" box (§17)
- [x] **Phase 3 — extended `foundations/02-ros2-concepts.md`** — added §7–§15: QoS,
      parameters/YAML, lifecycle nodes, executors/callback groups, actions, TF2, creating
      packages + custom interfaces, launch files in depth, composition (§1–§6 untouched)
- [x] **Phase 4 — `foundations/04-ros1-vs-ros2.md`** (new)
- [x] **Phase 5 — `build/03-build-a-ros2-autonomy-stack.md`** (new — the spine)
- [x] **Phase 6 — `build/04-robot-description-and-tf.md`** (new)
- [x] **Phase 7 — `build/05-simulation-gazebo.md`** (new)
- [x] **Phase 8 — `build/06-control-and-ros2-control.md`** (new)
- [x] **Phase 9 — `build/07-localization-and-slam.md`** (new)
- [x] **Phase 10 — `build/08-navigation-and-path-planning.md`** (new)
- [x] **Phase 11 — final pass** — `build/01`/`02` footers point at the deep dives with a
      §-to-file map; renumber shorthand (`08`→`01` etc.) reconciled; all inter-guide `.md`
      references verified to resolve; indexes cross-checked

### Earlier

- [x] Read both course syllabus PDFs and all `docs/` handouts; wrote the course-and-lab map and three lab-day checklists (commit: _pending_) — *files now `learn/lab/00`–`04`, renumbered in the restructure*
- [x] Read the actual checked-out source of all three submodules and wrote the three-bots architecture walkthrough with the end-to-end localization/SLAM/obstacle-avoidance/Nav2 pipeline (commit: _pending_) — *now `learn/build/01-three-bots-architecture.md`*
- [x] Wrote the "ROS 2 across robot types" guide (arms/MoveIt 2, legged, drones, multi-robot) (commit: _pending_) — *now `learn/build/02-ros2-across-robot-types.md`*

## Not Started

- [ ] `robot_calc/`: confirm the `confirm: true` params with the instructor /
      BeetleBot datasheet; add the remaining wanted calculations to `calculations.py` + `CALCS`
- [ ] Read `learn/foundations/02-ros2-concepts.md`; run the turtlesim publisher/subscriber tutorial on a Linux machine
- [ ] Read `learn/lab/01-lab-day-runbook.md`; memorise the connect → bringup → arm → drive → disarm sequence
- [ ] Practice writing a minimal `rclpy` node from memory (publisher + subscriber + timer)
- [ ] Trace `docs/BEETLEBOT Updated _Obstacle_avoid.txt` line by line; be able to explain the LaserScan windowing and the reverse/turn state machine
- [ ] Skim the official ROS 2 Jazzy tutorials linked in `learn/foundations/03-official-docs-index.md` (Beginner CLI + Beginner Client Libraries)
- [ ] Confirm my own robot number / `ROS_DOMAIN_ID` / IP / Wi-Fi password with the lab instructor (handouts disagree)
- [ ] Install ROS 2 Jazzy (or use Docker `ros:jazzy`) on a personal Linux machine for offline practice
