"""Pure business logic for product attribute extraction (no Streamlit imports).

Uses NVIDIA NIM (OpenAI-compatible) with a vision-capable model.
"""
import base64
import json
import os
import re
import time
from datetime import datetime
from openai import OpenAI, APIStatusError

_NVIDIA_MODEL = os.getenv("NVIDIA_VISION_MODEL", "meta/llama-3.2-90b-vision-instruct")
_NVIDIA_BASE_URL = "https://integrate.api.nvidia.com/v1"

_DOMAIN_PROMPTS = {
    "Fashion": (
        "Extract fashion product attributes: category, subcategory, primary_color, "
        "secondary_colors, pattern, texture, material, style_tags (comma-separated), "
        "description (max 2 sentences), seo_keywords (5 keywords)."
    ),
    "Electronics": (
        "Extract electronics product attributes: category, subcategory, primary_color, "
        "secondary_colors, brand (if visible), type_tags, key_features (comma-separated), "
        "description (max 2 sentences), seo_keywords (5 keywords)."
    ),
    "Furniture": (
        "Extract furniture product attributes: category, subcategory, primary_color, "
        "secondary_colors, style (modern/classic/industrial/etc.), material, "
        "design_features (comma-separated), description (max 2 sentences), "
        "seo_keywords (5 keywords)."
    ),
    "Food": (
        "Extract food product attributes: category, subcategory (product_type), "
        "primary_color (packaging), secondary_colors, estimated_cuisine_origin, "
        "key_ingredients (visible, comma-separated), dietary_tags "
        "(vegan/gluten-free/organic/etc.), description (max 2 sentences), "
        "seo_keywords (5 keywords)."
    ),
    "Generic": (
        "Extract product attributes: category, subcategory, primary_color, "
        "secondary_colors, visible_features (comma-separated), style_or_type, "
        "condition (if applicable), description (max 2 sentences), seo_keywords (5 keywords)."
    ),
}

_REQUIRED_KEYS = [
    "category", "subcategory", "primary_color", "secondary_colors",
    "pattern", "texture", "material", "style_tags", "description", "seo_keywords",
]

_client_instance: OpenAI | None = None

def _client() -> OpenAI:
    global _client_instance
    if _client_instance is None:
        _client_instance = OpenAI(
            base_url=_NVIDIA_BASE_URL,
            api_key=os.environ["NVIDIA_API_KEY"],
        )
    return _client_instance

def _extract_json_object(text: str) -> dict | None:
    """Pull the first top-level JSON object out of a model response."""
    if not text:
        return None
    try:
        return json.loads(text)
    except (json.JSONDecodeError, ValueError):
        pass
    m = re.search(r"\{.*\}", text, re.DOTALL)
    if not m:
        return None
    try:
        return json.loads(m.group(0))
    except (json.JSONDecodeError, ValueError):
        return None

def _completion_with_retry(messages, max_tokens: int = 1024, max_attempts: int = 4):
    """Call NVIDIA NIM with exponential backoff on 429/503."""
    client = _client()
    last_err: Exception | None = None
    for attempt in range(max_attempts):
        try:
            return client.chat.completions.create(
                model=_NVIDIA_MODEL,
                messages=messages,
                max_tokens=max_tokens,
                temperature=0.15,
                top_p=1.0,
            )
        except APIStatusError as e:
            if e.status_code not in (429, 503) or attempt == max_attempts - 1:
                raise
            last_err = e
            time.sleep(2 ** attempt + 1)
    if last_err:
        raise last_err

def extract_product_attributes(image_bytes: bytes, filename: str, domain: str = "Generic") -> dict | None:
    """Extract product attributes from an image using NVIDIA NIM vision model.

    Returns a flat dict of attributes plus filename, domain, timestamp.
    Returns None if extraction fails.
    """
    domain_prompt = _DOMAIN_PROMPTS.get(domain, _DOMAIN_PROMPTS["Generic"])
    user_text = (
        f"Analyze this product image and extract attributes.\n\n{domain_prompt}\n\n"
        "Return ONLY a single flat JSON object (no markdown, no prose). "
        "Use empty string for fields that don't apply. Be concise and factual."
    )

    img_b64 = base64.b64encode(image_bytes).decode("ascii")
    messages = [
        {
            "role": "user",
            "content": [
                {"type": "text", "text": user_text},
                {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{img_b64}"}},
            ],
        }
    ]

    response = _completion_with_retry(messages, max_tokens=1024)
    text = response.choices[0].message.content or ""
    attributes = _extract_json_object(text)
    if not isinstance(attributes, dict):
        return None

    for key in _REQUIRED_KEYS:
        attributes.setdefault(key, "")
    attributes["filename"] = filename
    attributes["domain"] = domain
    attributes["timestamp"] = datetime.now().isoformat()
    return attributes
