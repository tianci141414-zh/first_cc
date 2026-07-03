"""
Statistics module: stores and retrieves Pomodoro completion records.
"""
import json
import os
from datetime import date, datetime
from pathlib import Path


class StatisticsManager:
    """Manages Pomodoro statistics persisted to JSON."""

    def __init__(self, data_dir: str | None = None):
        if data_dir is None:
            data_dir = os.path.join(str(Path.home()), ".pomodoro")
        self.data_dir = data_dir
        self.file_path = os.path.join(self.data_dir, "stats.json")
        self._ensure_data_dir()
        self._data = self._load()

    def _ensure_data_dir(self):
        os.makedirs(self.data_dir, exist_ok=True)

    def _load(self) -> dict:
        if os.path.exists(self.file_path):
            try:
                with open(self.file_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                pass
        return {"daily": {}, "records": []}

    def _save(self):
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(self._data, f, ensure_ascii=False, indent=2)

    def record_completion(self, phase_type: str, duration_seconds: int):
        """Record that a session phase was completed."""
        today = date.today().isoformat()
        now = datetime.now().strftime("%H:%M")

        # Only count work sessions in daily tally
        if phase_type == "working":
            self._data["daily"][today] = self._data["daily"].get(today, 0) + 1

        self._data["records"].append({
            "date": today,
            "time": now,
            "duration_seconds": duration_seconds,
            "duration_minutes": duration_seconds // 60,
            "type": phase_type,
        })

        # Keep only the last 500 records to prevent unbounded growth
        if len(self._data["records"]) > 500:
            self._data["records"] = self._data["records"][-500:]

        self._save()

    def get_today_count(self) -> int:
        """Get the number of Pomodoros completed today."""
        today = date.today().isoformat()
        return self._data.get("daily", {}).get(today, 0)

    def get_week_count(self) -> int:
        """Get the number of Pomodoros completed this week (Mon–Sun)."""
        today = date.today()
        monday = today - date.resolution * today.weekday()  # Monday of current week
        total = 0
        for i in range(7):
            day = (monday + date.resolution * i).isoformat()
            total += self._data.get("daily", {}).get(day, 0)
        return total

    def get_all_daily(self) -> dict:
        """Return the full daily stats dict."""
        return dict(self._data.get("daily", {}))
