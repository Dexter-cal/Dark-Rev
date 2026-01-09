import requests
import json
import re
from modules.secure_vault import SecureVault
from modules.utils import print_error, print_info
from modules.config import Config

class AIRemediation:
    """Uses AI to explain and fix vulnerabilities."""

    def __init__(self):
        self.vault = SecureVault()

    def get_remediation(self, code_snippet: str, vuln_type: str, language: str) -> dict:
        """
        Gets a detailed explanation and a fix for a vulnerability from an AI model.
        """
        gemini_key = self.vault.get("ai_keys", "gemini")
        if not gemini_key:
            print_error("Gemini API key is not configured. Skipping AI remediation.")
            return None

        print_info("Getting AI-powered remediation from Gemini...")

        prompt = f"""
        Analyze the following {language} code snippet for a {vuln_type} vulnerability:

        ```
        {code_snippet}
        ```

        Provide a response in JSON format with two keys:
        1. "explanation": A detailed explanation of the vulnerability and why it's a risk.
        2. "fix": A secure code snippet that fixes the vulnerability.
        """

        try:
            url = f"{Config.GEMINI_API_URL}?key={gemini_key}"
            response = requests.post(
                url,
                json={"contents": [{"parts": [{"text": prompt}]}]}
            )
            response.raise_for_status()

            raw_text = response.json()['candidates'][0]['content']['parts'][0]['text']

            # Use regex to find the JSON block
            match = re.search(r'```json\s*(\{.*?\})\s*```', raw_text, re.DOTALL)
            if match:
                json_text = match.group(1)
                return json.loads(json_text)
            else:
                print_error("Could not find a valid JSON block in the AI response.")
                return None

        except requests.RequestException as e:
            print_error(f"Failed to get AI remediation: {e}")
            return None
        except (KeyError, json.JSONDecodeError):
            print_error("Failed to parse AI response.")
            return None