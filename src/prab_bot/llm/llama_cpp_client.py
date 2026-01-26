from __future__ import annotations
from prab_bot.llm.base import LLMClient


class LlamaCppClient(LLMClient):
    def __init__(self, model_path: str, n_ctx: int = 4096, n_threads: int = 8, n_gpu_layers: int = 0):
        try:
            from llama_cpp import Llama
        except Exception as e:
            raise RuntimeError(
                "llama-cpp-python no está instalado. Instala: pip install -r requirements-llm.txt"
            ) from e

        self.llm = Llama(
            model_path=model_path,
            n_ctx=n_ctx,
            n_threads=n_threads,
            n_gpu_layers=n_gpu_layers,
            logits_all=False,
            verbose=False,
        )

    def generate(self, prompt: str) -> str:
        out = self.llm(
            prompt,
            max_tokens=600,
            temperature=0.2,
            top_p=0.9,
            stop=["</s>"],
        )
        return out["choices"][0]["text"]
