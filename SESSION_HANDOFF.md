# Session Handoff — PDCM

> This file is automatically updated by Claude at the end of each development session.
> Claude reads this at the start of every session to pick up where we left off.
> **Do not edit manually** unless you want to steer the next session in a specific direction.

## Last Session
- **Date**: 2026-12-03
- **Summary**:
  - PM2_GND fixed.
  - **MCU pins re-allocated by PCB placement (ADR-023, owner-approved).**
    - The allocator is now one integer program (`s32k358_pin_allocator_revb.py`): same function rules, the cost is ring travel around U1, plus `BLOCKED_PADS` and a `--keep` mode.
    - The MCU sheet was relabelled and verified against the netlist; ERC 0 errors.
    - The PCB was updated with "Also update track's net" unticked.
  - All MCU signal routing was ripped. The fan-outs were renamed or built new and the N/E/S fan-out ring completed. Power copper was moved out of the new escape lanes: GND-ring stitching, +5V, V15, V11.
  - Ten west pins can't escape past the V15 SMPS / crystal / VREFH filter, so those signals moved to free S/E pins (`--keep`).
  - **Routing: 94/105 MCU nets, DRC 0 clearance errors.** Details in ADR-021 "Signal routing after the pin re-allocation" and ADR-023.

## EasyEDA "PDCM Rev B" (project uuid b728d5e4cc084ed9adcc90cea92c3540) — state
10 sheets, all saved and netlist-verified: MCU, Power, CAN, H-Bridge, Out-High (now incl. FAN1/FAN2/BLOWER command outputs U35–U37), Out-Med, Out-Low-A, Out-Low-B, Inputs, Connectors (J4–J8).
- 547 parts; Unique IDs and designators unique. JTAG header is J9.
- Personal library: TE AS208-35PN / AS214-35SN / AS218-32SN / AS222-21SN (symbol + footprint + device).
- ERC: 0 errors; remaining warnings are cosmetic (off-grid PROFET passives, repeated labels) — see TODO.

## RESUME HERE
1. PCB (PCB1, uuid e14f7b38c5753209): 8 layers (ADR-022). DRC shows 0 clearance errors; saved.
   - **Now:** 97/105 MCU nets connected on the new pin allocation (ADR-023). DRC 0 clearance errors; saved.
   - **Open:**
     - PM7_ADC.
     - Boxed in at the U1 tip: CAM_REAR_IN, AMP1_IN, PL5_ADC, AMP2_IN, SW_WIPER_INT.
     - DEN_L (1 branch) and DEN_M (4 branches) at the PROFET cluster rows.
     - Neither my router nor EasyEDA's interactive router finds a legal path; they need local re-placement or a human with push-and-shove (TODO "RESUME HERE").
   - **Tooling:**
     - Page router `window.__RT2` (memory note `easyeda-quirks`). This session added `R.planFan`, `R.planInnerRow`, `R.ringFan`, `R.strictFan`, `R.refresh` and `R.routeAll`; they live in page memory only. `window.__plan.N` is the pad → net map.
     - Command-group rollback leaks (it broke BATT_ADC and GCM_IN once). After any rollback, re-check every net's open count.
2. Enclosure print material (ADR-020) — owner.
3. Power Bank Module — parked until the heavy loads are known.
4. Optional cleanup: off-grid PROFET passives (759 ERC warnings).
5. Before fab: check AS footprints against TE's AS insert drawings; confirm AS flange outline.

## How to drive EasyEDA again
Open the PDCM Rev B project in the Claude tab group → Advanced → Run Script → `top.__eda = eda;` → run. Page helpers live only in page memory — recipes in memory note `easyeda-quirks`. Save with `eda.sch_Document.save()`; ERC with `eda.sch_Drc.check(true, false, true)`. PCB: `eda.pcb_Document.save()`, DRC `eda.pcb_Drc.check(true, false, true)` after Shift+B on the canvas. The output router (`window.__RT`: clearance-distance map + A*) lives only in page memory — the approach is in memory note `easyeda-quirks`. The signal router `window.__RT2` has its function sources and the MCU lane tips stashed in the EasyEDA tab's localStorage, under key `__pdcm_rt2_src`. A reload can re-eval them, except `connect`, whose core sits in a closure: rebuild it from `astar` + `pathGeom` + `addSeg`/`addVia`.

## Open questions for Mike
- How to finish the last 11 MCU nets? The options are in TODO "RESUME HERE". Pin re-allocation was approved and done on 2026-12-03 (ADR-023).
- JLC price for 6 vs 8 layers (8 chosen; confirm the cost is acceptable before ordering).
- Fan / blower / light bar / accessory currents for the PBM.
- NP246 encoder-motor current (DRV8876 limit 3.5 A)?
- Alternator type / load-dump suppression on the truck?
