import time
import socket
from PyQt5.QtCore import QObject, QTimer, pyqtSignal, pyqtSlot

from src.network.api_client import ApiClient
from src.hardware.nfc_thread import NFCThread
from src.hardware.buzzer import Buzzer
import urllib.request

# Conditional import for centralized GPIO cleanup
try:
    import RPi.GPIO as GPIO
    GPIO_AVAILABLE = True
except ImportError:
    GPIO_AVAILABLE = False

# States
STATE_IDLE = 0
STATE_ENTERING_AMOUNT = 1
STATE_WAITING_FOR_CARD = 2
STATE_PROCESSING = 3
STATE_SUCCESS = 4
STATE_FAILURE = 5

class AppController(QObject):
    def __init__(self):
        super().__init__()
        self.state = STATE_IDLE
        self.amount_str = ""
        self.amount_float = 0.0

        # UI Reference (Injected after init)
        self.ui = None

        # Setup NFC Thread (PN532 — handles RFID cards + HCE phones)
        self.nfc_thread = NFCThread()
        self.nfc_thread.card_read.connect(self.on_nfc_card_read)
        self.nfc_thread.token_read.connect(self.on_hce_token_read)
        self.nfc_thread.start()

        # Setup Buzzer
        self.buzzer = Buzzer()

        # Wifi Monitor
        self.wifi_timer = QTimer(self)
        self.wifi_timer.timeout.connect(self.check_wifi)
        self.wifi_timer.start(5000) # Check every 5 seconds

    def set_ui(self, ui):
        self.ui = ui
        self.reset_state()
        self.check_wifi()

    def check_wifi(self):
        try:
            urllib.request.urlopen('http://8.8.8.8', timeout=1)
            if self.ui: self.ui.set_wifi_status(True)
        except:
            if self.ui: self.ui.set_wifi_status(False)

    def reset_state(self):
        self.state = STATE_ENTERING_AMOUNT
        self.amount_str = ""
        self.amount_float = 0.0
        self.nfc_thread.stop_reading()
        if self.ui:
            self.ui.update_amount("0.00")
            self.ui.update_status("الرجاء إدخال المبلغ")
            self.ui.show_numpad()

    @pyqtSlot(str)
    def on_number_clicked(self, num):
        if self.state != STATE_ENTERING_AMOUNT: return
        
        # simple limitation to 2 decimals
        if '.' in self.amount_str and len(self.amount_str.split('.')[1]) >= 2:
            return
            
        self.amount_str += num
        self._update_amount_display()

    @pyqtSlot()
    def on_delete_clicked(self):
        if self.state != STATE_ENTERING_AMOUNT: return
        self.amount_str = self.amount_str[:-1]
        self._update_amount_display()

    @pyqtSlot()
    def on_clear_clicked(self):
        if self.state != STATE_ENTERING_AMOUNT: return
        self.amount_str = ""
        self._update_amount_display()

    def _update_amount_display(self):
        val = self.amount_str if self.amount_str else "0"
        try:
            self.amount_float = float(val)
        except ValueError:
            self.amount_float = 0.0
        
        if self.ui:
            self.ui.update_amount(val)

    @pyqtSlot()
    def on_pay_clicked(self):
        if self.state != STATE_ENTERING_AMOUNT: return
        if self.amount_float <= 0:
            if self.ui: self.ui.update_status("المبلغ يجب أن يكون أكبر من صفر")
            return

        self.state = STATE_WAITING_FOR_CARD
        if self.ui:
            self.ui.update_status("في انتظار البطاقة أو الهاتف...")
            self.ui.show_processing("يرجى تقريب البطاقة أو الهاتف (NFC)...")
        
        # Enable the PN532 reader (handles both RFID & HCE)
        self.nfc_thread.start_reading()

    @pyqtSlot()
    def on_cancel_clicked(self):
        self.nfc_thread.stop_reading()
        self.reset_state()

    @pyqtSlot(str)
    def on_nfc_card_read(self, uid):
        """Handle physical RFID card tap — receives UID hex string."""
        if self.state != STATE_WAITING_FOR_CARD:
            return
        
        self.state = STATE_PROCESSING
        if self.ui:
            self.ui.show_processing(">> جاري معالجة الدفع...")
        
        # Process with NFC UID
        success, message = ApiClient.process_payment(
            nfc_uid=uid, amount=self.amount_float
        )
        self._handle_payment_result(success, message)

    @pyqtSlot(str)
    def on_hce_token_read(self, token):
        """Handle phone HCE tap — receives JWT payment token."""
        if self.state != STATE_WAITING_FOR_CARD:
            return
        
        self.state = STATE_PROCESSING
        if self.ui:
            self.ui.show_processing(">> جاري معالجة الدفع (HCE)...")
        
        # Process with JWT payment token
        success, message = ApiClient.process_payment(
            payment_token=token, amount=self.amount_float
        )
        self._handle_payment_result(success, message)

    def _handle_payment_result(self, success, message):
        if success:
            self.state = STATE_SUCCESS
            self.buzzer.beep_success()
            if self.ui:
                self.ui.show_processing(f"✅ عملية ناجحة!\n{message}")
                self.ui.cancel_button.hide() # hide cancel
        else:
            self.state = STATE_FAILURE
            self.buzzer.beep_error()
            if self.ui:
                self.ui.show_processing(f"❌ خطأ:\n{message}")

        # Returns to normal after 4 seconds
        QTimer.singleShot(4000, self.reset_state)

    def cleanup(self):
        """Centralized cleanup — order matters:
        1. Silence the buzzer (set pin LOW).
        2. Stop the NFC reader thread.
        3. Final GPIO.cleanup() releases ALL pins at once.
        """
        self.buzzer.cleanup()
        self.nfc_thread.stop_thread()
        self.nfc_thread.wait()
        if GPIO_AVAILABLE:
            GPIO.cleanup()
