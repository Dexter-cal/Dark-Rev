import customtkinter as ctk
import threading
from modules.mastermind_ai import MastermindAI

class ChatView(ctk.CTkFrame):
    def __init__(self, master, mastermind: MastermindAI):
        super().__init__(master)
        self.mastermind = mastermind

        self.title_label = ctk.CTkLabel(self, text="Chat with Mastermind", font=ctk.CTkFont(size=24, weight="bold"))
        self.title_label.pack(pady=20)

        self.chat_history = ctk.CTkTextbox(self, state="disabled", height=400)
        self.chat_history.pack(pady=10, padx=20, fill="both", expand=True)

        self.prompt_entry = ctk.CTkEntry(self, placeholder_text="Ask Mastermind to find a tool, analyze a file, or ask a question...")
        self.prompt_entry.pack(pady=10, padx=20, fill="x")
        self.prompt_entry.bind("<Return>", self.send_prompt)

        self.send_button = ctk.CTkButton(self, text="Send", command=self.send_prompt)
        self.send_button.pack(pady=10)

    def send_prompt(self, event=None):
        """Sends the user's prompt to Mastermind and displays the response."""
        prompt = self.prompt_entry.get()
        if not prompt.strip():
            return

        self._add_to_history("You", prompt)
        self.prompt_entry.delete(0, "end")

        # Run the AI in a separate thread to avoid freezing the UI
        threading.Thread(target=self._get_mastermind_response, args=(prompt,), daemon=True).start()

    def _get_mastermind_response(self, prompt: str):
        """Worker thread to get response from Mastermind."""
        response = self.mastermind.ask(prompt)
        self.after(0, self._add_to_history, "Mastermind", response)

    def _add_to_history(self, sender: str, message: str):
        """Adds a message to the chat history."""
        self.chat_history.configure(state="normal")
        self.chat_history.insert("end", f"{sender}:\n{message}\n\n")
        self.chat_history.configure(state="disabled")
        self.chat_history.yview_moveto(1.0)
