from __future__ import annotations
import os
from prab_bot.llm.base import LLMClient


class OpenAIClient(LLMClient):
    def __init__(self, model: str = "gpt-4o-mini"):
        try:
            from openai import OpenAI
        except Exception as e:
            raise RuntimeError("openai no está instalado. Instala: pip install -r requirements-llm.txt") from e

        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError("Falta OPENAI_API_KEY en el entorno.")
        self.client = OpenAI(api_key=api_key)
        self.model = model

    def generate(self, prompt: str) -> str:
        # ChatCompletions style via Responses API fallback
        resp = self.client.responses.create(
            model=self.model,
            input=prompt,
        )
        # The SDK returns structured output; simplest is to join text outputs
        parts = []
        for item in resp.output:
            if item.type == "message":
                for c in item.content:
                    if c.type == "output_text":
                        parts.append(c.text)
        return "".join(parts) if parts else str(resp)
