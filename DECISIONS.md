# Architecture Decision Records — PDCM

All significant technical decisions are logged here in ADR format.

---

## ADR-001: Full Discrete Solid-State Power Distribution

**Date**: 2026-03-11
**Status**: Superseded by ADR-016 (2026-12-01) — "zero mechanical relays" and solid-state intent retained; discrete low-side TC4427A + IRFZ44N topology replaced by smart high-side switches

All 47 output channels use TC4427A dual gate driver + N-channel MOSFET. Same proven circuit topology as ECM (ADR-025): GPIO → TC4427A → 100Ω gate resistor → MOSFET gate, 10kΩ pulldown to GND.

**Decision:**
- Zero mechanical relays anywhere in the PDCM
- Low-side switching with upstream fusing for wire protection
- TC4427A provides 12V gate drive from 3.3V MCU logic, 1.5A peak sink/source
- 100Ω gate resistor controls slew rate for EMI reduction
- 10kΩ pulldown ensures MOSFET OFF during MCU boot/reset
- All channels individually fused upstream of the MOSFET

**Rationale:**
- Mechanical relays have limited cycle life, arc, corrode contacts, and fail mechanically
- Solid-state is silent, instant, PWM-capable, and infinitely cycleable
- TC4427A is AEC-Q100, automotive-grade, proven in ECM gate driver circuits
- Must be ordered as the V-grade part (TC4427AVOA, −40 to +125 °C) per ADR-014 — E-grade (−40 to +85 °C) is not acceptable
- *(Correction 2026-12-01: no TC4427A parts are on hand — all components are to be purchased. Discrete topology is re-opened for review under ADR-014.)*

---

## ADR-002: NXP S32K358 as Primary MCU (No Teensy Prototype)

**Date**: 2026-03-11
**Updated**: 2026-03-12
**Status**: Accepted

**MCU**: NXP S32K358GHT1MPCST — dual Cortex-M7 @ 240MHz, AEC-Q100 Grade 1, HDQFP-172.
- 8MB flash, 1MB SRAM
- 6× CAN FD controllers
- Hardware lockstep safety core
- -40°C to +150°C junction

**Decision:**
- Build directly on S32K358 from day one — no Teensy 4.1 prototype phase
- S32K358 is the only target MCU for PDCM
- *(Correction 2026-12-01: no S32K358 parts are on hand — to be purchased. The S32K358GHT1MPCST is AEC-Q100 Grade 1, −40 to +125 °C, and meets ADR-014 as-is.)*
- Teensy HAL retained in repo for reference/testing but is not the build target

**Rationale:**
- Skipping Teensy eliminates an entire prototype→port cycle
- S32K358 has enough GPIO and ADC channels to remove all SPI peripherals (MCP23S17, CD74HC4067) — drastically simpler hardware
- AEC-Q100 Grade 1 automotive qualification
- Lockstep cores provide hardware fault detection for safety-critical functions (brakes)
- 6× CAN FD — enough for any module, no external CAN controllers needed
- 172 pins — enough GPIO for all 47 outputs + all switch inputs + all ADC, no expanders
- Platform-wide standardization (same MCU across ECM, PDCM, GCM, future modules)

---

## ADR-003: 47-Channel Output Allocation (Two Shunt Sizes)

**Date**: 2026-03-11
**Updated**: 2026-03-12
**Status**: Accepted

Channels are **generic pools** — any channel of the right shunt size can drive any matching load. Load-to-channel assignment happens at install time (firmware config + fuse selection). See ADR-010.

### Tier 0 — Always Hot (own battery feed, PDCM cannot control)
- ECM (safety-critical, independent power)
- PDCM itself (own fused battery feed)
- Starter solenoid — controlled by PDCM via any available 10mΩ output channel, triggered by push-button start state machine (see ADR-011)

### Tier 1 — PDCM Switched (25 channels, current through MOSFETs)

| Ch | Load | MOSFET | Shunt | Notes |
|----|------|--------|-------|-------|
| 1 | Fuel pump | IRFZ44N (49A) | 10mΩ | Soft-start, prime-and-timeout |
| 2 | Cooling fan 1 | IRFZ44N | 10mΩ | PWM variable speed |
| 3 | Cooling fan 2 | IRFZ44N | 10mΩ | PWM variable speed |
| 4 | Blower motor | IRFZ44N | 10mΩ | PWM variable speed |
| 5 | A/C compressor clutch | IRFZ44N | 10mΩ | Reports to ECM for idle-up |
| 6 | Low beam left | IRFZ44N | 10mΩ | PWM soft-start |
| 7 | Low beam right | IRFZ44N | 10mΩ | PWM soft-start |
| 8 | High beam left | IRFZ44N | 10mΩ | PWM soft-start |
| 9 | High beam right | IRFZ44N | 10mΩ | PWM soft-start |
| 10 | Turn signal left | IRFZ44N | 10mΩ | Flash timer |
| 11 | Turn signal right | IRFZ44N | 10mΩ | Flash timer |
| 12 | Brake light left | IRFZ44N | 10mΩ | Direct from brake GPIO |
| 13 | Brake light right | IRFZ44N | 10mΩ | Direct from brake GPIO |
| 14 | Reverse lights | IRFZ44N | 10mΩ | |
| 15 | DRL | IRFZ44N | 10mΩ | PWM dimming |
| 16 | Interior light | IRFZ44N | 10mΩ | PWM fade |
| 17 | Courtesy light | IRFZ44N | 10mΩ | PWM fade |
| 18 | Horn | IRFZ44N | 10mΩ | Direct from switch |
| 19 | Wiper motor | IRFZ44N | 10mΩ | Intermittent timing |
| 20 | Accessory power | IRFZ44N | 10mΩ | Key-switched |
| 21 | Front axle actuator | IRFZ44N | 10mΩ | 4WD engage/disengage |
| 22 | Seat heater left | IRFZ44N | 10mΩ | PWM temperature control |
| 23 | Seat heater right | IRFZ44N | 10mΩ | PWM temperature control |
| 24 | Light bar | IRFZ44N | 10mΩ | High current, switched |
| 25 | 4WD encoder motor | H-bridge (DRV8876) | built-in | Bidirectional, see ADR-008 |

### Tier 2 — PDCM Enable (low-current turn-on signal, load has own battery feed)

| Ch | Load | MOSFET | Shunt | Notes |
|----|------|--------|-------|-------|
| 26 | Amp remote #1 | IRFZ44N | 50mΩ | SQ system amp 1 |
| 27 | Amp remote #2 | IRFZ44N | 50mΩ | SQ system amp 2 |
| 28 | HeadUnit enable | IRFZ44N | 50mΩ | Jetson Orin Nano |

### Tier 3 — Individually Switched Sub-Loads + Expansion

| Ch | Load | MOSFET | Shunt | Group |
|----|------|--------|-------|-------|
| 29 | Front camera | IRFZ44N | 10mΩ | ADAS |
| 30 | Rear camera | IRFZ44N | 10mΩ | ADAS |
| 31 | Side cameras (pair) | IRFZ44N | 10mΩ | ADAS |
| 32 | Parking sensor array | IRFZ44N | 10mΩ | ADAS |
| 33 | Radar / blind spot | IRFZ44N | 10mΩ | ADAS |
| 34 | Gauge cluster (GCM) | IRFZ44N | 10mΩ | Modules |
| 35 | GPS / cellular | IRFZ44N | 10mΩ | Modules |
| 36 | Dash cam | IRFZ44N | 10mΩ | Modules |
| 37 | Future module | IRFZ44N | 10mΩ | Modules |
| 38 | Rock lights | IRFZ44N | 10mΩ | Exterior |
| 39 | Bed lights | IRFZ44N | 10mΩ | Exterior |
| 40 | Puddle / underbody | IRFZ44N | 10mΩ | Exterior |
| 41 | Future exterior | IRFZ44N | 50mΩ | Exterior |
| 42 | Expansion 1 | IRFZ44N | 50mΩ | Spare |
| 43 | Expansion 2 | IRFZ44N | 50mΩ | Spare |
| 44 | Expansion 3 | IRFZ44N | 50mΩ | Spare |
| 45 | Expansion 4 | IRFZ44N | 50mΩ | Spare |
| 46 | Expansion 5 | IRFZ44N | 50mΩ | Spare |
| 47 | Expansion 6 | IRFZ44N | 50mΩ | Spare |

**Shunt summary: 10mΩ × 36 channels + 50mΩ × 10 channels + 1 H-bridge (built-in sense) = 47**
**TC4427A count: 24 ICs** (47 channels ÷ 2 outputs per IC, rounded up) — ~$30
**Upstream fuse count: 47** (PTC resettable or blade, per channel)

---

## ADR-004: Per-Channel Current Sensing

**Date**: 2026-03-11
**Updated**: 2026-03-12
**Status**: Partially superseded by ADR-016 — per-channel sensing, direct ADC, and open-load/stuck-on/overcurrent detection retained; shunt + INA180 hardware replaced by PROFET IS (current-sense) pin

Low-side shunt resistor on every output channel. Two shunt sizes (see ADR-010):
- **10mΩ × 36 channels** — heavy loads (1–16A measurement range)
- **50mΩ × 10 channels** — light loads / enable signals (0.3–3.3A range)

**Current sense amplifier:** INA180A1 (gain = 20) universal across all channels. Single gain variant simplifies BOM and eliminates per-tier part number tracking.

**Implementation**: Direct ADC — S32K358 has 2× SAR ADC instances with 40+ external channels. Every shunt gets its own dedicated ADC channel. No analog MUX needed.

**Decision:**
- Software overcurrent thresholds configurable per channel
- Scan all channels every ~2ms for fault detection
- Open-load detection: if commanded ON but current reads zero, flag open-load fault
- Stuck-on detection: if commanded OFF but current reads non-zero, flag stuck-on fault

---

## ADR-005: Safety Architecture — Three Layers of Protection

**Date**: 2026-03-11
**Status**: Accepted

### Layer 1 — Per-channel upstream fuse
Every output channel has a fuse UPSTREAM of the MOSFET (PTC resettable or blade fuse). Protects against MOSFET fails-short: if MOSFET dies shorted, fuse limits current and prevents fire.

Circuit: `12V → [fuse] → load → MOSFET drain → source → [shunt] → GND`

*(Updated 2026-12-01 by ADR-016 — **digital fuse**: Layer 1 is now the PROFET+2 itself (silicon overcurrent trip + overtemperature shutdown per channel, µs response) plus a firmware **software fuse** per channel (I²t trip curve configured per load via config-over-CAN, measured on the IS current-sense line). No per-channel physical fuses. Physical fuses remain only where silicon can't protect the board: main PDCM battery feed (external, at the battery), F1 logic supply (2 A), F2 DRV8876 VM (5 A — guards against a motor-driver VM-GND failure). Residual double fault (switch fails short AND its wire shorts to chassis) is covered for the fire-risk loads by Layer 3 (seat-heater master switch; fuel pump ECM cutoff) and flagged by Layer 2 stuck-on detection. Layers 2 and 3 unchanged.)*

### Layer 2 — Firmware stuck-on detection
If current sense reads >0 when output is commanded OFF → "stuck-on" fault. Log fault, report on CAN (0x357), alert via HeadUnit.

### Layer 3 — Redundant switching on fire-risk channels
- **Fuel pump**: ECM's ST (Security Teensy) has independent cutoff relay — already in architecture
- **Seat heaters (×2)**: Second MOSFET in series per heater, controlled by separate TC4427A channel. If primary MOSFET shorts, secondary can still open the circuit. Also wired through key-on power — key off = heaters off regardless

These are the only loads where MOSFET fails-short = fire risk.

### Additional safety measures
- Brake switches on DIRECT MCU GPIO (never behind SPI/I2C — no bus in safety path)
- Hardware watchdog: S32K358 SWT (Software Watchdog Timer)
- S32K358 lockstep mode for brake monitoring
- CAN timeout failsafe states per output:
  - Fans → 100% (prevent overheat)
  - Fuel pump → off (prevent flood)
  - Lights → maintain current state
  - A/C → off (reduce load)
- Fuel pump prime-and-timeout: 2s prime on key-to-RUN, off if engine doesn't start within 5s
- Input protection: TVS + series resistors on all GPIO and ADC inputs

---

## ADR-006: Load Shedding Priority

**Date**: 2026-03-11
**Status**: Accepted

Four-tier priority system for battery voltage protection.

| Tier | Trigger | Loads | Action |
|------|---------|-------|--------|
| CRITICAL | Never shed | Brake lights, fuel pump, CAN, horn | Always powered |
| SAFETY | Never shed | Headlights, turn signals | Always powered |
| DRIVING | Batt < 10.5V | Fans, DRL, reverse, wiper, light bar, rock lights | Shed if battery critical |
| COMFORT | Batt < 11.5V | Blower, interior, courtesy, accessory, A/C, amps, seat heaters, ADAS bus, module bus, bed/puddle lights, expansion | Shed first |

Recovery with 0.5V hysteresis (e.g., COMFORT loads restore when battery recovers to 12.0V).

---

## ADR-007: HAL-Abstracted Firmware (S32K358 Primary)

**Date**: 2026-03-11
**Updated**: 2026-03-12
**Status**: Accepted

Hardware Abstraction Layer (HAL) isolates all MCU-specific code. Firmware logic (light controller, fan controller, fault manager, etc.) is platform-independent.

**Primary HAL implementation:**
- `firmware/hal/s32k358/S32KHAL.cpp` — NXP RTD SDK (real implementation)

**Secondary (reference/test):**
- `firmware/hal/teensy/TeensyHAL.cpp` — Arduino framework + FlexCAN_T4 (retained for reference)

**Build system:**
- CMake + NXP S32 Design Studio + RTD package
- PlatformIO config retained for Teensy reference builds

**HAL interface covers:**
- GPIO read/write (all 47 outputs + switch inputs direct, no expanders)
- PWM output (0–1000 = 0.0–100.0%)
- ADC read (direct per-channel, no MUX)
- CAN FD send/receive with callbacks (native S32K358 FlexCAN)
- Hardware watchdog (SWT)
- Millisecond/microsecond timers

---

## ADR-008: NP246 4WD — H-Bridge IC

**Date**: 2026-03-11
**Status**: Accepted

**IC**: TI DRV8876 (~$1, 3.5A continuous, AEC-Q100)

Replaces 4 discrete MOSFETs + 2 TC4427A channels for the transfer case encoder motor — simpler, cheaper, and includes built-in current sense and fault reporting.

**Features used:**
- Bidirectional DC motor control (forward/reverse for mode changes)
- Built-in current limiting for stall detection
- Built-in thermal shutdown
- nFAULT output for hardware fault detection

**Position feedback:**
- Transfer case position potentiometer via ADC
- Position values mapped to each mode (2HI, A4WD, 4HI, Neutral, 4LO)

**Safety:**
- Motor timeout: 5s max per shift attempt
- Stall current detection via DRV8876 built-in current sense
- 4LO inhibited above 3 mph (uses wheel speed from ECM via CAN)

**Future use:**
Same approach applies to any bidirectional motor loads added later (power windows, mirrors, seats).

Controlled by FourWDController state machine in firmware.

---

## ADR-009: Skip Teensy Prototype — Build S32K358 from Day One

**Date**: 2026-03-12
**Status**: Accepted

**Decision:**
Skip the Teensy 4.1 prototype phase entirely. Build PDCM hardware directly around the NXP S32K358.

**Hardware simplification (vs Teensy prototype):**
- **Remove 3× CD74HC4067 analog MUX** — S32K358 has 2× SAR ADC with 40+ external channels, direct ADC per shunt
- **Remove 2× MCP23S17 port expanders** — S32K358 has 172 pins, enough GPIO for all outputs and inputs directly
- **Remove SPI bus** — no SPI peripherals needed (CAN FD is native to S32K358)
- **Net: 7 fewer ICs**, simpler PCB, fewer failure modes, lower latency on current sense and switch reads

**Firmware impact:**
- All 13 firmware modules unchanged (they only call HAL functions)
- `S32KHAL.cpp` becomes the real implementation (was placeholder)
- `TeensyHAL.cpp` retained in repo for reference
- `CurrentSense` simplifies: direct ADC reads instead of MUX stepping
- `GateDriver` simplifies: all direct GPIO, no expander path
- `SwitchInput` simplifies: all direct GPIO reads, no expander
- HAL interface removes SPI/expander/MUX functions (not needed)
- Build system: CMake + NXP RTD SDK replaces PlatformIO

**Rationale:**
- Prototyping on Teensy then porting wastes a full development cycle
- The hardware is dramatically simpler on S32K358 (fewer ICs, no SPI bus)
- Firmware is HAL-abstracted — modules don't care which MCU runs them

---

## ADR-010: Universal Output Circuit — Two Shunt Sizes

**Date**: 2026-03-12
**Status**: Superseded by ADR-016 (2026-12-01) — "generic channel pools" philosophy retained; shunt tiers replaced by PROFET current-rating tiers

All 46 TC4427A output circuits are identical: GPIO → TC4427A → 100Ω → IRFZ44N gate (10kΩ pulldown), low-side shunt → INA180A1 (gain 20) → ADC. The **only** variable is the shunt resistor value.

**Two shunt tiers:**
- **10mΩ × 36 channels** — Heavy loads, 1–16A measurement range (Ch 0–23, 28–39)
- **50mΩ × 10 channels** — Light loads / enable signals, 0.3–3.3A range (Ch 25–27, 40–46)

**Eliminated:**
- **100mΩ tier removed entirely** — No sub-1A loads that need precision current sensing on PDCM. Sensors and low-power modules get power from their own dedicated circuits, not PDCM switched channels.

**Current sense amplifier:**
- INA180A1 (gain = 20) universal across all channels. No per-tier gain variants.
- 10mΩ × 16A × 20 = 3.2V output → within 3.3V ADC reference ✓
- 50mΩ × 3.3A × 20 = 3.3V output → at ADC ceiling ✓

**Channel philosophy:**
- Channels are **generic pools** — any channel of the right shunt size can drive any matching load
- Load-to-channel assignment happens at install time (firmware config + fuse selection)
- ~~Fuse in holder provides hard current limit~~ → superseded 2026-12-01: PROFET silicon trip + per-channel firmware software fuse (I²t curve set at install time via config-over-CAN) — see ADR-005/016
- If more channels of a size are needed → build an expansion board (same circuit)

**Door motors (windows, locks, mirrors):**
Handled by future satellite PDCMs, not the main board. Main PDCM keeps just 1 H-bridge (4WD transfer case).

**Rationale:**
- Universal circuit = one layout block replicated 46×, fewer BOM line items, simpler assembly
- Two shunt sizes cover the full load spectrum without wasted ADC resolution
- 100mΩ was only needed for sub-1A precision — those loads don't exist on PDCM
- Generic pools decouple PCB design from specific vehicle wiring — adapt at install time

---

## ADR-011: Push-Button Start (Keyless Ignition)

**Date**: 2026-03-12
**Status**: Accepted

**Decision:**
Replace key ignition switch with push-button start. PDCM reads a simple momentary button via GPIO (conditioned like all other switch inputs). Authentication is handled entirely upstream.

**Physical interface:**
- Push button → PDCM switch input (SW_START_BTN, digital GPIO, debounced)
- Button LED ring driven by MCU PWM output (direct, not through TC4427A channel)

**State machine (firmware):**
- OFF → ACC → RUN → CRANK
- Transitions based on button press + brake state
- Short press without brake: OFF ↔ ACC
- Short press with brake in ACC/RUN: → CRANK (momentary)
- Long press in any state: → OFF (emergency shutdown)

**Authentication hierarchy:**
1. Phone (BLE) — primary, automatic proximity unlock
2. Key fob (RF) — secondary, traditional remote
3. HeadUnit PIN entry — tertiary, emergency backup

**Architecture:**
- Auth handled by HeadUnit/security module, NOT by PDCM
- HeadUnit sends "authorized" CAN message to PDCM
- PDCM will not transition out of OFF without valid auth
- PDCM controls starter solenoid relay via one 10mΩ output channel

**Removed:**
- IGN_SW connector pin (was on J1 power connector)
- KEY_RAW sensor input + KEY_ADC voltage divider
- Key position resistor ladder circuit

**Rationale:**
- Modern keyless experience — phone-as-key is the primary interface
- Simpler wiring — no ignition switch harness, no key position sensing
- More flexible — authentication can be updated via firmware/software
- Starter control through PDCM enables software-controlled crank limits and anti-flood logic

---

## ADR-012: Deutsch Connector Selection — Physical Routing Groups

**Date**: 2026-03-13
**Status**: Superseded by ADR-018 (2026-12-01) — TE Deutsch Autosport (AS) circular connectors

**Decision:**
13 Deutsch automotive connectors grouped by truck routing zone, not by channel number. Three connector series matched to wire gauge requirements.

**Connector series:**
- **HD (1 connector)**: J1 battery power — 8 AWG, 100A/pin rating. Handles 60-80A peak aggregate with margin.
- **DT (8 connectors)**: J3-J7, J12-J13 load outputs — 14-18 AWG, 13-25A/pin. Matched to MOSFET output currents.
- **DTM (4 connectors)**: J2, J8-J11 signals/switches — 20-24 AWG, 7.5A max. Appropriate for switch inputs and CAN bus.

**Physical routing zones:**
| Zone | Connectors | Rationale |
|------|-----------|-----------|
| Battery/firewall | J1 | Short heavy-gauge run from battery |
| Internal bus | J2 | CAN FD shielded pair, stays inside PDCM enclosure area |
| Engine bay | J3 | Fuel pump, fans, A/C, horn, axle — all under hood |
| Front of truck | J4 | All forward-facing lights in one harness branch |
| Rear of truck | J5 | Tail/brake/reverse/bed — single rear harness run |
| Firewall pass-through | J6 | Cabin loads (blower, wiper, interior, seats) |
| Under truck / t-case | J7 | 4WD motor + position sensor — routed to transfer case |
| Steering column | J8 | Stalk switches — short run from column to PDCM |
| Dashboard | J9 | Dash-mounted switches |
| Brake pedal | J10 | **Isolated** — safety-critical BOP path, dedicated GND returns |
| Transmission | J11 | Reverse switch + future trans signals |
| Cabin electronics | J12 | Cameras, ADAS, amps, HU — all near dash/cabin |
| Exterior aux | J13 | Rock/puddle lights + 6 expansion channels |

**Key design decisions:**
- **J10 brake switches isolated**: 50ms BOP path gets its own connector with per-switch dedicated GND returns. Eliminates ground-loop noise on safety-critical brake sensing.
- **One wire per load**: Low-side switching means each connector pin carries the MOSFET drain only. Load +12V comes from upstream fuse panel, not from PDCM connectors.
  - *(Updated 2026-12-01 by ADR-016: with high-side switching each output pin carries switched +12V and loads return to local chassis ground. Pin current ratings and J1 battery feed must be re-checked — PDCM now sources load current rather than sinking it.)*
- **17 spare pins**: Distributed across connectors for future expansion without new harness runs.
- **94 total pins**: 66 signals + 9 GND + 2 power + 17 spare.

**Rationale:**
- Grouping by zone means each connector = one clean harness branch to that area of the truck. No criss-crossing.
- Deutsch DT/DTM/HD are the automotive industry standard — IP67 sealed, vibration-rated, field-serviceable with crimped contacts.
- Matching connector series to wire gauge eliminates reducers and oversized pins.
- Spare pins on each connector allow adding loads to a zone without running new harness branches.

---

## ADR-013: Integrated Vehicle Power State Machine & BLE Authentication

**Date**: 2026-03-25
**Status**: Accepted
**Supersedes**: ADR-011 auth hierarchy (previously "auth handled by HeadUnit, NOT by PDCM")

**Decision:**
PDCM becomes the vehicle's central gatekeeper — managing a 7-state power lifecycle (DEEP_SLEEP → LISTENING → AUTHENTICATED → ACCESSORY → RUN → CRANKING → SHUTDOWN), handling BLE proximity authentication, coordinating module wake/sleep, and orchestrating HeadUnit preemptive boot for seamless walk-up-and-drive UX.

**Key changes from ADR-011:**
- Authentication moved FROM HeadUnit TO PDCM (HeadUnit may be off/suspended when auth is needed)
- BLE phone-as-key is primary auth (ESP32-C3 module on PDCM board, UART to S32K358)
- NFC card at door handle is secondary auth (reader on DDM, CAN message to PDCM)
- HeadUnit PIN is tertiary/backup only (dead phone scenario)
- HeadUnit boots preemptively on BLE auth (before button press) for instant-feel UX
- All timing/threshold parameters stored in flash, tunable via CAN from PC tuning app

**New hardware on PDCM:**
- ~~ESP32-C3-MINI-1 (BLE) — UART + 1 wake GPIO to S32K358 (~15mA scanning)~~
- *(Superseded 2026-12-01 by ADR-015: BLE moves to a separate cab-mounted Key Node on CAN FD. PDCM keeps 1 wake input from the Key Node. State machine, auth hierarchy and config-over-CAN unchanged.)*

**New firmware module:**
- `VehicleState.h/.cpp` — central state machine, replaces key-position logic in PowerManager

**New CAN messages:**
- 0x358: Vehicle State (on-change)
- 0x359: Battery Status (5000ms)
- 0x35A: Deep Sleep Command (on-demand)
- 0x35B: Lock Command (on-demand)
- 0x35C: Auth/HMI Trigger (on-demand)
- 0x35D: Config Update (on-demand)
- Consumes: 0x415 (HMI Shutdown ACK), 0x416 (HMI Power State), 0x417 (HMI PIN Auth), DDM NFC/door messages

**Config-over-CAN:**
All UX-affecting parameters (auth timeout, splash trigger, BLE RSSI threshold, deep sleep voltage, etc.) are tunable via 0x35D config messages from a PC tuning app. State machine logic stays in firmware for reliability. Two tuning paths: direct USB-to-CAN adapter, or WiFi through HeadUnit bridge.

**Rationale:**
- PDCM is the only module guaranteed to be awake (or wake-able) when the driver approaches — it must own auth
- HeadUnit in SC7 suspend or powered off cannot do BLE scanning
- State machine in firmware = rock-solid reliability, never dependent on Linux uptime
- DDM/PDM stay powered in LISTENING state for instant door unlock response
- Configurable parameters let UX be tuned in the truck without reflashing firmware
- Design target: better than OEM — zero perceptible lag from approach to engine start

**Full design:** `docs/plans/2026-03-25-vehicle-state-design.md`

---

## ADR-014: Environmental Qualification — Mount-Anywhere, AEC Grade 1

> **Amended by ADR-047 (2026-12-07):** cab-mounted modules (all modules since ADR-040) are designed for a **105 °C ambient**, with parts still rated to at least 125 °C. The 125 °C ambient below applies to anything mounted outside the cab.

**Date**: 2026-12-01
**Status**: Accepted — open items resolved 2026-12-01 (BLE → ADR-015, output stage → ADR-016, logic supply → below)

**Decision:**
The PDCM is designed to be mountable anywhere on the vehicle (cabin, firewall, engine bay), and operated in Canadian climate. Initial install is in the cab, but the design target is the engine-bay worst case.

**Requirements:**
- **Ambient operating range: −40 °C to +125 °C** (AEC-Q100 Grade 1 for ICs, AEC-Q101 for discretes, AEC-Q200 for passives — preferred wherever a qualified part exists)
- **Cold crank:** logic stays alive and outputs stay fully enhanced down to 4.5 V battery (ISO 16750-2 starting profile). PDCM drives the starter — it must not reset mid-crank.
- **Sustained overvoltage:** operate through 18 V continuous (failed alternator regulator). 24 V jump start is **out of scope** — owner decision, 12 V-only vehicle.
- **Load dump (revised 2026-12-01):** PDCM is designed to **ISO 16750-2 Test B (centrally clamped, Us* ≤ 35 V, 400 ms)** plus ISO 7637-2 pulses 1/2a/3a/3b. Test A (unclamped, up to ~101 V) is handled at **vehicle level**: fit a load-dump-protected alternator (avalanche rectifiers / protected regulator) or one central SM8S-class suppressor at the alternator B+. Why: no board-level part can absorb an unclamped dump (tens of joules) while also staying off at the 18 V failed-regulator condition — this is the standard OEM split (module = Test B, vehicle = central clamp). Action: verify what the truck's alternator has.
- No part is acceptable on the basis of being "on hand" — **no parts are on hand; everything is purchased to this spec**

**Component audit (2026-12-01):**

| Part | Status | Action |
|---|---|---|
| S32K358GHT1MPCST | ✅ Grade 1, −40/+125 °C | None |
| MCP2562FD-E/SN | ✅ −40/+125 °C | None (H-grade to +150 °C available) |
| DRV8876 | ✅ −40/+125 °C | Use DRV8876-Q1 (AEC-Q100) |
| INA180A1 | ✅ −40/+125 °C | Use INA180A1-Q1 (AEC-Q100) |
| TC4427A | ⚠️ grade-dependent | Must be **TC4427AVOA** (V = −40/+125 °C). E-grade rejected. |
| 16 MHz crystal (Citizen C326538, HC-49) | ❌ consumer (sibling part −10/+60 °C) | Replace with AEC-Q200 crystal, −40/+125 °C |
| ESP32-C3-MINI-1 | ❌ max +85 °C (N4) / +105 °C (H4X), not AEC | Replace — see Open Item 1 |
| Aluminum electrolytics (100µ/25V, 220µ/10V, 100µ, 10µ) | ❌ ESR rises ~10× at −40 °C → regulator instability | AEC-Q200 polymer or −55/+125 °C hybrid polymer |
| MLCCs (100n, 10µ, 22µ) | ⚠️ dielectric unspecified | X7R minimum (X8R near hot spots); C0G for crystal load caps. No X5R/Y5V. |
| AMS1117-3.3 / LM2596S-5 | ⚠️ not AEC, clone-dependent, fail cold-crank | Replace with AEC-Q100 regulators — see Open Item 2 |
| IRFZ44N | ⚠️ not AEC-Q101, standard-level gate, 17.5 mΩ | Replace — see Open Item 3 |
| IRF9540N (RPP) | ⚠️ not AEC-Q101 | Replace with AEC-Q101 P-FET or ideal-diode controller |
| SMBJ16A (input TVS) | ❌ breakdown 17.8 V — conducts and overheats on an 18 V failed-regulator condition | **Replaced (2026-12-01):** VBAT bus TVS = Vishay SMCJ33CAHE3_A/I (1500 W, **bidirectional** so reverse battery doesn't short through it, AEC-Q101, V_BR ≥ 36.7 V → stays off at Test B 35 V, clamps ISO 7637 pulses ≤ ~53 V). |
| Logic-supply front end | — | **Added (2026-12-01):** 2 A fuse (Littelfuse 0885002.DR) → 60 V Schottky NRVBS260T3G (reverse battery) → **LTC4380HMS-2#WPBF surge stopper** (AEC-Q100) + IPD50N10S3L-16 (100 V logic-level, AEC-Q101): SEL=GND → 31.5 V gate clamp → VIN_PROT ≤ ~27 V into the TPS55165-Q1 (36 V max). R_SNS 33 mΩ (≈1.5 A limit), R_DRN 100 k, C_TMR 2.2 µF → rides through ~770 ms at Test B, trips in ~28 ms on a short. VCC fed 20 k / 2.2 µF 100 V → rides through a 3 V / 40 ms crank (ADI datasheet Fig. 4). |
| 2512 shunts | ⚠️ power derating above 70 °C | Metal-strip AEC-Q200, sized at 125 °C derated power |
| PTC fuses (if used) | ❌ hold current ~1.5× at −40 °C, ~0.5× at +85 °C | Blade fuses (ATO/mini) |
| 1812 "10A" input fuse | ❌ no such 1812 part | Re-specify |
| Thick-film resistors, SS54, PESD3V3, Deutsch connectors | ✅ −55/+125 °C or better | AEC-Q200/Q101 variants at BOM time |

**Resolutions (2026-12-01):**
1. BLE → **ADR-015** (cab-mounted Key Node, CC2744R7-Q1, CAN FD)
2. Logic supply → **TPS55165-Q1** (TI, AEC-Q100 Grade 1, 2–36 V in, 5 V buck-boost; 1 A normal, ~0.4 A guaranteed during crank). Replaces LM2596S-5 + AMS1117-3.3.
   - **Refined 2026-12-01 — single 5 V logic rail, no 3.3 V LDO.** NXP S32K3 HW Design Guidelines Rev E2 (Fig. 1/5) explicitly supports VDD_HV_A = VDD_HV_B = VREFH = 5.0 V. Removes a part, removes LDO dropout from the crank path, gives 5 V I/O noise margin. VREFH fed from +5V through an AEC-Q200 ferrite (BLM18AG601SH1D) + 1 µF + 100 nF.
   - **S32K358 V15 (1.5 V core) generated by the on-chip SMPS controller** (PMOS_CTRL/VDD_DCDC, datasheet Fig. 25/32): PMOS PMV48XPA (NXP-recommended, AEC-Q101), Schottky PMEG3020EPA (30 V/2 A, AEC-Q101), inductor Coilcraft XGL4030-472MEC (4.7 µH, AEC-Q200 Grade 1), 22 µF X7R in/out. **Why not the NPN-ballast option:** V15 draws up to ~0.6 A at 125 °C (datasheet RUN max) — a linear ballast would dissipate ~1 W and push the 5 V load over the TPS55165-Q1's 0.4 A crank limit; the SMPS draws ~0.2 A from 5 V at the same load. VRC_CTRL (pad 11) is NC in SMPS mode — do not allocate PTE13.
   - Crank budget (worst case, 125 °C): V15 SMPS ~0.21 A + S32K358 I/O/analog ~0.02 A + MCP2562FD ~0.07 A + misc ~0.02 A ≈ 0.32 A < 0.4 A. Verify on hardware.
3. Output stage → **ADR-016** (Infineon PROFET+2 smart high-side switches)

**Open items (original text, retained for history):**
1. **BLE radio** — No Grade 1 BLE silicon exists. Best automotive parts (TI CC274xR-Q1) are AEC-Q100 Grade 2. Additionally, a BLE antenna inside an engine-bay box behind the firewall would have poor range to a phone approaching the cab. Leading option: move BLE off the PDCM onto a small cab-mounted "key node" (CC2744R7-Q1 has native CAN-FD), waking the PDCM via CAN wake or a dedicated wake line. Supersedes the "ESP32-C3 on PDCM board" hardware line in ADR-013 once decided.
2. **Logic supply** — Must hold 3.3 V/5 V through a 4.5 V crank and survive 18 V sustained + load dump: AEC-Q100 buck-boost or wide-input buck + hold-up, replacing LM2596 + AMS1117.
3. **Output stage** — With no parts on hand, ADR-001's discrete TC4427A + IRFZ44N + shunt + INA180 choice is re-opened. Options: (a) keep discrete topology with AEC-Q101 logic-level SMD MOSFETs (low single-digit mΩ, fixes cold-crank enhancement and heat), or (b) automotive smart high-side switches (e.g. Infineon PROFET) with integrated current sense, overcurrent and thermal shutdown.

**Also noted:** phones commonly shut down near −20 °C. NFC (DDM) and HeadUnit PIN are routine winter paths, not rare fallbacks — the backup auth flow must be fast.

**Rationale:**
- Mount location may change over the life of the build; designing to the engine-bay worst case once avoids a second board revision
- Canadian winters regularly reach −40 °C; cold crank, stiff electrolytics and consumer crystals are the classic no-start failures
- PDCM controls the starter and fuel pump — a brownout during crank is a functional failure, not a nuisance

---

## ADR-015: BLE Key Node — Off-Board, Cab-Mounted, CAN FD

**Date**: 2026-12-01
**Status**: Accepted
**Supersedes**: ADR-013 hardware line "ESP32-C3-MINI-1 on PDCM board"

**Decision:**
BLE phone-as-key moves off the PDCM onto a small dedicated **Key Node** mounted in the cab. MCU/radio: **TI CC2744R7-Q1** (AEC-Q100, Tj −40 to +125 °C, Bluetooth LE 6.0, integrated CAN-FD controller, HSM, 864 KB flash, VQFN-40). Key Node talks to PDCM over vehicle CAN FD and asserts a dedicated wake line to the PDCM.

**Why:**
- No Grade 1 BLE silicon exists — BLE cannot meet ADR-014 if it lives on a mount-anywhere board
- A BLE antenna inside a sealed box in the engine bay / behind the firewall has poor range to a phone approaching the cab. The radio belongs where the phone is.
- Production vehicles use the same split: key/access radio as a separate cabin module
- CC2744R7-Q1 is purpose-built for Phone-as-a-Key (TI digital key / PEPS target), automotive-qualified, and has native CAN-FD — no UART bridge, no extra transceiver logic
- Removes ESP32-C3 (consumer, max +85/105 °C) entirely

**Interface:**
- **CAN FD** (vehicle bus): auth events, RSSI, paired-device management, config — Key Node gets its own module ID and CAN range in silverado-platform
- **Wake line** (dedicated wire, **active-low open-drain** — corrected 2026-12-01): PDCM supplies the 10 k pull-up to +5V (plus ESD, 10 k series, 100 nF filter) into a WKPU-capable S32K358 pad (PTA25, WKPU[34]); the Key Node only needs an open-drain transistor to pull it to ground on authenticated phone detection. No logic-level matching between modules.
- **CAN wake:** CAN0_RX is also routed to a second WKPU pad because PTC2 cannot wake the MCU from STANDBY — needed for DDM NFC auth arriving over CAN while PDCM sleeps. Since ADR-023 that pad is PTC29 (pad 99, WKPU[47]), next to the transceiver; it was PTA30 / WKPU[37].
- **Power:** Key Node is always-on from battery (fused), own Grade 1 regulator; target ≤ 15 mA average while scanning

**Security (non-negotiable):**
The CAN bus is physically reachable. An unauthenticated "auth OK" frame would let anyone with a CAN tap unlock and start the truck. All Key Node → PDCM auth/lock/start-relevant messages carry an **AES-128 CMAC + monotonic freshness counter** (SecOC-style), keyed per-vehicle, verified in the S32K358 HSE. Key provisioning happens once at pairing/build time. Same scheme applies to DDM NFC auth and HMI PIN auth (0x417) messages.

**Firmware impact:**
- ADR-013 state machine, auth hierarchy and config-over-CAN unchanged
- Phase 4b Step 4 (ESP32 UART protocol) → Key Node CAN protocol
- Phase 4b Step 8 (ESP32-C3 firmware) → CC2744R7-Q1 firmware (TI SimpleLink SDK)
- HAL: UART for BLE no longer needed; add CMAC verify via HSE
- S32K358 pins: 1 wake input (was 3: UART TX/RX + wake)

---

## ADR-016: Output Stage — Smart High-Side Switches (Infineon PROFET+2)

**Date**: 2026-12-01
**Status**: Accepted — part-per-channel mapping pending
**Supersedes**: ADR-001 (discrete topology), ADR-010 (shunt tiers); partially ADR-004, ADR-005, ADR-012 (see notes on those ADRs)

**Decision:**
Replace the per-channel discrete chain (GPIO → TC4427A → IRFZ44N, low-side, shunt → INA180) with **Infineon PROFET+2 12 V smart high-side switches**. The family is AEC-Q100 Grade 1 (some parts Grade 0) — confirm per part number in its datasheet. Each switch provides: integrated N-channel power stage with charge pump, analog current sense (IS pin, ≤4% at nominal), overcurrent limit, overtemperature shutdown, open-load and short-to-battery diagnostics.

Example parts (sizing to be finalized per load):
- BTS7002-1EPP — 1 ch, 2.6 mΩ, 21 A nominal — fans, light bar, blower, fuel pump class
- BTS7008-2EPA — 2 ch, ~8–9 mΩ, 7.5 A nominal — lighting, heaters, modules, expansion

DRV8876 H-bridge (→ DRV8876-Q1) is unchanged.

**Why (in order of weight):**
1. **Wiring-fault safety.** With low-side switching, a load's feed wire is permanently at +12 V and the PDCM switches ground. If the wire between the load and the PDCM chafes against the frame, the load turns ON and the PDCM cannot turn it off — and no fuse blows because the load itself limits the current (fuel pump runs with the engine off; lights stay on and flatten the battery). With high-side switching, a chafed output wire is a dead short that the PROFET detects and latches off in microseconds. This is why OEM body controllers switch high-side.
2. **Meets ADR-014 natively.** Grade 1 silicon with integrated protection. Discrete path required AEC-Q101 MOSFET + V-grade TC4427A + AEC-Q200 shunt + INA180-Q1 per channel to get there.
3. **Cold crank.** The internal charge pump keeps the switch fully enhanced at low battery voltage; the discrete TC4427A path dropped the gate drive to battery voltage during crank.
4. **Part count.** ~46 × (driver ½ + MOSFET + shunt + amp + 2 resistors) → roughly 25–35 switch ICs. Fewer solder joints, fewer failure points, smaller board.
5. **Hardware protection independent of firmware.** Overcurrent/overtemp shutdown happens in silicon even if the MCU is hung — firmware overcurrent (ADR-004) becomes a second layer, not the only one.

**What stays the same:**
- Zero mechanical relays, generic channel pools, per-channel current sense into direct ADC (IS pin → ADC), firmware open-load / stuck-on / overcurrent detection, 4-tier load shedding, upstream fuse per channel (ADR-005 Layer 1), seat heater redundant series switch (ADR-005 Layer 3)

**Implemented 2026-12-01 (EasyEDA PDCM Rev B, sheets Out-High / Out-Med / Out-Low-A / Out-Low-B):**

| Tier | Part (LCSC) | Devices | Channels |
|---|---|---|---|
| High | BTS7002-1EPP, 1×21 A (C534824) | PH5, PH7–PH9 (U10, U12–U14) | FUELPUMP, WIPER, HORN, HTR_MASTER — *FAN1/FAN2/BLOWER/LIGHTBAR/ACC moved to the Power Bank Module (ADR-019)* |
| Medium | BTS7008-2EPA, 2×7.5 A (C534830) | PM1–PM7 (U15–U21) | LOBEAM_L/R, HIBEAM_L/R, TURN_L/R, BRAKE_L/R, REVERSE/AC_CLUTCH, FRONT_AXLE/ROCK_LT, SEATHTR_L/R |
| Low | BTS7040-2EPA, 2×3.5 A (C534839) | PL1–PL12 (U22–U33) | DRL/INTERIOR, COURTESY/BED_LT, PUDDLE/CRANK_EN (was FUT_EXT, ADR-019), AMP1/AMP2, HU_EN/GCM, CAM_FRONT/CAM_REAR, CAM_SIDE/PARK_SENS, RADAR/GPS_CELL, DASHCAM/FUT_MOD, EXP1–EXP6 |

- 46 loads + HTR_MASTER = 47 switches (+ DRV8876-Q1 H-bridge). **Seat-heater redundancy (ADR-005 L3):** HTR_MASTER output (via its fuse) is the VS supply (`VS_SEATHTR`) of PM7 — either device failing short still leaves one way to cut the heaters.
- Per-device network per Infineon datasheet Ch. 10: 4.7 kΩ on every IN/DEN/DSEL (loss-of-ground), RGND 47 Ω, CVS 100 nF, CVSGND 47 nF, COUT 10 nF per output, IS → RSENSE 1.2 kΩ → RIS_PROT 4.7 kΩ → 6.8 V zener (SZMM3Z6V8T1G) → RADC 4.7 kΩ → 220 pF → MCU ADC. k_ILIS ≈ 5450 → 1.65 V at 7.5 A.
- Control: DEN in 3 groups (DEN_H/DEN_M/DEN_L), one shared DSEL (PF_DSEL), one IN per channel, one dedicated ADC per device (28). DEN low + IN low = 0.6 µA sleep.
- ~~Per-channel output fuse holders~~ — **removed 2026-12-01** (owner: "we're using the digital-fuse parts"). Outputs go PROFET OUT → 10 nF → connector. Install-time per-load protection is the firmware software fuse (ADR-005).
- PROFET+2 limits: VS 28 V static, VBAT(LD) 35 V (Test B), 3.1 V crank operation; tON/tOFF ≈ 60/50 µs → PWM channels run 100–200 Hz.

**Open items:**
- **PWM on high-current motor channels.** PROFET switching losses limit practical PWM frequency (typically low hundreds of Hz). Confirm from datasheet that cooling fans / blower are acceptable at that frequency (audible whine, thermal). If not, those few channels get a dedicated automotive high-side gate driver + AEC-Q101 MOSFET exception — documented, not ad hoc.
- **Per-load part mapping** and thermal budget at 125 °C ambient
- **Connector re-check (ADR-012):** pins now carry switched +12 V; loads return to local chassis ground
- **Firmware:** GateDriver → simple IN/DEN control; CurrentSense → IS-pin ratio (kILIS) scaling + DSEL mux on multi-channel parts + fault-current level detection
- **Pin allocation:** each PROFET needs IN per channel, DEN (diag enable) and IS (→ ADC) per chip, DSEL on 2-ch parts — re-run allocator

---

## ADR-017: Multi-Module Daisy Chain, Master/Slave PDCMs, Role Set in Configuration

**Date**: 2026-12-01
**Status**: Accepted (hardware implemented on PDCM Rev B; protocol + platform work open)

**Requirement (owner):** Multiple PDCMs — and every other module on the platform — must be daisy-chainable with any module at any position in the chain. One PDCM is the master; any others are slaves. Role/position must be **set in programming**, not by hardware straps, for every module type.

**Decision:**
1. **CAN FD bus is a physical daisy chain.** Every module has CAN IN + CAN OUT (pass-through on the PCB, transceiver stub < 30 mm). Same connector pinout on all platform modules.
2. **Software-switchable split termination on every module.** CANH/CANL → 60.4 Ω → automotive photorelay (Toshiba TLX9185A, 80 V, AEC-Q101) → split node → 4.7 nF → GND; one relay per leg so an unterminated node stays symmetric. MCU GPIO `CAN0_TERM_EN` (PTA2, pad 124) drives both relay LEDs via 2N7002KQBZ. **Default at power-up: unterminated**; firmware enables it when the module's config says it is a bus end. Only the two physical end modules terminate.
3. **Role and instance live in flash config**, set from the PC tuning app over CAN (extends ADR-013 config-over-CAN): `role` (master | slave), `instance` (0..7), `bus_end` (termination on/off). Identical hardware for every PDCM — no straps, no harness coding.
4. **Commissioning by unique ID.** An unconfigured module stays silent except for a commissioning frame carrying its S32K358 128-bit UID; the tuning app addresses it by UID to assign role/instance/termination (address-claim style, like CANopen LSS). Prevents two fresh modules colliding on the same IDs.
5. **Master/slave split:** master PDCM runs VehicleState (ADR-013), auth, load shedding and the Key Node interface; slave PDCMs are output/input expanders that execute master commands and report switch inputs, currents and faults. Same firmware image, behaviour selected by `role`.
6. **Wake:** slaves wake on CAN traffic (CAN0_RX is routed to a WKPU pad — PTA30). Only the master needs the Key Node wake line.
7. **CAN ID plan:** each instance needs its own ID block. Instance 0 (master) keeps PDCM 0x350–0x36F; slave instances get separate blocks — to be allocated in `silverado-platform` BusAllocation.md along with the same scheme for every other module type.

**Why:** Fixed on-board termination only works when the module's position is known at build time. A harness termination plug works but makes position a wiring decision; the owner wants it in programming. A photorelay is the standard way to switch termination: it isolates the MCU from ±58 V bus faults and adds only a few pF.

**Open:** commissioning/config protocol spec; CAN ID blocks per instance in silverado-platform; apply the same daisy-chain + switchable-termination block to ECM/HMI/DDM/PDM/Key Node designs.

**Correction 2026-12-05 (part choice in decision 2):** the Toshiba TLX9185A is a **phototransistor** coupler (IRLED + photo-transistor, CTR 50–600 %), not a photorelay. At ~5 mA of LED current it guarantees only 2.5–5 mA of collector current, in one direction only. A 120 Ω split termination carries ~15 mA per leg when dominant, in both directions. Rev B was archived before fab, so no hardware is affected. The concept (isolated, floating split-termination switch, unterminated by default) is unchanged. The replacement block, first used on the gateway CAN pages:
- CANH → 57.6 Ω → drain of MOSFET A; CANL → 57.6 Ω → drain of MOSFET B. A Nexperia 2N7002BKS dual 60 V N-MOSFET has its sources tied, and that common-source node is the split node (4.7 nF/100 V to GND).
- The gates are driven from the split node by a Vishay **VOMDA1271** photovoltaic MOSFET driver (AEC-Q102, −40…+125 °C, 8.5 V, integrated fast turn-off). The switch floats with the bus common mode, conducts in both directions, and blocks ±60 V when off.
- 57.6 Ω instead of 60.4 Ω: with 2 × R_on (~2 Ω at 25 °C, ~3.3 Ω at 125 °C) the total is ~119–122 Ω.
- LED: 5 V through 470 Ω (~7.8 mA), switched by a 2N7002KQBZ from the MCU TERM pin, with a 10 kΩ gate pull-down so the node stays unterminated until firmware turns it on.
- No integrated automotive photorelay rated to 125 °C was found in the LCSC library. TLX9175J is 85 °C, TLX9160T is a 1.5 kV part.

---

## ADR-018: Connector System — TE Deutsch Autosport (AS), MIL-C-38999 Series 1.5

**Date**: 2026-12-01
**Status**: Accepted (owner chose AS + will buy crimp tooling). Contact-letter pinout pending TE insert drawings.
**Supersedes**: ADR-012 (Deutsch DT/DTM/HD)

**Decision:** All PDCM harness connections use TE Deutsch Autosport AS circular connectors (motorsport derivative of MIL-C-38999 Series 1.5 / LN29729). Board-side parts are **AS2xx PCB box-mount receptacles** (2-hole flange, supplied with contacts); harness side is AS6xx free plugs. Battery feed and module ground use sealed studs.

**Why:** positive threaded lock that doesn't vibrate loose, interfacial wire seals, −55/+175 °C contacts (beyond ADR-014), metal shell for EMC, high density (6 connectors instead of 13), keyways stop mismating, and identical CAN IN/OUT shells make the ADR-017 daisy chain a plug-for-plug match on every module.

**Contact ratings (TE AS catalog):** size 22D 5 A · size 20 7.5 A · size 16 20 A. One contact per circuit — **no paralleled contacts** (owner, 2026-12-01); loads ≥ ~15 A live on the Power Bank Module (ADR-019).

**Allocation (Rev B):**

| Ref | Part (receptacle) | Contacts | Carries |
|---|---|---|---|
| J1 | M8 sealed stud (enclosure) → **Würth 74650195R** on PCB | — | VBAT main feed (external fuse at battery) |
| J2 | M6 sealed stud (enclosure) → **Würth 74650195R** on PCB | — | PDCM GND (logic, PROFET bias, H-bridge motor return, TVS return) |
| ~~J3~~ | — | — | **Removed 2026-12-01 (ADR-019):** no 20 A+ loads on the PDCM, no paralleled contacts |
| J4 | **AS222-21** (shell 22) | 21 × #16 | FUELPUMP, WIPER, HORN (1 × #16 each), 14 medium outputs, TC_MOTOR_A/B — 19 used, 2 spare |
| J5 | AS218-32 (shell 18) | 32 × #20 | Low tier, 24 outputs ≤3.5 A — 24 used, 8 spare |
| J6 | AS214-35 (shell 14) | 37 × #22D | 15 SWIN_*, SENS_5V / TC_POS_SIG / sensor GND, BTN_LED_P/N, KEY_WAKE_N, FAN1/FAN2/BLOWER_CMD, 4 switch-return GNDs — 28 used, 9 spare |
| J7 | AS208-35 (shell 08) | 6 × #22D | CAN IN: CAN0_H, CAN0_L, CAN GND/shield + 3 spare (**now AS208-98, 3 × #20: ADR-035**) |
| J8 | AS208-35 (shell 08) | 6 × #22D | CAN OUT — identical to J7, same keyway (daisy chain pass-through) |

- **Gender:** J4/J5/J6 **socket** (PDCM is the energized side — outputs, SENS_5V, LED drive); J7/J8 **pin**, so every CAN daisy-chain cable is identical (socket plugs both ends). CRANK_EN is a low-tier output on J5 contact F.
- **Pinout:** `hardware/connectors/PINOUT.md` (contact-by-contact, 2026-12-02). JTAG header renamed J1 → J9 so J1/J2 stay the power entry.
- **Keyways:** N (red, standard) everywhere. Different insert arrangements already can't cross-mate. J7/J8 intentionally identical.
- **Unused cavities:** must be plugged with filler plugs (600300-xx) to keep the seal.

**Crimp tooling (owner to buy):**

| Contact | Pin / Socket | Crimp tool | Positioner | Insert/extract |
|---|---|---|---|---|
| 22D | 38941-22 / 38943-22 | M22520/2-01 | M22520/2-09 (pin) · /2-07 (socket) | M81969/14-01 |
| 20 | 38941-20 / 38943-20 | M22520/2-01 | M22520/2-10 | M81969/14-10 |
| 16 | 38941-16 / 38943-16 | M22520/1-01 | M22520/1-04 | M81969/14-03 |

Wire insulation OD must fall inside each contact's seal range (22: 0.76–1.37 mm, 20: 1.02–2.11 mm, 16: 1.65–2.77 mm), so use thin-wall motorsport wire (e.g. M22759/32 "spec 55").

**Footprints (2026-12-02):** built in EasyEDA (personal library) from MIL-STD-1560C coordinates (raw table re-checked against the parse) and TE dwg 603592 tails: #22D/#20 tails 0.72 max → 1.0 mm drill (1.6 mm pad #22D, 2.0 mm #20); #16 tail 1.57 max → 1.85 mm drill, 3.0 mm pad. Silk = rear-body ØG + master-key mark at 12 o'clock; courtyard ØG + 0.5 mm; panel cut-out ØH on the mechanical layer. Socket footprints mirrored. EasyEDA pad numbers are case-insensitive → lowercase 38999 contacts entered as doubled letters (AA = a).

**Power entry (owner-approved 2026-12-02):** sealed bulkhead studs live in the enclosure wall (M8 VBAT, M6 GND); a short internal lead with ring lugs runs to a PCB-mounted **Würth WP-THRBU REDCUBE 74650195R** per stud — THR, 9 pins (3×3, 8.87 mm span, Ø3.2 mm pads / Ø1.85–1.90 mm holes), M5 blind thread 4.0 mm deep, 2.2 N·m, 85 A max @ 20 °C (Würth: operating current depends on PCB, lug and cable), −55…+150 °C, PCB 1.6–2.0 mm. Battery-cable torque and vibration stay in the enclosure, never on the PCB. Not stocked at LCSC → DigiKey/Mouser/Farnell. Layout requirement: heavy copper at the entry so the terminal rises < 25 K at 125 °C ambient (worst-case PDCM load ≈ 60 A continuous / 75 A peak after ADR-019). Internal screw length = lug thickness + ≤ 4 mm.

**Open:** cross-check against TE's AS insert drawings before fab; enclosure wall layout (ADR-020).

---

## ADR-019: Power Bank Module (PBM) — Heavy Loads Off the PDCM

**Date**: 2026-12-01
**Status**: Accepted (owner). PDCM-side changes in progress; PBM is a new, separate module design.

**Decision:** No load ≥ ~15 A is switched by the PDCM. Heavy loads are switched by a separate **solid-state Power Bank Module** mounted near the battery / main power distribution and controlled by the master PDCM.

- **Control:** CAN FD slave on the ADR-017 daisy chain (same AS208-35 CAN IN/OUT). Master PDCM commands channels; PBM reports current, temperature and faults.
- **Starter interlock:** the starter channel needs BOTH the CAN command AND a hardwired `CRANK_EN` line from the PDCM (PDCM PROFET channel, formerly FUT_EXT, PL3/U24 OUT1). A CAN fault can never crank the engine.
- **Fail-safe on CAN loss:** fan power ON (matches ADR-005 fans → 100%), starter forced OFF, light bar / accessory OFF.
- **PBM channels (initial):** FAN1_PWR, FAN2_PWR, BLOWER_PWR, LIGHTBAR, ACC, STARTER + ~2 spares — automotive high-current smart switches (30–60 A class, digital fuse per channel), proper heavy power connectors, own S32K3-family MCU (same toolchain).
- **Fans and blower:** brushless units with integrated controllers. PBM switches their power feed; the PDCM sends low-current PWM speed commands (`FAN1_PWM`, `FAN2_PWM`, `BLOWER_PWM` — MCU eMIOS pads 83/81/71).

**Why:** owner: no heavy current (20 A+) through the PDCM. Removes the need for 20 A+ contacts/paralleled pins and ~10 W of switch dissipation from the PDCM box; keeps heavy wiring short; solid-state keeps digital fuse + diagnostics that bare relays would lose.

**PDCM changes (2026-12-01):** removed PH1–PH4 and PH6 (FAN1, FAN2, BLOWER, LIGHTBAR, ACC BTS7002 blocks, U6–U9, U11); FUT_EXT → CRANK_EN; MCU stubs renamed (FAN1/FAN2/BLOWER_IN → *_PWM) and freed stubs removed (LIGHTBAR_IN, ACC_IN, PH1/2/3/4/6_ADC). High tier now FUELPUMP, WIPER, HORN, HTR_MASTER (~10 A class).

**PWM command output stage (2026-12-02):** per channel (FAN1, FAN2, BLOWER — Out-High sheet, U35–U37):
- **Infineon HITFET BSP75N** (C114056, PG-SOT223-4, AEC qualified; Data Sheet Rev 1.4): 60 V, V_DS(AZ) 60–75 V clamp, short-circuit protected up to 36 V, load dump 80 V, Tj −40…+150 °C, V_IN(th) 1–2.5 V (direct 5 V logic), I_D(lim) 1–1.9 A, thermal trip 150–180 °C with auto-restart, t_on/t_off 10/20 µs max (fine for 100 Hz–1 kHz PWM). Infineon BSP75NHUMA1 (C454917) is not available at LCSC; C114056 is stocked.
- MCU eMIOS → **1 k series** (protects the MCU pin if the switch fails D–G; still >2.5 V at IN with the 2 mA post-shutdown input current) → IN, **10 k pull-down** (switch defined OFF while MCU pins float in reset).
- Drain = `xxx_CMD` → connector: **4.7 nF / 100 V** X7R 0603 (GCM188R72A472KA37D, C426631) + **PESD1IVN24L-Q** ESD diode.
- **Readback:** 100 k / 20 k divider + 1 nF C0G (GCM1555C1H102JA16D, C437434) → `xxx_CMD_FB` on the ADC pads freed by PH1–PH3 (pads 1, 4, 145). Firmware checks: OFF → line high (controller pull-up present); ON → line low; OFF and ~0 V → open wire or short to GND; ON and high → short to battery. Full scale 30 V; injection into the MCU ≤ 0.6 mA at the 60 V clamp.
- **Interface requirement for the fan/blower controllers:** ground-switched (open-collector) PWM command with the controller's own pull-up (≤ battery voltage). Most OEM-style brushless fan/blower controllers use exactly this; confirm when the fans are chosen.

**Pins (allocator, no pad moved):** FAN1/FAN2/BLOWER_PWM pads 83/81/71; FAN1/FAN2/BLOWER_CMD_FB pads 1/4/145; CRANK_EN_IN pad 101; spares: SPARE_ADC1 pad 2, SPARE_ADC2 pad 146, SPARE_DO1 pad 56, SPARE_DO2 pad 61.

**Open:** connector pins for FAN1/FAN2/BLOWER_CMD + CRANK_EN (J6, Connectors sheet); PBM design (new EasyEDA project).

---

## ADR-020: Enclosure — Custom 3D-Printed, Tight Around the PCB

**Date**: 2026-12-02
**Status**: Accepted (owner: custom 3D-printed, as tight as possible). Print material/process open — see below.

**Decision:** the PDCM enclosure is custom-designed around the PCB and 3D printed, minimizing volume. Geometry follows from the AS box-mount receptacles: they stand on the PCB and exit through the panel parallel to the board, with the flange 13.6–14.5 mm above the PCB top (TE dwg 603592) → the connector panel sits ~14 mm over the board, so parts under it must be ≲ 10 mm tall. Studs (ADR-018) go in a wall with an internal lead to the REDCUBE terminals.

**Requirements the enclosure must meet (from ADR-014/016/018):**
- Temperature: −40…+125 °C ambient if mounted in the engine bay (mount-anywhere); ≈ −40…+85 °C in the cab.
- Heat: ~5–8 W internal worst case (PROFETs, buck-boost, MCU). PROFET heat leaves through their exposed pads into PCB copper — needs a path out of the box.
- EMC: the AS connectors' metal shells are meant to bond to a metal panel.
- Mechanics: connector flange screws and coupling torque; M8/M6 stud torque (≈ 10–15 N·m on M8); vibration; sealing.

**Material options:**
| Option | Temp | Heat path | EMC | Notes |
|---|---|---|---|---|
| Printed aluminum (SLM/DMLS AlSi10Mg) | ✓ engine bay | ✓ box is the heatsink | ✓ shell bonding | Thin walls → tightest; costlier; sealing faces need a gasket |
| Printed nylon (MJF PA12) | cab only (softens under load ~95 °C) | ✗ | ✗ | Cheap — ideal for fit-check prototypes |
| Nylon body + aluminum base/connector plate | ✓ with care | ✓ via base plate | ✓ via plate | Middle ground |
| PLA / PETG / ABS / ASA | ✗ | ✗ | ✗ | Not suitable |

**PCB rules that hold for every option:** keep the bottom side under PROFET clusters free of components, with thermal vias under each exposed pad, so a thermal pad can press the board onto a metal floor; GND-ringed mounting holes for chassis bonding; nothing taller than ~10 mm under the connector panel.

**Open:** owner to choose the print material/process (recommendation: printed aluminum for the real unit, PA12 for fit checks).

---

## ADR-021: PCB — 6-Layer Stack-up (now 12 layers, ADR-022 → ADR-024), Two-Sided Placement, First-Pass Floorplan

**Date**: 2026-12-02
**Status**: Accepted (first pass placed; refinement + routing next)

**Stack-up:** 6 copper layers, 1.6 mm (REDCUBE needs 1.6–2.0 mm; AS #16/#20/#22 tails 2.5 mm). Planned roles: Top = components, routing, VBAT pours under the PROFET exposed pads · Inner1 = GND · Inner2 = signals · Inner3 = **VBAT plane** · Inner4 = GND · Bottom = signals + small passives. Copper weights to confirm with the fab (target 2 oz on the VBAT-carrying layers).
**Why 6:** ~120 MCU signals fan out to 23 PROFET cells across the board; VBAT carries ≈ 60 A continuous; two GND reference planes keep EMC sane in a box that may be plastic (ADR-020). A 4-layer board would need a larger outline for the same routing.

**Placement rules:**
- Top: ICs, connectors, power parts, anything tall. Bottom: only 0402/0603 passives and small diodes (≲ 1 mm) — the bottom faces the enclosure floor through a soft gap pad.
- Each PROFET cell: device + VS decoupling + clamp zener on top; IN/DEN/DSEL/RGND resistors and output caps on the bottom **outside the exposed-pad zone** (kept clear for thermal vias); outputs face the cell's connector.
- No bottom parts over IC thermal-via fields (U2, U5, U34).

**First-pass floorplan (120 × 105 mm):** J4 + J5 across the top, J1/J2 terminals top-right (studs in the right wall), J6/J7/J8 along the bottom; J4's 11 PROFET cells in a bank below/beside J4, J5's 12 beside the MCU; MCU centre; power column on the right; input conditioning + BSP75N command cells between J6 and J7; CAN between J7 and J8; H-bridge at the left edge near J4. Connector flanges assumed lozenge A × L with hole axes horizontal (TE dwg 603592) — confirm against the real flange outline before the lid is drawn. Placement packed by script (cell templates + region packer); 549 parts on board (137 top / 412 bottom); PCB DRC: 0 clearance errors (unrouted only).

**Placement refinement (2026-12-02, DRC 0 clearance errors after every step):**
- **PROFET banks:** cells re-assigned to slots by output-to-contact distance (pairwise-swap optimisation) — J4 bank output length 706 → 567 mm, J5 bank 695 → 636 mm; PH9 (HTR_MASTER) sits 9.5 mm from PM7 whose supply it feeds.
- **MCU:** 19 × 100 nF on the bottom in the 3 mm band between the pad ring and the 8 × 8 mm exposed pad, one per supply pin (+5V ×9, V15 ×6, V11 ×4) plus V25/VREFH; bulk 0805s just outside the outline; VREFH ferrite + 1 µF beside pin 16; EP footprint kept clear for thermal vias. V15 SMPS (PMOS, Schottky, 4.7 µH, 2 × 22 µF) in a tight loop at pins 27/28 (top); crystal + load caps at pins 23/25 on the far side from the switch node; JTAG J9 above the top-left pins, reset cap at pin 167.
- **Power column (right edge), in current-flow order:** TVS by J2 → 2 × 100 µF hybrid → Q2 + LTC4380 + 33 mΩ sense (Kelvin to SNS/OUT) → VIN_PROT 10 µF → TPS55165 with L2 tight across SW1/SW2 → +5V caps; F1 → D4 → U3 in the narrow sub-column; small parts on the bottom at their pins; U2 thermal-via field kept clear.
- **CAN:** MCP2562FD between J7/J8 (logic pins toward the MCU), CAN ESD between it and the connectors, termination relays either side; termination halves/split cap/driver on the bottom at their pins.
- **Inputs:** each of the 15 switch channels is a straight row out from its J6 contact (ESD → pull-up → series R → filter C); key-wake, LED driver, sensor-supply and TC-position groups the same way from contacts 19–23; battery divider at the MCU's BATT_ADC pin.
- **H-bridge:** rebuilt as a pocket — DRV8876 with its VM caps adjacent, 100 µF hybrid + fuse upright beside it, charge-pump/IPROPI/VREF/nFAULT parts at their pins (U5 thermal vias clear).
- **Mechanical:** 4 plated M3 mounting holes at the corners (no net yet — DC vs capacitive chassis bond depends on the ADR-020 material); J1 moved to (105.5, 95.5) to clear the top-right hole.
- **Silkscreen:** passive designators (R/C/D/FB, 497) moved to the assembly layers (fab drawing keeps them); 51 component designators stay on silk at 1.0 mm.

**Copper / power distribution (2026-12-02):**
- Copper 1 oz outer (the MCU's 0.5 mm-pitch pads have 0.2 mm gaps — below typical 2 oz etch limits) and 1 oz inner. Rule set: JLC preset (min track 0.127 mm, default 0.254, vias 0.3/0.61 mm, 0.15 mm spacing), forked into a document-local custom configuration so net rules can be added (see Output routing).
- Inner planes as solid pours: Inner1 GND, Inner3 VBAT, Inner4 GND; Inner2 = signal layer.
- 12 vias (0.3 mm, 0.9 mm pitch) under every PROFET exposed VS pad to the VBAT plane (PM7's on VS_SEATHTR); 36 GND vias under the MCU pad. **Fab note: specify filled + capped vias (via-in-pad) so the exposed pads don't wick solder.**
- PROFET outputs to be carried as per-net copper pours on Top and Bottom (current through three 0.4 mm pins can't be done with a single routed track), signals by the router on Top/Inner2/Bottom.
- J4 pinout: seat heaters (5 A) moved to outer-ring contacts H/J, turn signals to inner S/T — every inner-ring contact now ≤ 3.5 A.

**Floorplan v2 — ring layout (owner-approved 2026-12-02):** with J4 in the corner its cells stacked 3–4 rows deep and back-row output corridors could not pass the front row. Re-floorplanned to **132 × 112 mm** (+17 %):
- J4 at (28.5, 83.5) in a square ring of 12 slots (3 per side, 22.8 mm from centre), J5 at (83.3, 85) in an 11-slot ring (3 top/bottom/right, 2 left — leaves a ~3 mm channel between the rings for control lines). All 23 PROFET cells face their connector.
- Joint current-weighted assignment over all 23 slots: every ≥ 4 A output now 12–17 mm from its contact (FUELPUMP 13, HORN 13, WIPER 16, seat heaters 15–17 — was 12–55 mm); longest low-current output 31 mm (was 62). One low-tier J5 cell (U32) sits on J4's spare slot.
- Refined blocks moved as rigid groups (internal layouts preserved): power column + J1/J2 (+12, +7), MCU block + battery divider to U1 (69, 30), CAN block + J7/J8 rotated 90° into a vertical pair at x 97, H-bridge pocket rotated 90° above the inputs. J6 + inputs unchanged.
- Via arrays (PROFET VS, MCU GND pad) and inner planes rebuilt for the new positions/outline; 4 corner M3 holes. DRC: 0 clearance errors, nothing off-board, no courtyard intrusions.

**Output routing (2026-12-02):**
- J4/J5 pinout re-optimised against the ring layout (Hungarian min-total-path matching, ≥ 4 A outputs restricted to outer-ring contacts, then pairwise-swap crossing removal: 5 crossing pairs → 1, the motor path). Schematic, PCB and `PINOUT.md` updated.
- Each output: solid **fill** over its pin group (pours only join SMD pins through thermal-relief spokes — unacceptable at 3–10 A), pad-hugging fills on its connector contact (Top + Bottom), stitching vias just past the pin tips, a 0.5 mm bottom track from the output capacitor to a stitching via, and a corridor **pour** (1.2 mm first 2 mm so sibling outputs keep 1.4 mm apart, then 1.6–3.5 mm by current) on Top and Bottom.
- The 10 high-current outputs (FUELPUMP, WIPER, HORN, LOBEAM ×2, HIBEAM ×2, SEATHTR ×2, AC_CLUTCH) are carried by those corridor pours.
- **All 41 outputs connected (2026-12-02), DRC 0 clearance errors.** The 22 low-current outputs (≤ 3.5 A, incl. inner-ring contacts and the cross-ring EXP paths) and TC_MOTOR_A/B (DRV8876, ≤ 3.5 A) are **1.0 mm tracks** on Top/Bottom:
  - Net rule `OUT_1MM` (min 0.3, default 1.0 mm) and via rule `OUT_VIA` (0.8/0.4 mm) on these 24 nets.
  - Narrower only where geometry forces it: ≤ 1.5 mm long at 0.6 mm; 0.4 mm only for the last ~1.7 mm into the DRV8876 OUT2 pin and a 1.4 mm stretch on RADAR. A neck that short heats < 1 K at 3.5 A — the wide copper either side conducts the heat away. 355 of the 407 mm of output track is full width.
  - Only EXP4 and TC_MOTOR_B change layer; each layer change is a **twin via** (two 0.4 mm vias linked on both layers) for current sharing and vibration redundancy.
  - Each cell's output stitching vias are tied to its pin fill by a solid Top **bridge fill**; the earlier corridor pours for these 24 nets were removed (obstacles had broken them).
  - Routed by a custom grid A* (0.1 mm clearance-distance map, Top/Bottom only, width levels 1.0/0.8/0.6/0.4 mm with rising cost). EasyEDA's autorouter ignored the net-rule width (routed at 0.36 mm) and stalled when the rule forced 1 mm.
  - **Firmware limit:** no software fuse on these 24 channels may be set above 3.5 A (contact rating and copper sizing).
- **Seat-heater supply link** VS_SEATHTR (PH9/U14 → PM7/U21): solid fills over the pins, 4 stitching vias, pours on Top and Inner2.
- **Power fan-out:** every SMD VBAT/GND pad has its own 0.3/0.61 mm via to the planes on a 0.3–0.4 mm stub.
- **EasyEDA DRC quirk:** the connection check sometimes reports a GND via as "disconnected" although it sits in solid plane copper. Checked against the pour fill data; one flagged via even overlapped an accepted one. Via sites are therefore kept only once the DRC accepts them; where none is accepted, a short track runs to an accepted GND via.

- **J6 inner GND contacts** (inside the contact field, which the planes can't enter): contact 37 runs up the field's 90° channel to GND contact 18. Contact 24, the TC position sensor return, is its own unbranched trace down the 270° channel to the GND pad of C207, the ADC filter capacitor. That is the analog ground point, so switch-return current never flows in the sensor's reference.

**MCU fan-out (U1, S32K358 HDQFP-172, 2026-12-02):**
- **Inner pad row escapes inward.** The two staggered rows are 0.65 mm pitch each, and the 0.35 mm gap between outer-row pads can't pass a track at 0.152 mm pad clearance. So every inner-row signal/supply pin drops on a 0.5/0.3 mm via in the 3 mm band between the inner row and the exposed pad, in two staggered rows: A at 6.55 mm and B at 5.40 mm from centre, alternating by pin.
  - The 1.15 mm row offset keeps ≥ 0.29 mm plane copper between antipads, so the GND planes under the EP stay joined to the rest of the plane all round. Verified by a flood fill with 0.15 mm erosion; the no-connect and GND pin columns give wider gaps.
  - The two corner pins that would cross (SW, SE) escape on Top through the empty package corner instead.
- **Inner GND pins** (W side, pins 26/24/22): 0.25 mm Top tracks straight into the EP. The EP keeps its 36 thermal vias. A via that had been placed inside pin 24's pad was removed, because it would wick solder from a 0.3 mm lead.
- **Decoupling for the 17 inner-row supply pins** (+5V ×9, V15 ×3, V11 ×3, VREFH, plus the RESET_B cap): 0402s on the bottom, directly under the pin rows (no vias can go there — the Top pads fill that ring).
  - Each cap is radial: supply pad inward, joined to its pin's via by a 0.3 mm bottom track; GND pad outward.
  - All the GND pads land on a solid **bottom GND ring** (fill, 7.85–10.3 mm from centre). The ring is tied to the planes by the outer GND-pin vias, stitching vias at no-connect outer pins, and tabs to GND vias at the inner NC/GND columns.
- **Outer-row supply pins:** V15 pins 148/105/60 each sit beside an outer GND pin (150/107/58). Their 100 nF caps lie on Top across the pair, which gives the smallest possible loop, with the GND via just beyond. V25 (pin 19) is bridged the same way to GND pin 17. V11 (pin 21) has a radial Top cap whose GND joins that via.
- **Crystal X1 re-laid:** rotated 180° and moved 2.8 mm out, so EXTAL and XTAL no longer cross.
  - EXTAL: straight 4 mm to the near pad.
  - XTAL: 7 mm, passing between the crystal's pad rows to the far pad.
  - C28/C29 sit at their pads. No vias in either crystal trace, and the crystal is away from the V15 SMPS switch node.
- The +5V bulk caps C6/C10 moved 2 mm out to make room. VREFH bulk C26 sits at FB1's output.
- Planned and clearance-checked offline: 278 new objects against every pad, via, track and fill within 24 mm. EasyEDA DRC: 0 clearance errors. GND/VBAT fully connected.

**Logic-supply power section (2026-12-02, routed):**
- **TPS55165 (U2) was placed rotated 180° from its intended orientation:** input caps C34/C35 were beside the output pins, output caps C38/C39 beside the input pins, and L2 at the opposite end from SW1/SW2.
  - Fixed by rotating U2 with all its bottom-side parts as one group.
  - L2 is now vertical beside the switch pins: SW1 ≈ 3.5 mm (0.4 mm over the PGND pin, then 0.6 mm), SW2 ≈ 2 mm (0.4→0.8 mm). Neither switch node passes under the package.
  - Pins 4/5 → C34 and pins 16/17 → C38 are solid fills. Both PGND corner pins and the four inner GND pins tie into the EP, which has 8 thermal vias (the footprint's 4 plus 4 added).
  - The bootstrap caps (C31/C32) were flipped so each pad faces its own pin.
- **Fuse F1 was reversed:** its VBAT pad sat between its VBAT_F pad and D4. Rotated 180°: VBAT_F is now a 0.7 mm fill straight onto D4. The VBAT pad (2 A) gets a fill with 5 plane vias, replacing the single via on a 0.25 mm stub.
- **Main current path** D4 → Q2 → R10 → C45 → C35 → C34 → U2: 1.0/0.8 mm tracks. Every layer change is a doubled via.
- **LTC4380 (U3) cluster re-placed:** U3 on Top, 1 mm higher, with R7/R8/C44 moved off the area under it.
  - SNS/OUT Kelvin lines run as their own 0.2 mm traces onto the inner edges of the sense-resistor pads (R10, bottom), away from where the load current enters and leaves. Kelvin traces are 0.5 and 0.9 mm on the bottom.
  - DRN/GATE/FLT/TMR drop through vias between U3's pin rows. VCC pins 2/9 are joined straight across the package.
  - On the bottom, U3 can't work: the mirrored pin order would cross the two Kelvin lines.
- **Via-in-pad cleanup (board-wide):** 24 GND vias from the earlier power fan-out had their drill inside or within 0.2 mm of an SMD pad edge, which would wick solder (incl. the U5 pin 9, J9, C178 and D22 pads). Each was moved out to ≥ 0.35 mm from every SMD pad edge, and pads that had shared a via were re-tied. The router now refuses any via within 0.35 mm of an SMD pad (IC exposed pads excepted).
- Signal router (page-side, `window.__RT2`): 0.1 mm clearance maps for Top/Inner2/Inner5/Bottom, A* with through-vias, width levels with rising cost (narrow only where needed), 45° string-pulling, and exact geometric checks for hand-placed copper. Fine-pitch IC pins get straight escape stubs first, so neighbouring routes can't box a pin in.

**Signal routing (2026-12-02, in progress):**
- **MCU power distribution:** +5V as a 0.4 mm ring on Inner5 (4.55 mm round the die), with spokes to every +5V pin via and one exit north. V15/V11/VREFH get radial lanes from their pin vias to r ≈ 9.9 mm. All five MCU rails are single islands.
- **PROFET cluster template defect (all 23 clusters):**
  - The series resistors (IN/DEN/DSEL) sit on Bottom directly under the PROFET's pin row.
  - The pin escape vias landed under the MCU-side resistor pads. Each PROFET-side track then had to wrap round its own resistor's MCU-side pad, which sealed that pad in: no route out on any layer.
  - Per inter-column gap there's room for one track, so with vias under the columns the cluster can't be routed in any order.
  - **Fix: per-cluster rebuild with corridor reservation.** Each MCU-side pad gets a virtual Bottom corridor running straight toward the pin side, and the cluster's local nets are routed around it. Their vias then land in the inter-column gaps, one track per gap, and each MCU net later drops straight down its own column.
  - All 23 clusters rebuilt.
- **MCU breakout fan-out ring (N/E/S sides):** the lanes ended at r = 13 mm in one line, 0.325 mm apart and alternating Top/Inner2, which leaves no room for vias. Routes leaving those tips sideways sealed in their neighbours. Replaced with a planned fan:
  - Each lane continues on its own layer, first at 45° and then radially, spreading to 0.5 mm pitch (1.0 mm per layer).
  - The lanes end in three staggered via rows at r ≈ 15.8–19 mm.
  - Geometry: 0.15 mm lanes, 0.82 mm between adjacent vias, 0.175 mm from a lane to its neighbour's via.
  - 67 tips are fanned. The rows also leave the corners free for the power rails to cross the ring.
  - The West side keeps direct escapes, because crystal X1 and the V15 SMPS (Q1/D1/L1/C22/C24) occupy that band by design.
- **Parts moved to clear the ring:**
  - J9 (JTAG) another +3.5 mm north, with R1–R3. Its GND pins get vias in the 1 mm gap between the header's pad rows, which is now reserved for GND (JTAG signals enter from the north on Inner2).
  - U4 (CAN transceiver) +2.2 mm east, with R13/C47.
  - C203/R264 (BATT_ADC filter cap and divider resistor, on Bottom under the east lane field): their GND pads tie into the Bottom GND ring with tracks. A via there would block lanes on every layer.
  - C15's V15 drop moved east of the cap, at (11.3, −1.07), clear of the RADAR/CRANK_EN lanes.
- **V15 SMPS switching group moved west:** Q1 (PMOS) and C24 (+5V input cap) went 1.8 mm west, D1 1.0 mm.
  - Why: Q1's gate/source pads sat 0.45 mm beyond the ends of the SW_START_BTN / SW_WIPER_INT / INTERIOR_IN stubs, with no via site possible.
  - The commutation loop C24 → Q1 → V15_SW → D1 → GND stays compact. V15_SW is 0.8 mm Top copper (3.4 + 1.8 mm). L1/C22 (the output side) did not move.
  - C24's GND pad has two vias on 0.5 mm stubs. PMOS_CTRL (gate drive, U1.27 → Q1.1) is 6.7 mm with 2 vias.
  - V11/V15 re-joined locally after the move (the router's first re-join took a 106 mm detour and was ripped).
  - PMOS_CTRL and V15_SW are now protected from rip-up.
- **East corner (U1.105–107, C15):** C15's V15 drop now sits at (11.95, −0.62) from U1 centre. That is the only band between the GPS_CELL lane (a −1.30) and the DASHCAM lane (a +0.33) where it clears both the lanes and the GND via. It joins the Inner5 V15 network in 1.3 mm.
- **South centre:** the V11 via (C21's tie) and one V15 via were moved off the LOBEAM_R/HTR_MASTER/TURN_L lanes. Those three tips now have fan slots.
- **Router fix:** fan-out lanes are only protected if they run radially *for their side* (horizontal on E/W, vertical on N/S). The earlier axis-aligned test also protected tangential route segments, which permanently clogged the corners.
- **Quality debt:** repeated rip-up has left several MCU nets long and via-heavy: LOBEAM_L_IN 196 mm / 15 vias, FRONT_AXLE_IN 168 / 11, HTR_MASTER_IN 151 / 12, HB_CS_ADC 130 / 13. Now that the structural blockers are fixed, the MCU nets outside the fan ring should get one clean re-route pass.
- **Router additions:**
  - **Tip bridging:** a route that starts inside a lane tip's capture radius is now joined back to the lane end. Before, a 37 µm gap could be reported as connected.
  - **Rip-up-and-reroute** (fixed-obstacle map, rip-mode A*, dangling-stub prune). Without negotiated congestion it thrashes on contested pairs, so it is used only for targeted clears.
- **Clean re-route pass (later the same day):**
  - All MCU-net copper outside the fan ring was ripped and re-routed hardest-first, with vias made costlier. Average vias per net fell from 4.1 to 3.4.
  - Then an accept/reject rip-up search inside EasyEDA command groups. Each attempt was rolled back unless the open count dropped; after a rollback, pad-less fragments are removed and DRC is re-run.
  - **U1.168 (outer-row GND pin) had no via**, so it was not connected to GND. That is what the long-standing "C30.2 → fill" ratline was. It now has a via at (−5.62, +10.75), made possible by jogging RESET_B's Inner2 lane 0.25 mm east between r 9.6 and 13.
  - **East-corner mini-fan:** the five short tips (CAM_SIDE / CRANK_EN / PARK_SENS / RADAR / GPS_CELL) got slot vias at rows 16.6 / 17.25 / 17.9, found by a backtracking row search so adjacent slots never share a row.
  - **Other fixes:** C16's V15 drop was moved off WIPER's line. FAN2_PWM and PL9_ADC got Inner2 lanes, each with a 45° jog between row-A escape vias. CAN0_L was restored at U4 by routing it ahead of CAM_SIDE_IN.
- **Status:** DRC shows 0 clearance errors. 104/112 MCU nets are connected; GND, all power rails, the buses, CAN and all outputs are complete. Still open:
  - RADAR_IN and BATT_ADC (East corner).
  - FAN2_PWM (South; GND and V15 vias beyond its lane end).
  - SW_BRAKE_SW1, DRL_IN, PM7_ADC, PM1_ADC and CAN0_RX's U1.33 half (West pocket).
  - PM2_GND: U16 pin 1 is boxed in by the 1.0 mm TC_MOTOR_A track, which won't re-route on Top at ≥ 0.8 mm.
  - Automated rip-up now only swaps which net is open. Finishing needs interactive routing, decoupling moved to Bottom, or a few signals moved to free MCU pins (owner decision).
  - About 30 MCU nets are long and via-heavy (8–18 vias). Tidy them before fab.

**Signal routing after the pin re-allocation (2026-12-03, ADR-023):**
- **PM2_GND:** connected on Top from U16 pin 1, running north along the package edge (x 26.19, 0.21 mm to the EP and to C98's VBAT via) to the existing PM2_GND via at (25.45, 61.05).
- **Rip and relabel:** all MCU signal copper outside the fan-out was ripped. Fan-out stubs and vias were renamed to their pad's new net. `importChanges` was run with **"Also update track's net" unticked**.
- **New fan-outs for pins that were unused before:**
  - Outer row: straight stubs to r 13.
  - Inner row: an under-package via on the two alternating rows (r 6.55 / 5.40), then an Inner2 lane to r 13.
  - Corner pins: 131 and 2 escape on Top into the empty corner.
  - North/east/south pins: the fan-out ring was completed with the same formula, a2 = ac + (a − ac)·1.538, rows rb + 0.65k. Mixing plain stubs with the old ring had boxed tips in behind the ring's diagonals.
- **Power copper moved out of the new escape lanes:**
  - 7 Bottom GND-ring stitching vias. The ring now has 12, mostly in front of the free south-east pins.
  - The +5V spur on Inner5 that exited up pad 141's lane. The +5V now threads between the two via rows at y 35.98 and exits at x 72.90.
  - Pin 128's +5V diagonal.
  - C14's V15 drop, now straight at x 69.95.
  - The V11 Top hop north of U1 (two vias and a jumper). It only closed a loop; V11 stays one net, and its dead branch was pruned.
- **Router lessons:**
  - Banning vias near U1 and reserving lanes as virtual copper both scored worse than plain routing (70 and 72 vs 76).
  - The rule that protects fan-out copper must be geometric. Protecting everything connected to a pin within r < 21 kept old route remnants and walled in tips.
  - Chunk deletes silently fail when a chunk holds an id EasyEDA has merged away. Delete the survivors one at a time.
- **West capacity:** the ten west signals with no channel moved to free south/east pads (ADR-023). Five of them routed at once on the south side. On the east side, pads 89–96 have no free ring slot (CAN and BATT_ADC parts sit there), so those fan-outs end in plain stubs.
- **Rollback leaks:** accept/reject rip-up inside command groups is not safe. Each rejected attempt can leave a previously connected net broken: the open count crept from 11 to 13, and BATT_ADC and GCM_IN had to be re-routed. Only use it with a full open-net check after every rollback, and re-route anything that drops.
- **East corner, step 1:** ripped the routes of BATT_ADC, GCM_IN, CAM_FRONT_IN, AC_CLUTCH_IN, CAM_REAR_IN and CAN0_TX/RX, keeping the CAN pins' fan-outs. Ring vias for pads 89, 91, 92 and 94, then re-routed: the moved nets first, then CAN, then the rest. BLOWER_CMD_FB, PM2_ADC and HIBEAM_R_IN now route; CAN0_TX/RX re-routed.
  - A direct rip-up round with no rollback made things worse (8 → 18 open): each rip opened more nets than it closed. It was discarded by closing the PCB without saving and reopening the saved version.
- **Step 2:** HORN_IN moved to pad 67 (ADR-023) and routed: 141 mm, 7 vias.
- **Status (end of 2026-12-03):** 97/105 MCU nets connected; DRC shows 0 clearance errors; saved. Open:
  - PM7_ADC (pad 94).
  - Boxed in at the tip: CAM_REAR_IN 98, AMP1_IN 112, PL5_ADC 114, AMP2_IN 138, SW_WIPER_INT 62.
  - Far-end branches: DEN_L (R160) and DEN_M (R88/R96/R104/R112).
- **Step 3, EasyEDA's interactive router driven through the browser:**
  - Single Routing (Alt+W) in "Around" mode connected PM7_ADC's local link (C125.2 to R133.2, between two vias) cleanly. My grid router had missed that gap.
  - For DEN_L's branch, "Around" finds no legal path. "Around & Push" found one but left ~240 clearance violations (shoved tracks and vias). It was undone (Ctrl+Z); a pour rebuild then brought DRC back to 0.
  - So the last nets lack space, not a better router.
  - Mapping for scripting it: `dmt_EditorControl.zoomTo(x_mil, y_mil, 30)` centres the view at screen (878, 305) at 2.46 px/mil.
- **Step 4, 12 layers (ADR-024):** PM7_ADC and PL5_ADC were finished at 8 layers (99/105). The last six (SW_WIPER_INT, CAM_REAR_IN, AMP1_IN, AMP2_IN, DEN_L, DEN_M) were finished on 12 layers: the U1 tips on Inner7/Inner9, the PROFET DEN branches with a fixed via template, SW_WIPER_INT on a new pad. Details in ADR-024. **Result: all nets connected (105/105 MCU nets, no ratlines), full DRC empty, saved.**
- **Earlier (94/105) status, superseded:**
  - East pads moved from the west, with no ring slot: BLOWER_CMD_FB 89, PM2_ADC 91, HIBEAM_R_IN 92, PM7_ADC 94, HORN_IN 96.
  - Singles: AMP1_IN 112, PL5_ADC 114, AMP2_IN 138, SW_WIPER_INT 62.
  - Buses: DEN_L, DEN_M.
- **Earlier status (superseded):** 89/105 after one pass plus two rip-up rounds. Open then:
  - West side (12): PM7_ADC, HIBEAM_R_IN, PM2_ADC, BLOWER_CMD_FB, HORN_IN, FAN1_PWM, SW_HORN, SW_REVERSE, SW_AC_REQ, SW_START_BTN, and the DEN_L / DEN_M buses that cross there.
  - Singles: AMP1_IN, PL5_ADC, AMP2_IN, SW_WIPER_INT.
  - Cause: the west side has no ring. The crystal, the V15 SMPS group and the west power-pin decoupling (V11/V15/+5V/VREFH on Bottom and Inner5) fill the band where those signals must escape, and no via fits within ~1.6 mm of their tips. Next step: clear a west escape band the same way the north was cleared.

**Open:** route-quality pass (long detours, via-heavy nets; Inner7/Inner9 are nearly empty); Top/Bottom GND fill + stitching; final DRC.

## ADR-022: PCB — 8-Layer Stack-up

**Status:** Accepted (owner-approved 2026-12-02). Supersedes the 6-layer count in ADR-021; everything else there stands. **Layer count superseded by ADR-024 (12 layers, 2026-12-03).**

**Context:** With 6 layers (Top / GND / Sig / VBAT / GND / Bottom) the board had one clear inner signal layer. After output routing about 330 signal nets remain — chiefly ~100 MCU ↔ PROFET control and current-sense lines fanning out from the 0.5 mm-pitch S32K358 to 23 cells around two connector rings — while Top and Bottom are crowded with parts (412 on the bottom) and output copper around both rings.

**Decision:** 8 copper layers, 1.6 mm board.

| Layer | EasyEDA | Use |
|---|---|---|
| L1 | Top | parts, outputs, short escapes |
| L2 | Inner1 | GND plane |
| L3 | Inner2 | signals (+ VS_SEATHTR link pours) |
| L4 | Inner3 | VBAT plane |
| L5 | Inner4 | GND plane |
| L6 | Inner5 | signals |
| L7 | Inner6 | GND plane |
| L8 | Bottom | parts, outputs, short escapes |

- Every signal layer has a ground plane next to it; L6 sits between two.
- All vias are through-vias, so nothing done on 6 layers changed: Inner5/Inner6 were added under the existing inner layers.
- Copper 1 oz on every layer (ADR-021). Specify 1 oz inner copper on the order — the VBAT plane carries up to ~60 A continuous.
- EasyEDA's physical stack-up definition is left at its default (the API offers no presets); use JLC's standard 8-layer 1.6 mm stack at order time. No controlled-impedance requirement (CAN FD runs are short).

**Consequences:** higher board cost per piece (not yet quoted — compare JLC prices for 6 vs 8 before ordering); a second clear signal layer for the MCU fan-out; three ground planes for return currents around the PROFET switching.

## ADR-023: MCU Pin Allocation — Placement-Aware

**Status:** Accepted (owner-approved 2026-12-03). Replaces the pad-order allocation in `s32k358_pin_allocator_revb.py`. Function rules (ADR-014/015/016/017/019) are unchanged.

**Context:** The Rev B allocator gave each function class the lowest free pads in pad-number order. It never looked at where each channel's parts sit on the PCB. With placement done, many MCU signals left U1 on the wrong side and wrapped around it. LOBEAM_L_IN, for example, left the east side to reach its resistor at the far west edge: about 80 mm and 10 vias. MCU routing stalled at 104/112 nets, with about 30 nets at 8–18 vias. The firmware header `PDCMConfig_S32K358.h` is still the old discrete-topology map (it has to be regenerated from the JSON anyway), so reassigning pins costs nothing in firmware.

**Decision:** the allocator now solves the whole assignment as one integer program (`scipy.optimize.milp`):
- **Constraints, same as before:**
  - CAN0, JTAG and RESET stay on their fixed pins; VRC_CTRL stays reserved.
  - Wake inputs go on WKPU pads.
  - PWM outputs use a unique eMIOS channel of type H/X/Y. Type G is not used.
  - Analog inputs use a unique ADC channel, P or S only (not the X external-mux channels), with at most 11 per ADC instance.
  - Outputs never use GPI-only pads.
  - The 4 SPARE placeholders are dropped. Whatever stays unallocated is spare (NC-flagged).
- **Cost:** ring travel = 14 mm × the angle, seen from U1's centre, between the pad and the signal's destination. The destination is the centroid of the net's far parts, taken from the PCB (`pcb_placement_revb.json`).
- **Congestion term:** 15 mm × the busiest 10° ring sector, counted as the signals passing it on their way round U1.
- **Tie-breakers:** inner-row pads +0.3 mm; ADC S-channels +0.2 mm; eMIOS instances other than 1 +0.5 mm.
- CAN0_RX_WAKE may join the CAN0_RX net at the transceiver end, so its destination is U4.

| | pad-order (old) | placement-aware |
|---|---|---|
| Ring travel around U1 | 2028 mm | 870 mm |
| Busiest 10° sector | 38 signals | 21 signals |
| Signals moved | — | 97 of 112 |

The spare pads end up together on the south-east corner (pads 64–96), which has few destinations.

**Escape check (same day):** two allocated pads had no legal PCB escape, so they joined `BLOCKED_PADS`:
- Pad 56: its lane is taken by the pin-58 GND via and C16 (V15 decoupling); there is no other via spot.
- Pad 126: in the north-east corner no under-package via slot is left between pads 124 and 128 (+5V) on either via row.

The allocator re-ran with `--keep`, which charges 10 mm for every pin that moves. Only two pins moved:
- HB_IN1: pad 56 → 64 (eMIOS_0 CH12).
- AC_CLUTCH_IN: pad 126 → 93.

Final ring travel is 890 mm; the busiest sector is still 21 signals.

**West-side capacity (same day, after routing):** the escape band west of U1 is taken by the V15 SMPS group (Q1/D1/C24/C20), crystal X1 with C28/C29, the VREFH filter (FB1/C26/C6), C25 and 21 power vias. It passes about 16 signals. Ten west pads found no channel and no via spot within ~1.6 mm, so they joined `BLOCKED_PADS`: 5, 6, 10, 13, 31, 32, 33, 34, 35 and 41. With `--keep`, exactly those ten signals moved to free south/east pads, with eMIOS/WKPU/ADC rules kept:
- To the south side: SW_START_BTN → 76 (WKPU[42]), SW_HORN → 82 (WKPU[36]), FAN1_PWM → 66, SW_REVERSE → 68, SW_AC_REQ → 65.
- To the east side: HIBEAM_R_IN → 92, BLOWER_CMD_FB → 89, PM2_ADC → 91, PM7_ADC → 94, HORN_IN → 96.

Ring travel is 1156 mm and the busiest sector 26 signals. That is longer but routable, and these are slow switch, PWM and sense lines. Moving the SMPS, crystal and reference filter instead would rework a switching loop, the crystal layout and the ADC reference for a few signals. Rejected.

**East corner (same day):** pad 96 joined `BLOCKED_PADS`. It sits in the CAN transceiver corner: no ring slot is left and its escape is enclosed. The allocator gained `MOVABLE`: with `--keep`, only the listed signals may move and every other one is frozen on its pad, so routed nets are never disturbed. HORN_IN moved 96 → 67 (south side, GPIO out). An earlier re-solve without the freeze moved DEN_H, an already-routed bus, off pad 172 to make room for PM7_ADC; that was rejected. PL5_ADC kept pad 114 but its ADC channel is now ADC2_S9.

**SW_WIPER_INT, 12-layer escape check (2026-12-03):** pad 62 has no via pocket on any layer, even with the new layers (ADR-024):
- On Bottom, a V11 decoupling cap sits under the pocket in front of the pad.
- The V15 and V11 vias sit beside it.
- The Inner2 escapes of pins 61 and 63 run on both sides.
Pad 62 joined `BLOCKED_PADS`, together with free pads 11, 70 and 72 (no legal via within 2.6 mm). With `MOVABLE = {'SW_WIPER_INT'}` and `--keep`, only that signal moved: **pad 62 (PTC0) → 71 (PTC14)**, plain GPIO input. Ring travel went from 1148 to 1153 mm. Moving the MCU core-supply decoupling instead was rejected.
- MCU sheet: the stub moved from pin 62 to pin 71, and pin 62 is NC-flagged. The netlist has SW_WIPER_INT = U1.71, R250.2, C196.1. ERC: 0 errors.
- PCB: imported with "Also update track's net" unticked; pad 62's orphan stub deleted.

**Applied:**
- EasyEDA MCU sheet:
  - 73 stub nets renamed.
  - 24 stubs removed and their pins NC-flagged.
  - 24 NC pins given stubs.
  - Verified against `sch_Netlist`: all 112 U1 signal pins match. The only net on two U1 pins is CAN0_RX (pads 50 and 99, by design).
  - ERC: 0 errors (warnings unchanged: 759 off-grid, 14 repeated labels).
- PCB: the MCU signal routing is ripped up and redone on the new pins (ADR-021 "Signal routing").

**Consequences:**
- Firmware: generate `PDCMConfig_S32K358.h` from the new `pin_allocation_revb.json`. HB_IN1/HB_IN2 are now on different eMIOS instances (1 and 0); each gets its own counter bus at the same PWM frequency.
- KiCad Rev A files are not updated (EasyEDA is the Rev B build).
- Re-run the allocator only together with a PCB re-route: any change to `pcb_placement_revb.json` can move many pins.

---

## ADR-024: PCB — 12-Layer Stack-up; Rev B Routing Completed

**Date**: 2026-12-03
**Status**: Accepted (owner). Rev B was superseded by ADR-025 before fabrication.

**Context:** At 8 layers (ADR-022), the last six MCU nets would not route (99/105): SW_WIPER_INT, CAM_REAR_IN, AMP1_IN, AMP2_IN, DEN_L, DEN_M.

**Decision:** 12 layers, approved by the owner after the JLC quotes below.

| Layer | Use |
|---|---|
| Top / Bottom | components, signals |
| In1, In4, In6, In8, In10 | GND |
| In2, In5, In7, In9 | signals |
| In3 | VBAT |

**JLC quotes** (5 pcs, 132 × 112 mm, 1.6 mm):

| Layers | Price |
|---|---|
| 8 | $42.60 |
| 10 | $273.70 |
| 12, 0.5 oz inner | $435.65 |
| 12, 1 oz inner (10–11 days) | $452.80 |
| 14 | $541.15 |

**Order notes:**
- 1 oz inner copper.
- JLC's standard 12-layer 1.6 mm stack-up, with their stack-up review.
- POFV via-in-pad is free at 6–32 layers but not relied on: the cluster resistors sit under the PROFET pins.
- The EasyEDA physical stack-up was left at its default.

**Routing completed:**
- **U1 tips:** AMP2_IN, CAM_REAR_IN and AMP1_IN were routed by vias at the tips onto Inner7/Inner9.
- **PROFET DEN branches:** DEN_L at U25 (with PL4_DEN) and DEN_M at U17–U19 use a fixed via template (IN0 via, DEN via, MCU DEN-bus via). Conflicting pass-through segments were ripped up and re-routed.
- **U16:** DEN_M runs on Bottom, under the protected TC_MOTOR_A track, to a via at (27.20, 54.50).
- **SW_WIPER_INT:** no via fits near pad 62 on any layer. It moved to pad 71 / PTC14 with `--keep` (ADR-023) and was routed 40.99 mm on Inner7/Inner9.

**Result:** 105/105 MCU nets connected, no ratlines, full DRC empty, 1618 vias. Saved as EasyEDA PCB1.

**Consequences:** Superseded by ADR-025. Rev B is not fabricated. The PROFET cell layout, the DEN via template and the corridor pours carry into the zone controller.

---

## ADR-025: The PDCM Becomes a Zone Controller (One Design, Three Zones)

**Date**: 2026-12-04
**Status**: Accepted (owner)

**Context:** The vehicle-wide architecture in silverado-platform `ARCHITECTURE.md` (2026-12-04) set out:
- a central gateway as the seed module
- six CAN segments
- "overkill everything"
- a stock GM ECM + 6L90 first

A single central PDCM is a single point of failure: one fault drops the front and rear lighting and the fuel pump together. The owner also chose to upgrade the PDCM's MCU, which forces a new layout anyway.

**Decision:** Replace the single 41-output PDCM with **one zone-controller design built three times**:

| Zone | Role | Initial loads (from Rev B) |
|---|---|---|
| Cab | master: gatekeeper (ADR-013), Key Node interface, driver switches | seat heaters + HTR_MASTER, interior, courtesy, puddle, AMP1/AMP2, HU_EN, GCM, CAM_SIDE, GPS_CELL, DASHCAM, CRANK_EN, transfer-case motor |
| Front | slave | LOBEAM/HIBEAM L/R, front turns, DRL, HORN, WIPER, AC_CLUTCH, FRONT_AXLE, CAM_FRONT, RADAR, front park sensors |
| Rear | slave | FUELPUMP, BRAKE L/R, rear turns, REVERSE, BED_LT, CAM_REAR, rear park sensors; trailer later |
| Roof | later | light bars, roof lighting, roof cameras |

**Per board:**
- About 24 PROFET+2 outputs, one H-bridge, about 16 inputs.
- Two CAN ports (Body + Chassis/Safety) plus Ethernet.
- MCU: AURIX TC4x, pending a part check (platform E8).
- Limp-home hardware and a run latch.
- Stock-ECM inputs where needed.
- Connectors keyed per zone.

**Roles and IDs:**
- Same firmware image on every board; the role comes from configuration (ADR-017).
- The cab master keeps module ID 0x10 and CAN 0x350–0x36F; slaves get instance blocks (ADR-017).

**Still valid:**
- ADR-005 (fuel-pump logic under review, platform B2)
- ADR-006, ADR-013, ADR-014, ADR-015
- ADR-016 (PROFET+2 output stage)
- ADR-017
- ADR-018 (keyways are now per zone)
- ADR-019 (Power Bank Module)
- ADR-020

**Superseded for the new design:**
- ADR-002 (S32K358)
- ADR-003 (channel allocation)
- ADR-021 to ADR-024 (Rev B layout, stack-up and pin allocation)

**Consequences:**
- EasyEDA "PDCM Rev B" is archived, not fabricated.
- The zone controller needs a new schematic and PCB. The PROFET cell, power entry, protection and H-bridge sheets are reused.
- Firmware: the HAL needs an AURIX port. The modules above the HAL carry over.
- About 72 outputs across three zones, against 41 today.

---

## ADR-026: Zone Controller — Universal Inputs

**Date**: 2026-12-04
**Status**: Accepted (owner: "universal inputs on every zone, overkill everything")

**Decision:** every input on every zone controller is universal. Software configures each pin as one of:
- switch to ground (active-low, as decided for Rev B) or switch to +12 V
- 0–5 V sensor
- resistive sender (fuel level, temperature)
- frequency / pulse (speed and Hall sensors)

**Sensor supplies and grounds:**
- Each zone has 2–3 separate protected 5 V sensor supplies (TPS7B4253-class tracking LDO, as on Rev B). A shorted sensor only takes out its own group.
- Dedicated sensor-ground return pins go to the board's analog ground, never to chassis. Chassis ground shifts by hundreds of mV when big loads switch.
- Switches return through chassis at the switch, so there is no ground wire back to the zone.
- Ratiometric measurement: the ADC also measures each 5 V supply, so supply drift cancels out of the sensor readings.

**Per input:**
- Configurable wetting current (a 5–15 mA pulse) keeps old switch contacts from oxidizing.
- An ADC channel and a timer capture on every input, so open and shorted wires are detected, not just on/off.
- Protection against short to battery, reverse polarity, load dump and ESD (ADR-005, ADR-014).
- Brake inputs stay wired straight to the MCU (Engineering Rules).
- Discrete circuitry wired straight to the MCU. No SPI switch-detection chips in the input path.

**Consequences:**
- Each input needs more parts than Rev B's switch-to-ground inputs, so board area and BOM grow. The owner accepts this ("overkill").
- Each zone's MCU needs about 45+ ADC channels (≈16 inputs + ≈24 output current-sense lines + supply monitors) plus a timer capture per input. This is checked in the AURIX part check (platform E8).

---

## ADR-027: Zone Controller MCU — Infineon AURIX TC397XX

**Date**: 2026-12-04
**Status**: Accepted (owner)

**Decision:** The zone controllers and the platform gateway (silverado-platform ARCHITECTURE.md E2) use the Infineon AURIX **TC397XX256F300SBDKXUMA2** (SAK-TC397XX-256F300S BD). It is also the candidate MCU for the custom ECM later.

| Item | Value |
|---|---|
| Cores | 6 TriCore (4 lockstep), 300 MHz |
| Memory | 16 MB flash, ~2.5 MB RAM |
| CAN / Ethernet | 12 CAN FD / 1 Gigabit |
| Analog / timers | 76 analog pins, fast-compare and delta-sigma converters, 64 timer captures |
| Package | PG-LFBGA-292, 17 × 17 mm, 0.8 mm pitch |
| Rating | AEC-Q100, −40…+125 °C ambient (SAK), 150 °C junction |
| Power | ~2.5 W realistic, 3.2 W max |
| Supply | single 5 V possible (internal regulators); companion safety PMIC TLF35584 |
| Stock (2026-12-04) | DigiKey.ca: 2,320 in stock, CAD $139.96 each (1) / $116.55 each (10). LCSC C538883 has no stock, so parts are consigned to JLC. |

**Why (part check 2026-12-04):**
- **TC4x rejected for now**, for four reasons:
  - TC4D7/TC4D9 dissipate 4.7–6.7 W against a 145 °C junction limit, and Infineon rates its reference design at 85 °C ambient.
  - Only the TC4D9 is in stock; the TC4D7 is backordered to Feb 2027.
  - The Ethernet MACs, PCIe, PPU and security module are documented only under NDA.
  - The TC4D7 meets the zone's ADC needs with zero channels spare.
- **TC397XX chosen** because it is in stock, its manuals are public, and it covers every resource the zone and gateway need with headroom.
  - Toolchain: the free AURIX Configuration Studio (GNU).
  - Debugger: DAP miniWiggler, about CAD $126.
  - XX over XP: same cores, memory and package, but more SENT/MSC channels.
- **Passed over:**
  - TC399: 516 balls and a harder board, with no gain we need.
  - TC397XP-256F400S: 400 MHz by its name; stock not checked.

**Mounting:**
- All zone controllers go in the cab, for a clean engine bay (owner, 2026-12-04).
- Proposed positions: front zone on the cab side of the firewall, rear zone at the cab back wall, cab zone under the dash.
- Thermal design point: cab ambient. Parts stay AEC-Q Grade 1 (ADR-014).

**Risks / open:**
- The security module (HSM) docs are probably NDA-only. Message signing (ADR-015) runs in software until that is resolved.
- 0.8 mm BGA:
  - The 6–8 layer estimate is unverified; Infineon's PCB guide AP32334 is on request.
  - JLC assembly needs X-ray inspection.
- The HAL needs a new port, using Infineon's low-level drivers.

**Supersedes:** ADR-002 (S32K358) for the zone controller.

**Next:**
1. Owner buys an eval kit (TC397 5V TFT kit, ~CAD $482) and a DAP miniWiggler.
2. Bring up the toolchain on the kit and measure power before any board design.

**Update (2026-12-04, owner):** No eval kit. The gateway board (silverado-platform `specs/gateway.md`) is the first hardware. A DAP miniWiggler is still needed to program it.

---

## ADR-028: Gateway Connectors, Dual Battery Feed and CAN Bank Switch

**Date**: 2026-12-06
**Status**: Accepted (owner: "Overkill and over engineer everything"). Drawn in EasyEDA "Silverado Gateway Rev A" and netlist-verified the same day.

The owner settled the three open gateway questions in one message:
1. Is the TPS25200-Q1 bank switch okay to keep?
2. Which Ethernet connector is better? Overkill.
3. Power connector: over-engineer it.

### 1. CAN bank switch: keep the TPS25200-Q1, and report its faults

- One TPS25200-Q1 5 V eFuse per bank of four transceivers. It is rated −40…+125 °C and limits current to 420–554 mA (R_ILIM 200 kΩ).
- It clamps its output if the input goes overvoltage, and EN has a 10 kΩ pull-down, so the bank stays off until firmware turns it on.
- **Why it beats the alternatives:**
  - The BTS7040-2EPA would run at 5 V, below its 6 V specification range.
  - With no switch at all, one shorted transceiver would pull down 5V_CAN for all eight ports.
- **Added for overkill:**
  - FAULT (open drain, 10 kΩ pull-up to V_UC) goes to the MCU on P02.0 / P02.1.
  - Each bank rail, divided by 2 (10 k / 10 k + 10 nF), goes to AN6 / AN7.
  - Firmware can therefore tell a tripped eFuse from a dead rail or a stuck enable.

### 2. Ethernet connector: Rosenberger H-MTD, sealed 125 °C version

- **Part:** E6S147-40MT5-A, a straight PCB plug with a flange.
  - Sealed to IPX7 / IPX9K (LV 214), rated −40…+125 °C, coding A (black).
  - 100 Ω, with ≥ 30 dB return loss up to 3 GHz.
- **Why H-MTD over TE MATEnet:**
  - It is a shielded pair with a 360° outer contact.
  - The family runs to multi-gigabit (Rosenberger quotes up to 56 Gbit/s), so the port has room beyond 1000BASE-T1.
  - The MATEnet headers found (2339800-2, 2305987-9) and the standard H-MTD headers (e.g. E6S20A-40MT5-Y) are rated only −40…+105 °C, below ADR-014.
- **Fallback:** E6S14A-40MT5-A, the round sealed version (105 °C). It uses the same PCB pin pattern (Rosenberger pinning instruction RN_143-01).
- **Footprint (personal library, `ROS_E6S147-40MT5_PCB`):**
  - Signal pins at x = ±1.00 mm: drill 0.60 mm, pad 1.00 mm.
  - Outer contact pins at (±2.70, ±1.44) mm: drill 0.90 mm, pad 1.40 mm.
  - Panel flange and fixing follow MB_879, to be added with the enclosure (C7) before PCB layout.
- **Shield:** the outer contact goes straight to GND.
- **Caveats:**
  - Both Rosenberger datasheets are marked Preliminary.
  - The sealed plug is rated for only 5 mating cycles, so the bench setup keeps a connector-saver lead permanently on J501.
  - Stock was not shown on Rosenberger's site; order through their distributors.

### 3. Power / wake connector: TE AS214-97PA, two battery feeds (connector replaced by AS210-98PA, 6 × #20: ADR-035)

- **Connector:** shell 14, insert 14-97 (MIL-STD-1560C), 4 × #16 + 8 × #20 contacts.
  - Pin contacts, because the harness side carries power and so gets the sockets.
  - Keyway A (yellow), which is unique to the gateway (ARCHITECTURE.md §7.1).
  - Harness plug: AS614-97SA.
- **Contacts:**

| Contact | Size | Net | Use |
|---|---|---|---|
| C | #16 | VBAT_IN | Battery feed A (own fuse in the harness) |
| M | #16 | GND | Return A |
| G | #16 | VBAT2_IN | Battery feed B (separate fuse and wire) |
| L | #16 | GND | Return B |
| A | #20 | WAKE_IN | Hardwired wake: ignition, or a zone controller output |
| B, D, E, F, H, J, K | #20 | spare | Filler plugs |

- **Why these contacts:**
  - #16 contacts (20 A) give 10× margin on the gateway's ~2 A worst case and take 16–18 AWG wire, which keeps the cold-crank drop small.
  - Each feed and each return can carry the full load alone. They are independent redundant paths, not contacts shared for current, so ADR-018's "no paralleled contacts" rule still holds.
- **Dual-feed front end (Power page):** each feed has its own fuse, TVS and 100 nF (feed A: F1/D1/C1; feed B: F2/D8/C35). Each then has its own ideal diode:
  - **LM74700-Q1 + IPD50N10S3L-16:** feed A uses U6/Q4, feed B uses U7/Q5. Both outputs join at VIN_RP.
  - **D2 removed:** the ideal diodes replace the NRVBS260T3G Schottky and still block a reverse-connected battery.
  - **Lower drop:** about 0.03 V instead of about 0.45 V, which gives more cold-crank margin.
  - **Low standby drain:** EN comes from V_PREREG. The controllers run only while the TLF35584 pre-regulator is up. In standby the FET body diodes carry the few-hundred-µA standby current, so the controllers add no quiescent drain.
  - **Feed monitors:** one per feed, after its fuse. VBAT_ADC (AN0, now on VBAT_F) and VBAT2_ADC (AN4) use 100 k / 10 k + 10 nF.
  - **Why 100 k / 10 k:** the dividers have to be stiff enough that leakage back through the off FET of a dead feed cannot look like a live feed. A Schottky OR would leak milliamps at 125 °C, so a dead feed could not be detected.
- **WAKE_IN (Connectors page):** 100 nF/100 V at the pin → 10 kΩ pulse-proof 1206 (CRCW120610K0FKEAHP) → PTVS26VS1UR clamp (26 V standoff, above a 24 V jump start).
  - It then joins the CAN INH lines through BAV70-Q (both anodes) into WAKE_OR, which drives TLF35584 WAK.
  - A 100 k / 10 k divider reports it on AN5 and holds an unconnected input low.
  - It lets the gateway be woken by a wire before any other module exists.

### Consequences

- **Schematic:** all six pages drawn. 422 parts; every spec pin matches the netlist; no single-pin nets; ERC shows only the two known grid warnings from the CMC symbol.
- **Firmware:**
  - Read FAULT and the bank-rail ADCs, and set a fault code when a bank trips.
  - Compare VBAT_ADC with VBAT2_ADC and report a lost feed. If the harness has only one feed fitted, configure the gateway for single-feed operation.
  - Read WAKE_IN_MON as the ignition/wake state.
- **Harness:**
  - Two fused feeds, from different fuses or sources.
  - Two ground returns, to different chassis points.
  - One wake wire.
- **Open:**
  - IPD50N10S3L-16 SOA check, now for three FETs.
  - Rosenberger availability and the final pin layout (RN_143-01).
  - C6: whether keyway A changes the AS footprint.

---

## ADR-029: Gateway Transmits a Whitelisted Set of Body-Module Messages on the GM Bus

**Date**: 2026-12-06
**Status**: Accepted (owner: "Yes the gateway can transmit a whitelist, this is something that can grow over time if needed.")
**Amended 2026-12-08 (ADR-052, owner):** PBM-PT also listens to GM's bus through a hardware receive-only tap, for the ECM's coolant temperature. The gateway stays the only module that can transmit on it.
**Amended 2026-12-12 (owner: "I would want it to work like the one has it. Seems the safest."):** rule 4 changes for the brake status frame. On a *source* fault (the brake pedal sensor or its channel fails a plausibility check), the gateway keeps sending the frame with its validity bits set to invalid, as GM's 2016 BCM does; the ECM then drops cruise at once instead of after the 500 ms timeout. Only on a *gateway or zone-link* fault does it stop sending. No frame ever holds a stale "released". Context also changed: the engine harness is the 2016 K2XX HD design (E78, GM 12692200), the brake source is the 2016 brake pedal position sensor B22 (owner, 2026-12-12), and the frame layout is the 2014+ 6-byte 0x0F1 decoded in silverado-platform `harness/research/reports/K2XX GMLAN brake status frame.md`.
**Amended 2026-12-13 (owner: "Yes amend it"):** rule 6 changes, because no vehicle is available to capture. A frame may go on the whitelist without a capture of our own when both hold: (a) its layout, counters, protection and check words are decoded from public captures of the same GM generation, with every formula matching every captured frame; and (b) it passes a bench test against our actual ECM, graded by the ECM itself (its data list, its cruise inhibit reasons, and with the engine running its DTCs). A capture from the same model remains the better source and is plan B when a bench test fails. The brake status frame qualifies now (60,728 frames from seven 2016–2020 GM vehicles, four of them K2XX); every later whitelist entry meets the same two tests before it is sent.
**Amended 2026-12-24 (ADR-060, owner: "This looks good. I think your recommendation are solid."):** the transfer case module may send one frame on GM's bus, the transfer case range (0x2D1, or 0x1CF if a module ignores it), and nothing else. The gateway then doesn't send that frame. Admission is unchanged: BT-9 4WD steps 1 to 3 on the chosen ECM calibration, then two clean drive cycles. The module's transmit link isn't fitted before that. For every other frame the gateway stays the only sender.
**Candidates added 2026-12-13.** Each goes on the whitelist only after its own bench pass:
- **0x1F1 byte 1 A/C request** (ADR-057) and **0x4E9 compressor type** (0x20 for the HT6; also tried 0x00), from the research report "K2XX GMLAN air conditioning request".
- **Transfer case range: 0x2D1** (GMT900 layout, 5 bytes, 100 ms), from the research report "K2XX GMLAN transfer case status" and the 2016 engine harness manual EH-F22. Test (a) rests on one public decode, so the bench carries it: it is admitted only after the manual's BT-9 4WD steps 1-3 pass on the chosen ECM calibration and two drive cycles in the truck are clean. **0x1CF** (K2XX layout, GMW8762) is tried only if a receiver ignores 0x2D1, and is admitted only after a capture of our own. Both also wait for the owner's choice of how 4LO reaches the ECM and TCM: proposed B, the frame; fallbacks A, wired ECM X1:4 (pre-wired anyway), and C, masked codes.

The 2016 power-mode value in 0x1F1 byte 0 (0xA2 or 0x0E) is settled on the bench.

**Context.** The swap puts a 2011 Silverado 2500HD powertrain (E78 ECM, 6L90, NQF transfer case) in the 1998 K1500, without the 2011 BCM, HVAC module or cluster. The saved GM service information shows the L96 E78 gets these only as GM high-speed bus messages from the BCM:
- cruise switch status
- a second brake status (cruise stays inhibited until it has seen one)
- A/C request
- crank request
- power mode
- charging-voltage target

It has no wired input for cruise switches or the A/C request. A listen-only gateway therefore cannot give the truck cruise control, ECM-managed A/C, or ECM-controlled cranking.

Sources (silverado-platform `specs/powertrain-swap/`):
- `donor/body-network-power.md` §0, §2.6
- `donor/engine-ecm.md` §5.3
- `bridge.md` D1

**Decision.** The gateway may transmit on the GM powertrain segment, limited to a versioned whitelist. The list can grow, one reviewed entry at a time.

Initial whitelist (contents captured, not designed — GM SI does not define the frames):
- power mode
- crank request
- brake status
- cruise switch status
- A/C request
- charging-voltage target
- optional: tow/haul, tap up/down

Rules:
1. **Whitelist only.** Each entry is a config record: arbitration ID, payload layout, rate, source signals, vehicle states in which it may be sent, timeout behaviour, and the date and reason it was added. Anything not on the list is never sent. Learning-mode OBD-II requests (§5.2 of ARCHITECTURE) stay a separate, owner-enabled mode.
2. **Validated sources.** Every value comes from a zone input or platform state that has already been validated (debounced, plausibility-checked, owner zone named).
3. **Gated.** Frames are sent only while the vehicle state allows it (no crank request without authentication, P/N and the hardwired CRANK_EN path).
4. **Fail toward GM's defaults.** On any gateway or source fault the gateway stops sending. The ECM then times out: cruise unavailable, A/C off, the engine keeps running. No frame ever holds a stale value.
5. **Hardware stays as built.** The GM channel's transceiver (TCAN1463-Q1) already supports normal mode. Listen-only (silent) remains the default until the whitelist is active.
6. **Capture before transmit** (amended 2026-12-13, see above: decoded public captures of the same GM generation plus a passed bench test against our ECM also qualify). Each frame's ID, payload, rate, counters and checksums come from captures:
   - a running 2007–2013 GM truck, recorded with the gateway in learning mode;
   - and/or a used 2011 BCM benched with the E78.
   Public GMLAN decodes are a starting point only.

**Consequences.**
- ARCHITECTURE.md §4 (segment table) and `specs/gateway.md` §1 are updated. The gateway listens on the GM segment and transmits only the whitelist.
- Cruise and A/C now depend on the gateway. The swap plan's test list includes proving that the E78 drops cruise on its wired brake input alone, with the bus brake status stale.
- This is also groundwork for the future custom ECM (ARCHITECTURE E3), which must send what the stock modules sent.

---

## ADR-030: Accelerator Pedal — Our Own Contactless Sensor in the OBS 6.5 Diesel Pedal

**Date**: 2026-12-06
**Status**: Accepted (owner: "I would just want to build our own diesel pedal from the hop.")

**Context.**
- The owner wants the stock OBS look, which the 1998 6.5L diesel pedal assembly gives (it bolts into the stock location).
- Its three-potentiometer module cannot drive the E78:
  - The E78 needs two sensors that both rise with travel: APP1 valid 0.46–4.75 V, APP2 valid 0.32–2.6 V, APP2 about half of APP1.
  - Its out-of-range codes set after 0.2 s; the sensors-disagree code P2138 sets after 1 s.
  - The diesel pedal's sensors 2 and 3 fall with travel and rest at 3.6–4.5 V, so the E78 would fault at rest.
- Source: silverado-platform `specs/powertrain-swap/pedal.md`.
- The interim Holley 145-113 bracket + GM C6 pedal 19417903 option is dropped.

**Decision.** Build our own accelerator pedal position sensor and fit it to the OBS 6.5 diesel pedal from the start:
- **Sensing:** a contactless, dual-die (two independent channels), programmable automotive angle sensor (Hall/TMR class, AEC-Q100, functional-safety rated). A magnet sits on the pedal pivot.
- **Supplies:** each channel is powered from its own E78 5 V reference (ref 3 and ref 4) and its own low reference, so the outputs stay ratiometric to the ECM.
- **Outputs:** programmed to match a measured GM pedal. Both rise with travel, APP2 ≈ APP1 / 2, and the rest and full-travel voltages sit well inside the E78's valid windows.
- **Wiring:** the sensor wires straight to ECM X1 (pins 2, 10, 16, 24, 30, 38). No platform module and no software in the path.
- **Reference:** buy one genuine GM pedal of this ECM's family as the bench reference. Measure its APP1/APP2 curves, then program and validate our sensor against it, and against the E78 on the bench (no DTCs, correct pedal %).

**Consequences.** This is a new platform part: the pedal sensor board, magnet carrier and bracket. Its design goes in silverado-platform `specs/powertrain-swap/pedal.md` and becomes its own spec when started.

---

## ADR-031: Power Bank Module Built Twice — PBM-PT (Powertrain) and PBM-AUX; Electric Fans Replace the Clutch Fan

**Date**: 2026-12-06
**Status**: Accepted (owner: "Go with all your recommendations.")
**Amends**: ADR-019.

**Context.** The powertrain swap (silverado-platform `specs/powertrain-swap/`) has to replace the 2011 fuse block and relays that powered the E78 ECM, the 6L90 TCM and the engine loads. The owner asked for a solid-state module that powers everything the ECM needs, and for electric fans instead of the L96's clutch fan. Design: `specs/powertrain-swap/powertrain-power.md`.

**Decision.**
1. **One PBM hardware design, built twice by role** (the same approach as ADR-025):
   - **PBM-PT**, in the engine bay next to the battery and ECM.
   - **PBM-AUX**, for blower, light bar, accessory feed and spares.
   An accessory fault, reset or update can never stop the engine.
2. **PBM-PT channels:**
   - **ECM BATT and TCM BATT:** always on by hardware default, latching off only on a hard short.
   - **ECM IGN, TRANS IGN, MISC IGN:** on a **hardwired RUN_EN** from the cab master, not CAN, so a bus fault cannot kill a running engine.
   - **The six-channel powertrain-relay group** (INJ-A, INJ-B, O2-A, O2-B, ENG, ECM/THROT): following ECM X1:40, low drop, within 3 V of ECM IGN (P1682).
   - **Fuel pump:** follows ECM X1:28, plus a platform prime pulse.
   - **A/C clutch:** follows ECM X1:53.
   - **Starter:** a hardware AND of ECM X1:27, the cab's hardwired CRANK_EN and P/N (circuit 1786).
   - **FAN1, FAN2.**
   - **GM-segment DLC power.**
   - **Balance pump**, only with a second tank (ECM X1:14).
   - **Spares**, at least 2.
3. **Passive executor in hardware:**
   - **Coil emulators:** each ECM relay-command line ends in a real load equal to a measured GM relay coil, so the ECM's output diagnostics see what they expect. An isolated sense stage then drives the channel enable directly, with no firmware in the path.
   - **MCU role:** it only supervises (current sense, digital fuse, open load, temperature, logging, CAN). It may switch an engine channel off only for protection. It never switches on a channel the ECM did not request, except the fans and the fuel-pump prime.
4. **PT_WAKE** (GM circuit 5985) stays a cab-zone output, next to VehicleState.
5. **Electric fans replace the clutch fan:**
   - Hardware: dual brushless PWM fans in a shroud (ADR-019 FAN1/FAN2 channels and PWM commands).
   - Control on PBM-PT: two independent coolant temperatures, the ECM's (gateway GW-RX) and a dedicated sensor read by PBM-PT. A/C pressure, vehicle speed and transmission temperature also feed the fan demand.
   - Failsafes: 100 % on bus loss or sensor disagreement, a hardware thermal override with no firmware involved, and battery-limited after-run.

**Consequences.**
- The powertrain channels move off the front zone. The front zone keeps lighting, horn, wiper and similar loads.
- Open, all from bench measurements:
  - every load current;
  - the GM relay coil resistance;
  - whether the ECM checks its relay outputs for open load;
  - the fan model and the second coolant sensor's location.

---

## ADR-032: Zone Controller — 32 Universal Inputs per Board; Door-Mounted Controls on the Door Modules

**Date**: 2026-12-06
**Status**: Accepted (owner: "Go with all your recommendations.")
**Amends**: ADR-026 (input count; the input design itself is unchanged).

**Context.** The OBS switch inventory (silverado-platform `specs/powertrain-swap/obs/obs-controls.md`, `harness/obs_switch_inventory.csv`) counts the inputs each zone needs:
- **Cab:** 25 inputs for the stock controls alone, and 30–56 with the transfer case controller, the E78 interface, options and automatic-climate sensors.
- **Front:** 12–17, with no margin.
- **Rear:** 4–7.

Against ~16 per board (ADR-026), the cab zone is short.

**Decision.**
1. **32 universal inputs on every zone board** (same PCB for all zones). Each keeps the full ADR-026 design: software-selected type, configurable wetting current, ADC plus timer, open/short detection, protected 5 V sensor supplies, dedicated sensor returns.
2. **Door-mounted controls go on the door modules (DDM/PDM)** already listed as PDCM dependencies: lock switches, window and mirror switches, lock motors (which need reversing drive), and the door jamb switches where practical. This frees cab-zone inputs, and keeps the cab zone's H-bridge for the transfer case motor.
3. **Wetting:** most OBS switches originally carried lamp or motor current. Read at signal level, they get the inventory's wetting current (about 15 mA) to keep their contacts clean.
4. **Turn and hazard:** the OBS turn switch has separate front and rear contacts. Each zone reads the lever directly, so turn signals keep working on bus failure (stronger than the ARCHITECTURE B6 fallback).

**Consequences.**
- The zone-controller spec (inputs, connector pin count, MCU pin allocation) is sized for 32 inputs.
- The DDM/PDM door modules move up the build order before the door features (auto-lock, passive entry).

---

## ADR-033: Gauge Cluster Built From Scratch on Automotive-Temperature-Grade Parts

**Date**: 2026-12-06
**Status**: Accepted (owner: "Ya we need to build the cluster from scratch, overkill over engineered with temputure grade parts.")

**Context.**
- The swap removes the 1998 engine computer, which drove the OBS cluster's tach, speedo, temperature and fuel gauges. So a new cluster is on the drivetrain-critical build list (ARCHITECTURE A7, item 6).
- The existing IPC-Silverado design (Jetson Orin Nano renderer + Teensy 4.1 front-end, 17.3" consumer panel) breaks the no-Teensy, vehicle-grade rule.

**Decision.** The Gauge Cluster Module (GCM) is designed from scratch, overkill, with automotive-temperature-grade parts throughout.
- **Grade:** AEC-Q100/Q200 parts and an automotive-grade display. Rated for the cab with dash sun-load margin: operating at least −40…+85 °C, storage higher. It meets the platform's power rules (cold crank, load dump, reverse battery; ADR-014).
- **Instant-on:** warning lights and speed show within about a second of wake, with no dependence on a slow-booting OS.
- **Data:** comes from the gateway (GM-bus speed, rpm, temperatures, oil pressure, gear, MIL) and the zones (fuel sender, 4WD state, lamps) over CAN FD. No direct sensor wiring.
- **Kept from IPC-Silverado:** the scanned faceplate artwork, needle sprites, geometry (coords.json, scale lock) and telltale map. Everything else is new.
- **Architecture direction** (for the cluster spec to settle):
  - First choice: an automotive cluster-class MCU with its own 2D graphics engine (Infineon TRAVEO T2G Cluster or Renesas RH850/D1x class) renders the faceplate and needles directly. It is deterministic and instant-on.
  - An automotive application SoC is added only if that MCU cannot render the scanned faceplate at full quality. The MCU then stays the safety and fallback path.
  - External memory (DDR/HyperRAM) is a failure point; it is called out and justified where used.
- **Display:** an automotive TFT sized to the OBS bezel opening (about 349 × 137 mm, 2.56:1). Wide temperature, sunlight-readable, optically bonded, auto-dimming. Candidates (automotive bar panels) are to be researched.

**Consequences.** The IPC-Silverado Jetson/Teensy plan is superseded; its artwork assets are reused. MODULES.md and ARCHITECTURE E6 are updated. A cluster spec (`specs/cluster.md` in silverado-platform) comes next, in parallel with the gateway.

## ADR-034: Gateway PCB Goes to 8 Layers and Is Routed by Our Own Router

**Date**: 2026-12-06
**Status**: Accepted (owner: "Go to 8 layers", then "you figured out how to route the other pcb, you can figure this one out even if it means you doing it manually in the browser")

**Context.**
- At 6 layers the gateway board (423 parts, 1,519 pads, 288 nets to route) had three signal layers.
- EasyEDA's standard autorouter reached 2 % in 20 min.
- Its ultra-fast engine left 23–34 nets open: the big rails V_UC / VIN_F / 5V_CAN / +3V3, CAN-A channel 1 and some PHY nets. Its last run also wrote 347 clearance violations, which were discarded.
- Freerouting would have meant downloading and installing a tool; the owner preferred it done in the browser.

**Decision.**
- **8-layer stack-up:** L1 Top signals · In1 GND · In2 signals · In3 power pours (VDD, CANA_5V, CANB_5V) · In4 GND · In5 signals · In6 GND · Bottom signals.
  - Four signal layers, each next to a GND or power plane. In2 sits between GND and the power layer; In5 sits between two GNDs.
  - Rules are unchanged (JLC multilayer capability). Power width classes have a 0.2 mm minimum.
- **Routing by our own router** (`tools/easyeda_router/`, this repo):
  - A grid maze router with negotiated congestion (PathFinder) on a 0.08 mm grid. It runs in a Web Worker inside the EasyEDA page, and the page half writes the result through the `eda.*` API.
  - Clearances come from exact per-layer distance fields of the fixed copper, with labels for "nearest" and "nearest other net". A step between two legal grid points is kept legal by a small margin (L²/8R).
  - Power nets route wide and neck down only where they must (width levels, never below the class minimum).
  - Result: all 288 nets / 660 connections, converged after 58 passes (7.4 min). 5,326 segments, 573 vias, 9.5 m of track. EasyEDA DRC: 0 errors, 0 ratlines.
- **1000BASE-T1 MDI pair** (ETH_MDI_P/N, DC-block caps → H-MTD J501):
  - Hand-drawn as a coupled pair on Top over In1 GND, 0.127 mm track and 0.127 mm gap, symmetric split at both ends.
  - Lengths matched to 0.42 mm (about 3 ps). Each CM-termination resistor hangs on a 0.66 mm stub.
  - NO_POURS keep-outs hold the Top GND pour about 0.5 mm off the pair.
- **GND:** solid pours on Top and Bottom. 540 more stitching vias: an edge fence every 2 mm, 1 mm in from the edge, and an interior grid every 6.4 mm, all placed only where the router's model says they are legal.
- **Board fixes found while routing:**
  - C25 (core-supply output cap) moved from x 40 to next to L4/U3/R19. It had been placed 20 mm from its inductor, outside the VDD pour.
  - CANB_5V pour on In3 extended down to y 37.4 mm for x ≥ 136 mm, so the U420/R424 stitch vias reach it.
  - Five BGA dog-bones of power-class nets (QST, VAREF1/2, VBAT_ADC, VBAT2_ADC) widened from 0.127 to 0.2 mm, their class minimum.

**Consequences.**
- Fab moves to a JLC 8-layer impedance stack-up. Confirm the MDI width/gap in JLC's calculator for the chosen stack-up (≈100 Ω expected with ~0.1 mm prepreg) and adjust the pair before ordering.
- RGMII, routed as-is:
  - total length, MCU → series R → PHY: TX 30.8–35.4 mm, RX 32.6–40.5 mm;
  - worst skew about 50 ps, well inside the RGMII budget because the PHY adds the clock delays;
  - tune with serpentines only if bring-up shows a margin problem.
- The router is reusable for the zone controllers.
- Still to do: silkscreen pass, fab outputs (Gerber, BOM, pick-and-place), the case.

## ADR-035: Connectors Sized to Their Circuits: 3-Way CAN Ports, 6-Way Gateway Power

**Date**: 2026-12-06
**Status**: Accepted (owner: "I'm certain there are two terminal connectors for the CAN network connections. Most of the connectors you've used look like way too many conductor paths", then chose the two options below)
**Supersedes**: the CAN IN/OUT part in ADR-018 (AS208-35) and the J500 part in ADR-028 §3 (AS214-97PA)

**Context.**
- The universal CAN port was an AS208-35 (shell 8, 6 × #22D) carrying only CAN_H, CAN_L and a ground reference: 3 of 6 contacts unused. It was carried over from Rev B without being sized to what CAN needs.
- The gateway power/wake connector J500 was an AS214-97 (shell 14, 12 contacts) carrying 5 circuits.

**What TE's AS family offers.**
- Shell 8 inserts: 08-35 (6 × #22D) and 08-98 (3 × #20).
- The only 2-contact AS insert is 10-02, in the larger shell 10.
- The mini AS lines (ASU, ASL, ASX) start at 3 contacts.
- True 2-way sealed parts (Deutsch DT/DTM) are the plastic family that ADR-018 replaced.

**Decision.**
- **Universal CAN port (every module): TE AS208-98PN.**
  - Shell 8, insert 8-98, 3 × #20 pin contacts, keyway N. Harness plug AS608-98SN.
  - A = CAN_H, B = CAN_L, C = CAN GND (signal reference).
  - Same shell and panel cut-out as the AS208-35. The #20 contacts (7.5 A, 20–24 AWG) are sturdier than #22D.
  - A cable shield, if fitted, still ends 360° in the backshell.
- **Gateway power/wake J500: TE AS210-98PA.**
  - Shell 10, insert 10-98, 6 × #20 pin contacts, keyway A (yellow). Harness plug AS610-98SA.
  - Contacts:
    - A = VBAT_IN (feed A), B = GND (return A);
    - E = VBAT2_IN (feed B), D = GND (return B);
    - F (centre) = WAKE_IN;
    - C = spare.
  - Each #20 contact carries the ~2 A worst-case gateway load alone with 3.75× margin (it was 10× with #16). The feeds and returns stay independent paths (ADR-018 "no paralleled contacts" rule kept).
- **Footprints** (personal library: `TE_AS208-98PN_PCB`, `TE_AS210-98PA_PCB`):
  - MIL-STD-1560C 8-98 / 10-98 pin-face coordinates.
  - TE dwg 603592: #20 tails 0.72 max → 1.0 mm drill / 2.0 mm pad.
  - Shell 8: ØG 11.10 / ØH 14.50. Shell 10: ØG 14.27 / ØH 17.40.
  - Symbols and devices `TE AS208-98PN` and `TE AS210-98PA`.

**Board (Gateway Rev A, same day).**
- The nine connectors were replaced in the schematic, netlist-verified, and pushed to PCB1 at their old positions.
- 21 nets were re-routed by our router (3 passes, 3.8 s): the 16 CAN lines, VBAT_IN, VBAT2_IN, WAKE_IN, plus 2 nets whose tracks crossed the new pads.
- One GND stitching via that sat on J500's centre contact was removed.
- EasyEDA DRC 0 errors, 0 ratlines.

**Consequences.**
- **Confirm before ordering:** the PCB box-mount part numbers AS208-98PN and AS210-98PA come from TE's AS ordering code. Drawing 603592 covers AS2 shells 8–24, and the 8-98 insert is listed for AS608-98PN / AS108-98PN. Confirm the box-mount parts and stock with TE or a distributor.
- **Tooling:** CAN and gateway power now use only #20 contacts: crimp M22520/2-01 with positioner M22520/2-10, insert/extract M81969/14-10.
- **CAN harness:** 3-wire (twisted pair + reference), or 2-wire with C plugged.
- **Still open:** C6 (whether keyway A rotates the insert on the footprint) applies to J500 as before.

## ADR-036: Cab Lighting: Automotive Smart RGB LEDs (ams OSRAM OSIRE E3731i, OSP) Driven by the Cab Zone

**Date**: 2026-12-06
**Status**: Accepted. Owner: "Yes, if they're the overkill option, that's the one", and "the list you had above seems pretty reasonable".

**Context.**
- The owner wants individually addressable LEDs throughout the cab: ambient light, plus backlighting and status for every button and control.
- Hobby addressable LEDs (WS2812/SK6812) were rejected:
  - they are rated to about 85 °C;
  - their single-wire timing is easily upset by vehicle noise;
  - they report no faults;
  - their colour varies from LED to LED.

**Decision.**
- **LED:** ams OSRAM **OSIRE E3731i**. Each package is an RGB LED with its own driver chip, AEC-Q102 qualified, and built for automotive interior ambient lighting.
  - Control is ams OSRAM's **Open System Protocol (OSP)**: published, royalty-free, up to 1,000 LEDs per chain, run directly by the TC397 firmware.
  - Inova ISELED was the alternative. It was not chosen: it is rated to 105 °C, and its protocol is proprietary and run by an alliance.
- **Cab zone controller:** about **6 LED bus ports**, one each for:
  - dash / instrument panel;
  - HVAC panel and centre stack;
  - console and floor;
  - overhead;
  - footwells;
  - rear cab.
- **Each port** carries the OSP data link, a switched and current-monitored 12 V feed, and ground. Each LED board regulates its own supply, which keeps harness current low and confines a fault to one port.
- **OBS controls:** a small custom LED board replaces the stock bulbs behind each control (HVAC head, headlamp switch, 4WD buttons, and so on). Every button gets its own backlight and status colour; for example, the 4WD buttons show amber while shifting and green when engaged.
- **Door panels:** driven by the door modules (ADR-032) with the same LEDs and protocol, synchronised over CAN.
- **Firmware:**
  - backlight brightness follows the dash dimmer (and an ambient-light sensor if fitted);
  - colour themes;
  - welcome and goodbye scenes;
  - door-open and warning cues.

**Consequences.**
- The cab zone spec gains these ports: physical layer, connector sized to its circuits (ADR-035), and power per port.
- Each OBS control needs its own small LED board.
- To confirm in the datasheet and OSP application note: the operating temperature range, and the physical layer between boards (differential or not, cable length).

**Amendment (2026-12-07): how the backlight reaches each button.**
- **Emitting side:** the E3731i is a top-emitter only, with no reverse-mount version, so it never shines through a board hole from behind. Light leaves the small window at one end of the package: centre that window, not the package, under the legend or hole.
- **Factory OBS controls that are kept** (HVAC head, headlamp switch, and so on): a carrier puts the LED exactly where the bulb's glass sat.
  - The '98 uses #74 (T1¾, about 5.6 mm) and #194/#161 (T3¼, about 10 mm) wedge bulbs, mostly in twist-lock sockets.
  - A factory socket has only 2 contacts, but an OSP node needs power, ground, data in and data out. Each control therefore gets one flex circuit with a finger through each bulb hole, chaining that control's LEDs to a single connector.
  - A bulb lights in all directions; the LED lights a forward cone. Where a factory light guide takes its light from the side of the bulb, add a white diffuser cap. Prototype each control.
- **Boards we design** (custom cluster, TCCM/4WD buttons, new panels): the E3731i solders on the button side under each legend, with no hole. A white light-tight spacer between board and keycap stops bleed into the next button; keycaps are painted and laser-etched so only the legend glows.
- **Alternatives re-checked 2026-12-07; OSIRE stays:**
  - ISELED: driver rated 105 °C (Grade 2), documents only under NDA.
  - Melexis MeLiBu MLX80142: Grade 0 driver for 2 separate LEDs, on Melexis's own protocol.
  - AS1163 + plain LEDs: 125 °C, same OSP bus, but no per-LED factory calibration.
  - No smart LED with the driver inside was found rated above 110 °C.
- **110 °C exception: approved by the owner (2026-12-07).** The E3731i (−40…+110 °C) is accepted in the cab, with two conditions:
  - spots in direct sun (dash top, defrost area, windshield header) use AS1163 drivers with 125 °C LEDs on the same OSP bus;
  - firmware reads each LED's on-chip temperature sensor (±5 °C), dims it per the datasheet derating, and switches the node off before its limit.
  - It joins the 105 °C switch and Starlink PHY (ADR-043) as a documented exception to ADR-014.
- **Reference:** GM SI repair and removal pages for these controls are saved locally in silverado-platform `specs/powertrain-swap/gm-reference/obs-1998/` (git-ignored).

## ADR-037: Cabin Microphones Belong to the Head Unit (Overhead MEMS Array on A2B)

**Date**: 2026-12-06
**Status**: Accepted. Owner: "All the things you mentioned but we will input these into the head unit, that seems like the best home for that input."

**Decision.**
- **Array:** 4 automotive MEMS microphones (AEC-Q103) in the overhead console by the mirror, connected over Analog Devices' **A2B** audio bus, which carries audio, power and control over one twisted pair.
- **Processing:** the head unit hosts the A2B main node and does all four jobs:
  - voice control;
  - hands-free calling;
  - parked acoustic security (glass break, voices while locked);
  - active road-noise cancellation, together with the amplifier and chassis accelerometers.
- **No mic hardware on the zone controllers.**
  - They are mounted out of sight in sealed cases, where mics would mostly hear HVAC and dash noise.
  - The TC397 cannot do speech recognition anyway.

**Consequences.**
- **Voice commands are requests, not actions** (ARCHITECTURE §4.2 rule 4, rule 6: the head unit is never in the control path). They go through the gateway's request whitelist, and the receiving module validates them.
- **Parked security needs a low-power listening path while the alarm is armed.** The head unit's normal power draw is too high to stay on in a parked truck. This becomes a requirement for the head-unit hardware choice (ARCHITECTURE E5).
- **A security event goes to the cab zone over CAN as an alert.** The cab zone owns the alarm response (gatekeeper, ADR-013).
- **Road-noise cancellation** adds chassis accelerometers and a low-latency path to the amplifier. Both are infotainment-segment hardware.

**Amendment (same day, owner):** "What module scans for the phone to lock unlock? Whichever one does that seems like the likely choice for the mics to be listening too."
- **Parked acoustic security moves to the Key Node** (ADR-015). It is already the always-on, low-power module while the truck is parked, so the head unit no longer needs a low-power listening path.
  - The Key Node gets its own low-power wake-on-sound MEMS microphone (AEC-Q103), separate from the head unit's A2B array. This keeps the trusted security domain apart from the untrusted infotainment bus.
  - It detects sound events (breaking glass, voices) on-device, with no streaming or recording.
  - On an event it wakes the cab zone, which runs the alarm (ADR-013), and the head unit, which can record with the full array.
- **The head unit keeps** voice control, hands-free calling and road-noise cancellation. These run only while the truck is on, when the head unit is running anyway.
- To check: the CC2744R7-Q1 audio interface. A mic with a built-in acoustic-activity wake output can wake the Key Node if the chip has no PDM/I2S port.

## ADR-038: Transfer-Case and Under-Truck Drivetrain Actuation on PBM-PT

**Date**: 2026-12-06
**Status**: Accepted. The owner proposed it: "Wouldn't it make sense to run the heavy transfer case current through the power module we are building?" Claude extended it to all under-truck drivetrain wiring, which follows the owner's rule: "if I can run wire right once, I don't want to have to pull wire loom apart again."

**Decision.**
- **The PBM hardware design gains a drivetrain-actuator section.** On the truck it is used on PBM-PT (engine bay, next to the battery and the ECM):
  - the transfer-case **H-bridge** at ≥30 A for 5 s and 60 A peak, with gate driver, MOSFETs and current sense to TCC §5;
  - the **encoder interface** (8 V supply, impulse/direction conditioning) and the **local position loop**;
  - the **front-axle actuator** (feed, current-limited low-side command, engaged feedback);
  - the **front and rear driveshaft Hall speed inputs**;
  - the **NQH provisions** (lock solenoid low-side ≥5 A, rotary position sensor);
  - the **ECM X1:4 (4LO) and X1:5 lines**.
- **The cab zone keeps** the 4WD buttons, lamps and backlight, and the shift logic and interlocks (driver intent, brake, neutral gesture, speed and gear from the gateway).
  - It commands PBM-PT with **signed CAN messages** on Chassis/Safety (ARCH B4) **plus a hardwired TC_EN line**, so a bus fault or a stray frame cannot move the transfer case.
  - PBM-PT checks the interlocks again on its own before it moves the actuator.
- **The heavy current never enters the cab:** battery → PBM-PT → transfer case. No zone board carries more than its PROFET tiers, so the 15 A load limit and the 20 A contact limit (ADR-018/019) hold.
- **Harness rule:** everything mounted under the truck wires to PBM-PT; everything in the cab wires to the cab zone.

**Consequences.**
- `transfer-case-controller.md` and `powertrain-power.md` are updated: the TCC splits into the cab-zone user interface and logic, and the PBM-PT actuator.
- The cab-zone requirements lose rows 6–7, 9–14, 23–29 and the 30 A feed. The 4WD buttons and lamps stay.
- PBM-PT joins the Chassis/Safety segment.

## ADR-039: Ethernet Works From Day One: the Gateway Gets an Automotive Ethernet Switch

**Date**: 2026-12-06
**Status**: Accepted. Owner: "we will need to make the ethernet work now. I don't want to have to redo any of this if I can help it at all. Especially the wiring portion."

**Context.** Zones and the head unit link to the gateway by Ethernet (ARCH A5, ADR-025). Gateway Rev A has one 1000BASE-T1 port, which goes to the head unit.

**Decision.**
- **Gateway Rev A gains an automotive Ethernet switch.** The TC397's GETH connects as the CPU port. The switch has links for:
  - the head unit;
  - all four zones (cab, front, rear, roof);
  - the future ADAS computer (A6);
  - spares.
- **Every link runs on H-MTD cable rated well beyond gigabit,** installed once. Link speeds can change later by changing boards, never wires.
- The switch part, port count and link speeds are chosen in the gateway's Ethernet redesign. The criteria:
  - automotive grade;
  - public documentation;
  - TSN/security features;
  - stock with authorized distributors.
- Gateway Rev A is **not finished** until this is in. Its layout is re-opened for the Ethernet section and re-routed with our router.

**Platform principle (owner):** design every module and harness for the final truck, so wire is run once. Connectors are sized to the **end-state** circuit list (ADR-035 sizing applies to that list).

## ADR-040: All Modules Mount in the Cab; the Transfer Case Gets Its Own Control Module (TCCM)

**Date**: 2026-12-06
**Status**: Accepted. Owner: "The ECM and all modules including PBM-PT and PBM-AUX will be mounted in the cab anyways to keep the engine bay as clean as possible so if there is a better way, like GM's way or a better way in general we will do that."
**Supersedes**: the PBM-PT hosting in ADR-038 (its safety rules carry over), and the "engine bay" location of PBM-PT in ADR-031 and `powertrain-power.md`.

### 1. Every electronic module mounts in the cab (owner)

- **In the cab:** the E78 ECM, PBM-PT, PBM-AUX, gateway, zone controllers, Key Node, door-module controllers and TCCM.
- **Under the hood:** only sensors, actuators and wiring.
- **Consequences:**
  - **Heavy feeds** (PBM-PT, PBM-AUX) are fused at the battery in a sealed battery-side fuse block. They enter the cab through sealed firewall pass-throughs.
  - **The ECM harness** reaches the cab through a sealed firewall bulkhead. The harness plan (bridge.md cut points, harness tables) is updated for an in-cab ECM.
  - **Benefit:** a cooler, drier place for every module.

### 2. A dedicated transfer-case control module (TCCM), GM's partition

With every module in the cab, putting the drive on PBM-PT no longer shortened the heavy current path. It only split one actuator's control across two modules.

**The TCCM owns the 4WD system end to end:**
- the transfer-case motor H-bridge (≥30 A for 5 s, 60 A peak; gate driver + MOSFETs + current sense, TCC §5);
- the encoder interface (8 V supply) and the position loop;
- the front-axle actuator;
- the front and rear driveshaft speed sensors;
- the NQH provisions (lock solenoid, rotary sensor);
- the OBS 4WD buttons and lamps (as GM's TCCM reads its own switch);
- the ECM X1:4 (4LO) and X1:5 lines.

**Power and links:**
- Its own fused 30 A feed from the cab power distribution.
- CAN FD on Chassis/Safety: it receives GM speed, gear and range from the gateway, publishes its state, and accepts signed requests.
- A **hardwired TC_EN from the cab zone** (gatekeeper), so the truck cannot shift unless it is authorized and running. A bus fault cannot move it.
- Button backlight and status colours go through the cab zone's OSP LED boards (ADR-036), driven by TCCM state over CAN.
- **MCU:** a smaller automotive MCU per the platform rule (smaller AURIX or S32K3).

**Why this is better:**
- One controller owns the actuator; no control loop runs across modules.
- The heavy current sits on a purpose-built board.
- The shared zone design and PBM-PT stay as designed: PBM-PT engine loads only (ADR-031 rationale); zones within their 15 A / 20 A rules (ADR-018/019).
- A later NQH swap touches only this module.
- It is the custom TCCM the owner wanted from the start ("if we can build one... towards the goal of having a full custom control system").

**Cost:** one more small module. It joins the drivetrain build list after PBM-PT.

**Consequences:**
- `transfer-case-controller.md` becomes the TCCM spec.
- The cab-zone requirements lose the transfer-case and axle rows (the 4WD buttons and lamps move to the TCCM).
- The MODULES.md TCU row becomes the TCCM.

## ADR-041: Zone Controller Universal Inputs: 64 (Amends ADR-032's 32)

**Date**: 2026-12-06
**Status**: Accepted (owner asked "Is 48 enough?"; Claude recommended 64). Revisit if the owner objects.

**Context.**
- The TCCM now takes the 4WD buttons, axle feedback, encoder and driveshaft sensors (ADR-040).
- Even so, a fully optioned cab still needs about **49–52 inputs** (zone-controller-cab-requirements §2 recount):
  - drivetrain inputs (P/N, MIL, brake ×2, park brake, cruise ×3, A/C ×2);
  - HVAC (temperature, mode, recirculation, blower);
  - key and ignition ×5, Key Node wake, start button, hood;
  - Passlock, handwheel, tow/haul and tap;
  - door jambs ×4, dome ×2, cargo, belt, EBCM lamps ×2;
  - heated seats ×7;
  - climate and light sensors ×6.
- The owner keeps adding ideas, and wires run once (ADR-039 principle). A switch that has to move to another module later means re-wiring.

**Decision.**
- **64 universal inputs** on the shared zone-controller design (ADR-026 input type).
- At that count the TC397's 76 analog pins run short, so the inputs are read through external automotive multi-channel ADCs on SPI (AEC-Q100).

**Consequences.** The board grows. Front and rear zones may fit fewer channels; the population option is decided in the zone spec.

## ADR-042: Phase-1 Start Credential Is the OBS Key; Config-Only Switchover to the Key Node

**Date**: 2026-12-06
**Status**: Accepted. Owner: "Yes the OBS Key as the start credential until the key node. As long as we make the switch over easy. Also we might build the key node right away."

**Decision.**
- **Until the Key Node is fitted, the OBS ignition key is the credential.** Its START contact is the crank request. The Passlock key read is an optional second check (OC §4.5).
- **The switchover is configuration only, with no wiring change:**
  - the Key Node's harness branch (CAN + wake line) and the cab-zone wake input are fitted from day one;
  - the cab-zone firmware carries both credential paths, selected by configuration.
- The Key Node may be built early, alongside the drivetrain modules (owner's call later).

## ADR-043: Gateway Ethernet Switch: Infineon BRIGHTLANE 88Q5192; 105 °C Exception; Sealed Starlink Port

**Date**: 2026-12-06
**Status**: Accepted. The owner chose the recommended option on all three questions. Research: silverado-platform `specs/gateway-ethernet-switch-research.md`.

**Decision.**
- **Switch: Infineon 88Q5192.**
  - 16 ports: 4 integrated 1000/100BASE-T1 PHYs, 6 × 100BASE-T1/10BASE-T1S, 2 × 100BASE-T1/TX, 2 × RGMII, 2 × 2.5G + 2 × 10G SerDes.
  - MACsec, a built-in security module, dual R52 in lockstep, secure boot; TSN (802.1AS-2020, Qbv, Qci and others).
  - TFBGA-478, 0.8 mm pitch.
- **Port plan:**
  - TC397 GETH on RGMII-1.
  - **4 zones** on the integrated 1000/100BASE-T1 PHYs.
    - Zones fit the **DP83TC818S-Q1** (100BASE-T1 with MACsec, Grade 1; its full datasheet is by TI request, corrected 2026-12-07 below). The TC397 GETH has no MACsec, so the zone's PHY provides it.
    - It shares a footprint with the DP83TG720S/721S-Q1, so a zone can move to gigabit by changing that chip, with no wiring or gateway change.
  - **Head unit, cellular and ADAS** each on SerDes, through a DP83TG720S-Q1. The existing head-unit PHY moves behind the switch.
  - **Starlink** on RGMII-2.
  - That uses 9 of 16 ports, leaving up to 7 spares.
- **105 °C exception (owner):**
  - The 88Q5192 is AEC-Q100 Grade 2 (−40…+105 °C). No automotive switch is Grade 1 in this configuration.
  - The Starlink copper PHY (Microchip KSZ9131RNXV-VAO, −40…+105 °C) is the same: no Grade 1 four-pair gigabit PHY exists.
  - Accepted because every module mounts in the cab (ADR-040). The layout keeps the switch cool with planes, thermal vias and spacing from hot parts.
  - Listed with the indicator LEDs as the documented exceptions to ADR-014.
- **Starlink port, sealed on the gateway:** KSZ9131RNXV-VAO, AEC-Q200 magnetics (Pulse HM5004ENL/HM6098NL class), and an IP67 M12 X-coded PCB receptacle in the lid. A Cat6A S/FTP M12-X → RJ45 cable runs to the Starlink router.

**Consequences.**
- **Go/no-go before layout:** the 88Q5192 datasheet, ball map, hardware design guide and register/user manual. They need a myInfineon account (the owner's) and possibly an NDA. If Infineon will not release them, fall back to the NXP SJA1110A (research file).
- **Gateway changes:**
  - Ethernet page redesign: switch, 2 more DP83TG720S-Q1, the KSZ9131 chain;
  - more lid connectors: about 8 H-MTD positions plus the M12 (multi-port H-MTD headers considered);
  - PCB re-placement and re-route of the Ethernet section.
- **Zone and module specs** use the DP83TC818S-Q1 footprint for their Ethernet link.

## ADR-044: Value-Review Additions: Time-Synced Ethernet PHYs, Gateway Black-Box Recorder, Parked-Security Accelerometer

**Date**: 2026-12-06
**Status**: Accepted. Owner: "Yes add all three."

**Decision.**
1. **Gateway 1000BASE-T1 PHYs move to the TI DP83TG721S-Q1.** It is pin-compatible with the DP83TG720S-Q1 and adds:
   - IEEE 1588 / 802.1AS hardware time stamping, so every module shares one clock with the 88Q5192 TSN switch, and logs, camera frames and CAN events line up to the microsecond;
   - OPEN Alliance TC10 sleep and wake over the link.

   Zones use the DP83TC818S-Q1 (100BASE-T1 with MACsec, 1588 and TC10), whose footprint also takes the DP83TG721S-Q1.
2. **Gateway black-box recorder.**
   - Automotive-grade flash records every GM-bus and platform frame (CAN and key Ethernet metadata) with 802.1AS timestamps.
   - It is a rolling log of at least 24–48 h, plus event-locked snapshots: alarm, fault, hard braking, crash.
   - Uses: diagnostics, tuning and incident review.
   - Capacity needs automotive eMMC, which is typically Grade 2. The part choice is made in the gateway spec; a 105 °C part would be a new exception for the owner to approve.
   - Power-loss-safe writes (hold-up capacitance and a journaled file layout).
3. **Parked-security accelerometer.** An automotive MEMS accelerometer with a motion/tilt wake output detects bumps, towing, jacking and wheel or catalytic-converter theft while parked. It lives on the always-on security node (ADR-037 amendment; see `specs/security-remote-start.md`). It wakes the cab zone, which runs the alarm.

## ADR-045: The Key Node Becomes the Overhead Security and Access Node (SAN)

**Date**: 2026-12-06
**Status**: Accepted. Owner: "Adopt it." Plan: silverado-platform `specs/security-remote-start.md` §4.

**Decision.** One always-on module in the overhead console, by the mirror, combines:
- **Bluetooth phone-as-key:** TI CC2744R7-Q1 with Channel Sounding (ADR-015 carries over).
- **Two-way fob receiver:** an automotive UHF remote-keyless-entry transceiver (NXP NCK29xx / OL2385 class), so our own two-way fob works (plan §3, route A).
- **Wake-on-sound microphone** (AEC-Q103) for parked acoustic security (ADR-037 amendment).
- **Accelerometer** with motion/tilt wake for shock, tow and jacking (ADR-044).
- **60 GHz in-cabin radar** (Infineon BGT60 / TI AWRL6432 class, AEC-Q100) for intrusion and **child or pet left inside**.
- **Optionally** the ambient-light / rain sensor feed (auto headlamps and wipers).

**Rules.**
- **The SAN senses and authenticates; the cab zone decides.** The SAN wakes the cab zone and reports events. The cab zone runs the alarm, immobilizer and remote start (ADR-013).
- **The lowest parked current of any module.** It is the one module (with the cab zone's standby domain) that listens while the truck is parked; a parked-current budget is set in its spec (ARCH C4).
- **One harness run** to the cab zone: CAN FD (Body), the wake line and a fused feed. The head unit's A2B mic array cable shares the overhead route but stays a separate, untrusted-domain cable.

**Consequences.**
- MODULES.md: the Key Node row becomes the SAN.
- ADR-015's Key Node spec items become part of the SAN spec.
- The cab zone provides the SAN wake input, CAN branch and fused feed (wire once).
- The owner may build it early. It is not on the drivetrain build list.

**ADR-043 amendment (2026-12-07): documentation access decides the switch.** The owner will try to get the 88Q5192 documents through a myInfineon account.
- **Keep the 88Q5192** if the datasheet, ball map, hardware design guide and register manual download without an NDA, or under an NDA the owner accepts.
- **Otherwise, fall back to 3 × NXP SJA1105S, cascaded.** The datasheet is public (Rev. 2, Mar 2024). The UM11040 register manual needs only a free NXP account, no NDA. The mainline Linux driver is a second reference. It is AEC-Q100 Grade 2, with TSN and SGMII.
  - 3 × 5 ports give the CPU port plus 10 links.
  - Every link gets a TI PHY: DP83TC818S-Q1 (100BASE-T1 with MACsec) and DP83TG721S-Q1 (1000BASE-T1). Corrected below: neither has a public full datasheet.
  - Costs: more board area and about 3–5 W; no switch-level MACsec; 1 Gbit/s maximum per link.
- The SJA1110A (NDA datasheet, one spare short, no MACsec) is no longer the fallback. The reason: the TC397 runs bare-metal firmware that configures the switch register by register, so open register documentation outranks integration.
- **Document search result (2026-12-07):**
  - No public datasheet, ball map, hardware design guide, register specification, reference schematic or SDK exists for the 88Q5192.
  - Infineon (community moderator, 2025-10-06): "Documents for Ethernet Solutions products are under NDA." The route is an NDA through a franchised distributor, then a MyCases ticket for MyICP access.
  - Public: product brief; package outline and footprint (PG-TFBGA-478-850: 19 × 19 mm, 0.8 mm pitch, 0.35 mm NSMD pads). These have no ball assignments.
  - **Owner decision pending:** pursue that NDA, or switch to the SJA1105S fallback.
- **Function check and PHY correction (2026-12-07):**
  - **The SJA1105S keeps what the truck uses.** Checked in the datasheet (Rev. 2):
    - gigabit on every port;
    - 802.1AS hardware timestamping;
    - 802.1Qav with 16 shapers;
    - 802.1Qbv and 802.1Qci (pre-standard), 1024 flows;
    - allow/deny filtering, learning restrictions, 802.1X EAP filtering, per-port rate limits and broadcast-storm protection;
    - cascading is a documented use;
    - Grade 2 and ASIL-A.
  - **It lacks:**
    - MACsec;
    - 2.5G/10G ports;
    - frame preemption, 802.1CB and 802.1Qcr;
    - L3/L4 filtering;
    - an on-chip CPU. The switch has no firmware: the TC397 loads its whole configuration at every power-up.
  - **PHY correction:**
    - The DP83TC818S-Q1's public datasheet is an 18-page summary with no pinout, specifications or registers. Its full datasheet needs a TI login request.
    - The DP83TG721S-Q1's full datasheet is under NDA.
    - Fully public, Grade 1 and footprint compatible: DP83TG720S-Q1 (1000BASE-T1) and DP83TC812S-Q1 (100BASE-T1).
    - The 88Q5192 plan also needed the DP83TC818S at each zone, so zone MACsec needs the TI request with either switch.
  - **Proposal if the owner switches:**
    - 4 × SJA1105S in a star gives 13 links (5 spares).
    - Fit DP83TG720S/DP83TC812S PHYs; the DP83TC818S drops onto the same footprint if TI releases its datasheet.
    - Baseline security: CMAC-authenticated messages end to end through the TC397 HSM (as on CAN, ADR-015), plus VLANs that let zones talk only to the TC397.

## ADR-046: Zone Controller Rev A Architecture (Cab Role First)

**Date**: 2026-12-07
**Status**: Accepted. Owner: "start building out the cab module in easy eda as well as the other modules we need." Spec: silverado-platform `specs/zone-controller.md`; page specs in `hardware/zone/`.

**Decisions.**
1. **Two load banks.** Each has its own M6 stud and its own battery-side fuse.
   - BANK_A feeds the H and M tiers.
   - BANK_B feeds the L tier, the LED-port feeds and the drivetrain lines.
   - A heater or window fault therefore can't take down RUN_EN.
2. **Outputs:**
   - **36 high-side:** 4 × BTS70020-1ESP, 6 × BTS7008-2EPA and 10 × BTS7040-2EPA, all PROFET+2 Grade 1.
   - **8 low-side:** 6 × BTF3080EJ and 2 × BSP75NQTA.
   - Every switch has its own sense line to an MCU ADC. Open load is detected in the ON state; a 47 k pull-down gives OFF-state short-to-battery detection.
   - The datasheet's switched OFF-state pull-up is not fitted. It needs a level-shifted PNP per device, and it leaks current into LED loads.
3. **Run latch:** Nexperia 74LVC1G-Q100 logic powered from the TLF35584 standby rail (QST).
   - RUN_EN and PT_WAKE hold through an MCU reset or a TLF safe state. CRANK_EN and TC_EN drop.
   - Setting needs ignition or an authorized remote start. Clearing needs two MCU pins. Power-up clears it.
4. **Pin plan.** The TC397 in LFBGA-292 has 149 port balls and 48 analog inputs; this board uses 140 and 47. To fit:
   - Ethernet runs RMII (a 100BASE-T1 uplink);
   - PROFET DEN/DSEL, CAN termination and the low-side enable move to a serial-latch chain (SN74HCS595-Q1 on QSPI0, with loop-back);
   - the 8 input ADCs sit on QSPI3's hardware chip selects;
   - F-RAM is on QSPI1;
   - OSP transmit uses ASCLIN in SPI mode;
   - the latch, gating and wake lines are on the standby P33/P34 balls.
5. **Wetting supply:** VIN_PROT feeds a BTS7040-2EPA with two rails of 32 inputs each, each with sense and a voltage monitor.
6. **Ethernet PHY:** TI's common footprint with the DP83TC812S-Q1 fitted (full datasheet public). The DP83TC818S-Q1 (MACsec) drops in.
   - *Corrected 2026-12-07:* the DP83TG720S-Q1 (1G) does **not** drop in on an RMII board. It supports only RGMII/SGMII. A gigabit zone uplink needs RGMII: 13 MCU balls (as on the gateway) against RMII's 7, so 6 more.
   - **Superseded the same day by the gigabit amendment below** (owner: "Go ahead").
7. **Open:** the universal-input circuit design is reviewed before those pages are drawn: pull-up and pull-down switching, the RES switch, and the wake thresholds.

**Consequences.**
- Page specs are written for Power, MCU, Outputs × 3 and Low-side & lines.
- EasyEDA project "Silverado Zone Controller Rev A" created 2026-12-07 with 13 pages. The editor tab's session was stale until the owner logged in again. `dmt_Project.createProject` still returned nothing with a valid session, so the project was created through the UI.
- **Pre-build symbol probe (2026-12-07):** the PROFET+2, BTF3080EJ and Nexperia gate pin maps matched the specs. The BSP75NQTA map did not: the tab is the source, not the drain (Diodes datasheet, SOT223 Type DN). The fix is `2 = OUT, 3/4 = GND` in `gen_lowside.py`, done before the page was drawn.

**Amendment (2026-12-07, evening): first build, Comms and Ethernet.**
- **Built and netlist-verified (0 pin mismatches on every page, 688 parts):**
  - Power 129; MCU 88 parts + TC397 ×3 sub-parts (56 defaulted power balls checked = GND);
  - Outputs 1–3: 284 (all 36 HS channels);
  - Low-side and lines 81; Comms 53; Ethernet 53.
  - ERC shows only the 85 dangling nets that go to pages not yet drawn. One off-sheet GND flag (C40, wetting sense filter) was moved up 20 units.
- **F-RAM:** Infineon **CY15B204QN-40SXE** (4 Mbit SPI, Excelon Auto, Grade 1, 1.8–3.6 V).
  - QSPI1's balls are VEXT (5 V) pads, so a **TI TXU0304-Q1** translates: SCLK/MOSI/CS_N down, MISO up. VCCA = V_UC, VCCB = +3V3, OE on VCCB.
  - CS_N has pull-ups on both sides; WP_N has 10k to VDD (the datasheet requires this when unused).
  - Pin 7 is DNU and stays open. This part has no HOLD pin.
  - LCSC had 0 stock on 2026-12-07, so it comes through JLC global sourcing.
- **Ethernet (own page, 14th):** *(superseded the same night by the gigabit amendment below; kept as the record of what was first built)*
  - DP83TC812S-Q1 strapped as **RMII leader**: MAC[2:0] = 011, 25 MHz crystal, 50 MHz out on RX_D3 to GETH REF_CLK (P11.12).
  - Strapped as **100BASE-T1 follower** and **managed** (TI init script first).
  - Supplies: VDDA/VSLEEP from a dedicated TLS205B0 on V_COM (as the gateway). VDDIO/VDDMAC on +3V3 through ferrites. All RMII/MDIO/RST/INT balls are VFLEX (3.3 V).
  - Pin 9 → pin 21 with 2.2 µF + 0.1 µF (current TI datasheet; the EasyEDA symbol still calls them NC).
  - MDI per TI Fig 9-4: ESD, then the **DLW32MH201XK2L** (200 µH, TI-recommended for the 812), then 100 nF C0G DC blocks, then 2 × 1k 1 % into 4.7 nF ∥ 100k. A second PESD2ETH1GXT-Q sits at the connector side.
  - No TC10 in Rev A: WAKE 10k to VSLEEP, INH open.
- **Comms:** CAN1–3 are the gateway channel (TCAN1463-Q1 with switched split termination).
  - VCC comes straight from 5V_CAN. The zone has no per-bank eFuse: 3 transceivers, monitored on MON_5VCAN.
  - CANn_TERM comes from the '595 chain. INH is ORed into WAKE_OR by BAV70s.

**Amendment (2026-12-07, night): gigabit zone uplink.** Owner: "Go ahead". This replaces the RMII part of decision 4 and the PHY in decision 6.
- **Pins:** the Ethernet runs RGMII on exactly the gateway's 13 balls, plus MDC, MDIO, RST_N and INT_N:
  - TXC D10, TX_CTL D9, TXD0–3 B10/A10/E9/E10;
  - RXC B8, RX_CTL A8, RXD0–3 B9/A9/E7/E8;
  - GREFCLK D8 (125 MHz from the PHY CLKOUT; the TC397 GETH needs it for RGMII at any speed).
- **LS2–LS7_IN moved** to the former spare balls: F2, G19, D19 (VEXT) and U11, T12, U12 (P34, standby domain). All six have GTM outputs, so they can PWM.
  - In sleep the low-sides stay off anyway: LS_EN (chain, 100k pull-down) disables every BTF3080EJ.
  - Spares left: T13, U13 (P34) and W4 (analog).
- **PHY: DP83TG720S-Q1, 1000BASE-T1.** The page is the gateway's verified Ethernet page, with these differences:
  - LED_0 is left open, so the PHY is the **follower** (TI 6.5.1: mode 1 is the default; the gateway straps leader);
  - an extra PESD2ETH1GXT-Q at the connector side;
  - 650-series designators.
  - Unchanged from the gateway:
    - TPS628501-Q1 1.05 V core buck and a TLS205B0 3.3 V analog LDO, both on V_COM (about 153 mA of QCO's 200 mA);
    - DLW32MH101XT2L choke and 13 × 22 Ω series resistors;
    - MAC strap = 110 (TX+RX internal delay); managed mode.
- **MACsec:** the gigabit + MACsec member of the family is the DP83TG721S-Q1 (footprint-compatible, datasheet NDA-only).
  - The 100 Mbit DP83TC812S/818S do **not** drop into RGMII wiring here. Their CLKOUT gives 25/50 MHz, not the 125 MHz that GREFCLK needs.
- **Elsewhere:**
  - The gateway's zone-facing switch ports need 1000BASE-T1 PHYs (DP83TG720S): part of the on-hold switch redesign.
  - The zone uplinks use 1000BASE-T1-rated shielded cable on the H-MTD connector already planned.
- **Cost:**
  - 6 of 8 spare MCU balls;
  - about +0.4 W worst case (720 ≈ 0.7 W vs 812 ≈ 0.3 W);
  - one more buck and inductor.

---

## ADR-047: Design Audit 2026-12-07 — Owner Decisions and Fix Plan

**Date**: 2026-12-07
**Status**: Accepted (owner answered D1–D4 one at a time). Audit: silverado-platform `hardware/audit-2026-12-07/README.md`, with four independent reports.

**Context.** The owner asked for an audit after the zone controller surfaced several mistakes.
- **Method:** four auditors ran in parallel on both boards: voltage and logic levels, datasheet pin tables, gateway-specific parts and cross-board consistency, and a fresh-eyes circuit review.
- **Result:**
  - No pin of any part is wired to the wrong function.
  - 5 faults (F1–F5) and 18 risks (R1–R18). Three of the faults are on the gateway too.

**Owner decisions.**
1. **D1 Ambient rating (amends ADR-014):**
   - cab-mounted modules (all of them since ADR-040) are designed for a **105 °C ambient**;
   - parts stay rated to at least 125 °C (AEC Grade 1).
   - Reason: at 125 °C ambient the TC397 itself (2.2–2.5 W at 14 K/W) and the TLF35584, TLS205B0, DP83TG720S and TPS25200 exceed their junction limits on paper.
   - A module mounted outside the cab later would need its own thermal case.
2. **D2:** the zone's LS7/LS8 become **BTF3080EJ** (same as LS1–LS6, 3.3/5 V logic). The BSP75NQ is dropped: its protection needs 4.5 V or more on its input.
3. **D3:** **CRANK_EN = CRANK_REQ AND SS1 AND RUN_EN latch.** Cranking needs the authorized run state, which is set only with ignition or an authorized remote start. One stuck MCU pin can no longer crank.
4. **D4:** in TLF35584 **FAILSAFE**, QST switches off and the run latch drops (RUN_EN and PT_WAKE low).
   - This is accepted as the safe outcome; the PBM-PT still ORs the key's IGN1 into its run input.
   - zone-controller.md §4 is corrected: MCU reset → held; TLF safe state (SS1) → held; FAILSAFE → drops.

**Fix plan adopted (applied in one pass, zone schematic and gateway schematic + PCB; each change re-verified):**
- **F1 HWCFG6 (both boards):**
  - 2.2 kΩ from B15 (P14.4) to GND, so the pads tristate in reset (kit R143).
  - Lines that relied on the internal pull-up get their own resistors: '595 SR_OE_N up and SR_CLR_N down, ADC chip selects up, P10.5/P10.6 boot straps checked against the TC3xx boot table.
- **F2 TLF35584 boost (both):** re-size R9 and check L2, D3 and Q2. Then re-size the front end (LTC4380 sense/timer, fuses) for the crank current.
- **F3 QST overload (both):** VEVRSB is fed from V_UC while running and from QST in standby (OR or switch, checked against the TC3xx kit/UM before drawing).
- **F4 (zone):** D2 above.
- **F5 (zone):** the wetting PROFET moves off VIN_PROT (the surge-stopper output). It is fed from **VIN_RP** instead (after the ideal diodes, ahead of the surge stopper), and F1/F2 are re-sized. The banks' PROFETs already see raw battery.
  - *Corrected the same day:* the first draft said VIN_F. VIN_F is the π-filter output downstream of the surge stopper, so moving U8 there would have fixed nothing. The power-entry analysis caught it.
- **R1–R18:** as listed in the audit README, with these choices:
  - R8: SS1 is buffered once through a TTL-threshold AEC-Q100 gate, plus a pull-down.
  - R9: discharge diode on the latch POR.
  - R13: Infineon's 7 V Zener on each IS line.
  - R10: RGMII RX series → 0 Ω if the PHY datasheet confirms its internal termination.

**ADR-047 amendment (2026-12-07, night): power-entry redesign; owner answered P1–P4 one at a time.**
- **Analysis:** silverado-platform `hardware/audit-2026-12-07/fix_power.md`. The current design fails on both boards:
  - the boost trips at 0.75–0.93 A against 1.9 A (gateway) / 2.9 A (zone) needed at the 4.5 V crank point;
  - crank current exceeds the LTC4380's 2.23 A minimum limit;
  - Test B ride-through is 0.36 s / 0.11 s against 400 ms;
  - the TLF35584 reaches 156–185 °C at 105 °C ambient.
- **P1:** the TLF35584 step-down runs at **400 kHz** (FRE → GND, 22 µH, 4 × 22 µF). Spread spectrum and an AM-band EMC pre-scan are required.
- **P2:** the zone's TLF trackers (sensor 5 V) are **capped at 2 × 50 mA**. Heavier sensors get external trackers (TPS7B4253-Q1 class) on the input pages.
- **P3:** the surge-stopper FET's internal hard-short risk is **accepted for Rev A**, with:
  - SQM120N10-3m8 (published 10/100 ms SOA);
  - the board fuses as backstop;
  - soft-termination capacitors on VIN_PROT/VIN_F;
  - a bench hard-short test.
- **P4:** keep the **LTC4380-2 auto-retry** (cool-down about 104–313 s).
- **Applied, both boards:**
  - R9 68 mΩ; L2 and L3 XAL6060-223MEC; D3 SS5P6HM3 (60 V/5 A, TO-277A); Q1 SQM120N10-3m8 (EasyEDA pin 4 = drain); R1 10k;
  - C47 47 µF 50 V hybrid on VIN_PROT; C5/C6/C9/C30 soft termination; U2 FRE → GND; C48–C50 (+3 × 22 µF on V_PREREG); C19 2.2 µF;
  - PHY buck/LDO moved from V_COM to 5V_CAN.
- **Applied, gateway:** R5 15 mΩ.
- **Applied, zone:**
  - R5 12 mΩ; F1/F2 5 A;
  - U8 (wetting) on **VIN_RP**, with R40 47 Ω RGND (WET_GND) and C42 to WET_GND;
  - R34 0805; D41 DZ1 on WET_IS.
- **Requirement:** the input pages rate the wetting rails for 35 V/400 ms and about 53 V/50 µs.
- **Results:**
  - crank margin to the LTC4380 limit 1.2–1.5×;
  - Test B ≥ 0.45 s at every tolerance limit;
  - TLF35584 at 105 °C ambient: 132–135 °C (gateway), 142–145 °C (zone);
  - tightest remaining part: TLS205B0 +3V3 at 117–119 °C against 125 °C.
- **Sourcing:** XAL6060-223MEC, LTC4380, TLS4120 and the 100 µF hybrid have 0 LCSC stock, so they go through JLC global sourcing.

## ADR-048: Zone Load-Bank Protection — Smart Disconnect on BANK_A, Ideal Diode on BANK_B

**Date**: 2026-12-07
**Status**: Accepted. Owner: "Diode B, smart A (Recommended)".

**Context.**
- Research: scratchpad `bank_ds/bank_protection.md`, with datasheets checked against the rendered pages.
- **The spec's unidirectional SM8S across each bank fails on a reversed battery before the 80 A fuse opens.**
  - About 0.8–1.8 kA flows for 8–60 ms (80 A MIDI curve).
  - That is 12–19× the TVS's forward-surge I²t.
  - If it fails open, the bank silently loses its load-dump clamp.
- **The SM8S..AHE3 is "Not For New Designs".** Its successors are SM8S..AHM3 / ..CAHM3 (AEC-Q101).
- **PROFET+2 12 V limits:**
  - VS absolute maximum 28 V.
  - VBAT(LD) 35 V, for a *suppressed* load dump.
  - −VBAT(REV) 16 V for ≤ 2 min.
  - The GND network is resistive only (47 Ω); ReverseON needs −IGND.
  - In reverse polarity, ReverseON turns on every channel.

**Decisions.**
1. **BANK_A** (H and M tiers): TI **LM74930-Q1** (SNOSDF6) driving common-source back-to-back FETs.
   - **Power path:**
     - HGATE pair Q801/Q802 (load disconnect).
     - DGATE pair Q803/Q804 (ideal diode, 0.5 µs reverse turn-off).
     - Bourns CSS2H-3920R-L200F 0.2 mΩ sense resistor to the BANK_A plane.
   - **Settings:**
     - Short circuit at about 300 A (RISCP 3.65k).
     - Circuit breaker at 150 A for 14.6 ms (RILIM 20.0k, CTMR 1 µF), with auto-retry after 22.7 s. FLT warns first.
     - IMON at 1.34 V for 80 A (RIMON 4.64k), read on the MCU's spare analog ball W4 (AN18).
     - OV cut-off at 29.1–31.4 V, from a 1M/20.5k ladder on BANK_A_IN.
     - UVLO tied to EN. The datasheet's SW pin switches to the common node, which sits at 0 V while the disconnect FETs are off, so a ladder on SW would never release.
   - **Control:**
     - EN, MODE and UVLO = BANK_A_EN on T13 (P34.4), with a 100k pull-down. The bank is off in reset, when parked and in TLF FAILSAFE.
     - FLT = BANK_A_FLT_N on U13 (P34.5), pulled up 10k to V_UC.
   - **VS supply:** 2.2k + 1 µF + 100 nF. A BZX84J-C51 clamps VS and forward-clamps it at −0.7 V when reversed. A BAS16H from the common node feeds VS once the FETs are on.
   - CAP 2.2 µF.
   - HGATE inrush 4.7 nF + 100 Ω (about 1.5 A), with a BZX84J-C15 gate clamp.
   - **The exposed pad (RTN) floats and must not join the GND plane.**
   - It replaces the TPS1213-Q1 the research named: that part isn't in EasyEDA's library, and the LM74930 also integrates the ideal diode, IMON and OV cut-off.
   - BANK_A fails dark, so nothing drivetrain-critical sits on it.
2. **BANK_B** (L tier, LED-port feeds, RUN_EN, PT_WAKE, CRANK_EN, TC_EN): **LM74700-Q1** + 2 parallel FETs.
   - EN = V_PREREG, as the Power page's logic-feed ideal diodes: active whenever the TLF35584 is up, about 1 µA in standby while the body diodes carry the leakage.
   - It fails powered (body diodes).
   - Body-diode mode is detected two ways: by NTC2 at the FETs, and by comparing VBAT_ADC with BANK_B_MON under load.
3. **FETs:** Infineon IAUTN06S5N008 (60 V, 0.76 mΩ max, TOLL), 2 per position.
   - 60 V because ISO 7637-2 pulse 1 puts about 43–45 V across the blocking FET (input clamped near −30 V while the bank holds +13 V).
   - Conduction loss at a full 80 A:
     - BANK_A about 6 W cold to 8.6 W hot;
     - BANK_B 2.4–3.6 W.
   - At a typical 40 A it is about a quarter of that. The PCB spreads it.
4. **TVS:** Vishay SM8S24CAHM3 (bidirectional, AEC-Q101) on both sides of each stage. A reversed battery (−12.6 V) is not shorted.
5. **Monitors:**
   - BANK_A_MON 100k/10k (the bank is off when parked).
   - BANK_B_MON 1M/100k + 100 nF, about 11 µA parked, because BANK_B stays live through the body diodes.
6. **Board NTCs:** 4 × Murata NCU15XH103F60RC under 4.7k 0.1 % from VREF_5V, ratiometric to the ADC reference.
   - Placement: NTC1 at the BANK_A FETs and shunt, NTC2 at the BANK_B FETs, NTC3 at the TLF35584, NTC4 between the output banks.
7. **Studs:** Würth 7461098 (M6 stud, 250 A, press-fit), corrected from 74650195R, which is M5 / 85 A.

**Consequences.**
- **MCU page:** T13, U13 and W4 get assigned. This is done in one MCU-page rebuild together with the input-page pin changes.
- **Firmware:**
  - the BANK_A enable sequence;
  - I²t from IMON;
  - shedding load on the FLT early warning;
  - cross-checking ΣPROFET IS against IMON;
  - the BANK_B body-diode check;
  - the SCP self-test at start-up is not available on this part (TPS1213 only).
- **Vehicle level:**
  - The SM8S24 clamps at 38.9 V, about 41 V hot, at full pulse current. That is above the PROFET's 35 V suppressed-load-dump rating.
  - The truck therefore needs an alternator with load-dump suppression (avalanche rectifier) or a central suppressor; this is checked in the cab power-distribution plan.
  - BANK_A's OV cut-off protects its own PROFETs regardless.
- **Fuse:** the 2009 datasheet rates the 80 A MIDI fuse at 1000 A interrupting, against a stiff reverse short of about 1.8 kA. Confirm the fuse model in the cab power plan.
- **Parked-current finding:** the existing logic-feed monitors on the Power page (VBAT_F, VBAT2_F, 100k/10k) draw about 115 µA each when parked. The gateway is the same. The zone's ≤ 150 µA budget can't be met as drawn. Owner decision pending.

## ADR-049: Zone Universal Inputs Circuit (Closes ADR-046 Decision 7); Parked Current Re-Baselined

**Date**: 2026-12-07
**Status**: Accepted. Owner: "≤350 µA, 1M monitors (Recommended)" and "1.2 kΩ resistor (Recommended)".
**Design record**: silverado-platform `hardware/zone/inputs_design.md`.
- It was written by a review agent and spot-checked against datasheets: NSV45015 limits, the SN74HCS595-Q1 grade and SRCLR, TLF35584 P_4.4.5, TCAN1463 sleep current, TC39x I_STANDBY.

**Decisions — inputs.**
1. **Wetting.** Each channel has a switched 1.2 kΩ pull-up (SW_LO) and pull-down (SW_HI): Rohm LTR100JZPF1201, a 2 W long-side 2512.
   - At 105 °C a 24 V jump-start uses 0.48 W against 1.18 W allowed.
   - **The NSV45015 regulator is rejected:**
     - it is rated 45 V, against 53 V transients on the wetting rail;
     - it reaches about 177 °C into a closed switch at 105 °C.
   - Wetting follows battery voltage: 10.4 mA at 13.5 V, 6.7 mA at 9 V. That meets the 10 mA requirement rows; the 15 mA ignition row is accepted as not met.
   - Firmware caps total wetting at about 2 W.
2. **RES.**
   - Its own rail, RES_5V: a TPS7B4253-Q1 tracking VREF_5V to ±4 mV.
   - A 10.0 kΩ 0.1 % pull-up through a back-to-back dual P-MOSFET.
   - A 6.2 V clamp. It does not use the off-board sensor supplies.
3. **ADC reference.** A second TPS7B4253-Q1 (VREF_ADC) feeds the 8 ADS7038-Q1, because their AVDD capacitors would exceed the TLF VREF's 10 µF limit.
   - A per-channel isolation FET (gate = VREF_ADC) disconnects the dividers whenever the ADCs are unpowered.
4. **Tracker supervision.**
   - 2 × TPS3700-Q1 windows (VREF_ADC, RES_5V), wire-ORed into TRK_FLT_N on MCU ball T12 (P34.2).
   - W4 stays BANK_A_IMON (ADR-048), so there is no analog RES monitor.
5. **Wake.**
   - Edge detection per wake channel (XOR with a delayed copy, 7–13 ms pulse), so a door left open can't hold the zone awake.
   - A 16-bit standby bias register (2 × SN74HCS595-Q1 on QST) sets each channel's 470 kΩ bias. Its latch clock WB_RCLK is on U11 (P34.1).
   - Wake channels: IN01–08 and IN33–40. Wiring rule: no actively toggling signal on a wake channel.
6. **Comparators** are push-pull TLV703x-Q1; open-drain parts power up "high".
7. **IGN1_CMP** is a TLV7031-Q1 on QST tapping IN33: 6.1 V rising / 5.1 V falling, held low until QST is up.
8. **FREQ:** 6 channels (IN01–04, IN33–34) on FREQ1–6. Brake NO/NC go on FREQ1/2 (direct GPIO rule).
9. **Divider:** one fixed 1:8 divider. There is no switchable range; a 35 V fault gives 4.38 V at the ADC.
10. **Serial-latch chain:** 33 × SN74HCS595-Q1 (31 on V_UC, 2 on QST).
    - SRCLR clears only the shift register, so the safe state comes from OE high plus pull-downs: 47 kΩ on the input enables, 100 kΩ on every PROFET DEN/DSEL.
11. **SAN wake:** a 47 kΩ pull-up from QST through a diode, then a 1 MΩ / 10 nF filter, instead of 10 kΩ to 5 V. This protects QST from a battery short.
12. **Third sensor supply:** not fitted in Rev A; the connector contact is reserved.
13. **Pages:** 8 cluster pages ("Inputs 01-08" … "Inputs 57-64", A1 sheets, one ADS7038 + 8 channels + 3 latches each) + "Input control and wake".
    - **About 1,737 parts and about 70–80 cm²**, against the spec's 26–38 cm² estimate. The board outline grows.

**Decisions — parked current.**
- The cab-zone target is re-baselined from ≤ 150 µA to **≤ 350 µA typical at 25 °C**, measured on the bench.
- The datasheet tally (typical) is:

  | Item | Typical | Max |
  |---|---|---|
  | TLF35584 standby | 75 µA | 120 µA |
  | TC397 standby | — | 130 µA |
  | 3 × TCAN1463 sleep | 54 µA | 90 µA |
  | Inputs | 9 µA | 30 µA |
  | Load power | about 29 µA | |
  | LTC4380 | 8 µA | |
  | Battery monitors | about 23 µA | |
  | Miscellaneous | about 10 µA | |
  | **Total** | **≈ 260–340 µA** | |

  150 µA isn't reachable with this PMIC and these CAN transceivers.
- **Battery monitors** VBAT_F/VBAT2_F go from 100k/10k + 10 nF to 1M/100k + 100 nF on **both** boards. That saves about 230 µA per board; the swaps are value-only on the same footprints.
  - On the gateway, every part keeps its unique ID, so this joins the PCB1 ECO list.

**Open.**
- Confirm the SN74HCS86-Q1's AEC-Q100 grade wording.
- Verify the thin-film and GCM capacitor datasheets at sourcing.
- MIL and EBCM lamp inputs need harness-side lamp-equivalent loads.
- Confirm the seat-belt and P/N taps tolerate the 114 kΩ input load.

---

## ADR-050: Zone Controller Connector Set (Cab Role); H-MTD Part Confirmed

**Date**: 2026-12-08
**Status**: Accepted. Hardware picks within ADR-018 (TE AS family, no paralleled contacts) and ADR-035 (connectors sized to their circuits); the owner delegates part choices.
**Drawn**: zone "Connectors" page, silverado-platform `hardware/zone/gen/gen_connectors.py` (17 parts, 0 netlist mismatches). Library parts: `gen/gen_conn_library.py`.

**Why the spec's connector plan changed.**
- TE's standard AS layouts mix contact sizes only in **14-97** (4 × #16 + 8 × #20) and **20-39** (37 × #20 + 2 × #16). The spec's "two mixed-contact shells (#16 / #20 / #22D)" is not a standard part.
- The spec's 100-way signal insert (22-35) would carry 21 more contacts than the board has circuits for, against the ADR-035 sizing rule.

**Connector set (cab role).**

| Ref | Part | Insert | Gender | Carries |
|---|---|---|---|---|
| J801–J803 | Würth 7461098 M6 studs (ADR-048) | — | — | BANK_A_IN, BANK_B_IN, PGND |
| J900 | AS210-98PB | 10-98: 6 × #20 | pin | A VBAT_IN, B GND, C spare, D GND, E VBAT2_IN, F WAKE_IN (the gateway's J500 contacts) |
| J901 | Rosenberger E6S147-40MT5-A | H-MTD | plug | 1000BASE-T1: 1/2 MDI pair, 3–6 outer contact → GND |
| J910–J913 | AS208-98PN | 8-98: 3 × #20 | pin | CAN1 (Body) IN/OUT, CAN2 (Chassis/Safety) IN/OUT |
| J920 | AS214-97SN | 14-97 | socket | #16 C/G/L/M: HS01–HS04 (H tier); #20: HS05–HS12 (M tier) |
| J921 | AS216-26SN | 16-26: 26 × #20 | socket | HS13, HS14 (M); RUN_EN, PT_WAKE, CRANK_EN, TC_EN, HS21–HS32 (L); LS1–LS8 |
| J922 | AS216-26SD | 16-26: 26 × #20 | socket | LED ports 1–6 (feed, GND, OSP_H, OSP_L); b, c spare |
| J930 | AS220-35SN | 20-35: 79 × #22D | socket | IN01–IN64; QT1, QT2 and their returns; SAN_WAKE_IN + reference; CAN3 H/L/reference; contact 74 reserved for the third sensor supply (ADR-049 decision 12) with 75 its return; 4 signal grounds |

1. **Sizing (ADR-035).** The 38 output circuits not on the LED connector fill 14-97 + 16-26 exactly (12 + 26). Signals: 69 circuits + 10 returns/reserve = 79. LED ports: 24 circuits on the smallest #20 insert that holds them (2 spare). Power: 6-way with 1 spare, as the gateway.
2. **Contact sizes.** H tier on #16 (20 A). M tier on #20 (7.5 A, the BTS7008 channel's nominal rating): **firmware rule: I²t caps each M channel at 7.5 A continuous.** L tier and low-side on #20, above the spec's #22D. Signals on #22D (5 A).
3. **LED ports.** Four contacts per port; H and L on adjacent contacts. The "second 12 V/GND pair" for the dash and rear ports is dropped: one feed on two contacts is a paralleled contact (ADR-018), and a #20 carries the 4 A dash feed alone. Ports: 1 dash = HS15, 2 rear cab = HS16, 3 HVAC = HS33, 4 console = HS34, 5 overhead = HS35, 6 footwells = HS36.
4. **Gender.** Sockets wherever the zone supplies current (outputs, LED feeds, sensor 5 V); pins where the harness does (J900) and on the CAN ports (identical chain cables).
5. **WAKE_IN** reuses the gateway's verified input (audit R14 TVS): 100 nF/100 V, 10 kΩ pulse-proof, SMF26A-HM3-18, BAV70-Q into WAKE_OR, 100 k / 10 k + 10 nF → WAKE_IN_MON. This closes the zone's last single-pin net.
6. **Footprints.** MIL-STD-1560C coordinates (`hardware/connectors/as_insert_arrangements.json`, now with 14-97, 16-26 and 20-35); socket inserts mirrored in X because the receptacle stands on the board with its mating face up. **Orientation check:** the API's +Y is up on screen; the gateway's TE_AS208-98PN_PCB shows the key at 12 o'clock, A upper right, C upper left and B at the bottom, matching the standard's pin face. New footprints TE_AS214-97S_PCB, TE_AS216-26S_PCB, TE_AS220-35S_PCB; devices TE AS210-98PB, TE AS214-97SN, TE AS216-26SN, TE AS216-26SD, TE AS220-35SN. The shell-16 rear-body diameter (silk only) is estimated at 23.77 mm.
7. **Keyways.** TE's catalogue gives 5 keyways (N, A, B, C, D), 3 on shell 8; ARCHITECTURE.md listed six (corrected). Plan, by insert:

   | Insert | Gateway | Zone cab | Zone front | Zone rear | Zone roof |
   |---|---|---|---|---|---|
   | 10-98 | A | B | C | D | N |
   | 14-97 | — | N | A | B | C |
   | 16-26 outputs B | — | N | A | B | C |
   | 16-26 LED ports | — | D | not fitted | not fitted | not fitted |
   | 20-35 | — | N | A | B | C |

   All five 10-98 and all five 16-26 keyways are then used: other modules pick other inserts for their power and I/O.
8. **H-MTD part confirmed (closes audit N5/R17).** Rosenberger's data sheet E6S147-40MT5-Y (preliminary, rev 300, 2020-11-23; found through Sourcengine) gives a flanged straight PCB plug, −40…+125 °C, IPX7M/IPX9, coding A standard. The audit had tried the "-A" PDF path; Rosenberger publishes data sheets under the generic "-Y" name. The part is not in the public catalogue, so it is ordered on request. Every catalogued sealed H-MTD PCB plug (E6S14A single, E6S14B double, E6S14M hybrid) is −40…+105 °C; E6S14A-40MT5-A stays the fallback on the same PCB pattern.

**Open.**
- TE drawings: does an alternate keyway rotate the insert (ARCHITECTURE.md C6)? Shell-16 rear-body diameter.
- TE: confirm AS214-97SN, AS216-26SN/SD, AS220-35SN and AS210-98PB are orderable PCB (AS2) variants, with stock.
- Rosenberger: quote for E6S147-40MT5-A; read RN_143-01 (pinning) and MB_879 (panel piercing).

---

## ADR-051: Re-Audit of the Post-Audit Zone Pages — Fixes, CAN Keying by Segment Group, Crank Lines Kept

**Date**: 2026-12-08
**Status**: Accepted. Owner: crank lines "Keep as is"; CAN keying "Key by segment group (Recommended)". The hardware fixes are within delegated part choices.
**Record**: silverado-platform `hardware/audit-2026-12-08/` (README = merged findings and dispositions; `levels.md`, `pins.md`, `review.md`, `visual.md`).

**Scope.**
- About 1,850 zone parts drawn after the ADR-047 audit: Load power, the eight input pages, Input control and wake, and Connectors.
- A visual pass over every page of both boards.
- Three independent reviewers; Claude checked every fault and risk against the primary source.

**Result.**
- No wrong pin.
- Three faults, all fixed:
  1. **The SAN had no power while parked.** It was fed from a BANK_A PROFET.
     - Now SAN_FEED: BANK_B → F901 2 A (0452002.MRL) → J922 b, with GND on c.
     - A PROFET held on would draw 3–4 mA of ground current, ten times the zone's parked budget.
  2. **V_UC carried 113.5 µF against the TLF35584 47 µF maximum.** The nine 10 µF input-page bulks are now 1 µF, for 32.5 µF in total.
  3. **QT1/QT2 reach J930 but had 16 V capacitors.** Now 50 V / 100 V parts.

**Owner decisions.**
1. **Crank lines: keep as is.** CRANK_EN neighbours PT_WAKE and TC_EN on J921 and shares a dual PROFET with TC_EN. PBM-PT's hardware AND with the ECM crank command (X1:27) and P/N stays the backstop. A contact fault can defeat only the authentication leg.
2. **CAN ports keyed by segment group** (amends ARCHITECTURE.md §4.3, "universal" ports):
   - Body = N;
   - Chassis/Safety = A;
   - all other segments (GM powertrain, Infotainment, ADAS, Diagnostic) = B.
   - IN and OUT of one segment stay identical, so daisy chains still go in any order.
   - **Zone:** J910/J911 AS208-98PN (Body), J912/J913 AS208-98PA (Chassis/Safety).
   - **Gateway ports become fixed per segment:**
     - J510 Body (N), J511 GM powertrain (B), J512 Infotainment (B), J513 spare (B);
     - J520 Chassis/Safety (A), J521 ADAS (B), J522 Diagnostic (B), J523 spare (B).
     - Body and Chassis/Safety sit on different transceiver/power banks.

**Hardware fixes** (details and evidence in the audit README):
- **Tracker supervisors:**
  - TPS3700 ladders re-centred: UV 143k/13.3k, OV 124k/10.0k;
  - a second 10 µF on RES_5V;
  - trackers fed from VS_TLF with 2.2 µF inputs.
- **Bank protection:**
  - load-side bank TVS now unidirectional (Bourns SM8S24A-Q);
  - BANK_A OV 25.8–27.8 V (R810 23.2k);
  - D805 13 V, C812 100 V, D806 Schottky on the LM74930 VS, CVS 2.2 µF;
  - automotive-grade NTCs (NCU15XH103F6SRC).
- **Wake:**
  - WAKE_IN moved off J900's centre contact to C (F spare). On the zone it is now edge-triggered (comparator + XOR edge detector into IN_WAKE), so a stuck WAKE_IN wakes once. The gateway's J500 gets the same contact move.
  - XOR edge delay 100k/100 nF (was 1M/10 nF; HCS86 leakage).
- **Standby-domain robustness:**
  - QST supervisor U69 (TPS3840DL44-Q1) pulls the run latch's POR low whenever QST < 4.4 V, so a back-fed QST can't hold the latch (ADR-047 D4). POR_N goes to U12.
  - BANK_A_EN moved from T13 to the '595 chain; WB_RCLK pull-down 4.7k.
  - RTC→ENA inverter is now a P-MOSFET on both boards, saving 50 µA parked; R13 removed.
- **Inputs:**
  - FREQ channels gate Q_ISO from V_UC, so the brake path no longer depends on VREF_ADC;
  - IN33's pull-up path not fitted (IGN1 qualifier);
  - D9010 rotated.
- **Test points:** TP901–TP920.

**Rules added** (firmware, harness, layout; full list in `specs/zone-firmware-rules.md`):
- **Inputs:**
  - mask stuck-at-battery wake channels with WB = 0;
  - brake NO on IN01 and NC on IN34;
  - no battery-fed SW_HI input next to QT1/QT2, SAN, CAN3, START or IGN1;
  - START off IN03.
- **Bank and output protection:**
  - shed load on per-channel IS / I²t, not on LM74930 FLT;
  - IMON is ±(10 A + 12 %);
  - H tier I²t ≤ 20 A;
  - M tier ≤ 7.5 A.
- **Other firmware:**
  - EMGSTOP stays off port B (K19);
  - a stuck OSP port goes to STB.
- **Hardware:** no more capacitance on VREF_5V.

**Open.**
- **Bench tests:**
  - wake-pin leakage at temperature;
  - ESD2CAN36 snapback holding voltage;
  - ISO pulse 1 on BANK_A;
  - TC397 standby current, which absorbs QST back-feed.
- **Before PCB layout:**
  - the C_ISCP de-glitch footprint (TI §7.3.6);
  - PGND stud derating;
  - bank-FET thermal model;
  - ADC cluster placement.
- **Stock check at the order:** BZX84J-C13, SM8S24A-Q, ERA-3AEB1243V, TPS3840DL44-Q1.

---

## ADR-052: PBM Rev A Architecture — TC397, a Supply-Free ECM Follow Path, Reading the ECM Directly, a Dual-Fed Engine Bank

**Date**: 2026-12-08
**Status**: Accepted. Owner decisions:
- MCU "TC397 + TLF35584 (Recommended)";
- read the ECM directly: "We need to read the ECM, that's where a ton of information comes from for the gauges and that's what the temp should come from for the fans";
- "search the internet to see how people in the tuner community has turned on fans" (findings in item 7).

Everything else is a delegated part or circuit choice, reviewed independently (spec §14: 4 faults and 5 risks found in revision 1, all fixed in revision 2).
**Spec**: silverado-platform `specs/pbm.md` (revision 2).
**Amends**:
- ADR-019 (its S32K3 MCU);
- ADR-029 (PBM-PT listens on GM's bus, receive-only);
- ADR-031 (the comparator sense stage; FAN2's bank);
- the zone's ignition-switch feed (obs-controls §4.2; zone L-tier "ignition-switch sense feed" now spare);
- ARCHITECTURE §4.1 and §7.1.

**Decision.**
1. **MCU: TC397XX + TLF35584**, as the gateway and zone. The zone's Power, MCU and Comms pages are reused.
2. **Supply-free follow path.**
   - Each ECM relay-command line (X1:40, X1:53, X1:28, X1:27, X1:14) ends in a coil emulator. The light load is fitted; the coil-equivalent footprint is fitted only if the bench shows ON-state checking.
   - A detector powered by the bank or by the command itself drives the switch inputs directly. Thresholds hold down to a 4.5 V cold crank.
   - **The PBM-PT's own MCU and logic supply are not needed to start or run the engine.**
3. **Self-holding RUN:** RUN = RUN_EN ∨ (KEY_IGN1 ∧ RUN).
   - **The key holds a RUN the zone set; it never sets one.** A running engine survives a zone failure, and a defeated cylinder or a jumper on the key wire can't power the ECM (VTD is off in the E78).
   - **The OBS ignition switch is fed from PBM-PT channel A4** (always-on), so this limp-home doesn't die with the zone.
   - P11 drives circuit 5985 from RUN through a diode, as GM fed it from the key.
4. **MCU authority is set in hardware.**
   - The PT build has the MCU-on resistors not fitted.
   - Cuts go through OVR ∧ SS1 (two series NMOS), void while the TLF35584 says the MCU is unhealthy.
   - Exceptions with their own hardware paths:
     - after-run;
     - one prime pulse of ≤ 3 s per RUN rising edge, SS1-gated;
     - SPI control of the always-on tier while parked.
5. **Fire-risk channels switched twice (ADR-005):**
   - **Fuel pump:** X4 = (F28 ∨ PRIME) ∧ RUN, in series with X4b = RUN.
   - **Starter:** X5 = F27 ∧ CRANK_EN ∧ PN (EN/UVLO = CRANK_EN), in series with X5b = CRANK_EN.
   - Each is a separate TPS12112-Q1 driver. No single shorted FET or stuck logic output runs the pump or cranks.
6. **Banks:**
   - **BANK_A:** one feed, LM74930-Q1, EN = RUN ∨ after-run. Carries FAN1 and the A/C clutch.
   - **BANK_B (engine):** two feeds (about 150 A each on 2 AWG), each with an LM74700-Q1, OR'ed. Carries FAN2.
7. **Fans read the ECM.**
   - **Temperature source:** the ECM's coolant temperature from **CAN3, a hardware receive-only tap on GM's bus** (fitted, on J914). TXD is tied recessive and the MCU TX pin is unconnected; no termination; a stub of ≤ 0.3 m near the ECM.
   - The gateway's copy is the cross-check. ECT2 is the independent backup and the hardware 100 % override (about 113 °C).
   - Fan power follows RUN, with FAN2 staggered.
   - **ECM fan pin:**
     - GM SI shows none on the L96 (X1:58 absent; X1:17 and X1:41–42 "not available").
     - The HP Tuners community: the 2011+ 2500-truck E78 runs fans from the scan tool but not from ECT/A/C pressure; experienced tuners call e-fans on the E78 not possible.
     - One unverified 2025 claim used X1:41 with a mail-in custom calibration its author calls dangerous.
     - So the fans don't depend on it. F_FAN1/F_FAN2 follow inputs are reserved (wire once). Firmware rule: no unverified E78 operating system.
8. **Switch tiers:**
   - **X:** 6 × TPS12112-Q1 + external FET, ≥ 40 A, M6 studs, EN/UVLO off when parked. Auto-retry, except the starter (latch-off, reset every crank). Single-FET dV/dt or precharge for inrush.
   - **P:** 16 × BTS70020-1ESP.
   - **A:** 3 × TPS2HCS10A-Q1 (ECM BATT, DLC, TCM BATT parallel pair, KEY_FEED, spare), ≤ 5 A per channel at 105 °C.
     - **LHI = RUN ∨ ¬(AON_OK ∧ TAKEN):** ON in hardware while RUN, at power-up, or if AON_5V sags (a supervisor raises LHI before VDD is lost; per-device VDD hold-up).
     - ~22 µA low-power mode per device while parked.
   - **LS:** 4 × BTF3080EJ.
9. **CAN:**
   - Body (N) and Chassis/Safety (A) IN/OUT pairs;
   - J914 GM tap (B group);
   - no Ethernet.
10. **Connectors** use inserts no zone or gateway uses: J900 AS208-35 (6 × #22D), J920 AS222-21 (21 × #16), J930 AS218-35 (66 × #22D). PT keyway N, AUX keyway A. Feeds on M8 studs, X outputs on M6.
11. **EasyEDA:** project "Silverado PBM Rev A" created (uuid 23128e51…), 13 pages planned.

**Consequences.**
- **Firmware rules:** spec §12 (11 rules).
- **The zone's L-tier "ignition-switch sense feed" becomes spare.** The zone still reads ACC/RUN/START as SW_HI inputs.
- **Open:**
  - **Bench:** load currents and inrush; relay coil resistance; the ECM's ON-state check; keep-alive currents; the E78 fan driver; 5985 loss behaviour.
  - **Fan model** and the ECT2 location.
  - **Stock check:** TPS2HCS10A-Q1, TPS12112-Q1, AS222-21, AS208-35, AS218-35, M8 REDCUBE.
  - **X-tier thermal model.**
  - **Module IDs (E7).**
  - **Battery-side fuses.**

## ADR-053: A Fifth Zone Controller (Same Design) for the Cab and Front Overflow

**Date:** 2026-12-08
**Status:** Accepted (owner: "Yes go A")

**Context.** The harness work built a circuit register for both trucks plus every new and end-state circuit (silverado-platform `harness/manual/data/disposition.csv`, 1,620 rows). From it came a module interface list (`module_interfaces.csv`, 1,863 conductor rows). Against the end-state load list the zone channel budget is:
- cab role: about 39 general high-side outputs needed, 26 on the board, and all 64 inputs used;
- front role: about 39 needed, 26 on the board;
- rear role: fits with about 1 free;
- roof role: exactly full.

**Options.**
- A: build the existing zone controller a fifth time.
- B: design a smaller output-expansion board.
- C: enlarge the zone controller, which would rework the drawn 2,687-part design and enlarge all copies.

**Decision.** A.
- A fifth zone controller, built from the same design and the same build process, takes the cab and front overflow and adds 64 inputs.
- Like the others it mounts in the cab, wherever it fits (owner placement rule).
- It joins the existing CAN chains. No new gateway CAN port is needed, but it uses one gateway Ethernet link (the planned switch gives 13 against 12 + 1 needed).

**Consequences.**
- **Firmware:** zone roles become cab, front, rear, roof and aux. The aux role takes the cab and front loads chosen in the module interface list.
- **Keying (resolved 2026-12-08, owner):**
  - aux zone J920 and J930 take keyway D;
  - J900 and J921 share the roof zone's keyways (N and C), under the new ARCHITECTURE §7.1 rule: identical pinouts, on modules whose harnesses cannot reach each other;
  - J922 (LED ports) is not fitted on the aux zone.
- **Keying (original note):** the zones and gateway already use all five keyways of 10-98 (J900/J500) and 16-26 (J921/J922). A fifth role needs either a sixth keying scheme or an accepted duplicate:
  - for J900, identical power/wake pinouts make a cross-mate electrically benign;
  - for J921, use a different insert or give the LED-port connector up on the aux role.
  This is resolved in ARCHITECTURE §7.1 (open decision C6).
- **Ethernet:** the gateway's planned switch is exactly full afterwards. Revisit port count in the gateway rework.

## ADR-054: The Donor Engine Harness Is the 2016 K2XX HD Design; the 2016 Engine Harness Manual Is the Build Document

**Date:** 2026-12-12
**Status:** Accepted. Owner: "...this harness is out of a 2016..." and, on the plug check, "Yes 48 way grey". On the old data: "Make sure you gut any of the old/wrong data out of our libraries", answered "Replace as I rebuild".

**Context.** The engine, 6L90 and NQF transfer case come from a 2011 2500HD (VIN decode), and the swap plan was first built from the 2011 GM data. The engine harness on the floor (label GM 84036092) has a 48-way gray X115 to the body and a black ECM X1 with a blue insert: the 2015–2019 K2XX HD design, not the 2011 one (40-way X109).

**Decision.**
1. **Harness-side data comes from 2016** (local `specs/powertrain-swap/gm-reference/hd-2016/`). The 2011 data is used only for the engine, transmission and transfer case parts themselves. Every 2016 harness plug is checked against the 2011 part it mates with (manual EH-D0: five differ, the throttle body Q38, upstream O2s B52C/B52E, MAF B75C, CMP B23 and A/C clutch Q2; the owner has not yet reported whether they plug on).
2. **The build document is the 2016 engine harness manual:** silverado-platform `harness/manual/gen/build_engine_2016_local.py`, local edition with GM pictures (git-ignored), with phone PDF extracts.
3. **Junctions** on the harness: X2 (underhood block), X115, X116, X125, X111, X158, X170/X171, X159.
4. The 2011-based Section 8E and `harness-pare-down.md` are superseded. 2011 harness-side text is replaced as the 2016 rebuild lands; the raw 2011 wiring pages are deleted once the 2016 data is verified (git keeps the history).

**Consequences.**
- The ECM to buy follows the harness (ADR-058).
- Docs aligned 2026-12-13: silverado-platform `specs/powertrain-swap/README.md`, `harness/README.md` §7a, `ARCHITECTURE.md` A7, `obs/obs-1998.md` notes.
- Open (owner): delete or keep the published "Section 8E Engine Harness" artifact, which still carries the 2011 data.

## ADR-055: X2 Comes Off; Its Wires Go Into a Standalone Fuse/Relay Block on the Bench; the Truck-Side Home Is Open

**Date:** 2026-12-12
**Status:** Accepted for the bench. Owner: "x2 is not staying intact. I need the manual to doscribe how to deal with each wire in our new stand alone fuse/relay block". Earlier (2026-12-11): "this is getting too over complicated. I just want to be able to bench test evrything the cheapest and easiest way possible". **Amended 2026-12-21: loose relays for testing; PBM-PT is the end state** (below).

**Context.** The engine harness plugs into the 2016 underhood fuse block X50A through the 58-way teal X2, and that block did not come with the donor. Owner rules (2026-12-10): engine harness only; no connector changes except the relay bank and power and ground connectors or fuse holders; secondary O2 sensors out; "I prefr it to work closer to the donor speck for powr distribution than th obs spec".

**Decision (bench).**
1. The X2 plug comes off. Each X2 wire is released from the plug (not cut) and taken to its point on an aftermarket relay/fuse block, under the relay-bank exception (manual BT-5).
2. The block carries GM's five powertrain relays (KR73, KR75, KR27, KR23A, KR29) with GM's fuse names and ratings, plus RLY COIL 5 A, MISC IGN 10 A and WAKE 2 A. Joined pairs H2+K3, J4+K5, G3+H3, G5+H5; option wires capped.
3. A battery with a charger and a 100 A main fuse feeds the bench (manual BT-1 to BT-8).

**Amended 2026-12-21 (owner): loose relays for testing, then the solid-state board.** Owner: "the end goal was always to build a solid state board to run all the functions that would be going through the Eaton relay panel, that being said I don't want to spend all that money on the Eaton panel when I can just do the same with stand alone relays. It'll be ugly but for testing I don't care".
- **On the bench** (manual BT-4): five inline fuses and the four relays the ECM drives, each lighting an LED. The key switch does R1's job. Sized for what it drives, not for the truck (owner: "You've oversized a lot of this").
- **For first runs in the truck** (manual EH-F26): five loose mini ISO relays and three 6-way fuse blocks on a boxed board, in GM's layout and ratings.
- The Eaton RFRM 15401-2-0-1-0A picked on 2026-12-19 is dropped on cost.
- **End state:** PBM-PT (ADR-031/052). That closes this ADR's open question of where these relays and fuses live in the truck.
- **Not used:** the 1998 underhood block (decision E6, 2026-12-10). It has only 3 of the 5 relay sockets, and its mini-fuse terminals and bus bars are no longer sold. EH-B1 keeps its mapping for reference.
- **First tests use cheap amazon.ca parts** (owner, 2026-12-21: "I'm just gonna buy cheap shit off of Amazon.ca for these first tests. We can refine it after it's proven"): a relay kit with pre-wired sockets.
- **Before the truck:** relays with a 680 Ω coil resistor, 12 AWG socket leads and the MIDI main and starter fuses. The ECM switches four of the five coils directly, and the resistor limits each coil's switch-off spike.
- **One disconnect.** In the truck, every feed on the board sits behind the 100 A main fuse.
- **Pairs.** H2 + K3, J4 + K5 and G5 + H5 still share a fuse. G3 stands alone: H3 left with EVAP (2026-12-15), and the option wires come out instead of being capped.
- **Bonus.** Each circuit has its own loose wire, so each can be clamp-metered. PBM-PT's channels are sized from those readings.

## ADR-056: Brake Input: the 2016 Pedal Sensor B22 Replaces the 1998 Switch, Fitted at the Dial-In

**Date:** 2026-12-12, amended 2026-12-13
**Status:** Accepted. Owner, 2026-12-12: "I don't think we would be able to mount both the orginal obs switch AND the 2016 switch so we will have to use the 2016 switch for both the 12v and the can signals." Owner, 2026-12-13: "This break switch and pedal work is all dial in work after the engine is in the truck and it's running. We will bench test the can messages to make sure we can do it but this is an after project."

**Context.** The 2016 E78 takes two brake signals:
- the wire 6311 (X115-4 → X1-33, 12 V = applied);
- the BCM's CAN brake status, 0x0F1.

Either one drops cruise. Without the frame P0703 sets (no MIL, cruise off); if the two disagree for 2 s, P0572/P0573 set. The ECM also reads the pedal sensor's channel 2 itself (X115-7/8/9 → X3-38/22/58; P057B-D are Type A). GM's 2016 design makes both signals from one sensor, B22 (GM SI 4200616, 2683301, 3282480).

**Decision.**
1. **The sensor.** The 2016 brake pedal position sensor B22 goes on the 1998 pedal: best match GM 13564167, alternate 23102531; confirm at a parts counter. Channel 2 goes straight to the ECM, as GM wired it.
2. **Channel 1 to the cab zone.** It drives:
   - 6311, push-pull;
   - the stop lamps (circuit 17);
   - the 1998 ABS input (420);
   - the shift interlock (1135), if it stays.
3. **The CAN frame.** The gateway sends 0x0F1 with real pedal travel (research report "K2XX GMLAN brake status frame"). On a sensor fault the frame is sent marked invalid (ADR-029 amendment, 2026-12-12).
4. **Sequencing: dial-in work after the engine runs in the truck.** Until then:
   - the 1998 switch stays (stop lamps, ABS 420, interlock 1135);
   - its stoplamp output (circuit 17) feeds X115-4;
   - P057B-D are off in the tune, and P0703 is accepted.
   The bench uses a 10 kΩ pot on X115-7/8/9 and proves the 0x0F1 frame only.
5. **At the dial-in:**
   - first choice: move the sensor onto the 1998 pedal;
   - fallback: the whole 2016 pedal assembly (it would touch ADR-030).

**Consequences.**
- Manual pages: EH-F19, EH-F20, EH-F0, BT-6, BT-9.
- Superseded by this ADR:
  - silverado-platform `ARCHITECTURE.md` B6. The no-bus brake-lamp path can no longer rely on a switch contact; a hardware comparator path from the sensor is proposed and still open.
  - `obs/obs-1998.md` §4.3, "Do not tap circuit 17 … add a dedicated switch".

## ADR-057: A/C: the 1998 HT6 Compressor Stays; the ECM Runs the Clutch From a CAN Request Built From the 1998 Switches

**Date:** 2026-12-13
**Status:** Accepted. Owner: "The 98 compressor is the plan", after asking for A/C research "just as in-depth as we did on the breaking circuit". The CAN request is the research report's option A. It is bench-gated under ADR-029 rule 6.

**Context.**
- **The 2016 E78.** It grounds the A/C clutch relay (X1-53 → KR29) only on a CAN A/C request (0x1F1 byte 1), which came from the HVAC module through the BCM. It adds idle air before engaging and cuts the clutch at full throttle and on high pressure.
- **The 1998 system.** A fixed-displacement HT6 with an orifice tube (CCOT): a cycling switch (603), a high-pressure cutout in series with the request (66 in, 762 out) and a secondary high-pressure switch (604).
- **No wired request.** No tune option on these ECMs takes one.

**Decision.**
1. **Compressor.** Keep the HT6 and the 1998 orifice-tube system. A variable-displacement compressor is not needed, so the 2016 compressor solenoid wires (Q46) are capped.
2. **The request.** The cab zone reads 66, 762, 603 and 604. The gateway sends 0x1F1 byte 1:
   - 0x12 = engage: the driver wants A/C and the cycling switch is closed;
   - 0x0A = disengage;
   - 0x02 = disengage immediately: a pressure trip, a bad input or stale data.
   0x1F1 is never silenced except on a gateway or zone-link fault, because it also carries power mode. 0x4E9 compressor type 0x20 is a candidate.
3. **Hardware.**
   - The 2016 B1 pressure sensor stays and needs a port on the 1998 high side.
   - A new clutch diode replaces D104, which leaves with the 1998 engine harness.
   - The HT6 mounts on the L96 with the owner's ICT Billet bracket 551127-3 (owner, 2026-12-10).
4. **Fallbacks:**
   - B: hold the request at engage, with the switches in series in the clutch feed;
   - C: the zone drives the clutch itself.

**Consequences.**
- Manual pages: EH-F18, EH-F21, BT-9. Updated: `obs/obs-1998.md` §5. Research report "K2XX GMLAN air conditioning request".
- Open:
  - the 0x1F1 byte 0 power-mode value;
  - whether the E78 acts on a non-GM sender (decided on the bench);
  - the B1 part number and its port;
  - the clutch hook-up: an adapter jumper or a splice to the 1998 pigtail (owner's call).

## ADR-058: ECM: the E78 Service ECM GM 12692200; E38 + Tap-N-Cruise Only as the Fallback

**Date:** 2026-12-10, part number 2026-12-12
**Status:** Accepted. Owner, 2026-12-10: "I dont have a lot of faith for the transmission controllerr working with the e38 and that makes menervous to build all this to potntially hav it flop. I want to know if w can build 0ne controller to do everything we are talking about for th e78 to work."

**Context.**
- **E38 report (2026-12-10).** "E38 versus E78 for L96 swap" put the E38 ahead on fans, cruise, boost and community support.
- **The owner's concern.** The owner distrusts the E38 with the 2011 TCM (T43).
- **Follow-up report.** "GMLAN body module messages for E78" concluded: floor-test the E78 first, and keep E38 + Tap-N-Cruise only for the case where cruise can't be proven.
- **The harness (2026-12-12).** It is 2016 (ADR-054). Its ECM is GM 12692200, the E78 service ECM for 2012–2016 HD 6.0; 12692201 is 2017 and later.

**Decision.**
- Buy GM 12692200. It comes blank.
- Choose the VIN and calibration after the manual's EH-D0 plug check, because the calibration must match the engine's sensors.
- In HP Tuners, turn theft deterrent (VATS) off.
- E38 + Tap-N-Cruise stays the documented fallback, only if the E78 bench cannot prove cruise.

**Ordered 2026-12-13** (owner, Amazon.ca, arriving 2026-12-17 to 19).
- GM lists 12692200 for 2012-2016 only, so the donor's 2011 VIN probably won't program it.
- The VIN comes from a 2012-2016 HD 6.0/6L90/NQF (manual EH-0A item 8).
- The one SPS2 credit covers one VIN, so the ECM and TCM are programmed together (SPS's K20/K71 pair, GM SI 2039745).

**Consequences.**
- **ECM and TCM software years.** The pairing is checked on the bench (manual BT-8): both answer, with no U0100 in the TCM and no U0101 in the ECM.
  - With a 2012-2014 VIN, the 2011 TCM's software is the same generation.
  - With a 2015-2016 VIN, the TCM is reprogrammed to 2016 with the ECM (manual EH-F22; owner question 2026-12-13).
- **Cam and heads.** The owner plans a performance cam and heads (2026-12-10). That probably means a cam-phaser delete (a tune change; the phaser plug on X159 goes unused), and the E78's idle tables are limited for a big cam. These are tuning notes, not wiring.

## ADR-059: Brake System: the 2019–2021 Silverado 1500 ZF IBC (Brake Module K160) With the Owner's 2019 Calipers

**Date:** 2026-12-20
**Status:** Accepted. Owner, 2026-12-20: "I am going to use that ebooster for my truck as I have the 4 piston calipers out of a 2019", then, after the feasibility estimate: "Put this on the plan".

**Context.**
- **The earlier rule.** The harness carries every circuit of the 2015–2019 2500HD brake control system as a superset, with the system chosen later (owner, 2026-12-08; silverado-platform harness README §7a, disposition register §6).
- **The unit.** GM's 2019-on Silverado/Sierra 1500 uses ZF's Integrated Brake Control (IBC): an electro-hydraulic one-box that replaces the vacuum booster and its pump, with ABS and stability control in the same module. GM's 2019 end views call the module K160 Brake System Control Module; its fuse tables call it K17 Electronic Brake Control Module.
- **The plug** (GM 2019 Silverado 1500 Electrical Body Builder Manual, pp. 7-620/7-621, end view 4162046). 46-way gray, sealed, OEM 33222138, service 19333026:
  - battery on 14 (fuse F24UA "EBOOST 1", 60 A) and 46 (F8UD, 60 A); ground on 1 and 30; all four 6 mm²;
  - ignition on 9 (439) and wake on 27 (5985): the same circuits as the E78's;
  - HS GMLAN 1 on 41/42 and 25/26; the chassis expansion bus (HS GMLAN 2) on 17/33, which this module gateways;
  - LIN 31 on 23 (B80 park brake switch) and LIN 33 on 35 (S76 trailer brake switch);
  - four 2-wire active wheel speed sensors, two park brake actuators, the trailer brake module, the fluid level switch and two lining wear sensors.
- **Era.** 2019–2021 trucks are Global A, and openpilot's public GM definitions (powertrain and chassis) cover the 2020–21 trucks. 2022-on trucks use Global B with encrypted messages.
- **Fallback.** On an IBC fault the system reverts to manual push-through: high pedal effort, a low pedal and no assist.
- **Estimate** (2026-12-20; judgment, not data):
  - brake assist standalone: about 80 %;
  - ABS as well: about 60 %, depending on the wheel speed sensor hardware;
  - stability control as well: about 25 %, since it needs a steering angle sensor;
  - our system reading the module: about 90 %; keeping it fault-free: about 60 %.

**Decision.**
1. **The brake system is the ZF IBC with its K160 module, from a 2019–2021 Silverado/Sierra 1500** (never 2022-on), with the owner's 2019 calipers. It replaces the "superset, choose later" rule.
2. **Targets, in order:** brake assist, then ABS. Stability and traction control are a later project.
3. **Bench first.** The module goes on the comms bench before anything is fitted: power, ignition, wake and the ECM bus. Then its codes are read. Its lost-communication codes define the gateway's frame list.
4. **Our system.** The gateway decodes the module from openpilot's public GM Global A definitions, checked against our own capture of a 2019–2021 1500's bus. It sends what the module expects and passes the module's wheel speeds and brake state to the platform. The module's chassis bus gets its own gateway segment.
5. **Safety is built in:**
   - dedicated, protected feeds;
   - the module's fault lamp on our dash;
   - a push-through stop test in the bench plan.

**Consequences.**
- **Harness.** The 2015–2019 2500HD brake superset rows get reworked for the IBC:
  - two 60 A feeds (6 mm²) and two 6 mm² grounds;
  - the 46-way plug;
  - the wheel speed sensors;
  - the chassis bus to the gateway.
- **Hardware.**
  - ABS needs four 2-wire active wheel speed sensors. The 1998 hubs and rear axle don't have them.
  - The rear park brake is either the 2019 electric actuators (pins 2/3 and 12/13, with the B80 switch) or the 1998 mechanical brake.
- **Service.** The IBC's fill and bleed is a scan-tool routine: GM SI, or a bidirectional scan tool that supports it.
- **Open:**
  - the module's GM part number and the donor's RPO list;
  - the IBC's mounting, pushrod and pedal ratio on the 1998 firewall;
    - The pedal (owner, 2026-12-22): "As long as it has the same bolt pattern for the master cylinder we've decided on". So the brake pedal comes from the eBoost truck, not the 2016 HD. GM 86279482 is listed for the 2020 Silverado 1500 with its pedal sensor (GM Parts Direct). It is set on the unit's own studs before the firewall is drilled, and its sensor is checked against the 2016 ECM's 0.25 to 4.75 V.
  - how ADR-056's B22 pedal-sensor plan fits, since the 2019 truck also carries a B22 sensor (end view on p. 7-297).
    - Answered 2026-12-20: B22 stays. The IBC doesn't use it (no pedal pins; it senses the pedal inside the unit).
    - The 2016 ECM reads channel 2 directly and wants 0x0F1 and 6311, and the stop lamps must not depend on the brake module.
    - GM kept B22 on the 2019 IBC truck too: brake apply to the BCM, brake position to the ECM.
    - Channel 1's 1998 ABS input (420) ends when the IBC replaces the 1998 ABS.
    - The IBC's own pedal data (openpilot lists 0x0F1 from the brake module) becomes a cross-check, on its own segment.
  - a capture of a 2019–2021 1500's bus (OBD pins 6/14 and 12/13);
  - the steering angle that stability control needs: the 2019–2021 1500 electric rack (K43) is a candidate, benched after the eBoost (TODO, 2026-12-20).
- **Pinout sheet:** silverado-platform `harness/manual/out-local/brake-module-2019-1500-local.pdf` (local edition).

---

## ADR-060: Transfer Case Module (TCCM): the Processor Is an NXP S32K142, Sized to the Module

**Date**: 2026-12-24
**Status**: Accepted. Audited and approved by the owner on 2026-12-24. Nothing drawn or ordered yet.
**Amends**: ADR-040 (its MCU line: "smaller AURIX or S32K3").

**Context.** The bench rig shifted the donor transfer case from the 1998 buttons 56 times out of 56 (2026-12-24). Asked whether a board can be built now, Claude proposed the TC397 because its page was already drawn. The owner:
- "For this module I want the chip sized appropriately for the functions of the transfercase control module. Not some default."
- On 100 to 144-pin candidates: "I think those chips are still way too big for this particular module."
- "As long as it's a quality manufacturer, works in the temperature range and works for this modules functions I would say those are the things that matter here."

**Decision.**
1. **NXP S32K142, 64 pins, FS32K142HAT0MLHT.** Automotive (AEC-Q100, −40 to +125 °C), C$13.33, 839 at DigiKey.ca on 2026-12-24.
2. **Why it fits:** 50 signals on 58 pins (48 since the switch became our own board, ADR-061), checked pin by pin; two CAN controllers (ours, and GM's); its own EEPROM for the position; the rig's whole program takes about 6 % of its flash.
3. **Why not smaller:** the next size down has one CAN controller, and like for like (64 pins, 125 °C) it costs the same.
4. **Supply chip: NXP UJA1169A** (5 V, watchdog, key wake, fail output, one CAN transceiver) instead of the TLF35584.
5. **It works alone.** It hears Neutral and speed from GM's network itself, so it needs no other board. It may send one message there, the range (ADR-029, amended 2026-12-24).

6. **One box, two leads** (owner, same evening): "all the things our bench rig does but in one nice neat package ... with one lead to the switch and another to the main harness".
   - Switch lead: 9 wires (7 since ADR-061), to the 1998 switch plug. Main lead: 19 wires, 8 of them at a new plug on the engine harness (X115 broke on 2026-12-15 and is no longer made) and 2 teed off GM's network at X115A.
   - The switch's 12 V is a small protected output of the module, and its backlight is the truck's own dimmer wire, straight through the box on a self-resetting protector (replaced by addressable lights, ADR-061). Both were missing from the first pin plan; the owner's question about the backlight found them. This amends ADR-040, which left the backlight to the cab zone's LED boards.
   - The future lockers, pencilled in on this module, need another home.
7. **All solid state** (owner, same evening): "make sure everything in this module is solid state". No relay, no moving part, no blow fuse in the box. One fuse stays at the battery end of the feed, to protect the wire: the truck's own T-CASE fuse, 20 A.
8. **Sizes from GM's own circuits** (owner, 2026-12-25: "we can just match the stock circuits"). Claude had asked for four more readings; GM's drawings settle all of them (build spec section 6). So no bench test holds the board any more: what is left on the bench is for the program.
   - One wire is added, the brown park lamp feed. With it the lamps can't mistake a dash dimmed all the way down for "lights off", which the gray dimmer wire alone may not tell apart.

**What it gives up:** a second core that checks the first. In its place: the supply chip's watchdog; a motor driver that any reset switches off in hardware; a hardware timer that lets the motor run only within 80 s of a button press; and the case's own detent.

**Audited the same evening** (owner: "with a fine toothed comb ... elegance and functionality ... the best we can design"): two independent reviews, simulator runs and data sheets. What changed:
- **Motor driver:** two Infineon BTN9990LV half-bridges, the automotive version of the bench rig's driver. Confirmed 2026-12-25: 9.1 A at most while shifting, 18.2 A for the instant it starts; the chip trips at 75 A or more.
- **Encoder:** both edges counted in an interrupt, as on the bench. The processor's own pulse-and-direction mode drifts.
- **Power entry** (surge, reverse battery, bulk capacitor) is on this board. The old plan took it from the zones.
- **The supply chip's watchdog is off from the factory** and must be switched on at first power-up.
- **TC_EN is dropped** (ADR-040): the key wire does the same job, and later the gatekeeper feeds that wire.
- **No brake or Accessory rule:** the module has no such wires, and GM asked for neither on this case.
- **The case first, then the front axle, every time.** A cam pushes the 4HI collar directly, so the encoder proves it is in. Only a spring pulls it out, so 2HI is proven by the axle's own switch, and 4LO and Neutral by shaft speeds.
- *(Changed 2026-12-26, ADR-062: a computer may shift it too, like a scan tool.)* **The buttons are the only way in.** The hardware motor timer needs a finger on a button, so no screen or network message can ask for a shift.
- **Functions** were picked from a study of the best factory systems (audit section 4). Nothing on the list needs a bigger chip or another wire.
- **Decided by the owner the same night** ("This looks good. I think your recommendation are solid."): the module sends its one range message on GM's network after its bench test (ADR-029, amended); one chime when Park may not hold the truck; a way out of 4LO if GM's network dies; 2-Low not now; no lockers. The schematic and PCB have the go, after the remaining bench tests.

**Build from:** silverado-platform `specs/tccm-module.md`. Audit: `hardware/tccm/audit-2026-12-24.md`. Pins and wires: `hardware/tccm/`.

---

## ADR-061: The 4WD Switch Is Our Own Board, the First Piece of the Addressable Cab Lighting

**Date**: 2026-12-26 (owner's decisions 2026-12-25)
**Status**: Accepted and drawn. In the owner's PCBWay cart since 2026-12-26, not paid; nothing measured on hardware yet. Items 6 and 7 (service cable with a push button) replaced by ADR-062.
**Amends**: ADR-060 (switch lead, lamps, backlight, how a press is read).

**Context.** The owner: "I think if we just make a custom 4x4 switch pcb with high end parts, then we can have the switch be the first in the truck to run the upgraded lighting package." "Run an audit to make sure this is the best way to do this." Then: "just build the damn board." On the weighting: spares are our own boards, so fitting a stock switch counts for nothing; failures are weighed by how likely they are; no single switch type for the whole truck.

**Decision.**
1. **No processor in the switch.** Four independent reviews; Claude's own idea of a "smart" switch lost. A spare is plug and go.
2. **Buttons with two opposite contacts** (RAFI MICON 5 SAFETY), each on its own wire to the module. A press counts only when both contacts change; the wire carries a share of the 12 V (0.38 at rest, 0.55 pressed), so a broken contact, a cut wire and a chafed wire each show as what they are.
3. **Six addressable lights** (OSIRE E3731i, ADR-036), one under each window and one under each name, run by the module over a twisted pair with a transceiver at each end: the same link as the cab zone's LED ports. Dark means "I don't know", never a wrong range.
4. **Same outline, buttons and plug as the aftermarket three-button switch.** The truck's original stays closed until the engine swap; if its inside differs, a second version brings the factory look.
5. **Hole J of the plug stays open, and the light half has its own fuse** (independent review of the finished board, 2026-12-26). In the truck's old switch plug J is the live dash light feed, so a ground there would have shorted it if somebody ever plugged our switch in. The switch belongs on our own module only.
6. **In the module:** three lamp outputs, three lamp readings and the backlight protector go; a second transceiver and a reading of the switch's feed come. 48 signals, 10 pins free. Switch lead 7 wires. A 4-way service plug is added.
7. **The computer as a backup** (owner: "hook up the computer to switch the range in a pinch"): the computer picks the range, a push button in the service cable starts the motor's timer. So the case still never moves without a finger on a button.

**Gaps in the 2026-12-24 plan that the audit found, now fixed in the build spec:** the motor's timer is 80 s, with no new push after 60 s; a press counts when you let go or after 1 s; the wanted light blinks while a 10 s hold counts; the park lamp wire wakes the module, so the names light with the rest of the dash; the names keep a faint glow; every flash starts lit; 2HI and 4LO have the same colour of wire and get marked.

**Tools.** Drawn in KiCad 10, from one Python file, because EasyEDA was logged out on the PC; EasyEDA can import it. The module's board can go either way. Ordered in a snap-off frame, because JLC's better assembly line (240 °C, not 255) takes boards from 70 x 70 mm.

**Build from:** silverado-platform `hardware/switch4wd/board/README.md`: order files, assembly, tests, limits for the software. Why: `hardware/switch4wd/audit-2026-12-25.md`.

---
## ADR-062: The Transfer Case Module's Board and Case: Two Plugs Out of the Edge, Bought Sockets, USB-C Inside

**Date**: 2026-12-26; bought sockets, two plugs instead of three and the screwed cover 2026-12-27
**Status**: Accepted and drawn. In the owner's PCBWay cart, not paid; nothing measured on hardware yet.
**Amends**: ADR-060 (plugs, case, how a laptop gets in, "the buttons are the only way in"), ADR-061 items 6 and 7 (no service plug, no push button).

**Context.** The owner: "Yes keep going on the module." "You have to build a case for the module too so JLC can print it out." A first version had the plugs standing on the lid: "The plugs should be facing the other way (out of the edge, not the face)." On mounting: "Screws, adhesives, zip ties, push fasteners. These are all commonly used by oem for interior module mounting, that should suffice for more of our interior stuff." On the service plug: "is there a cleaner way to do it like a usb-c that you need to open the case to access? ... Can we hide it in the case to make the case cleaner?" On the power plugs: "Are we able to have a four pin plug the both the battery feed and motor wires run through?" With the order: "I want you to get everything into a cart, whether it is in pcb way, wherever we can get the case printed", "I only want one complete board for each and only one of each 3d printed component". And with that order in the cart, on 2026-12-27: "Between the 10 way or the 14 way could we drop one of the other plugs? So we would have power plus other wires running through that one plug and then one more plug for whatever's left?"

**Decision.**
1. **A plain box, two printed parts** (plain black nylon: SLS PA12, dyed): a tray and a cover, 120 x 96 x 23 mm with the flanges, 31 high over the plugs. **Four M3 screws from above, one in each corner, into brass inserts in the tray** (owner: "I want the lid to be held on with screws but no nuts, so either blind holes that a screw cuts its own threads in or an incert"). Inserts, because the cover comes off for the laptop, and a thread cut into nylon wears.
2. **Two plugs out of the front edge** (owner, 2026-12-27), one Molex family (Stac64):
   - **TRUCK**, 14 ways (socket 34773-0140, plug 34969-0140): motor, ground and battery on four big contacts of 30 A, in the order of GM's own 1998 plug, and on ten small ones what goes to the transfer case, the front axle and the ECM.
   - **DASH**, 16 ways (socket 34691-0160, plug 34729-0160): the 4WD switch, key, dimmer, road speed, our network and GM's.
   - **No wire to the park lamps** (owner, 2026-12-27: "I feel like I don't like that, it seems off to me. Isn't this just running off our lighting system design?"). It was a stopgap from ADR-060, so that a dash dimmed all the way down isn't read as "lights off". Now "lights on, and how bright" comes from our own lighting system over our network. Until that exists the switch follows the dash dimmer; at 0 V it stands at one middle brightness. Hole 9 stays empty, its input is a spare.
   - Nothing can be exchanged: the sockets have different widths, and feed, ground and motor share one plug. With TRUCK off, the module is dead and the case stays where it is.
   - **Motor and small wires in one plug** (owner: "is there any risk of electrical interference with the other wires?"): by calculation about 2 mV inside the plug and 0.25 V along 3 m of harness, on encoder lines that swing 3.5 V. The motor's two wires are twisted, every small pin of TRUCK has its filter right behind it, and the networks and the road speed, which can't be filtered like that, run in DASH. The bench test for it: build spec, section 8.
   - How it got here: first two like 2-way plugs, BATTERY and MOTOR; an independent review showed that mixing them up would have latched the first input stage and run the motor. Then one four-way for both, GM's own of the 1998 Auto 4WD trucks (Aptiv 12052856), beside MAIN and SWITCH. Then the owner asked for a power plug from the family of the other two, and whether it could save one of them.
3. **The sockets are the plug maker's own, soldered to the board.** First the owner wanted "the female side of the connectors ... printed right into the case". The printed locks came out at 60 to 90 N by calculation, where the makers ask 110. The owner doubted the plastic ("I don't think the locks are actually that brittle with a harder material") and then asked the better question: "Are there off the shelf sockets for the other two plugs we can just solder on?" There are, 30 % glass-filled, C$4 to 7 each. Molex leaves a slot behind the shroud for the wall of a case; our cover's front wall drops into it, so a push or a pull at the plugs goes into the case instead of the solder joints.
   - The first pictures showed the sockets as plain boxes. The owner: "Your 3d rendering of the connectors looks way off", and then "You can download them" for Molex's own 3D models. Laid into the case, the real sockets showed what the boxes had hidden: each stands on two feet, 11.4 mm long, of which the board gave only 1.7 a place to stand. So the board has a tongue of 64 x 10 mm under the two sockets, as Molex's drawing shows it ("flush mounting"). `check_fit.py` holds the makers' models against print files and board on every build.
4. **The battery comes in through an ideal diode** (LM74700-Q1 and one N-channel transistor): current gets in, never out. Battery or jump leads reversed: nothing.
5. **Mounting like a factory interior module:** holes for trim screws or push fasteners, slots for zip ties, a flat underside for tape. No bolts, no separate bracket. This is the rule for our interior modules from now on.
6. **No service plug outside; a USB-C port inside,** at the back edge, on the laptop's own 5 V behind an automotive isolator, so the motor's current can't find a second ground through a laptop on a charger. The laptop's copper stands on its own island, 1 mm from everything else on all four layers. Our own network runs through DASH, so once a computer sits on that network the box stays shut.
7. **A computer can do everything, like a scan tool.** Claude had put a push button beside the port, so that no shift could start without a finger. The owner: "Why do we need the push button. The computer should be able to call the range and shift without an additional button push when the computer is hooked up", "just like how a scan tool can call all these functions in newer vehicles. It makes diagnostics easier." The button is gone. The hardware timer stays, against a hung program: a computer's request opens it through a small charge pump that needs 10 kHz for about 10 ms, so a stuck pin does nothing. Build spec, section 10.
8. **Neutral has two witnesses.** The module learned lever position and road speed only over GM's network, and those messages haven't been seen live from this ECM and transmission computer yet. Asked for blind spots before the order, Claude proposed the transmission's own Park/Neutral wire (1786, 0 V in Park and Neutral, about 12 V in gear). The owner: "Put in the wire. If we can't get it from the CAN we will have the wire as a backup." It is TRUCK 4, tapped at the ECM through 100 kohm in the splice, so no short on our wire can let the engine crank in gear.
9. **Road speed can come by wire too,** DASH 10, as the same kind of backup: GM's papers don't agree whether the speed on its network comes from the case or from the transmission's own shaft, and only the first proves 4LO and a standstill in Neutral. The source is the ECM's own speed output, X1-50, or the sensor behind the case. The wire goes in only if the bench shows that it is needed.
10. **The motor's current runs through the box,** as in GM's own modules (1998: relays inside it, GM SI 1594216; 2011: transistors, GM SI 1912756).
11. **Programs over USB-C or our network, never over GM's:** two copies in memory, only with the truck stopped, only complete and signed ones.
12. **No sounder in it** (ADR-063).
13. **PCBWay builds it completely:** board, every part, all the soldering, the printed case, the inserts. Green board, because black costs the strips between the processor's pins; 1 oz copper inside too, because the inner layers carry the motor's current. One finished module first (owner: "only order one of each until we are sure they actually work"). JLC's files stay in the folder.

**No plug between two pieces of harness** (owner, 2026-12-27: "I want you to remove all bulkhead plugs and any plug that isn't going directly to a component ... We don't know how the harness will be laid out in the truck yet so there is no sense in ordering bulkhead connectors or anything like that until we do"). Claude had picked an 8-way plug for the firewall and written it into the papers as decided; the owner first met it in the cart. It is out, with every other plug that doesn't go straight onto a part. What stays: the module's two, the 4WD switch's, the ones on the transfer case (motor, speed sensor) and the front axle actuator's. The wire list (silverado-platform `hardware/tccm/leads.csv`) names the hole at each part. Where the harness is split, and where feed, ground, key, dimmer and GM's network are picked up, comes with the layout in the truck.

**Outside the -40 to +125 °C rule (ADR-014), accepted by the owner ("Yes that's okay"):** both sockets (to +105, tin because the plugs' terminals are tin), the bench LED (to +100), the laptop port (to +85, used only with the cover off). All of them sit in the cab.

**Reviews.** Eight of the version with three plugs, then seven at once of this one, each on one field, and a second look by six at the corrected files (silverado-platform `hardware/tccm/reviews/`, start with `v7-summary.md`). All of them: it can be paid. What would have hurt, all dealt with: battery copper between TRUCK's pins that in a short inside the box might have burned before the truck's 20 A fuse opened (now on two layers); the encoder's pulse and direction wires touching, with which the bench program would have run from 2HI through Neutral into 4LO and said 2HI, and a loose pulse wire, whose silence looks like blocked teeth (two rules for the program; the bench program has its own version of both since 2026-12-27); eleven wires in 20 AWG, too much copper for the terminals at their far ends (22 AWG now); two like power plugs that could be exchanged, a printed lock that would never have latched, a speed input that went deaf above 76 km/h, a cover screw whose head could not go in, two sockets with almost no board to stand on.

**Tools.** Everything comes out of Python and Node scripts in one folder: schematic, placement (simulated annealing), routing (the gateway's router), case (Blender, headless), order files. Each has a check that plants mistakes and has to find them. KiCad's own checks have the last word.

**Build from:** silverado-platform `hardware/tccm/board/README.md`: order, assembly, tests, harness parts, rules for the program.

---

## ADR-063: The HMI Owns the Truck's Audio: Music, Calls, Chimes, Volume; No Sounders in the Modules

**Date**: 2026-12-26
**Status**: Accepted (owner). Built with the HMI; its parts are open.
**Amends**: ADR-060 (the transfer case module had its own sounder), zone-controller.md 3.1 (the cab zone had a chime output).

**Context.** The transfer case module was drawn with a small ceramic sounder. The owner: "the Chime should not come from this module, it should come from a central module like the gateway so it can be used for other chimes too." Then: "We could probably just use the stereo speakers and route a bridge for chimes since the stereo runs over toslink." Then, closing it: the chime "is part of a bigger function that will have to go through the HMI and that's hands free calling and other features that will need to interact with the music and the audio volume and other things." GM does the same: on these trucks the chimes come out of the radio, asked for over the data line (GM 1670462). The HMI itself is built from scratch: "we are not using the jetson for the head unit". The amplifiers are JL Audio's VXi series: one VX800/8i for the speakers, two VX600/1i for the two subs, behind JL's VXi-HUB (the owner has all of it).

**Decision.**
1. **One place for all sound: the HMI.** It mixes music, hands-free calls, chimes and later features, turns the music down for them, and owns the volume. No other board has audio parts, the gateway neither.
2. **No module has a sounder of its own.** A module that needs a sound asks for it with one message: which sound, how often, how urgent. The most urgent one plays.
3. **One digital line out:** optical, to JL's hub, which repeats it for the three amplifiers unaltered and in step. No RCAs (owner: "I'm not running any RCA's"). The hub gets its power from the amplifiers, so the HMI has to switch them on before a call or a chime.
4. **Until the HMI exists there is no sound.** The transfer case module's lights carry the warning alone: 2HI and 4LO take turns while the case is in Neutral.

**Consequences.** The transfer case module loses the sounder, four parts, one processor pin and the vent in its case. The cab zone's chime output becomes a spare. The HMI is built without the Jetson (platform ARCHITECTURE E5), so where the raw log and the AI decoding run is open again (D7, E1).

**To settle in the HMI's design:** warnings such as low oil pressure, or a transfer case in Neutral while the lever is in Park, should also sound while the HMI's big computer starts or hangs; a small audio processor with its own control would do it. **To measure:** how fast the amplifiers wake, and whether they mute when the signal restarts. Their optical input takes up to 24 bit / 192 kHz.
