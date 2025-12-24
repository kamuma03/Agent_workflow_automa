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

class OllamaProvider(LLMProvider):
    """
    LLM Provider using Ollama for local model inference.
    Default model: qwen2.5:32b
    """
    def __init__(self, model_name: str = "qwen2.5:32b", base_url: str = "http://localhost:11434"):
        try:
            from langchain_ollama import ChatOllama
            self.llm = ChatOllama(
                model=model_name,
                base_url=base_url,
                temperature=0.7
            )
            self.model_name = model_name
            logger.info(f"Initialized OllamaProvider with model: {model_name}")
        except ImportError:
            logger.error("langchain-ollama package not found. Please install it: pip install langchain-ollama")
            raise

    def generate_content(self, prompt: str) -> str:
        response = self.llm.invoke(prompt)
        return response.content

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
    Reads LLM_PROVIDER env var (defaults to 'ollama').
    
    Supported providers: ollama (default), google, openai, anthropic
    """
    provider_name = os.getenv("LLM_PROVIDER", "ollama").lower()
    
    # Ollama is now the default provider (no API key required - runs locally)
    if provider_name == "ollama":
        model_name = os.getenv("OLLAMA_MODEL", "qwen2.5:32b")
        base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        try:
            return OllamaProvider(model_name=model_name, base_url=base_url)
        except Exception as e:
            logger.warning(f"Failed to initialize Ollama: {e}. Make sure Ollama is running.")
            return None
    
    elif provider_name == "google":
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
        logger.warning(f"Unknown LLM_PROVIDER: {provider_name}. Supported: ollama, google, openai, anthropic")

    return None
