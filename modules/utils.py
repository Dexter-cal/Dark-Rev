from colorama import Fore, Back, Style
from modules.config import Config

def print_banner(): print(Config.BANNER)
def print_success(msg): print(f"{Fore.GREEN}✅ {msg}{Style.RESET_ALL}")
def print_error(msg): print(f"{Fore.RED}❌ {msg}{Style.RESET_ALL}")
def print_warning(msg): print(f"{Fore.YELLOW}⚠️  {msg}{Style.RESET_ALL}")
def print_info(msg): print(f"{Fore.CYAN}ℹ️  {msg}{Style.RESET_ALL}")
def print_critical(msg): print(f"{Fore.RED}{Back.WHITE}🔥 {msg}{Style.RESET_ALL}")

def print_section(title):
    print(f"\n{Fore.MAGENTA}{'═'*80}{Style.RESET_ALL}")
    print(f"{Fore.MAGENTA}{title.center(80)}{Style.RESET_ALL}")
    print(f"{Fore.MAGENTA}{'═'*80}{Style.RESET_ALL}\n")

def print_progress(current, total, msg=""):
    """Show progress bar"""
    bar_len = 40
    filled = int(bar_len * current / total)
    bar = '█' * filled + '░' * (bar_len - filled)
    percent = int(100 * current / total)
    print(f"\r{Fore.CYAN}[{bar}] {percent}% {msg}{Style.RESET_ALL}", end='')
    if current >= total:
        print()