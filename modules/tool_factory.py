from pathlib import Path
from modules.ai_orchestrator import AIOrchestrator
from modules.database import Database
from modules.utils import print_info, print_section, print_success
from modules.config import Config

class ToolFactory:
    """AI generates any security tool on demand"""

    def __init__(self, ai: AIOrchestrator, db: Database):
        self.ai = ai
        self.db = db

    def create_tool(self, purpose: str, language: str = 'python') -> Path:
        """Generate any security tool"""
        print_section(f"🤖 CREATING TOOL: {purpose}")
        print_info(f"Language: {language}")
        print_info("AI is architecting the tool...")

        # AI generates code
        prompt = f"Create a fully functional {language} security tool for: {purpose}. Include error handling, comments, and production-ready code."
        code = self.ai.generate(prompt)

        # Save tool
        tool_name = purpose.replace(' ', '_').lower()
        ext = {'python': 'py', 'bash': 'sh', 'javascript': 'js', 'go': 'go', 'rust': 'rs'}.get(language, 'txt')
        tool_path = Config.TOOLS_DIR / f"{tool_name}.{ext}"

        tool_path.write_text(code)
        if language in ['python', 'bash']:
            tool_path.chmod(0o755)

        # Log to database
        self.db.save('tools_generated', name=tool_name, purpose=purpose, code=code[:500])

        print_success(f"Tool created: {tool_path}")
        print_info(f"Lines: {len(code.splitlines())}")

        return tool_path