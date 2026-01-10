import re
import subprocess
from pathlib import Path
from modules.config import Config
from modules.utils.helpers import print_info, print_section, print_success, print_warning
from modules.utils.colors import Fore, Style

class OSScanner:
    """Performs basic security checks on the host OS."""

    def __init__(self):
        self.platform_info = Config.PLATFORM
        self.results = {
            'os': self.platform_info['os'],
            'distro': None,
            'security_issues': []
        }

    def scan(self):
        """Run all OS security checks."""
        print_section(f"🖥️  SCANNING OS: {self.platform_info['os'].upper()}")

        if self.platform_info['os'] == 'linux':
            self._scan_linux()
        elif self.platform_info['os'] == 'windows':
            self._scan_windows()
        elif self.platform_info['os'] == 'darwin':
            self._scan_macos()
        else:
            print_warning(f"OS scanning not supported for {self.platform_info['os']}.")

        self._print_summary()
        return self.results

    def _add_issue(self, v_type, sev, desc, fix):
        self.results['security_issues'].append({
            'type': v_type,
            'severity': sev,
            'description': desc,
            'fix': fix
        })

    def _scan_linux(self):
        """Run Linux-specific security checks."""
        print_info("Running Linux security checks...")
        # Check SSH configuration
        ssh_config = Path("/etc/ssh/sshd_config")
        if ssh_config.exists():
            content = ssh_config.read_text()
            if re.search(r'^\s*PermitRootLogin\s+yes', content, re.MULTILINE):
                self._add_issue('Insecure SSH Config', 'high', 'SSH permits root login.',
                                'Set "PermitRootLogin no" in /etc/ssh/sshd_config and restart SSHD.')

    def _scan_windows(self):
        """Run Windows-specific security checks."""
        print_info("Running Windows security checks...")
        # Check if UAC is enabled
        try:
            import winreg
            key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System")
            if winreg.QueryValueEx(key, "EnableLUA")[0] == 0:
                 self._add_issue('UAC Disabled', 'high', 'User Account Control (UAC) is disabled.',
                                 'Enable UAC to prevent unauthorized changes to your system.')
        except (ImportError, FileNotFoundError):
            # This will fail on non-windows systems, which is fine
            pass

    def _scan_macos(self):
        """Run macOS-specific security checks."""
        print_info("Running macOS security checks...")
        # Check if Gatekeeper is enabled
        try:
            result = subprocess.run(['spctl', '--status'], capture_output=True, text=True)
            if 'assessments disabled' in result.stdout:
                self._add_issue('Gatekeeper Disabled', 'high', 'Gatekeeper is disabled.',
                                'Enable Gatekeeper to ensure only trusted software runs on your Mac (sudo spctl --master-enable).')
        except FileNotFoundError:
            pass # spctl not found

    def _print_summary(self):
        print_section("🖥️  OS SCAN SUMMARY")
        if not self.results['security_issues']:
            print_success("No major OS security issues found.")
        else:
            print_warning(f"Found {len(self.results['security_issues'])} potential OS security issues:")
            for issue in self.results['security_issues']:
                 color = Fore.RED if issue['severity'] == 'high' else Fore.YELLOW
                 print(f"\n{color}[{issue['severity'].upper()}] {issue['type']}{Style.RESET_ALL}")
                 print(f"  Description: {issue['description']}")
                 print(f"  Fix: {issue['fix']}")