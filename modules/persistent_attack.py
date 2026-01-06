import time
import threading
from modules.utils import print_info, print_section, print_warning
from modules.network_reconnaissance import NetworkReconnaissance
from modules.fuzzing_engine import FuzzingEngine

class PersistentAttack:
    """A multi-threaded, functional persistent attack mode."""

    def __init__(self, target: str, file_target: str = None):
        self.target = target
        self.file_target = file_target
        self.running = True

    def start(self):
        """Start the persistent attack loop."""
        print_section(f"🔄 PERSISTENT ATTACK ON: {self.target}")
        print_warning("Ensure you have permission to scan this target.")
        print_warning("This will run until you press Ctrl+C...")

        threads = []

        # Network attack thread
        network_thread = threading.Thread(target=self._network_attack_loop, daemon=True)
        threads.append(network_thread)
        network_thread.start()
        print_info("Network attack thread started.")

        # Fuzzing thread
        if self.file_target:
            fuzzing_thread = threading.Thread(target=self._fuzzing_loop, daemon=True)
            threads.append(fuzzing_thread)
            fuzzing_thread.start()
            print_info("Fuzzing thread started.")

        try:
            # Keep the main thread alive to catch KeyboardInterrupt
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            self.running = False
            print_info("\nStopping persistent attack mode...")

        for thread in threads:
            thread.join()

        print_info("All attack threads stopped.")

    def _network_attack_loop(self):
        while self.running:
            recon_engine = NetworkReconnaissance(self.target)
            recon_engine.launch_attacks()

            for _ in range(60):
                if not self.running:
                    break
                time.sleep(1)

    def _fuzzing_loop(self):
        while self.running:
            fuzzer = FuzzingEngine(self.file_target, iterations=10000) # Run in smaller batches
            fuzzer.start()

            for _ in range(10):
                if not self.running:
                    break
                time.sleep(1)