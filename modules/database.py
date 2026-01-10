import sqlite3
import json
from datetime import datetime
from typing import Dict
from modules.config import Config

class Database:
    """SQLite database for storing results"""

    def __init__(self):
        self.conn = sqlite3.connect(Config.DB_PATH, check_same_thread=False)
        self.setup_tables()

    def setup_tables(self):
        """Create database tables"""
        cursor = self.conn.cursor()

        # Analysis results table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT,
                filepath TEXT,
                file_hash TEXT,
                score INTEGER,
                risk_level TEXT,
                timestamp TEXT,
                vulnerabilities_count INTEGER,
                file_size INTEGER
            )
        ''')

        # Vulnerabilities table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS vulnerabilities (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                analysis_id INTEGER,
                type TEXT,
                severity TEXT,
                title TEXT,
                description TEXT,
                fix TEXT,
                FOREIGN KEY (analysis_id) REFERENCES analyses(id)
            )
        ''')

        # Attack logs table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS attacks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                target TEXT,
                attack_type TEXT,
                total_attempts INTEGER,
                successful_exploits INTEGER,
                timestamp TEXT,
                duration_seconds INTEGER
            )
        ''')

        # Web scan results table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS web_scans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT,
                timestamp TEXT,
                missing_headers TEXT,
                has_robots_txt INTEGER,
                html_issues_count INTEGER
            )
        ''')

        # OS scan results table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS os_scans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                os_type TEXT,
                timestamp TEXT,
                issues_count INTEGER
            )
        ''')

        # AI Remediation log table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS ai_remediations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vuln_type TEXT,
                language TEXT,
                timestamp TEXT
            )
        ''')

        # AI Knowledge Base table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS ai_knowledge (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT,
                data TEXT,
                success INTEGER,
                timestamp TEXT
            )
        ''')

        self.conn.commit()

    def save_analysis(self, results: Dict) -> int:
        """Save analysis to database"""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO analyses (filename, filepath, file_hash, score, risk_level,
                                timestamp, vulnerabilities_count, file_size)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            results['file_info']['name'],
            str(results.get('filepath', '')),
            results['file_info'].get('sha256', ''),
            results['score'],
            results['risk_level'],
            datetime.now().isoformat(),
            len(results.get('vulnerabilities', [])),
            results['file_info'].get('size', 0)
        ))

        analysis_id = cursor.lastrowid

        # Save vulnerabilities
        for vuln in results.get('vulnerabilities', []):
            cursor.execute('''
                INSERT INTO vulnerabilities (analysis_id, type, severity, title, description, fix)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                analysis_id,
                vuln.get('type', ''),
                vuln.get('severity', ''),
                vuln.get('title', ''),
                vuln.get('description', ''),
                vuln.get('fix', '')
            ))

        self.conn.commit()
        return analysis_id

    def get_statistics(self) -> Dict:
        """Get overall statistics"""
        cursor = self.conn.cursor()

        cursor.execute('SELECT COUNT(*) FROM analyses')
        total_analyses = cursor.fetchone()[0]

        cursor.execute('SELECT AVG(score) FROM analyses')
        avg_score = cursor.fetchone()[0] or 0

        cursor.execute('SELECT COUNT(*) FROM vulnerabilities')
        total_vulns = cursor.fetchone()[0]

        cursor.execute('SELECT COUNT(*) FROM attacks')
        total_attacks = cursor.fetchone()[0]

        return {
            'total_analyses': total_analyses,
            'average_score': round(avg_score, 2),
            'total_vulnerabilities': total_vulns,
            'total_attacks': total_attacks
        }

    def save_web_scan(self, results: Dict):
        """Save web scan results to the database."""
        cursor = self.conn.cursor()
        missing_headers = [h for h, d in results['security_headers'].items() if not d['present']]
        cursor.execute('''
            INSERT INTO web_scans (url, timestamp, missing_headers, has_robots_txt, html_issues_count)
            VALUES (?, ?, ?, ?, ?)
        ''', (
            results['url'],
            datetime.now().isoformat(),
            json.dumps(missing_headers),
            1 if results['robots_txt'] else 0,
            len(results['html_issues'])
        ))
        self.conn.commit()

    def save_os_scan(self, results: Dict):
        """Save OS scan results to the database."""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO os_scans (os_type, timestamp, issues_count)
            VALUES (?, ?, ?)
        ''', (
            results['os'],
            datetime.now().isoformat(),
            len(results['security_issues'])
        ))
        self.conn.commit()

    def save_ai_remediation(self, vuln_type: str, language: str):
        """Log an AI remediation event."""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO ai_remediations (vuln_type, language, timestamp)
            VALUES (?, ?, ?)
        ''', (
            vuln_type,
            language,
            datetime.now().isoformat()
        ))
        self.conn.commit()