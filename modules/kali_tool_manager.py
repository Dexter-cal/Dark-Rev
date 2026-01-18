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
        self.docker_image_name = "secureforge-tools"
        self._build_docker_image()

    def _build_docker_image(self):
        """Builds the Docker image for the tool builder."""
        print_info("Building tool builder Docker image...")
        try:
            result = subprocess.run(
                ["docker", "build", "-t", self.docker_image_name, "."],
                capture_output=True,
                text=True
            )
            if result.returncode == 0:
                print_success("Tool builder Docker image built successfully.")
            else:
                print_error(f"Failed to build Docker image: {result.stderr}")
        except Exception as e:
            print_error(f"An error occurred while building the Docker image: {e}")

    def acquire_tool(self, tool_name: str) -> Path:
        """
        Acquires and builds a tool from the trusted repository list.

        Args:
            tool_name (str): The name of the tool to acquire.

        Returns:
            Path: The path to the tool, or None if it failed.
        """
        if tool_name not in self.trusted_repositories:
            print_error(f"Tool '{tool_name}' is not in the trusted repository list.")
            return None

        git_url = self.trusted_repositories[tool_name]
        tool_path = self.acquire_from_git(git_url)

        if tool_path:
            self.build_tool(tool_name, tool_path)

        return tool_path

    def acquire_from_git(self, git_url: str) -> Path:
        # ... (implementation as before)
        pass

    def build_tool(self, tool_name: str, tool_path: Path):
        """
        Builds a tool inside the Docker container.

        Args:
            tool_name (str): The name of the tool to build.
            tool_path (Path): The path to the tool's source code.
        """
        print_info(f"Building tool: {tool_name}")

        build_command = ""
        if tool_name == "subfinder":
            build_command = "go build -v -o subfinder ./cmd/subfinder"
        elif tool_name == "nmap":
            build_command = "./configure && make"
        else:
            print_error(f"No build instructions for tool: {tool_name}")
            return

        try:
            docker_command = [
                "docker", "run", "--rm",
                "-v", f"{tool_path}:/tools/{tool_name}",
                self.docker_image_name,
                "sh", "-c", f"cd /tools/{tool_name} && {build_command}"
            ]

            result = subprocess.run(docker_command, capture_output=True, text=True)

            if result.returncode == 0:
                print_success(f"Tool '{tool_name}' built successfully.")
            else:
                print_error(f"Failed to build tool '{tool_name}': {result.stderr}")

        except Exception as e:
            print_error(f"An error occurred while building tool '{tool_name}': {e}")

    def tool_exists(self, tool_name: str) -> bool:
        # ... (implementation as before)
        pass
