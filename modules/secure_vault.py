import json
from pathlib import Path
from cryptography.fernet import Fernet
from modules.config import Config
from modules.utils.helpers import print_info, print_success, print_warning, print_section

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
        if not self.vault_path.exists():
            return {"ai_keys": {}, "payment": {}, "bug_bounty_platforms": {}}

        encrypted_data = self.vault_path.read_bytes()
        try:
            decrypted_data = self.fernet.decrypt(encrypted_data)
            return json.loads(decrypted_data.decode('utf-8'))
        except Exception:
            print_warning("Could not decrypt vault. A new vault will be created.")
            return {"ai_keys": {}, "payment": {}, "bug_bounty_platforms": {}}

    def save_vault(self):
        """Encrypts and saves the vault data."""
        data_bytes = json.dumps(self.data, indent=2).encode('utf-8')
        encrypted_data = self.fernet.encrypt(data_bytes)
        self.vault_path.write_bytes(encrypted_data)

    def get(self, category: str, key: str = None):
        """Gets a value from the vault."""
        category_data = self.data.get(category, {})
        return category_data.get(key) if key else category_data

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

        services = ["gemini", "openai", "claude", "cohere", "pentest_gpt"]
        for service in services:
            self._prompt_and_set("ai_keys", service, f"{service.capitalize().replace('_', ' ')} API Key")

        print_info("AI configuration complete.")

    def configure_payment(self):
        """Interactive prompt to configure payment details."""
        print_section("💳 PAYMENT CONFIGURATION")
        print_info("Enter your payment details for bug bounties. Leave blank to skip.")

        self._prompt_and_set("payment", "username", "Bug Bounty Platform Username")
        self._prompt_and_set("payment", "paypal_email", "PayPal Email")
        self._prompt_and_set("payment", "btc_wallet", "Bitcoin Wallet Address")

        print_info("Payment configuration complete.")

    def configure_bug_bounty_platforms(self):
        """Interactive prompt to configure bug bounty platform credentials."""
        print_section("🐞 BUG BOUNTY PLATFORM CONFIGURATION")
        print_info("Enter your credentials for bug bounty platforms. Leave blank to skip.")

        platforms = ["hackerone", "bugcrowd", "intigriti"]
        for platform in platforms:
            print(f"\n--- {platform.capitalize()} ---")
            self._prompt_and_set(f"bug_bounty_{platform}", "username", f"{platform.capitalize()} Username")
            self._prompt_and_set(f"bug_bounty_{platform}", "api_key", f"{platform.capitalize()} API Key")

        print_info("Bug bounty platform configuration complete.")

    def _prompt_and_set(self, category: str, key: str, prompt: str):
        """Helper to prompt user and set a value in the vault."""
        current_value = self.get(category, key)
        if current_value:
            print_info(f"{prompt} is already set.")
            overwrite = input("  Overwrite? (y/n): ").strip().lower()
            if overwrite != 'y':
                return

        value = input(f"  Enter {prompt}: ").strip()
        if value:
            self.set(category, key, value)
            print_success(f"{prompt} saved.")
