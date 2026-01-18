import customtkinter as ctk
import threading
import io
import sys
from modules.bug_bounty import BugBountyAutomation
from modules.mastermind_ai import MastermindAI

class BugBountyView(ctk.CTkFrame):
    def __init__(self, master, mastermind: MastermindAI):
        super().__init__(master)
        self.mastermind = mastermind

        self.title_label = ctk.CTkLabel(self, text="Bug Bounty Automation", font=ctk.CTkFont(size=24, weight="bold"))
        self.title_label.pack(pady=20)

        self.target_entry = ctk.CTkEntry(self, placeholder_text="Enter target domain (e.g., example.com)")
        self.target_entry.pack(pady=10, padx=20, fill="x")

        self.start_button = ctk.CTkButton(self, text="Start Automation", command=self.start_automation)
        self.start_button.pack(pady=10)

        self.progress_bar = ctk.CTkProgressBar(self)
        self.progress_bar.pack(pady=10, padx=20, fill="x")
        self.progress_bar.set(0)

        self.log_textbox = ctk.CTkTextbox(self, state="disabled", height=400)
        self.log_textbox.pack(pady=20, padx=20, fill="both", expand=True)

    def start_automation(self):
        """Starts the bug bounty automation in a separate thread."""
        target = self.target_entry.get()
        if not target.strip():
            # You might want to show an error message to the user
            return

        self.log_textbox.configure(state="normal")
        self.log_textbox.delete("1.0", "end")
        self.log_textbox.insert("end", f"Starting bug bounty automation for: {target}\n\n")
        self.log_textbox.configure(state="disabled")

        # Run the automation in a separate thread to keep the UI responsive
        threading.Thread(target=self._run_automation, args=(target,), daemon=True).start()

    def _run_automation(self, target: str):
        """Worker thread to run the bug bounty automation."""
        automation = BugBountyAutomation(target, self.mastermind)

        # Redirect stdout to capture the output of the automation
        old_stdout = sys.stdout
        sys.stdout = captured_output = io.StringIO()

        self.after(0, self._update_progress, 0.1, "Starting automation...")

        automation.start()

        # Restore stdout
        sys.stdout = old_stdout

        output = captured_output.getvalue()
        self.after(0, self._add_log, output)
        self.after(0, self._update_progress, 1.0, "Automation finished.")

    def _add_log(self, message: str):
        """Adds a message to the log textbox in a thread-safe way."""
        self.log_textbox.configure(state="normal")
        self.log_textbox.insert("end", message + "\n")
        self.log_textbox.configure(state="disabled")
        self.log_textbox.yview_moveto(1.0)

    def _update_progress(self, value: float, text: str):
        """Updates the progress bar and log."""
        self.progress_bar.set(value)
        self._add_log(text)
