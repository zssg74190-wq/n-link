# N-LINK

## Medical Transport Rocket (MTR)

**Autonomous aeroballistic module for emergency delivery of medicines**

[![Status](https://img.shields.io/badge/status-prototype-orange)]()
[![Platform](https://img.shields.io/badge/platform-RISC--V%20%7C%20ARM-blue)]()
[![AI](https://img.shields.io/badge/AI-YOLOv8-red)]()
[![License](https://img.shields.io/badge/license-MIT-green)]()
[![Year](https://img.shields.io/badge/year-2026-lightgrey)]()

> "The golden hour" is not a metaphor. It is the time within which we manage to arrive.

---

## Project Overview

**N-LINK** is a prototype of a high-speed rescue vehicle that combines the reliability of rocket technology with the flexibility of artificial intelligence. It is a single-stage solid-propellant rocket with an active guidance system based on computer vision, designed for pinpoint delivery of medical payloads weighing up to **0.5 kg** over distances of several kilometers.

### Problem

In extreme conditions (emergency situations, hard-to-reach areas, disaster medicine), delivery time is critical. Existing solutions have limitations:

| Solution | Limitation |
|---|---|
| Ground transport | Terrain passability, traffic |
| EMERCOM helicopter | Cost — hundreds of thousands of rubles per flight |
| Quadcopters | Weather dependence (wind, rain, icing), short range |

### Solution

N-LINK is a ballistic object that **will penetrate any airflow** and deliver an ampoule precisely to the target by parachute. Launching on caramel fuel costs **pennies** compared to aviation.

> Designed as a "smart projectile": camera + neural processor + active rudders = precise hit within the target square.

---

## Key Features

- **Intelligent "eye"** — digital camera OV2640 (22 mm lens, FOV 120°) paired with a Sipeed Maix neural processor (RISC-V + KPU)
- **Active control** — rudder surfaces on MG90S servos, counteracting crosswind and trajectory deviations
- **Hybrid power plant** — composite solid propellant **KNSB + 10% Al**, high specific thrust
- **Payload safety** — specialized compartment with soft ejection system and piston-based deployment
- **Two-stage recovery system** — ejection charge + parachute deployed at apogee
- **Modular electronic architecture** — two-level system (High-Level AI / Low-Level Control)

---

## Technical Specifications

| Parameter | Value |
|---|---|
| **Total length** | 1000 mm |
| **Body diameter** | 75 mm |
| **Launch mass** | ~4.0 kg |
| **Payload** | up to 0.5 kg |
| **Propellant type** | Composite solid (KNSB + 10% Al) |
| **Average thrust** | 200 N |
| **Maximum speed** | 289 km/h (80.4 m/s) |
| **Apogee** | 250–280 m |
| **Launch acceleration** | 40.2 m/s² (4.1g) |
| **Stability margin** | 1.24 calibers |
| **Guidance system** | Optical (YOLOv8) |
| **Control type** | Active (variable stabilizer vector) |
| **Recovery system** | Two-stage (ejection charge + parachute) |
---

## Product Architecture

```
+---------------------------------------------------------+
|   NOSE MODULE                                           |
|   - Optical sensor (OV2640, 22 mm, f/2.0)               |
|   - Neural processor (Sipeed Maix, RISC-V + KPU)        |
|   - Flight controller (ARM Cortex-M4, 168 MHz)          |
|   - Li-Po battery 2S (7.4 V, 850-1000 mAh)              |
+---------------------------------------------------------+
|   CARGO COMPARTMENT                                     |
|   - D16T frame (structural barrier)                     |
|   - Damping cradle (foamed polymer)                     |
|   - Thermal barrier (fiberglass + insulation)           |
+---------------------------------------------------------+
|   DEPLOYMENT SYSTEM                                     |
|   - Parachute (rip-stop nylon, Kevlar lines)            |
|   - PVC piston plug (26.09 mm)                          |
|   - Gas expansion chamber (120.5 mm)                    |
|   - Ejection charge (2.5 g, black powder / KNSB)        |
|   - Electric igniter (nichrome + pyrotechnic composition)|
+---------------------------------------------------------+
|   SUSTAINER MOTOR                                       |
|   - Sealing diaphragm (D16T / fiberglass laminate)      |
|   - Propellant grain (KNSB + 10% Al, inhibited)         |
|   - De Laval nozzle (throat 17.5 mm, exit 40.5 mm)      |
|   - Rudder servos (MG90S, metal gearbox)                |
|                                                         |
|   ACTIVE STABILIZATION SYSTEM                           |
|   - Stabilizer fins (STEF-2, trapezoidal)               |
+---------------------------------------------------------+
```

### Onboard Radio-Electronic Complex

**Central data bus** — shielded twisted pair, combined (signal + power), routed through all compartments.

**Power distribution system (PDB)** — three independent circuits:

| Circuit | Voltage | Consumers |
|---|---|---|
| Logic | 5.0 V (BEC) | AI module, camera, controller |
| Power | 6.0–7.2 V | MG90S servos |
| Pyrotechnic | direct | Ejection charge (MOSFET) |

---

## Software

### Two-Level Architecture

```
+----------------------------------------+
|  HIGH-LEVEL (Python)                   |
|  ---------------------------------     |
|  - Computer vision (YOLOv8)            |
|  - Object detection and classification |
|  - Error vector generation             |
|  - HUD / visual interface              |
|  - Protocol: UART @ 50 Hz              |
+-----------------+----------------------+
                  |  [X_offset, Y_offset, Target_Locked]
+-----------------v----------------------+
|  LOW-LEVEL (C++)                       |
|  ---------------------------------     |
|  - PID control                         |
|  - Servo control (PWM)                 |
|  - Recovery system logic               |
|  - IMU reading (gyro + accelerometer)  |
|  - RTOS                                |
+----------------------------------------+
```

### Guidance Algorithm (YOLOv8)

1. **Detection** — `model(frame)` with `conf=0.4`, `imgsz=320`
2. **Coordinate extraction** — `box.xyxy` → object boundaries
3. **Vector calculation** — target center `(tx, ty)` → deviation from center `(err_x, err_y)`
4. **Lock-on** — operator confirmation via `SPACE`
   - `READY` — scanning, green bounding box
   - `LOCKED` — locked, red bounding box + audible indication
   - ---

## Ballistics and Flight Dynamics

| Parameter | Value |
|---|---|
| Launch mass | 4.0 kg |
| Average thrust | 200 N |
| Launch acceleration | 4.1g |
| Rail exit velocity (2 m rail) | ~12.7 m/s |
| Maximum speed | 80.4 m/s (289 km/h) |
| Apogee (with drag) | 250–280 m |
| AI guidance window | 6–8 s |
| Center of pressure (CP) | lower third of body (fin area) |
| Center of gravity (CG) | forward (battery + computer in nose) |
| Static stability margin | 1.24 calibers (150 mm separation) |

---

## Project Status

- [x] Conceptual design and layout
- [x] Ballistic analysis and mass budget
- [x] Two-level software architecture
- [x] Computer vision algorithm (YOLOv8)
- [x] Recovery system design
- [ ] Full-scale prototype assembly
- [ ] Flight testing
- [ ] Field validation in emergency medicine scenarios

---

## License

This project is released under the MIT License. See `LICENSE` for details.

---

## Acknowledgments

- Design documentation and 3D models are available in the final product package.
- The project is intended for use in emergency services and disaster medicine.
