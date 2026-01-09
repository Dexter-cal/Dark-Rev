import json
from pathlib import Path
from cryptography.fernet import Fernet
from modules.config import Config
from modules.utils import print_info, print_success, print_warning, print_section

class SecureVault:
    """Manages encrypted storage for sensitive user data."""

    def __init__(self):
        self.key_path = Config.WORK_DIR / "vault.key"
        self.vault_path = Config.WORK_DIR / "vault.enc"
        self.key = self._load_key()
        self.fernet = Fernet(self.key)
        self.data = self._load_vault()

    def _load_key(self):
        """Loads the encryption key, or generates a new one."""
        if self.key_path.exists():
            return self.key_path.read_bytes()
        else:
            key = Fernet.generate_key()
            self.key_path.write_bytes(key)
            return key

    def _load_vault(self) -> dict:
        """Loads and decrypts the vault data."""
        if self.vault_path.exists():
            encrypted_data = self.vault_path.read_bytes()
            try:
                decrypted_data = self.fernet.decrypt(encrypted_data)
                return json.loads(decrypted_data.decode('utf-8'))
            except Exception:
                print_warning("Could not decrypt vault. It might be corrupt. A new vault will be created.")
                return {}
        return {"ai_keys": {}, "payment": {}}

    def save_vault(self):
        """Encrypts and saves the vault data."""
        data_bytes = json.dumps(self.data, indent=2).encode('utf-8')
        encrypted_data = self.fernet.encrypt(data_bytes)
        self.vault_path.write_bytes(encrypted_data)

    def get(self, category: str, key: str = None):
        """Gets a value from the vault."""
        if key:
            return self.data.get(category, {}).get(key)
        return self.data.get(category, {})

    def set(self, category: str, key: str, value: str):
        """Sets a value in the vault."""
        if category not in self.data:
            self.data[category] = {}
        self.data[category][key] = value
        self.save_vault()

    def configure_ai_keys(self):
        """Interactive prompt to configure AI API keys."""
        print_section("🤖 AI KEY CONFIGURATION")
        print_info("Enter your API keys below. Leave blank to skip.")

        services = ["gemini", "openai"]
        for service in services:
            current_key = self.get("ai_keys", service)
            if current_key:
                print_info(f"{service.capitalize()} key is already set.")
                overwrite = input("Overwrite? (y/n): ").strip().lower()
                if overwrite != 'y':
                    continue

            key = input(f"Enter {service.capitalize()} API Key: ").strip()
            if key:
                self.set("ai_keys", service, key)
                print_success(f"{service.capitalize()} API key saved.")

        print_info("AI configuration complete.")

    def configure_payment(self):
        """Interactive prompt to configure payment details."""
        print_section("💳 PAYMENT CONFIGURATION")
        print_info("Enter your payment details for bug bounties. Leave blank to skip.")

        fields = {
            "username": "Bug Bounty Platform Username",
            "paypal_email": "PayPal Email",
            "btc_wallet": "Bitcoin Wallet Address"
        }

        for key, prompt in fields.items():
            current_value = self.get("payment", key)
            if current_value:
                print_info(f"{prompt} is already set.")
                overwrite = input("Overwrite? (y/n): ").strip().lower()
                if overwrite != 'y':
                    continue

            value = input(f"Enter {prompt}: ").strip()
            if value:
                self.set("payment", key, value)
                print_success(f"{prompt} saved.")

        print_info("Payment configuration complete.")