"""
NFC Reader Thread for Paynear POS Terminal.
Uses PN532 module over UART via nfcpy.

Supports two payment modes on the SAME reader:
  1. RFID Card Tap  → reads UID (hex string)
  2. Phone HCE Tap  → exchanges APDU, receives JWT token

Connection: PN532 ↔ Raspberry Pi UART (GPIO 14 TX / GPIO 15 RX)
Transport:  tty:AMA0:pn53x  (requires dtoverlay=disable-bt)

Pin Assignments:
  GPIO 14 (Pin 8)  — UART TX  → PN532 RX
  GPIO 15 (Pin 10) — UART RX  ← PN532 TX
"""

from PyQt5.QtCore import QThread, pyqtSignal
import time
import random

from src.config import NFC_TRANSPORT, SIMULATION_UID, SIMULATION_TOKEN

try:
    import nfc
    NFC_AVAILABLE = True
except ImportError:
    NFC_AVAILABLE = False

# ── PayNear HCE APDU Constants ─────────────────────────────────
# Custom proprietary AID for PayNear (F0 + "PAY" + 00)
PAYNEAR_AID = bytes([0xF0, 0x50, 0x41, 0x59, 0x00])

# SELECT command: CLA=00, INS=A4, P1=04 (by name), P2=00
SELECT_APDU = (
    bytes([0x00, 0xA4, 0x04, 0x00, len(PAYNEAR_AID)])
    + PAYNEAR_AID
    + bytes([0x00])  # Le = 0 (accept any length)
)


def _get_response_apdu(length: int) -> bytes:
    """Build a GET RESPONSE APDU to retrieve remaining chained data."""
    return bytes([0x00, 0xC0, 0x00, 0x00, length & 0xFF])


class NFCThread(QThread):
    """
    Background thread that continuously polls the PN532 for NFC targets.

    Emits one of two signals depending on what was detected:
      - card_read(uid_hex)    → physical RFID card UID
      - token_read(jwt_str)   → HCE payment token from phone

    Detection logic:
      1. PN532 detects an NFC-A target (card or phone).
      2. Attempt APDU SELECT with PayNear AID.
         - If the target responds with SW 9000/6100 → it's an HCE phone.
         - If the APDU fails (no NDEF/ISO-DEP) → it's a plain RFID card,
           so we emit the UID instead.
    """
    card_read = pyqtSignal(str)   # UID hex from RFID card
    token_read = pyqtSignal(str)  # JWT token from HCE phone

    def __init__(self):
        super().__init__()
        self._is_running = True
        self._waiting_for_card = False

        if NFC_AVAILABLE:
            print(f"[NFC] PN532 transport: {NFC_TRANSPORT}")
        else:
            print("[NFC] nfcpy not installed — running in SIMULATION mode.")

    def start_reading(self):
        """Enable the reader to wait for a card/phone tap."""
        self._waiting_for_card = True

    def stop_reading(self):
        """Temporarily disable the reader."""
        self._waiting_for_card = False

    def stop_thread(self):
        """Signal the thread to exit."""
        self._is_running = False
        self._waiting_for_card = False

    # ── Main Thread Loop ────────────────────────────────────────
    def run(self):
        while self._is_running:
            if not self._waiting_for_card:
                time.sleep(0.1)
                continue

            if NFC_AVAILABLE:
                self._poll_pn532()
            else:
                self._simulate_tap()

    # ── PN532 Hardware Polling ──────────────────────────────────
    def _poll_pn532(self):
        """Open PN532, poll once, close. Runs in a loop."""
        clf = None
        try:
            clf = nfc.ContactlessFrontend(NFC_TRANSPORT)
        except Exception as e:
            print(f"[NFC] PN532 open failed: {e}")
            time.sleep(2)
            return

        try:
            result = {'type': None, 'data': None}

            def on_connect(tag):
                """Called when an NFC target is detected."""
                uid_hex = tag.identifier.hex().upper()

                # Try HCE APDU exchange first
                try:
                    resp = tag.transceive(SELECT_APDU)
                    if len(resp) >= 2:
                        sw1, sw2 = resp[-2], resp[-1]
                        payload = resp[:-2]

                        if sw1 == 0x90 and sw2 == 0x00:
                            # Single-chunk HCE response
                            result['type'] = 'hce'
                            result['data'] = payload.decode('utf-8')
                            return False  # release tag

                        elif sw1 == 0x61:
                            # Multi-chunk: chain GET RESPONSE
                            full = bytearray(payload)
                            while sw1 == 0x61:
                                get_resp = tag.transceive(
                                    _get_response_apdu(sw2)
                                )
                                sw1, sw2 = get_resp[-2], get_resp[-1]
                                full.extend(get_resp[:-2])
                            result['type'] = 'hce'
                            result['data'] = bytes(full).decode('utf-8')
                            return False
                except Exception:
                    # APDU failed → not an HCE phone, treat as plain RFID card
                    pass

                # Fallback: emit UID for physical RFID cards
                result['type'] = 'rfid'
                result['data'] = uid_hex
                return False  # release tag

            # Block until a tag is found or terminate is called
            clf.connect(
                rdwr={
                    'on-connect': on_connect,
                    'targets': ['106A'],  # ISO 14443-A (NFC-A)
                },
                terminate=lambda: not self._is_running or not self._waiting_for_card,
            )

            # Emit the appropriate signal
            if result['data'] and self._waiting_for_card:
                if result['type'] == 'hce':
                    print(f"[NFC] HCE token received ({len(result['data'])} chars)")
                    self.token_read.emit(result['data'])
                else:
                    print(f"[NFC] RFID card detected: UID={result['data']}")
                    self.card_read.emit(result['data'])

                self._waiting_for_card = False
                time.sleep(1)  # anti-collision delay

        except Exception as e:
            print(f"[NFC] Read error: {e}")
            time.sleep(0.5)
        finally:
            if clf:
                clf.close()

    # ── Simulation Mode (Development PC) ────────────────────────
    def _simulate_tap(self):
        """Simulate a card tap after 3 seconds for testing on PC."""
        print("[SIMULATION] Waiting 3 seconds for simulated NFC tap...")
        time.sleep(3)

        if not self._waiting_for_card or not self._is_running:
            return

        # Determine what to simulate based on config
        if SIMULATION_UID and not SIMULATION_TOKEN:
            print(f"[SIMULATION] RFID Card UID: {SIMULATION_UID}")
            self.card_read.emit(SIMULATION_UID)
        elif SIMULATION_TOKEN and not SIMULATION_UID:
            print(f"[SIMULATION] HCE Token: {SIMULATION_TOKEN}")
            self.token_read.emit(SIMULATION_TOKEN)
        else:
            # Fallback to random simulation if both or neither are set
            if random.random() < 0.5:
                uid_to_send = SIMULATION_UID if SIMULATION_UID else format(random.randint(0x10000000, 0xFFFFFFFF), '08X')
                print(f"[SIMULATION] RFID Card UID: {uid_to_send}")
                self.card_read.emit(uid_to_send)
            else:
                token_to_send = SIMULATION_TOKEN if SIMULATION_TOKEN else f"sim_header.sim_payload_{random.randint(1000, 9999)}.sim_signature"
                print(f"[SIMULATION] HCE Token: {token_to_send}")
                self.token_read.emit(token_to_send)

        self._waiting_for_card = False
