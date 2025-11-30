"""LLM Service for KIMI API integration.

This service provides a wrapper around the KIMI (Moonshot) LLM API for
natural language processing tasks including text parsing and query handling.

Requirements: 2.1, 6.1
"""
import json
import logging
from typing import Optional, Dict, Any, List

import httpx

from app.core.config import settings


logger = logging.getLogger(__name__)


class LLMServiceError(Exception):
    """Base exception for LLM service errors."""
    pass


class LLMTimeoutError(LLMServiceError):
    """Raised when LLM API request times out."""
    pass


class LLMQuotaExceededError(LLMServiceError):
    """Raised when LLM API quota is exceeded."""
    pass


class LLMService:
    """Service for interacting with KIMI (Moonshot) LLM API.
    
    This service handles:
    - API authentication and configuration
    - Chat completion requests
    - Error handling and retries
    
    Attributes:
        api_key: KIMI API key
        base_url: KIMI API base URL
        model: Model name to use (default: moonshot-v1-8k)
        timeout: Request timeout in seconds
    """
    
    DEFAULT_MODEL = "moonshot-v1-8k"
    DEFAULT_TIMEOUT = 30.0
    DEFAULT_MAX_TOKENS = 2000
    DEFAULT_TEMPERATURE = 0.3
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model: Optional[str] = None,
        timeout: Optional[float] = None,
    ):
        """Initialize LLM service with configuration.
        
        Args:
            api_key: KIMI API key (defaults to settings.KIMI_API_KEY)
            base_url: API base URL (defaults to settings.KIMI_API_BASE_URL)
            model: Model name (defaults to moonshot-v1-8k)
            timeout: Request timeout in seconds
        """
        self.api_key = api_key or settings.KIMI_API_KEY
        self.base_url = (base_url or settings.KIMI_API_BASE_URL).rstrip("/")
        self.model = model or self.DEFAULT_MODEL
        self.timeout = timeout or self.DEFAULT_TIMEOUT
        
        if not self.api_key:
            logger.warning("KIMI API key not configured")
    
    @property
    def _headers(self) -> Dict[str, str]:
        """Get HTTP headers for API requests."""
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
    
    async def chat_completion(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        response_format: Optional[Dict[str, str]] = None,
    ) -> Dict[str, Any]:
        """Send a chat completion request to KIMI API.
        
        Args:
            messages: List of message dicts with 'role' and 'content' keys
            temperature: Sampling temperature (0-1, lower = more deterministic)
            max_tokens: Maximum tokens in response
            response_format: Optional format specification (e.g., {"type": "json_object"})
            
        Returns:
            API response dict containing the completion
            
        Raises:
            LLMTimeoutError: If request times out
            LLMQuotaExceededError: If API quota is exceeded
            LLMServiceError: For other API errors
        """
        if not self.api_key:
            raise LLMServiceError("KIMI API key not configured")
        
        url = f"{self.base_url}/chat/completions"
        
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature or self.DEFAULT_TEMPERATURE,
            "max_tokens": max_tokens or self.DEFAULT_MAX_TOKENS,
        }
        
        if response_format:
            payload["response_format"] = response_format
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    url,
                    headers=self._headers,
                    json=payload,
                )
                
                if response.status_code == 429:
                    raise LLMQuotaExceededError("API quota exceeded")
                
                if response.status_code != 200:
                    error_detail = response.text
                    logger.error(f"LLM API error: {response.status_code} - {error_detail}")
                    raise LLMServiceError(f"API error: {response.status_code}")
                
                return response.json()
                
        except httpx.TimeoutException as e:
            logger.error(f"LLM API timeout: {e}")
            raise LLMTimeoutError("Request timed out") from e
        except httpx.RequestError as e:
            logger.error(f"LLM API request error: {e}")
            raise LLMServiceError(f"Request failed: {e}") from e
    
    async def generate_text(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> str:
        """Generate text from a prompt.
        
        Convenience method for simple text generation.
        
        Args:
            prompt: User prompt
            system_prompt: Optional system prompt for context
            temperature: Sampling temperature
            max_tokens: Maximum tokens in response
            
        Returns:
            Generated text content
        """
        messages = []
        
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        
        messages.append({"role": "user", "content": prompt})
        
        response = await self.chat_completion(
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        
        return response["choices"][0]["message"]["content"]
    
    async def generate_json(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Generate JSON response from a prompt.
        
        Uses JSON response format to ensure valid JSON output.
        
        Args:
            prompt: User prompt
            system_prompt: Optional system prompt for context
            temperature: Sampling temperature
            max_tokens: Maximum tokens in response
            
        Returns:
            Parsed JSON dict
            
        Raises:
            LLMServiceError: If response is not valid JSON
        """
        messages = []
        
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        
        messages.append({"role": "user", "content": prompt})
        
        response = await self.chat_completion(
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            response_format={"type": "json_object"},
        )
        
        content = response["choices"][0]["message"]["content"]
        
        try:
            return json.loads(content)
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM JSON response: {content}")
            raise LLMServiceError(f"Invalid JSON response: {e}") from e
    
    def is_configured(self) -> bool:
        """Check if the LLM service is properly configured.
        
        Returns:
            True if API key is set, False otherwise
        """
        return bool(self.api_key)
