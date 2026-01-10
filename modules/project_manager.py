import json
from pathlib import Path
from datetime import datetime
from modules.config import Config

class ProjectManager:
    """Manages projects, including their scope, scans, and findings."""

    def __init__(self):
        self.projects_dir = Config.WORK_DIR / "projects"
        self.projects_dir.mkdir(exist_ok=True)
        self.current_project = None

    def create_project(self, name: str, scope: list):
        """
        Creates a new project.

        Args:
            name (str): The name of the project.
            scope (list): A list of targets (domains, IPs, etc.) in scope.
        """
        project_data = {
            "name": name,
            "scope": scope,
            "created_at": datetime.now().isoformat(),
            "scans": []
        }
        project_file = self.projects_dir / f"{name}.json"
        with open(project_file, 'w') as f:
            json.dump(project_data, f, indent=2)
        self.current_project = project_data

    def load_project(self, name: str):
        """
        Loads a project from a file.

        Args:
            name (str): The name of the project to load.
        """
        project_file = self.projects_dir / f"{name}.json"
        if project_file.exists():
            with open(project_file, 'r') as f:
                self.current_project = json.load(f)
        else:
            # Handle error: project not found
            pass

    def add_scan_to_project(self, scan_results: dict):
        """
        Adds a scan result to the current project.

        Args:
            scan_results (dict): The results of a scan to add to the project.
        """
        if self.current_project:
            self.current_project["scans"].append(scan_results)
            project_file = self.projects_dir / f"{self.current_project['name']}.json"
            with open(project_file, 'w') as f:
                json.dump(self.current_project, f, indent=2)

    def get_all_projects(self) -> list:
        """
        Returns a list of all project names.
        """
        return [f.stem for f in self.projects_dir.glob("*.json")]
