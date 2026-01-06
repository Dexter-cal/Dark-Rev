#!/usr/bin/env python3
"""
╔═══════════════════════════════════════════════════════════════════════════╗
║              SECUREFORGE ULTIMATE v7.0 COMPLETE EDITION                   ║
║           A Comprehensive Security Scanner for Developers                 ║
║  🚀 Fuzzing Engine • Real Attack Simulation • Cross-Platform 🚀   ║
╚═══════════════════════════════════════════════════════════════════════════╝

🎯 CORE FEATURES:
✅ File Analyzer (APK, JAR, etc.)
✅ Fuzzing Engine (Bit-Flipping)
✅ Real Attack Simulation (nmap)
✅ Web Scanner (Headers, robots.txt)
✅ OS Scanner (Basic configuration checks)
✅ Code Paste Scanner
✅ Comprehensive Reporting

 📦 CROSS-PLATFORM: Windows • Linux • macOS • Termux • WSL • Docker
"""

import os
import sys
import json
import time
import argparse
import subprocess
from pathlib import Path
from colorama import Fore, Style, init
from modules.platform_info import PlatformInfo
from modules.config import Config
from modules.database import Database
from modules.utils import (print_banner, print_error, print_info,
                           print_section, print_success, print_warning)
from modules.code_scanner import CodeScanner
from modules.file_analyzer import FileAnalyzer
from modules.web_scanner import WebScanner
from modules.os_scanner import OSScanner
from modules.network_reconnaissance import NetworkReconnaissance
from modules.fuzzing_engine import FuzzingEngine
from modules.persistent_attack import PersistentAttack
from modules.ai_config import AIConfig
from modules.ai_remediation import AIRemediation


# ==================== AUTO-INSTALLER ====================
def auto_install():
    """Auto-install required packages"""
    pkgs = {'colorama': 'colorama', 'requests': 'requests'}
    for mod, pkg in pkgs.items():
        try:
            __import__(mod)
        except ImportError:
            print(f"📦 Installing {pkg}...")
            subprocess.run([sys.executable, "-m", "pip", "install", pkg, "-q"], capture_output=True, check=False)

auto_install()
init(autoreset=True)

try:
    import requests
except:
    requests = None


def full_auto_scan():
    """Scan all supported files in the current directory."""
    print_section("🚀 FULL AUTO SCAN")
    supported_files = []
    for ext_list in Config.SUPPORTED_FORMATS.values():
        for ext in ext_list:
            supported_files.extend(Path.cwd().glob(f"*{ext}"))

    if not supported_files:
        print_warning("No supported files found in the current directory.")
        return

    for i, filepath in enumerate(supported_files, 1):
        print(f"\n--- Analyzing file {i}/{len(supported_files)}: {filepath.name} ---")
        analyzer = FileAnalyzer(filepath)
        results = analyzer.analyze()
        display_analysis_summary(results)

def display_analysis_summary(results):
    """Prints a brief summary of analysis results."""
    if not results:
        return
    score = results.get('score', 'N/A')
    risk = results.get('risk_level', 'Unknown').upper()
    vuln_count = len(results.get('vulnerabilities', []))

    color = Fore.GREEN
    if risk == 'HIGH':
        color = Fore.YELLOW
    elif risk == 'CRITICAL':
        color = Fore.RED

    print(f"\n{color}Analysis Summary:{Style.RESET_ALL}")
    print(f"  Score: {score}/100")
    print(f"  Risk Level: {risk}")
    print(f"  Vulnerabilities Found: {vuln_count}")


# ==================== MAIN MENU & CLI ====================
def main_menu():
    """Main interactive menu"""
    while True:
        print_banner()
        print(f"{Fore.CYAN}1.{Style.RESET_ALL} Full Auto Scan (Current Directory)")
        print(f"{Fore.CYAN}2.{Style.RESET_ALL} Single File Analysis")
        print(f"{Fore.CYAN}3.{Style.RESET_ALL} Code Paste Scanner (with AI Remediation)")
        print(f"{Fore.CYAN}4.{Style.RESET_ALL} Web Scanner")
        print(f"{Fore.CYAN}5.{Style.RESET_ALL} OS Scanner")
        print(f"{Fore.CYAN}6.{Style.RESET_ALL} Fuzzing Engine")
        print(f"{Fore.CYAN}7.{Style.RESET_ALL} Network Reconnaissance")
        print(f"{Fore.CYAN}8.{Style.RESET_ALL} Persistent Attack Mode")
        print(f"{Fore.CYAN}9.{Style.RESET_ALL} View Statistics")
        print(f"{Fore.CYAN}10.{Style.RESET_ALL} Configure AI")
        print(f"{Fore.RED}0.{Style.RESET_ALL} Exit")

        choice = input(f"\n{Fore.GREEN}👉 Select an option: {Style.RESET_ALL}").strip()

        if choice == '1':
            full_auto_scan()
        elif choice == '2':
            filepath = input("Enter path to file: ").strip()
            target_path = Path(filepath)
            if target_path.exists():
                analyzer = FileAnalyzer(target_path)
                results = analyzer.analyze()
                display_analysis_summary(results)
            else:
                print_error(f"File not found: {filepath}")
        elif choice == '3':
            print_section("✂️ CODE PASTE SCANNER")
            print_info("Paste your code below (press Ctrl+D on a new line to finish):")
            lines = sys.stdin.readlines()
            code = "".join(lines)

            results = CodeScanner.scan(code)

            # Display formatted results
            print_section("📊 CODE SCAN RESULTS")
            print(f"Language: {results['language'].upper()}")
            print(f"Lines: {results['lines']}")
            score_color = Fore.GREEN if results['score'] > 85 else Fore.YELLOW if results['score'] > 60 else Fore.RED
            print(f"Score: {score_color}{results['score']}/100{Style.RESET_ALL}")

            if results['issues']:
                print(f"\n{Fore.RED}Found {len(results['issues'])} issues:{Style.RESET_ALL}")
                ai_remediation = AIRemediation()
                for issue in results['issues']:
                    sev_color = Fore.RED if issue['severity'] == 'critical' else Fore.YELLOW
                    print(f"  - [{sev_color}{issue['severity'].upper()}{Style.RESET_ALL}] (Line {issue['line']}): {issue['snippet']}...")
                    print(f"    {Fore.GREEN}Fix: {issue['fix']}{Style.RESET_ALL}")
                    print(f"    {Fore.MAGENTA}Hack: {issue['hack']}{Style.RESET_ALL}")

                    remediation = ai_remediation.get_remediation(issue['snippet'], issue['type'], results['language'])
                    if remediation:
                        print(f"    {Fore.CYAN}AI Explanation: {remediation['explanation']}{Style.RESET_ALL}")
                        print(f"    {Fore.GREEN}AI Fix:{Style.RESET_ALL}\n{remediation['fix']}")
                        db = Database()
                        db.save_ai_remediation(issue['type'], results['language'])
                        print_success("AI remediation event logged to database.")
        elif choice == '4':
            url = input("Enter URL to scan: ").strip()
            if url:
                web_scanner = WebScanner(url)
                results = web_scanner.scan()
                if results:
                    db = Database()
                    db.save_web_scan(results)
                    print_success("Web scan results saved to database.")
            else:
                print_error("URL cannot be empty.")
        elif choice == '5':
            os_scanner = OSScanner()
            results = os_scanner.scan()
            if results:
                db = Database()
                db.save_os_scan(results)
                print_success("OS scan results saved to database.")
        elif choice == '6':
            filepath = input("Enter path to file for fuzzing: ").strip()
            target_path = Path(filepath)
            if target_path.exists():
                iterations = input("Enter number of iterations (default 1000): ").strip()
                try:
                    iterations = int(iterations) if iterations else 1000
                    fuzzer = FuzzingEngine(target_path, iterations)
                    fuzzer.start()
                except ValueError:
                    print_error("Invalid number of iterations.")
            else:
                print_error(f"File not found: {filepath}")
        elif choice == '7':
            target = input("Enter a hostname or IP address for reconnaissance: ").strip()
            if target:
                recon_engine = NetworkReconnaissance(target)
                recon_engine.launch_attacks()
            else:
                print_error("Target cannot be empty.")
        elif choice == '8':
            target = input("Enter a network target (hostname or IP): ").strip()
            file_target_str = input("Enter a file path for fuzzing (optional): ").strip()

            if target:
                file_target = Path(file_target_str) if file_target_str else None
                if file_target and not file_target.exists():
                    print_error(f"File not found: {file_target_str}")
                else:
                    persistent_attack = PersistentAttack(target, file_target)
                    persistent_attack.start()
            else:
                print_error("Network target cannot be empty.")

        elif choice == '9':
            db = Database()
            stats = db.get_statistics()
            print_section("📊 STATISTICS")
            for key, value in stats.items():
                print(f"{key.replace('_', ' ').title()}: {value}")
        elif choice == '10':
            ai_config = AIConfig()
            ai_config.configure_keys()
        elif choice == '0':
            print_info("Exiting SecureForge. Stay safe!")
            break
        else:
            print_error("Invalid option. Please try again.")

        input("\nPress Enter to continue...")

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description="SecureForge Ultimate Security Scanner")
    parser.add_argument("-f", "--file", help="Path to a single file to analyze.")
    parser.add_argument("-u", "--url", help="URL of a website to scan.")
    parser.add_argument("--os-scan", action="store_true", help="Run a basic security scan on the host OS.")
    parser.add_argument("--recon", help="Run a network reconnaissance scan on the specified target (hostname or IP).")
    parser.add_argument("--fuzz", help="Run the fuzzing engine on the specified file.")
    parser.add_argument("--persistent-attack", nargs='+', help="Run a persistent attack. Requires a network target and an optional file target.")

    args = parser.parse_args()

    if args.fuzz:
        target_path = Path(args.fuzz)
        if not target_path.exists():
            print_error(f"File not found: {args.fuzz}")
            sys.exit(1)
        fuzzer = FuzzingEngine(target_path)
        fuzzer.start()
    elif args.file:
        target_path = Path(args.file)
        if not target_path.exists():
            print_error(f"File not found: {args.file}")
            sys.exit(1)

        analyzer = FileAnalyzer(target_path)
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
