"""
LLM client abstraction supporting multiple providers
"""
import os
from typing import Optional, List, Dict, Any
from dataclasses import dataclass
import requests
from .schema import LLMConfig


class LLMError(Exception):
    """Base exception for LLM errors"""
    pass


class LLMConnectionError(LLMError):
    """Connection error to LLM provider"""
    pass


class LLMResponseError(LLMError):
    """Error parsing LLM response"""
    pass


@dataclass
class LLMResult:
    """Result from LLM generation"""
    content: str
    provider: str
    model: str
    meta: Dict[str, Any]


class LLMClient:
    """Unified LLM client for DeepSeek and Ollama"""
    
    def __init__(self, config: LLMConfig):
        self.config = config
    
    def chat(self, messages: List[Dict[str, str]], model: Optional[str] = None, 
             temperature: Optional[float] = None) -> LLMResult:
        """
        Generate text using the configured LLM provider
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            model: Optional model override
            temperature: Optional temperature override
            
        Returns:
            LLMResult with content and metadata
            
        Raises:
            LLMConnectionError: If connection to provider fails
            LLMResponseError: If response parsing fails
        """
        model_name = model or self.config.model_name
        temp = temperature if temperature is not None else self.config.temperature
        
        if self.config.provider == "deepseek":
            return self._chat_deepseek(messages, model_name, temp)
        elif self.config.provider == "ollama":
            return self._chat_ollama(messages, model_name, temp)
        else:
            raise ValueError(f"Unknown provider: {self.config.provider}")
    
    def generate(self, prompt: str, system_prompt: str, temperature: Optional[float] = None) -> str:
        """
        Legacy generate method for backward compatibility
        
        Args:
            prompt: The user prompt
            system_prompt: The system prompt
            temperature: Optional temperature override
            
        Returns:
            Generated text response
        """
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ]
        
        result = self.chat(messages, temperature=temperature)
        return result.content
    
    def _chat_deepseek(self, messages: List[Dict[str, str]], model: str, temperature: float) -> LLMResult:
        """Generate using DeepSeek (OpenAI-compatible API)"""
        url = f"{self.config.base_url}/chat/completions"
        
        if not self.config.api_key:
            raise LLMConnectionError("DeepSeek API key not configured")
        
        headers = {
            "Authorization": f"Bearer {self.config.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": self.config.max_tokens,
            "stream": False
        }
        
        try:
            response = requests.post(url, json=payload, headers=headers, timeout=60)
            response.raise_for_status()
        except requests.exceptions.Timeout:
            raise LLMConnectionError(f"Request to DeepSeek timed out after 60s")
        except requests.exceptions.ConnectionError as e:
            raise LLMConnectionError(f"Failed to connect to DeepSeek: {str(e)}")
        except requests.exceptions.HTTPError as e:
            raise LLMConnectionError(f"DeepSeek HTTP error {response.status_code}: {response.text}")
        except Exception as e:
            raise LLMConnectionError(f"Unexpected error connecting to DeepSeek: {str(e)}")
        
        try:
            data = response.json()
            content = data["choices"][0]["message"]["content"]
            
            # Check for reasoning content (for deepseek-reasoner model)
            reasoning_content = data["choices"][0]["message"].get("reasoning_content", "")
            
            meta = {
                "usage": data.get("usage", {}),
                "finish_reason": data["choices"][0].get("finish_reason", ""),
                "reasoning_content": reasoning_content
            }
            
            return LLMResult(
                content=content,
                provider="deepseek",
                model=model,
                meta=meta
            )
        except (KeyError, IndexError, ValueError) as e:
            raise LLMResponseError(f"Failed to parse DeepSeek response: {str(e)}")
    
    def _chat_ollama(self, messages: List[Dict[str, str]], model: str, temperature: float) -> LLMResult:
        """Generate using Ollama"""
        url = f"{self.config.base_url}/api/chat"
        
        payload = {
            "model": model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": temperature
            }
        }
        
        try:
            response = requests.post(url, json=payload, timeout=120)
            response.raise_for_status()
        except requests.exceptions.Timeout:
            raise LLMConnectionError(f"Request to Ollama timed out after 120s")
        except requests.exceptions.ConnectionError as e:
            raise LLMConnectionError(
                f"Failed to connect to Ollama at {self.config.base_url}. "
                f"Is Ollama running? Error: {str(e)}"
            )
        except requests.exceptions.HTTPError as e:
            raise LLMConnectionError(f"Ollama HTTP error {response.status_code}: {response.text}")
        except Exception as e:
            raise LLMConnectionError(f"Unexpected error connecting to Ollama: {str(e)}")
        
        try:
            data = response.json()
            content = data["message"]["content"]
            
            meta = {
                "done": data.get("done", False),
                "total_duration": data.get("total_duration", 0),
                "load_duration": data.get("load_duration", 0),
                "prompt_eval_count": data.get("prompt_eval_count", 0),
                "eval_count": data.get("eval_count", 0)
            }
            
            return LLMResult(
                content=content,
                provider="ollama",
                model=model,
                meta=meta
            )
        except (KeyError, ValueError) as e:
            raise LLMResponseError(f"Failed to parse Ollama response: {str(e)}")


def create_llm_client_from_env() -> LLMClient:
    """Create LLM client from environment variables"""
    from dotenv import load_dotenv
    load_dotenv()
    
    provider = os.getenv("DEFAULT_PROVIDER", "ollama")
    
    if provider == "deepseek":
        config = LLMConfig(
            provider="deepseek",
            model_name=os.getenv("DEFAULT_MODEL_DEEPSEEK", "deepseek-reasoner"),
            api_key=os.getenv("DEEPSEEK_API_KEY"),
            base_url=os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1")
        )
    else:  # ollama
        config = LLMConfig(
            provider="ollama",
            model_name=os.getenv("DEFAULT_MODEL_OLLAMA", "llama3.1:8b"),
            base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        )
    
    return LLMClient(config)


def self_test():
    """
    Self-test function to verify LLM connectivity
    Call this manually to test your LLM setup
    """
    print("🧪 Council of AI - LLM Connectivity Test\n")
    
    client = create_llm_client_from_env()
    print(f"Provider: {client.config.provider}")
    print(f"Model: {client.config.model_name}")
    print(f"Base URL: {client.config.base_url}\n")
    
    test_messages = [
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Say 'Hello, Council!' in exactly 2 words."}
    ]
    
    try:
        print("Sending test request...")
        result = client.chat(test_messages, temperature=0.1)
        
        print("✅ Success!\n")
        print(f"Response: {result.content}")
        print(f"\nMetadata: {result.meta}")
        
        if result.meta.get("reasoning_content"):
            print(f"\nReasoning: {result.meta['reasoning_content']}")
        
        return True
    except LLMError as e:
        print(f"❌ Error: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False


if __name__ == "__main__":
    # Run self-test when module is executed directly
    self_test()
