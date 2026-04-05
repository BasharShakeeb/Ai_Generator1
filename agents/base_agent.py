"""
WebCraft AI — Base Agent
=========================
Abstract base class that all agents inherit from.
Provides shared HF InferenceClient + logging.
Uses the modern huggingface_hub InferenceClient (2025+).
"""

import json
import logging
import re
from abc import ABC, abstractmethod

from huggingface_hub import InferenceClient

from webcraft_ai.config import Config

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """
    Every agent extends this class. It provides:
      - self.client      : HF InferenceClient for text/image tasks
      - _safe_json()     : Extract JSON from LLM text output
    """

    def __init__(self, name: str):
        self.name = name
        self.logger = logging.getLogger(f"agent.{name}")

        # Modern HF InferenceClient — works with free tier credits
        self.client = InferenceClient(token=Config.HF_TOKEN)

    # ── Text Generation (chat-style) ─────────────────────────────────

    def chat_completion(self, model_id: str, prompt: str, max_tokens: int = 300, temperature: float = 0.7) -> str:
        """
        Generate text using HF chat completion API.
        Returns the generated text string.
        """
        self.logger.info(f"[{self.name}] Chat completion: {model_id}")
        try:
            response = self.client.chat_completion(
                model=model_id,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=max_tokens,
                temperature=temperature,
            )
            return response.choices[0].message.content
        except Exception as e:
            self.logger.error(f"[{self.name}] Chat completion failed: {e}")
            return ""

    # ── Zero-Shot Classification ─────────────────────────────────────

    def zero_shot_classify(self, model_id: str, text: str, labels: list[str]) -> dict:
        """
        Zero-shot classification via HF API.
        Returns: {"labels": [...], "scores": [...]}
        """
        self.logger.info(f"[{self.name}] Zero-shot classify: {model_id}")
        try:
            result = self.client.zero_shot_classification(
                text=text,
                labels=labels,
                model=model_id,
            )
            # result is a list of dicts with 'label' and 'score'
            labels_sorted = [r["label"] for r in result]
            scores_sorted = [r["score"] for r in result]
            return {"labels": labels_sorted, "scores": scores_sorted}
        except Exception as e:
            self.logger.error(f"[{self.name}] Zero-shot classify failed: {e}")
            return {"labels": labels[:1], "scores": [0.5]}

    # ── Translation ──────────────────────────────────────────────────

    def translate(self, model_id: str, text: str) -> str:
        """Translate text using an HF translation model."""
        self.logger.info(f"[{self.name}] Translation: {model_id}")
        try:
            result = self.client.translation(text=text, model=model_id)
            return result.translation_text
        except Exception as e:
            self.logger.error(f"[{self.name}] Translation failed: {e}")
            return text

    # ── NER (Token Classification) ───────────────────────────────────

    def token_classification(self, model_id: str, text: str) -> list[dict]:
        """Run NER / token classification."""
        self.logger.info(f"[{self.name}] Token classification: {model_id}")
        try:
            result = self.client.token_classification(text=text, model=model_id)
            return [{"entity_group": r.entity_group, "word": r.word, "score": r.score} for r in result]
        except Exception as e:
            self.logger.error(f"[{self.name}] Token classification failed: {e}")
            return []

    # ── Image Generation ─────────────────────────────────────────────

    def generate_image(self, model_id: str, prompt: str) -> bytes:
        """Generate an image and return raw bytes."""
        self.logger.info(f"[{self.name}] Image generation: {model_id}")
        image = self.client.text_to_image(prompt=prompt, model=model_id)
        # image is a PIL Image, convert to bytes
        import io
        buffer = io.BytesIO()
        image.save(buffer, format="PNG")
        buffer.seek(0)
        return buffer.read()

    # ── JSON Extraction Helper ───────────────────────────────────────

    @staticmethod
    def _safe_json(text: str, fallback: dict | None = None) -> dict:
        """Extract the first JSON object from LLM text output."""
        match = re.search(r'\{.*\}', text, re.DOTALL)
        if match:
            try:
                return json.loads(match.group())
            except json.JSONDecodeError:
                pass
        return fallback or {}

    @abstractmethod
    def run(self, *args, **kwargs):
        """Each agent must implement run()."""
        ...
