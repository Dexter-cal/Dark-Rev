import json
import os
from modules.mastermind_ai import MastermindAI
from modules.utils.helpers import print_info, print_section, print_error
from modules.safe_command_executor import SafeCommandExecutor
from modules.kali_tool_manager import KaliToolManager
from modules.web_scanner import WebScanner
from modules.report_generator import ReportGenerator
from modules.notifier import Notifier

class BugBountyAutomation:
    """Automates bug bounty reconnaissance and reporting."""

    def __init__(self, target: str, mastermind: MastermindAI, project_name: str = None):
        self.target = target
        self.mastermind = mastermind
        self.command_executor = SafeCommandExecutor()
        self.tool_manager = KaliToolManager()
        self.findings = []
        self.project_name = project_name or f"bug_bounty_{target.replace('.', '_')}"
        self.session_file = self.tool_manager.tools_dir / f"{self.project_name}.json"
        self.report_generator = ReportGenerator(self.project_name)
        self.notifier = Notifier()

    def start(self):
        """Start or resume the bug bounty automation process."""
        self._load_session()
        print_section(f"🐞 BUG BOUNTY AUTOMATION ON: {self.target}")

        if not self.findings:
            recon_plan = self._get_recon_plan()
            print_info(f"AI-driven recon plan: {recon_plan}")
            self._execute_recon(recon_plan)
            self._save_session()

        self._analyze_and_scan()
        self._generate_report()
        self._save_session()
        self.notifier.send("Bug Bounty Scan Complete", f"Finished bug bounty scan for {self.target}.")

    def _load_session(self):
        """Loads the session from a file."""
        if self.session_file.exists():
            print_info(f"Resuming session for project: {self.project_name}")
            with open(self.session_file, 'r') as f:
                self.findings = json.load(f)

    def _save_session(self):
        """Saves the session to a file."""
        with open(self.session_file, 'w') as f:
            json.dump(self.findings, f, indent=2)

    def _get_recon_plan(self) -> list:
        """Ask Mastermind to create a reconnaissance plan."""
        prompt = f"Create a bug bounty reconnaissance plan for the domain '{self.target}'. The plan should be a series of commands to run, using tools like subfinder and nmap. Respond with a JSON object containing a 'plan' key, which is a list of commands."

        response = self.mastermind.generate(prompt)
        try:
            plan = json.loads(response)
            return plan.get("plan", [])
        except json.JSONDecodeError:
            print_error("Failed to decode AI-generated plan.")
            return []

    def _execute_recon(self, plan: list):
        """Executes the reconnaissance plan."""
        print_info("Executing reconnaissance plan...")

        for command in plan:
            tool_name = command.split()[0]
            if not self.tool_manager.tool_exists(tool_name):
                print_info(f"Tool '{tool_name}' not found. Attempting to acquire it...")
                self.tool_manager.acquire_tool(tool_name)

            output = self.command_executor.execute(command, working_dir=str(self.tool_manager.tools_dir / tool_name))
            self.findings.append({"command": command, "output": output})

    def _analyze_and_scan(self):
        """Analyzes recon findings and launches targeted scans."""
        print_section("🔬 ANALYZING RECON DATA & LAUNCHING SCANS")
        for finding in self.findings:
            if "nmap" in finding['command']:
                # Simple check for open web ports
                if "80/tcp open" in finding['output'] or "443/tcp open" in finding['output']:
                    print_info(f"Web server detected on {self.target}. Launching web scan...")
                    web_scanner = WebScanner(self.target)
                    web_scan_results = web_scanner.scan()
                    self.findings.append({"scan_type": "web", "results": web_scan_results})

            if "subfinder" in finding['command']:
                subdomains = [line for line in finding['output'].split('\n') if self.target in line]
                for sub in subdomains:
                    print_info(f"Found subdomain: {sub}. Scanning for web servers...")
                    web_scanner = WebScanner(sub)
                    web_scan_results = web_scanner.scan()
                    self.findings.append({"scan_type": "web", "subdomain": sub, "results": web_scan_results})

    def _generate_report(self):
        """Generate a bug bounty report from the findings."""
        print_section("📝 BUG BOUNTY REPORT")

        self.report_generator.generate_pdf_report(self.findings)
        self.report_generator.generate_html_report(self.findings)

        report_prompt = f"""
Generate a professional bug bounty report for the target '{self.target}'.
The report should be well-structured, clear, and concise.

Here are the findings from my reconnaissance and scans:
{json.dumps(self.findings, indent=2)}

Based on these findings, write a report that includes:
1. A summary of the findings.
2. The potential impact of each finding, with CWEs if possible.
3. Suggested remediation steps.
"""
        report = self.mastermind.generate(report_prompt)
        print(report)
