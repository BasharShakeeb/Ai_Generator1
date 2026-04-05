"""
WebCraft AI — Configuration Module
===================================
Central configuration for all environment variables, model settings,
and application constants. Uses .env file for secrets.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from the same directory as this config file
_env_path = Path(__file__).parent / ".env"
load_dotenv(_env_path)


class Config:
    """Main application configuration."""

    # ── Flask ───────────────────────────────────────────────────────
    SECRET_KEY = os.getenv("SECRET_KEY", "webcraft-dev-secret-change-me")
    DEBUG = os.getenv("FLASK_DEBUG", "true").lower() == "true"

    # ── Hugging Face ────────────────────────────────────────────────
    HF_TOKEN = os.getenv("HF_TOKEN", "")
    USE_GPU = os.getenv("USE_GPU", "false").lower() == "true"

    # ── Database ────────────────────────────────────────────────────
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///webcraft.db")
    SQLALCHEMY_DATABASE_URI = DATABASE_URL
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # ── Redis ───────────────────────────────────────────────────────
    REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")

    # ── Upload Limits ───────────────────────────────────────────────
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB

    # ── Rate Limiting ───────────────────────────────────────────────
    RATE_LIMIT_DEFAULT = "200 per day"
    RATE_LIMIT_GENERATE = "50 per hour"

    # ── Paths ───────────────────────────────────────────────────────
    GENERATED_ASSETS_DIR = os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "static", "generated"
    )
    TEMPLATES_DIR = os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "templates"
    )


class ModelRegistry:
    """
    Central registry for all AI model identifiers.
    Change models here — every agent reads from this registry.
    ─────────────────────────────────────────────────────────
    NOTE: These must be models available on HF Inference Providers.
    Check availability at: https://huggingface.co/models?inference=warm
    """

    # ── NLP Pipeline ────────────────────────────────────────────────
    TRANSLATION_AR_EN = "Helsinki-NLP/opus-mt-ar-en"
    INTENT_CLASSIFIER = "facebook/bart-large-mnli"
    NER_MODEL = "dslim/bert-base-NER"

    # ── Text Generation (Chat Completion) ───────────────────────────
    TEXT_GENERATION = "Qwen/Qwen2.5-72B-Instruct"

    # ── Code Generation ─────────────────────────────────────────────
    CODE_GENERATION = "Qwen/Qwen2.5-Coder-32B-Instruct"

    # ── Image Generation ────────────────────────────────────────────
    IMAGE_GENERATION = "black-forest-labs/FLUX.1-schnell"

    # ── Summarization ───────────────────────────────────────────────
    SUMMARIZATION = "facebook/bart-large-cnn"


# ── Convenience exports ─────────────────────────────────────────────
HF_TOKEN = Config.HF_TOKEN
USE_GPU = Config.USE_GPU
