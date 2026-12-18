"""Supabase PostgreSQL client and CRUD helper functions for SmartPack AI."""

from __future__ import annotations

from typing import Any

from src.config import get_settings

try:
    from supabase import Client, create_client
except ImportError:  # pragma: no cover - handled gracefully when package is missing
    Client = Any  # type: ignore[misc,assignment]
    create_client = None  # type: ignore[assignment]


class DatabaseError(Exception):
    """Raised when a Supabase database operation fails."""


def get_supabase_client() -> Client:
    """Create and return a configured Supabase client.

    Raises:
        DatabaseError: If supabase-py is unavailable or credentials are missing.
    """
    if create_client is None:
        raise DatabaseError(
            "The 'supabase' Python package is not installed. Run `pip install -r requirements.txt`."
        )

    settings = get_settings()
    if not settings.has_supabase:
        raise DatabaseError(
            "Supabase credentials are missing or still set to placeholders in `.env`."
        )

    try:
        return create_client(settings.supabase_url, settings.supabase_key)
    except Exception as exc:  # pragma: no cover - network/SDK failure
        raise DatabaseError(f"Could not initialize Supabase client: {exc}") from exc


def fetch_materials() -> list[dict[str, Any]]:
    """Fetch all packaging materials ordered by id from Supabase."""
    client = get_supabase_client()
    try:
        response = client.table("materials").select("*").order("id").execute()
        data = response.data or []
        if not data:
            raise DatabaseError(
                "The `materials` table is empty. Run `database/seed.sql` in Supabase."
            )
        return list(data)
    except DatabaseError:
        raise
    except Exception as exc:
        raise DatabaseError(f"Failed to fetch materials from Supabase: {exc}") from exc


def save_analysis(
    input_mode: str,
    user_description: str | None,
    food_json: dict[str, Any],
    context_json: dict[str, Any],
    image_url: str | None = None,
) -> str:
    """Insert an analysis record and return its generated UUID."""
    client = get_supabase_client()
    payload = {
        "input_mode": input_mode,
        "user_description": user_description or None,
        "food_json": food_json,
        "context_json": context_json,
        "image_url": image_url,
    }
    try:
        response = client.table("analyses").insert(payload).execute()
        rows = response.data or []
        if not rows or "id" not in rows[0]:
            raise DatabaseError("Supabase did not return an analysis ID after insert.")
        return str(rows[0]["id"])
    except DatabaseError:
        raise
    except Exception as exc:
        raise DatabaseError(f"Failed to save analysis to Supabase: {exc}") from exc


def save_recommendations(
    analysis_id: str,
    recommendations: list[dict[str, Any]],
) -> None:
    """Insert ranked material recommendations for a saved analysis."""
    if not recommendations:
        return

    client = get_supabase_client()
    rows = []
    for item in recommendations:
        material_id = item.get("material_id")
        if material_id is None:
            continue
        rows.append(
            {
                "analysis_id": analysis_id,
                "material_id": int(material_id),
                "rank": int(item["rank"]),
                "score": round(float(item["score"]), 2),
                "reasons": item.get("reasons", []),
                "warnings": item.get("warnings", []),
            }
        )

    if not rows:
        return

    try:
        client.table("recommendations").insert(rows).execute()
    except Exception as exc:
        raise DatabaseError(f"Failed to save recommendations to Supabase: {exc}") from exc


def save_feedback(
    analysis_id: str,
    rating: int,
    comment: str | None = None,
) -> None:
    """Save user feedback (+1 thumbs up, -1 thumbs down) for an analysis."""
    if rating not in (-1, 1):
        raise ValueError("rating must be 1 or -1")

    client = get_supabase_client()
    payload = {
        "analysis_id": analysis_id,
        "rating": int(rating),
        "comment": (comment or "").strip() or None,
    }
    try:
        client.table("feedback").insert(payload).execute()
    except Exception as exc:
        raise DatabaseError(f"Failed to save feedback to Supabase: {exc}") from exc


def fetch_history(limit: int = 25) -> list[dict[str, Any]]:
    """Fetch recent analyses along with their recommendations and feedback."""
    client = get_supabase_client()
    try:
        analyses_resp = (
            client.table("analyses")
            .select("*")
            .order("created_at", desc=True)
            .limit(limit)
            .execute()
        )
        analyses = list(analyses_resp.data or [])
        if not analyses:
            return []

        analysis_ids = [row["id"] for row in analyses]

        recs_resp = (
            client.table("recommendations")
            .select("*, materials(name, sustainability_score, cost_level)")
            .in_("analysis_id", analysis_ids)
            .order("rank")
            .execute()
        )
        fb_resp = (
            client.table("feedback")
            .select("*")
            .in_("analysis_id", analysis_ids)
            .order("created_at", desc=True)
            .execute()
        )

        recs_by_analysis: dict[str, list[dict[str, Any]]] = {}
        for rec in recs_resp.data or []:
            aid = str(rec["analysis_id"])
            recs_by_analysis.setdefault(aid, []).append(rec)

        fb_by_analysis: dict[str, list[dict[str, Any]]] = {}
        for fb in fb_resp.data or []:
            aid = str(fb["analysis_id"])
            fb_by_analysis.setdefault(aid, []).append(fb)

        for row in analyses:
            aid = str(row["id"])
            row["recommendations"] = recs_by_analysis.get(aid, [])
            row["feedback"] = fb_by_analysis.get(aid, [])

        return analyses
    except Exception as exc:
        raise DatabaseError(f"Failed to load analysis history from Supabase: {exc}") from exc
