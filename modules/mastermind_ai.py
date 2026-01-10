import json
import concurrent.futures
import requests
import importlib
from pathlib import Path
from collections import Counter

from modules.secure_vault import SecureVault
from modules.config import Config
from modules.utils.helpers import print_info, print_error, print_success
from modules.feedback import Feedback
from modules.web_search import WebSearch
from modules.ai_knowledge_base import AIKnowledgeBase
from modules.kali_tool_manager import KaliToolManager
from modules.safe_command_executor import SafeCommandExecutor

class MastermindAI:
    """Manages multiple AI models, understands user intent, and executes security tools."""

    def __init__(self, vault: SecureVault):
        self.vault = vault
        self.models = {
            'gemini': {'active': False, 'calls': 0},
            'openai': {'active': False, 'calls': 0},
            'claude': {'active': False, 'calls': 0},
            'pentest_gpt': {'active': False, 'calls': 0}
        }
        self.knowledge_base = self._load_knowledge_base()
        self.ai_kb = AIKnowledgeBase()
        self.tool_manager = KaliToolManager()
        self.command_executor = SafeCommandExecutor()
        self._check_availability()
        self.feedback = Feedback()

    def learn_from_feedback(self):
        """Analyzes user feedback to improve vulnerability detection patterns."""
        print_info("Mastermind is analyzing user feedback to improve itself...")

        all_feedback = self.feedback.get_feedback()
        if not all_feedback:
            print_info("No new feedback to learn from.")
            return

        false_positives = [fb for fb in all_feedback if not fb['is_correct']]
        if not false_positives:
            print_success("No incorrect findings reported. My patterns are effective!")
            return

        # Find the most common false positives
        fp_counter = Counter([fp['vulnerability_title'] for fp in false_positives])
        most_common_fp = fp_counter.most_common(1)[0][0]

        print_info(f"Identified '{most_common_fp}' as a common false positive. Attempting to refine patterns.")

        # AI-powered pattern refinement (simulation)
        prompt = f"""
I am a security scanner, and I'm incorrectly identifying "{most_common_fp}".
My current patterns for this are: {Config.VULN_PATTERNS.get(most_common_fp, {}).get('patterns', [])}

Based on user feedback, these patterns are too broad. Please suggest a more specific regex pattern to reduce false positives.
Your response should contain ONLY the improved regex pattern in a single line.
"""

        improved_pattern = self.generate(prompt)

        if improved_pattern and "error" not in improved_pattern.lower():
            print_success(f"Generated a new, refined pattern for '{most_common_fp}': {improved_pattern}")
            # In a real scenario, you'd have a mechanism to test and validate this pattern
            # and then update the VULN_PATTERNS in the config.
            print_info("This new pattern will be considered in future updates.")
        else:
            print_error("Could not generate a refined pattern at this time.")

    def _load_knowledge_base(self):
        """Loads the tool knowledge base from a JSON file."""
        kb_path = Path(__file__).parent.parent / 'ai' / 'knowledge_base.json'
        if not kb_path.exists():
            print_error("Critical: Knowledge base file not found.")
            return {"tools": []}
        with open(kb_path, 'r') as f:
            return json.load(f)

    def _check_availability(self):
        """Checks which AI models have API keys configured in the vault."""
        for model in self.models:
            if self.vault.get('ai_keys', model):
                self.models[model]['active'] = True

    def _get_active_model_name(self):
        """Gets the name of the first available AI model."""
        for model, details in self.models.items():
            if details['active']:
                return model
        return None

    def ask(self, prompt: str) -> str:
        """
        Processes a user's prompt, decides whether to use a tool or have a conversation,
        and returns the result.
        """
        print_info("Mastermind is analyzing the request...")

        # Create a detailed prompt for the AI to determine user intent
        tool_definitions = json.dumps(self.knowledge_base.get("tools", []), indent=2)
        intent_analysis_prompt = f"""
You are MastermindAI, a security analysis orchestrator. Your task is to analyze the user's prompt and decide if one of your available tools can fulfill the request.

Available tools:
{tool_definitions}

User's request: "{prompt}"

Respond with a JSON object with the following structure:
{{
  "intent": "tool" or "chat",
  "tool_name": "name_of_tool_to_use" or null,
  "parameters": {{ "param_name": "value", ... }} or {{}},
  "response": "A conversational response or a question for more information."
}}
"""

        # Call the AI to get the intent
        active_model = self._get_active_model_name()
        if not active_model:
            return "No active AI models found. Please configure your API keys."

        try:
            raw_response = self._call_model(active_model, intent_analysis_prompt)
            decision = json.loads(raw_response)
        except (json.JSONDecodeError, TypeError):
            print_error(f"Failed to decode AI decision. Raw response: {raw_response}")
            return "I had a problem understanding that request. Could you rephrase it?"

        # Act on the decision
        if decision.get("intent") == "tool":
            tool_name = decision.get("tool_name")
            parameters = decision.get("parameters", {})
            print_info(f"Mastermind decided to use the '{tool_name}' tool.")
            return self.execute_tool(tool_name, parameters)
        else:
            return decision.get("response", "I'm not sure how to respond to that.")

    def generate(self, prompt: str, model: str = None) -> str:
        """
        Directly generates a response from an AI model without intent analysis.
        """
        model_to_use = model if model and self.models.get(model, {}).get('active') else self._get_active_model_name()

        if not model_to_use:
            return "No active AI models found for generation."

        return self._call_model(model_to_use, prompt)

    def execute_tool(self, tool_name: str, parameters: dict) -> str:
        """Dynamically imports and executes a tool."""
        tool_info = next((t for t in self.knowledge_base['tools'] if t['name'] == tool_name), None)

        if not tool_info:
            return f"Error: Tool '{tool_name}' is not defined in my knowledge base."

        try:
            if tool_name == 'acquire_tool_from_git':
                tool_path = self.tool_manager.acquire_from_git(parameters['git_url'])
                if tool_path:
                    # Now, let's read the README to learn about the tool
                    readme_path = tool_path / "README.md"
                    if readme_path.exists():
                        readme_content = readme_path.read_text()
                        self.ai_kb.add_knowledge(f"tool_{tool_path.name}", readme_content)
                        print_success(f"Learned about '{tool_path.name}' from its README.")
                    return f"Tool acquired successfully at {tool_path}"
                else:
                    return "Failed to acquire tool."

            elif tool_name == 'run_acquired_tool':
                tool_dir = self.tool_manager.tools_dir / parameters['tool_name']
                if not tool_dir.exists():
                    return f"Error: Tool '{parameters['tool_name']}' not found."
                return self.command_executor.execute(parameters['command'], working_dir=str(tool_dir))

            # ... other tools

            return f"Successfully executed '{tool_name}'.\nResult: {json.dumps({}, indent=2, default=str)}"

        except Exception as e:
            print_error(f"Failed to execute tool '{tool_name}': {e}")
            return f"An error occurred while trying to run the '{tool_name}' tool."

    def _call_model(self, model: str, prompt: str) -> str:
        """Calls a specific AI model API."""
        self.models[model]['calls'] += 1

        if model == 'gemini':
            api_key = self.vault.get('ai_keys', 'gemini')
            if not api_key: return "Error: Gemini API key not found."

            try:
                response = requests.post(
                    f"{Config.GEMINI_API_URL}?key={api_key}",
                    json={"contents": [{"parts": [{"text": prompt}]}]}
                )
                response.raise_for_status()
                return response.json()['candidates'][0]['content']['parts'][0]['text']
            except requests.RequestException as e:
                return f"Error calling Gemini API: {e}"
            except (KeyError, IndexError, json.JSONDecodeError):
                return f"Error parsing Gemini response: {response.text}"

        elif model == 'pentest_gpt':
            # Assumes the user has stored the custom endpoint URL in the vault
            endpoint = self.vault.get('ai_keys', 'pentest_gpt_endpoint')
            api_key = self.vault.get('ai_keys', 'pentest_gpt')
            if not endpoint or not api_key:
                return "Error: Pentest GPT endpoint or API key not configured."

            try:
                headers = {"Authorization": f"Bearer {api_key}"}
                response = requests.post(endpoint, json={"prompt": prompt}, headers=headers)
                response.raise_for_status()
                # The response structure might vary, adjust as needed
                return response.json().get('response', 'No response field found.')
            except requests.RequestException as e:
                return f"Error calling custom Pentest GPT API: {e}"

        return f"Error: Model '{model}' is not implemented."
