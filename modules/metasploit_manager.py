import subprocess
from modules.utils.helpers import print_info, print_error, print_success

class MetasploitManager:
    """Manages interaction with the Metasploit Framework via msfconsole."""

    def __init__(self):
        # We will interact directly with msfconsole
        pass

    def search_for_exploits(self, keyword: str) -> list:
        """
        Searches for Metasploit exploits related to a keyword using msfconsole.

        Args:
            keyword (str): The keyword to search for (e.g., a CVE or software name).

        Returns:
            list: A list of potential exploit modules.
        """
        print_info(f"Searching for Metasploit exploits related to: {keyword}")

        # The command to run in msfconsole
        msf_command = f"search {keyword}"

        try:
            # We use a script file to pass commands to msfconsole
            with open("msf_script.rc", "w") as f:
                f.write(msf_command + "\n")
                f.write("exit\n")

            # Execute msfconsole with the script
            result = subprocess.run(
                ["msfconsole", "-r", "msf_script.rc"],
                capture_output=True,
                text=True,
                timeout=300 # 5-minute timeout
            )

            if result.returncode == 0:
                print_success("Metasploit search completed.")
                return self._parse_msf_output(result.stdout)
            else:
                print_error(f"Metasploit command failed: {result.stderr}")
                return []

        except FileNotFoundError:
            print_error("msfconsole not found. Please ensure Metasploit is installed and in your PATH.")
            return []
        except Exception as e:
            print_error(f"An error occurred while running Metasploit: {e}")
            return []

    def _parse_msf_output(self, output: str) -> list:
        """Parses the output of the msfconsole search command."""
        exploits = []
        for line in output.splitlines():
            if "exploit/" in line:
                parts = line.split()
                if len(parts) > 1 and "exploit/" in parts[1]:
                    exploits.append(parts[1])
        return exploits
