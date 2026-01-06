import re
from collections import defaultdict
from typing import Dict
from modules.config import Config

class CodeScanner:
    """Scan code for vulnerabilities"""

    @staticmethod
    def detect_language(code: str) -> str:
        """Detect programming language"""
        patterns = {
            'java': [r'public\s+class', r'import\s+java\.'],
            'python': [r'def\s+\w+', r'import\s+\w+'],
            'javascript': [r'function\s+\w+', r'const\s+\w+'],
            'go': [r'func\s+\w+', r'package\s+main'],
            'rust': [r'fn\s+\w+', r'let\s+mut'],
            'c': [r'#include\s*<', r'int\s+main'],
        }

        scores = defaultdict(int)
        for lang, pats in patterns.items():
            for pat in pats:
                if re.search(pat, code):
                    scores[lang] += 1

        return max(scores, key=scores.get) if scores else 'unknown'

    @staticmethod
    def scan(code: str) -> Dict:
        """Scan code for vulnerabilities"""
        results = {
            'language': CodeScanner.detect_language(code),
            'lines': code.count('\n') + 1,
            'score': 100,
            'issues': []
        }

        # Scan patterns
        for vuln_type, vuln_data in Config.VULN_PATTERNS.items():
            for pattern in vuln_data['patterns']:
                for match in re.finditer(pattern, code, re.IGNORECASE):
                    line = code[:match.start()].count('\n') + 1
                    severity = vuln_data['sev']

                    results['issues'].append({
                        'type': vuln_type,
                        'severity': severity,
                        'line': line,
                        'snippet': match.group(0)[:60],
                        'fix': vuln_data['fix'],
                        'hack': vuln_data['hack']
                    })

                    # Deduct score
                    if severity == 'critical':
                        results['score'] -= 25
                    elif severity == 'high':
                        results['score'] -= 15
                    elif severity == 'medium':
                        results['score'] -= 8
                    else:
                        results['score'] -= 3

        results['score'] = max(0, results['score'])
        return results