#!/usr/bin/env python3
"""
SecureForge Ultimate - Main Entry Point
"""
# Install dependencies first
from modules.utils.install import auto_install_dependencies
auto_install_dependencies()

import argparse
import sys
from pathlib import Path

# Assuming all modules are in the 'modules' directory and structured correctly.
from modules.utils.banner import print_banner
from modules.utils.colors import Fore, Style
from modules.utils.helpers import print_error, print_info, print_success, print_warning
from modules.secure_vault import SecureVault
from modules.file_analyzer import FileAnalyzer
from modules.web_scanner import WebScanner
from modules.network_recon import NetworkReconnaissance
from modules.os_scanner import OSScanner
from modules.fuzzing_engine import FuzzingEngine
from modules.persistent_attack import PersistentAttack
from modules.mastermind_ai import MastermindAI


def display_analysis_summary(results):
    """Helper function to display a summary of analysis results."""
    if not results:
        print_error("Analysis returned no results.")
        return

    score = results.get('score', 'N/A')
    risk = results.get('risk_level', 'Unknown').upper()

    color = Fore.GREEN if score >= 85 else Fore.YELLOW if score >= 70 else Fore.RED
    print(f"\n{color}Score: {score}/100 | Risk: {risk}{Style.RESET_ALL}")

    vulns = results.get('vulnerabilities', [])
    if vulns:
        print(f"{Fore.RED}Found {len(vulns)} vulnerabilities:{Style.RESET_ALL}")
        for vuln in vulns[:5]:  # Display top 5 for brevity
            print(f"  • [{vuln.get('severity', 'N/A').upper()}] {vuln.get('title', 'N/A')}")
    else:
        print_success("No vulnerabilities found in this scan.")

def chat_with_mastermind():
    """Interactive chat session with Mastermind AI."""
    print_banner()
    print_info("🤖 Starting interactive session with Mastermind AI...")
    print_warning("Type 'exit' or 'quit' to end the session.")

    vault = SecureVault()
    mastermind = MastermindAI(vault)

    while True:
        prompt = input(f"{Fore.GREEN}You: {Style.RESET_ALL}")
        if prompt.lower() in ['exit', 'quit']:
            print_info("Ending session with Mastermind AI.")
            break

        if not prompt.strip():
            continue

        print_info("Mastermind is thinking...")
        response = mastermind.ask(prompt)
        print(f"{Fore.CYAN}Mastermind: {Style.RESET_ALL}{response}")

def main_menu():
    """Displays the main interactive menu for SecureForge."""

    # Initialize components that might be used across multiple menu items
    vault = SecureVault()
    mastermind = MastermindAI(vault)

    while True:
        print_banner()
        print(f"{Fore.CYAN}╔{'═'*78}╗{Style.RESET_ALL}")
        print(f"{Fore.CYAN}║{'MAIN MENU':^78}║{Style.RESET_ALL}")
        print(f"{Fore.CYAN}╚{'═'*78}╝{Style.RESET_ALL}\n")

        menu_options = {
            "1": "Single File Analysis",
            "2": "Web Application Scan",
            "3": "Host OS Security Scan",
            "4": "Network Reconnaissance",
            "5": "Fuzzing Engine",
            "6": "Persistent Attack Simulation",
            "7": "Chat with Mastermind AI",
            "0": "Exit"
        }

        for key, value in menu_options.items():
            print(f"{Fore.GREEN}{key}.{Style.RESET_ALL} {value}")

        choice = input(f"\n{Fore.GREEN}👉 Select an option: {Style.RESET_ALL}").strip()

        if choice == '1':
            f_path = input("Enter file path: ")
            analyzer = FileAnalyzer(Path(f_path), mastermind)
            results = analyzer.analyze()
            display_analysis_summary(results)
        elif choice == '2':
            url = input("Enter URL to scan: ")
            scanner = WebScanner(url)
            scanner.scan()
        elif choice == '3':
            scanner = OSScanner()
            scanner.scan()
        elif choice == '4':
            target = input("Enter target (hostname or IP): ")
            recon = NetworkReconnaissance(target)
            recon.launch_attacks()
        elif choice == '5':
            f_path = input("Enter file path to fuzz: ")
            target_cmd = input("Enter target command (use '{fuzzed_file}' for placeholder): ")
            fuzzer = FuzzingEngine(Path(f_path))
            fuzzer.start(target_cmd)
        elif choice == '6':
            net_target = input("Enter network target: ")
            file_target_path = input("Enter file target (optional): ")
            file_target = Path(file_target_path) if file_target_path else None
            attack = PersistentAttack(net_target, file_target)
            attack.start()
        elif choice == '7':
            chat_with_mastermind()
        elif choice == '0':
            print_success("Exiting SecureForge. Stay secure!")
            break
        else:
            print_error("Invalid option. Please try again.")

        input("\nPress Enter to continue...")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description="SecureForge - AI-Powered Security Toolkit")
    parser.add_argument("--gui", action="store_true", help="Launch the graphical user interface.")
    parser.add_argument("-f", "--file", help="Path to a single file to analyze.")
    parser.add_argument("-u", "--url", help="URL of a website to scan.")
    parser.add_argument("--os-scan", action="store_true", help="Run a basic security scan on the host OS.")
    parser.add_argument("--recon", help="Run a network reconnaissance scan on the specified target (hostname or IP).")
    parser.add_argument("--fuzz", nargs=2, metavar=('FILE', 'CMD'), help="Run the fuzzing engine on a file with a target command.")
    parser.add_argument("--persistent-attack", nargs='+', help="Run a persistent attack. Requires a network target and an optional file target.")

    args = parser.parse_args()

    if args.gui:
        try:
            from ui.app import MainApp
            app = MainApp()
            app.mainloop()
        except ImportError as e:
            print_error(f"GUI dependencies are not installed. Please run: pip install -r requirements.txt. Error: {e}")
        except Exception as e:
            print_error(f"Failed to launch GUI: {e}")
        sys.exit()

    # CLI mode logic
    if args.fuzz:
        target_path = Path(args.fuzz[0])
        target_cmd = args.fuzz[1]
        if not target_path.exists():
            print_error(f"File not found: {target_path}")
            sys.exit(1)
        fuzzer = FuzzingEngine(target_path)
        fuzzer.start(target_cmd)
    elif args.file:
        target_path = Path(args.file)
        if not target_path.exists():
            print_error(f"File not found: {args.file}")
            sys.exit(1)

        vault = SecureVault()
        mastermind = MastermindAI(vault)
        analyzer = FileAnalyzer(target_path, mastermind)
        results = analyzer.analyze()
        display_analysis_summary(results)
    elif args.url:
        web_scanner = WebScanner(args.url)
        web_scanner.scan()
    elif args.recon:
        recon_engine = NetworkReconnaissance(args.recon)
        recon_engine.launch_attacks()
    elif args.persistent_attack:
        if len(args.persistent_attack) > 0:
            network_target = args.persistent_attack[0]
            file_target = Path(args.persistent_attack[1]) if len(args.persistent_attack) > 1 else None

            if file_target and not file_target.exists():
                print_error(f"File not found: {file_target}")
                sys.exit(1)

            persistent_attack = PersistentAttack(network_target, file_target)
            persistent_attack.start()
        else:
            print_error("Persistent attack requires a network target.")
    elif args.os_scan:
        os_scanner = OSScanner()
        os_scanner.scan()
    else:
        main_menu()

if __name__ == "__main__":
    main()
