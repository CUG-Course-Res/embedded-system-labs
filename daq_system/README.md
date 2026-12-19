# Final Project : Data Acquisition System

## Project Goal

This project uses an STM32F103ZET6 development board to acquire DHT11 temperature and humidity data , send the data to a Mac , display the history , and accept control commands from the PC application.

## Hardware

- Development board : CH340F103ZET6
- MCU : STM32F103ZET6
- DHT11 power : `+ -> 3V3`
- DHT11 ground : `- -> GND`
- DHT11 data : `OUT -> PC0`
- USART1 transmit : `PA9`
- USART1 receive : `PA10`
- Board serial device : `/dev/cu.wchusbserial1140`

The DHT11 wiring must remain unchanged during programming and normal operation.

## Directory Guide

- [./firmware/](./firmware/) : STM32 firmware and build output
- [./pc_app/](./pc_app/) : Mac Tkinter and pyserial application

## BOOT0 and BOOT1

### Normal Operation

- `BOOT0 -> GND`
- `BOOT1 -> GND`

Insert the `ISP烧录` USB cable and press `RS` once. The STM32 then runs the program from internal Flash.

### Programming

1. Unplug the USB cable before moving any jumper.
2. Keep `BOOT1 -> GND` .
3. Move `BOOT0` from `GND` to `3V3` .
4. Insert the `ISP烧录` USB cable.
5. Press `RS` once.
6. Build and flash the firmware.
7. Confirm `Wrote and verified ... (100.00%) Done.` .
8. Unplug the USB cable.
9. Move `BOOT0` back to `GND` .
10. Insert the USB cable and press `RS` once.

Do not short `3V3` and `GND` . Do not connect the DHT11 to `5V` , `URX` , `UTX` , `PA9` , or `PA10` .

## Firmware Build

```sh
cd /Users/zelong/Desktop/class/Embedded-system/Embedded-system-labs/daq_system/firmware
make clean all
```

The generated files are under `firmware/build/` .

## Firmware Flash

With `BOOT0 -> 3V3` and `BOOT1 -> GND` :

```sh
cd /Users/zelong/Desktop/class/Embedded-system/Embedded-system-labs/daq_system/firmware
stm32flash -b 115200 -w build/daq_dht11_test.hex -v /dev/cu.wchusbserial1140
```

The STM32 application UART uses 115200 baud , 8 data bits , no parity , and 1 stop bit. This is separate from the bootloader programming protocol.

## PC Application

Install the one Python dependency :

```sh
cd /Users/zelong/Desktop/class/Embedded-system/Embedded-system-labs/daq_system/pc_app
python3 -m pip install -r requirements.txt
```

Run the GUI :

```sh
python3 app.py
```

The application provides serial connection and reconnection , current temperature and humidity , a 120-sample history graph , interval control , sensor control , stream control , and visible serial error status. The serial reader runs in a background thread so a disconnected USB device does not freeze the window.

## Communication Protocol

STM32 to PC :

```text
READY,DAQ_DHT11
DATA,temperature,humidity,timestamp
OK,command
ERROR,reason
```

PC to STM32 :

```text
SET_INTERVAL,2000
SENSOR,ON
SENSOR,OFF
STREAM,ON
STREAM,OFF
```

Messages are separated by CRLF. The default sampling interval is 2000 ms. The firmware accepts intervals from 200 ms through 60000 ms.

## Test Record

- DHT11 reads successfully on `PC0` .
- Checksum validation succeeds and the status LED remains on.
- USART1 data is visible on `/dev/cu.wchusbserial1140` at 115200 baud.
- Firmware continuously emits `DATA` lines.
- PC application implementation is complete and ready for live serial verification.

## Known Limitations

- DHT11 reports integer temperature and humidity values.
- The history graph keeps the latest 120 samples in memory.
- The PC application requires Python 3 , Tkinter , and pyserial.
- This repository does not commit build output as a source dependency ; rebuild the firmware when needed.
