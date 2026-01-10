from pathlib import Path
import re
import difflib
from modules.mastermind_ai import MastermindAI
from modules.utils.helpers import print_info, print_success, print_error, print_warning

class CodeFixer:
    """
    Uses MastermindAI to analyze and suggest fixes for vulnerable code snippets.
    This is an EXPERIMENTAL feature.
    """

    def __init__(self, mastermind: MastermindAI, file_path: Path, vulnerability: dict):
        self.mastermind = mastermind
        self.file_path = file_path
        self.vulnerability = vulnerability

    def fix(self) -> bool:
        """
        Attempts to fix the vulnerability by asking Mastermind for a secure alternative
        and applying it as a patch.
        """
        print_warning("EXPERIMENTAL: The Auto-Fix feature is in beta. Always review changes.")
        print_info(f"Attempting to auto-fix vulnerability: {self.vulnerability['title']}")

        if not self.file_path.exists():
            print_error(f"Cannot fix code, file not found: {self.file_path}")
            return False

        # Construct a detailed prompt for the AI
        prompt = f"""
Act as an expert security engineer. Rewrite the following code snippet to fix the described vulnerability.

File Path: {self.file_path}
Vulnerability: {self.vulnerability['title']} ({self.vulnerability['severity']})
Description: {self.vulnerability.get('description', 'N/A')}

Vulnerable Code Snippet:
```
{self.vulnerability['snippet']}
```

Your task is to provide a fixed version of ONLY the vulnerable code snippet. Your response must contain ONLY the corrected code, enclosed in a single markdown code block. Maintain original indentation.
"""

        suggested_fix = self.mastermind.generate(prompt)
        clean_fix = self._extract_code(suggested_fix)

        if not clean_fix:
            print_error("Mastermind did not provide a valid code fix.")
            return False

        print_info("Mastermind suggested the following fix:")
        print(f"\n--- SUGGESTED CHANGE ---\n{clean_fix}\n----------------------\n")

        try:
            original_code = self.vulnerability['snippet']
            original_lines = original_code.strip().split('\n')
            fixed_lines = clean_fix.strip().split('\n')

            file_lines = self.file_path.read_text().split('\n')

            # Find the starting line of the vulnerable snippet in the file
            start_index = -1
            for i in range(len(file_lines) - len(original_lines) + 1):
                match = True
                for j in range(len(original_lines)):
                    if file_lines[i + j].strip() != original_lines[j].strip():
                        match = False
                        break
                if match:
                    start_index = i
                    break

            if start_index == -1:
                print_error("Could not find the exact vulnerable snippet in the file. String replacement failed. Manual fix required.")
                return False

            # Create the new file content with the patch
            new_file_lines = file_lines[:start_index] + fixed_lines + file_lines[start_index + len(original_lines):]

            # --- Display a diff for user confirmation ---
            diff = difflib.unified_diff(
                file_lines, new_file_lines,
                fromfile=f"a/{self.file_path.name}",
                tofile=f"b/{self.file_path.name}",
                lineterm=''
            )
            print_info("Proposed changes:")
            for line in diff:
                if line.startswith('+'):
                    print(f"\033[92m{line}\033[0m") # Green
                elif line.startswith('-'):
                    print(f"\033[91m{line}\033[0m") # Red
                else:
                    print(line)

            confirm = input("Apply these changes? (y/n): ").strip().lower()
            if confirm == 'y':
                self.file_path.write_text('\n'.join(new_file_lines))
                print_success(f"Vulnerability in {self.file_path} has been patched.")
                return True
            else:
                print_info("Patch rejected by user.")
                return False

        except Exception as e:
            print_error(f"Failed to apply the patch: {e}")
            return False

    def _extract_code(self, response: str) -> str:
        """Extracts code from a markdown code block."""
        match = re.search(r"```(?:\w+\n)?(.*)```", response, re.DOTALL)
        if match:
            return match.group(1).strip()
        return response.strip()
