import subprocess
import shutil
from modules.utils.helpers import print_info, print_error, print_success, print_critical

class SafeCommandExecutor:
    """
    Executes shell commands in a sandboxed environment.
    """

    def __init__(self):
        self.docker_available = shutil.which('docker') is not None
        if not self.docker_available:
            print_critical("Docker not found. The SafeCommandExecutor will not be able to run commands.")

    def execute(self, command: str, working_dir: str = None) -> str:
        """
        Executes a command in a sandboxed environment.

        Args:
            command (str): The command to execute.
            working_dir (str): The directory to execute the command in, which will be mounted into the container.

        Returns:
            str: The combined stdout and stderr of the command.
        """
        if not self.docker_available:
            return "Error: Docker is not available. Cannot execute command in a sandboxed environment."

        print_info(f"Executing command in sandbox: '{command}'")

        if not working_dir:
            print_error("Cannot execute with Docker without a working directory to mount.")
            return "Error: A working directory is required for sandboxed execution."

        try:
            # Use a minimal image like alpine.
            # Mount the working directory to /scan_target in the container.
            docker_command = [
                "docker", "run", "--rm",
                "-v", f"{working_dir}:/scan_target",
                "alpine:latest",
                "sh", "-c", f"cd /scan_target && {command}"
            ]

            process = subprocess.Popen(
                docker_command,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            stdout, stderr = process.communicate(timeout=600) # 10-minute timeout for containerized commands

            if process.returncode == 0:
                print_success("Command executed successfully in sandbox.")
                return stdout
            else:
                print_error(f"Sandboxed command failed with return code {process.returncode}")
                return f"Error:\n{stderr}\nOutput:\n{stdout}"

        except subprocess.TimeoutExpired:
            print_error("Sandboxed command timed out.")
            return "Error: Command execution timed out after 600 seconds."
        except Exception as e:
            print_error(f"An error occurred during sandboxed execution: {e}")
            return f"Error: {e}"
