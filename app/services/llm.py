from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

from app.core.config import Settings


class LLMUnavailableError(RuntimeError):
    pass


@dataclass
class LLMResult:
    text: str
    provider: str
    model: str


class LLMService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.provider = settings.llm_provider.lower().strip()
        self.model = settings.llm_model

    def is_enabled(self) -> bool:
        if not self.settings.use_llm:
            return False
        return self._api_key() is not None

    def _api_key(self) -> str | None:
        if self.provider == 'gemini':
            return self.settings.gemini_api_key
        if self.provider == 'groq':
            return self.settings.groq_api_key
        if self.provider == 'openai':
            return self.settings.openai_api_key
        return None

    def _base_url(self) -> str | None:
        if self.provider == 'gemini':
            return 'https://generativelanguage.googleapis.com/v1beta/openai/'
        if self.provider == 'groq':
            return 'https://api.groq.com/openai/v1'
        return None

    def _client(self):
        api_key = self._api_key()
        if not api_key:
            raise LLMUnavailableError(f'Missing API key for provider {self.provider}.')
        try:
            from openai import OpenAI
        except Exception as exc:  # pragma: no cover
            raise LLMUnavailableError('The openai package is required for LLM calls.') from exc

        kwargs: dict[str, Any] = {'api_key': api_key}
        base_url = self._base_url()
        if base_url:
            kwargs['base_url'] = base_url
        return OpenAI(**kwargs)

    def generate_text(self, *, system_prompt: str, user_prompt: str, temperature: float | None = None) -> LLMResult:
        client = self._client()
        response = client.chat.completions.create(
            model=self.model,
            temperature=self.settings.llm_temperature if temperature is None else temperature,
            messages=[
                {'role': 'system', 'content': system_prompt},
                {'role': 'user', 'content': user_prompt},
            ],
        )
        text = response.choices[0].message.content or ''
        return LLMResult(text=text.strip(), provider=self.provider, model=self.model)

    def generate_json(self, *, system_prompt: str, user_prompt: str) -> dict[str, Any]:
        wrapped_prompt = (
            user_prompt
            + '\n\nReturn valid JSON only. Do not add markdown fences or explanatory text. '
            + 'If a field is unknown, return an empty string or an empty list.'
        )
        result = self.generate_text(system_prompt=system_prompt, user_prompt=wrapped_prompt)
        raw = result.text.strip()
        if raw.startswith('```'):
            raw = raw.strip('`')
            raw = raw.replace('json\n', '', 1)
        return json.loads(raw)
