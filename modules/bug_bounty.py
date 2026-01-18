import json
import os
from modules.mastermind_ai import MastermindAI
from modules.utils.helpers import print_info, print_section, print_error, print_success
from modules.safe_command_executor import SafeCommandExecutor
from modules.kali_tool_manager import KaliToolManager
from modules.web_scanner import WebScanner
from modules.report_generator import ReportGenerator
from modules.notifier import Notifier
from modules.project_manager import ProjectManager
from modules.web_search import WebSearch
from modules.metasploit_manager import MetasploitManager

class BugBountyAutomation:
    """Automates bug bounty reconnaissance and reporting."""

    def __init__(self, target: str, mastermind: MastermindAI, project_name: str = None):
        self.target = target
        self.mastermind = mastermind
        self.command_executor = SafeCommandExecutor()
        self.tool_manager = KaliToolManager()
        self.project_manager = ProjectManager()
        self.web_search = WebSearch()
        self.metasploit_manager = MetasploitManager()
        self.findings = []
        self.project_name = project_name or f"bug_bounty_{target.replace('.', '_')}"
        self.session_file = self.tool_manager.tools_dir / f"{self.project_name}.json"
        self.report_generator = ReportGenerator(self.project_name)
        self.notifier = Notifier()

    def start(self):
        """Start or resume the bug bounty automation process."""
        self._load_session()
        print_section(f"🐞 DYNAMIC BUG BOUNTY ORCHESTRATOR ON: {self.target}")

        # The main loop of the orchestrator
        self._orchestration_loop()

        self._generate_report()
        self.notifier.send("Bug Bounty Scan Complete", f"Finished bug bounty scan for {self.target}.")

    def _orchestration_loop(self):
        """The main loop of the dynamic attack orchestrator."""
        # Initial prompt to get the first command
        next_prompt = f"I am starting a bug bounty assessment on the target '{self.target}'. What is the first reconnaissance tool I should run? Respond with a single command."

        for i in range(5): # Limit the number of steps for now
            print_section(f"ORCHESTRATION STEP {i+1}")

            # 1. Get the next command from the AI
            command = self.mastermind.generate(next_prompt)
            if not command or "error" in command.lower():
                print_error("Mastermind could not decide on the next step. Ending orchestration.")
                break

            print_info(f"Mastermind decided to run: {command}")

            # 2. Execute the command
            tool_name = command.split()[0]
            if not self.tool_manager.tool_exists(tool_name):
                print_info(f"Tool '{tool_name}' not found. Attempting to acquire it...")
                self.tool_manager.acquire_tool(tool_name)

            output = self.command_executor.execute(command, working_dir=str(self.tool_manager.tools_dir / tool_name))
            self.findings.append({"type": "recon", "command": command, "output": output})
            self._save_session()

            # 3. Formulate the next prompt based on the output
            next_prompt = f"""
I am performing a bug bounty assessment on '{self.target}'.
I just ran the command '{command}' and got the following output:
---
{output[:2000]}
---
Based on this output, what is the next logical reconnaissance or scanning command I should run? Respond with a single command.
"""

    def find_and_create_project(self, platform: str):
        # ... (implementation as before)
        pass

    def _load_session(self):
        # ... (implementation as before)
        pass

    def _save_session(self):
        # ... (implementation as before)
        pass

    def _generate_report(self):
        # ... (implementation as before)
        pass
