"""Configuration, environment loading, and shared constants for SmartPack AI."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any

from dotenv import load_dotenv

# Load environment variables from .env if present
load_dotenv()

APP_TITLE = "SmartPack AI"
APP_TAGLINE = "Intelligent Food Packaging Material Recommendation System"

FOOD_CATEGORIES: tuple[str, ...] = (
    "liquid",
    "semi-liquid",
    "semi-solid",
    "dry",
    "fried",
    "baked",
    "frozen",
    "dessert",
    "mixed",
)

LEVELS_LMH: tuple[str, ...] = ("low", "medium", "high")
ACIDITY_LEVELS: tuple[str, ...] = ("low", "neutral", "high")
SERVING_TEMPS: tuple[str, ...] = ("hot", "cold", "ambient", "frozen")
USAGE_TYPES: tuple[str, ...] = ("dine-in", "takeaway", "delivery")
TRANSPORT_DISTANCES: tuple[str, ...] = ("short", "medium", "long")
BUDGET_LEVELS: tuple[str, ...] = ("low", "medium", "high")

DEFAULT_GEMINI_MODEL = "gemini-2.5-flash"


@dataclass(frozen=True)
class Settings:
    """Application runtime configuration loaded from environment variables."""

    supabase_url: str
    supabase_key: str
    gemini_api_key: str
    gemini_model: str

    @property
    def has_supabase(self) -> bool:
        """Return True if Supabase URL and key appear configured."""
        return bool(
            self.supabase_url
            and self.supabase_key
            and "your-project-id" not in self.supabase_url
            and "your-supabase" not in self.supabase_key
        )

    @property
    def has_gemini(self) -> bool:
        """Return True if a Gemini API key appears configured."""
        return bool(
            self.gemini_api_key and "your-google-gemini-api-key" not in self.gemini_api_key
        )


def get_settings() -> Settings:
    """Load current settings from environment variables (reloading .env safely)."""
    load_dotenv(override=False)
    return Settings(
        supabase_url=os.getenv("SUPABASE_URL", "").strip(),
        supabase_key=os.getenv("SUPABASE_KEY", "").strip(),
        gemini_api_key=os.getenv("GEMINI_API_KEY", "").strip(),
        gemini_model=os.getenv("GEMINI_MODEL", DEFAULT_GEMINI_MODEL).strip()
        or DEFAULT_GEMINI_MODEL,
    )


# Fallback materials catalog mirroring database/seed.sql.
# Used for offline unit tests and graceful degradation if Supabase is unconfigured.
FALLBACK_MATERIALS: list[dict[str, Any]] = [
    {
        "id": 1,
        "name": "Kraft Paper Board",
        "heat_resistance": 3,
        "grease_resistance": 2,
        "moisture_barrier": 2,
        "leak_proof": 2,
        "microwave_safe": False,
        "freezer_safe": False,
        "biodegradable": True,
        "recyclable": True,
        "cost_level": 2,
        "sustainability_score": 4,
        "fssai_food_grade": True,
        "best_for": "Dry snacks, baked goods, sandwiches, wraps, and short-distance takeaway boxes.",
        "limitations": "Softens under prolonged steam or oily/liquid gravies unless coated; not leak-proof for soups.",
    },
    {
        "id": 2,
        "name": "Bagasse (Sugarcane Pulp)",
        "heat_resistance": 4,
        "grease_resistance": 3,
        "moisture_barrier": 3,
        "leak_proof": 2,
        "microwave_safe": True,
        "freezer_safe": True,
        "biodegradable": True,
        "recyclable": False,
        "cost_level": 3,
        "sustainability_score": 5,
        "fssai_food_grade": True,
        "best_for": "Hot meals, semi-solid curries with dry sides, burgers, rice bowls, and eco-focused takeaway.",
        "limitations": "Clamshell lids are not airtight for thin liquids; heavy oil or steam over >2 hours can cause mild softening.",
    },
    {
        "id": 3,
        "name": "PLA Bioplastic (Compostable)",
        "heat_resistance": 2,
        "grease_resistance": 4,
        "moisture_barrier": 4,
        "leak_proof": 4,
        "microwave_safe": False,
        "freezer_safe": True,
        "biodegradable": True,
        "recyclable": False,
        "cost_level": 4,
        "sustainability_score": 4,
        "fssai_food_grade": True,
        "best_for": "Cold salads, iced desserts, cold beverages, cut fruits, and chilled deli items.",
        "limitations": "Deforms above ~45-50 C; unsuitable for hot foods or microwave reheating; requires industrial composting.",
    },
    {
        "id": 4,
        "name": "PP (Polypropylene) Container",
        "heat_resistance": 5,
        "grease_resistance": 5,
        "moisture_barrier": 5,
        "leak_proof": 5,
        "microwave_safe": True,
        "freezer_safe": True,
        "biodegradable": False,
        "recyclable": True,
        "cost_level": 2,
        "sustainability_score": 2,
        "fssai_food_grade": True,
        "best_for": "Hot curries, biryani, soups, gravies, long-distance delivery, and microwave-reheatable meals.",
        "limitations": "Petroleum-derived plastic; lower environmental perception unless collected and recycled cleanly.",
    },
    {
        "id": 5,
        "name": "PET (Polyethylene Terephthalate)",
        "heat_resistance": 2,
        "grease_resistance": 4,
        "moisture_barrier": 5,
        "leak_proof": 4,
        "microwave_safe": False,
        "freezer_safe": True,
        "biodegradable": False,
        "recyclable": True,
        "cost_level": 2,
        "sustainability_score": 3,
        "fssai_food_grade": True,
        "best_for": "Chilled desserts, cold drinks, ice cream tubs (short-term), salads, and high-clarity cold displays.",
        "limitations": "Warps with hot food (>60 C) and is not microwave-safe.",
    },
    {
        "id": 6,
        "name": "HDPE (High-Density Polyethylene)",
        "heat_resistance": 4,
        "grease_resistance": 5,
        "moisture_barrier": 5,
        "leak_proof": 5,
        "microwave_safe": False,
        "freezer_safe": True,
        "biodegradable": False,
        "recyclable": True,
        "cost_level": 2,
        "sustainability_score": 3,
        "fssai_food_grade": True,
        "best_for": "Thick sauces, chilled dairy, frozen bulk tubs, chutneys, and heavy-duty liquid transport.",
        "limitations": "Opaque appearance; generally not recommended for microwave reheating of oily foods.",
    },
    {
        "id": 7,
        "name": "Aluminium Foil Container",
        "heat_resistance": 5,
        "grease_resistance": 5,
        "moisture_barrier": 5,
        "leak_proof": 3,
        "microwave_safe": False,
        "freezer_safe": True,
        "biodegradable": False,
        "recyclable": True,
        "cost_level": 2,
        "sustainability_score": 3,
        "fssai_food_grade": True,
        "best_for": "Hot biryani, baked pasta, roasted dishes, tandoori items, and oven-ready meals.",
        "limitations": "Not microwave-safe (sparking hazard); bare aluminium can react with highly acidic foods over long storage; foil-board lids leak if tilted.",
    },
    {
        "id": 8,
        "name": "Corrugated Cardboard Box",
        "heat_resistance": 3,
        "grease_resistance": 2,
        "moisture_barrier": 2,
        "leak_proof": 1,
        "microwave_safe": False,
        "freezer_safe": False,
        "biodegradable": True,
        "recyclable": True,
        "cost_level": 2,
        "sustainability_score": 4,
        "fssai_food_grade": True,
        "best_for": "Pizzas, dry baked items, multi-pack snack boxes, and outer secondary insulation.",
        "limitations": "Absorbs oil and condensation without a liner; unsuitable for wet, liquid, or high-moisture dishes.",
    },
    {
        "id": 9,
        "name": "Borosilicate Glass Container",
        "heat_resistance": 5,
        "grease_resistance": 5,
        "moisture_barrier": 5,
        "leak_proof": 5,
        "microwave_safe": True,
        "freezer_safe": True,
        "biodegradable": False,
        "recyclable": True,
        "cost_level": 5,
        "sustainability_score": 4,
        "fssai_food_grade": True,
        "best_for": "Premium dine-in, returnable tiffin/cloud-kitchen subscription programs, acidic curries, and oven-to-table meals.",
        "limitations": "High upfront cost, heavy weight, and breakage risk during third-party delivery.",
    },
    {
        "id": 10,
        "name": "Wax / Grease-Proof Paper",
        "heat_resistance": 2,
        "grease_resistance": 4,
        "moisture_barrier": 3,
        "leak_proof": 1,
        "microwave_safe": False,
        "freezer_safe": True,
        "biodegradable": True,
        "recyclable": False,
        "cost_level": 1,
        "sustainability_score": 3,
        "fssai_food_grade": True,
        "best_for": "Fried snacks (samosas, fries, pakoras), burgers, rolls, and inner box liners.",
        "limitations": "Provides no structural rigidity or liquid containment; wax coatings can melt under very hot (>70 C) foods.",
    },
    {
        "id": 11,
        "name": "Molded Fibre Tray (Wood/Bamboo Pulp)",
        "heat_resistance": 4,
        "grease_resistance": 3,
        "moisture_barrier": 3,
        "leak_proof": 2,
        "microwave_safe": True,
        "freezer_safe": True,
        "biodegradable": True,
        "recyclable": True,
        "cost_level": 3,
        "sustainability_score": 5,
        "fssai_food_grade": True,
        "best_for": "Compartmentalized thalis, combo meals, dry-to-semi-solid platters, and event catering.",
        "limitations": "Compartment dividers do not seal liquids during bumpy delivery; prolonged steam softens lids.",
    },
    {
        "id": 12,
        "name": "Paper Cup / Bowl with PE Lining",
        "heat_resistance": 4,
        "grease_resistance": 4,
        "moisture_barrier": 4,
        "leak_proof": 4,
        "microwave_safe": False,
        "freezer_safe": True,
        "biodegradable": False,
        "recyclable": False,
        "cost_level": 2,
        "sustainability_score": 2,
        "fssai_food_grade": True,
        "best_for": "Hot soups, ice cream tubs, noodles, gravies, and beverages with snap-on lids.",
        "limitations": "Polyethylene (PE) plastic lining makes recycling difficult in standard paper streams; avoid microwaving unless certified.",
    },
    {
        "id": 13,
        "name": "Areca / Banana Leaf Plate",
        "heat_resistance": 3,
        "grease_resistance": 3,
        "moisture_barrier": 2,
        "leak_proof": 1,
        "microwave_safe": True,
        "freezer_safe": False,
        "biodegradable": True,
        "recyclable": False,
        "cost_level": 3,
        "sustainability_score": 5,
        "fssai_food_grade": True,
        "best_for": "Dine-in traditional meals, dry snacks, short-distance catering, and zero-plastic events.",
        "limitations": "Porous natural edges cannot seal liquids; prolonged moisture (>1-2h) leads to seepage and warping.",
    },
    {
        "id": 14,
        "name": "Stainless Steel Tiffin (Reusable)",
        "heat_resistance": 5,
        "grease_resistance": 5,
        "moisture_barrier": 5,
        "leak_proof": 4,
        "microwave_safe": False,
        "freezer_safe": True,
        "biodegradable": False,
        "recyclable": True,
        "cost_level": 5,
        "sustainability_score": 5,
        "fssai_food_grade": True,
        "best_for": "Closed-loop corporate/home meal subscriptions, hot thalis, and zero-waste delivery fleets.",
        "limitations": "Not microwave-safe; requires reverse-logistics deposit/return system and high initial investment.",
    },
]
