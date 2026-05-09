"""
Buzzer Driver for Paynear POS Terminal.
Controls an Active Buzzer connected via GPIO.
- Active Buzzer: produces sound when GPIO is HIGH, silent when LOW.
- All buzzer operations run in a background thread to avoid blocking the UI.
"""

import threading
import time

try:
    import RPi.GPIO as GPIO
    HARDWARE_AVAILABLE = True
except ImportError:
    HARDWARE_AVAILABLE = False

from src.config import BUZZER_PIN


class Buzzer:
    """Controls an active buzzer connected to a Raspberry Pi GPIO pin."""

    def __init__(self):
        self._pin = BUZZER_PIN
        self._lock = threading.Lock()

        if HARDWARE_AVAILABLE:
            # Use BCM numbering — guard against redundant setmode calls.
            try:
                GPIO.setmode(GPIO.BCM)
            except ValueError:
                # Mode already set (e.g. by NFC reader), which is fine.
                pass
            GPIO.setup(self._pin, GPIO.OUT, initial=GPIO.LOW)
        else:
            print(f"[SIMULATION] Buzzer initialised on GPIO {self._pin} (no hardware)")

    # ── Public API ───────────────────────────────────────────────

    def beep_success(self):
        """Short single beep (~200 ms) — called on successful payment."""
        self._run_async(self._pattern_success)

    def beep_error(self):
        """Three rapid beeps (~150 ms on / 100 ms off) — called on failure."""
        self._run_async(self._pattern_error)

    def cleanup(self):
        """Ensure the buzzer pin is LOW and release GPIO resources."""
        if HARDWARE_AVAILABLE:
            with self._lock:
                GPIO.output(self._pin, GPIO.LOW)
                # Note: GPIO.cleanup() for this pin only is avoided here
                # because NFC reader also uses GPIO.  Full cleanup is done
                # at application shutdown in app_controller.cleanup().

    # ── Internal helpers ─────────────────────────────────────────

    def _run_async(self, pattern_fn):
        """Run a buzzer pattern in a background daemon thread."""
        t = threading.Thread(target=pattern_fn, daemon=True)
        t.start()

    def _pattern_success(self):
        """Single 200 ms beep."""
        with self._lock:
            self._beep(0.2)

    def _pattern_error(self):
        """Three short beeps with pauses."""
        with self._lock:
            for i in range(3):
                self._beep(0.15)
                if i < 2:
                    time.sleep(0.1)

    def _beep(self, duration: float):
        """Activate the buzzer for *duration* seconds."""
        if HARDWARE_AVAILABLE:
            GPIO.output(self._pin, GPIO.HIGH)
            time.sleep(duration)
            GPIO.output(self._pin, GPIO.LOW)
        else:
            print(f"[SIMULATION] 🔔 Buzzer ON for {duration}s")
            time.sleep(duration)
