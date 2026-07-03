"""
UI module: the customtkinter-based graphical interface for the Pomodoro app.
"""
import customtkinter as ctk
from datetime import timedelta

from .timer import PomodoroCycle, CycleConfig, TimerState, Phase

# Color scheme
COLOR_WORK = "#E74C3C"       # Red for work
COLOR_SHORT_BREAK = "#2ECC71"  # Green for short break
COLOR_LONG_BREAK = "#3498DB"   # Blue for long break
COLOR_BG = "#1A1A2E"
COLOR_TEXT = "#ECF0F1"
COLOR_BUTTON = "#2C3E50"
COLOR_BUTTON_HOVER = "#34495E"


class PomodoroUI(ctk.CTkFrame):
    """Main Pomodoro UI frame."""

    def __init__(self, master, cycle: PomodoroCycle, stats_manager, on_config_change, **kwargs):
        super().__init__(master, **kwargs)
        self.cycle = cycle
        self.stats_manager = stats_manager
        self.on_config_change = on_config_change

        # Settings variables (in minutes, stored as int)
        self.work_var = ctk.IntVar(value=cycle.config.work_duration // 60)
        self.short_break_var = ctk.IntVar(value=cycle.config.short_break_duration // 60)
        self.long_break_var = ctk.IntVar(value=cycle.config.long_break_duration // 60)
        self.sessions_var = ctk.IntVar(value=cycle.config.sessions_before_long_break)

        self._build_ui()
        self._update_display()

    # ── layout ──────────────────────────────────────────────────────

    def _build_ui(self):
        self.grid_columnconfigure(0, weight=1)

        # ---- Title row ----
        self.title_label = ctk.CTkLabel(
            self, text="🍅 番茄钟", font=ctk.CTkFont(size=28, weight="bold"),
            text_color=COLOR_TEXT
        )
        self.title_label.grid(row=0, column=0, pady=(20, 5))

        # ---- Phase badge ----
        self.phase_label = ctk.CTkLabel(
            self, text="工作中", font=ctk.CTkFont(size=14),
            text_color=COLOR_TEXT
        )
        self.phase_label.grid(row=1, column=0, pady=(0, 10))

        # ---- Timer display ----
        self.timer_label = ctk.CTkLabel(
            self, text="25:00", font=ctk.CTkFont(size=72, weight="bold"),
            text_color=COLOR_TEXT
        )
        self.timer_label.grid(row=2, column=0, pady=(10, 10))

        # ---- Progress bar ----
        self.progress_bar = ctk.CTkProgressBar(self, width=320, height=8,
                                               progress_color=COLOR_WORK,
                                               fg_color="#34495E")
        self.progress_bar.set(1.0)
        self.progress_bar.grid(row=3, column=0, pady=(0, 15))

        # ---- Session indicator ----
        self.session_label = ctk.CTkLabel(
            self, text="🍅 1/4", font=ctk.CTkFont(size=14),
            text_color=COLOR_TEXT
        )
        self.session_label.grid(row=4, column=0, pady=(0, 15))

        # ---- Control buttons ----
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.grid(row=5, column=0, pady=(0, 15))

        self.start_btn = ctk.CTkButton(
            btn_frame, text="开始", width=100, height=40,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color=COLOR_WORK, hover_color="#C0392B",
            command=self._on_start_pause
        )
        self.start_btn.pack(side="left", padx=5)

        self.reset_btn = ctk.CTkButton(
            btn_frame, text="重置", width=80, height=40,
            font=ctk.CTkFont(size=14),
            fg_color=COLOR_BUTTON, hover_color=COLOR_BUTTON_HOVER,
            command=self._on_reset
        )
        self.reset_btn.pack(side="left", padx=5)

        self.skip_btn = ctk.CTkButton(
            btn_frame, text="跳过", width=80, height=40,
            font=ctk.CTkFont(size=14),
            fg_color=COLOR_BUTTON, hover_color=COLOR_BUTTON_HOVER,
            command=self._on_skip
        )
        self.skip_btn.pack(side="left", padx=5)

        # ---- Stats panel ----
        stats_frame = ctk.CTkFrame(self, fg_color="#16213E", corner_radius=10)
        stats_frame.grid(row=6, column=0, pady=(10, 5), padx=40, sticky="ew")

        stats_frame.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(
            stats_frame, text="📊 统计", font=ctk.CTkFont(size=14, weight="bold"),
            text_color=COLOR_TEXT
        ).grid(row=0, column=0, columnspan=2, pady=(8, 5))

        self.today_label = ctk.CTkLabel(
            stats_frame, text="今日: 0 🍅", font=ctk.CTkFont(size=14),
            text_color=COLOR_TEXT
        )
        self.today_label.grid(row=1, column=0, padx=15, pady=(0, 8))

        self.week_label = ctk.CTkLabel(
            stats_frame, text="本周: 0 🍅", font=ctk.CTkFont(size=14),
            text_color=COLOR_TEXT
        )
        self.week_label.grid(row=1, column=1, padx=15, pady=(0, 8))

        # ---- Settings panel ----
        settings_frame = ctk.CTkFrame(self, fg_color="#16213E", corner_radius=10)
        settings_frame.grid(row=7, column=0, pady=(5, 20), padx=40, sticky="ew")

        ctk.CTkLabel(
            settings_frame, text="⚙ 设置 (分钟)", font=ctk.CTkFont(size=14, weight="bold"),
            text_color=COLOR_TEXT
        ).grid(row=0, column=0, columnspan=2, pady=(8, 10))

        settings_frame.grid_columnconfigure(0, weight=1)
        settings_frame.grid_columnconfigure(1, weight=1)

        self._make_spin(settings_frame, "工作", self.work_var, 5, 120, row=1, col=0)
        self._make_spin(settings_frame, "短休息", self.short_break_var, 1, 60, row=1, col=1)
        self._make_spin(settings_frame, "长休息", self.long_break_var, 5, 120, row=2, col=0)
        self._make_spin(settings_frame, "长休间隔", self.sessions_var, 1, 10, row=2, col=1)

        save_btn = ctk.CTkButton(
            settings_frame, text="应用设置", width=120, height=32,
            font=ctk.CTkFont(size=13),
            fg_color=COLOR_BUTTON, hover_color=COLOR_BUTTON_HOVER,
            command=self._on_save_settings
        )
        save_btn.grid(row=3, column=0, columnspan=2, pady=(5, 8))

    def _make_spin(self, parent, label, var, min_val, max_val, row, col):
        """Helper: create a label + spinbox row."""
        container = ctk.CTkFrame(parent, fg_color="transparent")
        container.grid(row=row, column=col, padx=10, pady=4, sticky="ew")

        ctk.CTkLabel(
            container, text=label, font=ctk.CTkFont(size=12),
            text_color=COLOR_TEXT
        ).pack(side="left", padx=(0, 6))

        from_val, to_val, step = min_val, max_val, 1
        spin = ctk.CTkOptionMenu(
            container, values=[str(i) for i in range(from_val, to_val + 1, step)],
            variable=var, width=65, height=28,
            font=ctk.CTkFont(size=12),
            fg_color=COLOR_BUTTON, button_color=COLOR_BUTTON_HOVER,
            button_hover_color="#4A6FA5"
        )
        spin.pack(side="right")

    # ── display helpers ─────────────────────────────────────────────

    def _update_display(self):
        """Refresh timer, phase label, progress bar, and session indicator."""
        timer = self.cycle.timer
        mm, ss = divmod(timer.remaining_seconds, 60)
        self.timer_label.configure(text=f"{mm:02d}:{ss:02d}")

        phase = self.cycle.phase
        self.phase_label.configure(text=self.cycle.current_phase_label)
        self.progress_bar.set(timer.progress)

        # Color-code by phase
        colors = {Phase.WORKING: COLOR_WORK, Phase.SHORT_BREAK: COLOR_SHORT_BREAK,
                  Phase.LONG_BREAK: COLOR_LONG_BREAK}
        current_color = colors.get(phase, COLOR_WORK)
        self.progress_bar.configure(progress_color=current_color)
        self.start_btn.configure(fg_color=current_color, hover_color=self._darken(current_color))

        # Session indicator
        sessions = self.cycle.sessions_completed
        total = self.cycle.config.sessions_before_long_break
        remain = (total - (sessions % total)) if phase == Phase.WORKING else (total - ((sessions - 1) % total) - 1)
        # Simpler: show completed / target for current cycle
        cycle_pos = (sessions % total) + 1
        if phase != Phase.WORKING:
            cycle_pos = (sessions % total)  # show the session we just finished
        self.session_label.configure(
            text=f"🍅 {sessions % total}/{total}  (累计 {sessions})"
        )

        # Update stats display
        self.today_label.configure(text=f"今日: {self.stats_manager.get_today_count()} 🍅")
        self.week_label.configure(text=f"本周: {self.stats_manager.get_week_count()} 🍅")

        # Update button text based on timer state
        states = {TimerState.IDLE: "开始", TimerState.RUNNING: "暂停", TimerState.PAUSED: "继续"}
        self.start_btn.configure(text=states[timer.state])

        # Enable/disable reset and skip
        disabled = timer.state == TimerState.IDLE
        self.reset_btn.configure(state="disabled" if disabled else "normal")
        self.skip_btn.configure(state="normal")

    def refresh_stats(self):
        self._update_display()

    # ── callbacks ────────────────────────────────────────────────────

    def _on_start_pause(self):
        timer = self.cycle.timer
        if timer.state == TimerState.IDLE:
            self.cycle.start()
        elif timer.state == TimerState.RUNNING:
            self.cycle.pause()
        elif timer.state == TimerState.PAUSED:
            self.cycle.resume()
        self._update_display()

    def _on_reset(self):
        self.cycle.reset()
        self._update_display()

    def _on_skip(self):
        self.cycle.skip()
        self._update_display()

    def _on_save_settings(self):
        new_config = CycleConfig(
            work_duration=self.work_var.get() * 60,
            short_break_duration=self.short_break_var.get() * 60,
            long_break_duration=self.long_break_var.get() * 60,
            sessions_before_long_break=self.sessions_var.get(),
        )
        self.on_config_change(new_config)
        self.cycle.update_config(new_config)
        self._update_display()

    @staticmethod
    def _darken(hex_color: str, factor: float = 0.8) -> str:
        """Return a darkened version of a hex color."""
        hex_color = hex_color.lstrip("#")
        r, g, b = int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16)
        r, g, b = int(r * factor), int(g * factor), int(b * factor)
        return f"#{r:02x}{g:02x}{b:02x}"
