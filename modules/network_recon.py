import subprocess
from modules.utils.helpers import print_info, print_error, print_success, print_section

class NetworkReconnaissance:
    """Performs network reconnaissance on a target."""

    def __init__(self, target: str):
        self.target = target
        self.results = {}

    def launch_attacks(self):
        """Runs a series of network reconnaissance scans."""
        print_section(f"📡 NETWORK RECONNAISSANCE: {self.target}")
        self._nmap_scan()
        return self.results

    def _nmap_scan(self):
        """Performs a basic Nmap scan."""
        print_info("Running Nmap scan (Top 100 ports)...")
        try:
            command = f"nmap -F {self.target}"
            result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=300)

            if result.returncode == 0:
                print_success("Nmap scan completed.")
                self.results['nmap_scan'] = result.stdout
            else:
                print_error(f"Nmap scan failed: {result.stderr}")
                self.results['nmap_scan'] = f"Error: {result.stderr}"

        except subprocess.TimeoutExpired:
            print_error("Nmap scan timed out.")
            self.results['nmap_scan'] = "Error: Nmap scan timed out after 300 seconds."
        except FileNotFoundError:
            print_error("Nmap is not installed. Please install it to use this feature.")
            self.results['nmap_scan'] = "Error: Nmap not found."
