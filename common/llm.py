"""Thin wrapper around an OpenAI-compatible chat API."""
import os


def get_client():
    """Return (client, model). Configuration comes from environment variables."""
    key, model = os.getenv("LLM_API_KEY"), os.getenv("LLM_MODEL")
    if not key or not model:
        raise SystemExit("Set LLM_API_KEY and LLM_MODEL (see .env.example).")
    from openai import OpenAI
    client = OpenAI(api_key=key, base_url=os.getenv("LLM_BASE_URL") or None,
                    timeout=30, max_retries=2)
    return client, model
