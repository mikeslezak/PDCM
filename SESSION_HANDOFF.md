# Session Handoff — PDCM

> This file is automatically updated by Claude at the end of each development session.
> Claude reads this at the start of every session to pick up where we left off.
> **Do not edit manually** unless you want to steer the next session in a specific direction.

## Last Session
- **Date**: 2026-12-02
- **Summary**: Signal routing, 104/112 MCU nets connected; everything else on the board is routed. DRC shows 0 clearance errors, and the EasyEDA document is saved. Covered today:
  - MCU power distribution.
  - All 23 PROFET clusters rebuilt with corridor reservation.
  - MCU fan-out ring with three staggered via rows.
  - J9 and U4 moved to clear the ring; the V15 SMPS switching group moved west.
  - Clean re-route pass, then an accept/reject rip-up search.
  - U1.168 GND via (the pin had no ground connection); CAN0_L restored.

  Details in ADR-021 "Signal routing". Paused for the night with a decision pending (below).

## EasyEDA "PDCM Rev B" (project uuid b728d5e4cc084ed9adcc90cea92c3540) — state
10 sheets, all saved and netlist-verified: MCU, Power, CAN, H-Bridge, Out-High (now incl. FAN1/FAN2/BLOWER command outputs U35–U37), Out-Med, Out-Low-A, Out-Low-B, Inputs, Connectors (J4–J8).
- 547 parts; Unique IDs and designators unique. JTAG header is J9.
- Personal library: TE AS208-35PN / AS214-35SN / AS218-32SN / AS222-21SN (symbol + footprint + device).
- ERC: 0 errors; remaining warnings are cosmetic (off-grid PROFET passives, repeated labels) — see TODO.

## RESUME HERE
1. PCB (PCB1, uuid e14f7b38c5753209): 8 layers (ADR-022). DRC shows 0 clearance errors.
   - **Done:** all 41 outputs; the logic-supply power section; MCU power distribution; all 23 PROFET clusters rebuilt with corridor reservation; the MCU fan-out ring on the N/E/S sides (67 tips to 3 staggered via rows). J9 moved +3.5 mm north and U4 +2.2 mm east to clear the ring. Details in ADR-021 "Signal routing".
   - **Now:** 104/112 MCU nets connected; GND, power, buses and CAN complete; DRC 0 clearance errors.
   - **Open:**
     - RADAR_IN, BATT_ADC, FAN2_PWM, SW_BRAKE_SW1, DRL_IN, PM7_ADC, PM1_ADC, and CAN0_RX's U1.33 half.
     - PM2_GND: U16 pin 1 is blocked by TC_MOTOR_A. It's critical, because that PROFET channel can't work without its ground. Plan: fix it next, by re-placing R90 or moving the motor track to another layer with paired vias.
     - Then a route-quality pass (about 30 MCU nets with 8–18 vias), Top/Bottom GND fill, and the final DRC.
   - Use `pcb_Document.undoLastCommandGroup()` (or the command-group API) for any try-and-revert edit. Hand-made rollbacks are unreliable here (memory note `easyeda-quirks`).
2. Enclosure print material (ADR-020) — owner.
3. Power Bank Module — parked until the heavy loads are known.
4. Optional cleanup: off-grid PROFET passives (759 ERC warnings).
5. Before fab: check AS footprints against TE's AS insert drawings; confirm AS flange outline.

## How to drive EasyEDA again
Open the PDCM Rev B project in the Claude tab group → Advanced → Run Script → `top.__eda = eda;` → run. Page helpers live only in page memory — recipes in memory note `easyeda-quirks`. Save with `eda.sch_Document.save()`; ERC with `eda.sch_Drc.check(true, false, true)`. PCB: `eda.pcb_Document.save()`, DRC `eda.pcb_Drc.check(true, false, true)` after Shift+B on the canvas. The output router (`window.__RT`: clearance-distance map + A*) lives only in page memory — the approach is in memory note `easyeda-quirks`. The signal router `window.__RT2` has its function sources and the MCU lane tips stashed in the EasyEDA tab's localStorage, under key `__pdcm_rt2_src`. A reload can re-eval them, except `connect`, whose core sits in a closure: rebuild it from `astar` + `pathGeom` + `addSeg`/`addVia`.

## Open questions for Mike
- **How to finish the last 8 MCU nets** (automated routing has stalled):
  1. Move a few West-pocket signals to unused MCU pins on emptier edges. This changes the schematic and `PDCMConfig.h`; I'd need any pin constraints, e.g. a wake-capable pin for START_BTN, or ADC channels.
  2. Mike routes them by hand with EasyEDA's interactive router (push-and-shove).
  3. Claude continues placement surgery (C15/C16 decoupling to Bottom, etc.).
- JLC price for 6 vs 8 layers (8 chosen; confirm the cost is acceptable before ordering).
- Fan / blower / light bar / accessory currents for the PBM.
- NP246 encoder-motor current (DRV8876 limit 3.5 A)?
- Alternator type / load-dump suppression on the truck?
