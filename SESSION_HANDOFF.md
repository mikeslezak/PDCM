# Session Handoff — PDCM

> This file is automatically updated by Claude at the end of each development session.
> Claude reads this at the start of every session to pick up where we left off.
> **Do not edit manually** unless you want to steer the next session in a specific direction.

## Last Session
- **Date**: 2026-12-01
- **Summary**: Environmental qualification + architecture rework (ADR-014/015/016) and first build of the new EasyEDA project **PDCM Rev B**, driven by Claude through the EasyEDA Pro `eda.*` API via Claude-in-Chrome.
  - ADR-014: mount-anywhere −40/+125 °C; 24 V jump start out of scope; load dump revised to ISO 16750-2 Test B (vehicle provides central clamp for Test A).
  - ADR-015: BLE moves to a cab-mounted Key Node (TI CC2744R7-Q1, CAN FD + wake line, CMAC-authenticated frames).
  - ADR-016: outputs move to Infineon PROFET+2 smart high-side switches.
  - Single +5V logic rail (TPS55165-Q1 buck-boost); S32K358 V15 via on-chip SMPS.
  - Found & fixed: S32K358 RESET_b is PTA5/pad 167 (old notes said pad 124 — wrong); LCSC symbol name typos (PTD0/EXTAL/PTB5) fixed in a personal-library copy.

## EasyEDA "PDCM Rev B" — state
- Sheets built, saved, netlist-verified: **MCU** (A2), **Power** (A3), **CAN** (A3), **H-Bridge** (A3), **Out-High** (A2, 9× BTS7002-1EPP), **Out-Med** (A2, 7× BTS7008-2EPA), **Out-Low-A/B** (A2, 12× BTS7040-2EPA). MCU fully hooked up per `pin_allocation_revb.json` (115 signals). See TODO.md Phase 3d.
- Also built: **Inputs** (A2). Per-channel fuse holders removed (digital fuse). Switchable CAN termination (ADR-017). VBAT hybrid-polymer bulk caps.
- Remaining schematic: **connectors only** (system decision pending: connector family, daisy-chain CAN IN/OUT, board/enclosure). Then ERC/DRC, then PCB layout.
- Old V2 project "PDCM - 3-13-2026" left untouched (read-only in EasyEDA V4).
- Automation recipe: see memory `easyeda-quirks` (Run Script → `top.__eda = eda`, then drive `window.__eda.*`; always verify with `sch_Netlist.getNetlist()`).

## What Needs To Be Done Next
1. ~~PROFET+2 mapping + output sheets~~ DONE. Next: switch-input sheet (needs polarity decision), sensors, connectors. Get PROFET+2 datasheet (VS max / load dump, GND network for reverse battery, PWM limit) — Infineon mirror fetch failed; use Chrome tab like LTC4380.
2. Decide VBAT bus transient strategy for 40 V parts (bulk cap type), see TODO.
3. Switch-input sheet, connector sheet (Deutsch, ADR-012 re-check for high-side), sensor inputs (BATT_ADC, 4WD position).
4. Re-run pin allocator (reserve PTA5=RESET_b, PTE13=VRC_CTRL NC; add PWR_PS, PG_5V, SURGE_FLT, CAN0_STBY, KEY_WAKE_MCU (WKPU-capable), HB_* nets, PROFET IN/DEN/DSEL/IS).
5. Then PCB layout.

## Open questions for Mike
- Is the PDCM a physical end of the CAN bus (termination)?
- NP246 encoder motor current (DRV8876 limit 3.5 A)?
- What alternator is on the truck (load-dump suppression)?
