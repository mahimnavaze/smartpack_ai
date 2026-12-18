"""Google Gemini multimodal food analysis and explanation generator."""

from __future__ import annotations

import io
import json
import re
from typing import Any

from PIL import Image

from src.config import (
    ACIDITY_LEVELS,
    FOOD_CATEGORIES,
    LEVELS_LMH,
    get_settings,
)

try:
    from google import genai
    from google.genai import types as genai_types
except ImportError:  # pragma: no cover
    genai = None  # type: ignore[assignment]
    genai_types = None  # type: ignore[assignment]

try:
    import google.generativeai as legacy_genai  # type: ignore[import-not-found]
except ImportError:  # pragma: no cover
    legacy_genai = None


class VisionAIError(Exception):
    """Raised when Gemini food analysis cannot produce a valid result."""


FOOD_ANALYSIS_PROMPT = """You are a food science and food-service packaging expert.
Analyze the provided food image and/or text description to determine the food's physical and chemical characteristics relevant to packaging selection.

Return ONLY valid JSON (no markdown code fences, no backticks, no commentary before or after) matching this exact schema:
{
  "food_name": "short descriptive dish name",
  "category": "one of: liquid | semi-liquid | semi-solid | dry | fried | baked | frozen | dessert | mixed",
  "is_complex_dish": true or false,
  "components": ["list", "of", "distinct", "components"],
  "moisture_level": "low | medium | high",
  "oil_fat_level": "low | medium | high",
  "acidity": "low | neutral | high",
  "spiciness": "low | medium | high",
  "steam_or_condensation_risk": "low | medium | high",
  "confidence": 0.0 to 1.0,
  "notes": "brief packaging-relevant observations"
}

Rules:
- If both an image and a text description are provided and they conflict (for example, image shows one item while text adds gravy, sides, or extra items), prefer the combination of both and explicitly describe the conflict in "notes".
- For mixed meals (e.g., thali, combo box, biryani with raita/salan), set "is_complex_dish": true and list all visible/described components.
- Estimate "steam_or_condensation_risk" based on moisture, fried crispiness sensitivity, or cold condensation.
- Output strictly valid JSON only."""


RETRY_REPAIR_PROMPT = """Your previous response was not valid JSON or missed required fields.
Respond ONLY with a single raw JSON object (no markdown ``` fences, no extra text) using the exact required keys:
food_name, category, is_complex_dish, components, moisture_level, oil_fat_level, acidity, spiciness, steam_or_condensation_risk, confidence, notes."""


def _strip_code_fences(raw_text: str) -> str:
    """Remove markdown code fences if the model wrapped JSON in ``` blocks."""
    cleaned = raw_text.strip()
    fence_match = re.match(r"^```(?:json)?\s*(.*?)\s*```$", cleaned, flags=re.DOTALL | re.IGNORECASE)
    if fence_match:
        return fence_match.group(1).strip()
    return cleaned


def _extract_json_object(raw_text: str) -> dict[str, Any]:
    """Parse JSON safely from model output, stripping fences or stray surrounding text."""
    cleaned = _strip_code_fences(raw_text)
    try:
        parsed = json.loads(cleaned)
        if isinstance(parsed, dict):
            return parsed
    except json.JSONDecodeError:
        pass

    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start != -1 and end != -1 and end > start:
        candidate = cleaned[start : end + 1]
        parsed = json.loads(candidate)
        if isinstance(parsed, dict):
            return parsed

    raise ValueError("No valid JSON object found in model output.")


def _normalize_choice(value: Any, allowed: tuple[str, ...], default: str) -> str:
    """Normalize a categorical string against allowed values."""
    text = str(value or "").strip().lower()
    if text in allowed:
        return text
    for option in allowed:
        if option in text:
            return option
    return default


def validate_and_normalize_food_profile(raw: dict[str, Any]) -> dict[str, Any]:
    """Validate and normalize parsed Gemini food attributes into canonical schema."""
    food_name = str(raw.get("food_name") or "").strip()
    if not food_name:
        raise ValueError("Missing food_name in AI response.")

    raw_components = raw.get("components", [])
    if isinstance(raw_components, str):
        components = [c.strip() for c in raw_components.split(",") if c.strip()]
    elif isinstance(raw_components, list):
        components = [str(c).strip() for c in raw_components if str(c).strip()]
    else:
        components = []

    if not components:
        components = [food_name]

    try:
        confidence = float(raw.get("confidence", 0.75))
    except (TypeError, ValueError):
        confidence = 0.75
    confidence = max(0.0, min(1.0, round(confidence, 2)))

    category = _normalize_choice(raw.get("category"), FOOD_CATEGORIES, "mixed")
    is_complex = bool(raw.get("is_complex_dish", len(components) > 1 or category == "mixed"))

    return {
        "food_name": food_name,
        "category": category,
        "is_complex_dish": is_complex,
        "components": components,
        "moisture_level": _normalize_choice(raw.get("moisture_level"), LEVELS_LMH, "medium"),
        "oil_fat_level": _normalize_choice(raw.get("oil_fat_level"), LEVELS_LMH, "medium"),
        "acidity": _normalize_choice(raw.get("acidity"), ACIDITY_LEVELS, "neutral"),
        "spiciness": _normalize_choice(raw.get("spiciness"), LEVELS_LMH, "medium"),
        "steam_or_condensation_risk": _normalize_choice(
            raw.get("steam_or_condensation_risk"), LEVELS_LMH, "medium"
        ),
        "confidence": confidence,
        "notes": str(raw.get("notes") or "").strip(),
    }


def _prepare_image_bytes(image: Image.Image) -> tuple[bytes, str]:
    """Convert a PIL image to RGB JPEG bytes for Gemini multimodal calls."""
    rgb_image = image.convert("RGB")
    buffer = io.BytesIO()
    rgb_image.save(buffer, format="JPEG", quality=90)
    return buffer.getvalue(), "image/jpeg"


def _call_gemini(
    prompt_text: str,
    image: Image.Image | None = None,
    expect_json: bool = False,
) -> str:
    """Invoke Gemini via `google-genai` (preferred) or legacy `google-generativeai`."""
    settings = get_settings()
    if not settings.has_gemini:
        raise VisionAIError(
            "GEMINI_API_KEY is missing or still set to a placeholder in `.env`."
        )

    if genai is not None and genai_types is not None:
        client = genai.Client(api_key=settings.gemini_api_key)
        contents: list[Any] = [prompt_text]
        if image is not None:
            img_bytes, mime_type = _prepare_image_bytes(image)
            contents.append(genai_types.Part.from_bytes(data=img_bytes, mime_type=mime_type))

        config_kwargs: dict[str, Any] = {"temperature": 0.2}
        if expect_json:
            config_kwargs["response_mime_type"] = "application/json"

        response = client.models.generate_content(
            model=settings.gemini_model,
            contents=contents,
            config=genai_types.GenerateContentConfig(**config_kwargs),
        )
        text = getattr(response, "text", None) or ""
        if not text.strip():
            raise VisionAIError("Gemini returned an empty response.")
        return text

    if legacy_genai is not None:
        legacy_genai.configure(api_key=settings.gemini_api_key)
        model = legacy_genai.GenerativeModel(settings.gemini_model)
        parts: list[Any] = [prompt_text]
        if image is not None:
            parts.append(image.convert("RGB"))
        response = model.generate_content(parts)
        text = getattr(response, "text", None) or ""
        if not text.strip():
            raise VisionAIError("Gemini returned an empty response.")
        return text

    raise VisionAIError(
        "Neither `google-genai` nor `google-generativeai` is installed."
    )


def analyze_food_with_gemini(
    image: Image.Image | None = None,
    description: str | None = None,
    context: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Analyze a food image and/or text description with Gemini, retrying once on bad JSON.

    Args:
        image: Optional PIL image from camera or file upload.
        description: Optional user text description of the dish.
        context: Optional serving/delivery context dictionary.

    Returns:
        Normalized food attribute dictionary.

    Raises:
        VisionAIError: If input is empty, API fails, or JSON parsing fails after one retry.
    """
    clean_desc = (description or "").strip()
    if image is None and not clean_desc:
        raise VisionAIError("Provide a food photo, a description, or both before analyzing.")

    prompt_parts = [FOOD_ANALYSIS_PROMPT]
    if clean_desc:
        prompt_parts.append(f"\nUser food description:\n{clean_desc}")
    else:
        prompt_parts.append("\nUser food description: (none provided, analyze from image)")

    if context:
        prompt_parts.append(
            f"\nServing & logistics context (for awareness): "
            f"serving_temp={context.get('serving_temp')}, "
            f"usage={context.get('usage')}, "
            f"expected_hours={context.get('expected_hours')}"
        )

    base_prompt = "\n".join(prompt_parts)
    last_error: Exception | None = None

    for attempt in range(2):
        prompt = base_prompt if attempt == 0 else f"{base_prompt}\n\n{RETRY_REPAIR_PROMPT}"
        try:
            raw_text = _call_gemini(prompt, image=image, expect_json=True)
            parsed = _extract_json_object(raw_text)
            return validate_and_normalize_food_profile(parsed)
        except VisionAIError:
            raise
        except Exception as exc:
            last_error = exc

    raise VisionAIError(
        f"Could not parse a valid food profile from Gemini after 2 attempts: {last_error}"
    )


def generate_top_choice_explanation(
    food_profile: dict[str, Any],
    context: dict[str, Any],
    top_recommendation: dict[str, Any],
) -> str:
    """Ask Gemini for a concise 2-3 sentence explanation for why the top material fits.

    Falls back to a clear deterministic explanation if Gemini is unavailable or fails.
    """
    mat_name = top_recommendation.get("material_name", "Recommended Material")
    reasons = "; ".join(top_recommendation.get("reasons", [])[:3])
    warnings = "; ".join(top_recommendation.get("warnings", [])[:2])

    fallback = (
        f"**{mat_name}** is the top match (score {top_recommendation.get('score', 0):.0f}/100) "
        f"for **{food_profile.get('food_name', 'this dish')}** in a {context.get('serving_temp', 'standard')} "
        f"{context.get('usage', 'service')} setting"
        + (f" because it offers {reasons.lower()}." if reasons else ".")
    )
    if warnings:
        fallback += f" Operational note: {warnings}."

    settings = get_settings()
    if not settings.has_gemini:
        return fallback

    prompt = (
        "You are a concise food-service packaging advisor. Write 2-3 practical sentences "
        "(plain text, no markdown headings) explaining why the top recommended packaging "
        "fits this specific dish and delivery context. Mention one operational tip if there is a warning.\n\n"
        f"Dish profile: {json.dumps(food_profile)}\n"
        f"Context: {json.dumps(context)}\n"
        f"Top pick: {mat_name} (score {top_recommendation.get('score')}/100)\n"
        f"Key reasons: {reasons or 'balanced barrier and structural properties'}\n"
        f"Warnings: {warnings or 'none'}"
    )

    try:
        text = _call_gemini(prompt, image=None, expect_json=False).strip()
        return text or fallback
    except Exception:
        return fallback
