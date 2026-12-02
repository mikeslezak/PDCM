# PDCM Rev B — Harness Connector Pinout

TE Deutsch Autosport AS PCB box-mount receptacles, keyway N (ADR-018). Contact positions per
MIL-STD-1560C (`as_insert_arrangements.json`); PCB tails per TE envelope drawing 603592.
EasyEDA devices: personal library, `TE AS2xx-xxxx` (symbol `TE_AS2xx-xxxx`, footprint `TE_AS2xx-xxxx_PCB`).

**Gender:** J4/J5/J6 are **socket (S)** receptacles — the PDCM is the energized side. J7/J8 are
**pin (P)** receptacles so every CAN daisy-chain cable is identical (socket plug both ends).
Socket footprints are the MIL-STD-1560 pin-face pattern mirrored in X (footprint top view =
mating face, connector stands on the board with its face away from the PCB).

**EasyEDA naming note:** EasyEDA pad numbers are case-insensitive (it upper-cases them on save).
MIL-38999 lowercase contacts are therefore entered as doubled letters: `AA` = contact **a**,
`BB` = **b**, … `JJ` = **j**. Only J5 (18-32) has lowercase contacts.

**Before fab:** cross-check these layouts against TE's own AS insert drawings (AS214-35, AS218-32,
AS222-21, AS208-35) — the footprints are built from the MIL standard the AS inserts follow.

Spare contacts are flagged no-connect in the schematic; fit cavity filler plugs in the harness plug.

## J4 — AS222-21SN (shell 22, 21 × #16, 20 A/contact)

Pin assignment re-optimised 2026-12-02 against the PCB ring layout (min-total-path matching, then crossing removal): every output runs radially from its PROFET cell to its contact. All ≥ 4 A outputs are on outer-ring contacts; inner-ring contacts (P–W, X) — reachable only through ~2 mm gaps between outer pads — carry ≤ 3.5 A.

| Contact | Net | Load / note |
|---|---|---|
| A | FRONT_AXLE | PM6 |
| B | WIPER | PH7 BTS7002 |
| C | HORN | PH8 BTS7002 |
| D | LOBEAM_L | PM1 |
| E | LOBEAM_R | PM1 |
| F | TURN_R | PM3 |
| G | HIBEAM_L | PM2 |
| H | HIBEAM_R | PM2 |
| J | SEATHTR_L | PM7 (fed via HTR_MASTER cascade) |
| K | SEATHTR_R | PM7 (fed via HTR_MASTER cascade) |
| L | REVERSE | PM5 |
| M | AC_CLUTCH | PM5 |
| N | FUELPUMP | PH5 BTS7002 |
| P | — | spare |
| R | ROCK_LT | PM6 |
| S | TURN_L | PM3 |
| T | TC_MOTOR_B | DRV8876 OUT2 |
| U | TC_MOTOR_A | DRV8876 OUT1 — NP246 encoder motor |
| V | BRAKE_L | PM4 |
| W | BRAKE_R | PM4 |
| X | — | spare |
## J5 — AS218-32SN (shell 18, 32 × #20, 7.5 A/contact)

Re-optimised 2026-12-02 with J4 (same method). Innermost ring (f, g, h, j) left spare — it would need two gap crossings.

| Contact | Net | Contact | Net |
|---|---|---|---|
| A | INTERIOR | T | DRL |
| B | EXP1 | U | spare |
| C | COURTESY | V | EXP2 |
| D | BED_LT | W | EXP4 |
| E | EXP3 | X | PUDDLE |
| F | **CRANK_EN** (starter interlock → PBM, ADR-019) | Y | spare |
| G | AMP1 | Z | spare |
| H | AMP2 | a (`AA`) | EXP6 |
| J | EXP5 | b (`BB`) | CAM_FRONT |
| K | HU_EN | c (`CC`) | spare |
| L | GCM | d (`DD`) | RADAR |
| M | CAM_REAR | e (`EE`) | DASHCAM |
| N | CAM_SIDE | f (`FF`) | spare |
| P | PARK_SENS | g (`GG`) | spare |
| R | GPS_CELL | h (`HH`) | spare |
| S | FUT_MOD | j (`JJ`) | spare |
## J6 — AS214-35SN (shell 14, 37 × #22D, 5 A/contact)

| Contact | Net | Contact | Net |
|---|---|---|---|
| 1 | SWIN_START_BTN | 19 | KEY_WAKE_N (Key Node, active-low) |
| 2 | SWIN_BRAKE_SW1 | 20 | BTN_LED_P |
| 3 | SWIN_BRAKE_SW2 | 21 | BTN_LED_N |
| 4 | SWIN_HAZARD | 22 | SENS_5V (TC position sensor supply) |
| 5 | SWIN_HORN | 23 | TC_POS_SIG |
| 6 | SWIN_FLASH_PASS | 24 | GND — sensor return (route as its own trace to the analog ground point) |
| 7 | SWIN_HIGH_BEAM | 25 | FAN1_CMD (open-drain PWM, ADR-019) |
| 8 | SWIN_TURN_L | 26 | FAN2_CMD |
| 9 | SWIN_TURN_R | 27 | BLOWER_CMD |
| 10 | SWIN_WIPER_LO | 28–36 | spare (9) |
| 11 | SWIN_WIPER_HI | 37 | GND — switch return |
| 12 | SWIN_WIPER_INT | | |
| 13 | SWIN_WASHER | | |
| 14 | SWIN_REVERSE | | |
| 15 | SWIN_AC_REQ | | |
| 16, 17, 18 | GND — switch returns | | |

Switches are switch-to-ground (active-low); return each switch cluster on its own GND contact.

## J7 / J8 — AS208-35PN (shell 8, 6 × #22D) — CAN IN / CAN OUT (ADR-017)

Identical pinout, straight pass-through, so a module can sit anywhere in the chain.

| Contact | Net |
|---|---|
| 1 | CAN0_H |
| 2 | CAN0_L |
| 3 | GND (CAN signal ground reference) |
| 4–6 | spare |

Cable shield (if used) terminates 360° in the backshell, not on a contact.

## J1 / J2 — power entry

VBAT feed and GND per ADR-018 (sealed studs). PCB-side terminal not yet selected — see TODO.
J9 = JTAG/SWD header (FTSH-105), renamed from J1 so J1/J2 stay reserved for power entry.
