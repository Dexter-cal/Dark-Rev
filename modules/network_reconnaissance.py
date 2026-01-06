import shutil
import subprocess
import re
from modules.utils import print_error, print_info, print_section, print_success, print_warning
from colorama import Fore, Style

class NetworkReconnaissance:
    """Launch actual, basic penetration testing attacks."""

    def __init__(self, target: str):
        self.target = target
        self.results = {
            'target': target,
            'open_ports': [],
            'vulnerabilities': []
        }

    def launch_attacks(self):
        """Launch a suite of real, basic attacks."""
        print_section(f"💣 NETWORK RECONNAISSANCE ON: {self.target}")
        print_warning("Ensure you have permission to scan this target.")

        self._network_scan()
        # Add other attack methods here in the future

        self._print_summary()

    def _network_scan(self):
        """Performs a basic Nmap port scan if Nmap is installed."""
        print_info("Performing network scan...")
        if not shutil.which('nmap'):
            print_warning("nmap is not installed. Skipping network scan.")
            return

        print_info(f"Running nmap on {self.target}...")
        try:
            # Running a fast scan on the most common ports
            result = subprocess.run(
                ['nmap', '-F', self.target],
                capture_output=True, text=True, timeout=120
            )

            open_ports = re.findall(r'(\d+)/tcp\s+open', result.stdout)
            if open_ports:
                self.results['open_ports'] = open_ports
                self.results['vulnerabilities'].append({
                    'type': 'Exposed Ports',
                    'severity': 'medium',
                    'description': f"Found open TCP ports: {', '.join(open_ports)}",
                    'fix': 'Ensure only necessary ports are exposed. Use a firewall to restrict access.'
                })
        except subprocess.TimeoutExpired:
            print_error("nmap scan timed out.")
        except Exception as e:
            print_error(f"An error occurred during nmap scan: {e}")

    def _print_summary(self):
        print_section("💣 ATTACK SUMMARY")
        if not self.results['vulnerabilities']:
            print_success("No vulnerabilities exploited in the basic attack simulation.")
        else:
            print_warning(f"Found {len(self.results['vulnerabilities'])} potential issues:")
            for vuln in self.results['vulnerabilities']:
                color = Fore.YELLOW if vuln['severity'] == 'medium' else Fore.RED
                print(f"\n{color}[{vuln['severity'].upper()}] {vuln['type']}{Style.RESET_ALL}")
                print(f"  Description: {vuln['description']}")
                print(f"  Fix: {vuln['fix']}")