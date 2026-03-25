"""Base agent and LLM client interface for AgentSLR.

Provides a unified LLM interface supporting:
- OpenAI-compatible APIs (GPT-4, Claude via proxy, Mistral, local vLLM)
- Mock mode for testing without API keys
- Structured JSON output parsing
- Chain-of-thought prompting
"""

import json
import os
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional

from .config import LLMConfig


@dataclass
class LLMResponse:
    """Response from an LLM call."""
    content: str
    model: str = ""
    usage: Dict[str, int] = None
    raw: Any = None

    def parse_json(self) -> dict:
        """Parse JSON from response content."""
        text = self.content.strip()
        # Handle markdown code blocks
        if text.startswith("```"):
            lines = text.split("\n")
            text = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])
        return json.loads(text)


class LLMClient:
    """OpenAI-compatible LLM client.

    In production: calls real API. In tests: uses mock responses.
    """

    def __init__(self, config: Optional[LLMConfig] = None, mock_fn: Optional[Callable] = None):
        self.config = config or LLMConfig()
        self._mock_fn = mock_fn

    def complete(
        self,
        prompt: str,
        system: str = "",
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        json_mode: bool = False,
    ) -> LLMResponse:
        """Send a completion request.

        Args:
            prompt: User message content.
            system: System message.
            temperature: Override default temperature.
            max_tokens: Override default max_tokens.
            json_mode: Request JSON output format.

        Returns:
            LLMResponse with content.
        """
        if self._mock_fn:
            content = self._mock_fn(prompt, system)
            return LLMResponse(content=content, model="mock")

        return self._call_api(prompt, system, temperature, max_tokens, json_mode)

    def _call_api(
        self, prompt: str, system: str,
        temperature: Optional[float], max_tokens: Optional[int],
        json_mode: bool,
    ) -> LLMResponse:
        """Call real OpenAI-compatible API."""
        try:
            import openai
            client = openai.OpenAI(
                api_key=self.config.api_key or os.environ.get("OPENAI_API_KEY", ""),
                base_url=self.config.api_base,
                timeout=self.config.timeout,
            )

            messages = []
            if system:
                messages.append({"role": "system", "content": system})
            messages.append({"role": "user", "content": prompt})

            kwargs = {
                "model": self.config.model,
                "messages": messages,
                "temperature": temperature or self.config.temperature,
                "max_tokens": max_tokens or self.config.max_tokens,
            }
            if json_mode:
                kwargs["response_format"] = {"type": "json_object"}

            response = client.chat.completions.create(**kwargs)
            return LLMResponse(
                content=response.choices[0].message.content,
                model=response.model,
                usage={
                    "prompt_tokens": response.usage.prompt_tokens,
                    "completion_tokens": response.usage.completion_tokens,
                },
                raw=response,
            )
        except ImportError:
            raise RuntimeError(
                "openai package required for API calls. "
                "Install with: pip install openai"
            )


class BaseAgent:
    """Base class for AgentSLR pipeline agents."""

    def __init__(self, client: LLMClient, name: str = "agent"):
        self.client = client
        self.name = name
        self._log: List[dict] = []

    def _call_llm(
        self,
        prompt: str,
        system: str = "",
        json_mode: bool = False,
    ) -> LLMResponse:
        """Call LLM and log the interaction."""
        response = self.client.complete(prompt, system, json_mode=json_mode)
        self._log.append({
            "agent": self.name,
            "prompt_preview": prompt[:200],
            "response_preview": response.content[:200],
        })
        return response

    def get_log(self) -> List[dict]:
        return self._log
