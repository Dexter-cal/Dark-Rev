from modules.utils.colors import Fore, Style
from modules.utils.logging_queue import logging_queue

def print_success(msg):
    logging_queue.log(f"{Fore.GREEN}✅ {msg}{Style.RESET_ALL}")

def print_error(msg):
    logging_queue.log(f"{Fore.RED}❌ {msg}{Style.RESET_ALL}")

def print_warning(msg):
    logging_queue.log(f"{Fore.YELLOW}⚠️  {msg}{Style.RESET_ALL}")

def print_info(msg):
    logging_queue.log(f"{Fore.CYAN}ℹ️  {msg}{Style.RESET_ALL}")

def print_critical(msg):
    logging_queue.log(f"{Fore.RED}{Style.BRIGHT}🔥 CRITICAL: {msg}{Style.RESET_ALL}")

def print_progress(current, total, msg=""):
    """Show progress bar"""
    bar_len = 40
    filled = int(bar_len * current / total)
    bar = '█' * filled + '░' * (bar_len - filled)
    percent = int(100 * current / total)
    logging_queue.log(f"\r{Fore.CYAN}[{bar}] {percent}% {msg}{Style.RESET_ALL}")

def print_section(title):
    logging_queue.log(f"\n{Fore.MAGENTA}{'═'*80}{Style.RESET_ALL}")
    logging_queue.log(f"{Fore.MAGENTA}{title.center(80)}{Style.RESET_ALL}")
    logging_queue.log(f"{Fore.MAGENTA}{'═'*80}{Style.RESET_ALL}\n")
