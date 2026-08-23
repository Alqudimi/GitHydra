import os
import json
import logging
from typing import Optional, Dict, Any
from google import genai
from google.genai import types

logger = logging.getLogger(__name__)

class AIService:
    """
    AI Service for GitHydra with optional Gemini API integration.
    If API key is not available or connection fails, features work without AI.
    """
    def __init__(self):
        self.model = None
        self.enabled = False
        self._initialize_client()

    def _initialize_client(self):
        """Initialize Gemini client if API key is available."""
        api_key = os.environ.get("GEMINI_API_KEY")
        if api_key:
            try:
                self.client = genai.Client(api_key=api_key)
                self.model = "gemini-1.5-flash"
                self.enabled = True
                logger.info("AI Service initialized with Gemini API")
            except Exception as e:
                logger.warning(f"Failed to initialize Gemini client: {e}")
                logger.info("AI features will be disabled")
        else:
            logger.info("GEMINI_API_KEY not found - AI features disabled")

    def is_enabled(self) -> bool:
        """Check if AI service is enabled."""
        return self.enabled

    def generate_commit_message_internal(self, diff: str, files_changed: list = []) -> Optional[str]:
        """Generate commit message based on diff. Returns None if AI disabled."""
        if not self.enabled:
            return None
        try:
            prompt = f"""Analyze the following git diff and generate a concise, meaningful commit message.
Follow conventional commit format (feat/fix/docs/style/refactor/test/chore).
Files changed: {', '.join(files_changed) if files_changed else 'Multiple files'}

Diff:
{diff[:2000]}  

Generate a commit message with:
- A clear, concise subject line (max 50 chars)
- Optional detailed body if needed
"""
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt
            )
            return response.text.strip()
        except Exception as e:
            logger.error(f"Error generating commit message: {e}")
            return None

    def review_code_internal(self, code: str) -> Optional[Dict[str, Any]]:
        """Review code for quality, bugs, and improvements. Returns None if AI disabled."""
        if not self.enabled:
            return None
        try:
            prompt = f"""Review the following code and provide:
1. Quality score (1-10)
2. Potential bugs or issues
3. Suggestions for improvement
4. Security concerns

Code:
{code[:3000]}

Respond in JSON format with keys: quality_score (int), issues (list of strings), suggestions (list of strings), security_concerns (list of strings).
"""
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                ),
            )
            try:
                result = json.loads(response.text)
                return result
            except json.JSONDecodeError:
                logger.error("Failed to parse JSON response from Gemini")
                return None
        except Exception as e:
            logger.error(f"Error reviewing code: {e}")
            return None

    def detect_bugs_internal(self, code: str, language: str = "python") -> Optional[list]:
        """Detect potential bugs in code. Returns None if AI disabled."""
        if not self.enabled:
            return None
        try:
            prompt = f"""Analyze this {language} code for bugs and issues:

{code[:3000]}

List all potential bugs with severity (high/medium/low) and description.
Respond in JSON format as a list of strings, where each string describes a bug.
"""
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                ),
            )
            try:
                result = json.loads(response.text)
                if isinstance(result, list):
                    return result
                elif isinstance(result, dict) and 'bugs' in result:
                    return result['bugs']
                return []
            except json.JSONDecodeError:
                logger.error("Failed to parse JSON response from Gemini")
                return None
        except Exception as e:
            logger.error(f"Error detecting bugs: {e}")
            return None

# Global AI service instance
ai_service = AIService()

# Wrapper functions for easy import
def generate_commit_message(diff: str, files_changed: list = []) -> str:
    """Generate commit message from diff."""
    result = ai_service.generate_commit_message_internal(diff, files_changed)
    if result:
        return result
    return "Update: Changes made to codebase"

def review_code(code: str, file_path: str = "") -> Dict[str, Any]:
    """Review code for quality and issues."""
    result = ai_service.review_code_internal(code)
    if result:
        return result
    return {'quality_score': 0, 'issues': ['AI service not available'], 'suggestions': [], 'security_concerns': []}

def detect_bugs(code: str, language: str = "python") -> list:
    """Detect bugs in code."""
    result = ai_service.detect_bugs_internal(code, language)
    if result is not None:
        return result
    return ['AI service not available']

def is_ai_enabled() -> bool:
    """Check if AI features are enabled."""
    return ai_service.is_enabled()
