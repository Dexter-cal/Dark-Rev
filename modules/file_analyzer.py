import hashlib
import re
import time
import zipfile
from datetime import datetime
from pathlib import Path
from typing import Dict
from modules.config import Config
from modules.code_scanner import CodeScanner
from modules.logger import Logger
from modules.utils import print_info, print_progress, print_section

logger = Logger()

def calculate_hash(data: bytes) -> str:
    """Calculate SHA256 hash"""
    return hashlib.sha256(data).hexdigest()

class FileAnalyzer:
    """Analyze files for vulnerabilities"""

    def __init__(self, filepath: Path):
        self.path = filepath
        self.results = {
            'file_info': {},
            'vulnerabilities': [],
            'score': 75,
            'risk_level': 'medium',
            'filepath': str(filepath)
        }

    def analyze(self) -> Dict:
        """Complete analysis"""
        print_section(f"🔍 ANALYZING: {self.path.name}")

        steps = [
            ("Extracting metadata", self._extract_metadata),
            ("Quick vulnerability scan", self._quick_scan),
            ("Deep analysis", self._deep_scan),
            ("Calculating risk", self._calculate_risk),
        ]

        for i, (desc, func) in enumerate(steps, 1):
            print_progress(i-1, len(steps), desc)
            try:
                func()
                time.sleep(0.3)
            except Exception as e:
                logger.error(f"{desc} failed: {e}")
            print_progress(i, len(steps), f"{desc} - Done")

        return self.results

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
        """Quick vulnerability scan"""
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
                            'snippet': match.group(0)[:60],
                            'fix': vuln_data['fix'],
                            'hack': vuln_data['hack']
                        })
        except Exception as e:
            logger.warning(f"Quick scan error: {e}")

    def _deep_scan(self):
        """
        Deep format-specific analysis.
        NOTE: Currently, this only extracts archive-based files (like APKs and JARs).
        Future enhancements would involve deeper analysis of the extracted contents.
        """
        suffix = self.path.suffix.lower()

        if suffix == '.apk':
            self._scan_apk()
        elif suffix in ['.jar', '.war']:
            self._scan_jar()

    def _scan_apk(self):
        """APK-specific analysis"""
        try:
            extract_dir = Config.DECOMPILED_DIR / self.path.stem

            if not extract_dir.exists():
                with zipfile.ZipFile(self.path, 'r') as zf:
                    zf.extractall(extract_dir)

            # Check native libs
            lib_dir = extract_dir / 'lib'
            if lib_dir.exists():
                libs = list(lib_dir.rglob('*.so'))
                if libs:
                    print_info(f"Found {len(libs)} native libraries")
        except Exception as e:
            logger.error(f"APK scan error: {e}")

    def _scan_jar(self):
        """JAR-specific analysis"""
        try:
            with zipfile.ZipFile(self.path, 'r') as jar:
                classes = [n for n in jar.namelist() if n.endswith('.class')]
                if classes:
                    print_info(f"Found {len(classes)} Java classes")
        except Exception as e:
            logger.error(f"JAR scan error: {e}")

    def _calculate_risk(self):
        """Calculate risk score"""
        base = 100

        for vuln in self.results['vulnerabilities']:
            if vuln['severity'] == 'critical':
                base -= 25
            elif vuln['severity'] == 'high':
                base -= 15
            elif vuln['severity'] == 'medium':
                base -= 8
            else:
                base -= 3

        self.results['score'] = max(0, base)

        if self.results['score'] >= 95:
            self.results['risk_level'] = 'excellent'
        elif self.results['score'] >= 85:
            self.results['risk_level'] = 'good'
        elif self.results['score'] >= 70:
            self.results['risk_level'] = 'low'
        elif self.results['score'] >= 50:
            self.results['risk_level'] = 'medium'
        elif self.results['score'] >= 30:
            self.results['risk_level'] = 'high'
        else:
            self.results['risk_level'] = 'critical'