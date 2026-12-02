# Session Handoff — PDCM

> This file is automatically updated by Claude at the end of each development session.
> Claude reads this at the start of every session to pick up where we left off.
> **Do not edit manually** unless you want to steer the next session in a specific direction.

## Last Session
- **Date**: 2026-12-02
- **Summary**: J1/J2 power entry (Würth REDCUBE) added; ADR-020 enclosure; ADR-021 PCB 6-layer, imported + first-pass placement 120 × 105 mm. Earlier: ADR-019 PDCM side finished (BSP75N PWM command outputs with readback, allocator renamed in place); AS connector library built (4 devices) and Connectors sheet wired; ERC clean (0 errors).

## EasyEDA "PDCM Rev B" (project uuid b728d5e4cc084ed9adcc90cea92c3540) — state
10 sheets, all saved and netlist-verified: MCU, Power, CAN, H-Bridge, Out-High (now incl. FAN1/FAN2/BLOWER command outputs U35–U37), Out-Med, Out-Low-A, Out-Low-B, Inputs, Connectors (J4–J8).
- 547 parts; Unique IDs and designators unique. JTAG header is J9.
- Personal library: TE AS208-35PN / AS214-35SN / AS218-32SN / AS222-21SN (symbol + footprint + device).
- ERC: 0 errors; remaining warnings are cosmetic (off-grid PROFET passives, repeated labels) — see TODO.

## RESUME HERE
1. PCB (PCB1, uuid e14f7b38c5753209): placement refined, inner planes + EP via arrays in, DRC 0. Re-floorplanned to rings (132 × 112, ADR-021 v2); J4/J5 pinout re-optimised; 19/41 outputs routed (all high-current), DRC 0. Next: route the 22 low-current outputs + motor + seat-heater link, power fan-out, signals, GND fill.
2. Enclosure print material (ADR-020) — owner.
3. Power Bank Module — parked until the heavy loads are known.
4. Optional cleanup: off-grid PROFET passives (759 ERC warnings).
5. Before fab: check AS footprints against TE's AS insert drawings; confirm AS flange outline.

## How to drive EasyEDA again
Open the PDCM Rev B project in the Claude tab group → Advanced → Run Script → `top.__eda = eda;` → run. Page helpers live only in page memory — recipes in memory note `easyeda-quirks`. Save with `eda.sch_Document.save()`; ERC with `eda.sch_Drc.check(true, false, true)`.

## Open questions for Mike
- J1/J2 power entry approach (see RESUME HERE 1).
- Fan / blower / light bar / accessory currents for the PBM.
- NP246 encoder-motor current (DRV8876 limit 3.5 A)?
- Alternator type / load-dump suppression on the truck?
