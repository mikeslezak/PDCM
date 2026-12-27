# PDCM — Claude Code Instructions

## What This Is
> **2026-12-04 — the PDCM becomes a zone controller (ADR-025).** It is now one design built 3 times (cab master/gatekeeper, front, rear; roof later), each with about 24 outputs on an **Infineon AURIX TC397XX** (TC397XX256F300SBDKXUMA2, ADR-027). All zones mount in the cab. Rev B (described below) is archived and was not fabbed. The vehicle-wide architecture lives in silverado-platform `ARCHITECTURE.md`: the central gateway is the first module, with 6 CAN segments and an "overkill everything" rule. The rest of this file describes Rev B until it is rewritten for the zone controller.

Full solid-state Power Distribution & Control Module for a 1998 Chevy Silverado custom electronics platform. 46 smart high-side switch channels (Infineon PROFET+2, ADR-016) + 1 DRV8876-Q1 H-bridge = 47 switched outputs. Mount-anywhere: −40 to +125 °C (ADR-014). Per-channel current sensing, software overcurrent protection, 4-tier load shedding. Push-button start with BLE phone-as-key authentication (ADR-013).

Vehicle gatekeeper — manages full power lifecycle (DEEP_SLEEP → LISTENING → AUTHENTICATED → ACCESSORY → RUN → CRANKING), BLE proximity auth, module wake/sleep orchestration. Passive executor for engine decisions (never controls ignition timing, fuel, etc.).

## Architecture
- **Environmental**: −40 to +125 °C ambient, cold crank to 4.5 V, 18 V sustained, load dump. AEC-Q100/Q101/Q200 parts only (ADR-014). No parts on hand — everything purchased to spec.
- **Output topology**: High-side — GPIO → Infineon PROFET+2 smart switch (IN/DEN/DSEL) → load → chassis GND (ADR-016)
- **Current sensing**: PROFET IS pin → direct ADC (no shunts, no INA180)
- **Logic supply**: TPS55165-Q1 5 V buck-boost (holds through crank) → single +5V logic rail (S32K358 VDD_HV_A/B, VREFH via ferrite). S32K358 V15 from its on-chip SMPS controller (PMV48XPA + PMEG3020EPA + 4.7 µH). No 3.3 V rail.
- **Switch inputs**: All direct GPIO (no port expanders)
- **Safety**: 3-layer protection (upstream fuse + silicon overcurrent/overtemp + firmware diagnostics; redundant switching on fire-risk channels)
- **46+1 channels**: 24 switched + 3 enable + 19 sub-loads + 1 H-bridge (DRV8876-Q1)
- **Zero mechanical relays**
- **BLE auth**: Separate cab-mounted Key Node (TI CC2744R7-Q1) on CAN FD + wake line; CMAC-authenticated CAN frames (ADR-015)
- **Vehicle state**: 7-state power lifecycle managed by VehicleState module (ADR-013)

## MCU
- **NXP S32K358** (dual CM7 @ 240MHz, AEC-Q100 Grade 1, lockstep, 6× CAN FD, HDQFP-172)
- Building directly on S32K358 from day one — no Teensy prototype phase (ADR-009)
- 172 pins = enough for all 46 outputs + 15 switch inputs + all ADC, no external I/O expanders
- **HAL**: `firmware/hal/` abstracts MCU-specific code. Firmware modules are platform-independent.
- Build: CMake + NXP S32 Design Studio + RTD SDK
- Debug: PEmicro or Lauterbach JTAG

## Platform Submodule
This repo includes `silverado-platform` as a git submodule at `firmware/platform/`. Single source of truth for:
- Vehicle bus CAN IDs (`can/VehicleCAN.h`)
- Shared message structs (`can/VehicleMessages.h`)
- Vehicle-wide types (`types/VehicleTypes.h`)
- Module IDs (`types/ModuleIDs.h`)

**Never duplicate CAN IDs or shared types** — always reference the platform headers.

## Module Identity
- **Module ID**: `0x10`
- **CAN Range**: `0x350–0x36F`
- **Heartbeat**: `0x36F` @ 500ms

## CAN Contract
### Publishes (15 messages)
| ID | Message | Rate |
|----|---------|------|
| 0x350 | Switch States | 100ms |
| 0x351 | Light State | 100ms |
| 0x352 | Power State | 500ms |
| 0x353 | Cruise Button | on-event |
| 0x354 | A/C State | 500ms |
| 0x355 | 4WD State | 500ms |
| 0x356 | Brake State | 50ms |
| 0x357 | Faults | 1000ms |
| 0x358 | Vehicle State | on-change |
| 0x359 | Battery Status | 5000ms |
| 0x35A | Deep Sleep Cmd | on-demand |
| 0x35B | Lock Command | on-demand |
| 0x35C | Auth/HMI Trigger | on-demand |
| 0x35D | Config Update | on-demand |
| 0x36F | Heartbeat | 500ms |

### Consumes (10 messages)
| ID | Source | Message |
|----|--------|---------|
| 0x310 | ECM | Drive Mode |
| 0x31F | ECM | Heartbeat |
| 0x360 | ECM | Fan Command |
| 0x361 | HMI | Light Command |
| 0x362 | HMI | 4WD Command |
| 0x363 | ECM | Relay Command |
| 0x415 | HMI | Shutdown ACK |
| 0x416 | HMI | HMI Power State |
| 0x417 | HMI | PIN Auth |
| TBD | DDM | NFC Auth + Door Status |

## Firmware Module Layout
```
firmware/
├── hal/
│   ├── HAL.h                  (platform abstraction interface)
│   ├── s32k358/S32KHAL.cpp    (NXP RTD SDK — primary target)
│   └── teensy/TeensyHAL.cpp   (Arduino + FlexCAN_T4 — reference only)
├── shared/
│   ├── PDCMConfig.h           (pin maps, ADC config, constants)
│   └── PDCMTypes.h            (enums, structs, timing)
├── src/
│   ├── main.cpp               (init + scheduler)
│   ├── GateDriver.h/.cpp      (PROFET+2 IN/DEN/DSEL control — all direct GPIO)
│   ├── CurrentSense.h/.cpp    (PROFET IS-pin current sense — direct ADC)
│   ├── HBridge.h/.cpp         (DRV8876-Q1 4WD motor)
│   ├── SwitchInput.h/.cpp     (switch reading + debounce — direct GPIO)
│   ├── BrakeMonitor.h/.cpp    (dual brake + BOP)
│   ├── BatteryMonitor.h/.cpp  (voltage monitoring)
│   ├── LightController.h/.cpp (headlights, turns, fade, welcome/goodbye)
│   ├── PowerManager.h/.cpp    (fuel pump, A/C, horn, wiper, blower, heaters)
│   ├── FanController.h/.cpp   (PWM fans + CAN timeout failsafe)
│   ├── FourWDController.h/.cpp(NP246 state machine)
│   ├── VehicleState.h/.cpp    (7-state power lifecycle + BLE auth — ADR-013)
│   ├── FaultManager.h/.cpp    (per-channel + system faults)
│   ├── LoadShedder.h/.cpp     (4-tier voltage shedding)
│   └── CANManager.h/.cpp      (15 published + 10 consumed messages)
└── platform/                  (silverado-platform submodule)
```

## Engineering Rules
- No hacky shit. No workarounds. No "just for now" code.
- CAN FD everywhere — 1 Mbps arb / 8 Mbps data.
- All CAN structs packed, little-endian.
- PDCM is a passive executor — never make engine decisions.
- Brake switches on DIRECT GPIO — never behind SPI/I2C.
- Brake state at 50ms rate — safety-critical path for BOP.
- Document decisions in DECISIONS.md (ADR-001 through ADR-063).

## Environment
- Firmware: C++ (bare-metal, NXP RTD SDK)
- Build: CMake + NXP S32 Design Studio
- Debug: JTAG (PEmicro or Lauterbach)
- CAN: S32K358 native FlexCAN FD (no external library)
- H-bridge: TI DRV8876-Q1 (4WD encoder motor)
- Output switches: Infineon PROFET+2 12 V smart high-side (e.g. BTS7002-1EPP, BTS7008-2EPA) — per-load mapping TBD
- BLE: separate Key Node, TI CC2744R7-Q1, on CAN FD (phone-as-key, ADR-015)
- Logic supply: TPS55165-Q1 buck-boost → single +5V rail (no LDO); S32K358 V15 via on-chip SMPS
- No SPI peripherals (no MCP23S17, no CD74HC4067 — S32K358 has enough pins)

## Dependencies
- **Required**: ECM (fan commands, relay commands, heartbeat)
- **Required**: DDM (door unlock/lock actuation, NFC auth, door ajar)
- **Required**: Key Node (BLE phone-as-key, CAN FD + wake line — ADR-015)
- **Optional**: HMI (lighting/4WD commands, PIN auth backup), PDM (passenger door), TCU (transfer case feedback)

## Governing principles (owner, 2026-12-06)
Every Silverado build follows the governing principles in silverado-platform `CLAUDE.md`:
- overkill design to the gateway standard;
- top-of-the-line, automotive-grade parts with no downgrades;
- wire once;
- connectors sized to the end-state circuits;
- all modules in the cab;
- the same build process for every board;
- keep improving value, function and novelty until the single combined order.

## Session Protocol
**Start**:
1. Read CLAUDE.md → DECISIONS.md → TODO.md (including the Owner ideas backlog) → SESSION_HANDOFF.md.
2. Ask what we're working on.
3. While working, run a **value review**: for each module in play, look for improvements, added value, functionality and novelty, and propose them.

**End**:
1. Update TODO.md (and the ideas backlog), SESSION_HANDOFF.md, DECISIONS.md, and CLAUDE.md if needed.
2. Note what the value review found.
3. Commit with a meaningful message.

## Current Phase
**Phase 2 — Firmware Architecture** (complete)
**Phase 3 — Hardware Design (S32K358)** (complete — KiCad schematic, PCB layout, pin allocation, ERC pass)
**Phase 3b — EasyEDA Pro build of Rev B** (complete, then archived): 12 layers (ADR-024), all 105 MCU nets routed, full DRC empty. Superseded by ADR-025 before fab.
**Phase 4 — Zone controller** (current): MCU chosen, Infineon AURIX TC397XX (ADR-027). No eval kit: the central gateway board is the first hardware and is built before the zone controllers.
- Gateway schematic: EasyEDA "Silverado Gateway Rev A", script-built from silverado-platform `hardware/gateway/`. All six pages are done and netlist-verified (2026-12-06). The design-audit fixes were applied 2026-12-07 (ADR-047): 429 parts, 0 mismatches, every part ID kept.
- Its connectors and dual battery feed are in ADR-028, resized by ADR-035: AS210-98PA keyway A power/wake connector (6 × #20), H-MTD Ethernet, 8 × AS208-98PN CAN ports (3 × #20: CAN_H, CAN_L, GND).
- Gateway PCB (2026-12-06): 8 layers (ADR-034), fully routed by our own router (`tools/easyeda_router/`), GND pours + stitching, EasyEDA DRC 0 errors / 0 ratlines, saved in PCB1. PCB1 predates the audit fixes. It stays out of sync until the Ethernet switch rework, so no fab outputs come from it.
- Gateway silkscreen clean; JLC sourcing checked (24 lines from authorized distributors, no downgrades: silverado-platform `hardware/gateway/sourcing.md`).
- Next: design the other drivetrain-critical modules (cab zone controller → PBM-PT → pedal sensor → cluster). All boards are ordered at once; gateway fab outputs wait for that order.
- Cab zone controller (ADR-046): EasyEDA "Silverado Zone Controller Rev A", script-built from silverado-platform `hardware/zone/` with the gateway builder. **All 20 pages are drawn and netlist-verified, re-audit fixes applied (ADR-051)** (2,687 parts, 0 mismatches, 2026-12-08): Power, Load power (ADR-048 bank protection), MCU, Comms, Ethernet (gigabit), Outputs 1–3, Low-side and lines, Inputs 01-08 … 57-64 + Input control and wake (ADR-049), LED ports, Connectors (ADR-050: TE AS 10-98 / 14-97 / 16-26 ×2 / 20-35 + 4 CAN ports + H-MTD). ADR-051 bench and pre-layout items are open.
- PBM (ADR-052, 2026-12-08): hardware spec silverado-platform `specs/pbm.md`, revision 2 after an independent review.
  - The fans read the ECM's coolant temperature directly, through a receive-only GM tap (owner).
  - Self-holding RUN: the key holds, never sets.
  - The starter and pump are switched twice.
  - MCU TC397 + TLF35584 (owner).
  - A supply-free ECM follow path: the PBM-PT's MCU is not needed to start or run the engine.
  - A dual-fed engine bank.
  - Tiers: X (TPS12112-Q1 + external FETs), P (BTS70020-1ESP), A (TPS2HCS10A-Q1, always-on with a µA low-power mode).
  - EasyEDA project "Silverado PBM Rev A": 10 pages drawn and netlist-verified (Power, Load power, ECM interface, Outputs P1–P16, X tier 1–4, Always-on: 1,043 parts, 0 mismatches, 2026-12-08).
  - Next: Fans and sensors, Inputs, Comms and Connectors pages, then MCU pin allocation and a four-way audit.
- Transfer case module (ADR-060, ADR-062, 2026-12-26): NXP S32K142 (64 pins), all solid state. **Board and printed case are drawn, checked and reviewed, and in the owner's PCBWay cart (one finished module):** silverado-platform `hardware/tccm/board/README.md`. Paying is the owner's.
  - 90 x 72 mm with a tongue under the sockets, 4 layers; plain printed case, cover on four screws in brass inserts. Two plugs out of the front edge (Molex Stac64, owner 2026-12-27): TRUCK (battery, motor, transfer case, axle, ECM) and DASH (switch, key, dimmer, networks). USB-C inside; a computer may shift it like a scan tool.
  - What it does: silverado-platform `specs/tccm-module.md`. Pins, wires, parts in the cart, checker, audit, reviews: `hardware/tccm/`.
  - Bought are only plugs that go straight onto a part. No bulkhead or other harness-to-harness plug until the harness is laid out in the truck (owner, 2026-12-27); a new connector is the owner's decision.
  - Next: its first program (needs NXP's reference manual; the programmer is in the Mouser cart).
- 4WD switch board (ADR-061, 2026-12-26): our own board, first piece of the addressable cab lighting. Drawn in KiCad by script; two finished boards are in the owner's PCBWay cart: silverado-platform `hardware/switch4wd/board/README.md`.
- Head unit / HMI (owner, 2026-12-26): built from scratch, not on the Jetson. It owns the truck's whole audio: music, hands-free calls, chimes, volume (ADR-063). No sounders in modules, no RCAs; one optical line to JL's VXi-HUB and three JL amps.
- Board orders go to PCBWay since 2026-12-26: they buy the parts by the makers' numbers, solder everything and print the cases. One finished board first, until it works.
