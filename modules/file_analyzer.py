import hashlib
import re
import time
import zipfile
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional
from modules.config import Config
from modules.logger import Logger
from modules.utils.helpers import print_info, print_progress, print_section, print_warning, print_success
from modules.mastermind_ai import MastermindAI
from modules.code_fixer import CodeFixer

logger = Logger()

def calculate_hash(data: bytes) -> str:
    """Calculate SHA256 hash"""
    return hashlib.sha256(data).hexdigest()

class FileAnalyzer:
    """Analyze files for vulnerabilities and offer AI-powered fixes."""

    def __init__(self, filepath: Path, mastermind: Optional[MastermindAI] = None):
        self.path = filepath
        self.mastermind = mastermind
        self.results = {
            'file_info': {},
            'vulnerabilities': [],
            'score': 100,
            'risk_level': 'excellent',
            'filepath': str(filepath)
        }

    def analyze(self) -> Dict:
        """Complete analysis and optionally offer fixes."""
        print_section(f"🔍 ANALYZING: {self.path.name}")

        steps = [
            ("Extracting metadata", self._extract_metadata),
            ("Vulnerability scanning", self._quick_scan),
            ("Deep analysis (if applicable)", self._deep_scan),
            ("Calculating risk", self._calculate_risk),
        ]

        for i, (desc, func) in enumerate(steps, 1):
            print_progress(i - 1, len(steps), desc)
            try:
                func()
                time.sleep(0.2)
            except Exception as e:
                logger.error(f"{desc} failed: {e}")
            print_progress(i, len(steps), f"{desc} - Done")

        # After analysis, if vulnerabilities are found and mastermind is available, offer to fix.
        if self.results['vulnerabilities'] and self.mastermind:
            self._attempt_auto_fixes()

        return self.results

    def _attempt_auto_fixes(self):
        """Iterate through vulnerabilities and ask the user if they want to attempt a fix."""
        print_section("🤖 AI Auto-Fix Available")
        for vuln in self.results['vulnerabilities']:
            print_warning(f"Vulnerability found: {vuln['title']} in {self.path.name}")
            print(f"  Snippet: {vuln['snippet']}")

            choice = input("  Attempt AI-powered fix for this issue? (y/n): ").strip().lower()
            if choice == 'y':
                fixer = CodeFixer(self.mastermind, self.path, vuln)
                if fixer.fix():
                    print_success("Fix applied successfully!")
                else:
                    print_error("Auto-fix failed. Manual review is required.")

    def _extract_metadata(self):
        """Extract file metadata"""
        stat = self.path.stat()
        with open(self.path, 'rb') as f:
            data = f.read()

        self.results['file_info'] = {
            'name': self.path.name,
            'size': stat.st_size,
            'size_mb': round(stat.st_size / (1024**2), 2),
            'modified': datetime.fromtimestamp(stat.st_mtime).isoformat(),
            'sha256': calculate_hash(data),
        }

    def _quick_scan(self):
        """Scan file content for vulnerability patterns."""
        try:
            with open(self.path, 'rb') as f:
                content = f.read(5 * 1024 * 1024)  # 5MB limit
            text = content.decode('utf-8', errors='ignore')

            for vuln_type, vuln_data in Config.VULN_PATTERNS.items():
                for pattern in vuln_data['patterns']:
                    for match in re.finditer(pattern, text, re.IGNORECASE):
                        self.results['vulnerabilities'].append({
                            'type': vuln_type,
                            'severity': vuln_data['sev'],
                            'title': vuln_data['desc'],
                            'description': f"Detected potential {vuln_data['desc']}",
                            'snippet': match.group(0).strip(),
                            'fix': vuln_data['fix'],
                            'hack': vuln_data['hack']
                        })
        except Exception as e:
            logger.warning(f"Quick scan error: {e}")

    def _deep_scan(self):
        """Deep format-specific analysis for archive-based files."""
        suffix = self.path.suffix.lower()
        if suffix == '.apk':
            self._scan_archive(Config.DECOMPILED_DIR, 'native libraries')
        elif suffix in ['.jar', '.war']:
            self._scan_archive(Config.DECOMPILED_DIR, 'Java classes')

    def _scan_archive(self, base_dir, asset_type):
        """Helper to extract and report on archive contents."""
        try:
            extract_dir = base_dir / self.path.stem
            if not extract_dir.exists():
                with zipfile.ZipFile(self.path, 'r') as zf:
                    zf.extractall(extract_dir)

            # Simple check for assets
            if asset_type == 'native libraries':
                assets = list(extract_dir.rglob('*.so'))
                if assets:
                    print_info(f"Found {len(assets)} {asset_type}")
            elif asset_type == 'Java classes':
                assets = list(extract_dir.rglob('*.class'))
                if assets:
                    print_info(f"Found {len(assets)} {asset_type}")
        except Exception as e:
            logger.error(f"Archive scan error: {e}")

    def _calculate_risk(self):
        """Calculate a risk score based on found vulnerabilities."""
        base = 100
        severity_scores = {'critical': 25, 'high': 15, 'medium': 8, 'low': 3}

        for vuln in self.results['vulnerabilities']:
            base -= severity_scores.get(vuln['severity'], 0)

        self.results['score'] = max(0, base)

        if base >= 95: self.results['risk_level'] = 'excellent'
        elif base >= 85: self.results['risk_level'] = 'good'
        elif base >= 70: self.results['risk_level'] = 'low'
        elif base >= 50: self.results['risk_level'] = 'medium'
        elif base >= 30: self.results['risk_level'] = 'high'
        else: self.results['risk_level'] = 'critical'
