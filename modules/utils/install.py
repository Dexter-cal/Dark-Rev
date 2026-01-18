import subprocess
import sys

def auto_install_dependencies():
    """
    Installs dependencies from requirements.txt.
    """
    print("📦 Checking and installing dependencies...")
    try:
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "--upgrade", "--force-reinstall", "-r", "requirements.txt", "-q"],
            capture_output=True,
            check=True
        )
        print("✅ Dependencies are up to date.")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing dependencies: {e.stderr.decode()}")
    except FileNotFoundError:
        print("❌ requirements.txt not found. Cannot install dependencies.")
