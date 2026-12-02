# Session Handoff — PDCM

> This file is automatically updated by Claude at the end of each development session.
> Claude reads this at the start of every session to pick up where we left off.
> **Do not edit manually** unless you want to steer the next session in a specific direction.

## Last Session
- **Date**: 2026-12-01 (long session — paused for the night mid-task)
- **Summary**: Rev B architecture (ADR-014…019) and a 10-sheet EasyEDA schematic "PDCM Rev B" built by Claude through the EasyEDA `eda.*` API via Claude-in-Chrome.

## EasyEDA "PDCM Rev B" (project uuid b728d5e4cc084ed9adcc90cea92c3540) — state
Sheets (all saved, netlist-verified): MCU, Power, CAN, H-Bridge, Out-High, Out-Med, Out-Low-A, Out-Low-B, Inputs.
- Digital fuse (no per-channel fuse holders). Switchable CAN termination (ADR-017). Hybrid-polymer VBAT bulk caps.
- **ADR-019 in progress:** heavy loads moved to a separate Power Bank Module. Done: 5 heavy PROFET blocks deleted, FUT_EXT→CRANK_EN, MCU stubs renamed (FAN1/FAN2/BLOWER_PWM on pads 83/81/71) and freed stubs removed. Verified after save.

## RESUME HERE (morning)
1. Add 3 PWM command output drivers (protected low-side; check Infineon BSP75N HITFET on LCSC) — new small sheet or Inputs sheet.
2. Update pin allocator signal names in place (see TODO), re-run, diff (no pad may move).
3. Build AS connector footprints from `hardware/connectors/as_insert_arrangements.json` (socket inserts = mirror X), then the Connectors sheet (J4 AS222-21, J5 AS218-32, J6 AS214-35, J7/J8 AS208-35, ASHD battery/ground).
4. Start the Power Bank Module project.
5. Then ERC across all sheets → PCB layout.

## How to drive EasyEDA again
Open the PDCM Rev B project in the Claude tab group → Advanced → Run Script → `top.__eda = eda;` → run. Helpers (`__place`, `__twoPin`, `__bank`, `__pfDevice`…) live only in page memory — re-create from memory notes `easyeda-quirks` if the tab reloads. Always save (Ctrl+S) before `sch_Netlist.getNetlist()`.

## Open questions for Mike
- NP246 encoder-motor current (DRV8876 limit 3.5 A)?
- Alternator type / load-dump suppression on the truck?
