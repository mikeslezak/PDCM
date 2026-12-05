# Session Handoff — PDCM

> This file is automatically updated by Claude at the end of each development session.
> Claude reads this at the start of every session to pick up where we left off.
> **Do not edit manually** unless you want to steer the next session in a specific direction.

## Last Session
- **Date**: 2026-12-04
- **Summary**:
  - **Rev B finished at 12 layers (ADR-024):** 105/105 MCU nets, full DRC empty, saved. SW_WIPER_INT moved to pad 71 / PTC14. It was then archived before fab.
  - **Vehicle architecture written:** silverado-platform `ARCHITECTURE.md`, on branch `architecture-v1`. It covers:
    - 6 CAN segments (GM powertrain, chassis/safety, body, infotainment, ADAS, diagnostic).
    - The central gateway as the seed module, with AI-assisted GM CAN decoding for the future custom ECM.
    - Per-module connector keying, with universal CAN ports.
    - The rules every module follows, plus 30+ open decisions with recommendations.
  - **Owner decisions:**
    - Stock GM ECM + 6L90 first (the TCM sits inside the transmission, on GM CAN at 500 kbps).
    - The test truck is a second truck in the garage.
    - No Teensys anywhere; vehicle-grade parts only.
    - "Overkill everything"; MCUs may differ by module class.
    - No parts on hand.
  - **The PDCM becomes a zone controller (ADR-025):** one design built 3 times (cab master/gatekeeper, front, rear; roof later). Each has ~24 outputs, an H-bridge, ~16 inputs, 2 CAN ports + Ethernet, and an AURIX TC397XX (ADR-027). Universal inputs (ADR-026). All zones mount in the cab. The output mix is drafted (platform E9).

## RESUME HERE
1. **MCU decided: Infineon AURIX TC397XX256F300SBDKXUMA2** (ADR-027). TC4x was rejected for heat, stock and NDA.
   - No eval kit (owner): the gateway board is the first hardware. Its spec draft is silverado-platform `specs/gateway.md`.
   - The owner still needs a DAP miniWiggler (~CAD $126) to program it.
2. **Gateway (seed module):** spec, then schematic (platform §5).
3. **Zone-controller spec:**
   - Channel mix (E9).
   - Universal inputs: decided (ADR-026).
   - Limp-home + run latch (B1).
   - Stock-ECM inputs (B5).
4. **Platform open decisions:** ARCHITECTURE.md §9.

## EasyEDA "PDCM Rev B" (project uuid b728d5e4cc084ed9adcc90cea92c3540) — archived, not fabbed
- 10 sheets, 547 parts.
- ERC 0 errors.
- PCB1 (uuid e14f7b38c5753209): 12 layers, all nets routed, full DRC empty.
- Reusable for the zone controller:
  - PROFET cell and DEN via template.
  - Power entry and protection.
  - H-bridge.
  - TPS7B4253 sensor supply.
  - AS connector footprints (personal library).

## How to drive EasyEDA again
1. Open the project in the Claude tab group.
2. Advanced → Run Script → `top.__eda = eda;` → run.
3. Page helpers live only in page memory; the recipes are in memory note `easyeda-quirks`.

Key calls:
- Schematic: save with `eda.sch_Document.save()`. ERC with `eda.sch_Drc.check(true, false, true)`.
- PCB: save with `eda.pcb_Document.save()`. DRC with `eda.pcb_Drc.check(true, false, true)`, which returns [] when clean.
- Use `pcb_Document.getRatlines` for open nets. `openNow` only covers MCU signal nets.

Router `window.__RT2`:
- Its sources are stashed in localStorage `__pdcm_rt2_src`.
- 12-layer mapping: `R.LI[21]=4; R.LI[23]=5`.

## Open questions for Mike
- Platform open decisions (ARCHITECTURE.md §9), for example C1 (CAN rate/transceivers), E5 (head-unit grade), A7 (build order after the gateway).
- Fan / blower / light bar / accessory currents for the PBM.
- NP246 encoder-motor current (DRV8876 limit 3.5 A)?
- Alternator type / load-dump suppression on the truck?
