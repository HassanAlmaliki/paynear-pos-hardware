"""
Numpad widget for Paynear POS Terminal.
Designed for ILI9341 320×240 touch display.

Each button is 32px tall with 2px gap.
Total height: 4 rows × 32px + 3 gaps × 2px = 134px.
Buttons are wide enough for comfortable finger-touch (~100px each).
"""

from PyQt5.QtWidgets import QWidget, QGridLayout, QPushButton, QSizePolicy
from PyQt5.QtCore import pyqtSignal, QSize


class Numpad(QWidget):
    # Signals emitted when buttons are clicked
    number_clicked = pyqtSignal(str)
    delete_clicked = pyqtSignal()
    clear_clicked = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()

    def init_ui(self):
        grid = QGridLayout()
        grid.setSpacing(2)
        grid.setContentsMargins(0, 0, 0, 0)
        self.setLayout(grid)

        # Keys structure
        keys = [
            ['1', '2', '3'],
            ['4', '5', '6'],
            ['7', '8', '9'],
            ['C', '0', '⌫']
        ]

        # Add to grid — each button: fixed height, expanding width
        for row, key_row in enumerate(keys):
            for col, key in enumerate(key_row):
                btn = QPushButton(key)
                btn.setFixedHeight(32)
                btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

                if key == 'C':
                    btn.clicked.connect(self.clear_clicked.emit)
                    btn.setStyleSheet(
                        "background-color: #E74C3C; border: 1px solid #C0392B;"
                        "font-size: 13px;"
                    )
                elif key == '⌫':
                    btn.clicked.connect(self.delete_clicked.emit)
                    btn.setStyleSheet(
                        "background-color: #F39C12; border: 1px solid #D68910;"
                        "font-size: 13px;"
                    )
                else:
                    btn.clicked.connect(
                        lambda checked, n=key: self.number_clicked.emit(n)
                    )

                grid.addWidget(btn, row, col)

        # Prevent the grid from stretching rows vertically —
        # without this, QGridLayout distributes extra space as gaps
        # between fixed-height rows.
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setFixedHeight(4 * 32 + 3 * 2)  # 134px exactly
