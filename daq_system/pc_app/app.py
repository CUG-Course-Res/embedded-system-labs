import glob
import queue
import threading
import tkinter as tk
from tkinter import messagebox, ttk


try:
    import serial
    from serial import SerialException
except ImportError:
    serial = None

    class SerialException(Exception):
        pass


BAUDRATE = 115200
MAX_POINTS = 120
BG = "#f3f5f7"
PANEL = "#ffffff"
TEXT = "#1d2733"
MUTED = "#66717f"
ORANGE = "#d97706"
ORANGE_DARK = "#9a4d00"
BLUE = "#2563eb"
BLUE_DARK = "#1647a8"
GREEN = "#16803c"
RED = "#b42318"
GRID = "#e4e8ed"


class SerialReader:
    def __init__(self, events):
        self.events = events
        self.connection = None
        self.thread = None
        self.stop_event = threading.Event()
        self.lock = threading.Lock()

    def connect(self, port):
        if serial is None:
            raise RuntimeError("pyserial is not installed")

        with self.lock:
            if self.connection is not None:
                self.connection.close()
            self.connection = serial.Serial(
                port=port,
                baudrate=BAUDRATE,
                bytesize=serial.EIGHTBITS,
                parity=serial.PARITY_NONE,
                stopbits=serial.STOPBITS_ONE,
                timeout=0.5,
            )

        self.stop_event.clear()
        self.thread = threading.Thread(target=self._read_loop, daemon=True)
        self.thread.start()

    def disconnect(self):
        self.stop_event.set()
        with self.lock:
            if self.connection is not None:
                self.connection.close()
                self.connection = None

    def send(self, line):
        with self.lock:
            if self.connection is None or not self.connection.is_open:
                raise RuntimeError("serial port is not connected")
            self.connection.write((line + "\r\n").encode("ascii"))

    def _read_loop(self):
        while not self.stop_event.is_set():
            try:
                with self.lock:
                    connection = self.connection
                if connection is None or not connection.is_open:
                    break
                raw_line = connection.readline()
            except (OSError, SerialException) as error:
                self.events.put(("serial_error", str(error)))
                break

            if raw_line:
                line = raw_line.decode("ascii", errors="replace").strip()
                if line:
                    self.events.put(("line", line))

        self.events.put(("disconnected", None))


class DaqApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("STM32 Environmental Monitor")
        self.geometry("1120x760")
        self.minsize(900, 650)
        self.configure(background=BG)
        self.protocol("WM_DELETE_WINDOW", self.close)

        self.events = queue.Queue()
        self.reader = SerialReader(self.events)
        self.connected = False
        self.points = []
        self.sensor_enabled = None
        self.stream_enabled = None

        self.port_var = tk.StringVar()
        self.connection_var = tk.StringVar(value="Disconnected")
        self.port_status_var = tk.StringVar(value="No serial port connected")
        self.temperature_var = tk.StringVar(value="--")
        self.humidity_var = tk.StringVar(value="--")
        self.temperature_stats_var = tk.StringVar(value="Min --  |  Max --")
        self.humidity_stats_var = tk.StringVar(value="Min --  |  Max --")
        self.sample_count_var = tk.StringVar(value="0 samples")
        self.last_update_var = tk.StringVar(value="Waiting for board data")
        self.interval_var = tk.StringVar(value="2000")
        self.sensor_var = tk.StringVar(value="Unknown")
        self.stream_var = tk.StringVar(value="Unknown")
        self.reply_var = tk.StringVar(value="No command sent")

        self.style = ttk.Style(self)
        self.style.theme_use("clam")
        self._configure_styles()
        self._build_ui()
        self.refresh_ports()
        self.after(50, self.process_events)

    def _configure_styles(self):
        self.style.configure(
            ".",
            background=BG,
            foreground=TEXT,
            font=("SF Pro Text", 11),
        )
        self.style.configure("Panel.TFrame", background=PANEL)
        self.style.configure(
            "Panel.TLabelframe",
            background=PANEL,
            foreground=TEXT,
            bordercolor="#d8dee5",
            relief="solid",
            borderwidth=1,
        )
        self.style.configure(
            "Panel.TLabelframe.Label",
            background=PANEL,
            foreground=MUTED,
            font=("SF Pro Text", 10, "bold"),
        )
        self.style.configure(
            "Title.TLabel",
            background=BG,
            foreground=TEXT,
            font=("SF Pro Display", 22, "bold"),
        )
        self.style.configure(
            "Subtitle.TLabel",
            background=BG,
            foreground=MUTED,
            font=("SF Pro Text", 10),
        )
        self.style.configure(
            "CardTitle.TLabel",
            background=PANEL,
            foreground=MUTED,
            font=("SF Pro Text", 10, "bold"),
        )
        self.style.configure(
            "CardValueOrange.TLabel",
            background=PANEL,
            foreground=ORANGE_DARK,
            font=("SF Pro Display", 31, "bold"),
        )
        self.style.configure(
            "CardValueBlue.TLabel",
            background=PANEL,
            foreground=BLUE_DARK,
            font=("SF Pro Display", 31, "bold"),
        )
        self.style.configure(
            "CardUnit.TLabel",
            background=PANEL,
            foreground=MUTED,
            font=("SF Pro Text", 11),
        )
        self.style.configure(
            "CardStats.TLabel",
            background=PANEL,
            foreground=MUTED,
            font=("SF Pro Text", 9),
        )
        self.style.configure(
            "Status.TLabel",
            background=BG,
            foreground=MUTED,
            font=("SF Pro Text", 10),
        )
        self.style.configure(
            "Connect.TButton",
            font=("SF Pro Text", 10, "bold"),
            padding=(14, 6),
        )
        self.style.configure("Quick.TButton", padding=(9, 4))
        self.style.configure("On.TButton", foreground=GREEN, padding=(10, 5))
        self.style.configure("Off.TButton", foreground=RED, padding=(10, 5))

    def _build_ui(self):
        outer = ttk.Frame(self, padding=(20, 16, 20, 12))
        outer.pack(fill="both", expand=True)
        outer.columnconfigure(0, weight=1)
        outer.rowconfigure(3, weight=1)

        header = ttk.Frame(outer)
        header.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        header.columnconfigure(1, weight=1)
        ttk.Label(header, text="STM32 Environmental Monitor", style="Title.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        ttk.Label(
            header,
            text="DHT11 temperature and humidity acquisition",
            style="Subtitle.TLabel",
        ).grid(row=1, column=0, sticky="w", pady=(3, 0))
        self.status_badge = tk.Label(
            header,
            textvariable=self.connection_var,
            background="#fbe9e7",
            foreground=RED,
            font=("SF Pro Text", 10, "bold"),
            padx=10,
            pady=5,
        )
        self.status_badge.grid(row=0, column=2, rowspan=2, sticky="e")

        connection = ttk.Frame(outer, style="Panel.TFrame", padding=10)
        connection.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        connection.columnconfigure(1, weight=1)
        ttk.Label(connection, text="SERIAL PORT", style="CardTitle.TLabel").grid(
            row=0, column=0, padx=(0, 10)
        )
        self.port_box = ttk.Combobox(
            connection, textvariable=self.port_var, state="readonly", width=31
        )
        self.port_box.grid(row=0, column=1, sticky="w")
        ttk.Button(
            connection, text="Refresh", style="Quick.TButton", command=self.refresh_ports
        ).grid(row=0, column=2, padx=8)
        self.connect_button = ttk.Button(
            connection,
            text="Connect",
            style="Connect.TButton",
            command=self.toggle_connection,
        )
        self.connect_button.grid(row=0, column=3)
        ttk.Label(
            connection, textvariable=self.port_status_var, style="Status.TLabel"
        ).grid(row=0, column=4, padx=(14, 0), sticky="e")

        cards = ttk.Frame(outer)
        cards.grid(row=2, column=0, sticky="ew", pady=(0, 10))
        cards.columnconfigure(0, weight=1)
        cards.columnconfigure(1, weight=1)
        self._build_metric_card(
            cards,
            0,
            "TEMPERATURE",
            self.temperature_var,
            "deg C",
            self.temperature_stats_var,
            ORANGE,
            "CardValueOrange.TLabel",
        )
        self._build_metric_card(
            cards,
            1,
            "HUMIDITY",
            self.humidity_var,
            "%",
            self.humidity_stats_var,
            BLUE,
            "CardValueBlue.TLabel",
        )

        chart_frame = ttk.LabelFrame(
            outer, text="  LIVE HISTORY  ", style="Panel.TLabelframe", padding=8
        )
        chart_frame.grid(row=3, column=0, sticky="nsew", pady=(0, 10))
        chart_frame.columnconfigure(0, weight=1)
        chart_frame.rowconfigure(0, weight=1)
        self.canvas = tk.Canvas(
            chart_frame,
            background=PANEL,
            highlightthickness=0,
            bd=0,
        )
        self.canvas.grid(row=0, column=0, sticky="nsew")
        self.canvas.bind("<Configure>", lambda _event: self.draw_graph())

        bottom = ttk.Frame(outer)
        bottom.grid(row=4, column=0, sticky="ew")
        bottom.columnconfigure(0, weight=1)
        bottom.columnconfigure(1, weight=1)
        self._build_controls(bottom)
        self._build_status(bottom)

    def _build_metric_card(
        self, parent, column, title, value, unit, stats, color, value_style
    ):
        card = tk.Frame(
            parent,
            background=PANEL,
            highlightbackground="#d8dee5",
            highlightthickness=1,
            bd=0,
            padx=16,
            pady=12,
        )
        card.grid(row=0, column=column, sticky="ew", padx=(0 if column == 0 else 6, 0))
        parent.grid_columnconfigure(column, weight=1)
        tk.Frame(card, background=color, width=5).grid(
            row=0, column=0, rowspan=3, sticky="ns", padx=(0, 12)
        )
        ttk.Label(card, text=title, style="CardTitle.TLabel").grid(
            row=0, column=1, sticky="w"
        )
        ttk.Label(card, textvariable=value, style=value_style).grid(
            row=1, column=1, sticky="w"
        )
        ttk.Label(card, text=unit, style="CardUnit.TLabel").grid(
            row=1, column=2, sticky="sw", padx=(7, 0), pady=(0, 5)
        )
        ttk.Label(card, textvariable=stats, style="CardStats.TLabel").grid(
            row=2, column=1, columnspan=2, sticky="w"
        )

    def _build_controls(self, parent):
        controls = ttk.LabelFrame(
            parent, text="  BOARD CONTROL  ", style="Panel.TLabelframe", padding=10
        )
        controls.grid(row=0, column=0, sticky="ew", padx=(0, 6))
        controls.columnconfigure(1, weight=1)

        ttk.Label(controls, text="Interval (ms):").grid(row=0, column=0, padx=(0, 6))
        ttk.Entry(controls, textvariable=self.interval_var, width=9).grid(
            row=0, column=1, sticky="w"
        )
        ttk.Button(
            controls, text="Apply", style="Quick.TButton", command=self.set_interval
        ).grid(row=0, column=2, padx=(6, 12))
        for column, label, value in (
            (3, "2s", "2000"),
            (4, "5s", "5000"),
            (5, "10s", "10000"),
        ):
            ttk.Button(
                controls,
                text=label,
                style="Quick.TButton",
                command=lambda selected=value: self.set_quick_interval(selected),
            ).grid(row=0, column=column, padx=2)

        ttk.Label(controls, text="Sensor").grid(row=1, column=0, pady=(10, 0), sticky="w")
        self.sensor_state_label = ttk.Label(controls, textvariable=self.sensor_var)
        self.sensor_state_label.grid(row=1, column=1, pady=(10, 0), sticky="w")
        ttk.Button(
            controls,
            text="ON",
            style="On.TButton",
            command=lambda: self.send_command("SENSOR,ON"),
        ).grid(row=1, column=2, pady=(10, 0), padx=(6, 2))
        ttk.Button(
            controls,
            text="OFF",
            style="Off.TButton",
            command=lambda: self.send_command("SENSOR,OFF"),
        ).grid(row=1, column=3, pady=(10, 0), padx=2)

        ttk.Label(controls, text="Stream").grid(row=2, column=0, pady=(8, 0), sticky="w")
        self.stream_state_label = ttk.Label(controls, textvariable=self.stream_var)
        self.stream_state_label.grid(row=2, column=1, pady=(8, 0), sticky="w")
        ttk.Button(
            controls,
            text="ON",
            style="On.TButton",
            command=lambda: self.send_command("STREAM,ON"),
        ).grid(row=2, column=2, pady=(8, 0), padx=(6, 2))
        ttk.Button(
            controls,
            text="OFF",
            style="Off.TButton",
            command=lambda: self.send_command("STREAM,OFF"),
        ).grid(row=2, column=3, pady=(8, 0), padx=2)

    def _build_status(self, parent):
        status = ttk.LabelFrame(
            parent, text="  ACTIVITY  ", style="Panel.TLabelframe", padding=10
        )
        status.grid(row=0, column=1, sticky="nsew", padx=(6, 0))
        status.columnconfigure(0, weight=1)
        ttk.Label(
            status, textvariable=self.last_update_var, style="Status.TLabel"
        ).grid(row=0, column=0, sticky="w")
        ttk.Label(
            status, textvariable=self.reply_var, style="Status.TLabel"
        ).grid(row=1, column=0, sticky="w", pady=(8, 0))
        ttk.Label(
            status, textvariable=self.sample_count_var, style="Status.TLabel"
        ).grid(row=2, column=0, sticky="w", pady=(8, 0))

    def refresh_ports(self):
        ports = sorted(glob.glob("/dev/cu.*"))
        if not ports:
            ports = sorted(glob.glob("/dev/tty.*"))
        self.port_box["values"] = ports
        if ports and self.port_var.get() not in ports:
            preferred = next(
                (port for port in ports if "wchusbserial" in port), ports[0]
            )
            self.port_var.set(preferred)
        if not ports:
            self.port_status_var.set("No serial devices found")

    def toggle_connection(self):
        if self.connected:
            self.reader.disconnect()
            self.set_disconnected("Disconnected")
            return

        port = self.port_var.get()
        if not port:
            messagebox.showwarning("Serial port", "Select a serial port first.")
            return

        try:
            self.reader.connect(port)
        except (RuntimeError, OSError, SerialException) as error:
            messagebox.showerror("Connection failed", str(error))
            return

        self.connected = True
        self.connection_var.set("Connected")
        self.connect_button.configure(text="Disconnect")
        self.port_status_var.set(port)
        self._set_status_badge(True)
        self.last_update_var.set("Connected. Waiting for board data")

    def set_disconnected(self, reason):
        self.connected = False
        self.connection_var.set("Disconnected")
        self.connect_button.configure(text="Connect")
        self.port_status_var.set("No serial port connected")
        self._set_status_badge(False)
        self.last_update_var.set(reason)

    def _set_status_badge(self, connected):
        if connected:
            self.status_badge.configure(background="#e7f6ec", foreground=GREEN)
        else:
            self.status_badge.configure(background="#fbe9e7", foreground=RED)

    def send_command(self, command):
        if not self.connected:
            messagebox.showwarning("Serial port", "Connect to the board first.")
            return
        try:
            self.reader.send(command)
            self.reply_var.set("Sent: " + command)
        except (RuntimeError, OSError, SerialException) as error:
            self.set_disconnected("Send failed: " + str(error))

    def set_quick_interval(self, value):
        self.interval_var.set(value)
        self.set_interval()

    def set_interval(self):
        try:
            interval = int(self.interval_var.get())
        except ValueError:
            messagebox.showerror("Interval", "Interval must be an integer in milliseconds.")
            return

        if interval < 200 or interval > 60000:
            messagebox.showerror("Interval", "Use a value from 200 to 60000 ms.")
            return
        self.send_command("SET_INTERVAL," + str(interval))

    def process_events(self):
        while True:
            try:
                event, value = self.events.get_nowait()
            except queue.Empty:
                break

            if event == "line":
                self.handle_line(value)
            elif event == "serial_error":
                self.set_disconnected("Serial error: " + value)
            elif event == "disconnected" and self.connected:
                self.set_disconnected("Serial port disconnected")

        self.after(50, self.process_events)

    def handle_line(self, line):
        if line.startswith("DATA,"):
            fields = line.split(",")
            if len(fields) != 4:
                self.last_update_var.set("Malformed DATA: " + line)
                return
            try:
                temperature = float(fields[1])
                humidity = float(fields[2])
                timestamp = int(fields[3])
            except ValueError:
                self.last_update_var.set("Malformed DATA: " + line)
                return

            self.temperature_var.set(self._format_value(temperature))
            self.humidity_var.set(self._format_value(humidity))
            self.points.append((timestamp, temperature, humidity))
            del self.points[:-MAX_POINTS]
            self._update_stats()
            self.last_update_var.set("Last sample: board tick " + str(timestamp) + " ms")
            self.sample_count_var.set(
                "{} samples | Window {} s".format(
                    len(self.points),
                    self._window_seconds(),
                )
            )
            self.draw_graph()
            return

        if line.startswith(("OK,", "ERROR,", "READY,")):
            self.reply_var.set("Board: " + line)
            self.last_update_var.set("Last response received")
        else:
            self.reply_var.set("Received: " + line)

        if line == "OK,SENSOR,ON":
            self.sensor_enabled = True
            self._set_state(self.sensor_var, self.sensor_state_label, "ON", GREEN)
        elif line == "OK,SENSOR,OFF":
            self.sensor_enabled = False
            self._set_state(self.sensor_var, self.sensor_state_label, "OFF", RED)
        elif line == "OK,STREAM,ON":
            self.stream_enabled = True
            self._set_state(self.stream_var, self.stream_state_label, "ON", GREEN)
        elif line == "OK,STREAM,OFF":
            self.stream_enabled = False
            self._set_state(self.stream_var, self.stream_state_label, "OFF", RED)

    @staticmethod
    def _set_state(variable, label, value, color):
        variable.set(value)
        label.configure(foreground=color)

    def _update_stats(self):
        temperatures = [point[1] for point in self.points]
        humidities = [point[2] for point in self.points]
        self.temperature_stats_var.set(
            "Min {:.1f}  |  Max {:.1f}".format(min(temperatures), max(temperatures))
        )
        self.humidity_stats_var.set(
            "Min {:.1f}  |  Max {:.1f}".format(min(humidities), max(humidities))
        )

    def _window_seconds(self):
        if len(self.points) < 2:
            return 0
        return max(0, int((self.points[-1][0] - self.points[0][0]) / 1000))

    @staticmethod
    def _format_value(value):
        if value.is_integer():
            return str(int(value))
        return "{:.1f}".format(value)

    def _axis_range(self, values, minimum_span, padding_ratio):
        low = min(values)
        high = max(values)
        center = (low + high) / 2.0
        span = max(high - low, minimum_span)
        padding = max(span * padding_ratio, 0.1)
        return center - span / 2.0 - padding, center + span / 2.0 + padding

    def draw_graph(self):
        self.canvas.delete("all")
        width = max(self.canvas.winfo_width(), 600)
        height = max(self.canvas.winfo_height(), 260)
        left = 58
        right = 58
        top = 30
        bottom = 34
        plot_width = max(width - left - right, 1)
        plot_height = max(height - top - bottom, 1)

        if not self.points:
            self.canvas.create_text(
                width / 2,
                height / 2,
                text="Waiting for DATA from STM32...",
                fill=MUTED,
                font=("SF Pro Text", 12),
            )
            return

        temperatures = [point[1] for point in self.points]
        humidities = [point[2] for point in self.points]
        temp_low, temp_high = self._axis_range(temperatures, 2.0, 0.15)
        humidity_low, humidity_high = self._axis_range(humidities, 10.0, 0.08)

        self.canvas.create_rectangle(
            left, top, width - right, height - bottom, outline="#cfd6dd"
        )
        for index in range(5):
            ratio = index / 4
            y = top + plot_height * ratio
            self.canvas.create_line(left, y, width - right, y, fill=GRID)
            temp_value = temp_high - (temp_high - temp_low) * ratio
            humidity_value = humidity_high - (humidity_high - humidity_low) * ratio
            self.canvas.create_text(
                left - 8,
                y,
                text="{:.1f}".format(temp_value),
                anchor="e",
                fill=ORANGE_DARK,
                font=("SF Pro Text", 9),
            )
            self.canvas.create_text(
                width - right + 8,
                y,
                text="{:.1f}".format(humidity_value),
                anchor="w",
                fill=BLUE_DARK,
                font=("SF Pro Text", 9),
            )

        self.canvas.create_text(
            left,
            12,
            text="Temperature (deg C)",
            anchor="w",
            fill=ORANGE_DARK,
            font=("SF Pro Text", 10, "bold"),
        )
        self.canvas.create_text(
            width - right,
            12,
            text="Humidity (%)",
            anchor="e",
            fill=BLUE_DARK,
            font=("SF Pro Text", 10, "bold"),
        )

        first_timestamp = self.points[0][0]
        last_timestamp = self.points[-1][0]
        time_span = max(last_timestamp - first_timestamp, 1)
        temperature_points = []
        humidity_points = []
        for timestamp, temperature, humidity in self.points:
            x = left + (timestamp - first_timestamp) * plot_width / time_span
            temp_ratio = (temperature - temp_low) / max(temp_high - temp_low, 0.1)
            humidity_ratio = (humidity - humidity_low) / max(
                humidity_high - humidity_low, 0.1
            )
            temperature_points.extend((x, top + plot_height * (1.0 - temp_ratio)))
            humidity_points.extend((x, top + plot_height * (1.0 - humidity_ratio)))

        if len(temperature_points) >= 4:
            self.canvas.create_line(
                *temperature_points, fill=ORANGE, width=2, smooth=True
            )
            self.canvas.create_line(*humidity_points, fill=BLUE, width=2, smooth=True)

        self.canvas.create_line(
            left,
            height - 14,
            left + 24,
            height - 14,
            fill=ORANGE,
            width=3,
        )
        self.canvas.create_text(
            left + 31,
            height - 14,
            text="Temperature",
            anchor="w",
            fill=MUTED,
            font=("SF Pro Text", 9),
        )
        self.canvas.create_line(
            left + 130,
            height - 14,
            left + 154,
            height - 14,
            fill=BLUE,
            width=3,
        )
        self.canvas.create_text(
            left + 161,
            height - 14,
            text="Humidity",
            anchor="w",
            fill=MUTED,
            font=("SF Pro Text", 9),
        )

    def close(self):
        self.reader.disconnect()
        self.destroy()


def main():
    app = DaqApp()
    app.mainloop()


if __name__ == "__main__":
    main()
