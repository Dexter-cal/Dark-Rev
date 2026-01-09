import json
import json
from modules.web_scanner import WebScanner
from modules.network_reconnaissance import NetworkReconnaissance
from modules.ai_remediation import AIRemediation
from modules.utils import print_info, print_section, print_success, print_warning, print_error
from modules.secure_vault import SecureVault

class BugBountyAutomation:
    """Automates the process of bug bounty hunting."""

    def __init__(self, target: str, scope: list):
        self.target = target
        self.scope = scope
        self.vulnerabilities = []

    def start(self):
        """Start the bug bounty automation process."""
        print_section(f"🤖 STARTING BUG BOUNTY AUTOMATION ON: {self.target}")
        print_info(f"Scope: {', '.join(self.scope)}")

        # Phase 1: Reconnaissance
        print_info("[1/3] Performing reconnaissance...")
        discovered_assets = self._reconnaissance()

        # Phase 2: Scanning
        print_info("[2/3] Scanning discovered assets...")
        for asset in discovered_assets:
            print_info(f"Scanning {asset}...")

            # Run web scanner
            web_scanner = WebScanner(asset)
            web_results = web_scanner.scan()
            if web_results:
                self.vulnerabilities.extend(web_results['html_issues'])

            # Run network scanner
            recon_engine = NetworkReconnaissance(asset)
            recon_results = recon_engine.launch_attacks()
            if recon_results:
                self.vulnerabilities.extend(recon_results['vulnerabilities'])

        # Phase 3: Reporting
        print_info("[3/3] Generating AI-powered report...")
        self.generate_report()

    def _reconnaissance(self) -> list:
        """Perform basic reconnaissance to discover assets."""
        # This is a simplified version. A real tool would use more advanced techniques.
        discovered = set(self.scope)
        for item in self.scope:
            if "www." not in item:
                discovered.add(f"www.{item}")
            if "api." not in item:
                discovered.add(f"api.{item}")
        return list(discovered)

    def generate_report(self):
        """Generate a bug bounty report using AI."""
        print_section("📝 GENERATING BUG BOUNTY REPORT")
        if not self.vulnerabilities:
            print_success("No vulnerabilities found to report.")
            return

        ai = AIRemediation()
        report_prompt = f"""
        Given the following list of vulnerabilities found during a scan of {self.target}:
        {json.dumps(self.vulnerabilities, indent=2)}

        Generate a professional bug bounty report in JSON format with the following keys:
        - "title": A concise title for the report.
        - "executive_summary": A brief, high-level summary of the findings.
        - "impact": A description of the potential impact of these vulnerabilities.
        - "steps_to_reproduce": A generic set of steps that could be used to reproduce these findings.
        """

        report = ai.get_remediation(report_prompt, "bug bounty report", "security findings")

        if report:
            # Add user info to the report
            vault = SecureVault()
            report['submitted_by'] = vault.get("payment", "username")
            report['payment_details'] = {
                'paypal': vault.get("payment", "paypal_email"),
                'btc': vault.get("payment", "btc_wallet")
            }
            print_success("Bug bounty report generated:")
            print(json.dumps(report, indent=2))
        else:
            print_error("Failed to generate bug bounty report.")
