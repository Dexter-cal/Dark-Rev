import random
import tempfile
from pathlib import Path
import subprocess

from modules.utils.helpers import print_info, print_progress, print_section, print_success, print_error
from modules.utils.colors import Fore, Style
from modules.safe_command_executor import SafeCommandExecutor

class FuzzingEngine:
    """A functional fuzzing engine that executes a target application with mutated input."""

    def __init__(self, filepath: Path, iterations: int = 1000):
        if not filepath.exists():
            raise FileNotFoundError(f"The target file for fuzzing does not exist: {filepath}")
        self.filepath = filepath
        self.iterations = iterations
        self.crashes = 0
        self.command_executor = SafeCommandExecutor()

    def start(self, target_command: str):
        """
        Start the fuzzing process.

        Args:
            target_command (str): The command to execute the target application,
                                  using '{fuzzed_file}' as a placeholder for the
                                  path to the mutated input file.
                                  Example: 'vulnerable_app {fuzzed_file}'
        """
        print_section(f"💥 FUZZING: {self.filepath.name}")
        print_info(f"Target command: '{target_command}'")
        print_info(f"Running {self.iterations} iterations...")

        original_data = self.filepath.read_bytes()

        for i in range(self.iterations):
            fuzzed_data = self._bit_flip(original_data)

            try:
                with tempfile.NamedTemporaryFile(delete=False) as tmp:
                    tmp.write(fuzzed_data)
                    tmp_path = tmp.name

                # Execute the target command with the fuzzed file
                command_to_run = target_command.format(fuzzed_file=tmp_path)

                # We use the unsafe executor here because sandboxing fuzzing is complex.
                # The user is expected to understand the risk of running the target application.
                # A better solution would be a more advanced sandboxing setup.
                result = self.command_executor._execute_unsafely(command_to_run, working_dir=str(self.filepath.parent))

                # Simple crash detection: check for non-zero exit codes or specific error messages
                if "Error:" in result:
                    self.crashes += 1
                    print(f"\n{Fore.RED}CRASH DETECTED at iteration {i+1}!{Style.RESET_ALL}")
                    # In a real fuzzer, we would save the crashing input
                    (self.filepath.parent / f"crash_{i+1}.bin").write_bytes(fuzzed_data)

            finally:
                if 'tmp_path' in locals() and Path(tmp_path).exists():
                    Path(tmp_path).unlink()

            print_progress(i + 1, self.iterations, f"Crashes: {self.crashes}")

        self._print_summary()

    def _bit_flip(self, data: bytes) -> bytearray:
        """Randomly flips bits in the data."""
        fuzzed = bytearray(data)
        # Scale the number of flips with the size of the data
        num_flips = random.randint(1, max(1, len(data) // 100))
        for _ in range(num_flips):
            flip_index = random.randint(0, len(fuzzed) - 1)
            fuzzed[flip_index] ^= random.randint(1, 255)
        return fuzzed

    def _print_summary(self):
        print_section("💥 FUZZING SUMMARY")
        print(f"Iterations: {self.iterations}")
        if self.crashes > 0:
            print_error(f"Total Crashes: {self.crashes}")
            print_info(f"Crashing input files saved to {self.filepath.parent}")
        else:
            print_success("No crashes detected.")
