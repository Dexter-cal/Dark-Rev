import re
import json
from modules.config import Config
from modules.utils.helpers import print_info, print_success, print_error

class ToolForge:
    """Generates new security tools using an AI model and integrates them."""

    def __init__(self):
        self.generated_tools_dir = Config.WORK_DIR / "generated_tools"
        self.generated_tools_dir.mkdir(exist_ok=True)
        self.knowledge_base_path = Config.WORK_DIR.parent / 'modules' / 'ai' / 'knowledge_base.json'

    def create_tool(self, mastermind, tool_description: str) -> str:
        """
        Generates a new tool, analyzes it, and adds it to the knowledge base.

        Args:
            mastermind: The MastermindAI instance to use for generation.
            tool_description (str): A description of the tool to be created.

        Returns:
            str: A confirmation message.
        """
        print_info(f"Initiating Tool Forge for: {tool_description}")

        # 1. Generate the tool code
        tool_code = self._generate_code(mastermind, tool_description)
        if not tool_code:
            return "Error: Could not generate tool code."

        tool_name = self._get_tool_name(tool_description)
        tool_path = self.generated_tools_dir / f"{tool_name}.py"
        tool_path.write_text(tool_code)
        print_success(f"New tool '{tool_name}.py' created at: {tool_path}")

        # 2. Analyze the tool to get its parameters
        tool_info = self._analyze_tool(mastermind, tool_code, tool_description)
        if not tool_info:
            return f"Error: Could not analyze the new tool '{tool_name}'."

        # 3. Add the new tool to the knowledge base
        self._add_to_knowledge_base(tool_info)

        return f"New tool '{tool_name}' has been successfully created and integrated."

    def _generate_code(self, mastermind, tool_description: str) -> str:
        """Prompts the AI to generate the Python code for a new tool."""
        prompt = f"""
You are a senior security engineer and a Python expert. Write a standalone Python script that functions as a security tool.

Tool Description: "{tool_description}"

The script must:
- Be a single file.
- Be well-commented.
- Use the `argparse` library for command-line arguments.
- Print its output to standard output.
- Not require any external libraries not in the standard Python library.

Respond with ONLY the Python code, enclosed in a single markdown code block.
"""
        response = mastermind.generate(prompt)
        return self._extract_code(response)

    def _analyze_tool(self, mastermind, tool_code: str, tool_description: str) -> dict:
        """Prompts the AI to analyze the tool's code and extract its metadata."""
        prompt = f"""
Analyze the following Python script and provide its metadata in a JSON format.

Script:
```python
{tool_code}
```

Tool Description: "{tool_description}"

Respond with a JSON object with this exact structure:
{{
  "name": "a_short_lowercase_name_for_the_tool",
  "description": "a_brief_description_of_what_the_tool_does",
  "parameters": [
    {{ "name": "arg_name", "type": "string", "description": "description_of_argument", "required": true/false }}
  ]
}}
"""
        response = mastermind.generate(prompt)
        try:
            tool_info = json.loads(response)
            # Add the entry point for execution
            tool_info["entry_point"] = f"modules.safe_command_executor.SafeCommandExecutor.execute"
            return tool_info
        except json.JSONDecodeError:
            print_error("Failed to decode AI-generated tool analysis.")
            return None

    def _add_to_knowledge_base(self, tool_info: dict):
        """Adds the new tool's information to the knowledge base JSON file."""
        with open(self.knowledge_base_path, 'r+') as f:
            kb = json.load(f)
            # Prevent duplicates
            if not any(t['name'] == tool_info['name'] for t in kb['tools']):
                kb['tools'].append(tool_info)
                f.seek(0)
                json.dump(kb, f, indent=2)
                print_success(f"Tool '{tool_info['name']}' added to the knowledge base.")

    def _extract_code(self, response: str) -> str:
        """Extracts code from a markdown code block."""
        match = re.search(r"```(?:python\n)?(.*)```", response, re.DOTALL)
        if match:
            return match.group(1).strip()
        return response.strip()

    def _get_tool_name(self, description: str) -> str:
        """Generates a filename from the tool description."""
        return description.replace(" ", "_").lower()
