from pathlib import Path
import platform
import shutil
import os
import subprocess

class PlatformInfo:
    """Detect platform and capabilities"""

    @staticmethod
    def detect():
        system = platform.system().lower()
        return {
            'os': system,
            'arch': platform.machine().lower(),
            'is_termux': Path('/data/data/com.termux').exists(),
            'is_wsl': 'microsoft' in platform.uname().release.lower(),
            'is_docker': Path('/.dockerenv').exists(),
            'python_version': platform.python_version(),
            'can_root': os.geteuid() == 0 if hasattr(os, 'geteuid') else False,
            'has_adb': shutil.which('adb') is not None,
            'has_frida': shutil.which('frida') is not None,
            'has_apktool': shutil.which('apktool') is not None,
            'has_java': shutil.which('java') is not None,
            'has_docker': shutil.which('docker') is not None,
            'has_git': shutil.which('git') is not None,
        }

    @staticmethod
    def install_tools():
        """Auto-install platform tools"""
        info = PlatformInfo.detect()

        if info['is_termux']:
            print_info("📱 Termux: Installing tools...")
            tools = ['openjdk-17', 'apktool', 'python', 'git', 'wget', 'curl', 'nmap']
            subprocess.run(['pkg', 'install'] + tools + ['-y'],
                         capture_output=True, check=False)

        elif info['os'] == 'linux':
            if shutil.which('apt-get'):
                print_info("🐧 Linux: Tools available via apt")