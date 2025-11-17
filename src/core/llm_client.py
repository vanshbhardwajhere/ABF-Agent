# abf-agent/src/core/llm_client.py

import os
import json
import logging
import re
import time
from typing import Optional
from src.core.config import LLM_MODEL

# -------------------------------------------------------
# Load .env (CRITICAL)
# -------------------------------------------------------
from dotenv import load_dotenv
load_dotenv()

logger = logging.getLogger("LLMClient")
logger.setLevel(logging.INFO)

# -------------------------------------------------------
# Read environment variables
# -------------------------------------------------------
API_KEY = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
USE_LLM = os.getenv("USE_LLM", "false").lower() in ("1", "true", "yes")

logger.info(f"LLM_CONFIG: USE_LLM={USE_LLM}, API_KEY_FOUND={API_KEY is not None}")

# -------------------------------------------------------
# Load Gemini SDK
# -------------------------------------------------------
genai = None
try:
    import google.generativeai as genai
    if API_KEY:
        genai.configure(api_key=API_KEY)
        logger.info("google.generativeai imported & configured successfully.")
    else:
        logger.warning("Gemini SDK imported but API_KEY is missing!")
except Exception as e:
    logger.error(f"Failed to import google.generativeai: {e}")
    genai = None

# -------------------------------------------------------
# Is LLM Ready?
# -------------------------------------------------------
def is_configured() -> bool:
    ok = USE_LLM and (API_KEY is not None) and (genai is not None)
    logger.info(f"LLM is_configured() = {ok}")
    return ok

# -------------------------------------------------------
# Helpers
# -------------------------------------------------------
def _clean_json_block(text: str) -> str:
    text = re.sub(r"```json", "", text, flags=re.I)
    text = re.sub(r"```", "", text)
    return text.strip()


def _extract_text_from_response(resp):
    """Extract the text output from Gemini response safely."""
    
    # New-style SDK: resp.text
    if hasattr(resp, "text") and resp.text:
        return resp.text

    # If parts exist
    if hasattr(resp, "candidates"):
        try:
            return resp.candidates[0].content.parts[0].text
        except:
            pass

    # Fallback stringify
    return str(resp)

# -------------------------------------------------------
# TEXT GENERATION (Correct 2025 API)
# -------------------------------------------------------
def generate_text(
    prompt: str,
    model: LLM_MODEL,
    max_output_tokens: int = 1024,
    temperature: float = 0.0,
    retries: int = 2
) -> str:

    if not is_configured():
        raise RuntimeError("Gemini not configured. Set GEMINI_API_KEY & USE_LLM=true.")

    for attempt in range(retries + 1):
        try:
            # NEW 2025 API:
            gemini_model = genai.GenerativeModel(model)

            resp = gemini_model.generate_content(
                prompt,
                generation_config={
                    "temperature": temperature,
                    "max_output_tokens": max_output_tokens,
                }
            )

            text = _extract_text_from_response(resp)
            return text.strip()

        except Exception as e:
            logger.warning(f"Gemini call failed (attempt {attempt+1}/{retries}): {e}")
            time.sleep(0.8)

    raise RuntimeError("Gemini call failed after retries.")

# -------------------------------------------------------
# STRUCTURED JSON GENERATION
# -------------------------------------------------------
def generate_structured(
    prompt: str,
    JSON_schema_hint: Optional[str] = None,
    model: str = LLM_MODEL,
    max_output_tokens: int = 1024,
    temperature: float = 0.0
) -> dict:

    combined_prompt = prompt
    if JSON_schema_hint:
        combined_prompt += f"\n\nReturn ONLY a valid JSON object matching this schema:\n{JSON_schema_hint}"

    raw_output = generate_text(
        combined_prompt,
        model=model,
        max_output_tokens=max_output_tokens,
        temperature=temperature
    )

    cleaned = _clean_json_block(raw_output)

    # Attempt to extract JSON
    start = cleaned.find("{")
    end = cleaned.rfind("}")

    if start != -1 and end != -1:
        try:
            return json.loads(cleaned[start:end + 1])
        except Exception as e:
            logger.warning(f"Structured JSON parsing failed: {e}")

    # Backup: return raw
    return {"raw": raw_output}
