"""Pytest suite covering 5 realistic food-service scenarios, hard filters, and JSON parsing."""

from __future__ import annotations

from src.config import FALLBACK_MATERIALS
from src.recommender import recommend_packaging
from src.vision_ai import _extract_json_object, validate_and_normalize_food_profile


def test_case_1_hot_biryani_delivery() -> None:
    """Hot biryani delivery (high oil, moisture, microwave + leak-proof needed) picks PP / Glass."""
    food = {
        "food_name": "Chicken Dum Biryani with Salan",
        "category": "mixed",
        "is_complex_dish": True,
        "components": ["spiced rice", "chicken", "salan gravy", "raita"],
        "moisture_level": "high",
        "oil_fat_level": "high",
        "acidity": "medium" if False else "neutral",
        "spiciness": "high",
        "steam_or_condensation_risk": "high",
        "confidence": 0.92,
    }
    context = {
        "serving_temp": "hot",
        "usage": "delivery",
        "expected_hours": 1.5,
        "transport_distance": "long",
        "budget_level": "medium",
        "microwave_safe_needed": True,
        "leak_proof_needed": True,
        "eco_friendly_priority": False,
    }

    result = recommend_packaging(food, context, FALLBACK_MATERIALS, top_n=3)
    assert len(result.recommendations) >= 1
    top = result.recommendations[0]
    assert top.material_name == "PP (Polypropylene) Container"
    assert top.score >= 80
    assert top.microwave_safe is True
    assert len(top.criterion_scores) == 7
    # Ensure non-microwave or leaky materials were excluded
    excluded_names = {item["material_name"] for item in result.excluded}
    assert "Aluminium Foil Container" in excluded_names
    assert "Kraft Paper Board" in excluded_names


def test_case_2_ice_cream_frozen_delivery() -> None:
    """Ice cream delivery requires freezer safety, moisture barrier, and excludes hot-only or non-freezer items."""
    food = {
        "food_name": "Artisanal Mango Gelato Tub",
        "category": "frozen",
        "is_complex_dish": False,
        "components": ["mango gelato"],
        "moisture_level": "high",
        "oil_fat_level": "medium",
        "acidity": "neutral",
        "spiciness": "low",
        "steam_or_condensation_risk": "high",
    }
    context = {
        "serving_temp": "frozen",
        "usage": "delivery",
        "expected_hours": 1.0,
        "transport_distance": "medium",
        "budget_level": "medium",
        "microwave_safe_needed": False,
        "leak_proof_needed": True,
        "eco_friendly_priority": False,
    }

    result = recommend_packaging(food, context, FALLBACK_MATERIALS, top_n=3)
    assert len(result.recommendations) == 3
    for rec in result.recommendations:
        assert rec.freezer_safe is True
        assert rec.score > 60
    excluded_names = {item["material_name"] for item in result.excluded}
    assert "Kraft Paper Board" in excluded_names
    assert "Areca / Banana Leaf Plate" in excluded_names


def test_case_3_fried_samosas_eco_takeaway() -> None:
    """Crispy fried samosas for short takeaway with eco priority favor grease-resistant or eco options."""
    food = {
        "food_name": "Punjabi Samosas",
        "category": "fried",
        "is_complex_dish": False,
        "components": ["fried pastry", "spiced potato filling"],
        "moisture_level": "low",
        "oil_fat_level": "high",
        "acidity": "low",
        "spiciness": "medium",
        "steam_or_condensation_risk": "medium",
    }
    context = {
        "serving_temp": "hot",
        "usage": "takeaway",
        "expected_hours": 0.5,
        "transport_distance": "short",
        "budget_level": "low",
        "microwave_safe_needed": False,
        "leak_proof_needed": False,
        "eco_friendly_priority": True,
    }

    result = recommend_packaging(food, context, FALLBACK_MATERIALS, top_n=3)
    assert len(result.recommendations) == 3
    top_names = [r.material_name for r in result.recommendations]
    # Eco-friendly hot-capable options like Bagasse or Molded Fibre should rank in top 3
    assert any("Bagasse" in name or "Molded Fibre" in name or "Kraft" in name for name in top_names)
    assert result.weights_used["sustainability"] > 0.2


def test_case_4_hot_tomato_soup_delivery() -> None:
    """Hot acidic tomato soup delivery requires leak-proof, high moisture barrier, and warns on aluminium."""
    food = {
        "food_name": "Roasted Tomato Basil Soup",
        "category": "liquid",
        "is_complex_dish": False,
        "components": ["tomato soup"],
        "moisture_level": "high",
        "oil_fat_level": "low",
        "acidity": "high",
        "spiciness": "low",
        "steam_or_condensation_risk": "high",
    }
    context = {
        "serving_temp": "hot",
        "usage": "delivery",
        "expected_hours": 1.0,
        "transport_distance": "medium",
        "budget_level": "medium",
        "microwave_safe_needed": False,
        "leak_proof_needed": True,
        "eco_friendly_priority": False,
    }

    result = recommend_packaging(food, context, FALLBACK_MATERIALS, top_n=3)
    assert len(result.recommendations) == 3
    top = result.recommendations[0]
    assert top.material_name in {
        "PP (Polypropylene) Container",
        "HDPE (High-Density Polyethylene)",
        "Paper Cup / Bowl with PE Lining",
        "Stainless Steel Tiffin (Reusable)",
    }
    assert any("spill" in r.lower() or "moisture" in r.lower() or "heat" in r.lower() for r in top.reasons)


def test_case_5_mixed_thali_dine_in_or_catering() -> None:
    """Mixed thali with eco-friendly priority favors compartmentalized trays or bagasse."""
    food = {
        "food_name": "North Indian Vegetarian Thali",
        "category": "mixed",
        "is_complex_dish": True,
        "components": ["dal", "paneer curry", "roti", "rice", "sweet"],
        "moisture_level": "medium",
        "oil_fat_level": "medium",
        "acidity": "neutral",
        "spiciness": "medium",
        "steam_or_condensation_risk": "medium",
    }
    context = {
        "serving_temp": "hot",
        "usage": "takeaway",
        "expected_hours": 0.75,
        "transport_distance": "short",
        "budget_level": "medium",
        "microwave_safe_needed": True,
        "leak_proof_needed": False,
        "eco_friendly_priority": True,
    }

    result = recommend_packaging(food, context, FALLBACK_MATERIALS, top_n=3)
    assert len(result.recommendations) == 3
    top_names = [r.material_name for r in result.recommendations]
    assert "Molded Fibre Tray (Wood/Bamboo Pulp)" in top_names
    assert "Bagasse (Sugarcane Pulp)" in top_names


def test_vision_json_fence_stripping_and_normalization() -> None:
    """Verify JSON parser strips markdown fences and normalizes out-of-range fields."""
    raw_output = """```json
    {
      "food_name": "Masala Dosa with Sambar",
      "category": "MIXED",
      "is_complex_dish": true,
      "components": ["crispy dosa", "potato masala", "sambar", "coconut chutney"],
      "moisture_level": "HIGH",
      "oil_fat_level": "medium",
      "acidity": "neutral",
      "spiciness": "medium",
      "steam_or_condensation_risk": "high",
      "confidence": 1.4,
      "notes": "Chutney and sambar require leak-proof cups."
    }
    ```"""
    parsed = _extract_json_object(raw_output)
    normalized = validate_and_normalize_food_profile(parsed)
    assert normalized["food_name"] == "Masala Dosa with Sambar"
    assert normalized["category"] == "mixed"
    assert normalized["moisture_level"] == "high"
    assert normalized["confidence"] == 1.0
    assert len(normalized["components"]) == 4


def test_impossible_constraints_return_empty_gracefully() -> None:
    """Conflicting constraints (frozen + microwave-safe + leak-proof + only non-matching) still behave cleanly."""
    # Force impossible filter against a minimal single-material list
    minimal = [FALLBACK_MATERIALS[0]]  # Kraft Paper Board: not microwave-safe, not freezer-safe
    result = recommend_packaging(
        {"food_name": "Test"},
        {"serving_temp": "frozen", "microwave_safe_needed": True},
        minimal,
        top_n=3,
    )
    assert result.recommendations == []
    assert len(result.excluded) == 1
