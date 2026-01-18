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
        print_section(f"🐞 BUG BOUNTY AUTOMATION ON: {self.target}")

        if "recon" not in [f.get('type') for f in self.findings]:
            recon_plan = self._get_recon_plan()
            print_info(f"AI-driven recon plan: {recon_plan}")
            self._execute_recon(recon_plan)
            self._save_session()

        if "scan" not in [f.get('type') for f in self.findings]:
            self._analyze_and_scan()
            self._save_session()

        if "exploit_analysis" not in [f.get('type') for f in self.findings]:
            self._analyze_for_exploits()
            self._save_session()

        self._generate_report()
        self.notifier.send("Bug Bounty Scan Complete", f"Finished bug bounty scan for {self.target}.")

    def find_and_create_project(self, platform: str):
        # ... (implementation as before)
        pass

    def _load_session(self):
        # ... (implementation as before)
        pass

    def _save_session(self):
        # ... (implementation as before)
        pass

    def _get_recon_plan(self) -> list:
        # ... (implementation as before)
        pass

    def _execute_recon(self, plan: list):
        """Executes the reconnaissance plan."""
        print_section("🛰️ EXECUTING RECONNAISSANCE")

        for command in plan:
            tool_name = command.split()[0]
            if not self.tool_manager.tool_exists(tool_name):
                print_info(f"Tool '{tool_name}' not found. Attempting to acquire it...")
                self.tool_manager.acquire_tool(tool_name)

            output = self.command_executor.execute(command, working_dir=str(self.tool_manager.tools_dir / tool_name))
            self.findings.append({"type": "recon", "command": command, "output": output})

    def _analyze_and_scan(self):
        """Analyzes recon findings and launches targeted scans."""
        print_section("🔬 ANALYZING RECON & LAUNCHING SCANS")
        # ... (implementation as before)

    def _analyze_for_exploits(self):
        """Analyzes findings for potential exploits using Metasploit."""
        print_section("💣 ANALYZING FOR POTENTIAL EXPLOITS")
        for finding in self.findings:
            if finding.get("type") == "recon" and "nmap" in finding['command']:
                # Simple parsing of nmap results to get service names
                services = [line for line in finding['output'].split('\n') if "open" in line]
                for service in services:
                    service_name = service.split()[2]
                    exploits = self.metasploit_manager.search_for_exploits(service_name)
                    if exploits:
                        print_success(f"Found potential exploits for '{service_name}': {exploits}")
                        self.findings.append({"type": "exploit_analysis", "service": service_name, "exploits": exploits})

    def _generate_report(self):
        # ... (implementation as before)
        pass
