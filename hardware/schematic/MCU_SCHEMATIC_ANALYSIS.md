# MCU SCHEMATIC ANALYSIS - S32K358 Microcontroller Board

**PROJECT:** PDCM (Power Distribution & Control Module)
**SCHEMATIC FILE:** `C:\Users\mikes\PDCM\hardware\schematic\mcu.kicad_sch`
**SHEET:** MCU Sheet (Generated with PDCM generator v1.0)

---

## 1. MAIN MICROCONTROLLER

**Component:** U_MCU (S32K358)
- **Location:** (149.86, 129.54) mm
- **Library:** PDCM:S32K358
- **Package:** HDQFP172 (172-pin high-density quad flat pack)

### Key Features:
- 172 total pins including power and ground
- 3.3V supply voltage
- Multiple power pins (VDD) requiring decoupling capacitors
- Multiple ground pins (VSS/GND) for current return
- Supports multiple peripheral interfaces (ADC, CAN, UART, SPI, etc.)

### Connected Interfaces:
1. **Crystal Oscillator Input** (XTAL_IN, pin 80) - 16 MHz clock
2. **JTAG/SWD Debug Interface** (pins 82-86)
3. **Reset Signal Input** (nRESET, pin 59) - active low
4. **ADC Inputs** for analog measurements
5. **CAN Bus Interface** (CAN_RX, CAN_TX)
6. **GPIO outputs** (MCU_OUT_0 to MCU_OUT_46, totaling 47 output signals)
7. **Sensor inputs** (Current sense CSENSE_0 to CSENSE_46, 47 channels)

---

## 2. CLOCK DISTRIBUTION

**Component:** Y1 (Crystal Oscillator)
- **Value:** 16 MHz
- **Type:** Device:Crystal (passive 2-pin oscillator)
- **Location:** (250.19, 170.18) mm

### Loading Network:
- **C16:** 20pF ceramic capacitor @ (240.03, 180.34) - GND referenced
- **C17:** 20pF ceramic capacitor @ (260.35, 180.34) - GND referenced

### Operation:
- Crystal connected directly to MCU pins 80 (XTAL_IN) and 81 (XTAL_OUT)
- Load capacitors form LC network for crystal resonance
- 20pF loading capacitors are typical for 16 MHz quartz crystals
- Provides system clock reference for MCU operations

### Signal Nets:
- `XTAL_IN` - Crystal input (U_MCU pin 80)
- `XTAL_OUT` - Crystal output (U_MCU pin 81)

---

## 3. RESET CIRCUIT

**Component:** R3 (Reset Pull-up)
- **Value:** 10k ohms
- **Type:** Device:R (thick-film resistor)
- **Location:** (260.35, 209.55) mm

### Function:
- Pull-up resistor on nRESET signal
- Maintains active-low reset in idle state
- Supports external reset button or watchdog circuit
- Prevents floating reset pin

### Connections:
- One end: +3.3V power rail
- Other end: nRESET signal line (MCU pin 59)

### Signal Net:
`nRESET` (active low reset signal)

---

## 4. DEBUG INTERFACE

**Component:** J14 (JTAG Header)
- **Type:** Connector_Generic:Conn_02x05_Odd_Even (10-pin header)
- **Value:** JTAG
- **Location:** (270.51, 260.35) mm

### Pinout (Standard ARM JTAG):
- Pin 1: +3.3V (VCC)
- Pin 3: JTAG_TDI (Test Data In)
- Pin 5: JTAG_TMS (Test Mode Select)
- Pin 7: JTAG_TCO (Test Clock Output)
- Pin 9: JTAG_TDO (Test Data Out)
- Pins 2, 4, 6, 8, 10: GND (Ground)

### Signal Nets:
- `JTAG_TCK` - Test Clock
- `JTAG_TDI` - Test Data In
- `JTAG_TDO` - Test Data Out
- `JTAG_TMS` - Test Mode Select
- `JTAG_TRST` - Test Reset (active low)

### Additional Support:
- C18 @ (270.51, 219.71) - 100nF decoupling capacitor nearby

---

## 5. POWER DISTRIBUTION

### Main Supply: +3.3V Rail

**Bulk Capacitor:**
- C15: 10µF polarized capacitor @ (265.43, 49.53)
  - Provides bulk energy storage
  - Supports transient current demands
  - 20-30mm from main power input typically recommended

**Decoupling Capacitors (0.1µF ceramic, distributed):**
- C7 @ (250.19, 49.53) - +3.3V/GND pair 1
- C8 @ (250.19, 64.77) - +3.3V/GND pair 2
- C9 @ (250.19, 80.01) - +3.3V/GND pair 3
- C10 @ (250.19, 95.25) - +3.3V/GND pair 4
- C11 @ (250.19, 110.49) - +3.3V/GND pair 5
- C12 @ (250.19, 124.46) - +3.3V/GND pair 6
- C13 @ (250.19, 139.7) - +3.3V/GND pair 7
- C14 @ (250.19, 154.94) - +3.3V/GND pair 8

### Distribution Strategy:
- 8 capacitors in parallel for low impedance
- Distributed along MCU power pins
- Each capacitor placed close to respective VDD pin
- 100nF capacitor per 3-4 power pins (standard practice)

### Power Distribution Network:
- 20 decoupling capacitors total connected to U_MCU
- 25+ ground distribution points throughout schematic
- Multiple power and ground vias for low-impedance return paths

---

## 6. SIGNAL NETWORK SUMMARY

### Digital Outputs (MCU driving external circuits):
- **MCU_OUT_0 to MCU_OUT_46** (47 GPIO output signals)
- Connected to external driver circuits or loads
- 3.3V CMOS logic levels

### Input Signals (External inputs to MCU):

**Switch Inputs (15 total):**
- SW_BRAKE_SW1, SW_BRAKE_SW2
- SW_HIGH_BEAM, SW_HAZARD
- SW_WIPER_HI, SW_WIPER_INT, SW_WIPER_LO
- SW_WASHER, SW_HORN, SW_REVERSE
- SW_TURN_L, SW_TURN_R
- SW_START_BTN, SW_AC_REQ
- SW_FLASH_PASS

**Analog Inputs (ADC):**
- `4WD_ADC` - All-wheel drive control voltage
- `BATT_ADC` - Battery voltage monitoring
- `HB_CS_ADC` - H-bridge current sense ADC input

**Communication Interfaces:**
- `CAN_RX` - CAN bus receiver
- `CAN_TX` - CAN bus transmitter

**Current Monitoring (47-channel current sensing):**
- CSENSE_0 to CSENSE_46 (with gaps at 24, 47)
- Connected to current sense amplifiers
- Feeding back to ADC multiplexer
- Used for motor/load current monitoring

**H-Bridge Motor Control Interface:**
- `HB_IN1` - H-bridge input 1
- `HB_IN2` - H-bridge input 2
- `HB_NFAULT` - H-bridge fault signal (active low)
- `HB_NSLEEP` - H-bridge sleep mode control
- `HB_CS_ADC` - Current sense feedback to MCU

---

## 7. WIRE CONNECTIVITY

- **Total Wires in Schematic:** 213
  - Direct connections between components
  - Power rail distribution
  - Signal routing to connectors

- **Junction Points:** 3
  - Junction @ (246.38, 170.18) - Crystal circuit node
  - Junction @ (254.0, 170.18) - Crystal circuit node
  - Junction @ (260.35, 205.74) - Reset/Pull-up junction

---

## 8. COMPLETE COMPONENT LIST

### Functional Components (Non-Power):

| Reference | Value   | Type                    | Position         |
|-----------|---------|-------------------------|------------------|
| U_MCU     | S32K358 | Microcontroller         | (149.86, 129.54) |
| Y1        | 16MHz   | Crystal Oscillator      | (250.19, 170.18) |
| R3        | 10k     | Pull-up Resistor        | (260.35, 209.55) |
| J14       | JTAG    | Debug Header (2x5)      | (270.51, 260.35) |

### Capacitors:

| Reference | Value | Type                    | Position        |
|-----------|-------|-------------------------|-----------------|
| C7        | 100n  | Decoupling Capacitor    | (250.19, 49.53) |
| C8        | 100n  | Decoupling Capacitor    | (250.19, 64.77) |
| C9        | 100n  | Decoupling Capacitor    | (250.19, 80.01) |
| C10       | 100n  | Decoupling Capacitor    | (250.19, 95.25) |
| C11       | 100n  | Decoupling Capacitor    | (250.19, 110.49)|
| C12       | 100n  | Decoupling Capacitor    | (250.19, 124.46)|
| C13       | 100n  | Decoupling Capacitor    | (250.19, 139.7) |
| C14       | 100n  | Decoupling Capacitor    | (250.19, 154.94)|
| C15       | 10u   | Bulk Capacitor (Polar)  | (265.43, 49.53) |
| C16       | 20p   | Crystal Load Capacitor  | (240.03, 180.34)|
| C17       | 20p   | Crystal Load Capacitor  | (260.35, 180.34)|
| C18       | 100n  | I/O Decoupling Cap      | (270.51, 219.71)|

### Power Distribution Symbols (70 total):
- 40x +3.3V power symbols (distributed)
- 30x GND ground symbols (distributed)
- Strategically placed near MCU power pins

### Summary:
- **Total Component Count:** 16 functional + 70 power symbols = 86 placed symbols
- **Total Passive Components:** 13 capacitors + 1 resistor = 14 passive components

---

## 9. KEY DESIGN CHARACTERISTICS

### Power Integrity:
- Multiple power supply rails isolated by decoupling
- 100nF ceramic capacitor per 3-4 VDD pins (standard for 172-pin MCU)
- 10µF bulk capacitor for transient current support
- Ground distribution at every 2-3 pins average
- Low-impedance power delivery network design

### Signal Integrity:
- Point-to-point wiring for critical signals
- Dedicated JTAG debug interface
- 16 MHz crystal with proper load capacitors
- Reset circuit with pull-up for controlled startup

### Interface Support:
- 47 GPIO output channels (MCU_OUT_0-46)
- 47-channel current sensing network (CSENSE_0-46)
- CAN bus interface for vehicle communication
- ADC inputs for analog monitoring (battery, efficiency)
- JTAG/SWD debug interface for development
- 15 digital switch inputs for user control

### Functional Scope:
- Motor control unit (H-bridge interface support)
- Distributed I/O for 4WD, lights, wipers, horn controls
- Real-time current monitoring across system loads
- CAN-based communication with other vehicle modules
