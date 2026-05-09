import sys
import os
from src.config import (
    FRAMEBUFFER_DEVICE, FULLSCREEN, DISPLAY_WIDTH, DISPLAY_HEIGHT,
    DISPLAY_ROTATION, TOUCH_ENABLED, TOUCH_DEVICE, TOUCH_ROTATE,
    TOUCH_INVERT_X, TOUCH_INVERT_Y, TOUCH_SWAP_XY,
)

# ── Framebuffer / ILI9341 Display Configuration ─────────────────
# On Raspberry Pi with ILI9341 SPI LCD, PyQt5 renders directly to
# the framebuffer (no X11 required).  The ILI9341 driver (fbtft)
# creates /dev/fb1 which is mapped to the 320×240 SPI display.
#
# On a dev PC where the framebuffer device doesn't exist, we fall
# back to the default windowing system.

_on_rpi = os.path.exists(FRAMEBUFFER_DEVICE)

if _on_rpi:
    # ── Framebuffer output ──
    fb_opts = f'fb={FRAMEBUFFER_DEVICE}'
    # Map the framebuffer size to the physical display dimensions
    fb_opts += f':size={DISPLAY_WIDTH}x{DISPLAY_HEIGHT}'
    # Apply rotation if configured (0, 90, 180, 270)
    if DISPLAY_ROTATION:
        fb_opts += f':rotation={DISPLAY_ROTATION}'

    os.environ['QT_QPA_PLATFORM'] = f'linuxfb:{fb_opts}'

    # Disable blinking text cursor on framebuffer console
    os.environ['QT_QPA_FB_HIDECURSOR'] = '1'

    # ── Touch-screen calibration (evdev) ──
    # ILI9341 touch panels (XPT2046/ADS7846) are accessed via evdev.
    # Qt's evdev touchscreen plugin needs the device path and optional
    # calibration parameters to map raw touch coordinates → screen pixels.
    if TOUCH_ENABLED:
        ts_params = TOUCH_DEVICE

        # Rotation must match the display rotation
        ts_params += f':rotate={TOUCH_ROTATE}'

        # Axis inversion — fixes "mirrored" touch on some panels
        if TOUCH_INVERT_X:
            ts_params += ':invertx'
        if TOUCH_INVERT_Y:
            ts_params += ':inverty'
        # Swap X/Y — fixes "rotated" touch axes
        if TOUCH_SWAP_XY:
            ts_params += ':swapxy'

        os.environ['QT_QPA_EVDEV_TOUCHSCREEN_PARAMETERS'] = ts_params

    # Disable DPI scaling — the framebuffer is already at native 320×240
    os.environ['QT_AUTO_SCREEN_SCALE_FACTOR'] = '0'
    os.environ['QT_SCREEN_SCALE_FACTORS'] = '1'
    os.environ.pop('QT_SCALE_FACTOR', None)

else:
    # Running on a development PC — use default windowing system
    pass

from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt
from src.controllers.app_controller import AppController
from src.ui.main_window import MainWindow

def main():
    # On framebuffer (RPi), disable HiDPI scaling to respect exact pixel sizes
    if _on_rpi:
        QApplication.setAttribute(Qt.AA_DisableHighDpiScaling, True)
    else:
        # Desktop: enable HiDPI for comfortable development
        QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
        QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)

    app = QApplication(sys.argv)

    # Initialize Controller and UI
    controller = AppController()
    main_window = MainWindow(controller)

    # Bind UI to controller
    controller.set_ui(main_window)

    main_window.show()

    # Fullscreen only on RPi — on desktop, show at native 320×240 for preview
    if FULLSCREEN and _on_rpi:
        main_window.showFullScreen()

    # Execute App
    exit_code = app.exec_()

    # Cleanup resources
    controller.cleanup()
    sys.exit(exit_code)

if __name__ == '__main__':
    main()
