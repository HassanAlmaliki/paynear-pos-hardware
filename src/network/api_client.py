import requests
import json
from src.config import API_DEVICE_PAYMENT, API_KEY

class ApiClient:
    @staticmethod
    def process_payment(amount: float, nfc_uid: str = None, payment_token: str = None):
        """
        Sends payment processing request to Laravel Backend.

        Supports two payment methods:
          - RFID card: pass nfc_uid (hex string from MFRC522)
          - HCE phone: pass payment_token (JWT from PN532/HCE)

        Returns (success: bool, message: str)
        """
        # Validate API_KEY
        if not API_KEY or not API_KEY.startswith("pnkey_"):
            print("Configuration Error: API_KEY is missing or invalid. Please check your settings.")
            return False, "Configuration Error: API_KEY is missing or invalid."

        payload = {
            "api_key": API_KEY,
            "amount": amount
        }

        # Include the appropriate identifier
        if payment_token:
            payload["payment_token"] = payment_token
            payload["payment_method"] = "hce"
        elif nfc_uid:
            payload["nfc_uid"] = nfc_uid.upper()
            payload["payment_method"] = "rfid"
        else:
            return False, "No payment identifier provided."

        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json"
        }

        try:
            response = requests.post(
                API_DEVICE_PAYMENT,
                json=payload,
                headers=headers,
                timeout=10 # 10 seconds timeout
            )
            if response.status_code in (401, 404):
                print(f"Error {response.status_code} Response: {response.text}")
                
            try:
                data = response.json()
            except ValueError:
                data = {}
            
            if response.status_code == 200 or response.status_code == 201:
                return True, data.get("message", "Payment Successful")
                
            elif response.status_code == 401:
                return False, data.get("message", "Unauthorized")
                
            elif response.status_code == 402:
                return False, data.get("message", "Insufficient Funds")
                
            elif response.status_code == 404:
                return False, data.get("message", "Invalid or Unregistered Card")
                
            else:
                return False, data.get("message", f"Server error: {response.status_code}")
        except requests.exceptions.Timeout:
            return False, "Connection Timeout. Server unreachable."
        except requests.exceptions.ConnectionError:
            return False, "No Internet Connection or Server Offline."
        except Exception as e:
            return False, f"Unexpected error: {str(e)}"
