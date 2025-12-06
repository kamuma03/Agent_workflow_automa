import os
from abc import ABC, abstractmethod
from utils import logger
import importlib.util

class LLMProvider(ABC):
    @abstractmethod
    def generate_content(self, prompt: str) -> str:
        """
        Generates content from the LLM based on the prompt.
        Returns the text content.
        """
        pass

class GoogleProvider(LLMProvider):
    def __init__(self, api_key):
        try:
            import google.generativeai as genai
            self.genai = genai
            self.genai.configure(api_key=api_key)
            self.model = self.genai.GenerativeModel('gemini-2.0-flash')
        except ImportError:
            logger.error("google-generativeai package not found. Please install it.")
            raise

    def generate_content(self, prompt: str) -> str:
        response = self.model.generate_content(prompt)
        return response.text

class OpenAIProvider(LLMProvider):
    def __init__(self, api_key):
        try:
            from openai import OpenAI
            self.client = OpenAI(api_key=api_key)
            # using gpt-4o for code generation capabilities
            self.model = "gpt-4o" 
        except ImportError:
            logger.error("openai package not found. Please install it.")
            raise

    def generate_content(self, prompt: str) -> str:
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}]
        )
        return response.choices[0].message.content

class AnthropicProvider(LLMProvider):
    def __init__(self, api_key):
        try:
            from anthropic import Anthropic
            self.client = Anthropic(api_key=api_key)
            # using claude-3-5-sonnet for strong coding performance
            self.model = "claude-3-5-sonnet-20240620" 
        except ImportError:
            logger.error("anthropic package not found. Please install it.")
            raise

    def generate_content(self, prompt: str) -> str:
        message = self.client.messages.create(
            model=self.model,
            max_tokens=4096,
            messages=[{"role": "user", "content": prompt}]
        )
        return message.content[0].text

def create_provider():
    """
    Factory function to create the appropriate LLM provider.
    reads LLM_PROVIDER env var (defaults to 'google').
    """
    provider_name = os.getenv("LLM_PROVIDER", "google").lower()
    
    if provider_name == "google":
        api_key = os.getenv("GOOGLE_API_KEY")
        if api_key:
            return GoogleProvider(api_key)
        else:
            logger.warning("GOOGLE_API_KEY not found.")
            
    elif provider_name == "openai":
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key:
            return OpenAIProvider(api_key)
        else:
            logger.warning("OPENAI_API_KEY not found.")

    elif provider_name == "anthropic":
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if api_key:
            return AnthropicProvider(api_key)
        else:
            logger.warning("ANTHROPIC_API_KEY not found.")
            
    else:
        logger.warning(f"Unknown LLM_PROVIDER: {provider_name}. Supported: google, openai, anthropic")

    return None
