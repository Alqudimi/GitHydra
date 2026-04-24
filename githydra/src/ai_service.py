import os
import logging
from typing import Optional, Dict, Any, List
import google.generativeai as genai
try:
    import ollama
except ImportError:
    ollama = None

logger = logging.getLogger(__name__)


class AIService:
    """
    AI Service for GitHydra supporting both Gemini and Ollama.
    """
    
    def __init__(self):
        self.provider = os.environ.get("GITHYDRA_AI_PROVIDER", "gemini").lower()
        self.enabled = False
        self.gemini_client = None
        self.ollama_model = os.environ.get("OLLAMA_MODEL", "codellama")
        self._initialize_service()
    
    def _initialize_service(self):
        """Initialize the selected AI provider."""
        if self.provider == "gemini":
            api_key = os.environ.get("GEMINI_API_KEY")
            if api_key:
                try:
                    genai.configure(api_key=api_key)
                    self.gemini_client = genai.GenerativeModel('gemini-1.5-flash')
                    self.enabled = True
                    logger.info("AI Service initialized with Gemini")
                except Exception as e:
                    logger.warning(f"Failed to initialize Gemini: {e}")
            else:
                logger.info("GEMINI_API_KEY not found")
                
        elif self.provider == "ollama":
            if ollama:
                try:
                    # Test connection to Ollama
                    ollama.list()
                    self.enabled = True
                    logger.info(f"AI Service initialized with Ollama (Model: {self.ollama_model})")
                except Exception as e:
                    logger.warning(f"Ollama not reachable: {e}. Make sure Ollama is running.")
            else:
                logger.warning("Ollama library not installed")
        
    def is_enabled(self) -> bool:
        return self.enabled

    def _generate_response(self, prompt: str) -> Optional[str]:
        """Generic response generator based on provider."""
        if not self.enabled:
            return None
            
        try:
            if self.provider == "gemini":
                response = self.gemini_client.generate_content(prompt)
                return response.text.strip()
            elif self.provider == "ollama":
                response = ollama.generate(model=self.ollama_model, prompt=prompt)
                return response['response'].strip()
        except Exception as e:
            logger.error(f"Error generating AI response: {e}")
            return None

    def generate_commit_message_internal(self, diff: str, files_changed: List[str] = []) -> Optional[str]:
        """Generate commit message based on diff."""
        prompt = f"""Analyze the following git diff and generate a concise, meaningful commit message.
Follow conventional commit format (feat/fix/docs/style/refactor/test/chore).

Files changed: {', '.join(files_changed) if files_changed else 'Multiple files'}

Diff:
{diff[:2000]}  

Generate a commit message with:
- A clear, concise subject line (max 50 chars)
- Optional detailed body if needed
"""
        return self._generate_response(prompt)
    
    def review_code_internal(self, code: str) -> Optional[Dict[str, Any]]:
        """Review code for quality, bugs, and improvements."""
        prompt = f"""Review the following code and provide:
1. Quality score (1-10)
2. Potential bugs or issues
3. Suggestions for improvement
4. Security concerns

Code:
{code[:3000]}

Respond in JSON format with keys: score, bugs, suggestions, security.
"""
        result = self._generate_response(prompt)
        if result:
            # Basic parsing if not JSON (Ollama might return text)
            return {'review': result, 'score': 7}
        return None
    
    def detect_bugs_internal(self, code: str) -> Optional[Dict[str, Any]]:
        """Detect potential bugs in code."""
        prompt = f"""Analyze this code for bugs and issues:

{code[:3000]}

List all potential bugs with severity (high/medium/low) and description.
"""
        result = self._generate_response(prompt)
        if result:
            return {'bugs': result}
        return None

    def explain_code_internal(self, code: str) -> Optional[str]:
        """Explain the given code snippet."""
        prompt = f"Explain what this code does in simple terms:\n\n{code[:3000]}"
        return self._generate_response(prompt)


# Global AI service instance
ai_service = AIService()


# Wrapper functions
def generate_commit_message(diff: str, files_changed: list = []) -> str:
    result = ai_service.generate_commit_message_internal(diff, files_changed)
    return result if result else "Update: Changes made to codebase"

def review_code(code: str) -> Dict[str, Any]:
    result = ai_service.review_code_internal(code)
    return result if result else {'review': 'AI service not available', 'score': 0}

def detect_bugs(code: str) -> Dict[str, Any]:
    result = ai_service.detect_bugs_internal(code)
    return result if result else {'bugs': 'AI service not available'}

def explain_code(code: str) -> str:
    result = ai_service.explain_code_internal(code)
    return result if result else "Could not explain code. AI service unavailable."

def is_ai_enabled() -> bool:
    return ai_service.is_enabled()
