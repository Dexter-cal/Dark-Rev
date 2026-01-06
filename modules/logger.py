import threading
from datetime import datetime
from modules.config import Config

class Logger:
    """Thread-safe logger"""

    def __init__(self, name="secureforge"):
        self.name = name
        self.log_file = Config.LOGS_DIR / f"{name}_{datetime.now().strftime('%Y%m%d')}.log"
        self.lock = threading.Lock()

    def log(self, level, msg):
        with self.lock:
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            entry = f"[{timestamp}] [{level}] {msg}\n"
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write(entry)

    def info(self, msg): self.log('INFO', msg)
    def warning(self, msg): self.log('WARN', msg)
    def error(self, msg): self.log('ERROR', msg)
    def critical(self, msg): self.log('CRITICAL', msg)