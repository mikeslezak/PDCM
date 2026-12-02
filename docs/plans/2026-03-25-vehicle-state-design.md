# Vehicle State Machine — Integrated Power & Security Design

**Date**: 2026-03-25
**Status**: Approved
**Covers**: ADR-013 (Vehicle Power State Machine, BLE Auth, Configurable Parameters)

## Overview

The PDCM becomes the vehicle's central gatekeeper — managing the full power lifecycle from deep sleep through cranking, handling BLE proximity authentication, coordinating module wake/sleep, and orchestrating the HeadUnit boot sequence for a seamless walk-up-and-drive experience.

This replaces the simple key-position logic currently in PowerManager with a proper state machine in a new `VehicleState` module.

## Design Goals

- **Better than OEM feel** — zero perceptible lag from approach to engine start
- **BLE phone-as-key** as primary auth, NFC card at door handle as secondary, HeadUnit PIN as tertiary
- **Rock-solid reliability** — state machine in firmware, never dependent on Linux uptime
- **Tunable UX** — all timing/threshold parameters adjustable via CAN from a PC tuning app
- **Battery protection** — cascading deep sleep with graceful module shutdown

## Power State Machine

### States

| State | S32K358 | BLE Module | HeadUnit | DDM/PDM | Description |
|-------|---------|------------|----------|---------|-------------|
| DEEP_SLEEP | STANDBY | Off | Off | Off | Battery critical. Everything dark. |
| LISTENING | STANDBY | Scanning (~15mA) | Off | Powered, idle | Normal parked state. BLE scanning for phone. |
| AUTHENTICATED | Full run | Connected | Booting/Resuming | Unlocked | Phone/NFC detected. Doors unlock, HeadUnit preemptive boot. |
| ACCESSORY | Full run | Connected | Running | Unlocked | In the truck. Screens, radio, HVAC live. |
| RUN | Full run | Connected | Running | Unlocked | Engine systems live. Fuel pump primed. |
| CRANKING | Full run | Connected | Running | Unlocked | Momentary — starter solenoid engaged. |
| SHUTDOWN | Full run | Active | Shutting down | Locking | Orchestrated shutdown with timeouts. |

### Transitions

```
DEEP_SLEEP → LISTENING
  Trigger:  Battery recovers above WAKE_VOLTAGE_MV (default 12400mV)
            (S32K358 RTC periodic wake checks voltage, or BLE module
            re-powers from a voltage supervisor IC)
  Actions:  S32K358 exits STANDBY
            BLE module powers on, begins scanning
            DDM/PDM power relays enabled

LISTENING → AUTHENTICATED
  Trigger:  BLE proximity + crypto handshake complete (ESP32-C3 asserts wake GPIO)
        OR: DDM reports valid NFC card tap (CAN message)
  Actions:  S32K358 wakes fully (<10ms from STANDBY)
            Send unlock command to DDM/PDM (0x35B)
            HeadUnit power relay ON (begin boot/SC7 resume)
            Welcome lights (LightController::WELCOME)
  Timeout:  AUTH_TIMEOUT_S (default 60s) → back to LISTENING
            (you walked past the truck, didn't get in)

AUTHENTICATED → ACCESSORY
  Trigger:  Driver door opens (door ajar from DDM)
        OR: Start button press (no brake)
  Actions:  HeadUnit splash screen trigger (0x35C)
            Accessory power, amps, cameras enabled
  Timeout:  ACC_TIMEOUT_MIN (default 30 min) → SHUTDOWN
            (prevent dead battery sitting in ACC)

ACCESSORY → RUN
  Trigger:  Start button press + brake pedal
  Actions:  Fuel pump prime (existing 2s sequence)
            All outputs enabled per normal operation
            Fan control, load shedding active

RUN → CRANKING
  Trigger:  Start button press + brake pedal (from RUN)
  Actions:  Starter solenoid ON (momentary)
            Max crank time: CRANK_MAX_S (default 10s)
            Returns to RUN on release or timeout

RUN/ACCESSORY → SHUTDOWN
  Trigger:  Start button press without brake (from RUN) — normal off
        OR: Long press from any state — emergency off
  Actions:  Send ignition-off (0x358 state=SHUTDOWN)
            HeadUnit saves state → SC7 suspend (normal) or shutdown (deep sleep)
            Wait for HMI Shutdown ACK (0x415) or SHUTDOWN_TIMEOUT_S (default 30s)
            Goodbye lights (LightController::GOODBYE)
            Lock doors (0x35B lock command to DDM/PDM)
            Disable non-essential outputs
            → LISTENING

LISTENING → DEEP_SLEEP
  Trigger:  Battery < DEEP_SLEEP_MV (default 11800mV) sustained for
            DEEP_SLEEP_HOLD_MIN (default 30 min)
  Actions:  Send deep-sleep command (0x35A) to all awake modules
            Wait for ACKs or SHUTDOWN_TIMEOUT_S
            Power off HeadUnit relay
            Power off DDM/PDM (cascade shed)
            BLE module off
            S32K358 → STANDBY mode
            Wake source: RTC periodic check (every DEEP_SLEEP_CHECK_MIN,
            default 60 min) to sample battery voltage

DEEP_SLEEP self-check:
  Trigger:  RTC wake every DEEP_SLEEP_CHECK_MIN
  Actions:  Sample battery ADC
            If voltage > WAKE_VOLTAGE_MV → transition to LISTENING
            If voltage still low → back to STANDBY immediately
```

### State Diagram

```
                    ┌──────────────────────────────────────────────────┐
                    │                                                  │
                    ▼                                                  │
              DEEP_SLEEP ──(batt recovers)──→ LISTENING               │
                    ▲                           │    ▲                 │
                    │                     BLE/NFC│    │timeout/        │
               (batt critical,                  │    │no action       │
                30 min sustained)               ▼    │                │
                    │                      AUTHENTICATED              │
                    │                           │    ▲                 │
                    │                door open/  │    │                │
                    │                btn press   │    │                │
                    │                           ▼    │                │
                    │                       ACCESSORY                 │
                    │                           │                     │
                    │                  btn+brake │                     │
                    │                           ▼                     │
                    │                          RUN ──btn+brake──→ CRANKING
                    │                           │                  │  │
                    │                           │    ┌─────────────┘  │
                    │                           │    │(returns to RUN)│
                    │                           ▼    ▼                │
                    │                       SHUTDOWN ─────────────────┘
                    │                           │
                    └───────────────────────────┘
```

## Authentication

### Hierarchy

| Priority | Method | Hardware | Location | Authorizes |
|----------|--------|----------|----------|------------|
| Primary | BLE phone proximity | ESP32-C3 on PDCM | Automatic | Unlock + Start |
| Secondary | NFC card/fob | PN532/ST25R on DDM | Door handle | Unlock + HeadUnit boot |
| Tertiary | HeadUnit PIN | Touchscreen | Dashboard | Start only (backup) |

### BLE Protocol

- ESP32-C3 connected to S32K358 via UART (115200 baud, 2 pins TX/RX + 1 GPIO wake line)
- ESP32-C3 firmware handles BLE scanning, device filtering, and crypto handshake autonomously
- Challenge-response authentication: PDCM sends nonce → phone signs with private key → PDCM verifies
- Authorized device list stored in S32K358 flash (up to 8 paired phones)
- RSSI threshold configurable for unlock distance tuning
- ESP32-C3 asserts wake GPIO HIGH when auth completes, sends device ID over UART
- S32K358 reads UART for auth details after waking

### NFC Backup Path

- NFC reader module (PN532 or ST25R) on DDM, wired to door handle area
- DDM handles NFC read, validates card UID against stored authorized list
- DDM sends CAN auth message to PDCM with card ID
- PDCM verifies and transitions to AUTHENTICATED
- Authorized NFC cards stored in DDM flash (up to 8 cards), provisioned via tuning app

### Dead Phone Sequence

```
1. Tap NFC card on driver door handle
2. DDM reads card → sends auth CAN to PDCM
3. PDCM unlocks doors, powers HeadUnit, welcome lights
4. Open door → splash screen
5. HeadUnit boots, enter PIN on touchscreen
6. PIN valid → PDCM authorizes start
7. Push button + brake → engine starts
```

## CAN Messages

### New PDCM-published (0x358–0x36E reserved range)

| ID | Name | Size | Rate | Content |
|----|------|------|------|---------|
| 0x358 | Vehicle State | 4B | on-change | Byte 0: state enum (0=DEEP_SLEEP..6=SHUTDOWN), Byte 1: auth level, Byte 2: BLE RSSI, Byte 3: flags |
| 0x359 | Battery Status | 8B | 5000ms | Bytes 0-1: voltage_mV (LE), Bytes 2-3: current_mA (LE), Bytes 4-5: deep_sleep_countdown_s (LE), Byte 6: SOC estimate %, Byte 7: flags |
| 0x35A | Deep Sleep Cmd | 2B | on-demand | Byte 0: command (0=sleep, 1=wake), Byte 1: reason |
| 0x35B | Lock Command | 2B | on-demand | Byte 0: action (0=unlock_all, 1=lock_all, 2=unlock_driver), Byte 1: reserved |
| 0x35C | Auth/HMI Trigger | 4B | on-demand | Byte 0: trigger (0=splash, 1=auth_prompt, 2=shutdown_warn), Byte 1: auth_level, Bytes 2-3: reserved |
| 0x35D | Config Update | 8B | on-demand | Byte 0: param_id, Bytes 1-4: value (LE), Bytes 5-7: reserved |

### New consumed by PDCM

| ID | Source | Name | Content |
|----|--------|------|---------|
| 0x415 | HMI | Shutdown ACK | Byte 0: state (0=suspended, 1=shutdown_complete) |
| 0x416 | HMI | HMI Power State | Byte 0: state (0=booting, 1=running, 2=suspending, 3=resuming) |
| 0x417 | HMI | PIN Auth | Byte 0: result (0=fail, 1=start_authorized), Byte 1: user_id |
| TBD | DDM | NFC Auth | Card UID hash + valid flag |
| TBD | DDM | Door Status | Door ajar, lock state, handle touch |

### Config Update Protocol (0x35D)

Any module can receive config updates over CAN using a simple param_id + value scheme.
The PC tuning app sends these via direct CAN adapter or through HeadUnit bridge.

PDCM config parameters:

| param_id | Name | Type | Default | Unit |
|----------|------|------|---------|------|
| 0x00 | AUTH_TIMEOUT_S | uint16 | 60 | seconds |
| 0x01 | ACC_TIMEOUT_MIN | uint16 | 30 | minutes |
| 0x02 | DEEP_SLEEP_MV | uint16 | 11800 | millivolts |
| 0x03 | DEEP_SLEEP_HOLD_MIN | uint16 | 30 | minutes |
| 0x04 | WAKE_VOLTAGE_MV | uint16 | 12400 | millivolts |
| 0x05 | SHUTDOWN_TIMEOUT_S | uint16 | 30 | seconds |
| 0x06 | CRANK_MAX_S | uint8 | 10 | seconds |
| 0x07 | BLE_RSSI_THRESHOLD | int8 | -70 | dBm |
| 0x08 | SPLASH_TRIGGER | uint8 | 0 | 0=door_open, 1=button |
| 0x09 | WELCOME_LIGHTS_EN | uint8 | 1 | 0=off, 1=on |
| 0x0A | GOODBYE_LIGHTS_EN | uint8 | 1 | 0=off, 1=on |
| 0x0B | DEEP_SLEEP_CHECK_MIN | uint16 | 60 | minutes |

Config stored in S32K358 flash. Survives power loss. Updated via 0x35D messages
from PC tuning app (over direct CAN or HeadUnit WiFi bridge).

## Hardware Additions to PDCM Board

| Component | Interface | Pins | Purpose |
|-----------|-----------|------|---------|
| ESP32-C3-MINI-1 | UART + 1 GPIO | 3 pins (TX, RX, WAKE) | BLE proximity scanning + crypto handshake |

The ESP32-C3 is a small module (~13x16mm) that sits on the PDCM board.
It runs its own firmware for BLE scanning and communicates auth results
to the S32K358 over UART. The WAKE GPIO line is the fast-path signal
that pulls the S32K358 out of STANDBY mode.

Power: 3.3V from PDCM's existing LDO. Draw: ~15mA scanning, ~80mA during handshake.

## Firmware Impact

### New Module: `VehicleState.h/.cpp`

Central state machine. All other modules query `VehicleState::state()` instead of
`SwitchInput::key_position()`. This is the single source of truth for "what mode
is the vehicle in."

Responsibilities:
- State machine transitions (all logic described above)
- BLE module UART communication (parse auth events from ESP32-C3)
- Config parameter storage (flash read/write)
- Config update CAN handler (0x35D)
- Deep sleep entry/exit (S32K358 STANDBY mode control)
- Shutdown orchestration (send commands, wait for ACKs, enforce timeouts)

### Modified Modules

| Module | Change |
|--------|--------|
| `PowerManager` | Remove key-position logic. Query `VehicleState::state()` for enable/disable decisions. HeadUnit enable controlled by VehicleState, not key switch. |
| `CANManager` | Add publish: 0x358, 0x359, 0x35A, 0x35B, 0x35C, 0x35D. Add consume: 0x415, 0x416, 0x417, DDM NFC/door messages. |
| `LightController` | Welcome/goodbye triggers from VehicleState transitions instead of key position edges. |
| `LoadShedder` | Add DEEP_SLEEP cascade tier: shed DDM/PDM power at critical battery. |
| `BatteryMonitor` | Add deep-sleep threshold (DEEP_SLEEP_MV) + sustained-low-voltage timer (DEEP_SLEEP_HOLD_MIN). |
| `main.cpp` | Add VehicleState to init sequence (after BatteryMonitor, before PowerManager) + scheduler. |
| `PDCMTypes.h` | Add VehicleStateEnum, AuthLevel enum, config param struct. |
| `PDCMConfig.h` | Add ESP32-C3 UART pins, wake GPIO pin. Default config values. |

### Module Dependency Order (updated)

```
Layer 0: GateDriver, CurrentSense, HBridge
Layer 1: SwitchInput, BrakeMonitor, BatteryMonitor
Layer 2: VehicleState  ← NEW (reads BatteryMonitor, SwitchInput, BLE UART, CAN auth)
Layer 3: LightController, PowerManager, FanController, FourWDController
         (all query VehicleState for enable decisions)
Layer 4: FaultManager, LoadShedder
Layer 5: CANManager
```

## UX Timeline — Normal Walk-Up-and-Drive

```
 t     Event
-30s   Phone enters BLE range, ESP32-C3 detects and begins handshake
-25s   Handshake complete, WAKE GPIO asserted
-25s   S32K358 exits STANDBY (<10ms), state → AUTHENTICATED
-25s   CAN: unlock doors (0x35B), HeadUnit relay ON, welcome lights
-24s   HeadUnit begins SC7 resume
-22s   HeadUnit UI live (SC7 case)
  0s   Driver door opens → DDM sends door ajar → state → ACCESSORY
  0s   Splash screen trigger (0x35C) → HeadUnit shows splash
  3s   Sit down, push start button + brake → state → RUN
  3s   Fuel pump primes
  5s   Push start button + brake again → CRANKING → engine starts
```

## UX Timeline — Dead Phone Backup

```
  0s   Tap NFC card on driver door handle
  0s   DDM reads NFC → CAN auth to PDCM → state → AUTHENTICATED
  0s   Doors unlock, HeadUnit powers on, welcome lights
  1s   Open door → state → ACCESSORY, splash screen
 ~60s  HeadUnit cold boot completes (worst case, not SC7)
 62s   Enter PIN on HeadUnit touchscreen
 62s   PIN valid → CAN 0x417 → PDCM authorizes start
 63s   Push button + brake → RUN → CRANKING → engine starts
```

## Tuning App Interface (future design)

The PC tuning app communicates with PDCM (and all modules) via:
- **Direct path**: USB-to-CAN adapter (e.g., PEAK PCAN-USB) → vehicle CAN FD bus
- **WiFi path**: PC → WiFi → HeadUnit Jetson → CAN FD bridge → vehicle bus

Both paths use the same CAN protocol. The tuning app sends 0x35D config
update messages and reads back current values. Config changes take effect
immediately and are persisted to flash.

The tuning app is a separate project covering all modules (ECM, TCM, PDCM, etc.),
not designed here.
