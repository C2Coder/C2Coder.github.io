---
title: PicoPU
summary: A very simple open-source graphics card made of many RP2350 microcontrollers. My friend Caszuu writes the firmware and the driver, I design the boards - from the first broker and shader boards to a PCIe card.
specs:
  Compute: RP2350 microcontrollers as shader cores
  Host link: USB
  Output: DVI
  Boards: V1 broker + shaders, V2, PCIe card
  Tools: KiCad, EasyEDA
  My part: hardware, website
  Firmware and driver: Caszuu (C, Go)
---
PicoPU is a GPGPU - a general purpose graphics processing unit - where the compute cores are not custom silicon but cheap RP2350 microcontrollers. It is a project with my friend Caszuu. He writes the firmware and the host driver, I design the hardware. It will never compete with a real GPU, the point is to understand how one works by building every layer of it ourselves.

## How it works

```
host PC --USB--> broker --> shader boards --> DVI out
```

- The **host** runs `pdrv`, a user-space driver written in Go, and sends draw commands over USB.
- The **broker** receives them and hands the work out to the shaders.
- Each **shader** is an RP2350 running `gcs`, a small software renderer: vertex processing, rasterization and fragment shading. The latest versions rasterize on both cores.
- The picture leaves through `dvid`, a DVI driver built on the RP2350's HSTX peripheral, so the chip itself drives the video signal.

## The boards

### V1 - broker and shaders

The first real version is split into a broker board (motherboard) and smaller shader boards that plug into it. The broker uses an RP2350B, the shaders an RP2350A, each with its own flash, and the broker also has PSRAM. I started these in KiCad in 2024, right after the RP2350 came out, and later moved them to EasyEDA.

![V1 broker, top copper](img/v1-broker-top.png)

### V2

V2 puts everything on a single 4-layer board instead of a stack of separate boards. Fewer connectors, shorter traces between the chips, and one board to order instead of several.

![V2 board, top copper](img/v2-top.png)

### PCIe card

The current version, now in KiCad, is a full-height PCIe x16 card, so PicoPU sits in a PC like a real graphics card. The PCIe connector is used for power and as the way in, not for PCIe data to the RP2350s, since they do not speak PCIe:

- A **uPD720202 PCIe to USB 3 controller** turns the slot into USB.
- **Five CH334F USB hubs** fan it out to the chips, so the host still talks to PicoPU over USB exactly like before and the driver does not change.
- **Power** comes from the slot and a 6-pin PCIe connector: 12 V into XL4015 and TPS563208 buck converters for 5 V and 3.3 V.
- **Video** goes out through HDMI connectors on the bracket. They carry the DVI signal from HSTX, which HDMI-A is compatible with.
- An **addressable LED display** of almost two hundred LEDs on the card and status LEDs for every power rail, because a graphics card should glow.

![PCIe card, 3D render from KiCad](img/pcie-top.png)

The card is in progress.

## Website

I also made the project website, [picopu.c2coder.eu](https://picopu.c2coder.eu). It walks through the hardware versions, the architecture and the software, and has a layer viewer where you can flip through the copper layers of every board.

## Status

Work in progress. The firmware runs on a Raspberry Pi Pico 2 as a stand-in for the real boards, the PCIe card is being designed. Code, firmware and board files are in [Caszuu's repository](https://github.com/caszuu/PicoPU).
