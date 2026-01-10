import customtkinter as ctk
from tkinter import messagebox
from modules.notifier import Notifier
from modules.mastermind_ai import MastermindAI
from modules.secure_vault import SecureVault
from modules.kali_tool_manager import KaliToolManager
from modules.project_manager import ProjectManager
from ui.scan_view import ScanView
from ui.tool_management_view import ToolManagementView
from ui.chat_view import ChatView
from ui.bug_bounty_view import BugBountyView
from ui.project_view import ProjectView

class MainApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("SecureForge Ultimate")
        self.geometry("1200x800")

        # Core components
        self.notifier = Notifier()
        self.vault = SecureVault()
        self.mastermind = MastermindAI(self.vault)
        self.tool_manager = KaliToolManager()
        self.project_manager = ProjectManager()

        # UI settings
        ctk.set_appearance_mode("Dark")
        ctk.set_default_color_theme("blue")

        # Main layout
        self.main_container = ctk.CTkFrame(self)
        self.main_container.pack(fill="both", expand=True, padx=10, pady=10)

        self._create_sidebar()
        self._create_main_view()

    def _create_sidebar(self):
        """Creates the navigation sidebar."""
        self.sidebar_frame = ctk.CTkFrame(self.main_container, width=200, corner_radius=0)
        self.sidebar_frame.pack(side="left", fill="y", padx=(0, 10))

        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="SecureForge", font=ctk.CTkFont(size=20, weight="bold"))
        self.logo_label.pack(pady=20)

        # Navigation buttons
        buttons = {
            "Dashboard": self.show_dashboard,
            "Projects": self.show_project_view,
            "Scan": self.show_scan_view,
            "Bug Bounty": self.show_bug_bounty_view,
            "Chat with Mastermind": self.show_chat_view,
            "Tool Management": self.show_tool_management_view,
        }
        for text, command in buttons.items():
            ctk.CTkButton(self.sidebar_frame, text=text, command=command).pack(pady=10, padx=20, fill="x")

        self.settings_button = ctk.CTkButton(self.sidebar_frame, text="Settings", command=self.show_settings_view)
        self.settings_button.pack(side="bottom", pady=20, padx=20, fill="x")

    def _create_main_view(self):
        """Creates the main view area where different views will be displayed."""
        self.main_view = ctk.CTkFrame(self.main_container)
        self.main_view.pack(side="right", fill="both", expand=True)

        # Create views and store them
        self.views = {
            "dashboard": ctk.CTkFrame(self.main_view),
            "projects": ProjectView(self.main_view, self.project_manager),
            "scan": ScanView(self.main_view, self.mastermind),
            "bug_bounty": BugBountyView(self.main_view, self.mastermind),
            "chat": ChatView(self.main_view, self.mastermind),
            "tool_management": ToolManagementView(self.main_view, self.tool_manager),
            "settings": ctk.CTkFrame(self.main_view)
        }

        # --- Populate Dashboard ---
        ctk.CTkLabel(self.views["dashboard"], text="Welcome to SecureForge!", font=ctk.CTkFont(size=28, weight="bold")).pack(pady=40)
        ctk.CTkButton(self.views["dashboard"], text="Send Test Notification", command=self.send_test_notification).pack(pady=10)

        # --- Populate other placeholder views ---
        ctk.CTkLabel(self.views["settings"], text="Settings", font=ctk.CTkFont(size=24)).pack(pady=20)

        # Show the dashboard by default
        self.show_dashboard()

    def _switch_view(self, view_name):
        """Switches the visible frame in the main view."""
        for view in self.views.values():
            view.pack_forget()
        self.views[view_name].pack(fill="both", expand=True)

    # --- View Switching Callbacks ---
    def show_dashboard(self): self._switch_view("dashboard")
    def show_project_view(self): self._switch_view("projects")
    def show_scan_view(self): self._switch_view("scan")
    def show_bug_bounty_view(self): self._switch_view("bug_bounty")
    def show_chat_view(self): self._switch_view("chat")
    def show_tool_management_view(self): self._switch_view("tool_management")
    def show_settings_view(self): self._switch_view("settings")

    def send_test_notification(self):
        """Sends a test notification."""
        self.notifier.send("SecureForge Test", "This is a test notification from SecureForge.")

    def on_closing(self):
        if messagebox.askokcancel("Quit", "Do you want to exit SecureForge?"):
            self.destroy()

if __name__ == "__main__":
    app = MainApp()
    app.protocol("WM_DELETE_WINDOW", app.on_closing)
    app.mainloop()
