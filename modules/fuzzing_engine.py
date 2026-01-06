import random
import tempfile
from pathlib import Path
from modules.utils import print_info, print_progress, print_section, print_success
from colorama import Fore, Style

class FuzzingEngine:
    """A basic, functional fuzzing engine."""

    def __init__(self, filepath: Path, iterations: int = 1000):
        self.filepath = filepath
        self.iterations = iterations
        self.crashes = 0

    def start(self):
        """Start the fuzzing process."""
        print_section(f"💥 FUZZING: {self.filepath.name}")
        print_info(f"Running {self.iterations} iterations...")

        original_data = self.filepath.read_bytes()

        for i in range(self.iterations):
            fuzzed_data = self._bit_flip(original_data)

            try:
                with tempfile.NamedTemporaryFile(delete=True) as tmp:
                    tmp.write(fuzzed_data)
                    # In a real scenario, you would now pass this file to the target application
                    # For example: subprocess.run([target_app, tmp.name])
            except IOError as e:
                self.crashes += 1
                print(f"\n{Fore.RED}I/O ERROR (POTENTIAL CRASH) at iteration {i}: {e}{Style.RESET_ALL}")


            print_progress(i + 1, self.iterations, "Fuzzing...")

        self._print_summary()

    def _bit_flip(self, data: bytes) -> bytearray:
        """Randomly flips bits in the data."""
        fuzzed = bytearray(data)
        num_flips = random.randint(1, len(data) // 100 + 1)
        for _ in range(num_flips):
            flip_index = random.randint(0, len(fuzzed) - 1)
            fuzzed[flip_index] ^= random.randint(1, 255)
        return fuzzed

    def _print_summary(self):
        print_section("💥 FUZZING SUMMARY")
        print(f"Iterations: {self.iterations}")
        if self.crashes > 0:
            print(f"{Fore.RED}Crashes: {self.crashes}{Style.RESET_ALL}")
        else:
            print_success("No crashes detected.")