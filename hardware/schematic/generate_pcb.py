#!/usr/bin/env python3
"""PDCM KiCad 9 PCB Layout Generator.

Generates a pre-placed 4-layer PCB with:
- All ~280 components placed in organized zones
- Board outline (280×200mm)
- 4-layer stackup (F.Cu / GND / +12V / B.Cu), 2oz copper
- GND and +12V copper pour zones
- 4× M3 mounting holes at corners
- Thermal vias under MOSFETs and MCU

Usage: /c/Python314/python generate_pcb.py

After generation:
  1. Open PDCM.kicad_pro in KiCad 9
  2. Open PCB Editor → Tools → Update PCB from Schematic (imports nets)
  3. Route traces interactively
"""

import os
import re
import uuid
import math
from pathlib import Path

# ============================================================
# Constants
# ============================================================
KICAD_FP_DIR = r"C:\Program Files\KiCad\9.0\share\kicad\footprints"
CUSTOM_FP_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "PDCM.pretty")
OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))
KICAD_VERSION = 20241229  # KiCad 9.0 PCB format version

BOARD_W = 280.0   # mm
BOARD_H = 200.0   # mm
BOARD_MARGIN = 5.0 # mm edge clearance
MOUNT_INSET = 5.0  # mounting hole inset from edge

# Via specs
VIA_DRILL = 0.3
VIA_SIZE = 0.6
THERMAL_VIA_DRILL = 0.3
THERMAL_VIA_SIZE = 0.6


def new_uuid():
    return str(uuid.uuid4())


# ============================================================
# Schematic Parser — extract component list from .kicad_sch
# ============================================================
def parse_schematic_components(sch_dir):
    """Parse all .kicad_sch files and extract component info.
    Returns list of dicts: {ref, lib_id, value, footprint, uuid, sheet}
    """
    components = []
    sch_files = sorted(Path(sch_dir).glob("*.kicad_sch"))

    for sch_file in sch_files:
        sheet_name = sch_file.stem
        if sheet_name == "PDCM":
            continue  # Skip root — it only has sheet references

        content = sch_file.read_text(encoding="utf-8")
        # Find all symbol blocks (not lib_symbols section)
        # Each component starts with (symbol\n\t\t(lib_id "...")
        # We need to find top-level symbol blocks in the schematic
        components.extend(_extract_symbols_from_sheet(content, sheet_name))

    return components


def parse_sheet_map(sch_dir):
    """Parse root schematic to build sheet_stem -> {uuid, sheetname, sheetfile} mapping."""
    root_path = os.path.join(sch_dir, "PDCM.kicad_sch")
    content = Path(root_path).read_text(encoding="utf-8")
    sheet_map = {}
    # Match sheet blocks: uuid, Sheetname property, Sheetfile property
    for m in re.finditer(
        r'\(sheet\b.*?\(uuid "([^"]+)"\).*?'
        r'\(property "Sheetname" "([^"]+)".*?'
        r'\(property "Sheetfile" "([^"]+)"',
        content, re.DOTALL
    ):
        sheet_uuid = m.group(1)
        sheet_name = m.group(2)
        sheet_file = m.group(3)
        sheet_stem = sheet_file.replace(".kicad_sch", "")
        sheet_map[sheet_stem] = {
            "uuid": sheet_uuid,
            "sheetname": sheet_name,
            "sheetfile": sheet_file,
        }
    return sheet_map


def _extract_symbols_from_sheet(content, sheet_name):
    """Extract component symbols from a single schematic sheet."""
    results = []
    # Find symbol blocks — they appear as direct children of kicad_sch
    # Pattern: tab + (symbol\n\t\t(lib_id "...")
    i = 0
    n = len(content)

    while i < n:
        # Look for "\t(symbol\n" at the start of a line
        marker = "\t(symbol\n"
        idx = content.find(marker, i)
        if idx == -1:
            break

        # Make sure this is a schematic symbol, not lib_symbols
        # Check we're not inside a (lib_symbols ...) block
        prev_newline = content.rfind("\n", 0, idx)
        if prev_newline == -1:
            prev_newline = 0

        # Extract the full symbol block by matching parens
        block_start = idx + 1  # skip the leading tab
        depth = 0
        j = block_start
        while j < n:
            if content[j] == "(":
                depth += 1
            elif content[j] == ")":
                depth -= 1
                if depth == 0:
                    break
            j += 1

        if j >= n:
            i = idx + len(marker)
            continue

        block = content[block_start:j + 1]
        i = j + 1

        # Parse the block for component info
        comp = _parse_symbol_block(block, sheet_name)
        if comp:
            results.append(comp)

    return results


def _parse_symbol_block(block, sheet_name):
    """Parse a single symbol block to extract ref, lib_id, value, footprint, uuid."""
    # lib_id
    m = re.search(r'\(lib_id "([^"]+)"\)', block)
    if not m:
        return None
    lib_id = m.group(1)

    # Skip power symbols — they don't go on the PCB
    if lib_id.startswith("power:"):
        return None

    # uuid
    m = re.search(r'\(uuid "([^"]+)"\)', block)
    comp_uuid = m.group(1) if m else new_uuid()

    # Properties
    ref = _extract_property(block, "Reference") or ""
    value = _extract_property(block, "Value") or ""
    footprint = _extract_property(block, "Footprint") or ""

    # Skip non-component refs (power flags, etc.)
    if ref.startswith("#") or not ref:
        return None

    if not footprint:
        return None  # No footprint assigned — can't place on PCB

    return {
        "ref": ref,
        "lib_id": lib_id,
        "value": value,
        "footprint": footprint,
        "uuid": comp_uuid,
        "sheet": sheet_name,
    }


def _extract_property(block, prop_name):
    """Extract a property value from a symbol block."""
    pattern = rf'\(property "{re.escape(prop_name)}" "([^"]*)"\)'
    # Handle multiline: property might span lines
    pattern2 = rf'\(property "{re.escape(prop_name)}" "([^"]*)"'
    m = re.search(pattern, block)
    if m:
        return m.group(1)
    m = re.search(pattern2, block)
    if m:
        return m.group(1)
    return None


# ============================================================
# Footprint Reader — load .kicad_mod files
# ============================================================
_fp_cache = {}


def load_footprint(fp_name):
    """Load a .kicad_mod file. fp_name = "Library:Footprint" """
    if fp_name in _fp_cache:
        return _fp_cache[fp_name]

    parts = fp_name.split(":", 1)
    if len(parts) != 2:
        return None

    lib_name, fp_base = parts

    # Check custom library first
    if lib_name == "PDCM":
        fp_path = os.path.join(CUSTOM_FP_DIR, f"{fp_base}.kicad_mod")
    else:
        fp_path = os.path.join(KICAD_FP_DIR, f"{lib_name}.pretty", f"{fp_base}.kicad_mod")

    if not os.path.exists(fp_path):
        print(f"  WARNING: Footprint not found: {fp_path}")
        _fp_cache[fp_name] = None
        return None

    with open(fp_path, "r", encoding="utf-8") as f:
        content = f.read()

    _fp_cache[fp_name] = content
    return content


def transform_footprint_for_pcb(fp_content, fp_name, ref, value, x, y, angle=0,
                                sch_path="", sheetname="", sheetfile=""):
    """Transform a .kicad_mod footprint for embedding in .kicad_pcb.

    Changes:
    - Replace footprint name with full lib:name
    - Remove (version ...) and (generator ...) lines
    - Add (uuid ...) and (at x y angle)
    - Add (path ...) for schematic linkage
    - Update Reference and Value properties
    """
    lines = fp_content.strip().split("\n")
    result = []
    uid = new_uuid()

    # First line: (footprint "name" → (footprint "lib:name"
    first = lines[0]
    m = re.match(r'\(footprint "([^"]*)"', first)
    if m:
        first = f'\t(footprint "{fp_name}"'
    result.append(first)

    # Add placement and uuid right after first line
    result.append(f'\t\t(layer "F.Cu")')
    result.append(f'\t\t(uuid "{uid}")')
    result.append(f'\t\t(at {x:.2f} {y:.2f}{f" {angle}" if angle else ""})')

    # Schematic linkage — lets "Update PCB from Schematic" match this footprint
    if sch_path:
        result.append(f'\t\t(path "{sch_path}")')
        result.append(f'\t\t(sheetname "/{sheetname}/")')
        result.append(f'\t\t(sheetfile "{sheetfile}")')

    skip_patterns = [
        "(version ", "(generator ", "(generator_version ",
        "(layer ",  # we already added layer
    ]

    ref_done = False
    val_done = False
    skip_depth = 0  # When > 0, we're skipping a multiline block

    for line in lines[1:]:
        stripped = line.strip()

        # If we're in a skip block, count parens until balanced
        if skip_depth > 0:
            skip_depth += stripped.count("(") - stripped.count(")")
            continue

        # Skip header metadata
        if any(stripped.startswith(p) for p in skip_patterns):
            continue

        # Update Reference text — detect and skip the entire block
        if ('fp_text reference' in stripped or 'property "Reference"' in stripped):
            if not ref_done:
                result.append(f'\t\t(property "Reference" "{ref}"')
                result.append(f'\t\t\t(at 0 -3.5)')
                result.append(f'\t\t\t(layer "F.SilkS")')
                result.append(f'\t\t\t(effects (font (size 1 1) (thickness 0.15)))')
                result.append(f'\t\t)')
                ref_done = True
            # Count parens to skip the original block
            skip_depth = stripped.count("(") - stripped.count(")")
            continue

        # Update Value text — detect and skip the entire block
        if ('fp_text value' in stripped or 'property "Value"' in stripped):
            if not val_done:
                result.append(f'\t\t(property "Value" "{value}"')
                result.append(f'\t\t\t(at 0 3.5)')
                result.append(f'\t\t\t(layer "F.Fab")')
                result.append(f'\t\t\t(effects (font (size 1 1) (thickness 0.15)))')
                result.append(f'\t\t)')
                val_done = True
            skip_depth = stripped.count("(") - stripped.count(")")
            continue

        # Keep all other content with extra tab for PCB nesting
        result.append("\t" + line.rstrip())

    return "\n".join(result) + "\n"


def make_simple_footprint(fp_name, ref, value, x, y, angle=0,
                          sch_path="", sheetname="", sheetfile=""):
    """Create a minimal footprint stub when the .kicad_mod file isn't found.
    KiCad's 'Update PCB from Schematic' will replace it with the real one.
    """
    uid = new_uuid()
    path_lines = ""
    if sch_path:
        path_lines = (f'\t\t(path "{sch_path}")\n'
                      f'\t\t(sheetname "/{sheetname}/")\n'
                      f'\t\t(sheetfile "{sheetfile}")\n')
    return f"""\t(footprint "{fp_name}"
\t\t(layer "F.Cu")
\t\t(uuid "{uid}")
\t\t(at {x:.2f} {y:.2f}{f" {angle}" if angle else ""})
{path_lines}\t\t(property "Reference" "{ref}"
\t\t\t(at 0 -2)
\t\t\t(layer "F.SilkS")
\t\t\t(effects (font (size 1 1) (thickness 0.15)))
\t\t)
\t\t(property "Value" "{value}"
\t\t\t(at 0 2)
\t\t\t(layer "F.Fab")
\t\t\t(effects (font (size 1 1) (thickness 0.15)))
\t\t)
\t)
"""


# ============================================================
# Placement Engine — zone-based component positioning
# ============================================================

# Zone definitions: (x_start, y_start, width, height) in mm from board origin
# Board origin is top-left corner
ZONES = {
    "power_input":   (10, 10, 70, 55),
    "mcu":           (85, 10, 100, 55),
    "switch_inputs": (190, 10, 80, 55),
    "connectors_top":    (10, 0, 260, 8),     # Top edge connectors
    "connectors_left":   (0, 10, 8, 120),     # Left edge connectors
    "connectors_right":  (272, 10, 8, 120),   # Right edge connectors
    "gate_drivers":  (10, 70, 260, 40),
    "output_stage":  (10, 115, 260, 55),
    "hbridge":       (10, 175, 80, 20),
}

# Map schematic sheets to zones
SHEET_ZONE_MAP = {
    "power_input":    "power_input",
    "mcu":            "mcu",
    "can_bus":        "mcu",           # CAN transceiver near MCU
    "gate_drivers_a": "gate_drivers",
    "gate_drivers_b": "gate_drivers",
    "output_stage_a": "output_stage",
    "output_stage_b": "output_stage",
    "hbridge":        "hbridge",
    "switch_inputs":  "switch_inputs",
    "connectors":     "connectors_top",
}

# Connectors get edge placement — map ref to edge zone
CONNECTOR_EDGE_MAP = {
    "J1":  "connectors_top",     # Battery — top
    "J3":  "connectors_top",     # Engine bay — top
    "J4":  "connectors_top",     # Front lights — top
    "J7":  "connectors_top",     # 4WD — top
    "J8":  "connectors_left",    # Steering stalks — left
    "J9":  "connectors_left",    # Dash switches — left
    "J10": "connectors_left",    # Brake switches — left
    "J11": "connectors_left",    # Trans/reverse — left
    "J2":  "connectors_right",   # CAN bus — right
    "J5":  "connectors_right",   # Rear lights — right
    "J6":  "connectors_right",   # Cabin — right
    "J12": "connectors_right",   # Electronics — right
    "J13": "connectors_right",   # Exterior aux — right
}


def compute_placements(components):
    """Assign (x, y) position to each component based on zone layout.
    Uses UUID as key since refs can duplicate across sheets.
    Returns dict: uuid -> (x, y, angle)
    """
    placements = {}

    # Group components by zone
    zone_groups = {}
    for comp in components:
        sheet = comp["sheet"]
        ref = comp["ref"]

        # Connectors get special edge placement
        if ref in CONNECTOR_EDGE_MAP:
            zone_key = CONNECTOR_EDGE_MAP[ref]
        else:
            zone_key = SHEET_ZONE_MAP.get(sheet, "output_stage")

        if zone_key not in zone_groups:
            zone_groups[zone_key] = []
        zone_groups[zone_key].append(comp)

    # Place components within each zone
    for zone_key, comps in zone_groups.items():
        zone = ZONES.get(zone_key)
        if not zone:
            # Fallback: place at board center
            for idx, comp in enumerate(comps):
                placements[comp["uuid"]] = (BOARD_W / 2 + idx * 5, BOARD_H / 2, 0)
            continue

        zx, zy, zw, zh = zone
        _place_zone_components(placements, comps, zx, zy, zw, zh, zone_key)

    return placements


def _place_zone_components(placements, comps, zx, zy, zw, zh, zone_key):
    """Place components within a rectangular zone using grid layout."""

    if zone_key in ("connectors_top", "connectors_left", "connectors_right"):
        _place_edge_connectors(placements, comps, zx, zy, zw, zh, zone_key)
        return

    if zone_key == "gate_drivers":
        _place_gate_drivers(placements, comps, zx, zy, zw, zh)
        return

    if zone_key == "output_stage":
        _place_output_stage(placements, comps, zx, zy, zw, zh)
        return

    # Generic grid placement
    # Separate ICs from passives for better grouping
    ics = [c for c in comps if c["ref"].startswith("U")]
    passives = [c for c in comps if not c["ref"].startswith("U")]

    # Place ICs first, then passives nearby
    spacing_x = max(8, zw / max(len(ics) + 1, 1))
    spacing_y = 15

    idx = 0
    for comp in ics:
        col = idx % max(1, int(zw / spacing_x))
        row = idx // max(1, int(zw / spacing_x))
        x = zx + 15 + col * spacing_x
        y = zy + 15 + row * spacing_y
        placements[comp["uuid"]] = (x, y, 0)
        idx += 1

    # Place passives in remaining space
    px_start = zx + 5
    py_start = zy + zh - 20
    p_spacing = 4

    for pidx, comp in enumerate(passives):
        col = pidx % max(1, int(zw / p_spacing))
        row = pidx // max(1, int(zw / p_spacing))
        x = px_start + col * p_spacing
        y = py_start + row * p_spacing
        # Clamp to zone
        x = min(x, zx + zw - 3)
        y = min(y, zy + zh - 3)
        placements[comp["uuid"]] = (x, y, 0)


def _place_edge_connectors(placements, comps, zx, zy, zw, zh, zone_key):
    """Place connectors along board edges."""
    n = len(comps)
    if n == 0:
        return

    if zone_key == "connectors_top":
        spacing = min(40, (BOARD_W - 40) / max(n, 1))
        for i, comp in enumerate(comps):
            x = 30 + i * spacing
            y = 5
            placements[comp["uuid"]] = (x, y, 0)

    elif zone_key == "connectors_left":
        spacing = min(25, 120 / max(n, 1))
        for i, comp in enumerate(comps):
            x = 5
            y = 15 + i * spacing
            placements[comp["uuid"]] = (x, y, 90)

    elif zone_key == "connectors_right":
        spacing = min(25, 120 / max(n, 1))
        for i, comp in enumerate(comps):
            x = BOARD_W - 5
            y = 15 + i * spacing
            placements[comp["uuid"]] = (x, y, 270)


def _place_gate_drivers(placements, comps, zx, zy, zw, zh):
    """Place TC4427A gate drivers in 3 rows × 8 columns with bypass caps nearby."""
    # Separate gate driver ICs from bypass caps
    gd_ics = sorted([c for c in comps if c["ref"].startswith("U_GD")],
                     key=lambda c: int(re.search(r'\d+', c["ref"].replace("U_GD", "")).group()))
    caps = [c for c in comps if c["ref"].startswith("C")]
    other = [c for c in comps if c not in gd_ics and c not in caps]

    cols = 8
    row_spacing = 12
    col_spacing = zw / (cols + 1)

    for i, comp in enumerate(gd_ics):
        col = i % cols
        row = i // cols
        x = zx + col_spacing * (col + 1)
        y = zy + 8 + row * row_spacing
        placements[comp["uuid"]] = (x, y, 0)

    # Place bypass caps next to their driver ICs
    for i, comp in enumerate(caps):
        if i < len(gd_ics):
            gd_uuid = gd_ics[i]["uuid"]
            if gd_uuid in placements:
                gx, gy, _ = placements[gd_uuid]
                placements[comp["uuid"]] = (gx + 5, gy + 3, 0)
                continue
        # Overflow caps
        x = zx + 5 + (i % 20) * 4
        y = zy + zh - 5
        placements[comp["uuid"]] = (x, y, 0)

    for i, comp in enumerate(other):
        placements[comp["uuid"]] = (zx + 5 + i * 4, zy + zh - 3, 0)


def _place_output_stage(placements, comps, zx, zy, zw, zh):
    """Place MOSFET output channels in rows.
    Each channel = MOSFET (Q) + shunt resistor (R) + INA180 (U) + gate resistor (R) + pulldown (R)
    """
    # Group by type
    fets = sorted([c for c in comps if c["ref"].startswith("Q")],
                  key=lambda c: int(re.search(r'\d+', c["ref"]).group()))
    inas = sorted([c for c in comps if c["ref"].startswith("U") and "INA" in c.get("value", "")],
                  key=lambda c: int(re.search(r'\d+', c["ref"]).group()))
    resistors = sorted([c for c in comps if c["ref"].startswith("R")],
                       key=lambda c: int(re.search(r'\d+', c["ref"]).group()))

    # Place MOSFETs in rows of 12, aligned for heatsink bar
    cols = 12
    fet_spacing_x = zw / (cols + 1)
    fet_spacing_y = 18

    for i, comp in enumerate(fets):
        col = i % cols
        row = i // cols
        x = zx + fet_spacing_x * (col + 1)
        y = zy + 8 + row * fet_spacing_y
        placements[comp["uuid"]] = (x, y, 0)

    # Place INA180s offset from their MOSFETs
    for i, comp in enumerate(inas):
        if i < len(fets):
            fet_uuid = fets[i]["uuid"]
            if fet_uuid in placements:
                fx, fy, _ = placements[fet_uuid]
                placements[comp["uuid"]] = (fx + 6, fy + 5, 0)
                continue
        placements[comp["uuid"]] = (zx + 5 + i * 5, zy + zh - 8, 0)

    # Place resistors in available space near their channels
    placed_r = 0
    for i, comp in enumerate(resistors):
        # Estimate which channel this resistor belongs to
        chan_idx = i // 3  # ~3 resistors per channel (gate, pulldown, shunt)
        if chan_idx < len(fets):
            fet_uuid = fets[chan_idx]["uuid"]
            if fet_uuid in placements:
                fx, fy, _ = placements[fet_uuid]
                offset_x = -5 + (i % 3) * 3
                offset_y = -3 + (i % 3) * 2
                placements[comp["uuid"]] = (fx + offset_x, fy + offset_y, 0)
                placed_r += 1
                continue
        # Overflow
        x = zx + 3 + (placed_r % 30) * 3
        y = zy + zh - 5 + (placed_r // 30) * 3
        y = min(y, zy + zh - 2)
        placements[comp["uuid"]] = (x, y, 0)
        placed_r += 1


# ============================================================
# PCB File Generator
# ============================================================

def generate_pcb_header():
    """Generate the PCB file header with 4-layer stackup."""
    return f"""(kicad_pcb
\t(version {KICAD_VERSION})
\t(generator "pdcm_pcb_generator")
\t(generator_version "1.0")
\t(general
\t\t(thickness 1.6)
\t\t(legacy_teardrops no)
\t)
\t(paper "A3")
\t(layers
\t\t(0 "F.Cu" signal)
\t\t(1 "In1.Cu" signal "GND")
\t\t(2 "In2.Cu" signal "+12V")
\t\t(31 "B.Cu" signal)
\t\t(32 "B.Adhes" user "B.Adhesive")
\t\t(33 "F.Adhes" user "F.Adhesive")
\t\t(34 "B.Paste" user)
\t\t(35 "F.Paste" user)
\t\t(36 "B.SilkS" user "B.Silkscreen")
\t\t(37 "F.SilkS" user "F.Silkscreen")
\t\t(38 "B.Mask" user "B.Mask")
\t\t(39 "F.Mask" user "F.Mask")
\t\t(40 "Dwgs.User" user "User.Drawings")
\t\t(41 "Cmts.User" user "User.Comments")
\t\t(42 "Eco1.User" user "User.Eco1")
\t\t(43 "Eco2.User" user "User.Eco2")
\t\t(44 "Edge.Cuts" user)
\t\t(45 "Margin" user)
\t\t(46 "B.CrtYd" user "B.Courtyard")
\t\t(47 "F.CrtYd" user "F.Courtyard")
\t\t(48 "B.Fab" user "B.Fabrication")
\t\t(49 "F.Fab" user "F.Fabrication")
\t\t(50 "User.1" user)
\t\t(51 "User.2" user)
\t)
"""


def generate_setup():
    """Generate PCB setup with design rules for 2oz copper, 4-layer."""
    return f"""\t(setup
\t\t(stackup
\t\t\t(layer "F.SilkS" (type "Top Silk Screen"))
\t\t\t(layer "F.Paste" (type "Top Solder Paste"))
\t\t\t(layer "F.Mask" (type "Top Solder Mask") (thickness 0.01))
\t\t\t(layer "F.Cu" (type "copper") (thickness 0.07))
\t\t\t(layer "dielectric 1" (type "prepreg") (thickness 0.2) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02))
\t\t\t(layer "In1.Cu" (type "copper") (thickness 0.07))
\t\t\t(layer "dielectric 2" (type "core") (thickness 0.8) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02))
\t\t\t(layer "In2.Cu" (type "copper") (thickness 0.07))
\t\t\t(layer "dielectric 3" (type "prepreg") (thickness 0.2) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02))
\t\t\t(layer "B.Cu" (type "copper") (thickness 0.07))
\t\t\t(layer "B.Mask" (type "Bottom Solder Mask") (thickness 0.01))
\t\t\t(layer "B.Paste" (type "Bottom Solder Paste"))
\t\t\t(layer "B.SilkS" (type "Bottom Silk Screen"))
\t\t\t(copper_finish "ENIG")
\t\t\t(dielectric_constraints no)
\t\t)
\t\t(pad_to_mask_clearance 0.05)
\t\t(allow_soldermask_bridges_in_footprints no)
\t\t(pcbplotparams
\t\t\t(layerselection 0x00010fc_ffffffff)
\t\t\t(plot_on_all_layers_selection 0x0000000_00000000)
\t\t\t(disableapertmacros no)
\t\t\t(usegerberextensions no)
\t\t\t(usegerberattributes yes)
\t\t\t(usegerberadvancedattributes yes)
\t\t\t(creategerberjobfile yes)
\t\t\t(dashed_line_dash_ratio 12.000000)
\t\t\t(dashed_line_gap_ratio 3.000000)
\t\t\t(svgprecision 4)
\t\t\t(plotframeref no)
\t\t\t(viasonmask no)
\t\t\t(mode 1)
\t\t\t(useauxorigin no)
\t\t\t(hpglpennumber 1)
\t\t\t(hpglpenspeed 20)
\t\t\t(hpglpendiameter 15.000000)
\t\t\t(pdf_front_fp_property_popups yes)
\t\t\t(pdf_back_fp_property_popups yes)
\t\t\t(pdf_metadata yes)
\t\t\t(excludeedgelayer yes)
\t\t\t(linewidth 0.100000)
\t\t\t(plotpadnumbers no)
\t\t\t(subtractmaskfromsilk no)
\t\t\t(outputformat 1)
\t\t\t(mirror no)
\t\t\t(drillshape 1)
\t\t\t(scaleselection 1)
\t\t\t(outputdirectory "")
\t\t)
\t)
"""


def generate_board_outline():
    """Generate board outline on Edge.Cuts layer."""
    lines = []
    lines.append(f'\t; ═══ Board Outline ({BOARD_W}mm × {BOARD_H}mm) ═══')
    # Rectangular outline with rounded corners (1mm radius)
    r = 1.0  # corner radius
    corners = [
        (r, 0, BOARD_W - r, 0),              # top
        (BOARD_W, r, BOARD_W, BOARD_H - r),  # right
        (BOARD_W - r, BOARD_H, r, BOARD_H),  # bottom
        (0, BOARD_H - r, 0, r),              # left
    ]
    for x1, y1, x2, y2 in corners:
        lines.append(f'\t(gr_line (start {x1:.2f} {y1:.2f}) (end {x2:.2f} {y2:.2f})')
        lines.append(f'\t\t(stroke (width 0.05) (type solid)) (layer "Edge.Cuts") (uuid "{new_uuid()}"))')

    # Corner arcs
    arcs = [
        (r, r, 0, r, r, 0),                                      # top-left
        (BOARD_W - r, r, BOARD_W - r, 0, BOARD_W, r),            # top-right
        (BOARD_W - r, BOARD_H - r, BOARD_W, BOARD_H - r, BOARD_W - r, BOARD_H),  # bottom-right
        (r, BOARD_H - r, r, BOARD_H, 0, BOARD_H - r),            # bottom-left
    ]
    for cx, cy, sx, sy, ex, ey in arcs:
        lines.append(f'\t(gr_arc (start {sx:.2f} {sy:.2f}) (mid {cx:.2f} {cy:.2f}) (end {ex:.2f} {ey:.2f})')
        lines.append(f'\t\t(stroke (width 0.05) (type solid)) (layer "Edge.Cuts") (uuid "{new_uuid()}"))')

    return "\n".join(lines) + "\n"


def generate_mounting_holes():
    """Generate 4× M3 mounting holes at corners."""
    lines = []
    lines.append(f'\t; ═══ Mounting Holes (M3, 4 corners) ═══')
    positions = [
        (MOUNT_INSET, MOUNT_INSET, "MH1"),
        (BOARD_W - MOUNT_INSET, MOUNT_INSET, "MH2"),
        (MOUNT_INSET, BOARD_H - MOUNT_INSET, "MH3"),
        (BOARD_W - MOUNT_INSET, BOARD_H - MOUNT_INSET, "MH4"),
    ]
    for x, y, ref in positions:
        uid = new_uuid()
        lines.append(f'\t(footprint "MountingHole:MountingHole_3.2mm_M3"')
        lines.append(f'\t\t(layer "F.Cu")')
        lines.append(f'\t\t(uuid "{uid}")')
        lines.append(f'\t\t(at {x:.2f} {y:.2f})')
        lines.append(f'\t\t(property "Reference" "{ref}"')
        lines.append(f'\t\t\t(at 0 -3)')
        lines.append(f'\t\t\t(layer "F.SilkS")')
        lines.append(f'\t\t\t(effects (font (size 1 1) (thickness 0.15)))')
        lines.append(f'\t\t)')
        lines.append(f'\t\t(property "Value" "MountingHole_M3"')
        lines.append(f'\t\t\t(at 0 3)')
        lines.append(f'\t\t\t(layer "F.Fab")')
        lines.append(f'\t\t\t(effects (font (size 1 1) (thickness 0.15)))')
        lines.append(f'\t\t)')
        # M3 hole: 3.2mm drill, 6.0mm pad (NPTH with copper ring)
        lines.append(f'\t\t(pad "" np_thru_hole circle (at 0 0) (size 6 6) (drill 3.2)')
        lines.append(f'\t\t\t(layers "*.Cu" "*.Mask"))')
        # Courtyard
        lines.append(f'\t\t(fp_circle (center 0 0) (end 3.5 0)')
        lines.append(f'\t\t\t(stroke (width 0.05) (type solid)) (layer "F.CrtYd"))')
        lines.append(f'\t)')

    return "\n".join(lines) + "\n"


def generate_copper_zones():
    """Generate GND zone on In1.Cu and +12V zone on In2.Cu."""
    lines = []
    m = BOARD_MARGIN

    # GND zone on In1.Cu (internal layer 1)
    uid_gnd = new_uuid()
    lines.append(f'\t; ═══ GND Copper Zone (In1.Cu) ═══')
    lines.append(f'\t(zone')
    lines.append(f'\t\t(net 0)')
    lines.append(f'\t\t(net_name "")')
    lines.append(f'\t\t(layer "In1.Cu")')
    lines.append(f'\t\t(uuid "{uid_gnd}")')
    lines.append(f'\t\t(name "GND")')
    lines.append(f'\t\t(hatch edge 0.5)')
    lines.append(f'\t\t(connect_pads (clearance 0.3))')
    lines.append(f'\t\t(min_thickness 0.25)')
    lines.append(f'\t\t(filled_areas_thickness no)')
    lines.append(f'\t\t(fill yes (thermal_gap 0.5) (thermal_bridge_width 0.5))')
    lines.append(f'\t\t(polygon')
    lines.append(f'\t\t\t(pts')
    lines.append(f'\t\t\t\t(xy {m:.2f} {m:.2f})')
    lines.append(f'\t\t\t\t(xy {BOARD_W - m:.2f} {m:.2f})')
    lines.append(f'\t\t\t\t(xy {BOARD_W - m:.2f} {BOARD_H - m:.2f})')
    lines.append(f'\t\t\t\t(xy {m:.2f} {BOARD_H - m:.2f})')
    lines.append(f'\t\t\t)')
    lines.append(f'\t\t)')
    lines.append(f'\t)')

    # +12V zone on In2.Cu (internal layer 2)
    uid_12v = new_uuid()
    lines.append(f'\t; ═══ +12V Copper Zone (In2.Cu) ═══')
    lines.append(f'\t(zone')
    lines.append(f'\t\t(net 0)')
    lines.append(f'\t\t(net_name "")')
    lines.append(f'\t\t(layer "In2.Cu")')
    lines.append(f'\t\t(uuid "{uid_12v}")')
    lines.append(f'\t\t(name "+12V")')
    lines.append(f'\t\t(hatch edge 0.5)')
    lines.append(f'\t\t(connect_pads (clearance 0.3))')
    lines.append(f'\t\t(min_thickness 0.25)')
    lines.append(f'\t\t(filled_areas_thickness no)')
    lines.append(f'\t\t(fill yes (thermal_gap 0.5) (thermal_bridge_width 0.5))')
    lines.append(f'\t\t(polygon')
    lines.append(f'\t\t\t(pts')
    lines.append(f'\t\t\t\t(xy {m:.2f} {m:.2f})')
    lines.append(f'\t\t\t\t(xy {BOARD_W - m:.2f} {m:.2f})')
    lines.append(f'\t\t\t\t(xy {BOARD_W - m:.2f} {BOARD_H - m:.2f})')
    lines.append(f'\t\t\t\t(xy {m:.2f} {BOARD_H - m:.2f})')
    lines.append(f'\t\t\t)')
    lines.append(f'\t\t)')
    lines.append(f'\t)')

    # Front copper GND zone (pour on F.Cu for ground connections)
    uid_f_gnd = new_uuid()
    lines.append(f'\t; ═══ GND Copper Zone (F.Cu — fill) ═══')
    lines.append(f'\t(zone')
    lines.append(f'\t\t(net 0)')
    lines.append(f'\t\t(net_name "")')
    lines.append(f'\t\t(layer "F.Cu")')
    lines.append(f'\t\t(uuid "{uid_f_gnd}")')
    lines.append(f'\t\t(name "GND_F")')
    lines.append(f'\t\t(hatch edge 0.5)')
    lines.append(f'\t\t(priority 0)')
    lines.append(f'\t\t(connect_pads (clearance 0.3))')
    lines.append(f'\t\t(min_thickness 0.25)')
    lines.append(f'\t\t(filled_areas_thickness no)')
    lines.append(f'\t\t(fill yes (thermal_gap 0.5) (thermal_bridge_width 0.5))')
    lines.append(f'\t\t(polygon')
    lines.append(f'\t\t\t(pts')
    lines.append(f'\t\t\t\t(xy {m:.2f} {m:.2f})')
    lines.append(f'\t\t\t\t(xy {BOARD_W - m:.2f} {m:.2f})')
    lines.append(f'\t\t\t\t(xy {BOARD_W - m:.2f} {BOARD_H - m:.2f})')
    lines.append(f'\t\t\t\t(xy {m:.2f} {BOARD_H - m:.2f})')
    lines.append(f'\t\t\t)')
    lines.append(f'\t\t)')
    lines.append(f'\t)')

    # Back copper GND zone
    uid_b_gnd = new_uuid()
    lines.append(f'\t; ═══ GND Copper Zone (B.Cu — fill) ═══')
    lines.append(f'\t(zone')
    lines.append(f'\t\t(net 0)')
    lines.append(f'\t\t(net_name "")')
    lines.append(f'\t\t(layer "B.Cu")')
    lines.append(f'\t\t(uuid "{uid_b_gnd}")')
    lines.append(f'\t\t(name "GND_B")')
    lines.append(f'\t\t(hatch edge 0.5)')
    lines.append(f'\t\t(priority 0)')
    lines.append(f'\t\t(connect_pads (clearance 0.3))')
    lines.append(f'\t\t(min_thickness 0.25)')
    lines.append(f'\t\t(filled_areas_thickness no)')
    lines.append(f'\t\t(fill yes (thermal_gap 0.5) (thermal_bridge_width 0.5))')
    lines.append(f'\t\t(polygon')
    lines.append(f'\t\t\t(pts')
    lines.append(f'\t\t\t\t(xy {m:.2f} {m:.2f})')
    lines.append(f'\t\t\t\t(xy {BOARD_W - m:.2f} {m:.2f})')
    lines.append(f'\t\t\t\t(xy {BOARD_W - m:.2f} {BOARD_H - m:.2f})')
    lines.append(f'\t\t\t\t(xy {m:.2f} {BOARD_H - m:.2f})')
    lines.append(f'\t\t\t)')
    lines.append(f'\t\t)')
    lines.append(f'\t)')

    return "\n".join(lines) + "\n"


def generate_thermal_vias(placements, components):
    """Generate thermal via arrays under MOSFETs and MCU."""
    lines = []
    lines.append(f'\t; ═══ Thermal Vias ═══')

    # Find MOSFETs (Q refs) — 6 vias each under tab pad
    for comp in components:
        ref = comp["ref"]
        if not ref.startswith("Q"):
            continue
        uid_key = comp["uuid"]
        if uid_key not in placements:
            continue
        x, y, angle = placements[uid_key]
        # TO-220 tab is roughly at the mounting hole position
        # Place 6 vias in a 2×3 grid under the tab
        for row in range(2):
            for col in range(3):
                vx = x - 1.5 + col * 1.5
                vy = y - 1 + row * 1.5
                uid = new_uuid()
                lines.append(f'\t(via (at {vx:.2f} {vy:.2f}) (size {THERMAL_VIA_SIZE}) (drill {THERMAL_VIA_DRILL})')
                lines.append(f'\t\t(layers "F.Cu" "B.Cu") (net 0) (uuid "{uid}"))')

    # MCU thermal pad — 4×4 grid of thermal vias
    mcu_comp = next((c for c in components if c["ref"] == "U_MCU"), None)
    if mcu_comp and mcu_comp["uuid"] in placements:
        mx, my, _ = placements[mcu_comp["uuid"]]
        for row in range(4):
            for col in range(4):
                vx = mx - 2.25 + col * 1.5
                vy = my - 2.25 + row * 1.5
                uid = new_uuid()
                lines.append(f'\t(via (at {vx:.2f} {vy:.2f}) (size {THERMAL_VIA_SIZE}) (drill {THERMAL_VIA_DRILL})')
                lines.append(f'\t\t(layers "F.Cu" "B.Cu") (net 0) (uuid "{uid}"))')

    return "\n".join(lines) + "\n"


def generate_zone_labels():
    """Generate text labels on User.Comments layer showing zone boundaries."""
    lines = []
    zone_labels = [
        (BOARD_W / 2, BOARD_H / 2 - 85, "PDCM - Power Distribution & Control Module"),
        (45, 35, "POWER INPUT"),
        (135, 35, "MCU ZONE"),
        (230, 35, "SWITCH INPUTS"),
        (140, 88, "GATE DRIVERS (24x TC4427A)"),
        (140, 140, "OUTPUT STAGE (46x IRFZ44N + INA180)"),
        (50, 185, "H-BRIDGE (DRV8876)"),
    ]
    for x, y, text in zone_labels:
        uid = new_uuid()
        lines.append(f'\t(gr_text "{text}" (at {x:.1f} {y:.1f})')
        lines.append(f'\t\t(layer "Cmts.User")')
        lines.append(f'\t\t(uuid "{uid}")')
        lines.append(f'\t\t(effects (font (size 2 2) (thickness 0.3)))')
        lines.append(f'\t)')

    # Zone boundary lines on User.Comments
    zone_lines = [
        # Horizontal dividers
        (10, 68, BOARD_W - 10, 68),     # Below power/mcu/switch
        (10, 112, BOARD_W - 10, 112),   # Below gate drivers
        (10, 172, BOARD_W - 10, 172),   # Below output stage
        # Vertical dividers (upper zone)
        (82, 10, 82, 68),               # Power | MCU
        (188, 10, 188, 68),             # MCU | Switch inputs
    ]
    for x1, y1, x2, y2 in zone_lines:
        uid = new_uuid()
        lines.append(f'\t(gr_line (start {x1:.1f} {y1:.1f}) (end {x2:.1f} {y2:.1f})')
        lines.append(f'\t\t(stroke (width 0.2) (type dash)) (layer "Cmts.User") (uuid "{uid}"))')

    return "\n".join(lines) + "\n"


def generate_net_section():
    """Generate minimal net section. Nets will be populated by 'Update PCB from Schematic'."""
    return '\t(net 0 "")\n'


# ============================================================
# Main
# ============================================================
def main():
    print("PDCM PCB Layout Generator")
    print(f"Output directory: {OUTPUT_DIR}")
    print(f"Board size: {BOARD_W}mm × {BOARD_H}mm, 4-layer")
    print()

    # Step 1: Parse schematics for component list
    print("Parsing schematics...")
    sheet_map = parse_sheet_map(OUTPUT_DIR)
    components = parse_schematic_components(OUTPUT_DIR)
    print(f"  Found {len(components)} components")

    if len(components) == 0:
        print("ERROR: No components found! Run generate_schematic.py first.")
        return 1

    # Count by type
    type_counts = {}
    for c in components:
        prefix = re.match(r'[A-Z_]+', c["ref"])
        if prefix:
            p = prefix.group()
            type_counts[p] = type_counts.get(p, 0) + 1
    for p, count in sorted(type_counts.items()):
        print(f"    {p}: {count}")

    # Step 2: Compute placement positions
    print("Computing placements...")
    placements = compute_placements(components)
    print(f"  Placed {len(placements)} components")

    # Step 3: Load footprints and generate PCB
    print("Loading footprints and generating PCB...")
    fp_loaded = 0
    fp_stub = 0

    pcb_parts = []
    pcb_parts.append(generate_pcb_header())
    pcb_parts.append(generate_setup())
    pcb_parts.append(generate_net_section())

    # Board outline
    pcb_parts.append(generate_board_outline())

    # Mounting holes
    pcb_parts.append(generate_mounting_holes())

    # Zone labels
    pcb_parts.append(generate_zone_labels())

    # Component footprints
    pcb_parts.append(f'\t; ═══ Component Footprints ({len(components)}) ═══\n')

    for comp in components:
        ref = comp["ref"]
        fp_name = comp["footprint"]
        value = comp["value"]
        uid_key = comp["uuid"]
        sheet = comp["sheet"]

        if uid_key not in placements:
            print(f"  WARNING: No placement for {ref} ({uid_key})")
            continue

        x, y, angle = placements[uid_key]

        # Build schematic path for footprint-to-symbol linkage
        sch_path = ""
        sheetname = ""
        sheetfile = ""
        if sheet in sheet_map:
            sm = sheet_map[sheet]
            sch_path = f"/{sm['uuid']}/{uid_key}"
            sheetname = sm["sheetname"]
            sheetfile = sm["sheetfile"]

        # Try to load the real footprint
        fp_content = load_footprint(fp_name)
        if fp_content:
            pcb_fp = transform_footprint_for_pcb(
                fp_content, fp_name, ref, value, x, y, angle,
                sch_path, sheetname, sheetfile)
            pcb_parts.append(pcb_fp)
            fp_loaded += 1
        else:
            pcb_parts.append(make_simple_footprint(
                fp_name, ref, value, x, y, angle,
                sch_path, sheetname, sheetfile))
            fp_stub += 1

    print(f"  Loaded: {fp_loaded}, Stubs: {fp_stub}")

    # Copper zones
    pcb_parts.append(generate_copper_zones())

    # Thermal vias
    pcb_parts.append(generate_thermal_vias(placements, components))

    # Close the file
    pcb_parts.append(")\n")

    # Write output — strip comment lines (KiCad PCB parser doesn't support ; comments)
    pcb_content = "".join(pcb_parts)
    pcb_lines = [line for line in pcb_content.split("\n")
                 if not line.lstrip().startswith(";")]
    pcb_content = "\n".join(pcb_lines)
    pcb_path = os.path.join(OUTPUT_DIR, "PDCM.kicad_pcb")
    with open(pcb_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(pcb_content)
    print(f"\n  Generated: PDCM.kicad_pcb ({len(pcb_content)} bytes)")

    print()
    print("Done! Next steps:")
    print("  1. Open PDCM.kicad_pro in KiCad 9")
    print("  2. Open PCB Editor")
    print("  3. Tools > Update PCB from Schematic (assigns nets)")
    print("  4. Review placement, adjust as needed")
    print("  5. Route traces")
    return 0


if __name__ == "__main__":
    exit(main())
