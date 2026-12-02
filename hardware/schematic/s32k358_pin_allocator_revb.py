#!/usr/bin/env python3
"""
S32K358 (HDQFP-172) pin allocation for PDCM Rev B (ADR-014/015/016).

Reuses the IOMUX parser from s32k358_pin_allocator.py, then allocates the
Rev B signal set: PROFET+2 IN/DEN/DSEL/IS, H-bridge, CAN0, Key Node wake,
power-supply control/status, switch inputs, analog sensors.

Allocation order is scarcest-resource first so nothing starves:
  fixed pins -> WKPU inputs -> eMIOS PWM -> ADC -> inputs -> outputs

Output: pin_allocation_revb.json (signal -> pin/pad/function) and a report.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from s32k358_pin_allocator import parse_iomux, build_pin_db  # noqa: E402

OUT_JSON = Path(__file__).parent / 'pin_allocation_revb.json'
OUT_REPORT = Path(__file__).parent / 'pin_allocation_revb_report.txt'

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

# Inputs that must be able to wake the MCU from STANDBY (WKPU-capable pads)
# CAN0_RX_WAKE: second pad on the CAN0_RX net (PTC2 has no WKPU) so bus activity can wake
# the MCU from STANDBY (ADR-013: DDM NFC auth arrives over CAN while PDCM sleeps).
WAKE_INPUTS = ['KEY_WAKE_MCU', 'CAN0_RX_WAKE', 'SW_START_BTN', 'SW_BRAKE_SW1', 'SW_BRAKE_SW2',
               'SW_HAZARD', 'SW_HORN', 'SW_FLASH_PASS']

# PWM outputs (eMIOS). PROFET PWM channels run 100-200 Hz (ADR-016).
# ADR-019: FAN1/FAN2/BLOWER power moved to the Power Bank Module; these eMIOS channels now
# drive the brushless controllers' PWM command lines (protected low-side, open-drain).
# Renamed in place — list position decides the pad, so nothing else moves.
PWM_OUTPUTS = ['FAN1_PWM', 'FAN2_PWM', 'BLOWER_PWM', 'FUELPUMP_IN',
               'LOBEAM_L_IN', 'LOBEAM_R_IN', 'HIBEAM_L_IN', 'HIBEAM_R_IN',
               'DRL_IN', 'INTERIOR_IN', 'COURTESY_IN',
               'SEATHTR_L_IN', 'SEATHTR_R_IN',
               'HB_IN1', 'HB_IN2', 'START_LED']

# Analog inputs: one per PROFET device (IS), H-bridge IPROPI, sensors.
# ADR-019: PH1-PH4 and PH6 left the PDCM. PH1-PH3 pads read back the fan/blower command
# lines (open-load / short detection); PH4/PH6 pads are spare. Same list positions as before.
PH_ADC = ['FAN1_CMD_FB', 'FAN2_CMD_FB', 'BLOWER_CMD_FB', 'SPARE_ADC1', 'PH5_ADC',
          'SPARE_ADC2', 'PH7_ADC', 'PH8_ADC', 'PH9_ADC']
ADC_INPUTS = (PH_ADC +
              [f'PM{i}_ADC' for i in range(1, 8)] +
              [f'PL{i}_ADC' for i in range(1, 13)] +
              ['HB_CS_ADC', 'BATT_ADC', 'TC_POS_ADC'])

# Plain digital inputs (GPI-only pads preferred)
DIG_INPUTS = ['SW_HIGH_BEAM', 'SW_WIPER_HI', 'SW_WIPER_INT', 'SW_WIPER_LO',
              'SW_WASHER', 'SW_REVERSE', 'SW_TURN_L', 'SW_TURN_R', 'SW_AC_REQ',
              'HB_NFAULT', 'PG_5V', 'SURGE_FLT']

# Plain digital outputs
# ADR-019: LIGHTBAR/ACC moved to the Power Bank Module -> their pads are spare (kept in
# place so no other assignment moves). FUT_EXT became CRANK_EN, the hardwired starter
# interlock to the PBM.
PROFET_GPIO_CH = ['SPARE_DO1', 'SPARE_DO2', 'WIPER', 'HORN', 'HTR_MASTER',
                  'TURN_L', 'TURN_R', 'BRAKE_L', 'BRAKE_R', 'REVERSE', 'AC_CLUTCH',
                  'FRONT_AXLE', 'ROCK_LT', 'BED_LT', 'PUDDLE', 'CRANK_EN',
                  'AMP1', 'AMP2', 'HU_EN', 'GCM', 'CAM_FRONT', 'CAM_REAR',
                  'CAM_SIDE', 'PARK_SENS', 'RADAR', 'GPS_CELL', 'DASHCAM', 'FUT_MOD',
                  'EXP1', 'EXP2', 'EXP3', 'EXP4', 'EXP5', 'EXP6']
DIG_OUTPUTS = ([c if c.startswith('SPARE') else f'{c}_IN' for c in PROFET_GPIO_CH] +
               ['DEN_H', 'DEN_M', 'DEN_L', 'PF_DSEL',
                'HB_NSLEEP', 'CAN0_STBY', 'PWR_PS',
                # ADR-017: software-switchable CAN termination (daisy-chain, any position).
                # Appended last so earlier assignments never move.
                'CAN0_TERM_EN'])


def wkpu_of(p):
    m = re.search(r'WKPU\[(\d+)\]', p['composite'])
    return int(m.group(1)) if m else None


def main():
    pinout, gpio_pins, adc_map, emios_map = parse_iomux()
    pins = build_pin_db(pinout, gpio_pins, adc_map, emios_map)
    alloc = {}
    used_adc = set()     # (inst, type, ch)
    used_emios = set()   # (inst, ch)
    log = []

    def take(pin, sig, func):
        assert pins[pin]['assigned'] is None, f'{pin} already used by {pins[pin]["assigned"]}'
        pins[pin]['assigned'] = sig
        alloc[sig] = {'pin': pin, 'pad': pins[pin]['pad'], 'func': func}

    # 1. fixed + reserved
    # The legacy parser drops PTA4/PTC4/PTC5 (JTAG-default rows overwrite the GPIO row);
    # they are JTAG-only here anyway, so record them with their verified HDQFP-172 pads.
    jtag_pads = {'PTA4': 170, 'PTC4': 166, 'PTC5': 165}
    for sig, (pin, func) in FIXED.items():
        if pin in pins:
            take(pin, sig, func)
        else:
            alloc[sig] = {'pin': pin, 'pad': jtag_pads[pin], 'func': func}
    for pin, why in RESERVED.items():
        if pin in pins:
            pins[pin]['assigned'] = f'RESERVED ({why})'

    free = lambda: [n for n, p in pins.items() if p['assigned'] is None]

    # 2. WKPU inputs — non-ADC first to keep ADC pads for analog
    for sig in WAKE_INPUTS:
        cands = [n for n in free() if wkpu_of(pins[n]) is not None]
        cands.sort(key=lambda n: (pins[n]['has_adc'], pins[n]['pad']))
        if not cands:
            log.append(f'NO WKPU PIN for {sig}')
            continue
        n = cands[0]
        take(n, sig, f'GPIO in + WKPU[{wkpu_of(pins[n])}]')

    # 3. PWM outputs — any eMIOS instance/channel not yet used, output-capable pad
    for sig in PWM_OUTPUTS:
        best = None
        for n in free():
            p = pins[n]
            if p['is_gpi']:
                continue
            for (inst, ch, suf) in p['emios']:
                if (inst, ch) in used_emios:
                    continue
                key = (p['has_adc'], inst != 1, ch, p['pad'])
                if best is None or key < best[0]:
                    best = (key, n, inst, ch, suf)
        if not best:
            log.append(f'NO eMIOS PIN for {sig}')
            continue
        _, n, inst, ch, suf = best
        used_emios.add((inst, ch))
        take(n, sig, f'eMIOS_{inst}_CH[{ch}]_{suf}')

    # 4. ADC inputs — spread across instances, unique (inst, type, ch)
    inst_load = {0: 0, 1: 0, 2: 0}
    for sig in ADC_INPUTS:
        best = None
        for n in free():
            p = pins[n]
            for (inst, typ, ch, fname) in p['adc']:
                if (inst, typ, ch) in used_adc:
                    continue
                key = (inst_load[inst], {'P': 0, 'S': 1, 'X': 2}[typ], p['is_gpi'] is False, p['pad'])
                if best is None or key < best[0]:
                    best = (key, n, inst, typ, ch, fname)
        if not best:
            log.append(f'NO ADC PIN for {sig}')
            continue
        _, n, inst, typ, ch, fname = best
        used_adc.add((inst, typ, ch))
        inst_load[inst] += 1
        take(n, sig, fname)

    # 5. digital inputs — GPI-only first, then non-ADC, then anything
    for sig in DIG_INPUTS:
        cands = free()
        cands.sort(key=lambda n: (not pins[n]['is_gpi'], pins[n]['has_adc'], pins[n]['pad']))
        if not cands:
            log.append(f'NO PIN for input {sig}')
            continue
        take(cands[0], sig, 'GPIO in')

    # 6. digital outputs — output-capable, non-ADC first
    for sig in DIG_OUTPUTS:
        cands = [n for n in free() if not pins[n]['is_gpi']]
        cands.sort(key=lambda n: (pins[n]['has_adc'], pins[n]['pad']))
        if not cands:
            log.append(f'NO PIN for output {sig}')
            continue
        take(cands[0], sig, 'GPIO out')

    # report
    left = free()
    total = len(FIXED) + len(WAKE_INPUTS) + len(PWM_OUTPUTS) + len(ADC_INPUTS) + len(DIG_INPUTS) + len(DIG_OUTPUTS)
    lines = [f'S32K358 Rev B pin allocation — {len(alloc)}/{total} signals allocated',
             f'free I/O pads remaining: {len(left)}  (ADC-capable: {sum(pins[n]["has_adc"] for n in left)}, '
             f'GPI-only: {sum(pins[n]["is_gpi"] for n in left)})',
             f'ADC instance load: {inst_load}', '']
    lines += [f'!! {m}' for m in log]
    for sig in sorted(alloc, key=lambda s: alloc[s]['pad']):
        a = alloc[sig]
        lines.append(f'  pad {a["pad"]:3d}  {a["pin"]:6s}  {sig:16s} {a["func"]}')
    lines.append('')
    lines.append('Free pads: ' + ', '.join(f'{n}({pins[n]["pad"]})' for n in sorted(left, key=lambda n: pins[n]['pad'])))
    OUT_REPORT.write_text('\n'.join(lines), encoding='utf-8')
    OUT_JSON.write_text(json.dumps(alloc, indent=1), encoding='utf-8')
    print('\n'.join(lines[:4 + len(log)]))
    return 0 if not log else 1


if __name__ == '__main__':
    sys.exit(main())
