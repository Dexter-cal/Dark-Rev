import customtkinter as ctk
from tkinter import simpledialog
from modules.project_manager import ProjectManager

class ProjectView(ctk.CTkFrame):
    def __init__(self, master, project_manager: ProjectManager):
        super().__init__(master)
        self.project_manager = project_manager

        self.title_label = ctk.CTkLabel(self, text="Projects", font=ctk.CTkFont(size=24, weight="bold"))
        self.title_label.pack(pady=20)

        self.create_project_button = ctk.CTkButton(self, text="Create New Project", command=self.create_project)
        self.create_project_button.pack(pady=10)

        self.projects_list_frame = ctk.CTkFrame(self)
        self.projects_list_frame.pack(pady=20, padx=20, fill="both", expand=True)

        self.refresh_projects_list()

    def refresh_projects_list(self):
        """Refreshes the list of projects."""
        for widget in self.projects_list_frame.winfo_children():
            widget.destroy()

        ctk.CTkLabel(self.projects_list_frame, text="Available Projects:", font=ctk.CTkFont(weight="bold")).pack(anchor="w")

        all_projects = self.project_manager.get_all_projects()

        if not all_projects:
            ctk.CTkLabel(self.projects_list_frame, text="No projects created yet.").pack(pady=10)
        else:
            for project_name in all_projects:
                project_frame = ctk.CTkFrame(self.projects_list_frame)
                project_frame.pack(fill="x", pady=5)

                ctk.CTkLabel(project_frame, text=project_name).pack(side="left", padx=10)

                load_button = ctk.CTkButton(project_frame, text="Load", command=lambda p=project_name: self.load_project(p))
                load_button.pack(side="right", padx=10)

    def create_project(self):
        """Prompts the user for project details and creates a new project."""
        project_name = simpledialog.askstring("Create Project", "Enter a name for the new project:")
        if project_name:
            project_scope = simpledialog.askstring("Project Scope", "Enter the project scope (e.g., domains, IPs, comma-separated):")
            if project_scope:
                self.project_manager.create_project(project_name, project_scope.split(','))
                self.refresh_projects_list()

    def load_project(self, project_name: str):
        """Loads a project and sets it as the current project."""
        self.project_manager.load_project(project_name)
        # You might want to update the UI to show the currently loaded project
        print(f"Loaded project: {project_name}")
