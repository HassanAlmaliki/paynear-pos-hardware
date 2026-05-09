# Styles for PyQt5 Paynear POS Terminal
# ──────────────────────────────────────
# Pixel-perfect design for ILI9341 320×240 display.
#
# Budget breakdown (vertical — 240px total):
#   Top bar (title + wifi)  :  18px
#   Spacing                 :   2px
#   Amount display          :  28px (font 18px + padding 4px×2 + border 2px)
#   Spacing                 :   2px
#   Status label            :  14px
#   Spacing                 :   2px
#   Numpad (4 rows × 32px + 3 gaps × 2px) : 134px
#   Spacing                 :   2px
#   Bottom buttons          :  28px
#   Margins (top+bottom)    :   6px (3px × 2)
#   ─────────────────────────────────
#   TOTAL                   : 236px  (4px headroom)

COLOR_PRIMARY = "#0B2447"       # Night Blue (Navy)
COLOR_SECONDARY = "#19376D"     # Lighter Navy
COLOR_ACCENT = "#576CBC"        # Blue accent
COLOR_HIGHLIGHT = "#A5D7E8"     # Light Blue Highlight
COLOR_TEXT = "#FFFFFF"          # White
COLOR_SUCCESS = "#2ECC71"       # Green
COLOR_DANGER = "#E74C3C"        # Red
COLOR_WARNING = "#F1C40F"       # Yellow

MAIN_STYLE = f"""
QMainWindow {{
    background-color: {COLOR_PRIMARY};
}}

QWidget {{
    background-color: {COLOR_PRIMARY};
}}

QLabel {{
    color: {COLOR_TEXT};
    font-family: 'Noto Sans Arabic', 'DejaVu Sans', 'Arial', sans-serif;
    font-size: 11px;
    background: transparent;
    padding: 0px;
    margin: 0px;
}}

QPushButton {{
    background-color: {COLOR_SECONDARY};
    color: {COLOR_TEXT};
    border: 1px solid {COLOR_ACCENT};
    border-radius: 4px;
    font-size: 13px;
    font-weight: bold;
    font-family: 'Noto Sans Arabic', 'DejaVu Sans', 'Arial', sans-serif;
    padding: 2px;
    margin: 0px;
}}

QPushButton:pressed {{
    background-color: {COLOR_ACCENT};
}}

QPushButton#payButton {{
    background-color: {COLOR_SUCCESS};
    border: 1px solid #27AE60;
    font-size: 14px;
}}

QPushButton#payButton:pressed {{
    background-color: #27AE60;
}}

QPushButton#cancelButton {{
    background-color: {COLOR_DANGER};
    border: 1px solid #C0392B;
    font-size: 13px;
}}

QPushButton#cancelButton:pressed {{
    background-color: #C0392B;
}}

QLabel#amountDisplay {{
    font-size: 18px;
    font-weight: bold;
    color: {COLOR_HIGHLIGHT};
    background-color: {COLOR_SECONDARY};
    border: 1px solid {COLOR_ACCENT};
    border-radius: 4px;
    padding: 4px 6px;
}}

QLabel#titleLabel {{
    font-size: 13px;
    font-weight: bold;
    color: {COLOR_HIGHLIGHT};
}}

QLabel#statusLabel {{
    font-size: 11px;
    color: {COLOR_TEXT};
}}

QLabel#wifiLabel {{
    font-size: 9px;
    color: {COLOR_SUCCESS};
}}
"""
