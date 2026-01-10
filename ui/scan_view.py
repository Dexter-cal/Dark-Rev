import customtkinter as ctk
from tkinter import filedialog
from pathlib import Path
from modules.file_analyzer import FileAnalyzer
from modules.feedback import Feedback
from modules.mastermind_ai import MastermindAI # Assuming this is needed for the analyzer

class ScanView(ctk.CTkFrame):
    def __init__(self, master, mastermind: MastermindAI):
        super().__init__(master)
        self.mastermind = mastermind
        self.feedback = Feedback()

        # --- Widgets ---
        self.title_label = ctk.CTkLabel(self, text="File Analysis", font=ctk.CTkFont(size=24, weight="bold"))

        self.select_file_button = ctk.CTkButton(self, text="Select File to Scan", command=self.select_file)
        self.selected_file_label = ctk.CTkLabel(self, text="No file selected")

        self.results_textbox = ctk.CTkTextbox(self, state="disabled", height=400)

        # --- Layout ---
        self.title_label.pack(pady=20)
        self.select_file_button.pack(pady=10)
        self.selected_file_label.pack(pady=5)
        self.results_textbox.pack(pady=20, padx=20, fill="both", expand=True)

    def select_file(self):
        """Opens a file dialog to select a file for scanning."""
        filepath = filedialog.askopenfilename()
        if filepath:
            self.selected_file_label.configure(text=f"Selected: {Path(filepath).name}")
            self.run_scan(Path(filepath))

    def run_scan(self, filepath: Path):
        """Runs the file analyzer and displays the results."""
        self.results_textbox.configure(state="normal")
        self.results_textbox.delete("1.0", "end")
        self.results_textbox.insert("end", f"Scanning {filepath.name}...\n\n")

        analyzer = FileAnalyzer(filepath, self.mastermind)
        results = analyzer.analyze()

        # Display summary
        summary = f"Scan Complete!\n"
        summary += f"Score: {results.get('score', 'N/A')}/100\n"
        summary += f"Risk Level: {results.get('risk_level', 'Unknown').upper()}\n\n"
        self.results_textbox.insert("end", summary)

        # Display vulnerabilities with feedback buttons
        vulns = results.get('vulnerabilities', [])
        if not vulns:
            self.results_textbox.insert("end", "No vulnerabilities found.")
        else:
            self.results_textbox.insert("end", "Vulnerabilities Found:\n")
            for i, vuln in enumerate(vulns):
                vuln_text = f"{i+1}. {vuln.get('title', 'N/A')} ({vuln.get('severity', 'N/A').upper()})\n"
                vuln_text += f"   Snippet: {vuln.get('snippet', 'N/A')}\n"
                self.results_textbox.insert("end", vuln_text)

                # Add feedback buttons
                feedback_frame = ctk.CTkFrame(self.results_textbox)
                correct_button = ctk.CTkButton(
                    feedback_frame, text="👍 Correct",
                    command=lambda h=results['file_info']['sha256'], v=vuln['title']: self.give_feedback(h, v, True)
                )
                incorrect_button = ctk.CTkButton(
                    feedback_frame, text="👎 Incorrect",
                    command=lambda h=results['file_info']['sha256'], v=vuln['title']: self.give_feedback(h, v, False)
                )
                correct_button.pack(side="left", padx=5)
                incorrect_button.pack(side="left", padx=5)

                # This is a bit of a hack for tkinter text boxes, but it's the way to embed widgets
                self.results_textbox.window_create("end", window=feedback_frame)
                self.results_textbox.insert("end", "\n\n")

        self.results_textbox.configure(state="disabled")

    def give_feedback(self, file_hash: str, vulnerability_title: str, is_correct: bool):
        """Callback for the feedback buttons."""
        self.feedback.add_feedback(file_hash, vulnerability_title, is_correct)
        # Maybe give some visual feedback to the user
        self.results_textbox.configure(state="normal")
        self.results_textbox.insert("end", f"\n--- Feedback for '{vulnerability_title}' recorded. Thank you! ---\n")
        self.results_textbox.configure(state="disabled")
