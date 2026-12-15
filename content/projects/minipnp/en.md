---
title: MiniPnP
summary: A small DIY pick and place machine for my own boards up to 100x100 mm. Aluminium frame, linear rails, one head with two cameras, my own control board and OpenPnP.
specs:
  Board size: up to 100 x 100 mm
  Parts: 0402 up to QFN 0.5 mm pitch
  Accuracy: about +-50 um, corrected by bottom vision
  Frame: 30x30 aluminium extrusion, about 420 x 400 mm
  Axes: X, Y (2 motors), Z (belt + spring), A (hollow shaft)
  Control: own 4-layer board, STM32G0B1, 5x TMC2209
  Software: Marlin + OpenPnP
  Budget: about 9,400 CZK without the PCB and frame
---
I solder more and more boards with small parts and placing them by hand with tweezers is the slow and error prone part. A commercial desktop pick and place costs a lot, so I am building my own. The goal is not speed, it is getting 0402 parts and QFNs onto a 100x100 mm board without my hands shaking.

## What it should do

- Boards up to 100x100 mm, working area for everything (board, feeders, cameras, nozzles) 250x250 mm.
- Parts from 0402 up to bigger stuff, QFN with 0.5 mm pitch. 0.4 mm pitch is out of scope.
- About +-50 um from the mechanics, the bottom camera corrects every part before placing.
- Manual feeders: cut tape strips in a printed block and a tray for loose parts. No automatic feeders, a few strips cover a whole board.

The bed is planned up front, so every part of the machine has a fixed place:

```
Y 250 +-------------------------------------------------+
      |  strip block: 18x 8 mm lanes + 2x 12 mm lanes   |
Y 140 +-------------------------------------------------+
Y 120 +------------------+------------------------------+
      |                  |  bottom cam  |  nozzle rack  |
      |   PCB holder     +------------------------------+
      |   100x100 PCB    |         parts tray           |
Y   0 +------------------+------------------------------+
     X 0                X 120                          X 250
```

## Mechanics

Fixed bed, moving gantry, frame from 30x30 aluminium extrusion. I started with linear rods because they are cheap, but switched to linear rails from JLCMC. They were cheaper than I expected and much stiffer for the same money.

| Axis | Travel | How |
|---|---|---|
| X | 290 mm | 12 mm rail, GT2 10 mm belt, NEMA17 |
| Y | 250 mm | 12 mm rail on both sides, one belt and one NEMA17 per side |
| Z | 30 mm | 9 mm rail, belt and a counter spring |
| A | +-180 deg | nozzle directly on a NEMA11 hollow shaft motor |

A few things that were not obvious at first:

- **X is 40 mm longer than the bed** because the top camera sits about 35 mm beside the nozzle and both have to reach the whole bed.
- **Two Y motors, each with its own driver and endstop.** Homing then squares the gantry by itself. The motors are mirrored, so one coil on one motor is swapped.
- **Z on a belt needs a spring.** A belt does not hold the head when the motors turn off, so a spring carries its weight and the nozzle cannot drop into the board.
- **A has no endstop.** Rotation is limited to +-180 deg in software so the vacuum tube on top of the hollow shaft never winds up.

![Frame profile with the linear rail](img/extrusion-rail.svg)

### Head

The head is a ready made kit: NEMA11 hollow shaft motor, brass Juki nozzle holder on the bottom and a rotary joint with a 4 mm push-in fitting on top. The vacuum goes straight through the motor shaft. I drew it from the seller's drawing and photos so I can design the carriage before it arrives. Everything marked with `~` gets checked with calipers.

![Head drawing](img/head.png)

Three Juki nozzles cover everything I use: 502 for 0402 and 0603, 504 for 0805 up to SOT-223 and small QFNs, 506 for SOIC and bigger QFN / LQFP. If a part slips, there are sizes in between.

Vacuum is a small 24 V diaphragm pump and a 3/2 valve. A vacuum sensor on a tee next to the nozzle tells OpenPnP whether a part is really on the nozzle.

## Control board

At first the plan was a 3D printer board (BTT SKR Mini E3 V3). It has only 4 drivers and I need 5 (two for Y), no proper vacuum input and no USB hub for the cameras. So I am drawing my own board in KiCad: 4 layers, under 100x100 mm.

![Block diagram of the control board](img/block-diagram.svg)

- **MCU:** STM32G0B1, the same chip as on the SKR Mini E3 V3, so Marlin and my config script mostly carry over.
- **Drivers:** 5x TMC2209 over UART. One UART can address only 4 drivers, so X, Y left, Y right and Z share UART1 and A is on UART2. Homing is sensorless through the DIAG pins, with headers for switches if it is not reliable.
- **E-stop:** a normally closed contact in series with the shared enable line. Pressing it turns off all drivers without any firmware involved, the vacuum stays on so the part does not fall.
- **5 V:** a buck from 24 V when the PSU is on, USB power when it is off, so I can talk to the MCU on the desk without 24 V.
- **USB:** a CH334R 4-port hub on the board. The MCU and both cameras appear as one USB device to the PC, one cable instead of three.
- **Connectors:** cameras on JST-PH, motors on JST-XH, so they cannot be swapped.

The schematic is done, the layout is next. The full schematic is in the files on the right.

## Software

- **Firmware:** stock Marlin 2.1.2.8. Instead of a forked repo, a Python script (`configure.py`) patches the stock config files, so moving to a new Marlin version is just a new tag.
- **OpenPnP** on my laptop with the GCode driver, strip feeders, tray feeder and bottom vision. I keep the G-code commands and regexes for each OpenPnP setting written down, so the setup can be repeated.
- **Drawings:** frame, belt and head drawings are generated from Python scripts. When a dimension changes I change a number and rerun them.

## Cost

About 9,400 CZK (~390 EUR) for motors, rails, belts, pulleys, head, nozzles, pump, valve, cameras and the PSU, mostly from Czech shops, rails from JLCMC and the head and pump from AliExpress. Not included: the extrusion, the control PCB and screws.

## Status

Parts are picked and priced, the frame and head have drawings and 3D models and the control board schematic is done. Next is the PCB layout, then assembly and the first moves. This page will grow with the build.
