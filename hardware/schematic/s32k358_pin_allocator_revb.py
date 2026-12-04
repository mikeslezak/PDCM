#!/usr/bin/env python3
"""
S32K358 (HDQFP-172) pin allocation for PDCM Rev B (ADR-014/015/016, ADR-023).

Reuses the IOMUX parser from s32k358_pin_allocator.py and allocates the Rev B
signal set: PROFET+2 IN/DEN/DSEL/IS, H-bridge, CAN0, Key Node wake,
power-supply control/status, switch inputs, analog sensors.

Placement-aware (ADR-023): each signal gets the pad that faces the parts it
connects to on the PCB, under the same function rules as before:
  - fixed pins: CAN0, JTAG, RESET; reserved: VRC_CTRL
  - wake inputs on WKPU pads
  - PWM outputs on an unused eMIOS channel of type H/X/Y
  - analog inputs on a unique ADC channel (precision P or standard S; not the
    X external-mux channels), at most 11 per ADC instance
  - outputs on output-capable pads (not GPI-only)
Cost = ring travel around U1: ring_radius x the angle between the pad and the
signal's destination, both seen from U1's centre. That is the part of the
route length the pad choice controls. Solved exactly as an integer program
(scipy.optimize.milp / HiGHS).

Pads in BLOCKED_PADS have no legal PCB escape and are never allocated.
`--keep` re-solves against the current pin_allocation_revb.json with a per-pin
change penalty (KEEP_COST), so a late change moves as few pins as possible.

Inputs : pcb_placement_revb.json (U1 centre, pad positions and a destination
         per signal, exported from the EasyEDA PCB) + the NXP IOMUX sheet.
Outputs: pin_allocation_revb.json (signal -> pin/pad/function) and a report.
"""
import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import lil_matrix

sys.path.insert(0, str(Path(__file__).parent))
from s32k358_pin_allocator import parse_iomux, build_pin_db  # noqa: E402

OUT_JSON = Path(__file__).parent / 'pin_allocation_revb.json'
OUT_REPORT = Path(__file__).parent / 'pin_allocation_revb_report.txt'
PLACEMENT = Path(__file__).parent / 'pcb_placement_revb.json'

# --------------------------------------------------------------------------
# Signal set
# --------------------------------------------------------------------------
FIXED = {
    # signal: (pin, function)
    'CAN0_TX': ('PTC3', 'CAN0_TX'),
    'CAN0_RX': ('PTC2', 'CAN0_RX'),
    'JTAG_TMS': ('PTA4', 'JTAG_TMS/SWD_DIO'),
    'JTAG_TCK': ('PTC4', 'JTAG_TCK/SWD_CLK'),
    'JTAG_TDI': ('PTC5', 'JTAG_TDI'),
    'JTAG_TDO': ('PTA10', 'JTAG_TDO/SWO'),
    'RESET_B': ('PTA5', 'RESET_b'),
}
RESERVED = {
    'PTE13': 'VRC_CTRL — NC in V15 SMPS mode (datasheet Fig. 25)',
}
# Pads with no legal PCB escape: the power/decoupling fan-out around U1 leaves them no lane.
BLOCKED_PADS = {
    56: 'S side: lane taken by the pin-58 GND via and C16 (V15 decoupling); no other via spot',
    126: 'NE corner: no under-body via slot between pads 124 and 128 (+5V) on either via row',
    # W side: the escape band in front of the V15 SMPS group, crystal X1 and VREFH filter holds
    # about 16 signals; these pads found no channel (no via fits within ~1.6 mm of their tips).
    **{p: 'W side: no escape past the V15 SMPS group / crystal / VREFH filter' for p in (5, 6, 10, 13, 31, 32, 33, 34, 35, 41)},
    96: 'E side (CAN transceiver corner): no ring slot left, escape enclosed by the CAN/E-ring routing',
    # S side, checked on the 12-layer board (ADR-024): no via fits within 2.6-3 mm of these pads.
    62: 'S side: V11 decoupling cap under the pad, V15/V11 vias beside it, pin-61/63 In2 escapes; no via pocket',
    **{p: 'no legal via within 2.6 mm of the pad (escape check on the 12-layer board)' for p in (11, 70, 72)},
}

# Inputs that must be able to wake the MCU from STANDBY (WKPU-capable pads)
# CAN0_RX_WAKE: second pad on the CAN0_RX net (PTC2 has no WKPU) so bus activity can wake
# the MCU from STANDBY (ADR-013: DDM NFC auth arrives over CAN while PDCM sleeps). It may
# join the CAN0_RX net anywhere, so its destination is the transceiver end.
WAKE_INPUTS = ['KEY_WAKE_MCU', 'CAN0_RX_WAKE', 'SW_START_BTN', 'SW_BRAKE_SW1', 'SW_BRAKE_SW2',
               'SW_HAZARD', 'SW_HORN', 'SW_FLASH_PASS']

# PWM outputs (eMIOS). PROFET PWM channels run 100-200 Hz (ADR-016).
# ADR-019: FAN1/FAN2/BLOWER power moved to the Power Bank Module; these eMIOS channels now
# drive the brushless controllers' PWM command lines (protected low-side, open-drain).
PWM_OUTPUTS = ['FAN1_PWM', 'FAN2_PWM', 'BLOWER_PWM', 'FUELPUMP_IN',
               'LOBEAM_L_IN', 'LOBEAM_R_IN', 'HIBEAM_L_IN', 'HIBEAM_R_IN',
               'DRL_IN', 'INTERIOR_IN', 'COURTESY_IN',
               'SEATHTR_L_IN', 'SEATHTR_R_IN',
               'HB_IN1', 'HB_IN2', 'START_LED']
PWM_CHANNEL_TYPES = {'H', 'X', 'Y'}   # type G channels are not used for PWM

# Analog inputs: one per PROFET device (IS), H-bridge IPROPI, sensors.
# ADR-019: PH1-PH4 and PH6 left the PDCM. PH1-PH3 pads read back the fan/blower command
# lines (open-load / short detection). Spare pads are whatever stays unallocated.
PH_ADC = ['FAN1_CMD_FB', 'FAN2_CMD_FB', 'BLOWER_CMD_FB', 'PH5_ADC',
          'PH7_ADC', 'PH8_ADC', 'PH9_ADC']
ADC_TYPE_COST = {'P': 0.0, 'S': 0.2}  # X = external-mux channels: not used
ADC_PER_INSTANCE_MAX = 11
ADC_INPUTS = (PH_ADC +
              [f'PM{i}_ADC' for i in range(1, 8)] +
              [f'PL{i}_ADC' for i in range(1, 13)] +
              ['HB_CS_ADC', 'BATT_ADC', 'TC_POS_ADC'])

# Plain digital inputs (GPI-only pads preferred)
DIG_INPUTS = ['SW_HIGH_BEAM', 'SW_WIPER_HI', 'SW_WIPER_INT', 'SW_WIPER_LO',
              'SW_WASHER', 'SW_REVERSE', 'SW_TURN_L', 'SW_TURN_R', 'SW_AC_REQ',
              'HB_NFAULT', 'PG_5V', 'SURGE_FLT']

# Plain digital outputs
# ADR-019: LIGHTBAR/ACC moved to the Power Bank Module. FUT_EXT became CRANK_EN, the
# hardwired starter interlock to the PBM.
PROFET_GPIO_CH = ['WIPER', 'HORN', 'HTR_MASTER',
                  'TURN_L', 'TURN_R', 'BRAKE_L', 'BRAKE_R', 'REVERSE', 'AC_CLUTCH',
                  'FRONT_AXLE', 'ROCK_LT', 'BED_LT', 'PUDDLE', 'CRANK_EN',
                  'AMP1', 'AMP2', 'HU_EN', 'GCM', 'CAM_FRONT', 'CAM_REAR',
                  'CAM_SIDE', 'PARK_SENS', 'RADAR', 'GPS_CELL', 'DASHCAM', 'FUT_MOD',
                  'EXP1', 'EXP2', 'EXP3', 'EXP4', 'EXP5', 'EXP6']
DIG_OUTPUTS = ([f'{c}_IN' for c in PROFET_GPIO_CH] +
               ['DEN_H', 'DEN_M', 'DEN_L', 'PF_DSEL',
                'HB_NSLEEP', 'CAN0_STBY', 'PWR_PS',
                # ADR-017: software-switchable CAN termination (daisy-chain, any position).
                'CAN0_TERM_EN'])

# Small tie-breakers on top of ring travel (mm-equivalent)
INNER_ROW_COST = 0.3      # inner-row pads escape inward through a via
EMIOS_OTHER_INST_COST = 0.5  # prefer eMIOS_1 so PWM shares one counter instance where possible
# Congestion: the ring is cut into SECTOR_DEG sectors; each signal loads every sector it passes on
# its way round U1. SECTOR_WEIGHT (mm per signal) trades total ring travel against the busiest one.
SECTOR_DEG = 10
SECTOR_WEIGHT = 15.0
# Signal/pad pairs that routed nowhere on the PCB (escape enclosed); the solver must not reuse them.
AVOID = {}
# With --keep and a non-empty MOVABLE, every other signal is frozen on its current pad (used for
# a late fix that must not disturb nets already routed on the PCB).
MOVABLE = {'SW_WIPER_INT'}  # earlier fix: HORN_IN 96 -> 67
# --keep: re-solve against the current pin_allocation_revb.json, charging this (mm-equivalent) for
# every signal that changes pad, so a late change (e.g. a newly blocked pad) moves as few pins as
# possible. Without --keep the allocation is solved from scratch.
KEEP_COST = 10.0


def wkpu_of(p):
    m = re.search(r'WKPU\[(\d+)\]', p['composite'])
    return int(m.group(1)) if m else None


def side_of(pad):
    return 'W' if pad <= 43 else 'S' if pad <= 86 else 'E' if pad <= 129 else 'N'


def is_inner_row(pad):
    # outer row = odd pads on the W/E sides, even pads on the S/N sides
    return (pad % 2 == 0) if side_of(pad) in 'WE' else (pad % 2 == 1)


def main():
    pinout, gpio_pins, adc_map, emios_map = parse_iomux()
    pins = build_pin_db(pinout, gpio_pins, adc_map, emios_map)
    place = json.loads(PLACEMENT.read_text(encoding='utf-8'))
    cx, cy = place['u1_center']
    ring_r = place['ring_radius']
    padxy = {int(k): v for k, v in place['pads'].items()}
    dest = dict(place['dest'])
    dest['CAN0_RX_WAKE'] = dest['CAN0_RX']   # may join the CAN0_RX net at the transceiver end

    def ring(pad, d):
        px, py = padxy[pad]
        a = abs(math.atan2(py - cy, px - cx) - math.atan2(d[1] - cy, d[0] - cx))
        return ring_r * min(a, 2 * math.pi - a)

    # 1. fixed + reserved
    # The legacy parser drops PTA4/PTC4/PTC5 (JTAG-default rows overwrite the GPIO row);
    # they are JTAG-only here anyway, so record them with their verified HDQFP-172 pads.
    jtag_pads = {'PTA4': 170, 'PTC4': 166, 'PTC5': 165}
    alloc = {}
    taken = set(RESERVED)
    for sig, (pin, func) in FIXED.items():
        alloc[sig] = {'pin': pin, 'pad': pins[pin]['pad'] if pin in pins else jtag_pads[pin], 'func': func}
        taken.add(pin)
    taken |= {n for n, p in pins.items() if p['pad'] in BLOCKED_PADS}
    usable = [n for n in pins if n not in taken]
    keep = {}
    if '--keep' in sys.argv[1:]:
        keep = {s: a['pad'] for s, a in json.loads(OUT_JSON.read_text(encoding='utf-8')).items()}

    # 2. candidates: (signal, pin, function, exclusive resource, ADC instance, cost)
    groups = ([(s, 'W') for s in WAKE_INPUTS] + [(s, 'P') for s in PWM_OUTPUTS] +
              [(s, 'A') for s in ADC_INPUTS] + [(s, 'I') for s in DIG_INPUTS] +
              [(s, 'O') for s in DIG_OUTPUTS])
    missing = [s for s, _ in groups if s not in dest]
    if missing:
        print('no PCB destination for: ' + ', '.join(missing))
        return 1
    var = []
    for sig, kind in groups:
        for n in usable:
            p = pins[n]
            base = ring(p['pad'], dest[sig]) + (INNER_ROW_COST if is_inner_row(p['pad']) else 0.0)
            if p['pad'] in AVOID.get(sig, ()):
                continue
            if keep and MOVABLE and sig not in MOVABLE and keep.get(sig) != p['pad']:
                continue
            if keep and keep.get(sig) != p['pad']:
                base += KEEP_COST
            if kind == 'W':
                if wkpu_of(p) is not None:
                    var.append((sig, n, f'GPIO in + WKPU[{wkpu_of(p)}]', None, None, base))
            elif kind == 'P':
                if p['is_gpi']:
                    continue
                for (inst, ch, suf) in p['emios']:
                    if suf in PWM_CHANNEL_TYPES:
                        var.append((sig, n, f'eMIOS_{inst}_CH[{ch}]_{suf}', ('emios', inst, ch), None,
                                    base + (EMIOS_OTHER_INST_COST if inst != 1 else 0.0)))
            elif kind == 'A':
                for (inst, typ, ch, fname) in p['adc']:
                    if typ in ADC_TYPE_COST:
                        var.append((sig, n, fname, ('adc', inst, typ, ch), inst, base + ADC_TYPE_COST[typ]))
            elif kind == 'I':
                var.append((sig, n, 'GPIO in', None, None, base))
            elif not p['is_gpi']:
                var.append((sig, n, 'GPIO out', None, None, base))

    # 3. integer program: every signal exactly once; every pad, eMIOS channel and ADC channel at
    #    most once; at most ADC_PER_INSTANCE_MAX analog inputs per ADC instance. A continuous
    #    variable M bounds the busiest ring sector (signals passing it on their way round U1);
    #    the objective is total ring travel + SECTOR_WEIGHT * M.
    def sectors(pad, d):
        px, py = padxy[pad]
        a_pad = math.degrees(math.atan2(py - cy, px - cx))
        turn = (math.degrees(math.atan2(d[1] - cy, d[0] - cx)) - a_pad + 540) % 360 - 180
        steps = int(abs(turn) // SECTOR_DEG)
        return {int(((a_pad + math.copysign(k * SECTOR_DEG, turn)) % 360) // SECTOR_DEG) for k in range(steps + 1)}

    rows = defaultdict(list)
    for i, (sig, n, _func, res_key, inst, _cost) in enumerate(var):
        rows[('sig', sig)].append(i)
        rows[('pin', n)].append(i)
        if res_key:
            rows[res_key].append(i)
        if inst is not None:
            rows[('adc_instance', inst)].append(i)
        for s in sectors(pins[n]['pad'], dest[sig]):
            rows[('sector', s)].append(i)
    keys = list(rows)
    m_col = len(var)
    A = lil_matrix((len(keys), len(var) + 1))
    lo, hi = [], []
    for r, k in enumerate(keys):
        for i in rows[k]:
            A[r, i] = 1
        if k[0] == 'sector':            # load(sector) - M <= 0
            A[r, m_col] = -1
            lo.append(-np.inf)
            hi.append(0)
        else:
            lo.append(1 if k[0] == 'sig' else 0)
            hi.append(ADC_PER_INSTANCE_MAX if k[0] == 'adc_instance' else 1)
    cost = np.array([v[5] for v in var] + [SECTOR_WEIGHT])
    integrality = np.ones(len(var) + 1)
    integrality[m_col] = 0
    upper = np.ones(len(var) + 1)
    upper[m_col] = np.inf
    res = milp(cost, integrality=integrality, bounds=Bounds(0, upper),
               constraints=LinearConstraint(A.tocsr(), lo, hi))
    if not res.success:
        print(f'allocation infeasible: {res.message}')
        return 1
    max_sector = res.x[m_col]
    ring_of = {}
    inst_load = {0: 0, 1: 0, 2: 0}
    for i in np.nonzero(res.x[:m_col] > 0.5)[0]:
        sig, n, func, _res_key, inst, _cost = var[i]
        alloc[sig] = {'pin': n, 'pad': pins[n]['pad'], 'func': func}
        ring_of[sig] = ring(pins[n]['pad'], dest[sig])
        if inst is not None:
            inst_load[inst] += 1

    # report
    used = {a['pin'] for a in alloc.values()}
    left = [n for n in usable if n not in used]
    per_side = defaultdict(int)
    for sig, _ in groups:
        per_side[side_of(alloc[sig]['pad'])] += 1
    lines = [f'S32K358 Rev B pin allocation (placement-aware, ADR-023) — '
             f'{len(alloc)}/{len(FIXED) + len(groups)} signals allocated',
             f'ring travel around U1: {sum(ring_of.values()):.0f} mm in total, busiest {SECTOR_DEG}-degree '
             f'sector {max_sector:.0f} signals; allocated signals per side: '
             + ', '.join(f'{k} {per_side[k]}' for k in 'WSEN'),
             f'free I/O pads remaining: {len(left)}  (ADC-capable: {sum(pins[n]["has_adc"] for n in left)}, '
             f'GPI-only: {sum(pins[n]["is_gpi"] for n in left)})',
             f'ADC instance load: {inst_load}', '']
    for sig in sorted(alloc, key=lambda s: alloc[s]['pad']):
        a = alloc[sig]
        ring_txt = f'  ring {ring_of[sig]:4.1f} mm' if sig in ring_of else ''
        lines.append(f'  pad {a["pad"]:3d}  {a["pin"]:6s}  {sig:16s} {a["func"]:22s}{ring_txt}')
    lines.append('')
    lines.append('Free pads: ' + ', '.join(f'{n}({pins[n]["pad"]})' for n in sorted(left, key=lambda n: pins[n]['pad'])))
    OUT_REPORT.write_text('\n'.join(lines), encoding='utf-8')
    OUT_JSON.write_text(json.dumps(alloc, indent=1), encoding='utf-8')
    print('\n'.join(lines[:4]))
    return 0


if __name__ == '__main__':
    sys.exit(main())
