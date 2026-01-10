import json
from pathlib import Path
from datetime import datetime

from modules.config import Config
from modules.utils.helpers import print_info, print_error

class AIKnowledgeBase:
    """
    A simple persistent knowledge base for MastermindAI.
    Stores learned information in a structured JSON file.
    """

    def __init__(self):
        self.kb_path = Config.WORK_DIR / "ai_knowledge_base.json"
        self.knowledge = self._load_kb()

    def _load_kb(self):
        """Loads the knowledge base from a JSON file."""
        if self.kb_path.exists():
            try:
                with open(self.kb_path, 'r') as f:
                    return json.load(f)
            except json.JSONDecodeError:
                print_error("Could not decode AI knowledge base. Creating a new one.")
                return {"learned_topics": {}}
        return {"learned_topics": {}}

    def _save_kb(self):
        """Saves the current knowledge base to the JSON file."""
        with open(self.kb_path, 'w') as f:
            json.dump(self.knowledge, f, indent=2)

    def add_knowledge(self, topic: str, content: str):
        """
        Adds or updates a piece of knowledge.

        Args:
            topic (str): The primary keyword or topic for this piece of information.
            content (str): The detailed information to store.
        """
        print_info(f"Adding knowledge about '{topic}' to the AI Knowledge Base.")
        self.knowledge["learned_topics"][topic.lower()] = {
            "content": content,
            "last_updated": datetime.now().isoformat()
        }
        self._save_kb()

    def get_knowledge(self, topic: str) -> str:
        """
        Retrieves knowledge about a specific topic.

        Args:
            topic (str): The topic to search for.

        Returns:
            str: The stored content if the topic is found, otherwise a message indicating it's not found.
        """
        topic_data = self.knowledge["learned_topics"].get(topic.lower())
        if topic_data:
            return topic_data["content"]
        return f"I have not learned anything about '{topic}' yet."

    def search_knowledge(self, query: str) -> list:
        """
        Performs a simple keyword search across all learned topics.

        Args:
            query (str): The search query.

        Returns:
            list: A list of topics that contain the query string.
        """
        query = query.lower()
        results = [
            topic for topic, data in self.knowledge["learned_topics"].items()
            if query in topic or query in data['content'].lower()
        ]
        return results
