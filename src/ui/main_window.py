"""
Main Window for Paynear POS Terminal.
Designed for ILI9341 320×240 display with resistive touchscreen.

Layout (vertical, 240px):
  ┌──────────────────────── 320px ─────────────────────────┐
  │  [WiFi]         Paynear POS                   [18px]   │
  │──────────────────────────────────────────── spacing 2px │
  │                        0.00 YER               [28px]   │
  │──────────────────────────────────────────── spacing 2px │
  │              الرجاء إدخال المبلغ              [14px]   │
  │──────────────────────────────────────────── spacing 2px │
  │  ┌──────┐  ┌──────┐  ┌──────┐                         │
  │  │  1   │  │  2   │  │  3   │   32px                   │
  │  ├──────┤  ├──────┤  ├──────┤   ─ 2px gap              │
  │  │  4   │  │  5   │  │  6   │   32px                   │
  │  ├──────┤  ├──────┤  ├──────┤   ─ 2px gap              │
  │  │  7   │  │  8   │  │  9   │   32px                   │
  │  ├──────┤  ├──────┤  ├──────┤   ─ 2px gap              │
  │  │  C   │  │  0   │  │  ⌫  │   32px       [134px]     │
  │  └──────┘  └──────┘  └──────┘                          │
  │──────────────────────────────────────────── spacing 2px │
  │  [  إلغاء  ]     [     دفع     ]             [28px]   │
  └────────────────────────────────────────────────────────┘
"""

from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QPushButton, QStackedWidget, QSizePolicy)
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QCursor
from src.ui.styles import MAIN_STYLE
from src.ui.numpad import Numpad
from src.config import DISPLAY_WIDTH, DISPLAY_HEIGHT, FULLSCREEN, FRAMEBUFFER_DEVICE


class MainWindow(QMainWindow):
    def __init__(self, controller):
        super().__init__()
        self.controller = controller
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("Paynear POS Terminal")
        self.setStyleSheet(MAIN_STYLE)

        # Set default size — fullscreen is applied later by main.py on RPi
        self.resize(DISPLAY_WIDTH, DISPLAY_HEIGHT)

        # Hide mouse cursor only on RPi touchscreen; show on desktop for testing
        import os
        if os.path.exists(FRAMEBUFFER_DEVICE):
            self.setCursor(QCursor(Qt.BlankCursor))

        # Main Widget and Layout
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QVBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(3, 3, 3, 3)
        self.main_layout.setSpacing(2)

        # ── Top Bar (Wifi + Title) ──
        self.top_bar = QHBoxLayout()
        self.top_bar.setSpacing(0)

        self.wifi_label = QLabel("WiFi: --")
        self.wifi_label.setObjectName("wifiLabel")
        self.wifi_label.setFixedHeight(18)

        self.title_label = QLabel("Paynear POS")
        self.title_label.setObjectName("titleLabel")
        self.title_label.setAlignment(Qt.AlignCenter)
        self.title_label.setFixedHeight(18)

        self.top_bar.addWidget(self.wifi_label)
        self.top_bar.addStretch()
        self.top_bar.addWidget(self.title_label)
        self.top_bar.addStretch()

        self.main_layout.addLayout(self.top_bar)

        # ── Amount Display ──
        self.amount_display = QLabel("0.00 YER")
        self.amount_display.setObjectName("amountDisplay")
        self.amount_display.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.amount_display.setFixedHeight(28)
        self.main_layout.addWidget(self.amount_display)

        # ── Status Label ──
        self.status_label = QLabel("الرجاء إدخال المبلغ")
        self.status_label.setObjectName("statusLabel")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setFixedHeight(14)
        self.main_layout.addWidget(self.status_label)

        # ── Stacked Widget (Numpad / Processing) ──
        self.stacked_widget = QStackedWidget()
        self.main_layout.addWidget(self.stacked_widget)

        # PAGE 1: Numpad
        self.page_numpad = QWidget()
        numpad_layout = QVBoxLayout(self.page_numpad)
        numpad_layout.setContentsMargins(0, 0, 0, 0)
        numpad_layout.setSpacing(0)
        self.numpad = Numpad()
        numpad_layout.addWidget(self.numpad)
        # Push extra vertical space below the numpad (not between buttons)
        numpad_layout.addStretch()
        self.stacked_widget.addWidget(self.page_numpad)

        # PAGE 2: Processing / Waiting
        self.page_processing = QWidget()
        proc_layout = QVBoxLayout(self.page_processing)
        proc_layout.setContentsMargins(4, 0, 4, 0)
        self.processing_msg = QLabel("يرجى تمرير البطاقة...")
        self.processing_msg.setObjectName("statusLabel")
        self.processing_msg.setAlignment(Qt.AlignCenter)
        self.processing_msg.setWordWrap(True)

        proc_layout.addStretch()
        proc_layout.addWidget(self.processing_msg)
        proc_layout.addStretch()
        self.stacked_widget.addWidget(self.page_processing)

        # ── Bottom Buttons ──
        self.bottom_bar = QHBoxLayout()
        self.bottom_bar.setSpacing(4)

        self.cancel_button = QPushButton("إلغاء")
        self.cancel_button.setObjectName("cancelButton")
        self.cancel_button.setFixedHeight(28)

        self.pay_button = QPushButton("دفع")
        self.pay_button.setObjectName("payButton")
        self.pay_button.setFixedHeight(28)

        self.bottom_bar.addWidget(self.cancel_button, 1)
        self.bottom_bar.addWidget(self.pay_button, 2)
        self.main_layout.addLayout(self.bottom_bar)

        # ── Connect Signals ──
        self.numpad.number_clicked.connect(self.controller.on_number_clicked)
        self.numpad.delete_clicked.connect(self.controller.on_delete_clicked)
        self.numpad.clear_clicked.connect(self.controller.on_clear_clicked)
        self.pay_button.clicked.connect(self.controller.on_pay_clicked)
        self.cancel_button.clicked.connect(self.controller.on_cancel_clicked)

        # Initial state
        self.show_numpad()

    def show_numpad(self):
        self.stacked_widget.setCurrentWidget(self.page_numpad)
        self.pay_button.show()
        self.cancel_button.hide()

    def show_processing(self, message):
        self.processing_msg.setText(message)
        self.stacked_widget.setCurrentWidget(self.page_processing)
        self.pay_button.hide()
        self.cancel_button.show()

    def update_amount(self, amount_str):
        self.amount_display.setText(f"{amount_str} YER")

    def update_status(self, message):
        self.status_label.setText(message)

    def set_wifi_status(self, is_connected):
        if is_connected:
            self.wifi_label.setText("WiFi: ✓")
            self.wifi_label.setStyleSheet("color: #2ECC71;")
        else:
            self.wifi_label.setText("WiFi: ✗")
            self.wifi_label.setStyleSheet("color: #E74C3C;")
