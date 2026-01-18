import customtkinter as ctk
from tkinter import simpledialog
from modules.kali_tool_manager import KaliToolManager
from modules.utils.helpers import print_info
from modules.config import Config

class ToolManagementView(ctk.CTkFrame):
    def __init__(self, master, tool_manager: KaliToolManager):
        super().__init__(master)
        self.tool_manager = tool_manager
        self.generated_tools_dir = Config.WORK_DIR / "generated_tools"

        self.title_label = ctk.CTkLabel(self, text="Tool Management", font=ctk.CTkFont(size=24, weight="bold"))
        self.title_label.pack(pady=20)

        self.add_tool_button = ctk.CTkButton(self, text="Acquire New Tool from Git", command=self.acquire_new_tool)
        self.add_tool_button.pack(pady=10)

        self.tools_list_frame = ctk.CTkFrame(self)
        self.tools_list_frame.pack(pady=20, padx=20, fill="both", expand=True)

        self.refresh_tools_list()

    def refresh_tools_list(self):
        """Refreshes the list of acquired and generated tools."""
        for widget in self.tools_list_frame.winfo_children():
            widget.destroy()

        # Acquired Tools
        ctk.CTkLabel(self.tools_list_frame, text="Acquired Tools:", font=ctk.CTkFont(weight="bold")).pack(anchor="w")
        acquired_tools = [d.name for d in self.tool_manager.tools_dir.iterdir() if d.is_dir()]
        if not acquired_tools:
            ctk.CTkLabel(self.tools_list_frame, text="No tools acquired yet.").pack(pady=10)
        else:
            for tool_name in acquired_tools:
                ctk.CTkLabel(self.tools_list_frame, text=f"• {tool_name}").pack(anchor="w", padx=20)

        # Generated Tools
        ctk.CTkLabel(self.tools_list_frame, text="Generated Tools:", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(20, 0))
        if self.generated_tools_dir.exists():
            generated_tools = [f.name for f in self.generated_tools_dir.iterdir() if f.is_file()]
            if not generated_tools:
                ctk.CTkLabel(self.tools_list_frame, text="No tools generated yet.").pack(pady=10)
            else:
                for tool_name in generated_tools:
                    ctk.CTkLabel(self.tools_list_frame, text=f"• {tool_name}").pack(anchor="w", padx=20)
        else:
            ctk.CTkLabel(self.tools_list_frame, text="No tools generated yet.").pack(pady=10)


    def acquire_new_tool(self):
        """Prompts the user for a Git URL and acquires the tool."""
        git_url = simpledialog.askstring("Acquire Tool", "Enter the Git repository URL:")
        if git_url:
            print_info(f"User requested to acquire tool from: {git_url}")
            tool_path = self.tool_manager.acquire_from_git(git_url)
            if tool_path:
                self.refresh_tools_list()
                # Optionally, show a success message
            else:
                # Optionally, show an error message
                pass
