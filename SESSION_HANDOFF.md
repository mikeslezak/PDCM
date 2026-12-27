# Session Handoff — PDCM

> This file is automatically updated by Claude at the end of each development session.
> Claude reads this at the start of every session to pick up where we left off.
> **Do not edit manually** unless you want to steer the next session in a specific direction.

## Latest (2026-12-27): the module has two plugs now, new order files are in the carts (ADR-062)

**Where the order stands:**
- **PCBWay** (entered 2026-12-27, being checked for 1 to 2 days, then "Awaiting Payment"): the module as one finished board (US$114.47 for five bare ones, US$88.00 for assembling one), tray with four brass inserts and cover (US$20.16); from the day before two finished switch boards (US$135.26) and their printed parts (US$7.47). Together US$365.36 before parts and shipping. If they ask about the snap-off holes of the switch board: yes, wider is fine.
- **Mouser** (C$179.48, 37 lines, all in stock, free shipping): can be ordered. DigiKey is empty: what was left there would have cost shipping.
- Nothing is paid. Claude fills carts and never pays.

**What the owner decided on 2026-12-27:**
- **Two plugs instead of three:** "could we drop one of the other plugs? So we would have power plus other wires running through that one plug and then one more plug for whatever's left". TRUCK is a Molex 14-way hybrid with four big contacts, DASH the 16-way. "Yes go ahead."
- "I want the lid to be held on with screws but no nuts": four M3 screws into brass inserts in blind holes; PCBWay sets them.
- They asked whether motor current beside the small wires disturbs them. Answer: a little, and it is dealt with (ADR-062 item 2); the bench test for it is in the TODO.
- "Two switch boards is fine", "Are there off the shelf sockets for the other two plugs we can just solder on?" (yes, both are on the board), "Your 3d rendering of the connectors looks way off" (Molex's own models are in the pictures now).
- **No plugs between two pieces of harness** until it is laid out in the truck. Claude's 8-way plug for the firewall is out of the cart and the papers.
- **Fewer spares:** C$338 at Mouser "seems insanely high". Two or three of each plug now, everything in one cart.
- **The park lamp wire is out:** "it seems off to me. Isn't this just running off our lighting system design?" The switch's brightness comes from our own lighting system; until that exists from the dash dimmer alone (build spec, section 3).
- "Run more reviewers so it more thoroughly reviewed ... Like 6": seven read the two-plug version from scratch, each one part of it, and six of them the corrected one. All: it can be paid. What they found and what became of it: `hardware/tccm/reviews/v7-summary.md`.
- They would like exactly one board, not five ("if the single finished one doesn't work it doesn't make sense to have four"), and asked for PCBWay against JLC. Result: five bare boards is the least at both, the four spare ones cost about US$10; PCBWay builds one finished module for about US$300 to 330, JLC two for about US$380, without both Molex sockets, a week faster. Recommended: PCBWay, unless they say otherwise. Later series: ask JLC again.

**Decided the day before, still in force:** plugs out of the edge, not the face. Mounting like OEM interior modules. No service plug outside, a USB-C inside; a computer shifts it like a scan tool, without a button. Plain nylon (`hardware/tccm/reviews/material-audit.md`). The Park/Neutral wire and the road speed wire as backups for the network. Three temperature exceptions: laptop port +85, sockets +105, bench LED +100 °C. All sound belongs to the HMI (ADR-063), and the HMI is built from scratch, not on the Jetson.

**What exists now** (silverado-platform `hardware/tccm/board/`, start with its README):
- Everything comes from `design.py` (board) and `case.py` (case): schematic, placement, routing, order files for PCBWay and JLC, print files, pictures, the owner's sheet (`order/tccm-owner-sheet.pdf`).
- 90 x 72 mm with a tongue of 64 x 10 mm under the sockets, 4 layers, 245 parts, all fitted by PCBWay; case 120 x 96 x 23 mm, 31 high over the plugs.
- seven independent reviews of the two-plug version and a second look by six: it can be paid (`hardware/tccm/reviews/`).
- The wire register (harness manual) names the new plugs and holes; its builder fails if it and `hardware/tccm/leads.csv` disagree.

**Slips worth remembering:**
- Answers written between tool calls never reached the owner ("You never actually answered any of my previous questions"). Start the long job in the background and end the turn with the answer.
- Claude told the owner that the printed locks "have to bend without breaking" and picked the plastic for that. The part that bends is on Molex's plug; ours was a fixed catch. The owner doubted it, and the doubt led to the better design. Look at the drawing before giving a reason.
- A screw's hole was measured, its head never: the front screw of the cover wouldn't have gone past the raised part (last independent check). Rulers have to follow the whole thing on its way in.
- Printing the sockets was built and reviewed three times before anybody asked whether the maker sells them. Ask that first.
- The pictures showed the bought sockets as plain boxes, and the owner called them "way off". With Molex's own 3D models in their place the test found that the sockets' feet stood on the tray's front wall, and the independent check then found that they had only 1.7 mm of board under them. The board has a tongue under them now. Use the maker's model from the start, in pictures and in the fit check; a stand-in shows only what one already knows.
- The first speed input let only slow signals through (100 kohm in the harness with 10 nF at the plug). The independent check found it on the evening of the order.
- Claude added a push button as a safety idea without asking whether it was wanted. A safety feature that gets in the way of what the owner wants to do needs a word before it goes in.
- Claude told the owner that mixing up the two power plugs "does nothing". An independent reviewer showed that it would have run the motor. Don't promise a protection before somebody else has tried to break it.
- GM's pages for this truck are the "Selectable 4WD" ones (GM SI 186090, 186111), not 466334.
- A check with loose limits hides mistakes: "lock 4.0 to 5.0 mm wide" passed a lock that would never have latched.
- KiCad quietly renames copper that touches a pad, so a short can pass its rule check. `gen_pcb.py` compares every track with what was ordered.
- Claude had put in a wire to the truck's park lamps, though the switch belongs to our own lighting system. The owner saw it at once. Before adding a wire to the old truck, ask which of our own systems will know the same thing.
- "Finds every crossed wire", "nothing breaks", "no single one": three such sentences in the papers were wrong, and a reviewer proved it by trying all exchanges on paper. Write what was tried, not "every".
- Black solder mask costs the strips between fine pins (PCBWay: 0.22 mm in black, 0.19 in green). Pick the colour after the pitch.
- Claude wrote its own choice of a connector down as a decision, in five papers and a cart. A new plug is the owner's decision.
- A reviewer's numbers belong to the thing he read: his voltage limits fit the module, and on the bench rig, with other resistors, they would have stopped every blocked shift. Check against the logs first.
- PCBWay's first assembly line costs US$29, every later one US$88: don't enter a line again for a small change.

**Next:**
1. The owner orders Mouser and, once PCBWay has checked the files, pays there.
2. Load the bench program on the Uno before the next bench day (TODO).
3. The module's first program: NXP's reference manual needs the owner's login; rules in the board's README, section 6. The programmer is in the Mouser cart.
4. When the board arrives: README section 3, steps 1 to 9 need no program.

## Earlier (2026-12-26): the 4WD switch is our own board, drawn and ready to order (ADR-061)

**What the owner decided, 2026-12-25:**
- The transfer case module's sizes come from GM's stock circuits, no more readings ("we can just match the stock circuits"). A brown park lamp wire was added so the lights can't mistake a dimmed dash for "lights off".
- "Make a custom 4x4 switch pcb with high end parts", the first piece of the addressable cab lighting. Audited first (four independent reviews); Claude's own "smart switch" idea lost.
- The first board fits the aftermarket three-button housing; the truck's original switch stays closed until the engine swap.
- "just build the damn board": the go. No more measuring asked of them.

**What exists now** (silverado-platform `hardware/switch4wd/board/`):
- Schematic and board in KiCad, both from one file (`design.py`); own router; checks with planted mistakes; order files for JLC with every part in stock there except the lights, which JLC orders in; printed light inserts in two heights and button pads in three.
- `order/switch4wd-owner-sheet.pdf`: the owner's five pages. The order is theirs.
- The transfer case module's plan follows it: 48 signals, 7 switch wires, a second transceiver, a 4-way service plug, 80 s motor timer, and the audit's other gaps closed.

**Slips worth remembering:**
- Claude changed the approved five lights to six during layout and didn't say so; the owner noticed in the picture and asked. Say it when something approved changes.
- The windows of the cover were assumed to sit over the old lights. The photo of the board in its base settled it: the base is 89.6 mm long and the board sits off-centre in it.
- The first resistor choice isn't sold in small numbers anywhere. Look up stock before fixing a part number.
- An independent reviewer found what Claude's own checks could not: hole J was ground, and in the truck's old plug J is the live dash light feed. Always have a finished board read by somebody who didn't draw it, before it is ordered.

**Next:**
1. The owner orders the switch (sheet, or README section 1).
2. The transfer case module's own schematic and board. Before the schematic is final: NXP's reference manual (download needs the owner's OK), a sounder rated -40 to +125 C, the two plugs, a programmer.
3. A small program that lights the six LEDs before the module exists.
4. Bench, for the program only: 4LO with the shaft turned between shifts, front yoke twist back to 2HI, one 30 s refusal, battery volts, front axle seconds. The case was left in 4LO at +118; whether MOTOR POWER is off hasn't been confirmed.

## Earlier (2026-12-24): the donor transfer case shifts from the 1998 buttons, on the bench

**Bench day** (owner at the bench, Claude driving the Uno from the PC). Stages 4 to 7 of the bench manual passed, apart from the shift motor's amps (no DC clamp meter yet).
- **It works end to end:** 1998 4WD switch, relay board, Uno, motor driver, the donor NQF case, and back to the switch's lamps. 56 shifts from the buttons, 56 good. All four ranges were confirmed at the yokes by hand.
- **Numbers for the real controller** (all in `transfer-case-controller.md`, sections 6 and 13, and in TODO):
  - counts: 2HI -1211, 4HI -784, N -294, 4LO +120; hard ends at -1268 and +192; 4.42 counts per degree of GM's angle;
  - 48 positive drives toward 2HI, direction line low;
  - encoder lines: about 570 Ω to ground when low, 6.1 kΩ when high, so a pull-up to 5 V must be 1.8 to 3.4 kΩ (3.3 kΩ is fitted);
  - going into 4LO the gears met tooth to tooth in 7 of 10 shifts from the buttons and needed a second or third, harder push.
- **Owner's rule for the lamps:** the range the case is in has its lamp on the whole time the truck is on. The rig's program follows it now, also while another range waits or is refused.
- **Slips worth remembering:**
  - 4.7 Ω resistors were fitted for 4.7 kΩ. Both signal wires then read 5 V and the manual's check called that good. The test program now fails it; the manual still has to be changed (TODO).
  - The owner works ahead of the cues: a button may be pressed, or MOTOR POWER on, before Claude says so. Read the state first, and leave watchers running in the background.
- **Where it stands:** case in 4HI, button control off, new program on the Uno. Next: 4LO about ten times with the extra pushes, one full refusal while watching the lamps, then back to Stage 3 for the ECM (step 3.5 on). A PC restart before 3.11 was suggested on 2026-12-23 (memory leak in Killer Control Center).
- Rig logs: `can-captures/tc-rig` in the owner's home folder.

**Same evening: the transfer case module's chip (ADR-060).**
- The owner asked whether the board can be built now. Answer: enough to design it, not to order it; TODO lists what's missing (motor amps, front axle, Neutral and speed from the truck, encoder and lamp current).
- **The chip is an NXP S32K142, 64 pins.** Claude first offered the TC397 "because the page is drawn", then 100 to 144-pin parts. The owner turned both down: "sized appropriately for the functions ... Not some default", "still way too big". Their rule: quality manufacturer, temperature range, does the module's functions.
- **Build spec: silverado-platform `specs/tccm-module.md`.** Pins, wires, checker and audit: `hardware/tccm/`.
- **The package** (owner): one neat box that does everything the rig does, one lead to the switch, one to the main harness, backlight accounted for. The backlight and the switch's 12 V feed were missing from the pin plan; both are in, and `check_pins.py` now matches wires to pins.
- **Audit** (owner: "with a fine toothed comb", "the best we can design", not GM's or a year's way). Two independent reviewers found what Claude's own pass missed: blind shifts with a dead encoder, a shift when the lever only passes Neutral, a pulse counter that drifts, a supply chip whose watchdog is off from the factory, a motor drive that would have lost its low-speed force. All reproduced or checked in the data sheets. The bench program is fixed for the first one; **load it before the next shifts**. The rest are failing tests in `tools/tc_rig/sim/truck_tests.cpp`.
- **Second look, same night.** Claude checked its own fixes against GM's page and pictures for this exact case (GM SI 2372516), and eight more mistakes came out (audit rows 13 to 20). The facts that decide the program: a cam pushes the 4HI collar in, only a spring pulls it out, the 4LO fork moves through a spring, and case Neutral still ties the front and rear shafts together.
- **All solid state** (owner: "make sure everything in this module is solid state"). `check_pins.py` refuses a relay.
- **Functions** were picked from a study of the best factory systems: `hardware/tccm/research-4wd-behaviour.md`, audit section 4. Value review: warm-up of the front axle in winter, a monthly axle exercise, a check of the end of travel at the first shift, words on the future cluster.
- **Lesson:** Claude asked the research agent to wrap up early. The owner: "Why would you tell that audit to wrap up? let it finish properly". The full run changed the lamps, the axle's hold circuit and the position check. Let it run, and say it is still running.
- **Owner, closing the night:** "This looks good. I think your recommendation are solid. Close out for tonight we will work on the remaining tests tomorrow and then get to work on laying out the pcb." So the five choices stand as recommended (build spec section 9), and the schematic and PCB have the go after the bench tests.

**Next session, in this order:**
1. **Load the fixed bench program first,** MOTOR POWER off: in silverado-platform `tools/tc_rig/firmware`, `python -m platformio run -t upload --upload-port COM4`. The Uno wasn't connected to the PC at close.
2. **The remaining tests:** TODO, "Next bench day". Motor amps first: they pick the motor driver, the fuse and the plugs. Two hand checks at the yokes prove the springs.
3. **Then the board:** schematic in EasyEDA, built by script like the gateway, checked against `mcu_pins.csv` and `leads.csv`, audited, then placement and routing. Still to find for it: a sounder rated -40 to +125 °C, the two plugs, NXP's reference manual (download needs the owner's OK), a programmer.

**Only on this PC:** neither project has been pushed since early December. PDCM is a public repository on GitHub, silverado-platform a private one, so pushing needs the owner's word.

## Earlier (2026-12-22): one bench manual; loose relays for testing; the brake system (ADR-059)

**2026-12-22, the bench manual** (owner: "I need the full bench manual all together, you keep splitting these manuals ... the sections should be by what gets test first and continue building on the success"; then, mid-build: "Don't hold yourself to my style rules if there's a better way"):
- One PDF, 225 pages (Rev E), 13 stages, each standing on the one before: silverado-platform `harness/manual/out-local/bench-manual-2016-local.pdf`. Built by `gen/build_bench_manual.py`; one module per stage in `gen/bench/`, drawings in `gen/bench/art.py`, page kit in `gen/bench/kit.py`, wiring pictures in `gen/bench/boards.py`.
- **Never send a bench extract again.** Change the manual and send the whole PDF, saying which pages changed.
- The research behind the layout: silverado-platform `harness/research/manual-design.md`.
- The build checks page overflow, links, and every wire's colour and circuit against GM's tables. Two outside reads (facts against the old sheets; a mechanic following it literally) were done and their findings fixed.
- Engine manual rev W: the BT pages are out. BT-1 maps old pages to stages; EH-F26A (X2 wires in the truck) and EH-F28 (what only a running engine or the truck can prove) keep what wasn't bench.
- Retired PDFs are in `out-local/old/`.
- **Rev B, same day** (owner: "I've found a few mistakes I want you to go through this again"; they didn't list them, so ask which):
  - Every joint is a crimped barrel now, no lever connectors (owner: "I will barrel connector multiple wires together but I'm not rolling with those clam shell things"). `gen/bench/joints.py` holds every joint and sizes its barrel; the page "What is in each barrel" is made from it. Stages 2, 3, 4, 8, 10 and 11 were redrawn and some steps renumbered.
  - The charger advice was wrong and is fixed: GM wants a battery maintainer or power supply holding the battery steady while programming (GM SI 2223856), and rules out only a plain charger. The owner always runs a charger with a pass-thru; its model is still to come.
  - Drawing mistakes fixed: wires over labels, four relays drawn as three, cropped labels, resistors drawn mid-wire that go under a screw.
  - An interactive phone version was asked for, started and dropped by the owner ("If you're going to mess this up to make it interactive just leave it alone"). It is backed out. The manual is a PDF; readings are told to Claude by step number.
- **Rev C, same evening** (owner, on the 4WD switch plug: "I think you better really check the way you have this connector laid out very carefully"; what looked wrong was the missing letter I):
  - The plug was right: moulded letters, GM's plug drawing, its wiring diagram and all nine colours agree. GM skips I, O and Q. The final proof is the meter test in 7.2.
  - Two things the owner had asked for by name had fallen out of the merge and are back: the 1998 switch's own diagram (page 90) and every plug's full view and pinout (pages 161 to 185, `gen/bench/plugs.py`).
  - `gen/check_bench_manual.py` is the fact checker, now in the repository. Run it before any PDF goes out.
- **Rev D, later that evening** (owner, on the X115 map: "This doesn't look right compare to the factory layout", then "Keep refining it"):
  - Every number was on the right hole (342 checked on 9 maps, 0 wrong), but my X115 holes overlapped and the map was half a turn from GM's page. All 12 plug maps are now GM's own drawing with the numbers and wire colours laid on it (`gen/bench/faces.py` reads the holes GM tags in its picture files). X115 is turned so the numbers moulded in the plug read upright.
  - New page 162: the owner's own photos of X2 and X115 with every hole numbered. Each step that cuts wires links to the full map.
  - X2 J3 and K4: GM's plug page lists wires, its wiring diagram shows none. Pages 115, 163 and 165 say so.
  - All pages read again: the barrel table on page 8 split in two (it read as if 20 AWG took a blue barrel), empty X115 holes no longer say "comes out", numbers stay with their units.
  - The checker now also compares the finished PDF with its source, page by page. One bad edit had blanked every number with a unit while all the older checks passed; looking at the page found it. The test for each wire's other end had never run in Rev C; it runs now (72 traced, 0 wrong), and `gen/test_check_bench_manual.py` proves every test can fail.
- **Rev E, 2026-12-23** (owner, at the bench: "The endview and pinout should be adjacent to anywhere the manual is telling the user to work with a connector"):
  - Each step that works at a plug is followed by a PLUG page: GM's end view from the side you are looking at, then every hole, this step's in yellow. 22 steps, 50 plug pictures; the OBD port's pinout sits on its own five steps. `plugs.BESIDE` lists them and the checker enforces it. Step numbers did not change.
  - New end views: X115A (both halves), the axle's Molex mate, the 1998 axle and fuel pump plugs, the 1998 switch on GM's own drawing, and every engine plug of step 10.1.
  - **X115A's holes are lettered A to P now** (R and S blank). They were numbered 1 to 16 on paper; GM letters that housing (GM SI 4240468, and four 2011 plugs). Nothing had been bought or pinned. Engine manual rev X says the same.
  - The PDF is packed tighter: 7.5 MB for 225 pages.
  - The owner is on Stages 1 to 3: 122 Ω, then 60.1 Ω on the CAN pair (TODO has the readings).
  - Still to ask: which other mistakes the owner had seen, and the charger's model.
- New on the shopping list: step-down barrels (Stage 2 needs them); an OBD splitter, so HP Tuners can read while the pass-thru sends (Stage 12); battery clamps; clip leads.
- **Pedals (owner asked, 2026-12-22):**
  - Gas pedal: GM 23362231, shown as fitting the 2016 Silverado 2500 HD. Not 84317851 (Colorado/Canyon).
  - Brake pedal: it follows the eBoost ("As long as it has the same bolt pattern for the master cylinder we've decided on"): GM 86279482, listed for the 2020 Silverado 1500. It goes in with the eBoost, after the engine runs. TODO (ADR-059 tasks), engine manual EH-F20.
- Bench CAN tool: the brake message was wrong and is fixed (silverado-platform 491edc7). Nothing has been sent to a real ECM yet.
- At the bench the owner says a step number and a reading ("3.6 is 61"). Claude's commands for each step are on the manual's "Claude's commands" pages.
- Owner asked about splitting functions into modules, such as a standalone transfer case controller: answered (keep it separate, ADR-040); nothing changed.
- **Value review:** the stage-by-stage "now proven" list is also the acceptance test for our own modules: the gateway takes Stage 12's messages, the TCCM Stage 7's logic, the PBM Stage 10's relays. Record the Stage 10 and 13 readings for PBM channel sizing.

## Before that (2026-12-21): loose relays for testing; the brake system (ADR-059); bench sheets

**2026-12-21:** the owner dropped the Eaton fuse/relay block on cost. Loose relays do the job until the solid-state board (PBM-PT) exists (ADR-055 amended).
- **Bench** (now the bench manual, Stages 2 and 10): the comms bench plus two inline fuses and the four relays the ECM drives, each lighting an LED. No fuse blocks. The owner had me cut it down ("You've oversized a lot of this"): size the bench for what it drives.
- **Truck, first runs** (manual EH-F26): five relays and three 6-way fuse blocks at GM's ratings.
- **Parts:** cheap amazon.ca parts first ("We can refine it after it's proven"): about C$49 for the first hookup and C$48 for the relay test. About C$140 more before it goes in the truck.
- Manual rev U, rebuilt with its extracts:
  - `bench-power-obd-2016-local.pdf` is now an extract of the manual (BT-4, BT-5, BT-8), so it can't drift from it.
  - Text left over from the 2026-12-15 removals is fixed (X2 G6, N1 and H3; the AUTO-case wires; X158; B227; B33). The purge valve's two wires joined the removal list (BT-2A).
  - OBD pins 4 and 5 are both grounded (BT-6).
  - The throttle plug Q38 is on the certain-parts list (EH-H3), and its five wires go to 20 AWG.
- **Value review:** every circuit on a loose wire can be clamp-metered. Those readings are what PBM-PT's channel sizing was waiting for (table on EH-F26).

**2026-12-22, harness materials** (manual rev V, new page EH-H2A, `harness-order-2016-local.pdf`):
- Order list by seller: ProWireUSA about US$903, Newark Canada about C$347, plus the wire. Added what was missing: Kapton tape, Kevlar thread, filler wire, plug labels, P-clamps, epoxy prep.
- Corrected: ATUM lined shrink (110 °C) became HTAT (125 °C); 382A011 does not exist; white 22 AWG is bought as white.
- Buying rule (owner): Amazon only for bench-test parts. The truck relay board lists Blue Sea blocks now.
- Twisted pairs are bought twisted (owner): all five that GM twists.
- Waiting on the owner: colour bands instead of labelling every wire (EH-H1). Not priced yet: crimp tools and wire stripper.

**2026-12-22, GM check of every wire** (owner: "make sure we are within spec for ever circuit" and "continue ... until you are 100% sure there are no mistakes"):
- New: `gen/gm_schematics.py` reads GM's drawings as data. The build checks every wire's circuit, cavity, copper, fuse, pin range, splice, ground ring, twisted pair and empty hole, and stops on a mismatch. Result page EH-H1A.
- What was wrong is in TODO.md. Main ones: B115 polarity, two missing pairs, grounds with no stud, thin power wires, the wrong splice type.
- GM's own data disagrees with itself in places: G110 and G120 are named the opposite way round in the location list and the picture (go by wire colour: G120 = black/white); end view 3627610 gives B115 both ways round, 4240535 is the L96's.
- A second, independent check by a separate agent (bare wire list plus GM's files) found no wrong circuit, pin or size and nothing missing. Its extra points are in.
- Truck relay board (EH-F26): the ground bar now goes to the engine only, never to battery − as well; the MAF fuse is 5 A.
- Thursday: look into the shift motor's socket before BT-10 step 4 (no pins at B and C).
- Every hand-written page was read again. Fixed: 1998 diagnostic port pin 14 holds a radio wire; leftovers about EVAP, phaser, the clutch adapter and X116; the ECM pin tables' status column.
- First-hookup sheet (`comms-bench-2016-local.pdf`, built by `gen/build_comms_bench_local.py`): now says that ring G120 is the only ground the ECM and TCM have, with a meter check.
- **Value review:** the same drawing reader can check the bench tables and the cab-side harnesses when they are designed.

**2026-12-22, second full audit and the parts list** (owner: "go over the plans with a fin toothed comb again", "links for every plug body, lock, seals, pins, plugs", "source the Ecm, break pedal and gas pedal connectors too"):
- Four independent reviews; what was wrong is in TODO.md. The two that mattered most were on the first-hookup sheet: the transmission pins (the Allison's, not the 6L90's) and a charger during a module write. A new sheet replaces it.
- New pages: EH-H4 (every plug part with links, by plug and by seller) and EH-F27 (the 1998 engine harness is stripped in place). EH-F26 redrawn.
- `gen/plug_parts.py` is the one place for part numbers, prices, stock and sellers. The build stops if a hole, seal or lock is not accounted for.
- ECM pins: the kit's are tin, GM's are gold. The list now has GM's own two numbers (33467-0003 and 33467-0005).
- The full parts list for the whole harness is page EH-H2A (`harness-full-parts-list-2016-local.pdf`): one list by seller, built from the same data as the wire, plug and cost pages. It replaces `harness-order-2016-local.pdf`.
- Rig program: 180 of 180 simulator checks; compiled, not loaded. BT-10 now has pull-up resistors, a noise test and a check of both encoder levels.
- Mouser blocked the browser partway through the look-ups (bot check), so most small Mouser prices come from search results and are starred on EH-H4. Don't work around it.
- Molex's drawing links download at once: use Digi-Key or Mouser datasheet pages instead.
- **Value review:** the parts data can feed the cab harnesses too, once their plugs are chosen; and the same hole-by-hole check applies to them.
- Waiting on the owner: colour bands or labels; the ECM plug kit; the looks listed under EH-H4 in TODO.md.

**Focus:** the engine work (owner, 2026-12-20: "We are going to continue to focus on the engine stuff"). The brake system and the steering rack are parked behind it.

**2026-12-14 to 12-19** (details in TODO.md and the commit log):
- EVAP deleted. ECM cavity plugs ordered.
- X115 broke; its wires were rehomed to X115A (manual rev R).
- A/C under-hood parts listed (EH-F18A, rev T).
- Harness jacket: DR-25, with RW-200-E on the exhaust zone.
- J2534 tool:
  - the owner's tool is a Snap-on Pass Thru Pro IV, and its drivers are installed;
  - the J2534 recorder and send side were tested with no bus;
  - the bench control screen is built.
- The owner leans toward the 2016 calibration, gated on the donor TCM's hardware.
- 2026-12-19: an Eaton Bussmann RFRM 15401-2-0-1-0A was picked for the relays and fuses (dropped 2026-12-21).

**2026-12-20:**
- **Transfer case bench rig:** the 1998 three-button switch in its factory configuration, through two 4-channel relay boards (TODO).
  - The AUTO path is dropped.
  - Owner rule: the bench never limits final part choices.
- **Comms bench:** no relays, just a key switch and fuses, so Claude can reach the ECM and TCM through the pass-thru.
- **Local sheets** in silverado-platform `harness/manual/out-local/` (git-ignored):
  - comms-bench-2016, comms-bench-connectors-2016 and ecm-plugs-2016;
  - transfer-case-circuit-2016 and bench-power-obd-2016;
  - brake-module-2019-1500.
- **Brake system decided (ADR-059):** the 2019–2021 1500 ZF IBC eBoost with the owner's 2019 calipers.
  - The pinout comes from GM's free 2019 body builder manual.
  - Part numbers and trailer-brake (JL1) listings are in TODO.
- **Pedal sensor:** B22 stays. The ECM reads it directly, and the stop lamps must not depend on the brake module.
- **openpilot's GM decode, read:**
  - brake module frames 0x0F1, 0x0D1, 0x1E9 and 0x348/0x34A;
  - power mode 0x1F1;
  - steering angle 0x1E5.
- **Electric rack candidate:** the 2019–2021 1500 rack (K43), benched after the eBoost.
  - About 55 % for normal, fault-free assist.
  - The owner is certain of the fabrication, so it isn't counted as risk.

**Value review found:**
- The eBoost may send 0x0F1 itself.
  - That gives a cross-check for B22, and possibly the ECM's brake frame.
  - Only one sender per bus segment.
- The rack supplies the steering angle the eBoost needs for stability control, and the hydraulic pump comes off.
- Wire once: the alternator and battery-cable sizing count the eBoost (2 × 60 A) and the rack (175 A).

**Next (engine):**
- The parts for the first hookup and the transfer case rig are ordered: most arrive Wed 2026-12-23, the USB cable and OBD pigtail Thu 2026-12-24.
- The transfer case rig's program and PC side are written, pass in the simulator and are compiled for the Uno (silverado-platform `tools/tc_rig`, bench manual Stages 4 to 8). On Thursday: `python -m platformio run -t upload` from `tools/tc_rig/firmware`, then Stage 4. It has not run on a real Uno yet.
- The Mouser.ca order (coils, throttle plug, truck relays) can wait.
- Bench manual Stage 1 (harness prep) can start now; Stages 2 and 3 are the first live ECM and TCM connection.
- Cruise frame research.
- The fan kit and the alternator.
- The owner's checks on the parts.

## 2026-12-13: the 2016 engine harness manual, brake, A/C and 4WD deep dives, and a decisions audit

Work moved to silverado-platform (harness and swap). PCBs stay paused.

**2026-12-09:**
- The owner decided:
  - the factory airbag (SIR) wiring stays as one intact sub-harness, H-SIR;
  - engine control circuits get their own bulkhead (FW-A);
  - the 30 % spare-cavity rule is dropped.
- Connector page generator (section 8C, 134 pages).
- Factory connector sourcing.
- The mil-spec connector survey. Open: whether 38999 Series III replaces AS (ADR-018).
- GM SI access ended at 15:57. The saved local library is what we have, including `hd-2016/` and `hd-2018/`.

**2026-12-10/11:**
- Research reports: "E38 versus E78 for L96 swap", then "GMLAN body module messages for E78". The owner stays on the E78 (ADR-058).
- Donor harness pare-down rules (owner):
  - engine harness only;
  - no connector changes except the relay bank and power/ground connectors and fuse holders;
  - rear O2 sensors out.
- 1998 underhood block research: E6 ("the 98 block is going to be the bare minimum build").
- The bench is to be "the cheapest and easiest way possible": a standalone relay/fuse block and two USB CAN adapters (SH-C30A/C31A).
- TCCM calibration: positions come from the learn sweep fitted to GM's NQF windows.

**2026-12-12:**
- The harness is the **2016 K2XX HD** design (ADR-054). The 2016 local manual was built (`build_engine_2016_local.py`) with every junction, the ECM pin-outs, plug checks against 2011, and bench pages BT-1 to BT-9.
- X2 comes off into the standalone block (ADR-055).
- Brake: the B22 sensor supplies both signals (ADR-056). Research report "K2XX GMLAN brake status frame".
- ADR-029 amended: on a sensor fault the brake frame is sent marked invalid.

**2026-12-13:**
- ADR-029 rule 6 amended: a public decode plus a bench pass qualifies a frame.
- Brake: the pedal and sensor become dial-in work after the engine runs. The bench uses pots (ADR-056 amendment).
- A/C deep dive: the HT6 stays; the CAN request is built from the 1998 switches (ADR-057). Report "K2XX GMLAN air conditioning request".
- 4WD deep dive: manual EH-F22, BT-9 4WD steps, BT-7 axle test.
  - Report "K2XX GMLAN transfer case status": GMT900 trucks send the range in 0x2D1, K2XX trucks in 0x1CF.
  - Proposed: the gateway sends both, bench-gated (owner decision pending).
- X158 identified (EH-B9); second battery written up with the decision open (EH-F23).
- **Audit** of 96 build-dictating decisions against the manual (scratchpad `build_decisions_audit.md`; 55 were captured). Stale docs were aligned and ADR-054 to ADR-058 written.

**Open owner decisions:** see TODO.md, "Donor engine harness … Open owner decisions". The main ones:
- where the relays and fuses live in the truck;
- a minimum, phased path;
- delete or keep the 2011 Section 8E artifact;
- the 4LO reporting option;
- the second battery;
- the A/C clutch hook-up;
- the column shift interlock;
- EVAP and fuel level;
- first-run fans;
- the alternator;
- 38999;
- the ABS speed source.

**Next:**
1. Fill the remaining audit gaps in the manual: how it cranks, body-frame bench steps, battery cables, fans, alternator, ICT brackets, cruise, a single list of the frames the gateway sends.
2. The cruise deep dive (K2XX cruise frame).
3. Owner answers on the open decisions.

## Earlier (2026-12-08, night): harness architecture decided; register, interface list and bulkhead sizing built

**Owner decisions** (all in silverado-platform `harness/README.md` §8, items 1–14, plus ADR-053):
- **Pilot style:** approved ("looks pretty good").
- **Harnesses and stations:** harnesses follow the route, not the system. One firewall station at the 1998 C100 spot and one floor station near the transmission, plus door and roof-pillar breaks.
- **Future circuits:** wired now ("Run them now"). Spares run from the modules to each bulkhead and dead-end in a dedicated capped spare connector. 30 % spare cavities in every working connector.
- **Brakes:**
  - wire for the full 2018 HD brake system (superset of the 2011 JL4), choice later; study in `specs/powertrain-swap/donor/brakes-abs.md`;
  - the owner does not have the 2011 ABS parts;
  - the 1998 4WAL is possible as an interim.
- **Placement:** the owner mounts modules where they fit. The manual is a from-to schedule, and lengths are measured on the truck.
- **Roof zone:** contents approved.
- **Power:**
  - a cab power panel fed by two 2/0 main feeds (250 A at the battery);
  - EBCM, trailer, winch and inverter heavy feeds battery-direct along the frame.
- **Zones:** a fifth zone controller (aux role, same design, ADR-053) for the cab and front overflow. Aux keying: J920/J930 keyway D; J900/J921 shared with the roof (new §7.1 rule).
- **CAN network final at the gateway's 8 ports.** No trailer CAN, no trailer-side CAN, no zone-local CAN. Matrix headlamp data runs as plain shielded pairs and joins Body when built. Gateway J513 carries the 2018 chassis expansion bus. Anything needing a new segment is flagged for discussion.
- **Connector pages:** one for every factory switch, button, lamp, sensor and module we tie into. 1998 raster end views go in a local-only edition.

**Built** (silverado-platform `harness/manual/`):
- **Register:** `data/disposition.csv`, 1,637 circuits: 1998 460, 2011 734, new 236, future 190; built by `gen/build_disposition.py` with overrides.
- **Interface list:** `data/module_interfaces.csv`, 1,994 conductor rows across 168 modules and devices, with zone channel budgets; built by `gen/build_interfaces.py`.
- **Station counts** (AS contacts with spares): firewall 269, floor 204, roof 83, doors 27/23.
- **Generator:** `gen/build_manual.py` and the pilot `out/manual-pilot.html`, artifact `1Vjkfkajz2CsM2Q5n4doen`.

**GM library additions** (local, git-ignored, captured before access ended 2026-12-09):
- `gm-reference/denali-2000/` (console, 360 docs);
- `gm-reference/hd-2018/` (2018 Silverado HD brakes, data comms, steering, 6.0L engine controls, axles, programming: 1,405 docs).

**Running at the end of this session:**
- 1998 component connector supply check: `harness/manual/data/obs_connector_supply.*`;
- bulkhead connector selection and pin assignment: `harness/manual/data/bulkheads.*`, `gen/build_bulkheads.py`.

**Next:**
1. Review the bulkhead set with the owner.
2. Generator: from-to schedule per station and harness, connector pages for every module and factory connector (traced drawings for vector end views, local-only GM images for 1998), system diagrams (4WD with the 3-button switch, etc.).
3. Restructure the pilot into the chassis harness chapter.

**Open design items for when the boards resume:**
- AS shell-8 keyway B does not exist (move to D);
- climate analog outputs (HVAC node or DAC);
- LIN for the rain/light sensor and battery sensor;
- gateway Ethernet exactly full at 13 links.

### End of night, 2026-12-08: paused by the owner

- **Finished after the notes above:**
  - **1998 connector supply:** `harness/manual/data/obs_connector_supply.*`. Of 71 connectors, 36 have new parts in stock, 12 are GM pigtail only and 23 have neither. Column C266 becomes an AS break at the column base. Thin-wall Tefzel needs specific seals; some cavities need normal-wall or larger wire.
  - **Bulkheads:** `harness/manual/data/bulkheads.*` (`gen/build_bulkheads.py`).
    - Firewall plates FW-A (at C100), FW-B and FW-C (studs); floor plates FL-A (console) and FL-B (rear trunk); roof pillar break; door A-pillar breaks.
    - 31 connector pairs (24 AS, 5 ASHD, 2 D38999); 904 cavities (407 working, 98 spare-pinned).
    - DTS is discontinued, so D38999 17-6 replaces it.
    - No H-MTD bulkhead exists, so data cables pass through Roxtec split seals.
- **Pending owner answer:** keep the factory airbag (SIR) wiring as one intact sub-harness? Recommended yes.
- **Owner, for the morning:** "you need to do some serious digging on connectors tomorrow and we are going to change some other things. Talk about it in the morning." Start by asking what he wants to change, then do the connector research he asks for.
- **Fixes on my side, not yet done:**
  - the window motor, booster vacuum pump and meth pump loads exceed their contact ratings (move them to bigger contacts);
  - X-tier channels feeding spares (mark "do not energise" or re-source);
  - add the four shield-drain rows to the register;
  - interface-list corrections (11-59 on P13; roof zone feeds on J900).
- **Questions for TE:** rear mounting of the AS/ASHD style-0 receptacles; the unverified keyway variants; 600300-20.
- **GM access ends 2026-12-09 at 3:57 pm.** Any more GM SI capture (connectors, other vehicles) must happen before then. The local receiver (`gm_receiver2.py`, 127.0.0.1:8765) was still running at the pause.

## Earlier (2026-12-08, late evening): PCBs paused; harness build manual started (owner)

- **Owner request:** pause the PCBs. Write a thorough motorsport-level harness manual for the whole truck:
  - cross-referenced with the GM manuals and pinouts;
  - Tefzel wire, concentric twist, DR-25 jacket;
  - routed along the OEM routes.
  The plan is in silverado-platform `harness/README.md`.
- **GM capture done before access ends (2026-12-09 15:57):**
  - 4,595 of 4,626 linked "cells" (tables) and all 4,189 images in them, in `gm-reference/cells/` (memory gm-si-pipeline, batch 5);
  - the routing views (35 '98 + 55 donor) and parsed end views were already local.
- **Owner rules recorded** (README §1; memory harness-manual-style, connector-sizing):
  - **Manual look:** a printed OEM service manual, light paper, never dark mode. Approved sample: `harness/samples/manual_sample.html`, artifact Kb5QpS3L2njozAvYApPG8Q, pages 8A-214/061/215/216.
  - **Connectors:** engine, ECM and transmission connectors stay OEM. Every bulkhead and harness-to-harness break is a TE Deutsch Autosport AS connector at the OEM break locations.
  - **End views:** every connector gets an end-view page with two views (mating face, wire side), part info and the pin table. Drawings are generated from the cavity layout; GM images stay local.
- **Inventory:** `specs/powertrain-swap/harness/inline_connectors_raw.csv` lists the 127 inline breaks that apply ('98: 82, donor: 45).
- **Research agents running:**
  - (1) materials and tools reference → `harness/research/materials-and-tools.md`;
  - (2) supply check of the 51 OEM component connectors → `specs/powertrain-swap/harness/component_connectors_supply.csv/.md`.
- **Next:**
  - the master circuit database (donor engine, transmission and transfer case first);
  - the harness architecture;
  - then one chapter per harness.
- **Owner questions still open:**
  - the wrap style ("wavering sharing wrapped" read as concentric twist + DR-25);
  - module mounting spots in the cab;
  - the firewall bulkhead location and the battery-side fuses;
  - wire colors: all-white with printed labels, or color-coded.

## Earlier (2026-12-08, late night): PBM pages drawn through Always-on (10 pages, 1,043 parts, 0 mismatches)

- **Drawn and verified:** Power, Load power, ECM interface, Outputs P1–P8, Outputs P9–P16, X tier 1–4, Always-on. **1,043 parts, 0 mismatches.**
- **P tier:** the zone H-tier cell plus:
  - a 5.1 V clamp, a source jumper field and an MCU-on position (AUX);
  - a 2N7002BKS override pair (OVR and SS1);
  - DEN in 4 groups.
  P10 is gated on AON_5V (F14 and RUN_L); P11 drives 5985 through an SS5P6.
- **X tier:** TPS12112-Q1 + IAUTN06S5N008 + 0.5 mΩ shunt, values from TI's procedure:

  | Channels | IOC | ISC | Behaviour |
  |---|---|---|---|
  | Fans, spares | 60 A | 150 A | auto-retry |
  | Pump | 40 A | 100 A | auto-retry |
  | Starter | 100 A | 200 A | latch-off |

  - X4b and X5b sit upstream of X4 and X5;
  - the fans have no override;
  - X3 starts about 0.4 s after RUN.
- **Always-on:**
  - an NPN emitter follower drives LHI and DI, with the AON_OK/TAKEN/RUN_N NMOS chain on its base: 6.3 µA parked per device and about 3.9 V at a 4.5 V crank;
  - TAKEN latch (74LVC1G74);
  - 3 × TXU0304-Q1 MCU isolation.
- **Caught before drawing:**
  - X-tier designators collided with Load power (renumbered to 12x–19x);
  - a Schottky leakage bug on the P/N node (BAS116H).
- **Fixed after drawing:**
  - EasyEDA re-annotated R788 as "R13";
  - a probe left a stray part.
  The netlist needs about 30 s to settle on this project before verify is trustworthy.
- **GM SI (owner action, deadline 2026-12-09 3:57 pm):**
  - The session timed out.
  - The saved documents link 4,626 "cells" (tables) that the bulk save missed, including the ECT temperature-resistance table (cellId 28187) the Fans page needs.
  - If the owner logs in again, save them through the receiver pipeline (memory gm-si-pipeline).
- **Next:**
  - the Fans and sensors page (ECT2 override threshold from GM's table);
  - Inputs, Comms, Connectors, then MCU.

## Earlier (2026-12-08, night): PBM pages 1–3 drawn (431 parts, 0 mismatches); switch documents checked

- **EasyEDA "Silverado PBM Rev A":** Power (zone copy), Load power and ECM interface are built from silverado-platform `hardware/pbm/*_page_spec.js` with the gateway builder and netlist-verified. Remaining one-pin nets go to the MCU and X-tier pages.
- **Design choices made while drawing** (`specs/pbm.md` updated):
  - **M10 studs** for the feeds and PGND (EasyEDA has no M8 REDCUBE); outputs stay on M6.
  - **Three FETs per BANK_B feed**: one feed alone carries 80–110 A.
  - **AON_5V from two regulators in series** (TPS7A16-Q1 pre-regulator at 5.76 V, then TPS7B8150-Q1). Either can fail short without lifting the rail past 6 V; this replaces the resistor-and-clamp idea.
  - **Six NTCs** (one per BANK_B feed).
  - **ECM interface:**
    - 2 × 1.0k light loads; the ON-state load option is 2 × 2512 (a true coil load would put 10–20 W in the module);
    - SMMBTA56 PNP detectors (low side, about 2 V below the bank);
    - line-powered TPS3840PL30 detectors (high side);
    - back-to-back PMOS RUN hold with a 10 ms latch filter;
    - P/N comparator (an open tap reads in gear);
    - prime window 2.3 s nominal.
  - **Bug caught in self-review:** a hot Schottky clamp on the 450k P/N node would read Park as in gear (no crank when hot). BAS116H low-leakage diodes went in there, on the prime discharge and on RUN_EN.
- **Switch documents (owner found them):**
  - 88Q5192: still NDA; its "Datasheet" link redirects into MyICP.
  - 88Q5152: public, but hardware only, with no registers.
  - **88Q2220M/2221M PHY:** complete (Grade 1, MACsec, every register). That makes a new option: **SJA1105S + 88Q2220M = MACsec on every link without any NDA.**
  - A request letter for the 88Q5192 NDA was drafted for the owner.
  - Owner decision still open (TODO).
- **Accidental download:** checking the 88Q5192 part page downloaded a fourth copy of the 1 KB redirect stub to Downloads (owner told).
- **Next:** P tier, X tier, Always-on, Fans and sensors, Inputs, Comms, Connectors pages, MCU last.

## Earlier (2026-12-08, evening): PBM-PT hardware spec, revision 2 (ADR-052); EasyEDA tab recovered

- **Owner decisions:**
  - MCU **TC397 + TLF35584** for the PBM;
  - **read the ECM directly** ("that's what the temp should come from for the fans");
  - search the tuner community for ECM fan control (results below).
- **Spec:** silverado-platform `specs/pbm.md` revision 2, ADR-052 rewritten to match.
  - **Supply-free ECM follow path:** the PBM-PT's MCU and logic supply are not needed to start or run the engine.
  - **Self-holding RUN** = RUN_EN ∨ (KEY_IGN1 ∧ RUN): the key holds, never sets. The OBS ignition switch is fed from PBM-PT A4 (KEY_FEED), so this survives a zone failure. P11 drives 5985 from RUN.
  - **Starter and pump switched twice** (X4b, X5b with their own TPS12112-Q1).
  - **Dual-fed engine bank** (2 × LM74700, about 150 A feeds).
  - **Tiers:**
    - X: TPS12112-Q1 + external FETs on M6 studs;
    - P: 16 × BTS70020-1ESP;
    - A: 3 × TPS2HCS10A-Q1 with LHI = RUN ∨ ¬(AON_OK ∧ TAKEN). ON in hardware while RUN, at power-up, or if AON_5V sags; ~22 µA low-power mode parked.
  - **Fans:** ECM coolant temperature from CAN3, a hardware receive-only GM tap on J914 (fitted). Then the gateway's copy, then ECT2 + a hardware 113 °C override.
  - **Connectors on new inserts:** 8-35 (J900), 22-21 (J920), 18-35 (J930), PT keyway N / AUX keyway A. ARCHITECTURE §7.1 updated.
- **Independent review of revision 1:** 4 faults and 5 risks, all fixed (spec §14):
  - the key limp-home died with the zone;
  - AON loss in low-power mode sent the A tier to SLEEP;
  - one shorted FET could crank or run the pump;
  - keyways collided with the front/rear zones;
  - the key + a jumped solenoid could start the engine;
  - cold-crank thresholds and pin ratings were missing;
  - an inrush trip could leave both fans off;
  - the prime could retrigger;
  - 5985 dropped with the zone.
- **Tuner community on E78 fans** (HP Tuners forum):
  - the 2011+ 2500-truck E78 runs fans from the scan tool only, not from ECT/A/C pressure; experienced tuners say "not possible… E38 trucks only";
  - one unverified 2025 claim used X1:41 via a mail-in custom calibration its author calls dangerous;
  - GM SI: X1:17 and X1:41–42 are "not available" on our end view.
  - **So** PBM-PT runs the fans from the ECM's coolant temperature off the bus; F_FAN1/F_FAN2 inputs are reserved; bench: scope X1:41/X1:17 during a scan-tool fan test.
- **Cross-document changes:**
  - zone spec (ignition-switch feed now spare; RUN_EN contract wording);
  - cab requirements row 54;
  - obs-controls §4.2 (feed from PBM-PT A4; the §19 question settled);
  - obs_switch_inventory.csv;
  - engine-ecm.md §4.15;
  - powertrain-power.md;
  - ADR-029 note (PBM-PT listens, receive-only).
- **EasyEDA:**
  - the stuck editor tab was recovered without a reload: click the blank Start Page tab, then Quick Start → New Project;
  - project **"Silverado PBM Rev A"** (uuid 23128e513a264d7c9d5745e7b64155b5) is open in tab 699477375 on page P1;
  - `hardware/pbm/power_page_spec.js` copied from the zone.
- **Value review:**
  - The PBM-PT's MCU is not needed to start or run the engine, and in the PT build the MCU physically can't turn on an engine load. Both are checkable on the board.
  - Reading the ECM directly removes the gateway from the fan path.
  - Stud sizes differ for feeds and outputs.
  - The P/N tap is cross-checked against the TCM range to cut the starter.
  - The always-on channels log the ECM/TCM keep-alive current (parasitic drain).
- **Next:**
  1. PBM page specs in `hardware/pbm/` (TODO order: Load power, ECM interface, P/X/A tiers, fans, inputs, comms, connectors, then the MCU pin allocation);
  2. build in EasyEDA;
  3. the four-way audit.

## Earlier (2026-12-08, later): re-audit of the post-audit zone pages; all fixes drawn on both boards (ADR-051)

- **Re-audit:** three parallel reviewers covered the ~1,850 parts drawn after the 2026-12-07 audit: levels and ratings, datasheet pin tables, and a fresh-eyes review.
  - Claude checked every fault and risk against the datasheets and the EasyEDA symbol pins the reviewers could not see.
  - Record: silverado-platform `hardware/audit-2026-12-08/` (README = dispositions). Firmware rules consolidated in `specs/zone-firmware-rules.md`.
- **No wrong pin. Three faults, all fixed:**
  - the SAN was unpowered while parked → SAN_FEED from BANK_B via F901 2 A on J922 b/c;
  - V_UC had 113.5 µF against the TLF35584 47 µF maximum → the nine 10 µF input bulks are now 1 µF;
  - the off-board sensor supplies QT1/QT2 had 16 V caps → 50 V / 100 V.
- **About 25 risks fixed:**
  - TPS3700 windows re-centred (UV 143k/13.3k, OV 124k/10.0k: 121k isn't in the EasyEDA library);
  - RES_5V 2 × 10 µF; trackers fed from VS_TLF;
  - load-side bank TVS unidirectional; BANK_A OV 25.8–27.8 V; D805 13 V; VS Schottky;
  - WAKE_IN on J900 C and edge-triggered;
  - QST supervisor on the run-latch POR (POR_N → U12); BANK_A_EN on the '595 chain;
  - FREQ isolation FETs gated from V_UC; IN33 pull-up path not fitted;
  - ENA inverter → PMOS on both boards (−50 µA parked);
  - XOR delays 100k/100 nF; automotive NTCs; test points TP901–TP920.
- **Owner decisions** (asked one at a time):
  - crank lines: keep as is;
  - CAN ports keyed by segment group: Body N, Chassis/Safety A, others B (ARCHITECTURE §4.3/§7.1).
- **Drawn and verified:**
  - Zone: 2,687 parts, 0 mismatches, ERC 0 errors.
  - Gateway: J500, CAN ports and Q3 swapped; R13 removed; every unique ID kept; 428 parts, 0 mismatches. These edits join the PCB1 ECO list.
- **Visual pass** (scripted collision check on every page): zone 32 → 5 and gateway 18 → 8 accepted text overlaps (header pin pairs, same-net GND duplicates).
- **Method:** diff-and-apply batch (`PDCM/.upload/zone_apply.js` pattern) instead of page rebuilds: 123 operations in 19 minutes (memory easyeda-quirks).
- **⚠️ Editor tab state:** after switching back from the gateway, tab 699477375 shows the Start Page with no project. `openProject` returns true but loads nothing, and a double-click in All Projects opens a NEW tab, which I closed.
  - All work was saved before the switch.
  - Next session: ask the owner to open the zone project in that tab, or to approve a reload, then re-run `top.__eda = eda;` and reload the builder.
- **Value review:**
  - The re-audit itself was the main value item this session (3 field-failure faults caught before fab).
  - Proposal kept from earlier: a harness role ID on a spare input.
  - New: POR_N now gives firmware a "QST good" history at every wake.
- **Next:**
  1. Restore the editor (owner), then the PBM-PT hardware spec (MCU choice to the owner; the 2ED2410-EM + TOLL FETs class for the 25–60 A channels).
  2. Bench and pre-layout items from ADR-051 (TODO).
  3. TCCM, pedal sensor, cluster.
  4. Gateway PCB1 ECO with the Ethernet switch rework.

## Earlier (2026-12-08): zone Connectors page drawn; the zone schematic is complete (ADR-050)

- **Zone: 20 of 20 pages drawn and netlist-verified.** 2,655 parts, 2,673 spec entries (with sub-parts), 0 mismatches, no single-pin nets.
  - ERC: 0 errors; 8 known warnings (6 ONENETNAME on the bank FETs' stacked source stubs, 2 CMC symbol grid warnings on Ethernet).
  - Page order fixed by API (Ethernet is page 5). The reorder read-back lags: re-read a few seconds later.
- **Connector set (ADR-050):**
  - J900 AS210-98PB (power/wake, the gateway's J500 contacts + its WAKE_IN circuit), J901 H-MTD, J910–J913 AS208-98PN CAN ports;
  - J920 AS214-97SN (H tier on #16, M on #20), J921 AS216-26SN (M/L/LS on #20), J922 AS216-26SD (6 LED ports × 4), J930 AS220-35SN (64 inputs, QT1/QT2, SAN wake, CAN3; contact 74 reserved for the third sensor supply).
  - Why it differs from the spec: TE's standard AS layouts mix contact sizes only in 14-97 and 20-39, and the 100-way signal insert was 21 contacts oversized (ADR-035 rule).
  - The LED ports' "second 12 V/GND pair" is dropped (it would be paralleled contacts, ADR-018).
  - Keyway plan per insert and zone role is in ARCHITECTURE.md §7.1. TE has 5 keyways (3 on shell 8), not 6 as that file said. The zone and gateway use all five 10-98 and all five 16-26 keyways, so other modules need other inserts.
- **H-MTD part confirmed (closes audit N5/R17):** E6S147-40MT5-A exists. Rosenberger publishes data sheets under the generic "-Y" name (E6S147-40MT5-Y, preliminary rev 300): 125 °C, IPX7M/IPX9. It isn't in the public catalogue, so it's ordered on request. Every catalogued sealed H-MTD PCB plug is 105 °C.
- **Library parts** (personal library, from `hardware/zone/gen/gen_conn_library.py`): footprints TE_AS214-97S_PCB, TE_AS216-26S_PCB, TE_AS220-35S_PCB; 4 symbols; devices TE AS210-98PB, TE AS214-97SN, TE AS216-26SN, TE AS216-26SD, TE AS220-35SN.
  - Orientation check: the API's +Y is up on screen (gateway TE_AS208-98PN_PCB shows the key at 12 o'clock, A upper right, B at the bottom), so the gateway pin footprints are right and the socket footprints are mirrored correctly.
  - Insert coordinates for 14-97, 16-26 and 20-35 added to `hardware/connectors/as_insert_arrangements.json` (MIL-STD-1560C).
- **Gotcha (memory easyeda-quirks):** EasyEDA merges a combed stub group into ONE multi-segment wire. Deleting "one stub" removed J930's grounds 73 and 75–79; they were re-drawn with `__B.wireUp` and re-verified.
- **Value review (zone):**
  - Proposal: a **harness role ID**: a coding resistor in each zone's signal plug, read by one spare universal input in RES mode, so a zone confirms at every wake that its harness matches its configured role (cab/front/rear/roof). No board change.
  - Proposal: make the spare CAN3 on J930 a **service CAN** for a cab-side laptop port (flashing and diagnostics without touching the vehicle buses).
  - Found: M-tier channels (BTS7008, 7.5 A nominal) sit on 7.5 A #20 contacts, so firmware I²t must cap them at 7.5 A (TODO).
- **Next:**
  1. Four-way re-audit of both boards before the combined order, including a page-by-page visual pass (the zone pages are all drawn now).
  2. Zone connector checks with TE and Rosenberger (TODO, ADR-050 open items).
  3. PBM-PT, TCCM, pedal sensor, cluster.
  4. Gateway PCB1 ECO together with the Ethernet switch rework.

## Earlier (2026-12-07, night): design audit of both boards; all schematic fixes applied and verified (ADR-047)

- **Why:** the owner got nervous about the number of mistakes found on the zone, so four auditors ran in parallel on both boards:
  levels, datasheet pin tables, gateway-specific parts and consistency, and a fresh-eyes review.
  - Reports: silverado-platform `hardware/audit-2026-12-07/` (README = merged findings, FIXES.md = status, fix_power.md = power analysis).
  - No pin of any part was wired to the wrong function. 5 faults and 18 risks were found; three faults were on the gateway too
    (it had simply never been audited this way).
- **Owner decisions** (asked one at a time; ADR-047 + amendment):
  - D1 105 °C ambient for cab modules; D2 LS7/LS8 → BTF3080EJ; D3 crank also needs the run latch; D4 the latch drops in TLF FAILSAFE;
  - P1 TLF at 400 kHz; P2 zone trackers capped at 2 × 50 mA; P3 surge-stopper hard-short risk accepted for Rev A; P4 LTC4380-2 auto-retry;
  - gateway PCB rework deferred to the Ethernet switch rework.
- **Zone: all fixes drawn.** Every page was rebuilt; the whole-schematic check gives 810 parts, 812 spec entries, 0 mismatches.
  - ERC: 70 dangling nets to unbuilt pages + 2 known CMC grid warnings.
- **Gateway schematic:**
  - Fixes are applied by rebuilding pages and then restoring each part's unique ID (`sch_PrimitiveComponent.modify(id, {uniqueId})`),
    so the routed PCB stays linked. Snapshot in the editor's localStorage `__gwIdsN_2026_12_07`.
  - **Done and verified:**
    - 429 parts; 295 spec entries on the changed pages, 0 mismatches;
    - ERC: only the 2 CMC grid warnings;
    - all 271 rebuilt parts and D500 kept their IDs (new C47–C50, R131–R133; C111 removed).
  - Gotcha: the first bulk restore lost 143 IDs. They came back renumbered after reopening, probably because of transient duplicate IDs during the swap. A second pass fixed them; the IDs then survived reopen, netlist, ERC and save.
  - PCB1 is NOT reworked yet (TODO, with the switch rework) and is out of sync until then.
- **Method notes (easyeda-quirks):**
  - always probe symbols before a swap: the new Q1's drain is pin 4, and the SS5P6 cathode is pin 3;
  - the builder's "no device Cxxxx" log line catches LCSC codes that are missing from the EasyEDA library (R5 needed substitutes).
- **Corrections made along the way:** F5 node is VIN_RP, not VIN_F; F3 resolved without the ideal-diode OR
  (tolerance overlap; Infineon's kit wires QST → VEVRSB too).
- **Load power page (ADR-048), drawn and verified:** 76 parts, 0 mismatches; zone 886 parts.
  - Research found the spec's one-way bank TVS dies on a reversed battery before the 80 A fuse opens. The owner picked "Diode B, smart A":
    - BANK_A: LM74930-Q1 smart disconnect (TPS1213-Q1 is not in EasyEDA's library);
    - BANK_B: LM74700-Q1 ideal diode, EN = V_PREREG.
  - Corrections on the way:
    - the bank stud 74650195R was M5 / 85 A → Würth 7461098 (M6, 250 A, press-fit);
    - SM8S..AHE3 is not for new designs → SM8S24CAHM3.
  - Gotcha: the LM74930's SW pin switches to the common-source node, so UVLO is tied to EN and the OV ladder sits on BANK_A_IN.
  - MCU spec edited (T13 BANK_A_EN, U13 BANK_A_FLT_N, W4 BANK_A_IMON) but not rebuilt yet. It's batched with the input-page pin changes; commit with that rebuild.
- **Parked current (owner, ADR-049):** re-baselined to ≤ 350 µA. VBAT_F/VBAT2_F monitors are now 1M/100k + 100 nF on both boards, drawn and verified (gateway IDs kept).
- **Universal inputs (ADR-049, owner: 1.2 kΩ resistor wetting):**
  - The review agent's design was spot-checked against datasheets. The design record is `hardware/zone/inputs_design.md`.
  - `gen/gen_inputs.py` writes 8 cluster pages ("Inputs 01-08" … "Inputs 57-64", A1) + "Input control and wake": 1,768 entries.
  - Whole-zone self-check: dangling nets 66 → 1 (WAKE_IN_MON).
  - The zone project now has 20 pages; sheets were set to A1 by API (see memory easyeda-quirks).
  - **Built and verified:** MCU rebuild + 9 input pages, in about 2 h.
    - Zone 2,638 parts; whole-zone check 2,656 entries, 0 mismatches.
    - ERC: only WAKE_IN_MON dangling (Connectors), 6 expected ONENETNAME stubs on the TOLL FETs, 2 known CMC grid warnings.
  - Gotchas (in memory easyeda-quirks):
    - a netlist read right after a big save can lag: one false "152 mismatches" cleared on re-check;
    - deleting the ONENETNAME FET stubs disconnects the stacked source pins: rebuilt, fixed;
    - 40 control-page pull-downs were off-grid: moved.
- **Next:**
  1. Connectors page (TE AS layouts + H-MTD; WAKE_IN_MON monitor as on the gateway).
  2. Four-way re-audit of both boards, including a page-by-page visual pass, before the combined order.
  3. PBM-PT, TCCM, pedal sensor, cluster.
  4. Gateway PCB1 ECO together with the Ethernet switch rework.

## Earlier (2026-12-07, evening): zone controller in EasyEDA, 9 of 14 pages built and verified (LED ports added; gigabit Ethernet; 766 parts)

- **EasyEDA:**
  - The owner logged the editor tab back in, which reloaded it. After any reload, re-run `top.__eda = eda;` from Advanced > Run Script, then reload the builder and specs (hidden file input from `PDCM/.upload/`; see `easyeda-quirks.md`).
  - `createProject` fails even with a valid session, so the project "Silverado Zone Controller Rev A" was created with the UI's New Project button. Pages were added by API (14).
- **Built and netlist-verified, 0 pin mismatches each (ADR-046 amendment):**
  - Power 129, MCU 88 + TC397 sub-parts, Outputs 1–3 284, Low-side and lines 81, Comms 53, Ethernet 53. Total 688.
  - ERC: only the 85 dangling nets that go to the unbuilt pages.
- **Caught before drawing:**
  - the BSP75NQTA tab is the source (spec fixed);
  - F-RAM pin 7 is DNU;
  - the F-RAM QSPI balls are 5 V pads (TXU0304-Q1 added);
  - ADR-046's claim that the 1G PHY drops in was wrong under RMII (corrected);
  - zone-spec lines that had gone stale (Ethernet RMII, sensor supplies, wetting, the page table).
- **Gigabit uplink (owner "Go ahead", ADR-046 gigabit amendment):** Ethernet back on the gateway's 13 RGMII balls with a DP83TG720S (gateway page, follower strap); LS2–LS7_IN moved to F2/G19/D19/U11/T12/U12 (spares left: T13, U13, W4). The 812/818 don't fit RGMII here (no 125 MHz GREFCLK); MACsec path = DP83TG721S (NDA). The gateway's zone ports need DP83TG720S PHYs.
- **New spec files (silverado-platform `hardware/zone/`):** `gen/gen_comms.py` → `comms_pages_spec.js`. `gen_lowside.py` is fixed. `power_page_spec.js` has C40 at y = 80.
- **Next (TODO Phase 4, cab zone block):**
  1. ~~LED ports page~~ done (TCAN1462V ×6, CMC footprints not fitted).
  2. Load power page (bank TVS vs reverse battery: check before picking).
  3. Universal-input review, then Inputs ×2 and Input control and wake, which carries the '595 chain: DEN/DSEL, CANn_TERM, LS_EN, WET_DEN/DSEL, OSPn_STB.
  4. Connectors (TE AS + H-MTD).
  5. Then PBM-PT, TCCM, pedal sensor, cluster.

## Earlier (2026-12-07, afternoon): GM SI 100 % saved; zone controller spec and first page specs

- **GM SI is fully saved** (owner "go ahead"):
  - 100 % of both trucks' menus plus linked pages: '98 4,104 + 537; donor 4,704 + 1,375.
  - 7,988 new images, 0 failures, 26.5 min.
  - The indexes are rebuilt. It is local and git-ignored. The memory file `gm-si-pipeline.md` has the method.
- **Switch decision:** the owner says hold off; the gateway Ethernet redesign waits. The owner will request the DP83TC818S datasheet from TI.
- **Zone controller Rev A (ADR-046):** silverado-platform `specs/zone-controller.md`.
  - Page specs in `hardware/zone/`: `power_page_spec.js`, `mcu_page_spec.js` (full pin plan), `outputs_pages_spec.js` (generated by `gen/gen_outputs.py`) and `lowside_page_spec.js` (`gen/gen_lowside.py`).
  - **Not built yet:** EasyEDA logged out (top-right "Login"), so the project can't be created. The owner logs in, then build Power → MCU → Outputs 1–3 → Low-side.
- **Next design work:**
  1. Universal-input circuit review: pull-up through PUMD3-Q + NSV45015, pull-down through NSV45015 + 2N7002BKS, RES through VOMDA1271 + 2N7002BKS + 1 k 0.1 %, and the wake thresholds. Then the Inputs pages.
  2. Then the Comms, LED-port, Load-power and Connectors pages, and the TE connector layouts.
  3. Other modules after that: PBM-PT, TCCM, pedal sensor, cluster.

## Earlier (2026-12-07, midday): 110 °C approved; SJA1105S function check; GM coverage measured

- **The owner approved the E3731i 110 °C exception** (ADR-036 amendment).
  - Sun-exposed spots use AS1163 + 125 °C LEDs.
  - Firmware dims and switches off by each LED's own temperature sensor.
- **SJA1105S function check** (ADR-043 note; `specs/gateway-ethernet-switch-research.md`):
  - It keeps gigabit on every port, 802.1AS, Qav, Qbv, Qci, L2 security filtering, and documented cascading.
  - It loses MACsec in the switch, 2.5G/10G, preemption/802.1CB, L3/L4 filtering and the on-chip CPU.
  - Recommendation: 4 × SJA1105S, 13 links.
- **PHY correction:**
  - The DP83TC818S-Q1 full datasheet is by TI request (public: an 18-page summary). The DP83TG721S-Q1 is under NDA.
  - Public, Grade 1: DP83TG720S-Q1 and DP83TC812S-Q1.
- **GM SI coverage, measured against the full menus:**
  - '98: 1,730 of 4,104 menu pages, plus 401 linked pages. Donor: 823 of 4,704, plus 1,156 linked.
  - Electrical is nearly complete. The real electrical gap is the '98 SIR (airbag) circuits; the rest of the misses are other engines and transmissions.
  - Mechanical sections are mostly unsaved.
  - The owner decides whether to save the rest before 2026-12-09, 3:57 pm.
- **Pending owner answers:**
  - 88Q5192 NDA or SJA1105S;
  - the DP83TC818S request;
  - the GM full save.
- **Next:** write `specs/zone-controller.md` (cab role first).

## Earlier (2026-12-07, morning): LED and switch questions; GM repair pages saved

- **OSIRE re-checked against ISELED, Melexis MeLiBu and AS1163: it stays the pick** (ADR-036 amendment).
  - No smart LED with the driver inside is rated above 110 °C.
  - The proposal for sun-exposed spots is AS1163 + 125 °C LEDs on the same OSP bus.
- **Backlight method** (ADR-036 amendment):
  - factory controls that are kept get a flex carrier that puts each LED where the bulb's glass sat. A factory socket has only 2 contacts, so the flex chains that control's LEDs to one connector;
  - boards we design put the LEDs on the button side, with no holes.
- **88Q5192 documents are NDA-only** (ADR-043 note; `specs/gateway-ethernet-switch-research.md`).
  - Route: an NDA through a franchised distributor, then a MyCases ticket for MyICP access.
  - Only the package outline and footprint are public.
  - Owner decides: pursue the NDA, or switch to 3 × SJA1105S.
- **GM SI batch 3 saved locally (git-ignored):** 612 repair and removal documents and 691 images (IP/cluster, lighting, HVAC, trim, doors, switches, transfer case, column, seats, body, brakes). Access ends 2026-12-09.
- **Pending owner answers:** E3731i 110 °C exception; 88Q5192 NDA or SJA1105S.
- **Next:** write `specs/zone-controller.md` (cab role first).

## Earlier (2026-12-06, late night): decisions for the remaining modules; cab zone spec started

- **Decisions this stretch (all in DECISIONS.md, pushed):**
  - ADR-036: cab lighting with OSIRE E3731i / OSP, about 6 cab-zone ports.
  - ADR-037: cabin mic array on the head unit (A2B); parked listening on the Key Node.
  - ADR-038, then ADR-040: every module mounts in the cab, and a dedicated **TCCM** owns the whole 4WD system.
  - ADR-039: Ethernet from day one; the gateway gets a switch.
  - ADR-041: 64 universal inputs per zone.
  - ADR-042: the OBS key is the start credential until the Key Node; switchover is configuration only.
  - ADR-043: **Infineon 88Q5192** switch; 105 °C exception; sealed M12 Starlink port; zones use the DP83TC818S-Q1.
  - ADR-044: DP83TG721S-Q1 PHYs (time sync, TC10), gateway black-box recorder, parked accelerometer.
  - ADR-045: the Key Node becomes the overhead **Security and Access Node (SAN)**.
- **Governing principles** (owner) are now in silverado-platform `CLAUDE.md` and PDCM `CLAUDE.md`:
  - overkill to the gateway standard;
  - top-tier automotive parts, no downgrades;
  - wire once;
  - connectors sized to the end state;
  - all modules in the cab;
  - one build process;
  - **keep improving until the single combined order**;
  - a **value review** every session.
- **Plans written:**
  - `specs/zone-controller-cab-requirements.md`: cab I/O, capacity, reuse, open decisions, conflicts, and the binding design standard;
  - `specs/gateway-ethernet-switch-research.md`;
  - `specs/security-remote-start.md`: sensors, alarm owner, remote start, two-way fob, SAN.
- **Build list:**
  1. cab zone;
  2. PBM-PT;
  3. TCCM;
  4. pedal sensor;
  5. cluster.

  Plus: the gateway Ethernet redesign before the combined order.
- **In progress:** the cab zone spec. Both research reports are in silverado-platform `specs/`:
  - `osp-led-ports-research.md`: TCAN1462-Q1 per port, 6-way port, power budget.
  - `zone-io-silicon-research.md`:
    - PROFET+2 Grade 1: BTS70020-1ESP / BTS7008-2EPA / BTS7040-2EPA (+ TPS2HB35-Q1 below 1 A).
    - BSP75N is obsolete → BTF3080EJ / BSP75NQ-13; heavy low-side BTS3011TE + INA186-Q1.
    - Discrete 64 inputs with ADS7038-Q1 + TLV7044-Q1.
  - **Next:** write `specs/zone-controller.md` (cab role first) from the requirements plus these. Board size and layers follow from about 40 + 30 cm² of I/O.
- **Pending owner answers:**
  - OSIRE E3731i 110 °C exception (ADR-036);
  - Infineon 88Q5192 documents (owner tries myInfineon on 2026-12-07; fallback 3 × SJA1105S).
- **Owner actions:**
  - get the Infineon 88Q5192 documents (myInfineon) into `PDCM/hardware/datasheets/88Q5192/`;
  - look for a two-way remote, or approve our own fob;
  - reserve the TC397s.
- **Value review notes:** the three ADR-044 improvements were proposed and accepted. Next candidates: zone-side 1588 time sync, and the black-box part temperature grade.

## Last session (2026-12-06, night): gateway PCB routed at 8 layers (ADR-034)

- **Owner:** "Go to 8 layers", then (after EasyEDA's autorouters failed) "you can figure this one out even if it means you doing it manually in the browser". No downloads (Freerouting was declined).
- **Stack-up:** Top sig · In1 GND · In2 sig · In3 power pours · In4 GND · In5 sig · In6 GND · Bottom sig.
- **Our own router** in this repo, `tools/easyeda_router/`:
  - `router_worker.js`: grid A* with negotiated congestion (PathFinder), exact clearance fields, power width levels.
  - `router_main.js`: reads the board, runs the worker, writes the vias and tracks.
  - How to load and drive it is in memory (`easyeda-quirks`, "Own router").
  - Result: 288 nets, 660 connections, 58 passes in 7.4 min. 5,326 segments, 573 vias.
- **Hand work:**
  - The ETH_MDI pair (caps → J501) is a coupled 0.127/0.127 mm pair on Top, with NO_POURS keep-outs.
  - C25 moved next to the core supply (L4/U3/R19).
  - CANB_5V In3 pour extended (x ≥ 136, down to y 37.4).
  - 5 power-class dog-bones widened to 0.2 mm.
- **Finishing:** Top/Bottom GND pours and 540 stitching vias (2 mm edge fence, 6.4 mm grid).
- **Result: EasyEDA DRC 0 errors, 0 ratlines. Saved.**
- **Next:**
  1. Silkscreen pass.
  2. Fab outputs: confirm the JLC 8-layer impedance stack-up and the MDI pair geometry first.
  3. Case design.
- RGMII skew is ≤ ~50 ps; accepted (ADR-034).
- **Connectors resized (ADR-035), owner:** "two terminal connectors for the CAN network… way too many conductor paths".
  - CAN ports: AS208-35 (6-way) → **AS208-98PN** (3 × #20): A H, B L, C GND. Platform-wide.
  - J500: AS214-97PA (12-way) → **AS210-98PA** (6 × #20): A VBAT_IN, B GND, E VBAT2_IN, D GND, F WAKE_IN, C spare.
  - New footprints, symbols and devices in the personal library.
  - Schematic swapped and netlist-verified, PCB updated at the same positions.
  - 21 nets re-routed by the router. **DRC 0, ratlines 0, saved.**
  - Confirm the box-mount part numbers and stock before ordering.
- **Board size kept (160 × 110).** Owner asked whether a bigger board would help crowding:
  - Parts cover ~37 % of the top side. The crowding is inside deliberately tight clusters.
  - A bigger board would only buy hand-rework room and wider connector spacing.
- **Silkscreen pass:**
  - 300 designators moved beside their own parts, 18 of them at 80 % text.
  - 4 went to the assembly layer: FB201, R203, R223, U200.
  - Result: 0 text-on-text and 0 text-on-pad. Saved; DRC 0, ratlines 0.
- **Assembly:** any big board house (JLC, PCBWay) can assemble everything: both sides, BGA with X-ray, the THT connectors.
- **JLC catalogue check (5 boards):**
  - 70 of 94 lines are in stock; the other 24 go to authorized distributors (`hardware/gateway/sourcing.md`).
  - **Owner: "all top of the line parts": no swaps to fit stock.**
  - TC397: JLC had exactly 5, so reserve them.
- **Owner plan: order all modules at once.** Next, design the cab zone controller, then PBM-PT, the pedal sensor and the cluster. Gateway fab outputs come with the combined order.
- **Later:** search for a 125 °C automotive indicator LED.

## Last session (2026-12-06, later): powertrain swap plan from GM service information

- **Donor (by VIN, decodes as 2011, not 2012):** 2011 Silverado 2500HD 4WD.
  - 6.0 L96 with the E78 ECM, which has **three** connectors.
  - 6L90 (MYD).
  - **NQF** electric-shift transfer case (Magna MP1625/1626; label decodes to 12 Nov 2010, P/N 24257578/76, 4LO 2.68:1).
- **Target:** '98 K1500. OBS axles stay. 3-button 4WD panel (NV243 selectable).
- **GM SI** via the owner's ACDelco TDS login, until **2026-12-09 3:57 pm**. The owner also has one SPS2 credit for programming the E78.
  - Saved locally (git-ignored): 1,979 donor pages and 1,248 diagrams; 1,521 OBS pages and 912 diagrams.
  - Path: silverado-platform `specs/powertrain-swap/gm-reference/`.
  - The pipeline is in memory (`gm-si-pipeline`).
- **The plan** is in silverado-platform `specs/powertrain-swap/`:
  - README, bridge (function-by-function synthesis), powertrain-power, transfer-case-controller, pedal, features
  - donor/ chapters: engine-ecm, transmission-6l90, transfer-case-nqf, body-network-power
  - obs/ chapters: obs-1998, obs-controls
  - harness/ CSVs: connector BOM with GM part numbers, pigtails, terminals and tools; KEEP/BRIDGE/DROP per circuit; bridge pins; OBS switch inventory
  - tools/ (parsers and generators)
- **Owner decisions this session:**
  - **ADR-029:** the gateway transmits a growing whitelist of body-module messages on GM's bus. Needed for cruise, A/C request, crank request, power mode, brake status and charging target, because the L96 E78 has no wired cruise or A/C inputs.
  - **ADR-030:** our own contactless dual-output sensor in the OBS 6.5 diesel pedal from the start. The diesel pots fault the E78.
  - **Electric fans** replace the clutch fan.
  - A **solid-state powertrain power module (PBM-PT)** that follows the ECM's relay commands in hardware is proposed in `powertrain-power.md`. It becomes ADR-031 after the owner's choices.
- **Owner calls resolved** ("Go with all your recommendations. Don't worry about the lighting laws"):
  - **ADR-031:** PBM built twice. PBM-PT powers everything the ECM/TCM need plus fans, starter and fuel pump; PBM-AUX takes the accessories. Electric fans replace the clutch fan.
  - **ADR-032:** 32 universal inputs per zone board (amends ADR-026); door modules (DDM/PDM) take the door switches and lock motors.
  - **Swap D3–D5:** NQF now with an NQH-ready controller; axle actuator on the cab zone; 4LO through ECM X1:4 first.
  - **Lighting:** headlamp OFF = off, HEAD = AUTO (owner correction); brake wins over hazards; lighting laws out of scope.
- **Build order for the drivetrain** (owner, platform ARCHITECTURE A7):
  1. gateway
  2. bench test
  3. cab zone controller
  4. PBM-PT
  5. pedal sensor
  6. cluster (IPC-Silverado, added by the owner)
  - Later: front/rear zones, PBM-AUX, door modules, Key Node.
- **Owner's next physical step:** the pre-teardown measurements on the running OBS truck (bridge.md §2), above all ABS speed circuit 1827.
- **Gateway PCB:** EasyEDA's autorouter never produced a usable result. Superseded by the 8-layer routing session above (ADR-034).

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

## Last session (2026-12-06): gateway schematic finished
- Owner answers ("overkill and over engineer everything") → **ADR-028**:
  - Kept the TPS25200-Q1 bank switch, now with FAULT and rail monitors.
  - Rosenberger H-MTD (E6S147-40MT5-A, sealed, 125 °C) over MATEnet (MATEnet is 105 °C).
  - AS214-97PA keyway A power/wake connector with two battery feeds (LM74700-Q1 ideal diodes replace the D2 Schottky) and a hardwired WAKE_IN.
- **All six pages are drawn and verified:** 422 parts; every spec pin matches the netlist; no single-pin nets; ERC shows only the 2 CMC grid warnings.
- **Pre-layout checks (2026-12-06, platform `8a1c69a`):**
  - **Surge-stopper SOA:** fail at 125 °C (Tj ~187 °C in a hard short). Fixed with Q1 → IPB120N10S4-03 (D2PAK) and C_TMR → 4.7 µF: Tj ≤ ~151 °C and ≥ 450 ms load-dump ride-through.
  - **125 °C audit of all 92 LCSC parts:**
    - RTC PCF85263A (85 °C) → MCP7940N-E.
    - 885-series fuses (85 °C) → Littelfuse 0452004.MRL.
    - Tact switches (85 °C) → Samtec TSW headers JP2 (stay-awake) / JP101 (reset).
    - PZ254V headers (105 °C) → Samtec TSW.
    - Indicator LEDs (100 °C) are a documented exception.
  - **DAP connector (FTSH-105) numbering:** OK.
- **PCB1 started (platform `e9639b2`):**
  - 6 layers; outline 160 × 110 mm; 4 plated M3 holes on GND.
  - 423 parts placed by `hardware/gateway/pcb_placer.js` + `pcb_floorplan.js`: connector field on the top side under one lid, TC397 rotated 270 with its decoupling on the bottom, power down the left side.
  - DRC: no clearance errors; 292 nets unrouted.
  - The 20 MHz crystal was hand-moved next to its balls.
- **Owner, 2026-12-06:** custom case designed around the board, with all harness connectors through one lid.
- **PCB progress (all saved in EasyEDA PCB1; steps in platform `hardware/gateway/pcb_setup.js`):**
  - **Placement polished:** crystal 5 mm from its balls; TLF35584 buck-boost tight round its left-side pins; Ethernet chain in a straight line to J501.
  - **Rules:** 0.1 mm track/space, 0.127 mm other copper, 0.2/0.4 mm vias.
  - **BGA fanout:** 192 vias, with 27 decoupling caps on the bottom between them.
  - **GND:** solid pours on Inner1 and Inner4 plus 390 stitching vias, so GND is fully connected.
  - **Inner3:** VDD, CANA_5V and CANB_5V pours with 36 stitching vias.
  - **Width rules:** set on 46 power nets.
  - **DRC:** clean apart from unrouted nets.
- **Routing:** EasyEDA's *ultra-fast* autorouter, started 2026-12-06 with the `ROUTER` config in `pcb_setup.js`.
  - It writes nothing until it finishes. Check it with `getAutoJobStatus`/`getAutoJobLog`.
  - If the session is gone, rerun `__GWPCB.autoroute()` after `top.__eda = eda;`.
  - The standard engine is unusable on this board.
  - Expect ~34 open nets after the first pass, to finish by hand.
- **Next:** finish the open nets, DRC, RGMII length check, outer-layer GND pour, silkscreen, fab outputs (Gerbers, BOM, pick-and-place), then the fab-check list in TODO.md.

## Gateway schematic in EasyEDA (built 2026-12-05/06)
- **EasyEDA project "Silverado Gateway Rev A"** (owner's Personal workspace). Pages: Power, MCU, CAN-A, CAN-B, Ethernet, Connectors. PCB1 is empty.
  - Created 2026-12-04 20:16 by the previous session as an empty skeleton. The PC restart lost nothing.
- **Power page (A2) DONE:** 99 parts, built by script from silverado-platform `hardware/gateway/power_page_spec.js` with `hardware/gateway/easyeda_builder.js`. Every pin was checked against the spec through the netlist: 0 mismatches, no duplicates. ERC: only the 8 nets that end on the MCU page (TLF_SDI/SDO/SCL, PORST_N, ESR1_N, TLF_ERR, VGATE1P, TLF_SS1_MCU).
- **MCU page (A2) DONE:** TC397 (3 sub-parts) + 86 support parts, from `hardware/gateway/mcu_page_spec.js`. All 292 balls checked against the spec through the netlist (0 mismatches, 106 no-connects verified open). ERC: only the 67 nets that end on the CAN-A/CAN-B/Ethernet pages. The pin allocation table is in `specs/gateway.md` §6.1.
  - Critical strap: P14.5 (HWCFG1) 2.2 k to GND = EVR33 off, because VDDP3 comes from the TLS205 (kit R140).
  - Pin functions and pad domains were parsed by word position (`hardware/gateway/tc39x_parse2.py`); the plain-text parser (`tc39x_parse.py`) mis-assigns functions at row boundaries, so don't use it.
- **Ethernet page (A2) DONE (2026-12-05):** DP83TG720S-Q1 + 70 parts, from `hardware/gateway/ethernet_page_spec.js`. 0 netlist mismatches; NC pins verified open; all 17 MCU↔PHY nets join. Design notes in platform `specs/gateway.md` §6.2. Highlights:
  - GREFCLK = PHY CLKOUT switched to 125 MHz by firmware (reg 0x453); the default is 25 MHz.
  - Straps: RGMII TX+RX delay in the PHY, master, managed mode, address 0. ETH_RST_N 2.2 k pull-down.
  - New PHY rails from V_COM (TLF35584 QCO, otherwise idle): TPS628501-Q1 → 1.05 V core, and a second TLS205 → PHY analog 3.3 V. This keeps the main TLS205 at ~0.3 W instead of ~0.6 W at 125 °C ambient.
- **CAN-A / CAN-B pages DONE (2026-12-05; FAULT + rail monitor added 2026-12-06 → 68 parts each):** originally 64 parts each, from `hardware/gateway/can_page_spec.js` (one generator, `__canBankSpec(bank, base)`). 0 netlist mismatches. Notes in platform `specs/gateway.md` §6.3.
  - Per channel: TCAN1463DMTRQ1 (VSUP = VIN_F, VCC = bank 5 V, VIO = V_UC); WAKE and INH_MASK to GND; INH → 100 k + BAV70-Q OR → WAKE_OR; PESD2CANFD24VT-QR; switched split termination.
  - **ADR-017 corrected:** TLX9185A is a phototransistor coupler. New switch: 2 × 57.6 Ω → 2N7002BKS common-source pair (the source is the split node, 4.7 nF to GND), gates driven by a VOMDA1271 photovoltaic driver; LED from 5V_CAN via 470 Ω, switched by 2N7002KQBZ from TERM (10 k pull-down = unterminated by default).
  - **Bank switch: TPS25200-Q1 eFuse** (R_ILIM 200 k = 420–554 mA, EN 10 k pull-down). Owner kept it 2026-12-06. FAULT → P02.0/P02.1, rail ÷ 2 → AN6/AN7.
- **Connectors page DONE (2026-12-06):** 17 parts, from `hardware/gateway/connectors_page_spec.js`; pinout in platform `specs/gateway.md` §6.4.
  - J500 TE AS214-97PA (C VBAT_IN, M GND, G VBAT2_IN, L GND, A WAKE_IN, 7 spare).
  - J501 Rosenberger H-MTD E6S147-40MT5-A (1/2 ETH_MDI_P/N, 3–6 shield → GND).
  - J510–J513 / J520–J523 AS208-35PN (1 H, 2 L, 3 GND).
  - WAKE_IN: 100 nF, 10 k pulse-proof, PTVS26VS1UR, BAV70-Q → WAKE_OR; monitor on AN5.
  - New personal-library devices `TE AS214-97PA` and `ROS E6S147-40MT5-A` (footprints from MIL-STD-1560C 14-97 and the Rosenberger datasheet; confirm them against the makers' drawings before fab).
- **Power page updated 2026-12-06:** 111 parts.
  - Feed B: F2/D8/C35.
  - U6/U7 LM74700-Q1 + Q4/Q5 IPD50N10S3L-16 (C3279057) replace D2; EN = V_PREREG.
  - R7 now monitors VBAT_F (AN0); R28/R29/C39 → VBAT2_ADC (AN4).
- **Builder fix:** the T/B and L/R shorthand now applies to 2-pin parts only (contacts named B/L had left J500 unwired; caught in the log and rebuilt). Personal-library parts are built with `window.__dev['PL:<name>']` keys.
- **Next: PCB layout.**
- **Datasheet access:**
  - TI parts: `https://www.ti.com/document-viewer/<PART>/datasheet`. It's HTML; click the TOC links and read `.content-area`.
  - Others: `https://pdf.elecfans.com/<MFR>/<PART>.html` + pdf.js, or the LCSC datasheet PDF in Chrome (screenshot it).
  - LCSC stock/price: `fetch('https://wmsc.lcsc.com/ftps/wm/product/detail?productCode=Cxxxx')` from an lcsc.com tab.
  - Rosenberger: `https://products.rosenberger.com/_ocassets/db/<part with -Y>.pdf` (for example E6S14A-40MT5-Y.pdf) opens in Chrome's viewer. The product pages say which housing (single/quad), which coding and which backend.
- **Spec corrections (written into silverado-platform `specs/gateway.md` §2a/§2b on 2026-12-05):**
  - TLF11251EP is a **half bridge**, not a buck (datasheet Rev 1.02 p.21-22). The TC397 EVRC must stay **on** in SMPS mode: VGATE1P → PWM, VGATE1N → LSCON (6.2 k pull-down). VS = V_PREREG (5.8 V; range 3.5–7 V), VCC = V_UC. Table 10: C_VS 10 µF, C_VDD 22 µF, L 3.3 µH.
  - Front end re-sized for the gateway load (~8–10 W worst case, ~1.8 A at a 4.5 V crank): R_SNS 33 → **20 mΩ** (2.5 A limit; Rev B's 33 mΩ = 1.5 A implies a 50 mV threshold), fuse 2 → **4 A** (0885004.DR). Still to check against the IPD50N10S3L-16 SOA curve (~34 W for ~28 ms on a short).
  - TLS205B0EJV33 3.3 V is exactly what the Infineon kit uses (from V_PREREG, EN = V_UC, 10 nF on BYP).
  - TLS4120D0EPV50 (CAN 5 V): FREQ open = default high frequency (~2.2 MHz); Table 11 → 2.2 µH + 2 × 22 µF.
  - The BTS7040-2EPA bank switch (CAN-A/CAN-B pages) would run at 5 V, in the PROFET+2 "lower extended" range (3.1/4.1–6 V); parameters can deviate. Owner decision pending.
  - The EasyEDA symbol for TLF35584QVVS1 (C540204) names pins differently from the kit: 22 = MPS (kit TM), 37/38 = FB1/2 (FB4/5), 39 = N.C. (AG4 → GND per kit). Wired by pin number, as in the kit.

## RESUME HERE
0. **Gateway PCB layout** in EasyEDA "Silverado Gateway Rev A": placement, rules, fanout, planes and stitching done (2026-12-06); signal routing in progress (ultra-fast autorouter, then hand finishing). The schematic is complete and verified. Before fab: run the checks in TODO.md (IPD50N10S3L-16 SOA, footprints vs the makers' drawings, Rosenberger availability).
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
