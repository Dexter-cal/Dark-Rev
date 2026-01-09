from modules.secure_vault import SecureVault

class AIOrchestrator:
    """Manages multiple AI models simultaneously"""

    def __init__(self, vault: SecureVault):
        self.vault = vault
        self.models = {
            'gemini': {'active': False, 'calls': 0},
            'openai': {'active': False, 'calls': 0},
        }
        self._check_availability()

    def _check_availability(self):
        for model in self.models:
            key = self.vault.get('ai_keys', model)
            if key:
                self.models[model]['active'] = True

    def generate(self, prompt: str, model: str = None) -> str:
        """Generate using best available AI"""
        if model and self.models.get(model, {}).get('active'):
            return self._call_model(model, prompt)

        # Use first available model
        for m, info in self.models.items():
            if info['active']:
                return self._call_model(m, prompt)

        return self._fallback_generation(prompt)

    def _call_model(self, model: str, prompt: str) -> str:
        """Call specific AI model"""
        self.models[model]['calls'] += 1
        # In production, would make actual API calls
        return f"AI Response from {model.title()}: {prompt[:50]}..."

    def _fallback_generation(self, prompt: str) -> str:
        """Local generation when no API available"""
        templates = {
            'tool': 'def tool():\n    # Generated tool\n    pass',
            'exploit': '# Exploit code\n# Target: system\n',
            'report': f'Security Report\n{"="*50}\n{prompt}\n',
        }
        for key in templates:
            if key in prompt.lower():
                return templates[key]
        return f"Analysis complete: {prompt[:100]}"