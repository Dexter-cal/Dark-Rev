import json
from pathlib import Path
from typing import Dict
from modules.config import Config
from modules.utils import print_info, print_success, print_warning, print_section

class AIConfig:
    """Manages AI API keys and configuration."""

    def __init__(self):
        self.config_path = Config.WORK_DIR / "ai_config.json"
        self.config = self.load_config()

    def load_config(self) -> Dict:
        """Loads the AI configuration from a JSON file."""
        if self.config_path.exists():
            return json.loads(self.config_path.read_text())
        return {}

    def save_config(self):
        """Saves the AI configuration to a JSON file."""
        self.config_path.write_text(json.dumps(self.config, indent=2))

    def get_api_key(self, service: str) -> str:
        """Gets the API key for a specific service."""
        return self.config.get(service, {}).get("api_key")

    def set_api_key(self, service: str, api_key: str):
        """Sets the API key for a specific service."""
        if service not in self.config:
            self.config[service] = {}
        self.config[service]["api_key"] = api_key
        self.save_config()

    def configure_keys(self):
        """Interactive prompt to configure API keys."""
        print_section("🤖 AI KEY CONFIGURATION")
        print_info("Enter your API keys below. Leave blank to skip.")

        services = ["gemini", "openai"]
        for service in services:
            current_key = self.get_api_key(service)
            if current_key:
                print_info(f"{service.capitalize()} key is already set.")
                overwrite = input("Overwrite? (y/n): ").strip().lower()
                if overwrite != 'y':
                    continue

            key = input(f"Enter {service.capitalize()} API Key: ").strip()
            if key:
                self.set_api_key(service, key)
                print_success(f"{service.capitalize()} API key saved.")

        print_info("AI configuration complete.")