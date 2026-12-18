"""Transparent Weighted Multi-Criteria Decision Analysis (MCDA) recommendation engine.

Methodology
-----------
SmartPack AI scores packaging materials using an explainable two-stage Weighted
Multi-Criteria Decision Analysis (MCDA) pipeline:

1. **Hard-Constraint Filtering (Non-Compensatory Gate)**:
   Materials failing mandatory operational or safety constraints (e.g., microwave-safe
   requirement, leak-proof requirement, hot-food thermal tolerance, or freezer safety)
   are excluded before scoring so poor safety fit cannot be masked by low cost or high
   eco scores.

2. **Weighted Criterion Scoring (Compensatory Ranking)**:
   Surviving materials are evaluated across seven normalized criteria (0.0 to 1.0):
   `heat_resistance`, `grease_resistance`, `moisture_barrier`, `leak_proof`,
   `sustainability`, `cost_fit`, and `shelf_life`. Criteria are combined using explicit
   weights configured at the top of this file (with higher sustainability weight when
   `eco_friendly_priority` is enabled).

Extensibility
-------------
All scoring logic is encapsulated behind `BaseRecommender` / `WeightedMCDARecommender`
with typed `FoodProfile` and `PackagingContext` inputs and structured `CriterionScore`
outputs, allowing future replacement with TOPSIS, AHP, or a trained XGBoost ranker
without changing the UI or database layers.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Protocol

# ---------------------------------------------------------------------------
# Tunable MCDA Weight Configuration (each profile sums to 1.00)
# ---------------------------------------------------------------------------
DEFAULT_WEIGHTS: dict[str, float] = {
    "heat_resistance": 0.18,
    "grease_resistance": 0.15,
    "moisture_barrier": 0.16,
    "leak_proof": 0.18,
    "sustainability": 0.12,
    "cost_fit": 0.11,
    "shelf_life": 0.10,
}

ECO_PRIORITY_WEIGHTS: dict[str, float] = {
    "heat_resistance": 0.15,
    "grease_resistance": 0.12,
    "moisture_barrier": 0.13,
    "leak_proof": 0.14,
    "sustainability": 0.28,
    "cost_fit": 0.09,
    "shelf_life": 0.09,
}

CRITERION_LABELS: dict[str, str] = {
    "heat_resistance": "Heat / Thermal Fit",
    "grease_resistance": "Grease Resistance",
    "moisture_barrier": "Moisture Barrier",
    "leak_proof": "Leak-Proof Integrity",
    "sustainability": "Sustainability",
    "cost_fit": "Budget / Cost Fit",
    "shelf_life": "Shelf-Life & Compatibility",
}

_LMH_TO_TARGET: dict[str, float] = {"low": 1.5, "medium": 3.0, "high": 4.5}


@dataclass
class FoodProfile:
    """Normalized physical and chemical attributes of a food item."""

    food_name: str
    category: str = "mixed"
    is_complex_dish: bool = False
    components: list[str] = field(default_factory=list)
    moisture_level: str = "medium"
    oil_fat_level: str = "medium"
    acidity: str = "neutral"
    spiciness: str = "medium"
    steam_or_condensation_risk: str = "medium"
    confidence: float = 0.8
    notes: str = ""

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "FoodProfile":
        """Build a FoodProfile from a dictionary (e.g., Gemini or form output)."""
        return cls(
            food_name=str(data.get("food_name") or "Food Item"),
            category=str(data.get("category") or "mixed").lower(),
            is_complex_dish=bool(data.get("is_complex_dish", False)),
            components=list(data.get("components") or []),
            moisture_level=str(data.get("moisture_level") or "medium").lower(),
            oil_fat_level=str(data.get("oil_fat_level") or "medium").lower(),
            acidity=str(data.get("acidity") or "neutral").lower(),
            spiciness=str(data.get("spiciness") or "medium").lower(),
            steam_or_condensation_risk=str(
                data.get("steam_or_condensation_risk") or "medium"
            ).lower(),
            confidence=float(data.get("confidence", 0.8)),
            notes=str(data.get("notes") or ""),
        )


@dataclass
class PackagingContext:
    """Operational, transport, budget, and constraint context."""

    serving_temp: str = "hot"
    usage: str = "delivery"
    expected_hours: float = 1.0
    transport_distance: str = "medium"
    budget_level: str = "medium"
    microwave_safe_needed: bool = False
    leak_proof_needed: bool = False
    eco_friendly_priority: bool = False

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "PackagingContext":
        """Build a PackagingContext from a dictionary."""
        return cls(
            serving_temp=str(data.get("serving_temp") or "hot").lower(),
            usage=str(data.get("usage") or "delivery").lower(),
            expected_hours=float(data.get("expected_hours", 1.0)),
            transport_distance=str(data.get("transport_distance") or "medium").lower(),
            budget_level=str(data.get("budget_level") or "medium").lower(),
            microwave_safe_needed=bool(data.get("microwave_safe_needed", False)),
            leak_proof_needed=bool(data.get("leak_proof_needed", False)),
            eco_friendly_priority=bool(data.get("eco_friendly_priority", False)),
        )


@dataclass
class CriterionScore:
    """Individual criterion evaluation for visualization and auditability."""

    key: str
    label: str
    raw_fit: float  # 0.0 to 1.0
    weight: float  # 0.0 to 1.0
    weighted_points: float  # contribution on 0-100 scale

    def to_dict(self) -> dict[str, Any]:
        """Serialize to plain dictionary."""
        return asdict(self)


@dataclass
class MaterialRecommendation:
    """Scored material recommendation returned to the UI and persisted to DB."""

    rank: int
    material_id: int | None
    material_name: str
    score: float
    reasons: list[str]
    warnings: list[str]
    sustainability_rating: int
    relative_cost: int
    regulatory_note: str
    biodegradable: bool
    recyclable: bool
    microwave_safe: bool
    freezer_safe: bool
    best_for: str
    limitations: str
    criterion_scores: list[CriterionScore]

    def to_dict(self) -> dict[str, Any]:
        """Serialize recommendation including criterion score breakdown."""
        data = asdict(self)
        data["criterion_scores"] = [cs.to_dict() for cs in self.criterion_scores]
        return data


@dataclass
class RecommendationResult:
    """Full recommendation output including top picks and hard-filtered exclusions."""

    recommendations: list[MaterialRecommendation]
    excluded: list[dict[str, str]]
    weights_used: dict[str, float]
    method: str = "Weighted Multi-Criteria Decision Analysis (MCDA)"


class BaseRecommender(Protocol):
    """Protocol for pluggable packaging recommendation engines (MCDA, TOPSIS, ML)."""

    def recommend(
        self,
        food: FoodProfile,
        context: PackagingContext,
        materials: list[dict[str, Any]],
        top_n: int = 3,
    ) -> RecommendationResult:
        """Rank materials for the given food profile and context."""
        ...


def _fit_against_target(rating: float, target: float) -> float:
    """Score a 1-5 material rating against a required target (1-5).

    Meeting or exceeding the target gives 1.0; falling short scales down linearly.
    """
    if target <= 1.0:
        return 1.0
    if rating >= target:
        return 1.0
    deficit = target - rating
    return max(0.05, 1.0 - (deficit / 4.0))


def _build_regulatory_note(material: dict[str, Any], food: FoodProfile, context: PackagingContext) -> str:
    """Generate a concise FSSAI / FDA food-contact compliance note."""
    is_food_grade = bool(material.get("fssai_food_grade", True))
    name = str(material.get("name", ""))
    if not is_food_grade:
        return "Verify food-contact certification (not flagged FSSAI food-grade in catalog)."

    base = "FSSAI / FDA food-contact compliant when sourced from certified food-grade suppliers."
    if "Aluminium" in name and food.acidity == "high":
        return (
            "FSSAI/FDA compliant for neutral foods; use lacquered/lined aluminium for highly "
            "acidic dishes to prevent metal migration."
        )
    if "PP" in name or "PET" in name or "HDPE" in name:
        return (
            "FSSAI (IS 10146 / food-contact) & FDA 21 CFR compliant when virgin food-grade resin is used."
        )
    if "Bagasse" in name or "Kraft" in name or "Molded Fibre" in name or "Areca" in name:
        return (
            "FSSAI compliant natural/fibre food-contact material; confirm PFAS-free grease barrier for hot oily foods."
            if food.oil_fat_level == "high" or context.serving_temp == "hot"
            else "FSSAI food-contact compliant natural fibre/paper packaging."
        )
    return base


class WeightedMCDARecommender:
    """Explainable weighted MCDA packaging recommendation engine."""

    def __init__(
        self,
        default_weights: dict[str, float] | None = None,
        eco_weights: dict[str, float] | None = None,
    ) -> None:
        self.default_weights = default_weights or DEFAULT_WEIGHTS
        self.eco_weights = eco_weights or ECO_PRIORITY_WEIGHTS

    def _check_hard_filters(
        self,
        material: dict[str, Any],
        context: PackagingContext,
    ) -> list[str]:
        """Return list of hard-filter failure reasons (empty if material passes)."""
        failures: list[str] = []

        if context.microwave_safe_needed and not bool(material.get("microwave_safe", False)):
            failures.append("Not microwave-safe")

        if context.leak_proof_needed and int(material.get("leak_proof", 1)) < 4:
            failures.append(
                f"Leak-proof rating ({material.get('leak_proof')}/5) below required threshold (4/5)"
            )

        if context.serving_temp == "hot" and int(material.get("heat_resistance", 1)) < 3:
            failures.append(
                f"Heat resistance ({material.get('heat_resistance')}/5) too low for hot food"
            )

        if context.serving_temp == "frozen" and not bool(material.get("freezer_safe", False)):
            failures.append("Not freezer-safe for frozen items")

        return failures

    def _score_material(
        self,
        material: dict[str, Any],
        food: FoodProfile,
        context: PackagingContext,
        weights: dict[str, float],
    ) -> tuple[float, list[CriterionScore], list[str], list[str]]:
        """Score one surviving material and collect human-readable reasons and warnings."""
        reasons: list[str] = []
        warnings: list[str] = []

        heat = float(material["heat_resistance"])
        grease = float(material["grease_resistance"])
        moisture = float(material["moisture_barrier"])
        leak = float(material["leak_proof"])
        cost = float(material["cost_level"])
        sustain = float(material["sustainability_score"])
        microwave_safe = bool(material.get("microwave_safe", False))
        freezer_safe = bool(material.get("freezer_safe", False))
        biodegradable = bool(material.get("biodegradable", False))
        recyclable = bool(material.get("recyclable", False))
        name = str(material["name"])

        # 1. Heat / Thermal Fit
        if context.serving_temp == "hot":
            heat_target = 4.5 if (context.expected_hours >= 1.0 or context.usage == "delivery") else 4.0
            heat_fit = _fit_against_target(heat, heat_target)
            if heat >= 4:
                reasons.append(f"strong heat tolerance ({int(heat)}/5) suited for hot {food.food_name}")
            elif heat == 3:
                warnings.append("Moderate heat tolerance; best for warm rather than piping-hot holding")
        elif context.serving_temp == "frozen":
            heat_fit = 1.0 if freezer_safe else 0.1
            if freezer_safe:
                reasons.append("freezer-safe construction prevents cracking at sub-zero temperatures")
        elif context.serving_temp == "cold":
            heat_fit = 1.0 if heat >= 2 else 0.6
            if freezer_safe:
                reasons.append("handles chilled/cold storage cleanly without brittleness")
        else:  # ambient
            heat_fit = _fit_against_target(heat, 2.0)

        # 2. Grease Resistance
        grease_target = _LMH_TO_TARGET.get(food.oil_fat_level, 3.0)
        if food.category == "fried":
            grease_target = max(grease_target, 4.0)
        grease_fit = _fit_against_target(grease, grease_target)
        if grease >= 4 and (food.oil_fat_level in ("medium", "high") or food.category == "fried"):
            reasons.append(f"high grease resistance ({int(grease)}/5) suits {food.oil_fat_level}-oil {food.category} food")
        elif grease < grease_target:
            warnings.append(
                f"Limited grease resistance ({int(grease)}/5) for {food.oil_fat_level}-oil food; consider adding a grease-proof liner"
            )

        # 3. Moisture Barrier
        moisture_target = _LMH_TO_TARGET.get(food.moisture_level, 3.0)
        if food.category in ("liquid", "semi-liquid"):
            moisture_target = max(moisture_target, 4.5)
        elif food.category == "frozen":
            moisture_target = max(moisture_target, 4.0)
        if food.steam_or_condensation_risk == "high":
            moisture_target = min(5.0, moisture_target + 0.5)
        if context.expected_hours >= 2.0:
            moisture_target = min(5.0, moisture_target + 0.5)
        moisture_fit = _fit_against_target(moisture, moisture_target)

        if moisture >= 4 and food.moisture_level in ("medium", "high"):
            reasons.append(f"reliable moisture barrier ({int(moisture)}/5) resists sogginess")
        elif moisture < moisture_target:
            warnings.append(
                f"Moisture barrier ({int(moisture)}/5) may soften under {food.steam_or_condensation_risk} steam/condensation"
            )

        # 4. Leak-Proof Integrity
        leak_target = 1.5
        if food.category == "liquid":
            leak_target = 4.5
        elif food.category == "semi-liquid":
            leak_target = 4.0
        elif food.category in ("mixed", "semi-solid") and food.moisture_level == "high":
            leak_target = 3.5

        if context.usage == "delivery":
            leak_target = min(5.0, leak_target + 0.5)
        if context.transport_distance == "long":
            leak_target = min(5.0, leak_target + 0.5)
        elif context.usage == "dine-in":
            leak_target = max(1.0, leak_target - 1.0)

        leak_fit = _fit_against_target(leak, leak_target)
        if leak >= 4 and (context.usage == "delivery" or food.category in ("liquid", "semi-liquid", "mixed")):
            reasons.append(f"spill-resistant seal ({int(leak)}/5) fits {context.transport_distance}-distance {context.usage}")
        elif leak < leak_target and context.usage != "dine-in":
            warnings.append(
                f"Low leak-proof rating ({int(leak)}/5) for {context.usage}; pair with secure secondary sealing or separate liquid cups"
            )

        # 5. Sustainability
        sustain_fit = min(1.0, (sustain / 5.0) + (0.05 if biodegradable else 0.0) + (0.03 if recyclable else 0.0))
        if sustain >= 4:
            eco_tags = []
            if biodegradable:
                eco_tags.append("biodegradable")
            if recyclable:
                eco_tags.append("recyclable")
            tag_str = "/".join(eco_tags) if eco_tags else "eco-friendly"
            reasons.append(f"strong sustainability profile ({int(sustain)}/5, {tag_str})")
        elif context.eco_friendly_priority and sustain <= 2:
            warnings.append("Lower sustainability score despite eco-friendly priority")

        # 6. Cost Fit
        if context.budget_level == "low":
            # Prefer cost_level 1-2; cost_level 5 drops steeply
            cost_fit = max(0.1, 1.0 - max(0.0, cost - 2.0) * 0.3)
        elif context.budget_level == "medium":
            cost_fit = max(0.25, 1.0 - max(0.0, cost - 3.0) * 0.28)
        else:  # high budget: no cost penalty, tiny bonus for mid-low cost efficiency
            cost_fit = 0.95 if cost >= 4 else 1.0

        if context.budget_level == "low" and cost <= 2:
            reasons.append(f"cost-effective (cost level {int(cost)}/5) for tight unit economics")
        elif context.budget_level == "low" and cost >= 4:
            warnings.append(f"Higher unit cost ({int(cost)}/5) exceeds low-budget target")

        # 7. Shelf-Life, Storage & Chemical Compatibility
        shelf_fit = 0.9
        if context.expected_hours > 2.0:
            shelf_fit = _fit_against_target(moisture, 4.0) * 0.7 + _fit_against_target(heat, 3.0) * 0.3
            if moisture <= 2:
                warnings.append(f"Not ideal for holding {context.expected_hours:.1f}h before consumption")
        if food.acidity == "high" and "Aluminium" in name:
            shelf_fit = max(0.2, shelf_fit - 0.35)
            warnings.append("High-acidity food can react with bare aluminium over prolonged contact")
        if "Glass" in name and context.usage == "delivery" and context.transport_distance == "long":
            shelf_fit = max(0.3, shelf_fit - 0.35)
            warnings.append("Heavy and fragile for third-party long-distance delivery without return logistics")
        if food.is_complex_dish and ("Tray" in name or "Tiffin" in name):
            shelf_fit = min(1.0, shelf_fit + 0.1)
            reasons.append("compartmentalized/multi-item format keeps mixed dish components separate")

        # Operational safety advisories (non-blocking when toggle was off)
        if not microwave_safe:
            warnings.append("Not microwave-safe")
        if food.category == "fried" and context.serving_temp == "hot" and leak >= 5 and moisture >= 5:
            warnings.append("Airtight lid may trap steam and soften crispy fried crust; vent lid slightly")

        raw_scores = {
            "heat_resistance": heat_fit,
            "grease_resistance": grease_fit,
            "moisture_barrier": moisture_fit,
            "leak_proof": leak_fit,
            "sustainability": sustain_fit,
            "cost_fit": cost_fit,
            "shelf_life": shelf_fit,
        }

        breakdown: list[CriterionScore] = []
        total_score = 0.0
        for key, weight in weights.items():
            raw_val = max(0.0, min(1.0, raw_scores[key]))
            pts = raw_val * weight * 100.0
            total_score += pts
            breakdown.append(
                CriterionScore(
                    key=key,
                    label=CRITERION_LABELS[key],
                    raw_fit=round(raw_val, 3),
                    weight=round(weight, 3),
                    weighted_points=round(pts, 2),
                )
            )

        # Deduplicate while preserving order
        unique_reasons = list(dict.fromkeys(reasons)) or [
            f"balanced suitability for {food.category} food"
        ]
        unique_warnings = list(dict.fromkeys(warnings))
        return round(min(100.0, max(0.0, total_score)), 1), breakdown, unique_reasons, unique_warnings

    def recommend(
        self,
        food: FoodProfile,
        context: PackagingContext,
        materials: list[dict[str, Any]],
        top_n: int = 3,
    ) -> RecommendationResult:
        """Filter, score, and rank packaging materials, returning the top N results."""
        weights = self.eco_weights if context.eco_friendly_priority else self.default_weights

        candidates: list[tuple[float, dict[str, Any], list[CriterionScore], list[str], list[str]]] = []
        excluded: list[dict[str, str]] = []

        for mat in materials:
            failures = self._check_hard_filters(mat, context)
            if failures:
                excluded.append(
                    {
                        "material_name": str(mat.get("name", "Unknown")),
                        "reason": "; ".join(failures),
                    }
                )
                continue

            score, breakdown, reasons, warnings = self._score_material(mat, food, context, weights)
            candidates.append((score, mat, breakdown, reasons, warnings))

        # Sort highest score first; tie-break by sustainability when eco priority is on, else lower cost
        candidates.sort(
            key=lambda item: (
                item[0],
                int(item[1].get("sustainability_score", 0))
                if context.eco_friendly_priority
                else -int(item[1].get("cost_level", 3)),
            ),
            reverse=True,
        )

        top_items: list[MaterialRecommendation] = []
        for idx, (score, mat, breakdown, reasons, warnings) in enumerate(candidates[:top_n], start=1):
            top_items.append(
                MaterialRecommendation(
                    rank=idx,
                    material_id=mat.get("id"),
                    material_name=str(mat["name"]),
                    score=score,
                    reasons=reasons,
                    warnings=warnings,
                    sustainability_rating=int(mat.get("sustainability_score", 3)),
                    relative_cost=int(mat.get("cost_level", 3)),
                    regulatory_note=_build_regulatory_note(mat, food, context),
                    biodegradable=bool(mat.get("biodegradable", False)),
                    recyclable=bool(mat.get("recyclable", False)),
                    microwave_safe=bool(mat.get("microwave_safe", False)),
                    freezer_safe=bool(mat.get("freezer_safe", False)),
                    best_for=str(mat.get("best_for", "")),
                    limitations=str(mat.get("limitations", "")),
                    criterion_scores=breakdown,
                )
            )

        return RecommendationResult(
            recommendations=top_items,
            excluded=excluded,
            weights_used=dict(weights),
        )


def recommend_packaging(
    food_data: dict[str, Any] | FoodProfile,
    context_data: dict[str, Any] | PackagingContext,
    materials: list[dict[str, Any]],
    top_n: int = 3,
) -> RecommendationResult:
    """Convenience entry point to run the default Weighted MCDA recommender."""
    food = food_data if isinstance(food_data, FoodProfile) else FoodProfile.from_dict(food_data)
    context = (
        context_data
        if isinstance(context_data, PackagingContext)
        else PackagingContext.from_dict(context_data)
    )
    engine = WeightedMCDARecommender()
    return engine.recommend(food=food, context=context, materials=materials, top_n=top_n)

from src.sectors import BUDGET_MAX_COST, BUDGET_PENALTY_PER_LEVEL, COST_LABELS, SECTORS


def score_sector_materials(materials: list[dict], sector: str, context: dict) -> list[dict]:
    """Rank materials for the selected sector with hard budget & channel filtering."""
    budget_level = str(context.get("budget_level", "medium")).lower()
    max_cost = BUDGET_MAX_COST.get(budget_level, 5)
    channel = str(context.get("serving_channel", "takeaway")).lower()
    weights = SECTORS.get(sector, SECTORS["restaurant"])["weights"]

    # 1. Keep only materials in the chosen sector
    pool = [m for m in materials if (m.get("sector") or "restaurant") == sector]
    results: list[dict] = []

    for m in pool:
        cost = int(m.get("cost_level", 3))
        over = cost - max_cost
        warnings: list[str] = []

        # Hard budget filter: skip anything more than 1 level above budget
        if over > 1:
            continue

        # Channel filter for restaurant
        if sector == "restaurant" and "delivery" in channel:
            if m.get("fragile"):
                continue
            if m.get("reusable"):
                warnings.append("Reusable container is not ideal for delivery orders")

        # Calculate base weighted score (0 to 100)
        score = 0.0
        for metric, w in weights.items():
            if metric == "cost_fit":
                val = max(0, 5 - max(0, over))
            elif metric == "shelf_life_fit":
                target = int(context.get("target_shelf_life_mo", 6))
                actual = int(m.get("shelf_life_months", 1))
                val = 5 if actual >= target else max(1, 5 * (actual / max(target, 1)))
            else:
                val = float(m.get(metric, 3))
            score += (val / 5.0) * (w * 100.0)

        # Soft penalty if 1 level over budget
        if over == 1:
            score -= BUDGET_PENALTY_PER_LEVEL
            warnings.append(f"Slightly above your {budget_level} budget ({COST_LABELS.get(cost, 'N/A')})")

        # Extra restaurant channel penalty for reusable in delivery
        if sector == "restaurant" and "delivery" in channel and m.get("reusable"):
            score -= 20

        # Extra packaged food warning if shelf life is shorter than requested
        if sector == "packaged":
            target = int(context.get("target_shelf_life_mo", 6))
            actual = int(m.get("shelf_life_months", 1))
            if actual < target:
                warnings.append(f"Rated for ~{actual} mo shelf life (target: {target} mo)")

        results.append({
            **m,
            "match_score": round(max(0.0, min(100.0, score)), 1),
            "cost_label": COST_LABELS.get(cost, "N/A"),
            "warnings": warnings,
        })

    results.sort(key=lambda x: x["match_score"], reverse=True)
    return results