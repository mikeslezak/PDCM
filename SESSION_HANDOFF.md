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

## IN PROGRESS (2026-12-05): gateway schematic in EasyEDA
- **EasyEDA project "Silverado Gateway Rev A"** (owner's Personal workspace). Pages: Power, MCU, CAN-A, CAN-B, Ethernet, Connectors. PCB1 is empty.
  - Created 2026-12-04 20:16 by the previous session as an empty skeleton. The PC restart lost nothing.
- **Power page (A2) DONE:** 99 parts, built by script from silverado-platform `hardware/gateway/power_page_spec.js` with `hardware/gateway/easyeda_builder.js`. Every pin was checked against the spec through the netlist: 0 mismatches, no duplicates. ERC: only the 8 nets that end on the MCU page (TLF_SDI/SDO/SCL, PORST_N, ESR1_N, TLF_ERR, VGATE1P, TLF_SS1_MCU).
- **MCU page: next.** The TC397 symbol (C538883, SAK-TC397XX-256F300S BD) has 3 sub-parts: `.1` system (70 pins), `.2` ports (152), `.3` power (70). Pin tables come from the local TC39x datasheet V1.2 §2.2 (pp. 173–276), parsed by silverado-platform `hardware/gateway/tc39x_parse.py`.
  - Interface nets the MCU page must pick up from the Power page: TLF_SCS/SCL/SDI/SDO (QSPI2; kit: P14.2/P15.8/P15.6/P15.7), TLF_WDI (P14.3), TLF_ERR (P33.8), TLF_SS1_MCU (P33.9), PORST_N, ESR1_N, VGATE1P/VGATE1N (W17/Y17), VDD_L + VDD (core-current ADC, kit AN36/AN44), VBAT_ADC, SURGE_FLT, CAN5V_RO, RTC_INT_N, VREF_5V (VAREF), V_UC/QST/+3V3/VDD rails.
- **Spec corrections (written into silverado-platform `specs/gateway.md` §2a/§2b on 2026-12-05):**
  - TLF11251EP is a **half bridge**, not a buck (datasheet Rev 1.02 p.21-22). The TC397 EVRC must stay **on** in SMPS mode: VGATE1P → PWM, VGATE1N → LSCON (6.2 k pull-down). VS = V_PREREG (5.8 V; range 3.5–7 V), VCC = V_UC. Table 10: C_VS 10 µF, C_VDD 22 µF, L 3.3 µH.
  - Front end re-sized for the gateway load (~8–10 W worst case, ~1.8 A at a 4.5 V crank): R_SNS 33 → **20 mΩ** (2.5 A limit; Rev B's 33 mΩ = 1.5 A implies a 50 mV threshold), fuse 2 → **4 A** (0885004.DR). Still to check against the IPD50N10S3L-16 SOA curve (~34 W for ~28 ms on a short).
  - TLS205B0EJV33 3.3 V is exactly what the Infineon kit uses (from V_PREREG, EN = V_UC, 10 nF on BYP).
  - TLS4120D0EPV50 (CAN 5 V): FREQ open = default high frequency (~2.2 MHz); Table 11 → 2.2 µH + 2 × 22 µF.
  - The BTS7040-2EPA bank switch (CAN-A/CAN-B pages) would run at 5 V, in the PROFET+2 "lower extended" range (3.1/4.1–6 V); parameters can deviate. Owner decision pending.
  - The EasyEDA symbol for TLF35584QVVS1 (C540204) names pins differently from the kit: 22 = MPS (kit TM), 37/38 = FB1/2 (FB4/5), 39 = N.C. (AG4 → GND per kit). Wired by pin number, as in the kit.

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
