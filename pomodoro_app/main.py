"""
Pomodoro App — a desktop Pomodoro timer built with customtkinter.
Entry point: run `python main.py` from this directory.
"""
import customtkinter as ctk
from app.timer import PomodoroCycle, CycleConfig, TimerState
from app.stats import StatisticsManager
from app.sound import play_notification
from app.ui import PomodoroUI, COLOR_BG


class PomodoroApp:
    """Root application that wires UI, timer, stats, and sound together."""

    def __init__(self):
        # Set appearance
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.root = ctk.CTk()
        self.root.title("🍅 番茄钟")
        self.root.geometry("440x680")
        self.root.resizable(False, False)
        self.root.configure(fg_color=COLOR_BG)

        # Core components
        self.config = CycleConfig()
        self.cycle = PomodoroCycle(self.config)
        self.stats = StatisticsManager()

        # UI
        self.ui = PomodoroUI(
            self.root,
            cycle=self.cycle,
            stats_manager=self.stats,
            on_config_change=self._on_config_change,
            fg_color=COLOR_BG,
        )
        self.ui.pack(fill="both", expand=True)

        # Start the timer loop
        self._tick()

    def _tick(self):
        """Called every second to update the timer."""
        if self.cycle.timer.is_running:
            phase_changed, prev_phase = self.cycle.tick()

            if phase_changed:
                # Record completion of the previous phase
                self.stats.record_completion(
                    prev_phase.value,
                    self._get_prev_duration(prev_phase),
                )
                # Play notification sound
                play_notification()

                # Flash the window to grab attention
                try:
                    self.root.attributes("-topmost", True)
                    self.root.attributes("-topmost", False)
                except Exception:
                    pass

            self.ui._update_display()

        # Schedule next tick
        self.root.after(1000, self._tick)

    def _get_prev_duration(self, phase) -> int:
        """Get the configured duration for a given phase."""
        mapping = {
            "working": self.config.work_duration,
            "short_break": self.config.short_break_duration,
            "long_break": self.config.long_break_duration,
        }
        return mapping.get(phase, self.config.work_duration)

    def _on_config_change(self, new_config: CycleConfig):
        self.config = new_config

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = PomodoroApp()
    app.run()
