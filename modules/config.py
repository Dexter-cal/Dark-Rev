from pathlib import Path
import os
import json
from colorama import Fore, Style
from modules.platform_info import PlatformInfo

class Config:
    """Global configuration"""

    VERSION = "7.0.0"
    PLATFORM = PlatformInfo.detect()

    # Smart directory selection
    if PLATFORM['is_termux']:
        BASE_DIR = Path.home() / "storage" / "shared" / ".secureforge"
    elif PLATFORM['os'] == 'windows':
        BASE_DIR = Path(os.environ.get('LOCALAPPDATA', Path.home())) / "SecureForge"
    else:
        BASE_DIR = Path.home() / ".secureforge"

    # All directories
    WORK_DIR = BASE_DIR
    INPUT_DIR = WORK_DIR / "input"
    OUTPUT_DIR = WORK_DIR / "output"
    REPORTS_DIR = WORK_DIR / "reports"
    DECOMPILED_DIR = WORK_DIR / "decompiled"
    BACKUP_DIR = WORK_DIR / "backup"
    LOGS_DIR = WORK_DIR / "logs"
    QUARANTINE_DIR = WORK_DIR / "quarantine"
    PATCHES_DIR = WORK_DIR / "patches"
    ATTACK_LOGS_DIR = WORK_DIR / "attack_logs"
    ML_MODELS_DIR = WORK_DIR / "ml_models"
    DB_DIR = WORK_DIR / "database"

    BANNER = f"""
{Fore.CYAN}╔{'═'*78}╗
║{Fore.YELLOW}{'SECUREFORGE ULTIMATE v' + VERSION + ' COMPLETE':^78}{Fore.CYAN}║
║{Fore.GREEN}{'🚀 AI Remediation • Fuzzing Engine • Modular Architecture 🚀':^78}{Fore.CYAN}║
║{Fore.MAGENTA}{'An AI-Powered, Modular Security Scanner for Developers':^78}{Fore.CYAN}║
╚{'═'*78}╝{Style.RESET_ALL}
{Fore.YELLOW}Platform: {PLATFORM['os'].upper()} ({PLATFORM['arch']}){Style.RESET_ALL}
{Fore.CYAN}Workspace: {WORK_DIR}{Style.RESET_ALL}
    """

    # Supported formats
    SUPPORTED_FORMATS = {
        'mobile': ['.apk', '.ipa', '.aab', '.xapk', '.apks'],
        'executable': ['.exe', '.dll', '.so', '.dylib', '.bin', '.out'],
        'java': ['.jar', '.war', '.ear', '.class'],
        'archive': ['.zip', '.tar', '.gz', '.bz2', '.7z', '.rar'],
        'web': ['.js', '.html', '.php', '.asp', '.jsp', '.wasm'],
        'source': ['.py', '.java', '.cpp', '.c', '.go', '.rs'],
        'config': ['.yaml', '.yml', '.json', '.xml', '.ini'],
        'blockchain': ['.sol', '.vy'],
        'database': ['.db', '.sqlite', '.sql'],
    }

    ALL_EXTENSIONS = [ext for exts in SUPPORTED_FORMATS.values() for ext in exts]

    # Vulnerability patterns - COMPREHENSIVE
    VULN_PATTERNS = {
        'sql_injection': {
            'sev': 'critical', 'cwe': 'CWE-89',
            'desc': 'SQL Injection',
            'fix': 'Use parameterized queries (Prepared Statements) to prevent injection.',
            'hack': "A black hat can use crafted inputs like `' OR '1'='1'` to bypass logins or extract sensitive data from the database.",
            'patterns': [r'execSQL\s*\(\s*["\'].*\+', r'rawQuery\s*\(\s*["\'].*\+', r'SELECT.*FROM.*WHERE.*[\+\$]', r'query\s*\+\s*["\']']
        },
        'command_injection': {
            'sev': 'critical', 'cwe': 'CWE-78',
            'desc': 'Command Injection',
            'fix': 'Avoid using shell commands directly. Use platform-specific APIs if available.',
            'hack': "An attacker can inject OS commands like `; rm -rf /` to delete files or execute arbitrary code on the server.",
            'patterns': [r'Runtime\.getRuntime\(\)\.exec\(', r'ProcessBuilder\s*\(', r'os\.system\(', r'subprocess\.', r'eval\s*\(', r'exec\s*\(']
        },
        'xss': {
            'sev': 'high', 'cwe': 'CWE-79',
            'desc': 'Cross-Site Scripting (XSS)',
            'fix': 'Sanitize and escape user-provided data before rendering it in a web page.',
            'hack': "An attacker can inject malicious scripts into web pages viewed by other users, stealing cookies or session tokens.",
            'patterns': [r'innerHTML\s*=', r'document\.write\(', r'dangerouslySetInnerHTML']
        },
        'hardcoded_secrets': {
            'sev': 'critical', 'cwe': 'CWE-798',
            'desc': 'Hardcoded Secrets',
            'fix': 'Store secrets in environment variables, a secrets management service, or an encrypted configuration file.',
            'hack': "A black hat can decompile the application, extract hardcoded API keys or passwords, and gain unauthorized access to services.",
            'patterns': [r'(api[_-]?key|apikey)\s*[:=]\s*["\'][^"\']{20,}["\']', r'(password|passwd|pwd)\s*[:=]\s*["\'][^"\']+["\']', r'sk-[a-zA-Z0-9]{48,}', r'ghp_[a-zA-Z0-9]{36}', r'AKIA[0-9A-Z]{16}']
        },
        'weak_crypto': {
            'sev': 'high', 'cwe': 'CWE-327',
            'desc': 'Use of a Broken or Risky Cryptographic Algorithm',
            'fix': 'Use strong, modern cryptographic algorithms like AES-256-GCM. Avoid DES, RC4, MD5, and SHA1.',
            'hack': "An attacker can break the weak encryption to decrypt sensitive data, such as passwords or personal information.",
            'patterns': [r'(DES|RC4|MD5|SHA1)\s*[(\.]', r'Cipher\.getInstance\s*\(\s*["\']DES', r'Random\(\)']
        },
        'cleartext_traffic': {
            'sev': 'high', 'cwe': 'CWE-319',
            'desc': 'Cleartext Transmission of Sensitive Information',
            'fix': 'Always use HTTPS (TLS) to encrypt network traffic. Implement certificate pinning for mobile applications.',
            'hack': "A black hat can intercept network traffic (Man-in-the-Middle attack) and read sensitive data sent in cleartext.",
            'patterns': [r'http://(?!localhost|127\.0\.0\.1)', r'usesCleartextTraffic\s*=\s*true']
        },
        'insecure_storage': {
            'sev': 'medium', 'cwe': 'CWE-922',
            'desc': 'Insecure Storage of Sensitive Information',
            'fix': 'Encrypt sensitive data before storing it on the device. Use the Android Keystore or iOS Keychain.',
            'hack': "An attacker with physical access to a device or root privileges can steal sensitive data stored insecurely.",
            'patterns': [r'MODE_WORLD_READABLE|MODE_WORLD_WRITABLE', r'SharedPreferences.*password']
        },
        'auth_bypass': {
            'sev': 'critical', 'cwe': 'CWE-287',
            'desc': 'Authentication Bypass',
            'fix': 'Implement robust authentication and authorization checks on the server-side.',
            'hack': "An attacker could exploit logical flaws to bypass login screens or gain administrative privileges without valid credentials.",
            'patterns': [r'if.*password.*==\s*["\']', r'auth\s*=\s*(true|false)']
        }
    }

    # Initialize directories
    for d in [WORK_DIR, INPUT_DIR, OUTPUT_DIR, REPORTS_DIR, DECOMPILED_DIR,
              BACKUP_DIR, LOGS_DIR, QUARANTINE_DIR, PATCHES_DIR,
              ATTACK_LOGS_DIR, ML_MODELS_DIR, DB_DIR]:
        d.mkdir(parents=True, exist_ok=True)

    # Score-based output folders
    for score_range in [(0,30), (30,50), (50,70), (70,85), (85,95), (95,101)]:
        (OUTPUT_DIR / f"{score_range[0]:02d}_{score_range[1]:02d}").mkdir(exist_ok=True)

    # Database
    DB_PATH = DB_DIR / "secureforge.db"

    # AI
    GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent"

    # Load user config
    CONFIG_FILE = WORK_DIR / "config.json"
    if CONFIG_FILE.exists():
        with open(CONFIG_FILE, 'r') as f:
            USER_CONFIG = json.load(f)
    else:
        USER_CONFIG = {}
