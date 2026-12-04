import tkinter as tk
from tkinter import ttk, messagebox
from collections import deque
from datetime import datetime
import random

import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


class SmartGreenhouseSimulator:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Smart Greenhouse IoT Monitoring System - Tkinter GUI v2.4 (Simulasi)")
        self.root.geometry("1220x740")
        self.root.minsize(1100, 680)
        self.root.configure(bg="#1E293B")

        # Palet warna Dark Theme
        self.colors = {
            "bg_main": "#1E293B",
            "bg_header": "#0F172A",
            "bg_card": "#273549",
            "bg_panel": "#334155",
            "border": "#475569",
            "text_primary": "#F8FAFC",
            "text_secondary": "#94A3B8",
            "accent_green": "#22C55E",
            "accent_blue": "#38BDF8",
            "accent_amber": "#F59E0B",
            "accent_red": "#EF4444",
            "btn_off": "#475569",
        }

        # State simulasi sensor awal
        self.sim_running = True
        self.sim_scenario = tk.StringVar(value="Normal")
        self.mode_var = tk.StringVar(value="Otomatis")
        self.port_var = tk.StringVar(value="SIM-ESP32-WIFI")

        self.temperature = 28.5       # °C
        self.humidity = 68.2          # %
        self.soil_moisture = 54.1     # %
        self.light_intensity = 420    # Lux
        self.water_level = 82.0       # %

        # Ambang batas (Threshold) kontrol otomatis
        self.temp_threshold = tk.DoubleVar(value=32.0)
        self.soil_threshold = tk.DoubleVar(value=40.0)
        self.light_threshold = 450

        # Status Aktuator
        self.actuators = {
            "pump": False,       # Pompa Irigasi
            "fan": False,        # Kipas Exhaust
            "mist": False,       # Mist Maker (Kabut)
            "grow_light": False, # Lampu Grow Light
            "roof": False,       # Atap Otomatis (False = TERTUTUP, True = TERBUKA)
        }

        # Riwayat data untuk grafik
        self.max_points = 25
        self.time_history = deque(maxlen=self.max_points)
        self.temp_history = deque(maxlen=self.max_points)
        self.soil_history = deque(maxlen=self.max_points)

        self._seed_initial_history()
        self._setup_styles()
        self._build_ui()

        # Evaluasi awal & mulai loop simulasi
        self._evaluate_automation()
        self._refresh_ui()
        self._schedule_simulation()

    def _seed_initial_history(self):
        now = datetime.now()
        for i in range(12, 0, -1):
            label = f"{(now.hour - i) % 24:02d}:{now.minute:02d}"
            self.time_history.append(label)
            self.temp_history.append(round(27.5 + random.uniform(-1.5, 2.5), 1))
            self.soil_history.append(round(50.0 + random.uniform(-6.0, 6.0), 1))

    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "TCombobox",
            fieldbackground=self.colors["bg_panel"],
            background=self.colors["bg_panel"],
            foreground=self.colors["text_primary"],
            bordercolor=self.colors["border"],
            arrowcolor=self.colors["text_primary"],
        )
        style.configure(
            "Horizontal.TProgressbar",
            troughcolor=self.colors["bg_header"],
            background=self.colors["accent_green"],
            bordercolor=self.colors["border"],
            lightcolor=self.colors["accent_green"],
            darkcolor=self.colors["accent_green"],
            thickness=10,
        )
        style.configure(
            "Water.Horizontal.TProgressbar",
            troughcolor=self.colors["bg_header"],
            background=self.colors["accent_blue"],
            bordercolor=self.colors["border"],
            lightcolor=self.colors["accent_blue"],
            darkcolor=self.colors["accent_blue"],
            thickness=12,
        )

    def _build_ui(self):
        # 1. HEADER ATAS
        header = tk.Frame(self.root, bg=self.colors["bg_header"], height=54)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="SMART GREENHOUSE MONITORING SYSTEM",
            bg=self.colors["bg_header"],
            fg=self.colors["text_primary"],
            font=("Segoe UI", 14, "bold"),
        ).pack(side="left", padx=20)

        self.lbl_clock = tk.Label(
            header,
            text="",
            bg=self.colors["bg_header"],
            fg=self.colors["text_secondary"],
            font=("Segoe UI", 11),
        )
        self.lbl_clock.pack(side="right", padx=20)

        # 2. BAR STATUS KONEKSI & KONTROL SIMULASI
        status_bar = tk.Frame(
            self.root,
            bg=self.colors["bg_card"],
            highlightbackground=self.colors["border"],
            highlightthickness=1,
            height=46,
        )
        status_bar.pack(fill="x", padx=14, pady=(10, 8))
        status_bar.pack_propagate(False)

        tk.Label(
            status_bar,
            text="Status:",
            bg=self.colors["bg_card"],
            fg=self.colors["text_primary"],
            font=("Segoe UI", 10, "bold"),
        ).pack(side="left", padx=(14, 4))

        self.lbl_conn_status = tk.Label(
            status_bar,
            text="TERHUBUNG (Mode Simulasi ESP32)",
            bg=self.colors["bg_card"],
            fg=self.colors["accent_green"],
            font=("Segoe UI", 10, "bold"),
        )
        self.lbl_conn_status.pack(side="left")

        # Kontrol Skenario Simulasi di kanan bar status
        self.btn_sim_toggle = tk.Button(
            status_bar,
            text="Jeda Simulasi",
            command=self._toggle_simulation,
            bg=self.colors["btn_off"],
            fg=self.colors["text_primary"],
            activebackground="#64748B",
            activeforeground="white",
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            padx=12,
            pady=3,
            cursor="hand2",
        )
        self.btn_sim_toggle.pack(side="right", padx=(6, 14))

        scenario_cb = ttk.Combobox(
            status_bar,
            textvariable=self.sim_scenario,
            values=["Normal", "Panas Terik", "Tanah Kering", "Malam / Redup"],
            state="readonly",
            width=15,
            font=("Segoe UI", 9),
        )
        scenario_cb.pack(side="right", padx=6)
        scenario_cb.bind("<<ComboboxSelected>>", self._on_scenario_change)

        tk.Label(
            status_bar,
            text="Skenario Uji:",
            bg=self.colors["bg_card"],
            fg=self.colors["text_secondary"],
            font=("Segoe UI", 9),
        ).pack(side="right", padx=(10, 2))

        port_cb = ttk.Combobox(
            status_bar,
            textvariable=self.port_var,
            values=["SIM-ESP32-WIFI", "COM3 (Simulasi)", "COM4 (Simulasi)"],
            state="readonly",
            width=16,
            font=("Segoe UI", 9),
        )
        port_cb.pack(side="right", padx=6)

        tk.Label(
            status_bar,
            text="Port:",
            bg=self.colors["bg_card"],
            fg=self.colors["text_secondary"],
            font=("Segoe UI", 9),
        ).pack(side="right")

        # 3. AREA UTAMA (3 KOLOM)
        main_frame = tk.Frame(self.root, bg=self.colors["bg_main"])
        main_frame.pack(fill="both", expand=True, padx=14, pady=4)
        main_frame.columnconfigure(0, weight=26)
        main_frame.columnconfigure(1, weight=48)
        main_frame.columnconfigure(2, weight=26)
        main_frame.rowconfigure(0, weight=1)

        self._build_left_sensor_panel(main_frame)
        self._build_center_chart_panel(main_frame)
        self._build_right_control_panel(main_frame)

        # 4. FOOTER LOG STATUS
        footer = tk.Frame(self.root, bg=self.colors["bg_header"], height=32)
        footer.pack(fill="x", side="bottom", pady=(6, 0))
        footer.pack_propagate(False)

        self.lbl_footer_log = tk.Label(
            footer,
            text="Sistem berjalan lancar... | Database: Simulasi Lokal | Log: Inisialisasi selesai | User: Admin",
            bg=self.colors["bg_header"],
            fg=self.colors["text_secondary"],
            font=("Segoe UI", 9),
        )
        self.lbl_footer_log.pack(side="left", padx=16)

    def _create_section_frame(self, parent, title: str, col: int):
        wrapper = tk.LabelFrame(
            parent,
            text=f"  {title}  ",
            bg=self.colors["bg_card"],
            fg=self.colors["text_primary"],
            font=("Segoe UI", 10, "bold"),
            bd=1,
            relief="groove",
            highlightbackground=self.colors["border"],
        )
        wrapper.grid(row=0, column=col, sticky="nsew", padx=6, pady=2)
        return wrapper

    def _build_left_sensor_panel(self, parent):
        panel = self._create_section_frame(parent, "Data Sensor Real-Time", 0)

        # Kartu 1: Temperature
        self.lbl_temp_val, self.lbl_temp_status, self.pb_temp = self._create_sensor_card(
            panel, "Temperature (°C)", "28.5 °C", "[ NORMAL ]", with_progress=True
        )

        # Kartu 2: Air Humidity
        self.lbl_hum_val, self.lbl_hum_status, _ = self._create_sensor_card(
            panel, "Air Humidity (%)", "68.2 %", "[ NORMAL ]"
        )

        # Kartu 3: Soil Moisture
        self.lbl_soil_val, self.lbl_soil_status, _ = self._create_sensor_card(
            panel, "Soil Moisture (%)", "54.1 %", "[ CUKUP AIR ]"
        )

        # Kartu 4: Light Intensity
        self.lbl_light_val, self.lbl_light_status, _ = self._create_sensor_card(
            panel, "Light Intensity (Lux)", "420 Lux", "[ REDUP ]"
        )

        # Kartu 5: Water Level
        water_card = tk.Frame(
            panel,
            bg=self.colors["bg_panel"],
            highlightbackground=self.colors["border"],
            highlightthickness=1,
        )
        water_card.pack(fill="x", padx=10, pady=6, ipady=6)

        top_w = tk.Frame(water_card, bg=self.colors["bg_panel"])
        top_w.pack(fill="x", padx=10, pady=(4, 4))

        tk.Label(
            top_w,
            text="Water Level (Tangki)",
            bg=self.colors["bg_panel"],
            fg=self.colors["text_secondary"],
            font=("Segoe UI", 9, "bold"),
        ).pack(side="left")

        self.lbl_water_val = tk.Label(
            top_w,
            text="82 %",
            bg=self.colors["bg_panel"],
            fg=self.colors["text_primary"],
            font=("Segoe UI", 11, "bold"),
        )
        self.lbl_water_val.pack(side="right")

        self.pb_water = ttk.Progressbar(
            water_card,
            style="Water.Horizontal.TProgressbar",
            orient="horizontal",
            mode="determinate",
            maximum=100,
            value=82,
        )
        self.pb_water.pack(fill="x", padx=10, pady=(2, 4))

        # Tombol isi ulang tangki simulasi
        tk.Button(
            panel,
            text="Isi Ulang Tangki Air (Simulasi)",
            command=self._refill_water_tank,
            bg=self.colors["btn_off"],
            fg=self.colors["text_primary"],
            activebackground="#64748B",
            activeforeground="white",
            relief="flat",
            font=("Segoe UI", 9),
            pady=5,
            cursor="hand2",
        ).pack(fill="x", padx=10, pady=(6, 8))

    def _create_sensor_card(self, parent, title: str, val_text: str, status_text: str, with_progress: bool = False):
        card = tk.Frame(
            parent,
            bg=self.colors["bg_panel"],
            highlightbackground=self.colors["border"],
            highlightthickness=1,
        )
        card.pack(fill="x", padx=10, pady=6, ipady=4)

        tk.Label(
            card,
            text=title,
            bg=self.colors["bg_panel"],
            fg=self.colors["text_secondary"],
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w", padx=10, pady=(4, 0))

        row = tk.Frame(card, bg=self.colors["bg_panel"])
        row.pack(fill="x", padx=10, pady=(2, 4))

        val_lbl = tk.Label(
            row,
            text=val_text,
            bg=self.colors["bg_panel"],
            fg=self.colors["text_primary"],
            font=("Segoe UI", 16, "bold"),
        )
        val_lbl.pack(side="left")

        status_lbl = tk.Label(
            row,
            text=status_text,
            bg=self.colors["bg_panel"],
            fg=self.colors["accent_green"],
            font=("Segoe UI", 9, "bold"),
        )
        status_lbl.pack(side="right", pady=4)

        pb = None
        if with_progress:
            pb = ttk.Progressbar(
                card,
                style="Horizontal.TProgressbar",
                orient="horizontal",
                mode="determinate",
                maximum=50,
                value=28.5,
            )
            pb.pack(fill="x", padx=10, pady=(0, 6))

        return val_lbl, status_lbl, pb

    def _build_center_chart_panel(self, parent):
        panel = self._create_section_frame(parent, "Grafik Pemantauan (Matplotlib Frame)", 1)

        self.fig = Figure(figsize=(5.6, 4.6), dpi=100, facecolor=self.colors["bg_card"])
        self.ax = self.fig.add_subplot(111)
        self.ax.set_facecolor(self.colors["bg_panel"])

        self.canvas = FigureCanvasTkAgg(self.fig, master=panel)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)

        self._draw_chart()

    def _draw_chart(self):
        self.ax.clear()
        self.ax.set_facecolor(self.colors["bg_panel"])

        x_idx = list(range(len(self.time_history)))
        labels = list(self.time_history)

        self.ax.plot(
            x_idx,
            list(self.temp_history),
            color="#EF4444",
            linewidth=2.2,
            marker="o",
            markersize=3.5,
            label="Temperature (°C)",
        )
        self.ax.plot(
            x_idx,
            list(self.soil_history),
            color="#38BDF8",
            linewidth=2.2,
            marker="o",
            markersize=3.5,
            label="Soil Moisture (%)",
        )

        self.ax.set_ylim(0, 100)
        self.ax.grid(True, linestyle="--", alpha=0.35, color="#94A3B8")
        self.ax.tick_params(colors=self.colors["text_secondary"], labelsize=8)

        for spine in self.ax.spines.values():
            spine.set_color(self.colors["border"])

        # Tampilkan label sumbu X secukupnya agar tidak bertumpuk
        step = max(1, len(labels) // 6)
        self.ax.set_xticks(x_idx[::step])
        self.ax.set_xticklabels(labels[::step], rotation=20)

        legend = self.ax.legend(
            loc="upper right",
            facecolor=self.colors["bg_header"],
            edgecolor=self.colors["border"],
            fontsize=8.5,
        )
        for text in legend.get_texts():
            text.set_color(self.colors["text_primary"])

        self.fig.tight_layout()
        self.canvas.draw_idle()

    def _build_right_control_panel(self, parent):
        panel = self._create_section_frame(parent, "Kontrol Aktuator & Mode", 2)

        # Pilihan Mode Otomatis / Manual
        mode_frame = tk.Frame(panel, bg=self.colors["bg_card"])
        mode_frame.pack(fill="x", padx=12, pady=(8, 10))

        tk.Label(
            mode_frame,
            text="Mode:",
            bg=self.colors["bg_card"],
            fg=self.colors["text_primary"],
            font=("Segoe UI", 10, "bold"),
        ).pack(side="left")

        for mode_name in ("Otomatis", "Manual"):
            rb = tk.Radiobutton(
                mode_frame,
                text=mode_name,
                variable=self.mode_var,
                value=mode_name,
                command=self._on_mode_change,
                bg=self.colors["bg_card"],
                fg=self.colors["text_primary"],
                selectcolor=self.colors["bg_header"],
                activebackground=self.colors["bg_card"],
                activeforeground=self.colors["text_primary"],
                font=("Segoe UI", 10),
                cursor="hand2",
            )
            rb.pack(side="left", padx=(14, 4))

        # Tombol-tombol Aktuator
        self.actuator_buttons = {}
        actuator_specs = [
            ("pump", "Pompa Irigasi"),
            ("fan", "Kipas Exhaust"),
            ("mist", "Mist Maker (Kabut)"),
            ("grow_light", "Lampu Grow Light"),
            ("roof", "Atap Otomatis"),
        ]

        for key, label in actuator_specs:
            btn = tk.Button(
                panel,
                text=f"{label}: MATI",
                command=lambda k=key: self._toggle_actuator_manual(k),
                bg=self.colors["btn_off"],
                fg=self.colors["text_primary"],
                activebackground="#16A34A",
                activeforeground="white",
                relief="flat",
                font=("Segoe UI", 10, "bold"),
                pady=8,
                cursor="hand2",
            )
            btn.pack(fill="x", padx=12, pady=5)
            self.actuator_buttons[key] = btn

        # Panel Pengaturan Ambang Batas (Threshold)
        thresh_card = tk.Frame(
            panel,
            bg=self.colors["bg_panel"],
            highlightbackground=self.colors["border"],
            highlightthickness=1,
        )
        thresh_card.pack(fill="x", padx=12, pady=(14, 8), ipady=8)

        row_t = tk.Frame(thresh_card, bg=self.colors["bg_panel"])
        row_t.pack(fill="x", padx=10, pady=(6, 4))
        tk.Label(
            row_t,
            text="Batas Suhu (°C):",
            bg=self.colors["bg_panel"],
            fg=self.colors["text_primary"],
            font=("Segoe UI", 9, "bold"),
        ).pack(side="left")
        tk.Spinbox(
            row_t,
            from_=20.0,
            to=45.0,
            increment=0.5,
            textvariable=self.temp_threshold,
            width=8,
            bg=self.colors["bg_header"],
            fg=self.colors["text_primary"],
            buttonbackground=self.colors["btn_off"],
            relief="flat",
            font=("Segoe UI", 9, "bold"),
        ).pack(side="right")

        row_s = tk.Frame(thresh_card, bg=self.colors["bg_panel"])
        row_s.pack(fill="x", padx=10, pady=4)
        tk.Label(
            row_s,
            text="Batas Kelembapan (%):",
            bg=self.colors["bg_panel"],
            fg=self.colors["text_primary"],
            font=("Segoe UI", 9, "bold"),
        ).pack(side="left")
        tk.Spinbox(
            row_s,
            from_=20.0,
            to=85.0,
            increment=1.0,
            textvariable=self.soil_threshold,
            width=8,
            bg=self.colors["bg_header"],
            fg=self.colors["text_primary"],
            buttonbackground=self.colors["btn_off"],
            relief="flat",
            font=("Segoe UI", 9, "bold"),
        ).pack(side="right")

        tk.Button(
            thresh_card,
            text="Simpan Batas Ambang",
            command=self._save_thresholds,
            bg=self.colors["btn_off"],
            fg=self.colors["text_primary"],
            activebackground="#64748B",
            activeforeground="white",
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            pady=5,
            cursor="hand2",
        ).pack(fill="x", padx=10, pady=(8, 4))

    # ================= LOGIKA SIMULASI & KONTROL =================

    def _schedule_simulation(self):
        if self.sim_running:
            self._step_simulation()
        self._update_clock()
        self.root.after(1500, self._schedule_simulation)

    def _step_simulation(self):
        scenario = self.sim_scenario.get()

        # 1. Dinamika lingkungan berdasarkan skenario
        if scenario == "Normal":
            self.temperature += random.uniform(-0.35, 0.40)
            self.humidity += random.uniform(-0.6, 0.6)
            self.soil_moisture -= random.uniform(0.15, 0.45)
            self.light_intensity = int(max(200, min(950, self.light_intensity + random.randint(-25, 25))))
        elif scenario == "Panas Terik":
            self.temperature += random.uniform(0.35, 0.85)
            self.humidity -= random.uniform(0.4, 1.0)
            self.soil_moisture -= random.uniform(0.4, 0.9)
            self.light_intensity = int(min(1000, self.light_intensity + random.randint(15, 45)))
        elif scenario == "Tanah Kering":
            self.temperature += random.uniform(-0.1, 0.3)
            self.soil_moisture -= random.uniform(0.9, 1.8)
            self.humidity -= random.uniform(0.2, 0.5)
        elif scenario == "Malam / Redup":
            self.temperature -= random.uniform(0.2, 0.5)
            self.humidity += random.uniform(0.3, 0.8)
            self.light_intensity = int(max(80, self.light_intensity - random.randint(20, 50)))

        # 2. Efek fisik dari aktuator yang sedang menyala
        if self.actuators["pump"]:
            if self.water_level > 2.0:
                self.soil_moisture += random.uniform(1.4, 2.4)
                self.water_level = max(0.0, self.water_level - 0.6)
            else:
                self.actuators["pump"] = False
                self._log_event("Tangki air habis! Pompa irigasi dimatikan otomatis.")

        if self.actuators["fan"]:
            self.temperature -= random.uniform(0.55, 0.95)

        if self.actuators["mist"]:
            self.humidity += random.uniform(1.2, 2.2)
            self.temperature -= random.uniform(0.25, 0.45)

        if self.actuators["roof"]:
            # Atap terbuka membantu sirkulasi udara panas keluar
            self.temperature -= random.uniform(0.3, 0.6)

        if self.actuators["grow_light"]:
            self.light_intensity = max(self.light_intensity, 620)

        # Jaga rentang nilai tetap realistis
        self.temperature = round(max(16.0, min(45.0, self.temperature)), 1)
        self.humidity = round(max(25.0, min(98.0, self.humidity)), 1)
        self.soil_moisture = round(max(10.0, min(95.0, self.soil_moisture)), 1)
        self.water_level = round(max(0.0, min(100.0, self.water_level)), 1)

        # 3. Evaluasi kontrol otomatis jika Mode == Otomatis
        if self.mode_var.get() == "Otomatis":
            self._evaluate_automation()

        # 4. Catat ke riwayat grafik & perbarui tampilan
        now_str = datetime.now().strftime("%H:%M:%S")
        self.time_history.append(now_str)
        self.temp_history.append(self.temperature)
        self.soil_history.append(self.soil_moisture)

        self._refresh_ui()
        self._draw_chart()

    def _evaluate_automation(self):
        t_limit = self.temp_threshold.get()
        s_limit = self.soil_threshold.get()

        prev_states = self.actuators.copy()

        # Logika Pompa Irigasi (berdasarkan Soil Moisture & ketersediaan air)
        if self.soil_moisture < s_limit and self.water_level > 5.0:
            self.actuators["pump"] = True
        elif self.soil_moisture >= s_limit + 10.0:
            self.actuators["pump"] = False

        # Logika Kipas Exhaust & Atap Otomatis (berdasarkan Suhu)
        if self.temperature > t_limit:
            self.actuators["fan"] = True
            self.actuators["roof"] = True
        elif self.temperature <= t_limit - 2.0:
            self.actuators["fan"] = False
            self.actuators["roof"] = False

        # Logika Mist Maker (berdasarkan Kelembapan Udara atau Suhu tinggi)
        if self.humidity < 55.0 or self.temperature > t_limit + 1.0:
            self.actuators["mist"] = True
        elif self.humidity >= 68.0 and self.temperature <= t_limit:
            self.actuators["mist"] = False

        # Logika Lampu Grow Light (berdasarkan Intensitas Cahaya)
        if self.light_intensity < 350:
            self.actuators["grow_light"] = True
        elif self.light_intensity > 550:
            self.actuators["grow_light"] = False

        # Catat log jika ada perubahan status otomatis
        for key, new_val in self.actuators.items():
            if prev_states[key] != new_val:
                self._log_event(f"[AUTO] {self._get_actuator_label(key)} -> {'AKTIF' if new_val else 'MATI'}")

    def _toggle_actuator_manual(self, key: str):
        if self.mode_var.get() != "Manual":
            messagebox.showinfo(
                "Mode Otomatis Aktif",
                "Ubah Mode ke 'Manual' terlebih dahulu untuk mengontrol aktuator secara langsung.",
            )
            return

        if key == "pump" and not self.actuators["pump"] and self.water_level <= 2.0:
            messagebox.showwarning("Tangki Kosong", "Air di tangki habis. Silakan isi ulang tangki simulasi.")
            return

        self.actuators[key] = not self.actuators[key]
        status_txt = self._format_actuator_status(key, self.actuators[key])
        self._log_event(f"[MANUAL] {self._get_actuator_label(key)}: {status_txt}")
        self._refresh_ui()

    def _on_mode_change(self):
        mode = self.mode_var.get()
        if mode == "Otomatis":
            self._evaluate_automation()
            self._log_event("Beralih ke Mode OTOMATIS (dikendalikan ambang batas sensor).")
        else:
            self._log_event("Beralih ke Mode MANUAL (kontrol langsung oleh operator).")
        self._refresh_ui()

    def _on_scenario_change(self, _event=None):
        scenario = self.sim_scenario.get()
        self._log_event(f"Skenario simulasi diubah ke: {scenario}")

    def _save_thresholds(self):
        try:
            t_val = float(self.temp_threshold.get())
            s_val = float(self.soil_threshold.get())
            if self.mode_var.get() == "Otomatis":
                self._evaluate_automation()
                self._refresh_ui()
            self._log_event(f"Batas ambang disimpan (Suhu: {t_val:.1f}°C, Tanah: {s_val:.1f}%).")
        except tk.TclError:
            messagebox.showerror("Input Tidak Valid", "Masukkan angka yang valid untuk batas ambang.")

    def _refill_water_tank(self):
        self.water_level = 100.0
        self._log_event("Tangki air simulasi diisi ulang hingga 100%.")
        self._refresh_ui()

    def _toggle_simulation(self):
        self.sim_running = not self.sim_running
        if self.sim_running:
            self.btn_sim_toggle.configure(text="Jeda Simulasi", bg=self.colors["btn_off"])
            self.lbl_conn_status.configure(text="TERHUBUNG (Mode Simulasi ESP32)", fg=self.colors["accent_green"])
            self._log_event("Simulasi dilanjutkan.")
        else:
            self.btn_sim_toggle.configure(text="Lanjut Simulasi", bg=self.colors["accent_amber"])
            self.lbl_conn_status.configure(text="DIJEDA (Simulasi Berhenti Sementara)", fg=self.colors["accent_amber"])
            self._log_event("Simulasi dijeda sementara.")

    # ================= PEMBARUAN TAMPILAN UI =================

    def _refresh_ui(self):
        # Update Sensor Temperature
        self.lbl_temp_val.configure(text=f"{self.temperature:.1f} °C")
        if self.pb_temp:
            self.pb_temp["value"] = min(50, self.temperature)
        if self.temperature > self.temp_threshold.get():
            self.lbl_temp_status.configure(text="[ PANAS ]", fg=self.colors["accent_red"])
        elif self.temperature < 20.0:
            self.lbl_temp_status.configure(text="[ DINGIN ]", fg=self.colors["accent_blue"])
        else:
            self.lbl_temp_status.configure(text="[ NORMAL ]", fg=self.colors["accent_green"])

        # Update Sensor Air Humidity
        self.lbl_hum_val.configure(text=f"{self.humidity:.1f} %")
        if self.humidity < 55.0:
            self.lbl_hum_status.configure(text="[ KERING ]", fg=self.colors["accent_amber"])
        elif self.humidity > 85.0:
            self.lbl_hum_status.configure(text="[ LEMBAP ]", fg=self.colors["accent_blue"])
        else:
            self.lbl_hum_status.configure(text="[ NORMAL ]", fg=self.colors["accent_green"])

        # Update Sensor Soil Moisture
        self.lbl_soil_val.configure(text=f"{self.soil_moisture:.1f} %")
        if self.soil_moisture < self.soil_threshold.get():
            self.lbl_soil_status.configure(text="[ KERING ]", fg=self.colors["accent_red"])
        else:
            self.lbl_soil_status.configure(text="[ CUKUP AIR ]", fg=self.colors["accent_amber"])

        # Update Sensor Light Intensity
        self.lbl_light_val.configure(text=f"{self.light_intensity} Lux")
        if self.light_intensity < 350:
            self.lbl_light_status.configure(text="[ REDUP ]", fg=self.colors["accent_red"])
        elif self.light_intensity > 750:
            self.lbl_light_status.configure(text="[ TERANG ]", fg=self.colors["accent_amber"])
        else:
            self.lbl_light_status.configure(text="[ NORMAL ]", fg=self.colors["accent_green"])

        # Update Water Level
        self.lbl_water_val.configure(text=f"{int(self.water_level)} %")
        self.pb_water["value"] = self.water_level

        # Update Tombol Aktuator
        for key, btn in self.actuator_buttons.items():
            is_on = self.actuators[key]
            label = self._get_actuator_label(key)
            status_str = self._format_actuator_status(key, is_on)
            btn.configure(
                text=f"{label}: {status_str}",
                bg=self.colors["accent_green"] if is_on else self.colors["btn_off"],
            )

    def _get_actuator_label(self, key: str) -> str:
        mapping = {
            "pump": "Pompa Irigasi",
            "fan": "Kipas Exhaust",
            "mist": "Mist Maker (Kabut)",
            "grow_light": "Lampu Grow Light",
            "roof": "Atap Otomatis",
        }
        return mapping.get(key, key)

    def _format_actuator_status(self, key: str, is_on: bool) -> str:
        if key == "roof":
            return "TERBUKA" if is_on else "TERTUTUP"
        return "AKTIF" if is_on else "MATI"

    def _update_clock(self):
        hari_id = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
        bulan_id = [
            "Jan", "Feb", "Mar", "Apr", "Mei", "Jun",
            "Jul", "Agu", "Sep", "Okt", "Nov", "Des",
        ]
        now = datetime.now()
        teks_waktu = f"{hari_id[now.weekday()]}, {now.day} {bulan_id[now.month - 1]} {now.year} - {now.strftime('%H:%M:%S')}"
        self.lbl_clock.configure(text=teks_waktu)

    def _log_event(self, message: str):
        waktu = datetime.now().strftime("%H:%M")
        self.lbl_footer_log.configure(
            text=f"Sistem berjalan lancar... | Database: Simulasi Lokal | Log: {message} ({waktu}) | User: Admin"
        )


if __name__ == "__main__":
    root = tk.Tk()
    app = SmartGreenhouseSimulator(root)
    root.mainloop()