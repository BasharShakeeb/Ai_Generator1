"""
WebCraft AI — NLP Agent
========================
Handles:
  1. Language detection  (langdetect)
  2. Arabic → English translation  (Helsinki-NLP via InferenceClient)
  3. Prompt rewriting for clarity  (Qwen via chat completion)
  4. Intent classification — zero-shot  (BART-MNLI)
  5. Named Entity Recognition  (BERT-NER)
"""

from langdetect import detect, LangDetectException

from webcraft_ai.agents.base_agent import BaseAgent
from webcraft_ai.config import ModelRegistry

# ── Intents the system supports ──────────────────────────────────────
SUPPORTED_INTENTS = [
    "restaurant_website",
    "portfolio_website",
    "ecommerce_store",
    "landing_page",
    "blog_platform",
    "medical_clinic",
    "education_platform",
    "real_estate",
    "car_dealership",
    "gym_fitness",
    "travel_agency",
    "photography_studio",
]


class NLPAgent(BaseAgent):
    """
    Agent #1 — Natural Language Processing.
    Takes a raw user prompt and returns a structured intent object.
    """

    def __init__(self):
        super().__init__("nlp_agent")

    def run(self, prompt: str) -> dict:
        """Full NLP pipeline: detect → translate → rewrite → classify → NER."""

        # 1) Language detection
        lang = self._detect_language(prompt)

        # 2) Translation (AR → EN if needed)
        en_prompt = self._translate(prompt, lang)

        # 3) Rewrite the prompt for clarity
        rewritten = self._rewrite_prompt(en_prompt)

        # 4) Intent classification (zero-shot)
        intent, confidence = self._classify_intent(rewritten)

        # 5) Named Entity Recognition
        entities = self._extract_entities(rewritten)

        return {
            "original_prompt": prompt,
            "detected_language": lang,
            "translated_prompt": en_prompt,
            "rewritten_prompt": rewritten,
            "intent": intent,
            "confidence": confidence,
            "entities": entities,
        }

    # ── Step 1: Language Detection ───────────────────────────────────
    def _detect_language(self, text: str) -> str:
        try:
            lang = detect(text)
            self.logger.info(f"Detected language: {lang}")
            return lang
        except LangDetectException:
            self.logger.warning("Language detection failed, defaulting to 'en'")
            return "en"

    # ── Step 2: Translation AR → EN ──────────────────────────────────
    def _translate(self, text: str, lang: str) -> str:
        if lang != "ar":
            return text
        self.logger.info("Translating Arabic → English")
        return self.translate(ModelRegistry.TRANSLATION_AR_EN, text)

    # ── Step 3: Prompt Rewriting ─────────────────────────────────────
    def _rewrite_prompt(self, text: str) -> str:
        prompt = (
            "You are a web-design assistant. "
            "Rewrite this website request into a clear, professional specification. "
            "Keep it concise (2-3 sentences max). Return ONLY the rewritten text, "
            f"nothing else:\n\n{text}"
        )
        result = self.chat_completion(
            ModelRegistry.TEXT_GENERATION,
            prompt,
            max_tokens=150,
            temperature=0.7,
        )
        return result.strip() if result else text

    # ── Step 4: Intent Classification (zero-shot) ────────────────────
    def _classify_intent(self, text: str) -> tuple[str, float]:
        result = self.zero_shot_classify(
            ModelRegistry.INTENT_CLASSIFIER,
            text,
            SUPPORTED_INTENTS,
        )
        intent = result["labels"][0]
        confidence = round(result["scores"][0], 3)
        self.logger.info(f"Intent: {intent} (confidence: {confidence})")
        return intent, confidence

    # ── Step 5: Named Entity Recognition ─────────────────────────────
    def _extract_entities(self, text: str) -> dict:
        raw = self.token_classification(ModelRegistry.NER_MODEL, text)

        entities = {"locations": [], "organizations": [], "features": [], "misc": []}

        for ent in raw:
            group = ent.get("entity_group", "")
            word = ent.get("word", "").strip()
            if not word or word.startswith("##"):
                continue
            if group == "LOC":
                entities["locations"].append(word)
            elif group == "ORG":
                entities["organizations"].append(word)
            elif group == "PER":
                entities["misc"].append(word)
            else:
                entities["misc"].append(word)

        # Deduplicate
        for key in entities:
            entities[key] = list(dict.fromkeys(entities[key]))

        return entities
