"""
Model Initialization File

This file configures the LLM model to be used throughout the application.
It uses environment variables for flexible switching between providers and models.

Supported Providers:
- 'openai': Uses OpenAI API (requires OPENAI_API_KEY)
- 'google_genai': Uses Google Generative AI (requires GOOGLE_API_KEY)
"""

import os
from pathlib import Path
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

# Find project root and load .env
# Go up two directories from this file (utils/ -> src/ -> root)
project_root = Path(__file__).resolve().parent.parent.parent
load_dotenv(dotenv_path=project_root / ".env", override=True)

# Get configuration from environment variables with defaults
MODEL_PROVIDER = os.getenv("MODEL_PROVIDER", "openai").lower()
MODEL_NAME = os.getenv("MODEL_NAME")

# Set model name based on provider if not specified
if not MODEL_NAME:
    if MODEL_PROVIDER == "openai":
        MODEL_NAME = "gpt-4-turbo"
    elif MODEL_PROVIDER == "google_genai":
        MODEL_NAME = "gemini-2.0-flash-exp"
    else:
        MODEL_NAME = "gpt-4-turbo"  # Default fallback

# Validate API keys
if MODEL_PROVIDER == "openai":
    if not os.getenv("OPENAI_API_KEY"):
        raise ValueError(
            "OPENAI_API_KEY is not set in .env file. "
            "Please add your OpenAI API key to the .env file."
        )
elif MODEL_PROVIDER == "google_genai":
    if not os.getenv("GOOGLE_API_KEY"):
        raise ValueError(
            "GOOGLE_API_KEY is not set in .env file. "
            "Please add your Google API key to the .env file."
        )
else:
    raise ValueError(
        f"Unknown MODEL_PROVIDER: {MODEL_PROVIDER}. "
        "Supported providers: 'openai', 'google_genai'"
    )

print(f"Initializing {MODEL_PROVIDER} with model: {MODEL_NAME}")

# Initialize and export the model
# init_chat_model handles the provider mapping automatically
model = init_chat_model(
    model=MODEL_NAME,
    model_provider=MODEL_PROVIDER,
    temperature=0
)
