from modules.utils.colors import Fore, Style

def print_banner():
    """Prints the SecureForge banner."""
    banner = f"""
{Fore.CYAN}╔{'═'*78}╗
║{Fore.YELLOW}{'SecureForge - AI-Powered Security Toolkit':^78}{Fore.CYAN}║
║{Fore.GREEN}{'A modular and extensible security scanner':^78}{Fore.CYAN}║
║{Fore.MAGENTA}{'File Analysis • Web Scanning • Network Recon • Fuzzing':^78}{Fore.CYAN}║
╚{'═'*78}╝{Style.RESET_ALL}
    """
    print(banner)
