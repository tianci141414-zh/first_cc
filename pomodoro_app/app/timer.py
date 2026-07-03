"""
Timer module: manages the countdown and Pomodoro cycle state machine.
"""
from enum import Enum
from dataclasses import dataclass


class Phase(Enum):
    WORKING = "working"
    SHORT_BREAK = "short_break"
    LONG_BREAK = "long_break"


class TimerState(Enum):
    IDLE = "idle"
    RUNNING = "running"
    PAUSED = "paused"


@dataclass
class CycleConfig:
    work_duration: int = 25 * 60       # seconds
    short_break_duration: int = 5 * 60  # seconds
    long_break_duration: int = 15 * 60  # seconds
    sessions_before_long_break: int = 4


class Timer:
    """Simple countdown timer."""

    def __init__(self, duration_seconds: int):
        self.total_seconds = duration_seconds
        self.remaining_seconds = duration_seconds
        self.state = TimerState.IDLE

    def start(self):
        self.state = TimerState.RUNNING

    def pause(self):
        self.state = TimerState.PAUSED

    def resume(self):
        self.state = TimerState.RUNNING

    def reset(self, new_duration: int | None = None):
        if new_duration is not None:
            self.total_seconds = new_duration
        self.remaining_seconds = self.total_seconds
        self.state = TimerState.IDLE

    def tick(self) -> bool:
        """
        Decrement remaining seconds by 1.
        Returns True if the timer has reached zero.
        """
        if self.state != TimerState.RUNNING:
            return False
        if self.remaining_seconds > 0:
            self.remaining_seconds -= 1
        return self.remaining_seconds == 0

    @property
    def is_running(self) -> bool:
        return self.state == TimerState.RUNNING

    @property
    def is_finished(self) -> bool:
        return self.remaining_seconds == 0

    @property
    def progress(self) -> float:
        """Return progress as a fraction (1.0 at start, 0.0 at finish)."""
        if self.total_seconds == 0:
            return 0.0
        return self.remaining_seconds / self.total_seconds


class PomodoroCycle:
    """Manages the Pomodoro work/break cycle state machine."""

    def __init__(self, config: CycleConfig | None = None):
        self.config = config or CycleConfig()
        self.phase: Phase = Phase.WORKING
        self.sessions_completed: int = 0
        self.timer = Timer(self.config.work_duration)

    @property
    def current_phase_label(self) -> str:
        labels = {
            Phase.WORKING: "工作中",
            Phase.SHORT_BREAK: "短休息",
            Phase.LONG_BREAK: "长休息",
        }
        return labels[self.phase]

    def start(self):
        self.timer.start()

    def pause(self):
        self.timer.pause()

    def resume(self):
        self.timer.resume()

    def reset(self):
        self.phase = Phase.WORKING
        self.sessions_completed = 0
        self.timer.reset(self.config.work_duration)

    def tick(self) -> tuple[bool, Phase | None]:
        """
        Tick the timer. Returns (phase_changed, previous_phase).
        When the timer finishes, auto-transitions to the next phase.
        """
        if not self.timer.tick():
            return False, None

        # Timer hit zero — transition to next phase
        previous_phase = self.phase
        self._advance_phase()
        return True, previous_phase

    def skip(self):
        """Skip the current phase and go to the next one."""
        previous_phase = self.phase
        self._advance_phase()
        return previous_phase

    def _advance_phase(self):
        if self.phase == Phase.WORKING:
            self.sessions_completed += 1
            if self.sessions_completed % self.config.sessions_before_long_break == 0:
                self.phase = Phase.LONG_BREAK
                self.timer.reset(self.config.long_break_duration)
            else:
                self.phase = Phase.SHORT_BREAK
                self.timer.reset(self.config.short_break_duration)
        else:
            # After any break, go back to working
            self.phase = Phase.WORKING
            self.timer.reset(self.config.work_duration)

    def update_config(self, config: CycleConfig):
        """Update cycle configuration and reset if idle."""
        self.config = config
        if self.timer.state == TimerState.IDLE:
            if self.phase == Phase.WORKING:
                self.timer.reset(config.work_duration)
            elif self.phase == Phase.SHORT_BREAK:
                self.timer.reset(config.short_break_duration)
            else:
                self.timer.reset(config.long_break_duration)

    def get_stat_type(self) -> str:
        """Return a stat record type for the current/just-completed phase."""
        return self.phase.value
