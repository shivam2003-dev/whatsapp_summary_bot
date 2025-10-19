"""
LLM service abstraction layer supporting multiple providers.
"""
from abc import ABC, abstractmethod
from typing import List, Dict
import requests

from config import Config


class LLMProvider(ABC):
    """Abstract base class for LLM providers."""
    
    @abstractmethod
    def summarize(self, messages: List[Dict[str, str]]) -> str:
        """Generate a summary of chat messages."""
        pass


class OpenAIProvider(LLMProvider):
    """OpenAI GPT provider."""
    
    def __init__(self):
        self.api_key = Config.OPENAI_API_KEY
        self.model = Config.OPENAI_MODEL
        self.base_url = Config.OPENAI_BASE_URL
    
    def summarize(self, messages: List[Dict[str, str]]) -> str:
        """Generate summary using OpenAI API."""
        try:
            from openai import OpenAI
            
            client = OpenAI(api_key=self.api_key)
            
            # Format messages for context
            chat_context = self._format_messages(messages)
            
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a helpful assistant that summarizes WhatsApp chat messages. "
                                   "Provide a concise, well-structured summary highlighting key topics, "
                                   "decisions, and important information. Use bullet points when appropriate."
                    },
                    {
                        "role": "user",
                        "content": f"Please summarize the following chat messages:\n\n{chat_context}"
                    }
                ],
                temperature=0.7,
                max_tokens=1000
            )
            
            return response.choices[0].message.content.strip()
        except Exception as e:
            raise Exception(f"OpenAI API error: {str(e)}")
    
    def _format_messages(self, messages: List[Dict[str, str]]) -> str:
        """Format messages for the prompt."""
        formatted = []
        for msg in messages:
            timestamp = msg.get('timestamp', 'Unknown time')
            sender = msg.get('from', 'Unknown')
            body = msg.get('body', '')
            formatted.append(f"[{timestamp}] {sender}: {body}")
        return "\n".join(formatted)


class ClaudeProvider(LLMProvider):
    """Anthropic Claude provider."""
    
    def __init__(self):
        self.api_key = Config.ANTHROPIC_API_KEY
        self.model = Config.ANTHROPIC_MODEL
    
    def summarize(self, messages: List[Dict[str, str]]) -> str:
        """Generate summary using Claude API."""
        try:
            from anthropic import Anthropic
            
            client = Anthropic(api_key=self.api_key)
            
            chat_context = self._format_messages(messages)
            
            response = client.messages.create(
                model=self.model,
                max_tokens=1000,
                messages=[
                    {
                        "role": "user",
                        "content": f"You are a helpful assistant that summarizes WhatsApp chat messages. "
                                   f"Provide a concise, well-structured summary highlighting key topics, "
                                   f"decisions, and important information. Use bullet points when appropriate.\n\n"
                                   f"Please summarize the following chat messages:\n\n{chat_context}"
                    }
                ]
            )
            
            return response.content[0].text.strip()
        except Exception as e:
            raise Exception(f"Claude API error: {str(e)}")
    
    def _format_messages(self, messages: List[Dict[str, str]]) -> str:
        """Format messages for the prompt."""
        formatted = []
        for msg in messages:
            timestamp = msg.get('timestamp', 'Unknown time')
            sender = msg.get('from', 'Unknown')
            body = msg.get('body', '')
            formatted.append(f"[{timestamp}] {sender}: {body}")
        return "\n".join(formatted)


class GeminiProvider(LLMProvider):
    """Google Gemini provider."""
    
    def __init__(self):
        self.api_key = Config.GOOGLE_API_KEY
        self.model = Config.GEMINI_MODEL
    
    def summarize(self, messages: List[Dict[str, str]]) -> str:
        """Generate summary using Gemini API."""
        try:
            import google.generativeai as genai
            
            genai.configure(api_key=self.api_key)
            model = genai.GenerativeModel(self.model)
            
            chat_context = self._format_messages(messages)
            
            prompt = (
                "You are a helpful assistant that summarizes WhatsApp chat messages. "
                "Provide a concise, well-structured summary highlighting key topics, "
                "decisions, and important information. Use bullet points when appropriate.\n\n"
                f"Please summarize the following chat messages:\n\n{chat_context}"
            )
            
            response = model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            raise Exception(f"Gemini API error: {str(e)}")
    
    def _format_messages(self, messages: List[Dict[str, str]]) -> str:
        """Format messages for the prompt."""
        formatted = []
        for msg in messages:
            timestamp = msg.get('timestamp', 'Unknown time')
            sender = msg.get('from', 'Unknown')
            body = msg.get('body', '')
            formatted.append(f"[{timestamp}] {sender}: {body}")
        return "\n".join(formatted)


class LocalLLMProvider(LLMProvider):
    """Local LLM provider (Ollama, LM Studio, etc.)."""
    
    def __init__(self):
        self.base_url = Config.LOCAL_LLM_BASE_URL
        self.model = Config.LOCAL_LLM_MODEL
        self.api_key = Config.LOCAL_LLM_API_KEY
    
    def summarize(self, messages: List[Dict[str, str]]) -> str:
        """Generate summary using local LLM API."""
        try:
            chat_context = self._format_messages(messages)
            
            # Use OpenAI-compatible API format
            url = f"{self.base_url.rstrip('/')}/chat/completions"
            
            headers = {
                "Content-Type": "application/json",
            }
            
            if self.api_key and self.api_key != "not-needed":
                headers["Authorization"] = f"Bearer {self.api_key}"
            
            payload = {
                "model": self.model,
                "messages": [
                    {
                        "role": "system",
                        "content": "You are a helpful assistant that summarizes WhatsApp chat messages. "
                                   "Provide a concise, well-structured summary highlighting key topics, "
                                   "decisions, and important information. Use bullet points when appropriate."
                    },
                    {
                        "role": "user",
                        "content": f"Please summarize the following chat messages:\n\n{chat_context}"
                    }
                ],
                "temperature": 0.7,
                "max_tokens": 1000
            }
            
            response = requests.post(url, json=payload, headers=headers, timeout=60)
            response.raise_for_status()
            
            result = response.json()
            return result['choices'][0]['message']['content'].strip()
        except Exception as e:
            raise Exception(f"Local LLM API error: {str(e)}")
    
    def _format_messages(self, messages: List[Dict[str, str]]) -> str:
        """Format messages for the prompt."""
        formatted = []
        for msg in messages:
            timestamp = msg.get('timestamp', 'Unknown time')
            sender = msg.get('from', 'Unknown')
            body = msg.get('body', '')
            formatted.append(f"[{timestamp}] {sender}: {body}")
        return "\n".join(formatted)


class LLMService:
    """LLM service factory and manager."""
    
    def __init__(self):
        self.provider = self._create_provider()
    
    def _create_provider(self) -> LLMProvider:
        """Create the appropriate LLM provider based on configuration."""
        provider_type = Config.LLM_PROVIDER.lower()
        
        if provider_type == 'openai':
            return OpenAIProvider()
        elif provider_type == 'claude':
            return ClaudeProvider()
        elif provider_type == 'gemini':
            return GeminiProvider()
        elif provider_type == 'local':
            return LocalLLMProvider()
        else:
            raise ValueError(
                f"Unsupported LLM provider: {provider_type}. "
                f"Supported providers: openai, claude, gemini, local"
            )
    
    def summarize_messages(self, messages: List[Dict[str, str]]) -> str:
        """Generate a summary of messages using the configured LLM provider."""
        if not messages:
            return "No messages to summarize."
        
        return self.provider.summarize(messages)
