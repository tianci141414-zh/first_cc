"""
Sound module: plays notification sounds on Pomodoro phase completion.
"""
import sys
import platform


def play_notification():
    """Play a notification sound. Uses winsound on Windows, bell on others."""
    system = platform.system()

    if system == "Windows":
        _play_windows()
    elif system == "Darwin":
        _play_macos()
    else:
        _play_fallback()


def _play_windows():
    """Play Windows system notification sound."""
    import winsound
    try:
        # Play the system exclamation sound
        winsound.PlaySound("SystemExclamation", winsound.SND_ALIAS)
    except Exception:
        # Fallback: simple beep
        try:
            winsound.MessageBeep()
        except Exception:
            pass


def _play_macos():
    """Play macOS notification sound using afplay."""
    import subprocess
    try:
        subprocess.run(["afplay", "/System/Library/Sounds/Glass.aiff"],
                       capture_output=True)
    except Exception:
        _play_fallback()


def _play_fallback():
    """Fallback: print bell character to terminal."""
    sys.stdout.write("\a")
    sys.stdout.flush()
