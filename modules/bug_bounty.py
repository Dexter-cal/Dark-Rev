from modules.mastermind_ai import MastermindAI
from modules.utils.helpers import print_info, print_section
from modules.safe_command_executor import SafeCommandExecutor
from modules.kali_tool_manager import KaliToolManager

class BugBountyAutomation:
    """Automates bug bounty reconnaissance and reporting."""

    def __init__(self, target: str, mastermind: MastermindAI):
        self.target = target
        self.mastermind = mastermind
        self.command_executor = SafeCommandExecutor()
        self.tool_manager = KaliToolManager()
        self.findings = []

    def start(self):
        """Start the bug bounty automation process."""
        print_section(f"🐞 BUG BOUNTY AUTOMATION ON: {self.target}")

        # 1. Use Mastermind to create a reconnaissance plan
        recon_plan_str = self._get_recon_plan()
        print_info(f"AI-driven recon plan: {recon_plan_str}")

        # 2. Execute the plan
        self._execute_recon(recon_plan_str)

        # 3. Generate a report
        self._generate_report()

    def _get_recon_plan(self) -> str:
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
            # Check if tool exists, if not, try to acquire it
            tool_name = command.split()[0]
            if not self.tool_manager.tool_exists(tool_name):
                print_info(f"Tool '{tool_name}' not found. Attempting to acquire it...")
                # This is a simplified acquisition, a real implementation would
                # need to know the git URL for the tool.
                # For now, we'll assume the user has the tools installed.
                print_error(f"Tool '{tool_name}' not found. Please install it manually.")
                continue

            # Execute the command
            output = self.command_executor.execute(command, working_dir=str(self.tool_manager.tools_dir))
            self.findings.append({"command": command, "output": output})

    def _generate_report(self):
        """Generate a bug bounty report from the findings."""
        print_section("📝 BUG BOUNTY REPORT")

        report_prompt = f"""
Please generate a professional bug bounty report for the target '{self.target}'.
The report should be well-structured, clear, and concise.

Here are the findings from my reconnaissance:
{json.dumps(self.findings, indent=2)}

Based on these findings, write a report that includes:
1. A summary of the findings.
2. The potential impact of each finding.
3. Suggested remediation steps.
"""
        report = self.mastermind.generate(report_prompt)
        print(report)
