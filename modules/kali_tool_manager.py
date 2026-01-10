import subprocess
from pathlib import Path
from modules.config import Config
from modules.utils.helpers import print_info, print_error, print_success

class KaliToolManager:
    """Manages the discovery, download, and installation of new security tools."""

    def __init__(self):
        self.tools_dir = Config.WORK_DIR / "acquired_tools"
        self.tools_dir.mkdir(exist_ok=True)
        self.trusted_repositories = {
            "subfinder": "https://github.com/projectdiscovery/subfinder.git",
            "nmap": "https://github.com/nmap/nmap.git",
            # Add other trusted tools here
        }

    def acquire_tool(self, tool_name: str) -> Path:
        """
        Acquires a tool from the trusted repository list.

        Args:
            tool_name (str): The name of the tool to acquire.

        Returns:
            Path: The path to the tool, or None if it failed.
        """
        if tool_name not in self.trusted_repositories:
            print_error(f"Tool '{tool_name}' is not in the trusted repository list.")
            return None

        git_url = self.trusted_repositories[tool_name]
        return self.acquire_from_git(git_url)

    def acquire_from_git(self, git_url: str) -> Path:
        """
        Clones a tool from a Git repository.

        Args:
            git_url (str): The URL of the Git repository to clone.

        Returns:
            Path: The path to the cloned repository, or None if it failed.
        """
        try:
            repo_name = git_url.split('/')[-1].replace('.git', '')
            tool_path = self.tools_dir / repo_name

            if tool_path.exists():
                print_info(f"Tool '{repo_name}' already exists. Skipping download.")
                return tool_path

            print_info(f"Acquiring '{repo_name}' from {git_url}...")

            result = subprocess.run(
                ["git", "clone", git_url, str(tool_path)],
                capture_output=True,
                text=True
            )

            if result.returncode == 0:
                print_success(f"Successfully cloned '{repo_name}' to {tool_path}")
                return tool_path
            else:
                print_error(f"Failed to clone repository: {result.stderr}")
                return None

        except Exception as e:
            print_error(f"An error occurred while acquiring from Git: {e}")
            return None

    def tool_exists(self, tool_name: str) -> bool:
        """
        Checks if a tool exists in the acquired_tools directory.

        Args:
            tool_name (str): The name of the tool.

        Returns:
            bool: True if the tool exists, False otherwise.
        """
        return (self.tools_dir / tool_name).exists()
