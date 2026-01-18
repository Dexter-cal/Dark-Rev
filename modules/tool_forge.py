import re
from modules.config import Config
from modules.utils.helpers import print_info, print_success, print_error

class ToolForge:
    """Generates new security tools using an AI model."""

    def __init__(self):
        self.generated_tools_dir = Config.WORK_DIR / "generated_tools"
        self.generated_tools_dir.mkdir(exist_ok=True)

    def create_tool(self, mastermind, tool_description: str) -> str:
        """
        Prompts the AI to generate a new tool and saves it to a file.

        Args:
            mastermind: The MastermindAI instance to use for generation.
            tool_description (str): A description of the tool to be created.

        Returns:
            str: The path to the newly created tool, or an error message.
        """
        print_info(f"Generating new tool: {tool_description}")

        prompt = f"""
You are a senior security engineer and a Python expert. Your task is to write a standalone Python script that functions as a security tool.

Tool Description: "{tool_description}"

The script should be a single file, well-commented, and should not require any external libraries that are not in the standard Python library.
It should take command-line arguments and print its output to the console.

Your response should contain ONLY the Python code for the new tool, enclosed in a single markdown code block.
"""

        tool_code = mastermind.generate(prompt)
        clean_code = self._extract_code(tool_code)

        if not clean_code:
            print_error("Mastermind did not provide valid code for the new tool.")
            return "Error: Could not generate tool."

        # Save the new tool to a file
        tool_name = self._get_tool_name(tool_description)
        tool_path = self.generated_tools_dir / f"{tool_name}.py"

        with open(tool_path, 'w') as f:
            f.write(clean_code)

        print_success(f"New tool '{tool_name}.py' created at: {tool_path}")
        return str(tool_path)

    def _extract_code(self, response: str) -> str:
        """Extracts code from a markdown code block."""
        match = re.search(r"```(?:\w+\n)?(.*)```", response, re.DOTALL)
        if match:
            return match.group(1).strip()
        return response.strip()

    def _get_tool_name(self, description: str) -> str:
        """Generates a filename for the new tool."""
        # A simple way to generate a name. A more advanced version could use AI.
        return description.replace(" ", "_").lower()
