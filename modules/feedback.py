import json
from pathlib import Path
from datetime import datetime
from modules.config import Config

class Feedback:
    """Handles the storage and retrieval of user feedback on scan results."""

    def __init__(self):
        self.feedback_path = Config.WORK_DIR / "feedback.json"
        self.feedback_data = self._load_feedback()

    def _load_feedback(self):
        """Loads feedback from the JSON file."""
        if self.feedback_path.exists():
            with open(self.feedback_path, 'r') as f:
                return json.load(f)
        return []

    def add_feedback(self, file_hash: str, vulnerability_title: str, is_correct: bool):
        """
        Adds a new piece of feedback.

        Args:
            file_hash (str): The SHA256 hash of the file that was scanned.
            vulnerability_title (str): The title of the vulnerability being rated.
            is_correct (bool): True if the finding was correct (true positive), False otherwise (false positive).
        """
        feedback_entry = {
            "timestamp": datetime.now().isoformat(),
            "file_hash": file_hash,
            "vulnerability_title": vulnerability_title,
            "is_correct": is_correct
        }
        self.feedback_data.append(feedback_entry)
        self._save_feedback()

    def _save_feedback(self):
        """Saves the feedback data to the JSON file."""
        with open(self.feedback_path, 'w') as f:
            json.dump(self.feedback_data, f, indent=2)

    def get_feedback(self):
        """Returns all stored feedback."""
        return self.feedback_data
