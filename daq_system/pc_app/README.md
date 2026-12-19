# PC Application

This directory contains the lightweight Mac GUI for the STM32 DHT11 data acquisition system.

## Install

```sh
cd /Users/zelong/Desktop/class/Embedded-system/Embedded-system-labs/daq_system/pc_app
python3 -m pip install -r requirements.txt
```

The application uses Tkinter for the GUI and a Tk Canvas for the history graph. Matplotlib is not required.

## Run

```sh
python3 app.py
```

Select `/dev/cu.wchusbserial1140` , click `Connect` , and wait for incoming `DATA` lines.

## Controls

- `Set interval` sends `SET_INTERVAL,<milliseconds>` .
- `Sensor ON` and `Sensor OFF` send `SENSOR,ON` and `SENSOR,OFF` .
- `Stream ON` and `Stream OFF` send `STREAM,ON` and `STREAM,OFF` .

The application keeps the most recent 120 samples in the graph. Temperature and humidity use independent auto-scaled axes , so small temperature changes remain visible without fabricating data. The serial reader runs in a background thread , so a disconnected USB serial device does not freeze the GUI.

The main window includes :

- Connected or disconnected status with the active serial port.
- Temperature and humidity cards with current value , minimum , maximum , and sample count.
- A live history graph with separate temperature and humidity axes.
- `2s` , `5s` , and `10s` interval shortcuts.
- Color-coded Sensor and Stream state feedback.
- The latest STM32 reply and serial error text.
