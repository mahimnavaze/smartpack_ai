"""Sector definitions, A-Z catalogs, attributes, and scoring weights for SmartPack AI."""
from __future__ import annotations

SECTORS: dict[str, dict] = {
    "restaurant": {
        "label": "🍽️ Restaurant & Cooked Dishes",
        "description": "Hot meals, gravies, beverages, bakery, and street food for Dine-In, Takeaway, or Delivery.",
        "categories": [
            "Dry / Solid Meal",
            "Gravy / Liquid / Curry",
            "Hot Beverage (Chai / Coffee)",
            "Fried / Greasy Snack",
            "Cold Dessert / Ice Cream",
            "Bakery / Pastry",
        ],
        "weights": {
            "heat_resistance": 0.22,
            "grease_resistance": 0.20,
            "moisture_barrier": 0.16,
            "leak_proof": 0.18,
            "sustainability_score": 0.14,
            "cost_fit": 0.10,
        },
    },
    "farmer": {
        "label": "🌾 Farmer & Fresh Produce (A–Z)",
        "description": "Harvested millets, grains, pulses, fruits, and vegetables for storage and farm-to-market transport.",
        "categories": [
            "Millets & Grains (Bajra, Jowar, Ragi, Wheat, Rice)",
            "Pulses & Oilseeds (Moong, Chana, Tur, Groundnut)",
            "Leafy Vegetables (Spinach, Coriander, Methi, Cabbage)",
            "Soft Fruits (Mango, Banana, Grape, Berry, Tomato)",
            "Hard Fruits & Veg (Apple, Guava, Pomegranate, Carrot)",
            "Root & Bulb Crops (Potato, Onion, Garlic, Ginger)",
        ],
        "weights": {
            "ventilation": 0.22,
            "cushioning": 0.20,
            "stack_strength": 0.18,
            "pest_resistance": 0.14,
            "moisture_barrier": 0.10,
            "sustainability_score": 0.08,
            "cost_fit": 0.08,
        },
    },
    "packaged": {
        "label": "🏭 Packaged Food Industries (A–Z)",
        "description": "Retail packets for potato wafers, soya sticks, namkeen, biscuits, spices, noodles, and dry goods.",
        "categories": [
            "Fried / Extruded Snacks (Potato Wafers, Soya Sticks, Kurkure)",
            "Roasted Snacks & Dry Fruits (Makhana, Peanuts, Almonds)",
            "Bakery & Biscuits (Cookies, Rusk, Crackers)",
            "Spices, Powders & Masalas (Turmeric, Chilli, Coffee)",
            "Pickles, Sauces & Wet Retail (Achar, Chutney, Honey)",
            "Staples & Ready-to-Cook (Noodles, Pasta, Poha, Atta)",
        ],
        "weights": {
            "oxygen_barrier": 0.24,
            "moisture_barrier": 0.24,
            "light_barrier": 0.18,
            "seal_strength": 0.14,
            "shelf_life_fit": 0.12,
            "sustainability_score": 0.04,
            "cost_fit": 0.04,
        },
    },
}

COST_LABELS: dict[int, str] = {
    1: "Very Low",
    2: "Low",
    3: "Moderate",
    4: "High",
    5: "Premium",
}

ECO_LABELS: dict[int, str] = {
    1: "Poor",
    2: "Fair",
    3: "Good",
    4: "Very Good",
    5: "Excellent",
}

BUDGET_MAX_COST: dict[str, int] = {
    "low": 2,
    "medium": 3,
    "high": 5,
}
BUDGET_PENALTY_PER_LEVEL = 15