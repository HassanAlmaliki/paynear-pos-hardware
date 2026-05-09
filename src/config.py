import configparser
import os
import sys

def get_base_dir():
    """Get the absolute path to the base directory of the project."""
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

config_path = os.path.join(get_base_dir(), 'config.ini')

config = configparser.ConfigParser()
config.read(config_path, encoding='utf-8')

def get_config(section, key, fallback=None):
    return config.get(section, key, fallback=fallback)

def get_bool(section, key, fallback=False):
    """Parse a boolean config value (true/false/yes/no/1/0)."""
    return config.getboolean(section, key, fallback=fallback)

# ── API Settings ──
BACKEND_URL = get_config('API', 'BACKEND_URL', fallback='http://127.0.0.1:8000')
API_KEY = get_config('API', 'API_KEY', fallback='')
API_DEVICE_PAYMENT = f"{BACKEND_URL.rstrip('/')}/api/device/process-payment"

# ── Display Settings (ILI9341) ──
DISPLAY_DRIVER = get_config('DISPLAY', 'DRIVER', fallback='ili9341')
DISPLAY_WIDTH = int(get_config('DISPLAY', 'WIDTH', fallback='320'))
DISPLAY_HEIGHT = int(get_config('DISPLAY', 'HEIGHT', fallback='240'))
FRAMEBUFFER_DEVICE = get_config('DISPLAY', 'FRAMEBUFFER', fallback='/dev/fb1')
FULLSCREEN = get_bool('DISPLAY', 'FULLSCREEN', fallback=True)
DISPLAY_ROTATION = int(get_config('DISPLAY', 'ROTATION', fallback='0'))

# ── Touch Calibration Settings ──
TOUCH_ENABLED = get_bool('TOUCH', 'ENABLED', fallback=True)
TOUCH_DEVICE = get_config('TOUCH', 'DEVICE', fallback='/dev/input/event0')
TOUCH_ROTATE = int(get_config('TOUCH', 'ROTATE', fallback='0'))
TOUCH_INVERT_X = get_bool('TOUCH', 'INVERT_X', fallback=False)
TOUCH_INVERT_Y = get_bool('TOUCH', 'INVERT_Y', fallback=False)
TOUCH_SWAP_XY = get_bool('TOUCH', 'SWAP_XY', fallback=False)
TOUCH_MIN_X = int(get_config('TOUCH', 'MIN_X', fallback='0'))
TOUCH_MAX_X = int(get_config('TOUCH', 'MAX_X', fallback='320'))
TOUCH_MIN_Y = int(get_config('TOUCH', 'MIN_Y', fallback='0'))
TOUCH_MAX_Y = int(get_config('TOUCH', 'MAX_Y', fallback='240'))

# ── NFC / PN532 Settings (UART) ──
NFC_TRANSPORT = get_config('NFC', 'TRANSPORT', fallback='tty:AMA0:pn53x')

# ── Simulation Settings (For PC Testing) ──
SIMULATION_UID = get_config('SIMULATION', 'TEST_UID', fallback='D71A8057')
SIMULATION_TOKEN = get_config('SIMULATION', 'TEST_TOKEN', fallback='')

# ── Hardware Settings ──
BUZZER_PIN = int(get_config('HARDWARE', 'BUZZER_PIN', fallback='18'))
