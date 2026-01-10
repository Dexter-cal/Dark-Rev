import re
import requests
from modules.config import Config
from modules.utils.helpers import print_error, print_info, print_section, print_success, print_warning
from modules.utils.colors import Fore, Style

class WebScanner:
    """Scan websites for common vulnerabilities"""

    def __init__(self, url: str):
        if not url.startswith(('http://', 'https://')):
            self.url = 'http://' + url
        else:
            self.url = url
        self.results = {
            'url': self.url,
            'security_headers': {},
            'robots_txt': None,
            'html_issues': []
        }
        self.headers = {
            'User-Agent': f'SecureForge-Ultimate/{Config.VERSION}'
        }

    def scan(self):
        """Run all web scanning modules"""
        print_section(f"📡 SCANNING WEBSITE: {self.url}")
        try:
            response = requests.get(self.url, headers=self.headers, timeout=10, allow_redirects=True)
            self._analyze_headers(response)
            self._check_robots_txt()
            self._analyze_html(response.text)
        except requests.RequestException as e:
            print_error(f"Could not connect to {self.url}: {e}")
            return None

        self._print_summary()
        return self.results

    def _analyze_headers(self, response):
        """Analyze HTTP security headers"""
        print_info("Analyzing HTTP security headers...")
        headers_to_check = {
            'Content-Security-Policy': {'present': False, 'details': 'Mitigates XSS attacks.'},
            'Strict-Transport-Security': {'present': False, 'details': 'Enforces HTTPS.'},
            'X-Content-Type-Options': {'present': False, 'details': 'Prevents MIME-sniffing.'},
            'X-Frame-Options': {'present': False, 'details': 'Protects against clickjacking.'},
            'Referrer-Policy': {'present': False, 'details': 'Controls referrer information.'},
            'Permissions-Policy': {'present': False, 'details': 'Controls feature access.'}
        }

        for header, data in headers_to_check.items():
            if header in response.headers:
                data['present'] = True

        self.results['security_headers'] = headers_to_check

    def _check_robots_txt(self):
        """Check for and analyze robots.txt"""
        print_info("Checking for robots.txt...")
        robots_url = self.url.rstrip('/') + '/robots.txt'
        try:
            response = requests.get(robots_url, headers=self.headers, timeout=5)
            if response.status_code == 200:
                print_warning("robots.txt found. Review disallowed entries for sensitive paths.")
                self.results['robots_txt'] = response.text.splitlines()
            else:
                print_success("robots.txt not found.")
                self.results['robots_txt'] = None
        except requests.RequestException:
            print_error("Failed to fetch robots.txt.")

    def _analyze_html(self, html: str):
        """Analyze HTML source for basic issues"""
        print_info("Analyzing HTML source...")
        # Check for exposed comments
        comments = re.findall(r'<!--(.*?)-->', html, re.DOTALL)
        for comment in comments:
            if "debug" in comment.lower() or "todo" in comment.lower() or "fixme" in comment.lower() or "password" in comment.lower():
                 self.results['html_issues'].append({
                     'type': 'Exposed Comment',
                     'severity': 'low',
                     'details': f"Potentially sensitive comment found: {comment[:50]}..."
                 })

        # Check for insecure forms
        insecure_forms = re.findall(r'<form[^>]+action=["\'](http://[^"\']+)["\']', html, re.IGNORECASE)
        if insecure_forms:
            self.results['html_issues'].append({
                'type': 'Insecure Form',
                'severity': 'medium',
                'details': 'Form submits data over unencrypted HTTP.'
            })

    def _print_summary(self):
        print_section("🌐 WEB SCAN SUMMARY")
        print(f"URL: {self.results['url']}")

        print("\n--- Security Headers ---")
        missing_headers = False
        for header, data in self.results['security_headers'].items():
            if data['present']:
                print(f"{Fore.GREEN}✓ {header}{Style.RESET_ALL}")
            else:
                print(f"{Fore.RED}✗ {header}{Style.RESET_ALL} (Missing - {data['details']})")
                missing_headers = True
        if not missing_headers:
            print_success("All recommended security headers are present.")

        if self.results['robots_txt']:
            print("\n--- robots.txt ---")
            print_warning("Found disallowed entries that may reveal sensitive paths:")
            for line in self.results['robots_txt'][:5]: # show first 5
                if 'disallow' in line.lower():
                    print(f"  {line}")

        if self.results['html_issues']:
             print("\n--- HTML Issues ---")
             for issue in self.results['html_issues']:
                 color = Fore.YELLOW if issue['severity'] == 'medium' else Fore.CYAN
                 print(f"{color}[{issue['severity'].upper()}] {issue['type']}: {issue['details']}{Style.RESET_ALL}")