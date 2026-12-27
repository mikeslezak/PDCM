# TODO — PDCM Project

## Donor engine harness (2016 K2XX HD) and the 1998 truck integration (2026-12-09 to 12-13)

The build document is the 2016 engine harness manual (silverado-platform `harness/manual/gen/build_engine_2016_local.py`, outputs in `harness/manual/out-local/`; ADR-054).

**Done:**
- [x] Harness identified as the 2016 K2XX HD design (owner, 2026-12-12; ADR-054); 2016 GM library parsed; local manual built.
- [x] Bench plan BT-1–BT-9: standalone relay/fuse block with GM's five relays, X2 wires into the block (ADR-055), X115 bench pigtail, power-up order, CAN data test.
- [x] Brake: B22 sensor plan, dial-in after the engine runs (ADR-056); research report "K2XX GMLAN brake status frame"; ADR-029 rule 6 amended.
- [x] A/C: 1998 HT6 stays, CAN request from the 1998 switches (ADR-057); research report "K2XX GMLAN air conditioning request"; manual EH-F18, EH-F21.
- [x] ECM: E78 service ECM GM 12692200 (ADR-058).
- [x] 4WD deep dive (2026-12-13): manual EH-F22, BT-7 axle test, BT-9 4WD steps; research report "K2XX GMLAN transfer case status"; TCCM spec updated with the 2016 facts.
- [x] X158 auxiliary-battery plug identified (manual EH-B9); second battery written up with the decision open (EH-F23).
- [x] Audit of every decision against the manual (2026-12-13); stale docs aligned (powertrain-swap README, harness README §7a, ARCHITECTURE §6/A7/B6, obs-1998, obs-controls, TCCM spec).

**The bench, from 2026-12-22: ONE manual** (owner: "I need the full bench manual all together, you keep splitting these manuals"):
- [x] `bench-manual-2016-local.pdf` (silverado-platform `harness/manual/gen/build_bench_manual.py`, one module per stage in `gen/bench/`): 225 phone-size pages (Rev E, 2026-12-23), 13 stages in the order the tests run. Each step that works at a plug has that plug's end view and whole pinout right behind it (owner, 2026-12-23); the full tables with circuits are at the back (pages 188 to 212). It replaces manual pages BT-1 to BT-10, the first-hookup sheet and the rig sheet; engine manual page BT-1 says where each went. Where this file says BT and a number, use that table.
  - Stages: 1 ready the harness, 2 build the power supply, 3 wake the computers, 4 prove the Uno and driver, 5 read the encoder, 6 turn the shift motor, 7 shift from the buttons, 8 front axle (optional), 9 program the ECM, 10 the ECM runs its relays, 11 pedal, throttle, brake, A/C, 12 CAN messages, 13 fuel level, sleep current, wrap-up.
  - Five fuse holders do everything: A 15, B 5, C 5, D 15, E 5. D and E run the rig in stages 4 to 8, then the ECM's relays from stage 10 (the old rig sheet called them F and G).
  - Design rules and their sources: silverado-platform `harness/research/manual-design.md`.
- [ ] Bench under way (owner, 2026-12-23). Readings so far, told in chat:
  - CAN pair without the port's resistor: **122 Ω**. In range (110 to 130, step 1.9): the ECM's own resistor is there.
  - CAN pair with the resistor: **60.1 Ω**. In range (55 to 65, step 3.6): both ends are on the line. By eye: blue X115-6 to OBD 6, white X115-5 to OBD 14; ohms can't show a swap.
  - Next: shorts check 3.5, power 3.7 to 3.9, CAN volts 3.10, then the Pass Thru 3.11. Its driver is on the PC and the first script passes its offline check; it has never been on a live line. The 1998 buttons shift the transfer case, lamps and all (Stage 7 passed; Stage 6's amps are open).
- [ ] OWNER, any time before Stage 10: is there a wire in X2 **J3** or **K4**? GM's plug page (4240903) lists one in each, its wiring diagram shows both empty. They would be on the same circuits as H2/K3 (5291) and J4/K5 (5292). Manual step 10.2.
- [ ] OWNER, order (links on the manual's pages 13 and 14):
  - now: barrel connectors, 20 red, 2 blue, 9 yellow and spares; **7 step-down barrels, yellow to blue** (B0FM8G4ZHK, 20-pack), which Stage 2 needs; 7 yellow and 1 red ring terminals; three insulated female spades; two battery clamps; a resistor kit (4.7 k, 2.2 k, 1 k, 470 Ω); a clamp meter that reads DC amps. **No lever connectors** (owner, 2026-12-22);
  - before Stage 11: two 10 k pots with leads, the X115A parts (**its holes are lettered A to P, not numbered**: GM SI 4240468; check the marks when it arrives), the throttle plug, and the gas pedal, **GM 23362231** (GM Parts Direct shows it as fitting the 2016 Silverado 2500 HD, about US$104). Not 84317851, which is a 2017-2019 Colorado/Canyon pedal (owner asked, 2026-12-22). Check the plug in the photos: six pins in one row;
  - before Stage 12: **an OBD splitter (Y) cable**. New: HP Tuners reads while the pass-thru sends, so both sit on the bus at once.
- [ ] OWNER, before Stage 9: the make and model of your battery charger. GM wants the battery held steady while programming, so a charger with a flash or power-supply mode is the right tool; a plain charge mode isn't (manual 9.2).
- [ ] When the parts land, check the wire sizes the barrel plan assumes: rocker leads 18 AWG, lamp and OBD pigtail leads 22, relay leads 12 and 16, and an IOREF screw on the Uno's shield. A different size changes that joint's barrel (`gen/bench/joints.py`).
- [ ] Before Stage 12: list which readings HP Tuners really shows for this ECM.
- [x] Bench CAN tool fixed (2026-12-22, silverado-platform 491edc7): the brake frame 0x0F1 was sent without its check word and with byte 3 wrong; now the 2016-2020 layout, checked against the research report's example frames. Both cruise-inhibit scripts press SET, because the ECM only records a reason then. All 19 scripts pass offline; nothing sent to an ECM yet.

**Open owner decisions:**
- [x] Where the powertrain relays and fuses live: **loose relays and plain fuse blocks on a board for testing; the solid-state board (PBM-PT, ADR-052) is the end state** (owner, 2026-12-21; ADR-055 amended).
  - Owner: "the end goal was always to build a solid state board to run all the functions that would be going through the Eaton relay panel, that being said I don't want to spend all that money on the Eaton panel when I can just do the same with stand alone relays. It'll be ugly but for testing I don't care".
  - It replaces the Eaton Bussmann RFRM 15401-2-0-1-0A picked 2026-12-19 (about C$365 with its terminals, seals and relays). Its checked parts list and wiring are in git: this file at PDCM 3f82490.
  - **The bench is sized for the bench** (owner, 2026-12-21: "You've oversized a lot of this. In the actual truck things like the start solinoid lead needs to be heavier gauge but for the test bend only lighting and led it can be like 12 gauge wire with like a five amp fuse"). Bench manual, Stages 2 and 10.
    - Five inline fuses straight off battery +, no fuse blocks:
      - A 15 A: ECM and TCM battery (X2 H5, G5);
      - B 5 A: the key switch, then X2 M7 and L7, wake, the brake switch and the check-engine LED;
      - C 5 A: OBD pin 16;
      - D 15 A: relay R2. The throttle motor behind it is the one real load on the bench;
      - E 5 A: relays R3, R4 and R5, which only light LEDs.
    - A to C are the comms bench. The relay test adds D, E and the four relays the ECM drives: R2 powertrain, R3 starter, R4 fuel pump, R5 A/C. The key switch does R1's job.
    - X2 E2 (starter) and C1 (A/C clutch) stay taped off, so nothing can crank.
    - 18 AWG on the 5 A fuses, 16 AWG or heavier on the 15 A ones; 12 AWG everywhere is fine.
    - Cap the 87a lead on every socket: with a 5-pin relay it is live whenever the relay is off. No relays with a built-in diode, and don't add diodes: one fitted backwards shorts an ECM output.
  - **First tests use cheap amazon.ca parts** (owner, 2026-12-21: "I'm just gonna buy cheap shit off of Amazon.ca for these first tests. We can refine it after it's proven"). Prices are from search results, 2026-12-21.
  - [ ] OWNER: the first ECM/TCM hookup (comms bench, no relays), about C$49:
    - OBD-II female pigtail B0DF2YJBJK (C$15.19); find each wire's pin with a meter first;
    - five 12 AWG inline holders with 60 fuses, 2 A to 50 A, B0B3J33H38 (C$17.99): this covers all five bench fuses;
    - 12 V 20 A switch 4-pack B0HJCKYRZL (C$7.79);
    - 120 Ω resistors B08QR7G944 (C$7.99).
    - [ ] Not ordered yet: see the bench manual's list, above.
  - [ ] OWNER: the relay test, about C$48 more:
    - 5 relays with pre-wired sockets B09YD39QK4 (C$19.99), used as they come;
    - 12 V LED indicators, 5-pack, B09PFML9BS (C$11.99);
  - **In the truck, for first runs** (manual EH-F26): GM's layout and ratings, on a boxed, dry board.
    - Five relays and three 6-way ATO blocks: battery (always live), key (fed by R1), powertrain (fed by R2). R1's feed is 30 A, R2's a 40 A MIDI fuse with 10 AWG (about 20 A near redline).
    - Redrawn 2026-12-22 against GM's 1998 key switch: R1's coil on pink 439 (ECM-1 fuse, changed to 5 A), because orange and brown drop out in START. R3's coil on purple 806 (C100 E1), grounded through the 6L90's own park/neutral wire (1786), with two 1N4007 diodes. A STOP switch in R2's coil wire. The axle gets its own 10 A fuse. An inertia switch in the fuel pump command.
    - Every feed sits behind a 100 A main fuse. The starter gets a 40 A fuse and a 10 AWG lead.
    - The fans take two more relays, each on its own fused battery feed; decide with the fan kit.
    - Clamp-meter circuit 6 on the first real crank.
  - [ ] Before it goes in the truck, about C$325 (EH-F26):
    - Mouser.ca, about C$87 (all in stock when checked, 2026-12-19 to 21):
      - 5 × relay Song Chuan 896H-1AH-C-R1-U03-12VDC (C$6.25; mini ISO, 6.3 mm blades, 50 A at 14 V, 90 Ω coil with 680 Ω across it, −40 to +125 °C; no inrush rating published). They plug into the bench kit's sockets. Fit them sooner if the ECM sets a relay circuit code. The 5-pin 896H-1CH-C-R1-U03-12VDC (C$6.12) also fits; not the -001 or -002 diode versions.
      - 3 × MIDI holder 04980921GXM5 (C$14.80), MIDI 100 A 0498100.M (C$3.95), 2 × MIDI 40 A 0498040.M (C$3.48).
      - Order it with the plug parts below: Mouser ships free over C$100.
    - Fuse blocks: three Blue Sea 5025 (C$79.49 each), not the Amazon ones (owner's buying rule, 2026-12-22).
    - 10 AWG on pins 30 and 87 of R2 and R3, 12 AWG on the others: the bench kit's listing gives both 12 and 16 AWG.
  - Its ground bar goes to the engine only, through X2 F2 and M6, never to battery − as well (2026-12-22): with both, a loose engine ground cable sends starter current back through thin wires. [ ] Give PBM-PT's module ground the same single path; `specs/pbm.md` does not say.
  - [ ] Clamp-meter every circuit while it is on its own loose wire (table on EH-F26). These readings size PBM-PT's channels (silverado-platform `powertrain-power.md` §6).
- [x] Brake system: decided 2026-12-20 (owner: "Put this on the plan"). The ZF IBC with its K160 brake module, from a 2019–2021 Silverado/Sierra 1500 (never 2022-on), with the owner's 2019 calipers (ADR-059). Pinout sheet: silverado-platform `harness/manual/out-local/brake-module-2019-1500-local.pdf`.
  - Parked behind the engine work (owner 2026-12-20: "We are going to continue to focus on the engine stuff").
  - [ ] Source the unit. Record the module's GM part number and the donor's RPO list, not its VIN.
    - GM sells it as one assembly: master cylinder, booster and brake module ("Brake Master Cylinder w/ BSCM (eBoost unit assembly)").
    - 2021: 84926779, or 84926778 with the trailer brake (JL1) (GM program N202324120, March 2021).
    - 2020: 86788482, now replaced by 85077522. It replaces 84514094/95, 84702004/05, 84821585/86, 84933510/11 and 85124356 (GMPartsGiant, checked 2026-12-20).
    - Not these: 84609552 is the old-body EBCM (2017-2018 1500, 2019 "1500 LD", vacuum booster); 84609220 is the HD hydraulic booster.
    - Trailer-brake (JL1) leads on eBay.ca, checked 2026-12-20:
      - new, whole unit, "With Trailer Brake Control Module Option", US$776.96: https://www.ebay.ca/itm/235043789228;
      - used, from a 2021 Silverado 1500, "Opt JL1", US$126.72: https://www.ebay.ca/itm/800232639086.
      - Hollander interchange 545-10959 appears on the JL1-titled units; 545-11087 is marked without the trailer brake.
    - GM also sells the control module on its own (ACDelco 84488686, the non-JL1 module).
  - [ ] Bench it on the comms bench:
    - pins 14 and 46 through 60 A fuses, ground on 1 and 30, ignition on 9, wake on 27;
    - CAN 41/42 and 25/26 on the ECM bus;
    - then read its codes, identity and configuration.
  - [ ] Capture a 2019–2021 1500's OBD port, listen-only, for about 10 minutes: key on, engine running, brake pressed, both buses (pins 6/14 and 12/13).
  - [ ] Wheel speed sensors: hub and rear axle hardware for four 2-wire active sensors (needed for ABS).
  - [ ] Fill and bleed: find the IBC routine (GM SI, or a bidirectional scan tool that supports it).
  - [ ] Mechanical:
    - mounting on the 1998 firewall, pushrod and pedal ratio;
    - the brake pedal: owner, 2026-12-22: "As long as it has the same bolt pattern for the master cylinder we've decided on". So it comes from the eBoost truck: **GM 86279482**, listed for the 2020 Silverado 1500, sensor included (about US$63, GM Parts Direct). Set it on the unit's studs before drilling the firewall. Not 85720900 (no seller lists its trucks) and not the 2016 HD's 84374588 (discontinued). Bench-check its sensor against the 2016 ECM (0.25 to 4.75 V);
    - lines to the 2019 calipers;
    - rear park brake: the 2019 electric actuators, or the 1998 mechanical brake.
  - [ ] Gateway: frame list from the bench codes and the capture, decoded with openpilot's GM Global A definitions. The chassis bus gets its own segment.
    - openpilot's GM Global A powertrain file (opendbc `dbc/generator/gm/gm_global_a_powertrain.dbc`, 49 messages, read 2026-12-20) lists:
      - from the brake module (K17_EBCM): 0x0F1 brake pedal (pressed and position), 0x0D1 pedal sensors, 0x1E9 vehicle dynamics (yaw rate and lateral acceleration), 0x348 and 0x34A wheel speeds (0.0311 km/h per bit);
      - from others: power mode in 0x1F1 (BCM: 0 off, 1 accessory, 2 run, 3 crank request); steering angle 0x1E5 (power steering module, K43).
    - Its chassis file adds 0x170 friction brake pressure.
    - It is a community reverse-engineering, not GM's database; our capture confirms it.
    - If the capture shows the IBC sends 0x0F1 itself, the brake module could supply the ECM's brake frame (affects ADR-056).
  - [ ] Harness: rework the 2015–2019 2500HD brake superset rows for the IBC:
    - two 60 A feeds and two grounds, all 6 mm²;
    - the 46-way plug (OEM 33222138, service 19333026);
    - sensors and the chassis bus;
    - a dash fault lamp.
  - [ ] Bench plan: add a push-through stop test.
  - [ ] Reconcile with ADR-056: the 2019 truck also has a B22 pedal sensor (body builder p. 7-297).
    - Found 2026-12-20: the 2019 B22 is two sensors in one 6-way plug.
      - The "brake apply" sensor (5359/5360/5361) goes to the BCM (stop lamps, p. 2-25).
      - The "brake position" sensor (5380/5381/5382) goes to the ECM's X1.
      - The brake module's own plug has no pedal pins: the IBC senses the pedal inside the unit.
    - So GM kept a pedal sensor for the stop lamps and the ECM even with the eBoost.
    - Answer (2026-12-20): ADR-056's B22 plan stays.
      - The 2016 ECM reads its channel 2 directly.
      - The stop lamps must work when the IBC faults, which is when you are in push-through braking.
      - Channel 1's 1998 ABS input (420) ends when the IBC goes in.
      - The IBC's own pedal data is a cross-check on its own bus segment. Only one sender of 0x0F1 per segment.
- [ ] Steering: candidate, parked behind the engine work (owner 2026-12-20: "Sounds good. Note all this stuff."). The 2019–2021 Silverado/Sierra 1500 electric rack and its K43 power steering module, benched after the eBoost.
  - Why:
    - speed-sensitive assist;
    - it supplies the steering angle the eBoost needs for stability control;
    - the hydraulic pump, lines and cooler come off.
  - The module (GM 2019 Silverado 1500 body builder manual pp. 7-587 and 7-588; fuse p. 7-208):
    - X2, 2-way power (OEM 13508902): pin 1 battery (3542) from F2UD 175 A; pin 2 ground (350).
    - X1, 12-way (OEM 19178148):
      - HS GMLAN 1 on 2/3 and 9/10;
      - HS GMLAN 2 (chassis expansion) on 4/5 and 11/12;
      - pin 8 communication enable (5986);
      - no ignition pin.
    - openpilot: it sends 0x1E5 steering angle (0.0625° per bit) and 0x184 status (torque). It accepts 0x180 lane-keep torque commands, which is how openpilot steers these trucks.
  - Odds (2026-12-20):
    - our system reads it: about 90 %;
    - assist on the bench: about 70 %;
    - normal, fault-free assist: about 55 %;
    - commanded steering later: about 30 %.
    - The owner is certain of the fabrication, so it is not counted as risk.
  - No standalone GM truck rack has been published, and used racks usually need GM programming.
  - [ ] Before buying, measure what no bracket changes, against the 1998 linkage and steering arms: the rack's inner tie-rod spacing, its travel, and which side of the axle it was built for.
  - [ ] Donor: 2019–2021 only, like the eBoost. If commanded steering is wanted later, choose a truck that had lane keep.
  - [ ] Bench the module after the eBoost: what it needs (power mode, engine running, speed), its codes, and what it does when a frame is missing.
  - [ ] Programming:
    - VIN programming with GM's software through the J2534 Pass Thru Pro IV;
    - steering-angle zero and end-stop learn by scan tool.
  - [ ] The planned 2019–2021 bus capture also records what the steering module listens to.
- [ ] A minimum, phased path to get the drivetrain running in the truck versus the full module list (asked 2026-12-10).
- [ ] Delete or keep the published 2011 "Section 8E Engine Harness" artifact.
- [ ] 4LO to the ECM/TCM: proposed B (gateway sends 0x2D1 from verified states, bench- and drive-gated; 0x1CF only if a module ignores 0x2D1), fallback A (ECM X1:4, pre-wired anyway) and C (mask codes).
- [ ] ECM calibration year and VIN (manual EH-0A item 8). **The TCM follows the ECM.**
  - 2012-2014 HD: the 2011 T43 stays as it is (0x2D1).
  - 2015-2016 HD: GM SPS reprograms the T43 to 2016 together with the ECM, from one 2015-2016 HD 6.0/6L90/NQF VIN (GM SI 2039745), then a Service Fast Learn.
    - HP Tuners alone is not proven to change a T43's software year.
    - The donor T43's hardware has to accept 2016 software: read its numbers with HP Tuners first.
    - The range frame then becomes 0x1CF. Capture it first, listen-only, at a 2015-2019 4WD truck's OBD port.
  - Owner asked 2026-12-13.
- [x] Second battery: dropped (owner 2026-12-15, "ditch as much extra crap on the harness as possible"); X158, X115-42 and X2 G6/N1 come out (manual rev T).
- [ ] A/C under the hood: every part listed and priced (manual EH-F18A, rev T, 2026-12-15; extract `ac-parts-2016-local.pdf`). Owner asked for "the sensor, wire, relay, fuse, everything for these circuits" with every plug figured out.
  - Clutch: the 1998 HT6 plug (12162017, reused from the 1998 harness) on new 18 AWG; this replaces the adapter-or-splice question. The 2016 harness's 0.75 mm² clutch wires fit no Metri-Pack 150 sealed pin.
  - Round 1998 switch plugs are pull-to-seat Metri-Pack 150 (pin 0.8–1.0 mm², 2.03–2.40 mm grip): cutoff 12162438 reused (Cotech in England has it for £3.20, but ships outside Europe from £70); cycling 12162440 reused, pin 12103881 or 12124075 (buy both, match the old one). 18 AWG M22759/16 at the plug, butt-spliced down to 22 AWG at the firewall.
  - B1 sensor GM 13587668 / ACDelco 15-51343 (female M10 x 1.25 on a Schrader port). OWNER: measure the 1998 secondary high-pressure switch's port pitch (1.25 mm = M10 x 1.25): if it fits, B1 goes there and that switch drops out; if not, BP Automotive ACF-005 tee.
  - Relay R5: one of the truck relay board's five, Song Chuan 896H-1AH-C-R1-U03-12VDC (2026-12-21). It replaces the Hella 4RA 007 791-011.
  - Fuse: ATC-10, in the battery block.
  - Clutch diode: Vishay BYW86 (AEC-Q101).
  - Platform plan: bulkheads.csv/disposition.csv predate keeping the HT6 (98-762 and 98-604 marked REMOVE): assign X-FW7 spare cavities to 66, 762 and 604, and new cab zone inputs for 762 and 604.
- [ ] Does the 1998 column shift interlock stay?
- [x] EVAP deleted (owner 2026-12-15: "it looks ugly and seems like there is no guarantee it will work"): purge Q12, vent valve and tank pressure sensor out; fuel level stays (X125-11, 12). Tune: EVAP and its codes off; the tank keeps a vent (1998 line to a filter, or the canister as a passive vent).
- [x] Also dropped 2026-12-15: the AUTO-case wires, the B33 low coolant switch and the cam phaser (phaser delete: mechanical lockout plus VVT and its codes off in the tune). Transfer case and axle wires stay. Six ECM cavities need seal plugs: X1-56, X2-11, X2-29, X3-10, X3-43, X3-63 (Molex 34586-0001, already ordered).
- [ ] Harness jacket (owner 2026-12-15): DR-25 on the whole harness; RW-200-E (200 °C Viton) under a DEI Fire Sleeve on the exhaust-zone runs (knock sensors, lower-block ground eyelet, B34, front O2s, starter, Q8, B115, A16, B26); S1125 epoxy for hot-zone joints; overlapped legs under the intake (injector feeds routed under the intake). Manual EH-H2; order list with sellers EH-H2A (rev V, 2026-12-22): ProWireUSA (jackets, Y's, epoxy, Kapton tape, Kevlar thread, plug labels, filler wire, about US$814) and Newark Canada (HTAT lined shrink, S1125, colour bands, about C$347). No HTAT in the exhaust zone (125 °C): RW-200-E runs to the plug and S1125 seals its end (2026-12-22). HTAT replaces ATUM (only 110 °C); 382A011 does not exist, so trunks under 6 mm get overlapped legs. Not priced: crimp tools, wire stripper. Open: X125 (2 wires now) and X115A (14 of 16 used) pair sizes; M22759/33 (200 °C) for the hot circuits is optional.
- [ ] Cooling fans for the first run in the truck, before PBM-PT (the AZ Pro kit: two 14" SPAL fans, about 30–40 A); ADR-031 assumes brushless PWM fans.
- [ ] Alternator for the ICT 551780-3 bracket (L96 ECM-regulated or self-regulating; 145 A or more recommended; one ICT listing may limit it to 105 A).
  - Wire once (2026-12-20): if the eBoost and the electric rack go in, count their short peaks too. GM fuses them at 2 × 60 A and 175 A. Size the battery cables for the same end state.
- [ ] MIL-DTL-38999 Series III for every crossing (would supersede ADR-018), from the 2026-12-09 connector survey.
- [ ] ABS rear-speed source: the 2016 harness has no X1:50 wire (obs-1998 §7.3).

**Owner checks on the parts:**
- [ ] Do the five 2016-type plugs (Q38, B52C/B52E, B75C, B23, Q2) fit the 2011 engine parts (EH-D0)?
- [x] ~~Which bench relay/fuse box was bought (R10F15, or R8F12 plus two bussed blocks)?~~ Superseded 2026-12-21: neither; loose relays and fuse blocks (see the decisions above).
- [ ] Push the A16 plug onto the 2011 encoder motor once (GM's catalog lists one motor, 84115497, for both eras).

**Next research and manual work:**
- [ ] Cruise: the K2XX cruise-switch frame and the cruise-type configuration, plus a bench step and a fallback (aftermarket pedal-tap module); manual EH-F0 says only "through the gateway, later".
- [x] How it cranks in the truck before the gateway: the E78 drives X1:27 only after the CAN crank request with P/N (GM SI 2206061), so the 1998 START wire works relay R3 through the transmission's park/neutral contact (EH-F26, 2026-12-22). Bench it first: 20 cranks with X2 E2 taped, then Q8-3 to ground still under 1 Ω in Park.
- [ ] The remaining audit items in the manual: battery cables for the 2016 harness in the truck (branch lengths for a right-front battery), B1 sensor and port, fuel sender target (E78 about 40 Ω full / 250 Ω empty), fuel pressure (L96 about 58 psi returnless, unverified), relay suppression, ECM-in-cab firewall crossing. (MAF part number done 2026-12-14: GM 23262343, the 8-pin sensor for the B75C plug.)

## Harness build manual (owner 2026-12-08; PCBs paused)
- [x] GM capture before access ends (cells + images).
- [x] Plan + owner rules + approved sample pages (silverado-platform `harness/`).
- [x] Materials and tools reference: silverado-platform `harness/research/materials-and-tools.md` (§13 bulkheads and high-current contacts).
- [x] OEM component connector supply check: 29 of 30 obtainable (`specs/powertrain-swap/harness/component_connectors_supply.md`).
- [x] Generator + pilot chapter H-TRN for style approval (artifact 1Vjkfkajz2CsM2Q5n4doen). Waiting on owner mark-up.
- [ ] **Before ordering, AS shell-8 keyway B does not exist** (TE: shell 8 only in keyways A, D, N; AS208-98PB returns 404). Move gateway J511-J513 and J521-J523 and PBM J914 from keyway B to D. Same footprint, part-number change only; AS208-98PD shows "not currently available".
- [ ] Confirm with TE: AS style-0 rear mounting; #16 rating (13 A vs 20 A); 20-39 #16 positions m and r.
- [ ] Master circuit database: donor engine, transmission and transfer case → OBS body and chassis → network and power.
- [ ] Harness architecture: module mounts, bulkheads, breaks (AS), grounds, battery-side fuses.
- [ ] One chapter per harness, plus end-view pages for every connector.

## Current Phase: Phase 4 — Zone Controller (ADR-025), MCU AURIX TC397XX (ADR-027). Gateway schematic done (ADR-028); gateway PCB routed at 8 layers (ADR-034); next: silkscreen + fab outputs

---

### Phase 4 — Zone Controller + Gateway (CURRENT — ADR-025, silverado-platform ARCHITECTURE.md)
- [x] AURIX part check (E8) done. TC4x is rejected for heat, stock and NDA. **MCU = Infineon AURIX TC397XX256F300SBDKXUMA2** (ADR-027).
- [ ] **RESUME HERE: design the other drivetrain-critical modules.** The owner orders everything at once (2026-12-06), so gateway fab outputs wait for the combined order. Order (platform ARCHITECTURE A7):
  1. cab zone controller;
  2. PBM-PT;
  3. TCCM, the dedicated transfer-case controller (ADR-040);
  4. pedal sensor;
  5. cluster.
  - All modules mount in the cab (ADR-040). Heavy feeds are fused at the battery and enter through sealed firewall pass-throughs.
  - [x] **APPLY THE 2026-12-07 DESIGN AUDIT FIXES before any new page** — schematics done 2026-12-07 night: zone 810 parts and gateway 429 parts, 0 mismatches each; only the gateway PCB1 ECO below is left (silverado-platform `hardware/audit-2026-12-07/README.md`):
    - 5 faults: F1 HWCFG6 strap (both boards), F2 TLF35584 boost limit (both), F3 QST overload (both), F4 BSP75NQ drive (zone), F5 surge-stopper budget (zone);
    - 18 risks with fixes (R1–R18). No pin is wired to the wrong function on either board.
    - [x] Owner decisions (ADR-047): D1 105 °C ambient for cab modules; D2 LS7/LS8 → BTF3080EJ; D3 crank also needs the run latch; D4 the latch drops in FAILSAFE (spec corrected).
    - [x] Power decisions (ADR-047 amendment): P1 TLF35584 at 400 kHz; P2 zone trackers capped at 2 × 50 mA; P3 hard-short risk accepted for Rev A; P4 LTC4380-2 auto-retry.
    - [ ] **Gateway PCB1 audit ECO, done together with the Ethernet switch rework (owner, 2026-12-07)** so the board is reworked once. Items:
      - L2/L3 → XAL6060 (larger footprint); D3 → TO-277A; Q1 → SQM120N10-3m8 (D2PAK; symbol pin 4 = drain);
      - new C47 (D8 hybrid on VIN_PROT) and C48–C50 (1210 on V_PREREG); new R131–R133 (HWCFG6 / HWCFG4 / HWCFG5 straps);
      - C111 removed; U2 pin 24 (FRE) → GND; D500 → SOD-123F;
      - PHY buck/LDO input V_COM → 5V_CAN (re-route);
      - value-only swaps (R9, R1, R5, C5/C6/C9/C30, C19, LED and PHY resistors; ADR-049 battery monitors R7/R28 1M, R8/R29 100k, C11/C39 100 nF);
      - TLF35584 corner edge-pin keep-outs.
      - Verified 2026-12-07: every rebuilt part kept its unique ID (new C47–C50, R131–R133; C111 gone), so the PCB import shows only these changes.
      - Until then PCB1 is out of sync with the schematic: no fab outputs from it.
  - **Cab zone controller, EasyEDA "Silverado Zone Controller Rev A"** (ADR-046; silverado-platform `specs/zone-controller.md`, `hardware/zone/`). Project created 2026-12-07 through the UI (the API's createProject fails), 14 pages.
    - [x] Built and netlist-verified (0 pin mismatches each): Power (129), MCU (88 + TC397 ×3 sub-parts), Outputs 1–3 (284: 36 HS channels), Low-side and lines (81), Comms (53: CAN ×3, INH wake OR, F-RAM + TXU0304), Ethernet (71: **DP83TG720S gigabit, RGMII, follower**; rebuilt 2026-12-07 night after the owner chose gigabit; LS2–LS7_IN moved to F2/G19/D19/U11/T12/U12).
    - [x] Audit fixes drawn (2026-12-07 night): whole schematic 810 parts, 812 spec entries, 0 mismatches.
    - [x] Pre-build symbol probe: the BSP75NQTA tab is the SOURCE (Diodes datasheet); the spec was fixed before drawing. F-RAM pin 7 is DNU (no HOLD). The PHY symbol labels pins 9/21 NC; wired per the current TI datasheet (9 → 21, 2.2 µF + 0.1 µF).
    - [x] F-RAM picked: Infineon CY15B204QN-40SXE (4 Mbit, Grade 1). QSPI1 is on 5 V VEXT pads, so a TXU0304-Q1 translates. LCSC stock 0 → JLC global sourcing.
    - [x] LED ports page (60 parts, verified): 6 × TCAN1462V-Q1 (VIO = V_UC), 2 × 60.4 Ω + 4.7 nF split termination, PESD2CANFD24VT-Q, ACT45B CMC footprints not fitted (Add into BOM off) bridged by 0 Ω links; STB from the '595 chain.
    - [x] Load power page (ADR-048, owner "Diode B, smart A"), drawn and verified 2026-12-07: 76 parts, 0 mismatches; zone now 886 parts.
      - BANK_A: LM74930-Q1 smart disconnect (back-to-back IAUTN06S5N008 pairs, 0.2 mΩ shunt; about 300 A short-circuit, 150 A / 14.6 ms breaker, OV cut-off about 30 V, IMON).
      - BANK_B: LM74700-Q1 ideal diode + 2 FETs, EN = V_PREREG.
      - SM8S24CAHM3 × 4; studs 7461098 (M6, 250 A); 4 board NTCs.
    - [x] MCU page rebuilt with T13 BANK_A_EN, U13 BANK_A_FLT_N, W4 BANK_A_IMON, U11 WB_RCLK, T12 TRK_FLT_N (U12 is the last free ball).
    - [x] **Parked current (owner, ADR-049):** re-baselined to ≤ 350 µA typical at 25 °C, bench-measured. VBAT_F/VBAT2_F monitors → 1M/100k + 100 nF on both boards, drawn and verified (zone 886 / gateway 429 parts, 0 mismatches; gateway IDs kept).
    - [x] Universal inputs (ADR-049), drawn and verified 2026-12-07: 8 cluster pages + Input control and wake (A1) + MCU rebuild.
      - Zone 2,638 parts; whole-zone check 2,656 spec entries, 0 mismatches.
      - ERC then: only WAKE_IN_MON dangling (Connectors), 6 expected TOLL-stub notes, 2 known CMC grid warnings.
    - [ ] Cab power plan:
      - alternator load-dump suppression (avalanche rectifier) or a central suppressor; the SM8S24 clamps above the PROFET's 35 V suppressed-dump rating at full pulse current;
      - bank fuse interrupting rating ≥ 2 kA (the 2009 MIDI datasheet says 1000 A).
    - [ ] Zone PCB notes from Load power:
      - LM74930 exposed pad floats (keep the GND pour off it);
      - Kelvin CS+/CS− at the shunt;
      - spread up to 8.6 W (BANK_A) and 3.6 W (BANK_B) at a full 80 A;
      - NTC placement per ADR-048;
      - 7461098 press-fit holes 1.45 ± 0.05 mm.
    - [x] Universal-input circuit review (ADR-046 decision 7; done as ADR-049), then Inputs 1–32 / 33–64 and Input control and wake ('595 chain incl. DEN/DSEL, CANn_TERM, LS_EN, WET_DEN/DSEL, OSPn_STB; comparators; wake OR; sensor-supply monitors; SAN wake).
    - [x] **Connectors page (ADR-050), drawn and verified 2026-12-08: the zone schematic is complete (20 of 20 pages).**
      - J900 AS210-98PB power/wake (+ the gateway's WAKE_IN circuit), J901 H-MTD, J910–J913 AS208-98PN, J920 AS214-97SN, J921 AS216-26SN, J922 AS216-26SD (LED ports), J930 AS220-35SN (signals). 17 parts.
      - Whole zone: 2,655 parts, 2,673 spec entries, 0 mismatches, no single-pin nets. ERC: 0 errors, 8 known warnings (6 bank-FET ONENETNAME, 2 CMC grid).
      - New library parts (personal library): 3 footprints, 4 symbols, 5 devices, from `gen/gen_conn_library.py`; orientation checked (API +Y is up).
      - Page order fixed: Ethernet is page 5.
    - [x] **Re-audit of the post-audit pages (ADR-051, 2026-12-08):** three parallel reviewers (levels, pin tables, fresh eyes) + Claude's checks against datasheets and the EasyEDA symbols. No wrong pin; 3 faults fixed (SAN unpowered when parked, V_UC 113.5 µF > 47 µF, 16 V caps on the off-board sensor supplies); ~25 risks fixed or dispositioned. Record: silverado-platform `hardware/audit-2026-12-08/`. Firmware rules consolidated in `specs/zone-firmware-rules.md`.
      - Owner: crank lines kept as is; CAN ports keyed by segment group (Body N, Chassis/Safety A, others B).
    - [x] ADR-051 fixes drawn: zone 2,687 parts, 0 mismatches; gateway J500/CAN ports/Q3/R13 with IDs kept (428 parts, 0 mismatches). Gateway edits join the PCB1 ECO list.
    - [x] Editor tab recovered without a reload (2026-12-08): the PBM project was created from the Start Page and opened in the same tab.
    - [ ] ADR-051 bench items: wake-pin leakage at temperature (L6), ESD2CAN36 holding voltage (L8), ISO pulse 1 on BANK_A (V12), TC397 standby current vs QST back-feed (V8/L5).
    - [ ] ADR-051 before layout: C_ISCP de-glitch footprint (TI §7.3.6), PGND stud derating (L17), bank-FET thermal model (L11), ADC cluster placement rule + NTC near the ADCs (V23), LM74930 EP own net/keep-out (V22).
    - [ ] Stock at the order (ADR-051): BZX84J-C13 (C551001), SM8S24A-Q (C1983507), ERA-3AEB1243V (C2074752), TPS3840DL44DBVRQ1 (C2869787, 15 pcs).
    - [ ] Zone connector checks before fab (ADR-050): TE drawings (keyway vs insert rotation C6, shell-16 rear-body Ø); TE confirms AS214-97SN / AS216-26SN / AS216-26SD / AS220-35SN / AS210-98PB are orderable AS2 PCB variants; Rosenberger quote + RN_143-01 / MB_879.
    - [ ] Firmware rule (ADR-050): I²t caps each M-tier channel at 7.5 A continuous (the #20 contact rating).
    - [ ] OWNER (later): zone bench harness parts: AS610-98SB, AS614-97PN, AS616-26PN, AS616-26PD, AS620-35PN plugs; #16/#20/#22D pin contacts; 600300-xx filler plugs for J900 C, J922 b/c, J930 74.
    - [ ] Visual pass and ERC on every page; sourcing check like the gateway's.
    - [ ] **Before the combined order: re-run the four-way audit** (levels, datasheet pin tables, consistency, fresh-eyes review) on both finished boards, including the pages still to be drawn. ERC now: only the dangling nets to unbuilt pages plus the 2 known CMC grid warnings (DLW32MH101XT2L symbol, as the gateway).
  - [x] GM SI fully saved (2026-12-07, owner "go ahead"): 100 % of both trucks' menus, plus linked pages.
    - '98: 4,104 menu pages + 537 linked. Donor: 4,704 + 1,375 linked. 7,988 new images.
    - Local and git-ignored: `silverado-platform/specs/powertrain-swap/gm-reference/`.
  - Gateway: add the automotive Ethernet switch before the combined order (ADR-039/043: Infineon 88Q5192).
    - [ ] **OWNER:** create a myInfineon account and get the 88Q5192 datasheet, ball map, hardware design guide and user/register manual (possibly an NDA). Save them in `PDCM/hardware/datasheets/88Q5192/`. If they're refused (or need an NDA you won't sign), fall back to **3 × NXP SJA1105S cascaded**: public datasheet, UM11040 register manual with a free NXP account, all-TI PHYs (ADR-043 amendment).
    - **Search result (2026-12-07):** every 88Q5192 design document is NDA-only (Infineon: "Documents for Ethernet Solutions products are under NDA"). The route is an NDA through a franchised distributor, then a MyCases ticket for MyICP access. Only the brief and the package outline and footprint are public.
    - [ ] **OWNER DECISION:** pursue that NDA, or switch to SJA1105S now.
      - The function check (2026-12-07, ADR-043 note) found the SJA1105S keeps what the truck uses. It loses MACsec in the switch, 2.5G/10G, preemption/802.1CB and L3/L4 filtering.
      - Recommendation: 4 × SJA1105S, 13 links.
      - **2026-12-08, owner-supplied Infineon documents** (silverado-platform `specs/gateway-ethernet-switch-research.md`):
        - The 88Q5192 datasheet link is only a redirect into Infineon's NDA portal (MyICP).
        - The 88Q5152 datasheet is public but hardware-only, with no register manual. That's a different chip: 9 ports, not pin-compatible.
        - The **88Q2220M/88Q2221M PHY** datasheet is complete: Grade 1, MACsec, all registers.
        - **New option:** SJA1105S + 88Q2220M PHYs gives MACsec on every link with no NDA. At the zones it swaps the DP83TG720S-Q1 for the 88Q2220M; no zone PCB exists yet.
    - [ ] **OWNER:** request the DP83TC818S-Q1 full datasheet with a TI login. Zone MACsec needs it with either switch. The public datasheet is an 18-page summary.
    - [ ] Ethernet page redesign: switch + 2 × DP83TG720S-Q1 (cellular, ADAS) + the existing head-unit PHY behind the switch + KSZ9131 Starlink chain (magnetics, M12 X-coded).
    - [ ] **Zone uplinks are gigabit (ADR-046 gigabit amendment):** every zone-facing switch port gets a 1000BASE-T1 PHY (DP83TG720S-Q1, leader strap), and the zone harness runs use 1000BASE-T1-rated shielded cable on H-MTD.
    - [ ] Lid connectors: about 8 H-MTD + 1 M12. PCB: re-place and re-route the Ethernet section.
  - Gateway Rev A layout is done and saved (8 layers, DRC 0 / ratlines 0, silkscreen clean; ADR-034/035). Spec: silverado-platform `specs/gateway.md`.
  - OWNER buys a DAP miniWiggler (~CAD $126) before the boards arrive.
- [ ] Gateway (seed module, platform §5): spec, then schematic. The gateway is built before the zone controllers.
  - [x] EasyEDA "Silverado Gateway Rev A", drawn by script from silverado-platform `hardware/gateway/*_page_spec.js`. **All six pages done (2026-12-06), 422 parts, every spec pin netlist-verified, ERC clean except the 2 known CMC grid warnings:**
    - Power (111 parts, dual battery feed), MCU (TC397 + 86), Ethernet (DP83TG720S-Q1 + 70).
    - CAN-A / CAN-B: 4 × TCAN1463-Q1 each, 68 parts per page.
    - Connectors (17): J500 power/wake, J501 H-MTD, 8 CAN ports, WAKE_IN circuit. **Resized 2026-12-06 (ADR-035):** J500 → AS210-98PA (6 × #20), CAN ports → AS208-98PN (3 × #20); board re-routed, DRC 0.
  - [x] OWNER (2026-12-06, "overkill everything"): kept the TPS25200-Q1 bank switch; H-MTD over MATEnet; over-engineered power connector → ADR-028 (FAULT + rail monitors, dual feed with LM74700-Q1 ideal diodes, WAKE_IN).
  - [ ] Checks:
    - IPD50N10S3L-16 SOA (~34 W, ~28 ms); also confirm the LCSC number (C536780 is gone; C3279057 used for Q4/Q5).
    - PCF85263A VBAT/TS handling.
    - FTSH-105 pad numbering.
    - TLF35584 DEVCTRL defaults (QCO/VREF enables).
    - Footprints vs maker drawings before fab: AS210-98 / AS208-98 insert drawings (+ keyway A on J500, C6), Rosenberger RN_143-01 / MB_879 for J501. Confirm the box-mount part numbers AS208-98PN / AS210-98PA and stock (ADR-035).
    - Rosenberger E6S147-40MT5-A: **confirmed 2026-12-08** (data sheet E6S147-40MT5-Y, preliminary rev 300, 125 °C); not in the public catalogue, so order on request. Fallback E6S14A-40MT5-A (105 °C, same pins).
  - [ ] OWNER: harness parts for the bench: AS610-98SA plug (keyway A), AS608-98SN plugs, an H-MTD connector-saver lead (coding A), #20 socket contacts (ADR-035).
  - [x] Pre-layout checks (2026-12-06):
    - Surge-stopper SOA: Q1 → IPB120N10S4-03, C_TMR → 4.7 µF.
    - 125 °C part audit: RTC → MCP7940N-E; fuses → 0452004.MRL; tact switches → TSW headers; headers → Samtec TSW. Indicator LEDs are the one documented exception.
    - DAP pinout OK.
  - [x] PCB: 6 layers, 160 × 110 mm outline, first-pass scripted placement of all 423 parts (DRC clean apart from unrouted nets).
  - [x] OWNER (2026-12-06): custom case. All 10 harness connectors on the top side through one lid, PCB about 14 mm under it, 160 × 110 mm board.
  - [ ] Custom case design around the board (after the layout is frozen): lid with AS cut-outs (2-hole flanges) and the H-MTD panel piercing (MB_879), seals, mounting.
  - [x] PCB:
    - Placement polished; JLC 6-layer rules.
    - BGA fanout; GND planes and stitching; Inner3 rail pours and stitching.
    - Width rules (platform `hardware/gateway/pcb_setup.js`).
  - [x] PCB at **8 layers** (ADR-034), all 288 nets routed by our own router (`tools/easyeda_router/`, 58 passes, 7.4 min): 5,326 segments, 573 vias. Ethernet MDI pair hand-drawn as a coupled pair with a pour keep-out. Top/Bottom GND pours + 540 stitching vias (edge fence 2 mm, grid 6.4 mm). Fixes: C25 moved next to the core supply, CANB_5V pour extended, 5 power dog-bones widened to 0.2 mm. **EasyEDA DRC 0 errors, 0 ratlines** (2026-12-06).
  - [x] RGMII length check: TX 30.8–35.4 mm, RX 32.6–40.5 mm end to end (≤ ~50 ps skew; the PHY adds the clock delays). Accepted; tune only if bring-up shows a margin problem.
  - [x] PCB silkscreen pass (2026-12-06): 300 designators moved next to their own parts (18 at 80 % text), 4 to the assembly layer (FB201, R203, R223, U200). 0 text-on-text, 0 text-on-pad. Board size kept at 160 × 110 (the crowding is in deliberately tight clusters; parts cover ~37 % of the top). Saved; DRC 0, ratlines 0.
  - [x] JLC catalogue check (2026-12-06, 5 boards): 70 of 94 lines in stock; 24 lines to buy from authorized distributors (list: silverado-platform `hardware/gateway/sourcing.md`). **No downgrades** (owner: "all top of the line parts"). TC397: JLC had exactly 5 at $22.10, so reserve.
  - [ ] Indicator LEDs: search for a 125 °C automotive part (the one documented exception to the 125 °C rule).
  - [ ] PCB fab outputs (Gerbers, BOM, pick-and-place) and a fab-check list. Order on JLC's **8-layer** impedance stack-up and check the 100 Ω MDI pair (0.127/0.127 mm on Top over In1) in their calculator; widen or narrow the pair before ordering if needed.
  - [x] ADR-017 part correction: TLX9185A is a phototransistor coupler. Replaced by VOMDA1271 + 2N7002BKS (DECISIONS.md).
- [ ] **Powertrain swap** (plan: silverado-platform `specs/powertrain-swap/`, 2026-12-06):
  - [x] GM service information for both trucks saved; chapters, bridge, harness tables, switch inventory, features.
  - [ ] **HMI: the truck's whole audio in one place** (owner, 2026-12-26, ADR-063): the chime "is part of a bigger function that will have to go through the HMI and that's hands free calling and other features that will need to interact with the music and the audio volume and other things". Not urgent; belongs to the HMI's design:
    - **the HMI mixes** music, hands-free calls, chimes and whatever comes later, turns the music down for them, and owns the volume. The gateway board gets no audio parts;
    - **the HMI is built from scratch, not on the Jetson** (owner; ARCHITECTURE E5). Its cabin microphones are planned (ADR-037, four overhead);
    - **the way out:** one optical line to JL's VXi-HUB, from there to the amps: one VX800/8i for the speakers, two VX600/1i for the subs. The owner has all of it. **No RCAs** (owner): all sound is digital;
    - from JL's guides (read 2026-12-26): the hub repeats its one input on five outputs, unaltered and in step, up to 24 bit / 192 kHz, and mixes nothing. It lives on the amps' power (5 V over the JLid cables) and passes sound only with a second amp on its port 1. Amps off means no sound at all, so the HMI switches the amps on (12 V remote wire) before a call or a chime;
    - **chimes:** one message any module may send: which sound, how often, how urgent. The most urgent one plays. First customers: transfer case (Park may not hold the truck), key left in, lights on, seat belt, door ajar, and the ECM's warnings (overheated, oil pressure, low fuel);
    - to settle in the design: warnings should also sound while the HMI's big computer starts or hangs. A small audio processor with its own control, on the HMI's board, would do that (candidate: Analog Devices ADAU1452 family, automotive grade; to be checked);
    - to measure with the real amps: how fast they wake, and whether they mute when the signal restarts;
    - the cab zone's chime output (zone-controller.md 3.1) becomes a spare.
  - [x] ADR-029 gateway transmit whitelist; ADR-030 own pedal sensor in the OBS 6.5 diesel pedal.
  - [ ] OWNER: pre-teardown measurements on the OBS truck (bridge.md §2), above all ABS speed 1827.
  - [x] OWNER: order the E78. GM 12692200 ordered 2026-12-13 (Amazon.ca), arriving 2026-12-17 to 19.
  - [ ] OWNER: program it with the one SPS2 credit (GM 2288858), ECM and TCM together, to the VIN chosen in EH-0A item 8.
    - Owner leans 2015-2016 (K2XX) calibration (2026-12-15). Gate before spending the credit: the donor TCM's hardware and software numbers (BT-9 step 0 script reads them with the Pro IV; HP Tuners also shows them).
      - If it is the 2012-and-newer unit (GM's current 24275873 era), go 2016.
      - If older, 2016 means a 2015+ valve body and TCM assembly (pan off), or choose 2012-2014.
      - 2016 also leans on two frames still unproven (0x1CF 4WD payload, the K2XX cruise frame, EH-F24); 2012-2014 has both decoded.
    - Not the donor's VIN: GM lists 12692200 for 2012-2016 only, so the 2011 VIN probably won't program it.
    - Then HP Tuners: license that VIN, VATS off, tires/axle, and the transfer case/pedal checks.
  - [x] Snap-on Pass Thru Pro IV (EETA113D, owner's J2534 tool) installed 2026-12-15: driver package 1.2.66 from snapon.com's Pass Thru Drivers page (the box's passthrupro.snapon.com is dead), signed by Opus IVS. Firmware 0.2.6.0, J2534 API 04.04, 32-bit library only. It runs the SPS2 programming above and the BT-9 CAN recording.
    - Recorder: silverado-platform `tools/j2534_recorder` (32-bit C#, build.cmd). Dry run with no bus passed: 500 kbps, 11- and 29-bit IDs, loopback off, pass-all filters, no errors. Recordings go to `C:\Users\mikes\can-captures\` (outside git: they can hold the VIN).
    - Send side (2026-12-15, silverado-platform b29cc0f): `bench --plan plans\gm-body.plan [--script X.test]`. It sends the GM body frames: counter-free frames on the tool's timer, brake 0x0F1 and cruise 0x1E1 built per frame with their counts and checks. It also takes live commands (`J2534Recorder cmd ...`) and ISO 15765 requests (`ask ecm 1A DE`). A guard blocks 0x1F1's airbag bit. Scripts so far: BT-9 step 0 (identify), step 1 (power mode), brake. Tested with no bus only.
  - [ ] First HP Tuners connection to the E78 on the bench: Claude reads VCM Scanner's Parameters window (the full list of readings for that controller) and checks it against BT-9's gauges: A/C Request Signal, 4WD Low Signal, cruise switches, Ignition Accessory Signal, brake readings and inhibit reasons, codes. VCM Suite 5.2.3 is the current stable (checked 2026-12-15); the beta only if a reading is missing.
  - [x] Bench control screen (2026-12-15, silverado-platform 09cdfd8): `tools\j2534_recorder\panel.cmd`, or `panel-offline.cmd` to try it with no tool. It has:
    - power mode, a crank button you arm each time, brake slider, A/C, 4WD range buttons, cruise buttons, tow/haul and tap shift, outside air, ask-a-module, STOP ALL;
    - recording like the scripts. Tested offline with real mouse clicks.
  - [x] BT-9 scripts for every send step written and checked offline (2026-12-15, silverado-platform 3bf4015): 19 scripts in `tools/j2534_recorder/plans/`. K2XX values by default; `--vars RUN=0x0E,...` for 2012-2014. Run `J2534Recorder check` to validate any script without the bench.
  - [ ] First live recording (a 2008-2019 car's OBD port with the key on, or the bench): no receive-buffer overflows means it replaces the DSD TECH SH-C30A/SH-C31A on BT-1 and BT-9. Then point BT-9's send steps at the scripts in the manual. Claude then writes the recorder and tests it with no vehicle; if a bench recording drops no frames, it replaces the DSD TECH SH-C30A/SH-C31A on BT-1.
  - [ ] OWNER: harness clean-up (harness stripped 2026-12-13; manual page BT-2A).
    - Done so far (owner 2026-12-14): both rear O2s and X125 pins 1-6, 8, 10 pulled. ECM X3 cavities 16, 32, 44, 65, 66, 67, 68 are empty (plus X1-14 if the dual-tank pump relay wire was there).
    - [x] Cavity plugs ordered 2026-12-14: 100 x Molex 34586-0001 (MX123 0.64 mm). 7-8 go in now; the rest count toward the rebuild, which needs 114 with new ECM plugs (X1 26, X2 29, X3 59), so about 37 more with spares (EH-H4).
    - [x] ~~X115-35/36 cavity plugs~~: moot, because the original X115 does not stay (next item).
    - [ ] **X115's engine half broke (owner photos, 2026-12-15).** Manual rev R, page EH-B2A, with phone extract `x115-rehome-2016-local.pdf`:
      - Every cavity is listed with its new home, its bench end and its truck end.
      - **Proposed (owner to confirm before ordering):** the 16 cab wires go into X115A, a GT 150 16-way sealed pair: Aptiv 15326863 engine side and 15326868 bench/cab side, TPA 15358785 (fit to confirm), pins 12191818 / 15326268, seals 15366021 (about US$15 in all).
        - Wires: pedal (cavities 1-6 = A-F), brake sensor channel 2, brake switch, MIL, CAN pair, wake, second battery feed, low coolant lamp.
      - The 9 transfer case and axle wires stay tagged and capped until the controller's plug is chosen.
      - BT-6's bench pigtail is now built on X115A's male half.
      - OWNER: tag every wire with its cavity number before cutting. Five colors repeat among the wires that stay: WH 5/7, WH/RD 18/21, BU/YE 9/44, YE/WH 10/14, WH/GN 12/30.
      - From the photos, cavity 1 (AUTO-case feed) is empty.
    - Pull the wires marked Remove: 27 in GM's list (mostly PTO, diesel and hybrid, so only some will be there) plus the 9 rear O2 wires.
    - Keep the 16 that are open on the bench but run the truck (transfer case motor and encoder, front axle, X115-11 ground, tank, X116 CAN).
    - Options kept for later: only the alternator (item 9) now; AUTO case, second battery, low coolant switch and cam phaser were dropped 2026-12-15.
    - Send the list of what came out so the manual matches the harness. The final loom waits for the truck routing (ECM into the cab, ADR-040).
    - Rebuild in Tefzel (owner asked 2026-12-14): wire list with buy links on manual page EH-H1, pins and seals on EH-H3, order list on EH-H2A. Send measured branch lengths to tighten it.
    - [x] Wire list checked against GM's 2016 end views and drawings, wire by wire (owner 2026-12-22: "make sure we are within spec for ever circuit"): manual page EH-H1A, 170 wires and 285 plug ends. The manual stops building if a wire stops matching GM (`gen/gm_schematics.py`).
      - Wrong and fixed: speed sensor wires swapped; five twisted pairs, not three; ground wires had no stud; coil, starter and feed wires thinner than GM's; butt splices where parallel splices belong (TE 34137, 34138); empty holes without cavity plugs; three wires this truck does not use.
      - Second, independent check (a separate agent with the bare list and GM's files): no wrong circuit, pin or size, nothing missing. It added the 20 AWG axle-engaged wire (1695), the coil plug tags, the shift motor check and the truck's second CAN terminator.
      - Thinner than GM on purpose, where the pin allows no more: 9 wires, listed on EH-H1A. The MAF fuse on the truck relay board is 5 A instead of 15.
      - [ ] OWNER, on the real harness before cutting: speed sensor plug B115 has violet/white in pin A; nothing in ECM X1-4, X1-5, X3-55 and transmission Q8-16; no loose 3-wire pressure plug by the air box (B192); no black 12-way plug with a blue and a white wire (X116); which wires meet at the splice on top of the engine (GM's J123).
      - [ ] OWNER, before BT-10 step 4: look into the shift motor's 8-pin socket. No pins at B and C is right (GM: the NQF motor has no lock). If they are there, stop: the motor has a lock, and X115-1 and 29 stay in.
      - [ ] OWNER, for the truck: take the 1998 wire (835, dark green, radio diagnostics) out of diagnostic port pin 14 before CAN low goes in, and fit a 120 Ω resistor across pins 6 and 14 (EH-F0, EH-F11).
    - [ ] Telling the wires apart (owner 2026-12-22: "I think I'm going to have to label every single wire"): PROPOSED, colour bands instead of printed labels. Solid wire in GM's main colour, GM's stripe as a heat-shrink band at each end, plus a green/yellow band on 20 wires whose GM colour repeats in a plug. 67 of 170 wires need none (EH-H1). Waiting for the owner's yes.
    - [x] **Second full audit** (owner 2026-12-22: "go over the plans with a fin toothed comb again"). Four independent reviews: GM citations (288, of which 15 were wrong or unsupported), the bench steps (29 findings), the electrical design (21), and the Aptiv part numbers (none wrong). The findings were checked against GM SI and written into the manual. Main ones:
      - The comms bench sheet sent earlier had the Allison's transmission pins. Right for the 6L90: Q8-4 battery, 12 ignition, 9 wake, 5 ground.
      - No charger during a module write (GM SI 2208631, 2223856): the earlier sheet said the opposite.
      - The truck relay board was wired to key-switch wires that drop out while cranking (above).
      - The transfer case encoder needs pull-up resistors (4.7 kΩ to start). The Uno's own are too weak: a good encoder would look dead.
      - The 1998 engine harness is stripped in place, not pulled: the tail, trailer, ABS and dash wires share it (EH-F27, new, with the C100 and C200 tables).
      - Nothing in it has been tested on real hardware.
    - [x] **Every plug part, with links** (owner 2026-12-22: "links for every plug body, lock, seals, pins, plugs, every single one on the engine, transmission and transfercase", then the ECM and both pedals): manual page EH-H4, extract `connector-parts-2016-local.pdf`; one data file, `gen/plug_parts.py`. The plug parts are about US$391 + C$206 with spares, before shipping. The build checks that every hole has a pin, a hole plug or is molded shut, and that every pin has a seal.
      - [x] **The whole harness on one list** (owner 2026-12-22: "Where's the wire harness full parts list?"): page EH-H2A, extract `harness-full-parts-list-2016-local.pdf`. Wire, plugs, pins, seals, splices, sleeves, jacket and materials, by seller, with a tick box. 164 lines, about US$1,741 + C$585 before shipping, duty and tax. The build checks it against the cost page EH-H2. It assumes colour bands (C$59); printed labels would need a C$658 printer kit instead.
        - Build-up sleeves now come from Newark Canada (TE RW-175-E, C$4.49 a stick) instead of Digi-Key (C$27 to 32 a stick, shipped alone with its own freight).
        - [ ] EH-F26: choose and list the ring and push-on terminals for the relay board and the X2 wire ends.
      - 28 of the 32 plug bodies come from Mouser, Digi-Key or ProWireUSA. The other four: alternator (a genuine GM kit, stripped), front O2, airflow meter and 6L90 (specialist shops; the route with proof is GM's own kit, stripped).
      - [ ] OWNER: the ECM plugs first: Molex has ended all three. ProWireUSA E67-CONN-KIT, US$115.62, 4 left on 2026-12-22; the blue X1 plug alone is out until February 15. No shipping December 23 to January 3. Try TTI first for X1 alone (tti.com, authorized; a parts search engine showed 4,900 of 34576-0703 at US$13.05, not confirmed); then X2 and X3 alone from ProWireUSA, US$52.16.
      - The kit's 205 small pins are tin (Molex 33468-0003). GM fits gold on all three plugs (GM SI 2469659, 2469662, 2469663): 33467-0003 for 22 AWG and 33467-0005 for 20-18 AWG, Digi-Key Canada, C$0.27 each. Found 2026-12-22 while testing the links.
      - Every other pin was compared with the one GM's 2011 book prints for the same plug: same families. The plating of the front O2, MAP and alternator pins is not proven: pull one old pin from each.
      - [ ] OWNER, look before ordering: the cam sensor's plug type (Metri-Pack or Kostal); a rear clip on the old MAP plug; the brake pedal sensor's pin colour (silver = tin pins, gold = gold pins).
    - Twisted pairs are bought twisted (owner 2026-12-22), all five that GM twists: CAN, two knock sensors, throttle motor, speed sensor. ProWireUSA, about US$94; the throttle pair is back-ordered to January 5. The CAN bus is two runs, ECM to 6L90 to X115A, with no splice (GM SI 4230284). The 6L90 plug needs 4 smaller Kostal pins (22140472190) for it.
    - Buying rule (owner 2026-12-22): Amazon only for bench-test parts. Wire from ProWireUSA or WireMasters (both AS9120-certified); Elite Wire (Quebec) only once they name the maker and give a certificate. The truck relay board (EH-F26) now lists Blue Sea 5025 fuse blocks instead of the Amazon ones.
    - Connector pins and seals made certain on EH-H3 (rev G): Aptiv catalog and Molex data per plug, no pigtails. Gauges now follow the terminals (118 signal wires to 22 AWG). The photos asked for here are no longer needed, except the looks listed under EH-H4 above (2026-12-22); X115: superseded by the X115A item above (rev R, 2026-12-15). Rev H: the 1998 HT6 clutch plug (Aptiv 12162017) replaces the 2016 Q2. Rev I (2026-12-14): B75C MAF = the JST 8-way plug of the Hitachi sensor, Ballenger kit CONN-75897 (US$14.99), all 8 wires 22 AWG. Rev J: front O2 plugs B52C/B52E = Kostal 10010346 (MLK 1,2, coding A; photo of B52E), housing from GM kit 13587299, Kostal pin 32140734123 and seal 10800507250; to finish, check that the B52C plug also reads 10010346 COD A and that an original seal is yellow (or read Kostal's free-login product page). Rev L (2026-12-14): X125 becomes a 5-way Aptiv GT 150 sealed pair, the same parts as X159 (15326822 engine side, 15326827 tank jumper, TPA 15418547, CPA 15317832, 22 AWG pins 12191818 / 15326268, seals 15366021 with 1/16 in sleeves; about US$12); only the 5 tank wires stay (EH-0A item 14 decided: EVAP, tank pressure and fuel level to the ECM). The engine harness is the get-it-running harness, so OEM-style plugs are fine at its junctions (owner): X115, X116 and X111 can go the same way. Rev N (2026-12-14): tank and EVAP checked against GM's 1998 and 2016 data (EH-F25). The shared return and 5 V match. The 1998 gas sender reads the opposite way (40 Ω empty; the 2016 is 40 Ω full): fix by reversing the HP Tuners fuel level tables if the E78 has them, otherwise a sender that reads the 2016 way. The vent valve (under the hood, on the canister) needs constant power. Bench checks: sender direction, tank pressure sensor slope (hand vacuum pump, about 2.5 V at 5 in H2O vacuum), vent coil 10-30 Ω. Program the service ECM from a VIN without the dual-tank option (N2N). Rev O (2026-12-14): the valve on the driver side of the L96 is the purge valve (clipped to the left fuel rail, GM 3637676); keep the 1998 canister, vent valve and tank lines (under the hood, same side), and run one new hose from the L96 purge valve to the 1998 canister. The 1998 purge solenoid leaves with the Vortec intake (EH-F25). Rev P (2026-12-14): EVAP kept only if it works (owner). Proving plan on EH-F25: ready, bench, key-on codes, smoke seal test (13 in H2O max), then the ECM's own tests over 5 cold starts and 5 key-off soaks. A test that can't pass: turn off that one code and keep the hardware, or delete EVAP (owner's call).
  - [x] OWNER calls (2026-12-06, "go with all your recommendations"):
    - ADR-031: PBM-PT/PBM-AUX, fuel pump on PBM-PT, electric fans.
    - ADR-032: 32 inputs per zone board, door modules.
    - Headlamp OFF = off, HEAD = AUTO (owner correction); brake wins over hazards.
    - Lighting laws out of scope.
  - [x] OWNER: build order for the drivetrain (platform ARCHITECTURE A7):
    1. gateway
    2. bench test
    3. cab zone controller
    4. PBM-PT
    5. pedal sensor
    6. cluster (IPC-Silverado: data from gateway + zones; Teensy front-end to be redesigned on vehicle-grade parts)
  - [ ] Zone-controller spec: size for **32 universal inputs** (ADR-032).
  - [ ] Cab zone: ~6 OSP LED bus ports for cab lighting (ADR-036, ams OSRAM OSIRE E3731i): dash, HVAC/centre stack, console/floor, overhead, footwells, rear cab. Each port is data plus a switched, current-monitored 12 V feed plus GND. Also small LED boards behind each OBS control.
    - Backlight method (ADR-036 amendment, 2026-12-07):
      - kept factory controls: a flex carrier puts each LED where the bulb's glass sat;
      - our own boards: LEDs on the button side, with no holes.
    - [x] **OWNER:** approved the E3731i 110 °C exception on 2026-12-07 (ADR-036 amendment). AS1163 + 125 °C LEDs go at sun-exposed spots, and firmware dims and switches off by temperature.
  - [x] PBM hardware spec (ADR-052, 2026-12-08): silverado-platform `specs/pbm.md`.
    - Revision 2 after an independent review (4 faults and 5 risks fixed: spec §14).
    - MCU TC397 (owner). Supply-free ECM follow path. Self-holding RUN: the key holds, never sets.
    - The OBS ignition switch is fed from PBM-PT A4. The starter and pump are switched twice. Dual-fed engine bank.
    - Fans read the ECM coolant temperature directly on a receive-only GM tap (owner).
    - Connectors on inserts 8-35 / 18-35 / 22-21.
    - EasyEDA project "Silverado PBM Rev A" created (uuid 23128e51…).
  - [ ] PBM page specs (`hardware/pbm/`), in this order. **Drawn and netlist-verified 2026-12-08: pages 1–6 below (10 EasyEDA pages, 1,043 parts, 0 mismatches).**
    1. [x] Power (zone copy, 134 parts).
    2. [x] Load power (141 parts): M10 studs (no M8 REDCUBE in the library), three FETs per BANK_B feed, AON_5V from two regulators in series (TPS7A16-Q1 at 5.76 V, then TPS7B8150-Q1), TPS3840DL44 AON_OK, six NTCs.
    3. [x] ECM interface (156 parts):
       - 2 × 1.0k light loads;
       - PNP detectors for the low-side commands and TPS3840PL30 detectors for the high-side ones;
       - back-to-back PMOS RUN hold;
       - P/N comparator;
       - crank AND, prime window, SS1 buffer, after-run gates;
       - 11 monitors.
       - Not fitted (`__DNP_PECM`): the ON-state load options and the fan-request light loads and monitors.
       - Low-leakage BAS116H on the P/N clamp, the prime discharge and RUN_EN: a hot Schottky would have read Park as in gear.
    4. [x] P tier (2 pages, 297 parts):
       - the zone H-tier cell plus a 5.1 V clamp, a source jumper field, an MCU-on position (AUX) and an override pair;
       - DEN in 4 groups;
       - P10 gated on AON_5V; P11 through an SS5P6 onto 5985.
       - Not fitted (`__DNP_PP`): the MCU-on positions and the spare sources.
    5. [x] X tier (4 pages, 236 parts):
       - TPS12112-Q1 + IAUTN06S5N008 + 0.5 mΩ shunt per channel; values per TI's procedure;
       - X4b/X5b upstream of X4/X5;
       - fans without override;
       - starter latch-off.
       - Bench: thresholds against measured inrush.
    6. [x] Always-on (79 parts):
       - 3 × TPS2HCS10A-Q1;
       - an NPN LHI/DI driver with the AON_OK/TAKEN/RUN_N chain;
       - the TAKEN latch;
       - 3 × TXU0304-Q1 isolation.
       - Drawn 2026-12-08. **Project: 10 pages, 1,043 parts, 0 mismatches.**
    7. Fans and sensors (needs GM's ECT temperature-resistance table, cellId 28187, for the 113 °C override; see the GM SI item);
    8. Inputs;
    9. Comms;
    10. Connectors;
    11. MCU pin allocation last, once the I/O count is final.
    Then the EasyEDA build, netlist check and a four-way audit, as for the zone.
  - [ ] PBM open items (spec §13):
    - bench: load currents and fan inrush, GM relay coil resistance, whether the ECM checks ON-state open load, ECM/TCM keep-alive currents, what the ECM/TCM do if 5985 drops with IGN1 present;
    - fan model: must run 100 % on a released PWM line; ECT2 location;
    - stock check: TPS2HCS10A-Q1, TPS12112-Q1, AS222-21, AS208-35, AS218-35, M10 REDCUBE 7461100, TPS7A1601-Q1, TPS7B8150-Q1, TPS3840PL30-Q1, SMMBTA56LT1G, BAS116H (confirm AEC-Q101);
    - X-tier thermal model;
    - module IDs (E7);
    - battery-side fuses (BANK_A ~100 A, BANK_B1/B2 ~150 A each on 2 AWG).
    - ECM after key-off (2026-12-14, engine harness manual EH-F25): the 2016 ECM may stay on up to 40 min after the key is off for its EVAP small-leak test (GM SI 2201718). Its battery feed and ground must stay live through that window, and the EVAP vent valve needs a fused constant-battery feed (GM: F57UA 15 A, shared with the ECM's battery input).
    - the zone's L-tier "ignition-switch sense feed" is now spare (the OBS switch is fed from PBM-PT A4).
  - [x] OWNER 2026-12-08: read the ECM directly. The PBM-PT CAN3 receive-only GM tap is fitted, and the fans take the ECM's coolant temperature first-hand.
  - [ ] Bench: does the E78 have a cooling-fan driver? GM SI says no (X1:17 "not available", X1:58 absent on the 56-way X1). Check HP Tuners' E78 calibration for fan outputs/tables, and scope X1:41 and X1:17 while the scan tool commands the fan. Tuner community (HP Tuners forum): the 2011+ 2500-truck E78 runs fans only from the scan tool. The one working claim (X1:41) needs a mail-in custom calibration its author calls dangerous, so we don't use it (firmware rule 11). PBM-PT has F_FAN1/F_FAN2 follow inputs ready either way.
  - [x] ~~Capture the BCM whitelist frames (running 2007–13 GM truck and/or a benched 2011 BCM) before cruise and A/C can work.~~ Superseded 2026-12-13 (ADR-029 rule 6 amended, owner "Yes amend it"): decoded public captures of the same GM generation plus a passed bench test qualify a frame; a capture is plan B only if a bench test fails.
  - [ ] Bench: E78 + 6L90 controller + 2016 engine harness + standalone relay/fuse block + laptop CAN (no gateway needed; silverado-platform 2016 engine harness manual BT-1–BT-9). Record the DTCs with no BCM, the HP Tuners options and parameters, and prove the brake (0x0F1), A/C (0x1F1/0x4E9) and transfer case range (0x2D1/0x1CF) frames. The 2016 harness has no wire at E78 X1:50, so the speed output question is now the ABS rear-speed source (obs-1998 §7.3, open).
  - [ ] Coil jumper harnesses: the engine came without them (owner, 2026-12-16). One Mouser.ca order covers both banks, all in stock 2026-12-16:
    - coil plugs: 15439568, TPA 15305028, pins 15326266 / 15326267, seals 15366022;
    - coil side of X170 and X171: 12047933, TPA 12047936, male pins 12077628 / 12045773, seals 15324974 / 15324976. No cavity plug: hole D is molded shut on both halves.
    - Wire OD windows across every grip and seal: 20 AWG 1.47–1.70 mm, 18 AWG 1.70–1.85 mm. Tefzel needs build-up sleeves.
  - [ ] Throttle body plug Q38 is broken on the harness (the latch frame is chipped): TE MCON 1.2 6-way sealed, GM OEM 33220833, service connector 19352911.
    - Identified 2026-12-16 from the owner's photos: the molded part number reads 2272975- over a 2016 date code. The face shows key A (a notch at the upper right). The back shows cavity 1 (YE 581) on the left and cavity 6 empty.
    - Buy TE **2272975-5**: plug assembly, key A, cavity 6 closed by a molded-in seal plug (TE drawing 2272975 rev A6, circuit pin-out table). It includes the mat seal, the green peripheral seal, the gray ISL and the CPA (TE 408-32106). Mouser.ca: 3,449 in stock, C$5.39 each.
    - Terminals: TE **1670144-3**, MCON 1.2 clean-body receptacle, silver, 0.50–0.75 mm². Buy 10 (Mouser.ca C$0.325 at 10; pick the Loose Piece listing). The mat seal takes wire OD 1.2–1.9 mm; crimp per TE 114-18464.
      - The plating matches the old terminals. The owner's photos (2026-12-17) show them stamped "Ag" and bright white with dark tarnish. GM matched them to the throttle body's pins, so tin 7-1670144-1 and gold 1670144-2 are out.
      - TE drawing 1670144 (rev A2, 2008) only points to product group drawing 1534326. TE's server returned HTTP 500 for 1534326 on 2026-12-17, with and without PartCntxt, so TE's stamping convention is unconfirmed.
    - Release (only if a pin goes in wrong): open the ISL with a 3–4 mm flat blade, then use GM J-38125-215A or an equivalent.
    - Next: order with the coil and switch parts (C$78.85). The truck relay board's Mouser parts take that order over the C$100 free-shipping line. The bench tests don't need this order, except that the throttle test needs the plug.
    - Manual: done in rev U (EH-H3). The plug's five wires become 20 AWG in the Tefzel list, because the TE terminal starts at 0.50 mm² (22 AWG Tefzel is 0.38).
  - [ ] Pedal sensor design (ADR-030); buy one genuine GM pedal as the reference: GM 23362231.
  - [ ] TCCM (ADR-040; spec `transfer-case-controller.md`): 30 A-class H-bridge (DRV8876-Q1 not adequate; GM's 2016 data list shows the motor at typically 0–12 A), 8 V encoder counting and homing, front axle, OBS buttons and lamps. AUTO is dropped (2026-12-20), so nothing is sized for it.
    - [x] **Processor: NXP S32K142, 64 pins** (ADR-060, 2026-12-24), picked on the owner's criteria: quality manufacturer, temperature range, does this module's functions. Supply chip UJA1169A. **Build spec: silverado-platform `specs/tccm-module.md`**; pins, wires and checker: `hardware/tccm/`. Audited the same evening: `hardware/tccm/audit-2026-12-24.md`.
    - [x] **One box** (owner, 2026-12-24): everything the bench rig does, the backlight included. Since 2026-12-27 with two plugs (owner): TRUCK (feed, ground, motor and everything to the transfer case, front axle and ECM) and DASH (switch, key, dimmer, networks). Wire list `hardware/tccm/leads.csv`.
    - [x] OWNER: "a couple other things" for the module: asked again 2026-12-24, nothing added. 3 pins are spare (2026-12-27).
    - [ ] **The 4WD switch gets our own board** (owner, 2026-12-25): the first piece of the new cab lighting, first in the aftermarket housing, later in the factory one. Audited the same day: silverado-platform `hardware/switch4wd/audit-2026-12-25.md`.
      - [x] **Drawn, checked and ready to order, 2026-12-26** (owner: "just build the damn board"; ADR-061): silverado-platform `hardware/switch4wd/board/README.md`. Reviewed independently the same day: nothing certain to fail, 13 findings, all dealt with. The module's spec, pins and wires follow it, and the gaps of audit section 5 are closed.
      - [ ] **OWNER: pay for it** when PCBWay has checked the files: two finished boards (US$29 to assemble; one would cost US$88) and one set of printed parts are in the PCBWay cart since 2026-12-26. All but the seven pins of the plug are fitted there; the pins come out of the old switch.
      - [ ] When it arrives: README sections 2 and 3 (pins over from the old board, meter, 12 V). Then the inserts and pads are tuned on the real housing.
      - [ ] Claude: a small test program that lights the six LEDs before the module exists. Needs something that sends 4.8 Mbit/s through a CAN FD transceiver.
      - The truck's original switch stays closed until the swap (owner, 2026-12-25). If its inside differs, the board and the light insert get a second version then.
    - [x] The connectors (ADR-062), Molex Stac64: TRUCK is 34969-0140 in board socket 34773-0140 (owner: "power plus other wires running through that one plug and then one more plug for whatever's left"), DASH is 34729-0160 in 34691-0160. On the parts: transfer case motor 15326654, speed sensor 15449028, front axle 12077591, switch 12064769 (all Aptiv). No plug between two pieces of harness until it is laid out in the truck (owner). All in the one Mouser cart, two or three of each: silverado-platform `hardware/tccm/harness-parts.csv`. Fuse: the truck's own T-CASE fuse, 20 A.
    - [x] **The wire register follows the module** (2026-12-26): `disposition_overrides.csv` and the three builders; `build_interfaces.py` fails if register and `hardware/tccm/leads.csv` disagree. Still a proposal: our network ends at this module (R86 and R87 on its board) until the underbody and hitch ports are built; then take those two off and splice the pair within 10 cm of the plug.
    - [x] **Five choices, decided 2026-12-24 as recommended:** the range message on GM's network (after BT-9 4WD steps 1 to 3), one chime, a way out of 4LO if that network dies: yes. 2-Low: not now. Lockers: no.
    - [x] Chime: not in this module (owner, 2026-12-26). It asks for the sound over our network; the HMI plays it (ADR-063, HMI entry above). The other parts under +125 °C are accepted (owner, same day): laptop port +85, plug pins +105, test light +100.
    - [ ] Truck, not module: synthetic oil in the front axle. GM's own cure for a 4HI that won't go in when it's cold (GM SI 1823461).
    - [x] **Go-ahead** (owner, 2026-12-24): "we will work on the remaining tests tomorrow and then get to work on laying out the pcb".
    - [x] **The board and its case, drawn 2026-12-26, two plugs since 2026-12-27** (ADR-062): silverado-platform `hardware/tccm/board/README.md`. 90 x 72 mm with a tongue under the sockets, 4 layers, 245 parts, all fitted by PCBWay; plain case 120 x 96 x 23 mm, 31 high over the plugs, cover on four screws in brass inserts; USB-C inside; a computer can shift it like a scan tool. Every check at zero; seven independent reviews of the two-plug version and a second look by six: it can be paid (`hardware/tccm/reviews/`).
    - [ ] **OWNER: pay for it** when PCBWay has checked the files (one finished module, tray and cover are in the cart), and order the Mouser cart (plugs that go onto a part, terminals, screws, programmer; C$179.48, free shipping; ready since 2026-12-27). If PCBWay asks whether the snap-off holes of the switch board may stand wider: yes. Not in a cart: wire and its thin sleeves, medium thread locker, acrylic coating. `board/order/tccm-owner-sheet.pdf`.
    - [ ] OWNER: where in the cab it sits (trim screws, push fasteners, zip ties or tape), so the two leads get their lengths.
    - [x] **Blind spots before the order** (owner asked, 2026-12-26): Neutral came only over GM's network, so the transmission's Park/Neutral wire (1786) is on TRUCK 4 now ("Put in the wire. If we can't get it from the CAN we will have the wire as a backup"). Water: mount it high, plugs down, and brush on a protective coat after the tests.
    - [ ] **OWNER, before the order if possible:** NXP's "S32K1xx Reference Manual" with its pin sheet (free NXP login). Claude compares the pin table with it. Three sources agree already, one of them NXP's own.
    - [x] A programmer that works at 5 V: NXP's MCU-LINK, in the Mouser cart.
    - [ ] Claude: the module's program, in this order: a first one for the README's test steps (supply chip set-up, watchdog, USB, inputs and lights shown on the laptop); then the scan-tool part (build spec section 10); then the shift logic from the bench rig with its simulator tests.
    - [ ] Bench, once the motor runs from the module: ten shifts between 2HI and 4HI at full power, encoder wires tied to the motor wires over their whole length. The count has to come back to the same number every time (motor and small wires share the plug TRUCK).
    - [ ] **Before the next bench day: load the bench program again** (motor power off). Since 2026-12-27 it stops when the encoder's pulse and direction wires touch and when a line stands at neither of its two levels, and it doesn't trust its position after a push with next to no pulses (fault review; `tools/tc_rig`, 324 checks). The one on the Uno has none of the three.
    - [ ] When the harness is laid out in the truck: where it is split and with which plugs, where feed, ground, key, dimmer and GM's network are picked up (the points GM's papers show: `hardware/tccm/board/README.md` section 4). Look then how holes 4 and 50 of the ECM's plug X1 are closed.
    - [ ] Harness manual, H-TRN chapter: its encoder cable C3 twists all four wires together, pulse beside direction. Two pairs instead: pulse with ground, direction with 8 V (wiring review, 2026-12-27).
    - [ ] When it arrives: README sections 2 and 3.
    - [ ] Bench, with ECM and TCM awake: does the ECM drive its speed output, plug X1 hole 50 (empty in the 2016 harness, so a new terminal)? Case in Neutral, turn the rear yoke with a drill: does the network's road speed ($3E9) move while the shaft speed ($0F9) stays 0? Then the wire to DASH 10 isn't needed.
    - [ ] For the program: NXP's S32K1xx reference manual with its pin sheet (needs the owner's own NXP login).
    - [ ] **Next bench day (owner: "We will do the rest of that testing tomorrow", said 2026-12-24).** Since 2026-12-25 this is for the program, not the board:
      - [x] **the fixed bench program is loaded (2026-12-25)**; position and settings kept. It now stops and stops trusting the position when a shift gives no encoder pulses. Before, repeated presses with a loose encoder wire moved the case blind while the 2HI lamp stayed on (audit, 2026-12-24; 205 simulator checks pass);
      - **after a 4LO shift that needed a second push, turn the input by hand: does it drop in?** A spring lets the motor reach 4LO with the teeth still blocked, so the encoder alone doesn't prove it;
      - **twist the front yoke against the rear one while it shifts from 4HI back to 2HI:** does it hang, and come free when you let go? GM's pictures say only a spring pulls that collar out. If so, the encoder can't prove 2HI either;
      - [x] **motor amps and stall current (2026-12-25):** 9.1 A while shifting, 18.2 A at the start. The ohms check isn't needed any more;
      - battery volts while the case shifts: today's motor ran faster than yesterday's;
      - [x] **the small currents and the dimmer reading aren't needed** (owner, 2026-12-25: "we can just match the stock circuits"): GM's drawings give the sizes (build spec section 6), and a brown park lamp wire replaces the dimmer reading;
      - **4LO with the shaft turned:** 2026-12-25, 14 of 14 went in clean (8 from the buttons, 6 from the PC), all in the same time, because nobody turned the shaft between them. On 2026-12-24 7 of 10 needed a second push. So: in 2HI, transmission in Neutral, turn the rear yoke about an eighth of a turn before each 4LO, until one needs a push, then do the hand check above. `tools/tc_rig/watch4lo.py` turns the lamps off at that moment;
      - one full 30 s refusal while watching the lamps;
      - front axle: seconds to engage, and the engaged signal (Stage 8, after KEY from Stage 3). Its amps come from the truck's own 4WD fuse, not through this module.
    - [ ] Bench proof rig first ("can we speak its language"). Owner, 2026-12-16: finished boards only, no interface chips.
      - Parts: genuine Arduino Uno R3, a pre-assembled screw shield, a BTS7960 IBT-2 driver, and a 12→8 V step-down module with a display.
        - The driver is a 2-pack from amazon.ca. The Cytron MD30C wasn't on amazon.ca.
        - The IBT-2 has no test buttons. A meter check of its outputs (+12 V, −12 V, 0) stands in for them.
      - Bring-up order: tools alone; then the motor on the test buttons; then the encoder on A0/A1; then Claude drives from the PC.
      - [x] The owner ordered the parts (screenshots, 2026-12-21). Arriving Wed 2026-12-23: Uno, screw shield (D-1229, the Uno version), motor drivers, 8 V modules, 12 V relay board, relay kit, fuse holders, rocker switches (10), LEDs. Thu 2026-12-24: USB cable, 5 V relay board, OBD pigtail, 4WD switch. The resistor and jumper wires are on hand (owner).
        - The Uno was on the PC a day early (2026-12-23).
        - [x] The 4WD switch's plug is off the owner's parts harness (photos, 2026-12-22). All nine colours read from clear photos and they match GM's schematic (205908): B is dark green/white, G light green/black. GM's plug page (186090) is wrong at those two. K is an open hole with no pin, and there is no I (GM skips I, O and Q). Checked again on 2026-12-22 against the letters moulded in the plug and GM's two drawings: right. Bench manual pages 88 to 90.
          - [ ] OWNER: tag B and D first (both dark green/white: B next to pink, D next to purple), then the meter check with the spare switch plugged in.
          - Confirmed (owner, 2026-12-21): the parts truck had the same three-button switch. That switch is now in the owner's truck, so the truck's original one is a spare for the bench, and stage 2 doesn't have to wait for the new switch.
        - The K1500 electric-shift (RPO NP1) switch for 1996-1999 is GM 15969707, now 19168766 (web search 2026-12-21). When it arrives: nine pins, and a meter check of each button and lamp.
        - The five fuse holders cover the comms bench (A, B, C) and this rig (D, E); D and E move to the ECM's relays at Stage 10. The relay kit's fifth relay switches the motor power, worked by one of the rocker switches.
      - [x] Program and PC side written (2026-12-21): silverado-platform `tools/tc_rig`. The Uno's logic passes 180 checks against a simulated case (end stops, jams, dead or weak encoder, noise, swapped motor leads, pulled USB cable, buttons, axle; stall and noise checks added 2026-12-22), and `rig.py` was run end to end against it. Wiring and bring-up: bench manual, Stages 4 to 8.
      - [x] Compiled for the Uno (2026-12-21; the owner OK'd PlatformIO's `atmelavr` package): 39 % of the RAM, 43 % of the flash, no warnings from our code. The loader (avrdude) is installed, so loading it needs no internet.
      - [x] Loaded and verified on the Uno (COM4), 2026-12-23, nothing wired to it: manual step 4.2. It answers `tcrig 1`, 80 of 80 questions in 10 s, and both counting pins read 4.9 V on their own pull-ups. It came with Arduino's factory test program and that program's leftovers in the EEPROM; ours rejects them and starts on its defaults. Copy of both, in case: `can-captures/tc-rig/uno-as-received` in the owner's home folder. To load it again: `python -m platformio run -t upload` from `tools/tc_rig/firmware`.
      - [x] Two-jumper self-test, step 4.3, 2026-12-24: 1,000 up and 1,000 down exactly, 26 runs of 26 (52,000 pulses).
      - [x] Driver test, step 4.11, 2026-12-24: +12 V, -12 V, then 0 on the owner's meter, run twice ("worked perfectly"). The meter was the only load.
      - [x] Encoder, Stage 5, 2026-12-24, motor still: pulses **0.74 V** (low), direction **3.25 V** (high) with **3.3 kΩ** to the Uno's 5 V. Pass; no stray counts in 10 s.
        - Measured output stage (spec bench test B2): each line is a resistor to ground, about **570 Ω when low, 6.1 kΩ when high**. Three resistor sizes agree: 4.7 Ω by mistake gave 4.96 and 5.00 V, 4.7 kΩ gave 0.54 and 2.83 V, 3.3 kΩ gave 0.74 and 3.25 V. No harm done by the 4.7 Ω.
        - So the pull-up to 5 V has to be 1.8 to 3.4 kΩ; 2.2 kΩ sits best. 4.7 kΩ is too big, 1 kΩ and 470 Ω too small. GM's own module works out to about 5.5 kΩ to 8 V.
        - [x] In `tools/tc_rig/README.md` and `transfer-case-controller.md` (sections 6.1, 6.2 and 13).
        - [ ] Bench manual, next revision:
          - 5.11: 2.2 or 3.3 kΩ, not 4.7; print the colour bands (4.7 Ω went in by mistake);
          - 5.12: over 4.6 V is a fail, not "HIGH, good"; take out 1 kΩ and 470 Ω;
          - 6.7: the four counts found; 7.9 and 7.10: the gear it is in stays lit while another waits; gears tooth to tooth going into 4LO, and the extra pushes;
          - loading the program: MOTOR POWER off first.
      - [x] Relay and MOTOR POWER switch are in (owner, 2026-12-24).
      - [x] Noise test, step 6.2, 2026-12-24: no false counts in 8 pushes with one motor wire on.
      - [x] **First motor movement, step 6.4, 2026-12-24:** 30 % for 0.2 s each way gave -54 counts, then +59 back, about 350 edges/s. Pulses swing 0.60 to 3.28 V, direction 0.68 to 3.32 V, with 3.3 kΩ. Driving "+" (48 positive) lowers the count (sense -1). The Uno stored a stall floor of 42 edges/s.
      - [x] **Both ends, step 6.5, 2026-12-24:** counts **-1268 and +192**, 1,460 apart, the same to the count at 35 % (twice) and 50 %. End to end takes 3.3 s at 35 %, 1.9 s at 50 %. Count 0 is only where the motor stood that day, 192 counts from one end.
        - **Four detents show in the sweeps**, repeating within a few counts: about **+120, -294, -784, -1211**. The motor speeds up into each one and slows climbing out, and the free play there is 23 to 33 counts.
        - The spacing (414, 490, 427) fits GM's 2HI, 4HI, N, 4LO windows at about 4.3 counts per degree, **in either order**: only the check by hand tells which end is 2HI.
        - Log and map: `can-captures/tc-rig`, `rig-20261224-152551.log` and `map-20261224-153513.csv` in the owner's home folder.
      - [x] **The motor's amps, 2026-12-25** (owner's Fluke 88V with an i410 clamp, 1 mV per amp, on one motor wire; two directions each):
        - gentle, 35 % power, end to end: 5.1 and 5.7 A at most;
        - full power, 2HI to 4LO and back in 0.8 s: **7.8 and 9.1 A** at most (100 ms reading). GM says 0 to 12 A;
        - the instant it starts (PEAK reading): **18.2 and 17.6 A**. About 0.7 Ω in all, so a jam can't pull much more on this supply; 20 to 22 A at 14.5 V.
        - The clamp plugs into COM and VΩ with the dial on mV DC, not into the mA socket.
        - The motor ran faster than on 2026-12-24 (top speed 2,420 against 2,260 at full power): the 12 V side was higher. Battery volts not read yet.
      - [x] **The four positions, steps 6.6 and 6.7, 2026-12-24,** each driven to by the PC, first try, 1 count off centre, and confirmed at the yokes by the owner:

        | Range | Count | GM's angle, from our count | GM's window |
        |---|---|---|---|
        | 2HI | -1211 | 206.5° | 180 to 230° |
        | 4HI | -784 | 109.8° | 100 to 125° |
        | N | -294 | -1.2° | -15 to +10° |
        | 4LO | +120 | -95.0° | -130 to -60° |

        - Scale: **4.42 counts per degree** of GM's angle, one straight line through all four. Driving "+" (X115-48 positive) goes toward **2HI**, with the direction line low, as GM describes (spec section 6, a "bench" item, now answered).
        - At 60 %: 2HI's neighbour to neighbour takes 0.6 to 0.7 s. The motor stops 6 counts after the brake goes on.
        - Stored in the Uno with limits -1250 and +175, and still there after a restart, count included.
      - [x] **Shifting from the truck's own 1998 buttons, step 7.9, 2026-12-24:** 2HI to 4HI and back, five times each, 10 of 10. Each shift took 0.43 to 0.50 s at 90 % and stopped within 2 counts of its mark. The Uno saw all three buttons on the right wires (7.6).
        - A press on 4LO without "Neutral, stopped" did not move the case for the 3 s until the owner cancelled it with 4HI.
      - [x] **4LO by button, step 7.10, 2026-12-24:** without "Neutral, stopped" it was refused after 30 s and the case did not move one count. With it (sent by the PC), 4HI to 4LO took 0.9 s from press to done, 3 counts off centre, and 4LO to 2HI took 1.1 s, 1 count off.
      - [x] **Lamps, steps 7.7 and 7.8, 2026-12-24:** wired and right (owner: "this looks great!"). **Stage 7 passed:** with buttons, lamps and all ranges live, 32 shifts, 32 good, each within 4 counts.
        - Owner, 2026-12-24: "the gear it is currently in should have that light illuminated at all times (when the truck is on)". The spec had it (section 7.6); the rig's program broke it while 4LO waited for Neutral, and while refusing. Fixed.
        - **Into 4LO the gears meet tooth to tooth**, 7 of 9 times with the case standing still. The motor stalls about 150 counts (35°) short, and goes in when pushed again: 45 % was enough twice, 55 % the other five times. That was the last push the program had, so it now has four (45 to 75 %) and 7 s. A blocked shift took 2.3 to 2.6 s; a clean one from 4HI takes 0.9 s. The real controller needs this too.
        - [x] That version is on the Uno (2026-12-24, 197 simulator checks pass). It kept its position and settings, and 5 more shifts between 2HI and 4HI were good.
        - [ ] Not seen on the bench yet with it: 4LO about ten times (do the extra pushes always get it in?), and one full 30 s refusal while watching the lamps. The owner cancelled all three 4LO requests early.
      - **Left like this, 2026-12-24:** 56 shifts from the buttons that day, 56 good. Case in **4HI** (count -786), button control off, the Uno let go. To pick up: USB in, `rig.py serve`, `sys 1`.
      - [ ] Next: Stage 3 on the ECM side from step 3.5, then Stage 8, the front axle (optional, needs KEY from Stage 3). Stage 4 proves the Uno, its pins and the driver before any truck part is connected.
      - **Correction (2026-12-21): the driver's R_IS and L_IS pins stay unconnected.** On 2026-12-16 they were to go to A2 and A3. These boards carry 10 kΩ sense resistors, about 1.2 V per amp, so the shift motor (0-12 A) would put more than 5 V on an Uno pin. Stalls are caught from the encoder; the clamp meter gives the current.
      - The Jetson Orin Nano was set aside: it would need buffer chips.
      - Then the whole system on the same rig, before the PCB. Owner, 2026-12-16: "get it all working as a system".
        - 1998 switch in the factory configuration, through two 4-channel relay boards (owner, 2026-12-20). GM SI 205908 (picture 187314): three normally-open buttons and three filament bulbs share cavity A (circuit 39, 12 V); no resistor ladder (that's the 2016 knob).
          - Cavity A: fused 12 V (2–5 A), as in the truck.
          - 12 V board (inputs, jumpers High, DC+/DC− from the fused 12 V): IN1–IN3 = buttons B/C/D, IN4 = axle "engaged" 1695. Contacts: NO to Uno D2–D5, COM to Uno GND; the program uses the pull-ups and debounces.
          - 5 V board (outputs, jumpers High, powered from the Uno's 5 V): relays 1–3 (D6/D7/D11) ground the bulb wires G/F/E; relay 4 (D12) grounds the axle command 1570. COM = ground, NO = the wire.
          - Why not a grounded cavity A (considered 2026-12-20): it only frees three 12 V-board channels, both boards are still needed for the bulbs and the axle, and an open ground there could put 12 V on an Uno pin. The factory setup also matches the truck (EH-F22: 12 V button inputs, low-side lamp outputs).
          - Meter check of the switch alone, before the boards: 12 V on A; each pressed button's wire reads 12 V; jumpering G/F/E to ground lights each bulb.
        - Then the axle (1570 command, 1695 engaged).
        - Then the PC sends the range message (0x2D1) from the rig's state, and reads gear and speed for the 4LO rule.
        - The owner is buying a spare OBS 4WD switch and pigtail for the bench (2026-12-16), so the truck stays untouched.
          - Pin-out (GM 1998 end view 186090): A = 39 feed; B / C / D = 2HI / 4HI / 4LO buttons; G / F / E = 2HI / 4HI / 4LO lamps; H = 150 ground; J = 8 panel lamp feed (backlight); K = not used.
          - [x] EH-F22 gives B and G as 1562 / 1563; end view 186090 gives 900 / 901. Settled 2026-12-22: the owner's plug has the schematic's colours at both, so EH-F22 and the schematic (SI 205908) stand.
          - Pigtail parts (Aptiv Metri-Pack 150 catalog, pp. 56 and 65):
            - housing 12064769 (10-way F, unsealed);
            - female terminals 12047767 (0.8–1.0 mm², 18 AWG) or 12064971 (0.35–0.5 mm²);
            - TPA 12064771, 2 per housing;
            - no seals.
          - Identify each wire by cavity letter with a meter before wiring; don't trust pigtail colours.
- [ ] Zone-controller spec:
  - Channel mix of the ~24 outputs (E9).
  - Universal inputs, sensor supplies, sensor grounds and wetting current: decided (ADR-026).
  - 2 CAN ports + Ethernet.
  - Limp-home + run latch (B1).
  - Stock-ECM inputs (B5).
  - Keyed connectors (C5/C6).
- [ ] HAL port to AURIX. The firmware modules above the HAL carry over.
- [ ] Platform open decisions: ARCHITECTURE.md §9.

### Owner ideas backlog (keep adding; the build list stays the focus)
- [ ] **Cab addressable lighting** (ADR-036): OSIRE E3731i on ~6 OSP ports from the cab zone; LED boards behind every OBS control; door panels on the door modules.
- [ ] **Cabin microphones** (ADR-037): overhead A2B 4-mic array on the head unit (voice, calls, road-noise cancellation). Parked acoustic security on the Key Node with its own wake-on-sound mic.
- [ ] **Key Node** (ADR-015/042): may be built right away. Its harness branch and wake input are fitted from day one, so switching from the key is configuration only.
- [ ] **Connectivity:**
  - **Cellular:** a telematics/connectivity unit (MODULES.md TCU_C 0x50: automotive 5G/LTE modem + GNSS), on the gateway Ethernet switch.
  - **Starlink:** a fused feed, an Ethernet port on the gateway switch, and the roof cable route.
  - Roof antenna (cellular MIMO + GNSS) coax runs, installed once.
  - Both sit in the untrusted domain behind the gateway firewall.
- [ ] **Indicator LEDs:** find a 125 °C automotive part (the one exception to the 125 °C rule).
- [x] **ADR-044 additions (accepted):** gateway PHYs → DP83TG721S-Q1 (802.1AS time sync, TC10); gateway black-box recorder (eMMC part TBD, may need a 105 °C exception); parked-security accelerometer.
- [ ] **Security system + remote start** (plan: silverado-platform `specs/security-remote-start.md`):
  - Alarm/immobilizer on the cab zone; sensors: jambs, hood, tailgate/bed/toolbox (rear zone), mic, accelerometer, 60 GHz in-cabin radar (also child/pet left inside), battery tamper, battery-backed siren, GPS/cellular tracking.
  - Remote start: phone over Bluetooth (near) and cellular (anywhere, signed end to end); a two-way fob (own UHF fob, or an aftermarket system via its data port).
  - **Adopted (ADR-045):** the Key Node becomes the overhead **Security and Access Node (SAN)**: BLE phone-as-key, UHF two-way fob receiver, wake-on-sound mic, accelerometer, 60 GHz in-cabin radar, optional light/rain sensor. The owner may build it early.
  - Provisions now: siren output, security inputs, overhead harness run.
- [ ] OWNER: look for a two-way remote you like, or approve our own fob (plan §3).
- [ ] Docs cleanup (the agent's conflict list, cab requirements §6): MODULES.md registry gains the gateway, zones, SAN, PBM-PT/AUX, TCCM, DDM/PDM, TCU_C (CAN ranges per ARCH D5). Stale Rev B lines in PDCM CLAUDE.md. Superseded loads in ARCH §6 (noted 2026-12-13) / bridge.md.
- [ ] **Dual batteries** (owner question 2026-12-13): GM's 2016 K4B relay system through X158, or our contactor with start-battery protection and self-jump (silverado-platform engine harness manual EH-F23).
- [ ] **Performance cam and heads** (owner, 2026-12-10): a cam-phaser delete is likely (tune; the X159 phaser plug unused); the E78's idle tables are limited for a big cam.
- [ ] **Electric steering** (owner 2026-12-20): the 2019–2021 1500 electric rack. It is a candidate, benched after the eBoost and parked behind the engine work. Details are under the brake system in the donor-harness block.

### Phase 1 — Project Setup ✅
- [x] Repository setup with platform submodule
- [x] CAN protocol documentation
- [x] Initial firmware skeleton

### Phase 2 — Firmware Architecture ✅
- [x] Architecture decisions (ADR-001 through ADR-013)
- [x] PDCMTypes.h — Enums, structs, timing constants
- [x] HAL interface (HAL.h) — Platform abstraction
- [x] GateDriver — TC4427A output control (47 channels)
- [x] CurrentSense — Per-channel shunt measurement
- [x] HBridge — DRV8876 4WD motor control
- [x] SwitchInput — Switch reading + debounce
- [x] BrakeMonitor — Dual brake switch + BOP logic
- [x] BatteryMonitor — Voltage monitoring for load shedding
- [x] LightController — Headlights, turns, fade, welcome/goodbye
- [x] PowerManager — Fuel pump, A/C, horn, wiper, blower, heaters
- [x] FanController — PWM fans + CAN timeout failsafe
- [x] FourWDController — NP246 state machine
- [x] FaultManager — Per-channel + system fault tracking
- [x] LoadShedder — 4-tier voltage priority shedding
- [x] CANManager — 9 published + 6 consumed messages (pre-ADR-013, needs update)
- [x] main.cpp — Init sequence + scheduler
- [x] Platform structs — VehicleMessages.h updated with all PDCM message structs

### Phase 3 — Hardware Design (CURRENT)
- [x] Channel allocation update — 2 amp remotes (was 4), 6 expansion (was 4)
- [x] Universal output circuit — two shunt sizes (ADR-010: 10mΩ ×36 + 50mΩ ×10, 100mΩ eliminated)
- [x] KiCad schematic generator (`hardware/schematic/generate_schematic.py`)
- [x] Schematic — Power input (12V, TVS, reverse polarity, LM2596S-5 → AMS1117-3.3)
- [x] Schematic — S32K358 MCU (HDQFP-172, 15× decoupling, crystal, reset, JTAG)
- [x] Schematic — CAN FD transceiver (MCP2562FD)
- [x] Schematic — TC4427A gate driver circuits (23 ICs × 2 channels) — *superseded by ADR-016*
- [x] Schematic — IRFZ44N MOSFET output stages (46 channels + shunts + INA180) — *superseded by ADR-016*
- [x] Schematic — DRV8876 H-bridge (4WD encoder motor)
- [x] Schematic — Switch input conditioning (15 switches incl. START_BTN, direct GPIO)
- [x] Schematic — Connectors (power, CAN, loads, switches, sensors)
- [x] Schematic — Root sheet with 10 hierarchical sub-sheets
- [x] S32K358 pin allocation — 120 pins assigned from IOMUX spreadsheet
  - [x] PDCMConfig_S32K358.h — complete with real HDQFP-172 pad numbers
  - [x] eMIOS1 PWM: 14 channels (CH2-CH18) on verified bonded pins
  - [x] CAN FD: PTC2/PTC3 (pads 49/50), JTAG: PTA4/PTA10/PTC4/PTC5
  - [x] 34 gate driver GPIO + 2 H-bridge ctrl + 15 switch inputs
  - [x] 49 ADC channels: ADC0 (20) + ADC1 (16) + ADC2 (13) — all unique
  - [x] Physical pad numbers from NXP S32K358_IOMUX.xlsx (extracted from Reference Manual)
  - [x] Allocation script: `hardware/schematic/s32k358_pin_allocator.py`
  - [x] Report: `hardware/schematic/pin_allocation_report.txt`
- [x] Schematic review — all 232 inter-sheet labels verified, 0 mismatches
- [x] ERC pass in KiCad 9 (0 errors, 2 warnings — custom symbols only)
- [x] PCB layout (initial placement — `generate_pcb.py`, 280×200mm 4-layer, zones placed, user routes in KiCad)
- [x] Connector pinout documentation (Deutsch connectors, ADR-012, 13 connectors by routing zone)
- [ ] BOM finalization
- [ ] ~~ESP32-C3 on PDCM schematic~~ — superseded by ADR-015 (BLE on separate Key Node)
- [ ] Allocate 1 S32K358 STANDBY-wake-capable pin for Key Node wake line

### Phase 3c — Environmental Qualification + Architecture Rework (ADR-014/015/016) — blocks BOM + EasyEDA
Mount-anywhere: −40 °C to +125 °C ambient, cold crank to 4.5 V, 18 V sustained overvoltage, load dump. (24 V jump start out of scope.)

Decisions made 2026-12-01:
- [x] BLE placement → cab-mounted Key Node, CC2744R7-Q1, CAN FD + wake line (ADR-015)
- [x] Output stage → Infineon PROFET+2 smart high-side switches (ADR-016)
- [x] Logic supply → TPS55165-Q1 5 V buck-boost → Grade 1 3.3 V LDO (ADR-014)

Output stage (ADR-016):
- [ ] Per-load PROFET+2 part mapping (current class per channel, 1-ch vs 2-ch parts) — confirm Grade 1 per part
- [ ] Confirm PROFET PWM frequency OK for fans/blower; if not, document discrete exception for those channels
- [ ] Thermal budget for highest-current channels at 125 °C ambient
- [ ] Re-run S32K358 pin allocator for PROFET IN/DEN/DSEL/IS (replaces 46 gate GPIO + 46 shunt ADC)
- [ ] Re-check Deutsch connector pin ratings + J1 feed for high-side sourcing (ADR-012)
- [ ] Re-specify per-channel fuses (blade, battery-bus side of each PROFET), no PTC

Power / passives:
- [x] Logic rail: single +5V (no 3.3 V LDO) — NXP HDG supports VDD_HV_A/B = VREFH = 5 V
- [x] S32K358 V15 via on-chip SMPS (PMV48XPA, PMEG3020EPA, XGL4030-472MEC) — crank budget est. 0.32 A < 0.4 A
- [ ] Verify 5 V crank-time load on hardware (≤ 0.4 A at 4.5 V input)
- [ ] Replace IRF9540N RPP with AEC-Q101 P-FET or ideal-diode controller
- [x] Input protection redesigned: bidirectional SMCJ33CA bus TVS + fused/Schottky-protected LTC4380 surge stopper ahead of TPS55165-Q1 (Power sheet, PDCM Rev B)
- [ ] VEHICLE: verify 1998 alternator load-dump suppression; if none, fit central suppressor or protected alternator (PDCM is Test B rated)
- [ ] Check PROFET+2 VS load-dump / max ratings against bus TVS clamp (≤ ~53 V on ISO 7637 pulses, ≤ 35 V Test B)
- [ ] Re-specify main input fuse (no 10 A 1812 part exists)
- [ ] Replace crystal C326538 with AEC-Q200 16 MHz, −40/+125 °C
- [ ] Replace all aluminum electrolytics with AEC-Q200 polymer / hybrid polymer
- [ ] Specify MLCC dielectrics (X7R min, C0G for crystal load caps)
- [ ] Swap to DRV8876-Q1

Key Node (ADR-015):
- [ ] Add Key Node module ID + CAN range to silverado-platform
- [ ] Define Key Node ↔ PDCM CAN messages (auth event, RSSI, pairing mgmt, config)
- [ ] Define CMAC + freshness-counter scheme (S32K358 HSE ↔ CC2744 HSM), key provisioning
- [ ] Key Node board: CC2744R7-Q1, CAN FD transceiver, Grade 1 regulator, antenna, wake-line driver, connector

Schematic rework:
- [ ] KiCad: regenerate power_input (TPS55165-Q1), gate_drivers_a/b + output_stage_a/b → PROFET sheets
- [ ] EasyEDA power page: rebuild — LM2596/AMS1117/SMBJ16A/IRF9540N picks and topology no longer valid

### Phase 3d — EasyEDA Pro: new project "PDCM Rev B" (ARCHIVED 2026-12-04: finished at 12 layers (ADR-024), superseded by ADR-025, open items below are moot; built by Claude via EasyEDA API; project uuid b728d5e4cc084ed9adcc90cea92c3540)
Old V2-format project "PDCM - 3-13-2026" left untouched (read-only reference). New project in EasyEDA Pro V4.1.
- [x] MCU sheet (A2): S32K358 (personal-lib copy with PTD0/EXTAL/PTB5 name fixes), 20× 100 nF + bulk per NXP Fig. 25, V25 220 nF, V11 2.2 µF,
      VREFH ferrite filter, V15 SMPS (Q1/D1/L1/C22), 16 MHz ABM8AIG crystal + 2× 10 pF C0G, RESET_B (pad 167) 10k/10nF, TMS pull-up, TCK pull-down,
      Samtec FTSH-105 Cortex 10-pin debug (J1). Netlist verified: all 44 used MCU pads on intended nets, no unconnected passives.
- [ ] MCU sheet: assign remaining GPIO/ADC after PROFET pin allocation; NC flags on unused pins
- [x] Power sheet (A3): VBAT bus TVS D3, F1 → D4 → LTC4380 (U3) + Q2 surge stopper → VIN_PROT → TPS55165-Q1 (U2) → +5V. Netlist verified.
      MCU control/status nets still to allocate: PWR_PS (TPS55165 low-power mode, 100k pull-down = normal), PG_5V, SURGE_FLT
- [x] CAN sheet (A3): MCP2562FD-H/SN (U4, +5V VDD/VIO), CAN0_TX/RX ↔ U1 pads 49/50, STBY 10k pull-up (standby default), split termination 2×60.4 Ω + 4.7 nF,
      PESD2CANFD24VT-QR ESD, Key Node wake input (KEY_WAKE_N: PESD1IVN24L ESD, 10k pull-up, 10k series, 100 nF → KEY_WAKE_MCU). Netlist verified.
- [x] CAN termination: software-switchable per ADR-017 (any position in the chain)
- [x] H-Bridge sheet (A3): DRV8876QPWPRQ1 (U5), VM via F2 5 A + 100 nF + 2×10 µF, VCP 100 nF, CFLY 22 nF, PMODE=+5V (PWM/IN-IN mode),
      IMODE 20k (cycle-by-cycle chop, auto-retry), R_IPROPI 750 Ω + VREF 2.5 V → I_TRIP ≈ 3.3 A, IPROPI→HB_CS_ADC (1k/10nF), nFAULT 10k pull-up. Netlist verified.
- [ ] VERIFY NP246 encoder-motor running/stall current vs DRV8876 3.5 A limit (ADR-008)
- [x] VBAT transient strategy: Infineon-recommended 33 V TVS (D3 SMCJ33CA) + 2× Panasonic EEHZC1H101P 100 µF/50 V hybrid polymer (AEC-Q200, −55/+125 °C) on VBAT + 1× on HB_VM. ISO 7637-2 pulse 2a (49 A, 50 µs) → ~12 V rise → ~26 V peak, below TVS breakdown, PROFET 28 V and DRV8876 40 V.
- [x] Output sheets: Out-High (9× BTS7002-1EPP), Out-Med (7× BTS7008-2EPA), Out-Low-A/B (12× BTS7040-2EPA) — 28 devices, 47 channels, Infineon Ch.10 network, per-channel mini-blade fuse. All 28 blocks netlist-verified.
- [x] Pin allocation Rev B: `hardware/schematic/s32k358_pin_allocator_revb.py` → `pin_allocation_revb.json` / `_report.txt`. 115/115 signals, 21 spare pads (all ADC-capable).
      Reserved: PTA5 RESET_b, PTE13 VRC_CTRL (NC). 8 WKPU wake inputs, 16 eMIOS_1 PWM, 31 ADC (10/10/11 per instance).
- [x] MCU hookup in EasyEDA: 108 labelled stubs on U1; cross-sheet nets verified (47 IN, 28 ADC, DEN_H/M/L, PF_DSEL, HB_*, CAN0_STBY, CAN0_RX wake, KEY_WAKE_MCU, PWR_PS, PG_5V, SURGE_FLT) — 0 errors.
- [ ] Firmware: regenerate PDCMConfig_S32K358.h from pin_allocation_revb.json (old header is stale — discrete topology). Pins were re-allocated placement-aware on 2026-12-03 (ADR-023); HB_IN1/HB_IN2 now sit on eMIOS 1 and 0.
- [x] Inputs sheet (A2): 15 active-low switch channels (4.7k pull-up to +5V ≈1 mA wetting, PESD1IVN24L ESD, 10k series, 10 nF), BATT_ADC divider 100k/33k (20 V → 4.96 V),
      transfer-case position input with TPS7B4253-Q1 protected tracking sensor supply (SENS_5V tracks +5V/VREFH, short-to-battery proof), START_LED low-side driver (2N7002KQBZ, LED fed from +5V via 220 Ω short-proof). Verified.
- [ ] Connector sheet: re-check ADR-012 Deutsch PCB headers for high-side outputs + fuse-holder access
- [x] Per-channel fuse holders REMOVED (digital fuse = PROFET + firmware I²t software fuse; ADR-005 updated). Outputs verified: every load net = all PROFET OUT pins + 10 nF.
- [x] ADR-017 hardware: switchable split CAN termination (K1/K2 TLX9185A, Q3 2N7002KQBZ, CAN0_TERM_EN on PTA2/pad 124). Verified.
- [x] Connector system decided: TE Deutsch Autosport AS (ADR-018) — J1 VBAT stud, J2 GND stud, J3 AS222-21, J4 AS220-16, J5 AS218-32, J6 AS214-35, J7/J8 AS208-35 CAN IN/OUT
- [ ] Get TE customer drawings for AS222-21, AS220-16, AS218-32, AS214-35, AS208-35 PCB receptacles (insert contact coordinates + PCB tail pattern)
- [ ] Build EasyEDA symbols + footprints for the AS receptacles; Connectors sheet with contact-letter assignment
- [ ] OWNER: buy AS crimp tooling (ADR-018 table: M22520/2-01, M22520/1-01, positioners, M81969/14 tools)
- [x] Connector geometry captured: MIL-STD-1560C coordinates for 8-35/14-35/18-32/20-16/22-21 + TE drawing 603592 tail dims → `hardware/connectors/as_insert_arrangements.json`
- [x] ADR-019 Power Bank Module decided (CAN slave + hardwired CRANK_EN interlock). PDCM: heavy blocks removed, CRANK_EN added, MCU pins renamed — verified.
- [x] PWM command output drivers: BSP75N ×3 (U35–U37) + series/pull-down/ESD/readback network on Out-High — netlist-verified (ADR-019)
- [x] Allocator renamed in place (FAN/BLOWER_PWM, *_CMD_FB on freed PH1–3 ADC pads, CRANK_EN_IN, spares) — re-run, 116/116, no pad moved
- [x] Verifier updated (OUT+COUT, MCU+RIN, MCU+RADC+CSENSE) — all 23 PROFETs pass; DEN_H/M/L + PF_DSEL fan-out correct
- [x] AS connector footprints + symbols + devices (J4 AS222-21SN, J5 AS218-32SN, J6 AS214-35SN, J7/J8 AS208-35PN) — personal library, MIL-STD-1560C coords, TE 603592 tails
- [x] Connectors sheet (page 10): 77 contacts wired + verified (all 69 nets reach their circuits), 25 spares flagged NC; pinout → `hardware/connectors/PINOUT.md`
- [x] JTAG header renamed J1 → J9; Unique IDs + designators unique across all 547 parts
- [x] J1/J2 power entry: enclosure studs + internal lead → Würth 74650195R REDCUBE THR (M5) on PCB; on Connectors sheet, all 9 pins VBAT / GND verified (ADR-018)
- [ ] Enclosure print material (ADR-020: printed aluminum vs PA12 vs hybrid) — owner
- [x] PCB started (ADR-021): 6 layers, schematic imported (549 parts, nets verified: only the 108 NC/spare pads are netless), 120 × 105 mm outline, first-pass two-sided placement (137 top / 412 bottom), DRC 0 clearance errors
- [x] PCB placement refinement (ADR-021): PROFET slot optimisation, MCU decoupling/SMPS/crystal/JTAG, power column in flow order, CAN, input rows, H-bridge pocket, mounting holes, silkscreen → assembly layers. DRC 0 clearance errors.
- [x] Routing prep: inner planes (Inner1/4 GND, Inner3 VBAT), 12-via arrays under every PROFET VS pad + 36 under the MCU pad, J4 pinout swap (seat heaters to outer ring). Rule-config API refuses edits (overwrite returns false) → per-net widths via pours, not router rules.
- [x] Ring floorplan (owner chose it): 132 × 112 mm, J4/J5 rings, high-current outputs 12–17 mm from contacts, DRC 0 (ADR-021 floorplan v2)
- [x] J4/J5 pinout re-optimised for the ring (matching + crossing removal) — schematic/PCB/PINOUT.md
- [x] Output corridors: 19/41 connected incl. all 10 high-current outputs; DRC 0
- [x] Remaining 22 low-current outputs + TC_MOTOR_A/B: 1.0 mm tracks (custom A* router, `OUT_1MM` net rule), twin vias at the 2 layer changes, bridge fills pin-fill → stitching vias; VS_SEATHTR link (PH9 → PM7). **All 41 outputs connected, DRC 0** (ADR-021)
- [x] Power fan-out: every SMD VBAT/GND pad via'd to the planes, DRC-verified (EasyEDA's DRC false-flags some plane vias — workaround in ADR-021)
- [x] Design rules: JLC preset forked into a custom config through the API (pass the config object alone); `OUT_1MM` / `OUT_VIA` rules on the 24 routed outputs
- [x] **8-layer stack-up** (owner-approved, ADR-022): Inner5 signals, Inner6 GND plane added; DRC 0
- [x] J6 inner GND contacts: 37 → contact 18 up the 90° channel; 24 (TC position sensor return) = own unbranched 0.2–0.3 mm trace down the 270° channel to C207's GND pad (ADC filter cap = analog ground point). Input-diode GND row (D51/D47, D48/D44) linked to accepted vias without touching the sensor trace. **GND/VBAT/VS_SEATHTR fully connected, all 41 outputs connected, DRC 0 clearance errors.**
- [x] MCU fan-out (U1 HDQFP-172): 68 inner-row escape vias (rows A/B), 2 corner escapes, 17 bottom decoupling caps under the pin rows on a bottom GND ring, outer V15/V25/V11 caps on Top, crystal X1 re-laid (no crossing), DRC 0 clearance errors (ADR-021 "MCU fan-out")
- [x] Logic-supply power section routed (TPS55165 orientation fixed, F1 reversed, LTC4380 cluster re-placed with Kelvin sense, doubled vias on the 1.5 A path); 24 via-in-pad GND vias moved out (ADR-021 "Logic-supply power section")
- [x] MCU power distribution (+5V ring on Inner5, V15/V11/VREFH lanes); all MCU rails single islands
- [x] PROFET cluster template fix: all 23 clusters rebuilt with corridor reservation; local IN/DEN/DSEL/IS nets routed (ADR-021 "Signal routing")
- [x] MCU fan-out ring N/E/S: 67 tips fanned to 3 staggered via rows (r ≈ 15.8–19 mm); J9 +3.5 mm N, U4 +2.2 mm E; DRC 0 clearance errors
- [x] Buses PF_DSEL/DEN_L/DEN_M, West ADC lines, SW_START_BTN/INTERIOR/FUELPUMP routed; V15 SMPS switching group (Q1/C24/D1) moved west to free three West tips (ADR-021); DRC 0 clearance errors
- [x] (historical) 15 MCU nets still open: RADAR, PARK_SENS, BATT_ADC, PL11_ADC (East corner); FAN2_PWM, WIPER, SURGE_FLT, SW_REVERSE (South); SW_WIPER_INT, DRL, TC_POS_ADC, PM7/PL9/PH7_ADC (West); CAN0_RX. Plus PM2_GND, SWIN_START_BTN and 4 GND items. DRC shows 0 clearance errors.
- [x] Clean re-route pass. All MCU-net copper outside the fan ring was ripped (3,171 objects, snapshot kept in the EasyEDA tab's localStorage `__pdcm_prerip_u1`) and re-routed hardest-first with costlier vias. An accept/reject rip-up search followed: each attempt was rolled back if the open count rose. Vias went from 4.1 to 3.4 per net. Result: 100/112 MCU nets connected, DRC 0 clearance errors.
- [x] GND fully connected. The long-standing GND ratline was U1.168, an MCU outer-row GND pin with no via. It now has one at (−5.62, +10.75), after RESET_B's Inner2 lane was jogged 0.25 mm to make room. SWIN_START_BTN, CRANK_EN, PL5_ADC and the R264.2/C30.2 GND ties are done.
- [x] East-corner mini-fan: GPS_CELL/PARK_SENS/CRANK_EN/CAM_SIDE/RADAR got slot vias at rows 16.6/17.25/17.9 via a backtracking row search. South: C16's V15 drop moved off WIPER's line; FAN2_PWM got an Inner2 lane (45° jog between the START_LED and V15 escape vias). CAN0_L restored. U4/CAM_SIDE conflict resolved.
- [x] PM2_GND connected (Top, along U16's package edge to the existing PM2_GND via). DRC clean.
- [x] MCU pins re-allocated by placement (ADR-023). Done in this order:
  1. Allocator ILP.
  2. MCU sheet relabelled and verified against the netlist.
  3. PCB import with "Also update track's net" unticked.
  4. Fan-outs renamed, or built new for pins that were unused before.
  5. Fan-out ring completed on N/E/S.
  6. Power copper moved out of the new escape lanes: GND-ring stitching, the +5V spur and pin 128's link, C14's V15 drop, the V11 Top hop.
  Pads 56/126 are blocked (no legal escape), so HB_IN1 moved to pad 64 and AC_CLUTCH_IN to pad 93.
- [x] West capacity: ten west pads were blocked (no channel past the SMPS, crystal and VREFH filter), and with `--keep` those ten signals moved to free S/E pads (ADR-023). Schematic and PCB were updated and verified. Five of them routed at once.
- [x] **Done 2026-12-03 (ADR-024):** at 12 layers, all 105 MCU nets connected, full DRC empty, saved. Before the move to 12 layers it stood at 97/105:
  - PM7_ADC (pad 94; its cluster-local C125–R133 link is done).
  - Boxed in at the U1 tip: CAM_REAR_IN 98, AMP1_IN 112, PL5_ADC 114, AMP2_IN 138, SW_WIPER_INT 62.
  - DEN_L (R160 branch) and DEN_M (R88/R96/R104/R112 branches).
  - Interactive routing was tried through the browser (ADR-021):
    - "Around" mode finds no legal path for these nets.
    - "Around & Push" shoves other copper into hundreds of clearance violations.
  - What's left needs room:
    - Local re-placement at the PROFET cluster rows for the DEN_L/DEN_M branches, e.g. move a cluster resistor or swap a cluster's passives to Top.
    - Clearing around the five boxed-in U1 tips by re-routing their neighbours in a planned order.
    - Or a human with push-and-shove who fixes DRC as they go.
  - Don't use automated rip-up without a full open-net check; it cascades. Revert by closing the PCB without saving and reopening it.
- [ ] Route quality: check vias per net and length after everything connects. Old ring fan-outs and new straight stubs are now consistent.
  - [ ] East/South tips blocked by decoupling copper. RADAR/CRANK_EN/GPS_CELL/PARK_SENS/BATT_ADC/PL11 at the C15/U1.105–107 corner; LOBEAM_R/TURN_L/HTR_MASTER/WIPER/SURGE_FLT at the C16/V11/V15 vias on the south.
  - [ ] West side (crystal + V15 SMPS band): SW_START_BTN, SW_WIPER_INT, INTERIOR, DRL, FUELPUMP, SW_HIGH_BEAM, TC_POS_ADC, PL12/PM7/PM4/PM1_ADC, PH5/7/8_ADC
  - [ ] FAN2_PWM + PL9_ADC have no fan-out lane yet
  - [ ] Buses PF_DSEL / DEN_L / DEN_M; EXP1_IN, FUT_MOD_IN, CAM_REAR_IN, SW_TURN_L/R, CAN0_RX
  - [ ] Locals PM2_GND, SWIN_START_BTN; GND plane pick-ups (rebuild pours)
  - [ ] Shorten the long detours (BRAKE_L_IN 91 mm, EXP3_IN, AMP1_IN, EXP2_IN, HU_EN_IN); check PMOS_CTRL (V15 gate drive) stayed short
- [ ] Then Top/Bottom GND fill + stitching; final DRC
- [ ] Review the other power stages the same way before routing near them: DRV8876 (HB_VM 3.5 A, charge pump), V15 SMPS (Q1/D1/L1 switch loop), TPS7B4253 sensor supply
- [ ] Silkscreen: re-place designators of the parts moved by the MCU fan-out (C1–C30, X1, C6, C10)
- [x] JLC quotes done; 12 layers chosen (ADR-024). Moot now (ADR-025).
- [ ] PCB: confirm AS flange outline (lid packing) + mounting-hole positions with the enclosure design
- [ ] Power Bank Module: PARKED — owner doesn't know the heavy loads yet (fans/blower/light bar/accessory currents)
- [x] ERC (strict, all 10 sheets): 0 errors. Fixed: 2 dangling stubs left from the PH6 delete (ACC_IN, PH6_GND); 83 intentional open pins flagged NC (20 unallocated + 4 spare + VRC_CTRL MCU pads, J9 key pin 7, TPS55165 SS_EN = spread-spectrum on, PROFET n.c. pins 5/6/7/11, TPS7B4253 NC 2/7 — each checked against its datasheet)
- [ ] Cosmetic ERC: 759 NETOBJECTONGRID (PROFET-block passives on a 52-unit pitch, off the 0.05" snap grid — connectivity verified; fix = move part + redraw its stubs, then re-verify) and 14 ONENETNAME (repeated same-name labels in MCU decoupling banks)
- [ ] PCB layout (after J1/J2 power entry + board outline/enclosure decisions)
- [ ] Before fab: cross-check AS footprints against TE's AS insert drawings
- [ ] Spare MCU pads (2, 146, 56, 61 + 20 unallocated): no-connect flags or test pads — decide at ERC
- [ ] Power Bank Module: new EasyEDA project — high-current switch selection, S32K3x MCU, CAN, connectors, CRANK_EN input
- [ ] Firmware: software fuse (I²t per channel, config-over-CAN), role/instance/bus_end config, UID commissioning
- [ ] silverado-platform: CAN ID blocks per PDCM instance + same scheme for all modules; daisy-chain connector standard
- [x] DECIDED: switch inputs are switch-to-ground (active-low), PDCM supplies pull-up (owner will rewire switches)
- [ ] H-bridge (DRV8876-Q1), switch inputs, connectors
- [ ] Verify J1 FTSH-105 footprint pad numbering vs Samtec odd/even before layout

### Phase 3b — EasyEDA Pro Schematic (SUPERSEDED by Phase 3d — V2 project, read-only)
Parallel schematic build in EasyEDA Pro (browser-based EDA, LCSC/JLCPCB integration).
Same circuit design as KiCad reference, different tool for PCB fabrication path.

- [x] Schematic1 — Power input ✅
  - [x] All 10 components placed (Q1, R1, U1, U2, D1, D2, L1, C1-C3) with LCSC parts
  - [x] Designators verified (Q1, R1, U1, U2, D1, D2, L1, C1, C2, C3)
  - [x] Main power chain wired (Q1 RPP → U1 buck → U2 LDO, all caps, catch diode)
  - [x] Power port symbols (VBATT, +12V, +5V, +3.3V, GND) on all rails
  - [x] U1 fully wired (VIN, OUT, FB, ON#/OFF, both GND pins)
  - [x] U2 fully wired (INPUT, OUTPUT, ADJ/GND)
  - [x] D1 (SMBJ16A TVS) wired on +12V rail to GND
  - [x] R1 (100kΩ, LCSC# C149504) gate resistor — Q1 gate to drain
  - [x] VBATT net label on battery input (separate from +12V protected rail)
- [ ] Schematic2 — MCU (S32K358GHT1MPCST, HDQFP-172) — **in progress**
  - [x] S32K358 placed (LCSC# C26402870), symbol edited to add missing nRESET (pad 124)
  - [ ] FIX: pad 124 is PTA2, not nRESET (NXP IOMUX). Rename pin in device; RESET_b is PTA5 = pad 167 — move R/C reset network to pad 167
  - [ ] Pin allocator: reserve PTA5/pad 167 for RESET_b (currently assigned to GATE_GPS_CELL)
  - [x] Crystal circuit — X1 (CITIZEN 16MHz passive, C326538) + C11/C12 20pF load caps wired
  - [x] Reset circuit — R1 (10kΩ) pull-up to +3.3V + C1 (100nF) filter cap to GND wired
  - [x] All 16 components placed (U3, X1, C1-C12, R1, H1)
  - [ ] Decoupling caps wired to MCU power/ground pins
  - [ ] Power port symbols on VDD_HV_A/B (+3.3V) and VSS (GND)
  - [ ] Net labels on internal regulator pins (V25, V15, V11, VDD_DCDC, VREFH)
  - [ ] JTAG header (H1) wired to PTC4/PTC5/PTA10/PTA4
  - [ ] Designator audit (C1 may conflict between reset filter and decoupling)
- [ ] Key Node wake-line input (BLE itself is off-board — ADR-015)
- [ ] CAN bus transceiver (MCP2562FD)
- [ ] Output stages (PROFET+2 smart high-side switches — ADR-016)
- [ ] H-bridge (DRV8876)
- [ ] Switch inputs
- [ ] Connectors

### Phase 4 — S32K358 Toolchain & HAL
- [ ] Set up NXP S32 Design Studio + RTD SDK
- [ ] Acquire PEmicro Multilink or Lauterbach JTAG debugger
- [ ] CMake build system
- [ ] Implement S32KHAL.cpp (GPIO, ADC, PWM, CAN FD, SWT watchdog, HSE CMAC, STANDBY)
- [ ] Simplify CurrentSense — direct ADC reads (remove MUX stepping)
- [ ] Simplify GateDriver — all direct GPIO (remove expander path)
- [ ] Simplify SwitchInput — all direct GPIO (remove expander reads)
- [ ] Clean HAL interface — remove SPI/expander/MUX functions, add HSE CMAC + low-power
- [ ] Build verification (all modules compile for S32K358)
- [ ] Lockstep mode validation for brake monitoring

### Phase 4b — Vehicle State Machine & Auth (ADR-013)
Design doc: `docs/plans/2026-03-25-vehicle-state-design.md`

#### Step 1: Foundation — Types, Config, HAL extensions
- [ ] Add VehicleStateEnum, AuthLevel enums to PDCMTypes.h
- [ ] Add VehicleConfig struct (all tunable params with defaults) to PDCMTypes.h
- [ ] Add PDCMTiming constants for new rates (vehicle state CAN, battery status, BLE poll)
- [ ] Add PDCMVoltage::DEEP_SLEEP_MV (11800) and WAKE_VOLTAGE_MV (12400) thresholds
- [ ] Add HAL interface: CMAC verify/generate via S32K358 HSE (authenticated Key Node / DDM / HMI frames)
- [ ] Add HAL interface: low-power (enter_standby, configure_wake_gpio, configure_rtc_wake)
- [ ] Add HAL interface: flash config (read_config, write_config) for tunable parameters
- [ ] Allocate 1 STANDBY-wake-capable S32K358 pin for Key Node wake line in PDCMConfig_S32K358.h

#### Step 2: BatteryMonitor extensions
- [ ] Add deep-sleep threshold check: `is_deep_sleep_low()` (below DEEP_SLEEP_MV)
- [ ] Add sustained-low-voltage timer (must stay below threshold for DEEP_SLEEP_HOLD_MIN)
- [ ] Add `voltage_recovered()` check (above WAKE_VOLTAGE_MV)
- [ ] Remove hardcoded 12600mV placeholder in S32K358 path (implement real ADC read)

#### Step 3: VehicleState module — core state machine
- [ ] Create VehicleState.h — public API: init(), update(), state(), auth_level(), is_start_authorized()
- [ ] Create VehicleState.cpp — 7-state machine (DEEP_SLEEP → LISTENING → AUTHENTICATED → ACCESSORY → RUN → CRANKING → SHUTDOWN)
- [ ] Implement LISTENING → AUTHENTICATED transition (BLE wake GPIO interrupt)
- [ ] Implement AUTHENTICATED → ACCESSORY transition (door open from DDM CAN or button press)
- [ ] Implement ACCESSORY → RUN transition (button press + brake)
- [ ] Implement RUN → CRANKING transition (button press + brake, momentary with timeout)
- [ ] Implement any → SHUTDOWN transition (long press or normal off)
- [ ] Implement SHUTDOWN sequence (send 0x358, wait for HMI ACK 0x415, timeout, → LISTENING)
- [ ] Implement LISTENING → DEEP_SLEEP transition (sustained low voltage timer)
- [ ] Implement DEEP_SLEEP → LISTENING transition (voltage recovery or RTC periodic check)
- [ ] Implement AUTHENTICATED → LISTENING timeout (AUTH_TIMEOUT_S, no action taken)
- [ ] Implement ACCESSORY → SHUTDOWN timeout (ACC_TIMEOUT_MIN, prevent dead battery)

#### Step 4: Key Node CAN protocol (ADR-015)
- [ ] Define Key Node ↔ PDCM CAN FD protocol (commands, responses, auth events) — CMAC + freshness on auth frames
- [ ] Implement BLE message parser in VehicleState (parse auth complete, RSSI, device ID)
- [ ] Implement BLE command sender (start scan, stop scan, pair device, unpair)
- [ ] Handle BLE module not responding (fault, fallback to NFC/PIN only)

#### Step 5: Config-over-CAN
- [ ] Implement config flash storage (read defaults → override from flash on boot)
- [ ] Implement 0x35D Config Update CAN handler (param_id + value → validate → store → apply)
- [ ] Implement config read-back CAN response (tuning app can query current values)
- [ ] Define all 12 tunable parameter IDs (AUTH_TIMEOUT_S through DEEP_SLEEP_CHECK_MIN)

#### Step 6: Update existing modules to use VehicleState
- [ ] PowerManager — replace key_position() checks with VehicleState::state() checks
- [ ] PowerManager — HeadUnit enable controlled by VehicleState (not key switch)
- [ ] PowerManager — fuel pump prime triggered by RUN entry, not key edge detection
- [ ] LightController — welcome/goodbye triggered by VehicleState transitions
- [ ] LoadShedder — add DEEP_SLEEP cascade tier (shed DDM/PDM at critical battery)
- [ ] CANManager — add 6 new publish functions (0x358–0x35D)
- [ ] CANManager — add 4 new consume callbacks (0x415, 0x416, 0x417, DDM messages)
- [ ] CANManager — update publish_power_state() to include vehicle state in payload
- [ ] main.cpp — add VehicleState to init (Layer 2, after BatteryMonitor) and scheduler
- [ ] main.cpp — remove Arduino.h include, prepare for bare-metal main()

#### Step 7: Platform submodule updates
- [ ] Add new CAN IDs to VehicleCAN.h (0x358–0x35D, 0x415–0x417)
- [ ] Add new message structs to VehicleMessages.h (VehMsgVehicleState, VehMsgBattStatus, etc.)
- [ ] Add DDM/PDM module IDs and CAN ranges to ModuleIDs.h and BusAllocation.md
- [ ] Update BusAllocation.md with all new PDCM and HMI messages

#### Step 8: Key Node firmware — CC2744R7-Q1 (separate build, TI SimpleLink SDK)
- [ ] CC2744R7-Q1 project setup (TI SimpleLink SDK)
- [ ] BLE scanning + device filtering (whitelist by bonded device)
- [ ] Challenge-response auth protocol (nonce exchange, ECDSA or AES-CMAC)
- [ ] RSSI threshold reporting (configurable from PDCM over CAN)
- [ ] Wake GPIO assertion on auth complete
- [ ] Low-power scan mode (~15mA target)
- [ ] CAN command interface (pair, unpair, scan start/stop, status query)
- [ ] Paired device storage in CC2744 flash, keys in HSM (up to 8 devices)

### Phase 5 — Prototype Build
- [ ] Order remaining components (all parts — none on hand; AEC-qualified per ADR-014)
- [ ] PCB fabrication (PDCM + Key Node boards)
- [ ] Component assembly
- [ ] Power-on smoke test
- [ ] Individual channel verification (each PROFET channel + diagnostics)
- [ ] Current sense calibration (per-channel PROFET kILIS ratio)
- [ ] Key Node CAN + wake-line test, CMAC verification
- [ ] BLE pairing and proximity detection bench test
- [ ] CAN bus integration test with ECM

### Phase 6 — Firmware Integration
- [ ] Switch input bring-up (stalk reading, debounce tuning)
- [ ] Lighting bring-up (headlights, turns, brakes, interior)
- [ ] Power output bring-up (fuel pump, fans, A/C, horn, wiper)
- [ ] 4WD bring-up (H-bridge, position sensor calibration)
- [ ] Current sense calibration and overcurrent threshold tuning
- [ ] Brake state validation (50ms BOP path latency)
- [ ] CAN message validation (all 15 published messages)
- [ ] CAN callback validation (all 10 consumed messages)
- [ ] Load shedding testing (including DEEP_SLEEP cascade)
- [ ] Welcome/goodbye lighting sequence tuning
- [ ] Fuel pump prime-and-timeout validation
- [ ] VehicleState full lifecycle test (DEEP_SLEEP → LISTENING → AUTH → ACC → RUN → CRANK → SHUTDOWN → LISTENING)
- [ ] BLE walk-up-and-drive latency measurement (target: doors unlock before hand on handle)
- [ ] HeadUnit preemptive boot timing (SC7 resume < 3s, cold boot splash < 5s)
- [ ] Dead phone NFC backup flow test (NFC tap → door open → PIN → start)
- [ ] Deep sleep entry/exit test (sustained low voltage → sleep → recovery → wake)
- [ ] Config-over-CAN test (PC tuning app → change param → verify behavior change)
- [ ] S32K358 STANDBY wake latency measurement (target: <10ms to full run)
- [ ] ACC timeout test (30 min sitting in ACC → auto shutdown)
- [ ] DDM/PDM CAN integration (lock/unlock commands, door ajar, NFC auth)

### Phase 7 — Production
- [ ] Environmental testing (-40°C to +85°C)
- [ ] Production BOM and cost analysis
- [ ] Vehicle installation
- [ ] BLE range tuning in-truck (RSSI threshold for reliable unlock distance)
- [ ] Welcome/goodbye light timing tuning in-truck
- [ ] Deep sleep threshold tuning (real-world battery drain characterization)
- [ ] PC tuning app — PDCM config page (all 12 tunable parameters)
