"""Reusable Streamlit UI cards, chips, gauges, and Plotly radar chart for SmartPack AI."""

from __future__ import annotations

import html
from typing import Any

import altair as alt
import pandas as pd
import streamlit as st

try:
    import plotly.graph_objects as go
except ImportError:  # pragma: no cover - fallback handled cleanly
    go = None  # type: ignore[assignment]

from src.config import (
    ACIDITY_LEVELS,
    BUDGET_LEVELS,
    FOOD_CATEGORIES,
    LEVELS_LMH,
    SERVING_TEMPS,
    TRANSPORT_DISTANCES,
    USAGE_TYPES,
)
from src.recommender import MaterialRecommendation, RecommendationResult

COST_LABELS = {1: "Very Low", 2: "Low", 3: "Moderate", 4: "High", 5: "Premium"}

def render_hero_banner() -> None:
    """Render the green-to-teal gradient hero header at the top of the page."""
    st.markdown(
        """
        <div class="sp-hero">
            <h1>📦 SmartPack AI</h1>
            <p>Smart, sustainable packaging for every dish</p>
            <div class="sp-hero-badges">
                <span class="sp-hero-badge">✨ AI Vision</span>
                <span class="sp-hero-badge">🌿 Eco Score</span>
                <span class="sp-hero-badge">🛡️ FSSAI Aware</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_step_header(step_number: int, title: str, subtitle: str = "") -> None:
    """Render a pill-style numbered step header."""
    safe_title = html.escape(title)
    safe_sub = html.escape(subtitle)
    sub_html = f'<span class="sp-step-sub">{safe_sub}</span>' if safe_sub else ""
    st.markdown(
        f"""
        <div class="sp-step-header">
            <span class="sp-step-pill">Step {step_number} · {safe_title}</span>
            {sub_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_alert_card(
    message: str,
    variant: str = "info",
    title: str | None = None,
) -> None:
    """Render a friendly rounded alert card instead of harsh default banners."""
    icons = {
        "info": "💡",
        "warning": "🌤️",
        "error": "⚠️",
        "success": "✅",
    }
    cls = f"sp-alert sp-alert-{variant if variant in icons else 'info'}"
    icon = icons.get(variant, "💡")
    safe_msg = html.escape(message)
    title_html = f"<strong>{html.escape(title)}:</strong> " if title else ""
    st.markdown(
        f'<div class="{cls}"><span>{icon}</span><div>{title_html}{safe_msg}</div></div>',
        unsafe_allow_html=True,
    )


def render_input_mode_selector() -> str:
    """Render three selectable input-mode cards (Camera, Description, Both)."""
    if "input_mode_key" not in st.session_state:
        st.session_state["input_mode_key"] = "both"

    options = [
        {
            "key": "camera_upload",
            "icon": "📸",
            "title": "Camera",
            "desc": "Snap a dish photo or upload from device",
            "btn": "Use Camera / Upload",
        },
        {
            "key": "description_only",
            "icon": "📝",
            "title": "Description",
            "desc": "Type dish name, gravy, sides & notes",
            "btn": "Use Description",
        },
        {
            "key": "both",
            "icon": "✨",
            "title": "Both (Recommended)",
            "desc": "Photo + text for best accuracy on mixed meals",
            "btn": "Use Both",
        },
    ]

    active_key = st.session_state["input_mode_key"]
    cols = st.columns(3, gap="medium")
    for col, opt in zip(cols, options):
        is_active = active_key == opt["key"]
        card_cls = "sp-mode-card sp-mode-card-active" if is_active else "sp-mode-card"
        active_tag = " ✓" if is_active else ""
        with col:
            st.markdown(
                f"""
                <div class="{card_cls}">
                    <div class="sp-mode-icon">{opt['icon']}</div>
                    <div class="sp-mode-title">{opt['title']}{active_tag}</div>
                    <div class="sp-mode-desc">{opt['desc']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button(
                "Selected" if is_active else opt["btn"],
                key=f"mode_btn_{opt['key']}",
                type="secondary",
                width="stretch",
            ):
                st.session_state["input_mode_key"] = opt["key"]
                st.rerun()

    return str(st.session_state["input_mode_key"])


def render_context_inputs() -> dict[str, Any]:
    """Render operational and packaging context controls inside a clean rounded card."""
    with st.container(border=True):
        col1, col2 = st.columns(2, gap="large")
        with col1:
            serving_temp = st.selectbox(
                "🌡️ Serving Temperature",
                options=list(SERVING_TEMPS),
                index=0,
                format_func=lambda x: x.capitalize(),
                key="ctx_serving_temp",
            )
            usage = st.selectbox(
                "🚚 Usage Channel",
                options=list(USAGE_TYPES),
                index=2,
                format_func=lambda x: x.title(),
                key="ctx_usage",
            )
            expected_hours = st.number_input(
                "⏱️ Expected Time Before Consumption (hours)",
                min_value=0.25,
                max_value=48.0,
                value=1.0,
                step=0.25,
                key="ctx_expected_hours",
            )
        with col2:
            transport_distance = st.selectbox(
                "📍 Transport Distance",
                options=list(TRANSPORT_DISTANCES),
                index=1,
                format_func=lambda x: x.capitalize(),
                key="ctx_transport_distance",
            )
            budget_level = st.selectbox(
                "💰 Packaging Budget Level",
                options=list(BUDGET_LEVELS),
                index=1,
                format_func=lambda x: x.capitalize(),
                key="ctx_budget_level",
            )

        st.markdown("---")
        t1, t2, t3 = st.columns(3)
        with t1:
            microwave_safe_needed = st.toggle(
                "🔥 Microwave-safe needed",
                value=False,
                key="ctx_microwave_safe",
            )
        with t2:
            leak_proof_needed = st.toggle(
                "💧 Leak-proof needed",
                value=False,
                key="ctx_leak_proof",
            )
        with t3:
            eco_friendly_priority = st.toggle(
                "🌿 Eco-friendly priority",
                value=True,
                key="ctx_eco_priority",
            )

    return {
        "serving_temp": serving_temp,
        "usage": usage,
        "expected_hours": float(expected_hours),
        "transport_distance": transport_distance,
        "budget_level": budget_level,
        "microwave_safe_needed": microwave_safe_needed,
        "leak_proof_needed": leak_proof_needed,
        "eco_friendly_priority": eco_friendly_priority,
    }


def _level_chip_class(level: str, metric: str) -> str:
    """Return CSS chip color class for detected food attributes."""
    lvl = level.lower()
    if metric == "moisture":
        return "sp-chip-blue" if lvl in ("medium", "high") else "sp-chip-slate"
    if metric == "oil":
        return "sp-chip-orange" if lvl in ("medium", "high") else "sp-chip-slate"
    if metric == "spice":
        return "sp-chip-red" if lvl == "high" else ("sp-chip-orange" if lvl == "medium" else "sp-chip-slate")
    if metric == "steam":
        return "sp-chip-amber" if lvl in ("medium", "high") else "sp-chip-slate"
    if metric == "acidity":
        return "sp-chip-purple" if lvl == "high" else "sp-chip-slate"
    return "sp-chip-green"


def render_detected_attribute_chips(profile: dict[str, Any]) -> None:
    """Display colored attribute chips summarizing the AI-detected food profile."""
    category = html.escape(str(profile.get("category", "mixed")))
    moisture = html.escape(str(profile.get("moisture_level", "medium")))
    oil = html.escape(str(profile.get("oil_fat_level", "medium")))
    spice = html.escape(str(profile.get("spiciness", "medium")))
    acidity = html.escape(str(profile.get("acidity", "neutral")))
    steam = html.escape(str(profile.get("steam_or_condensation_risk", "medium")))
    confidence = int(round(float(profile.get("confidence", 0.0)) * 100))

    chips = [
        ("sp-chip-green", f"🍽️ Category: {category}"),
        (_level_chip_class(moisture, "moisture"), f"💧 Moisture: {moisture}"),
        (_level_chip_class(oil, "oil"), f"🛢️ Oil/Fat: {oil}"),
        (_level_chip_class(spice, "spice"), f"🌶️ Spice: {spice}"),
        (_level_chip_class(acidity, "acidity"), f"🍋 Acidity: {acidity}"),
        (_level_chip_class(steam, "steam"), f"💨 Steam Risk: {steam}"),
        ("sp-chip-green" if confidence >= 70 else "sp-chip-slate", f"🎯 AI Confidence: {confidence}%"),
    ]
    chip_html = "".join(
        f'<span class="sp-chip {cls}">{label}</span>' for cls, label in chips
    )
    st.markdown(f'<div class="sp-chip-row">{chip_html}</div>', unsafe_allow_html=True)


def render_editable_food_profile(
    initial_profile: dict[str, Any],
    form_version: int = 0,
) -> dict[str, Any] | None:
    """Display colored chips + editable HITL food attribute form inside a rounded card."""
    render_detected_attribute_chips(initial_profile)

    with st.form(f"food_profile_editor_{form_version}", clear_on_submit=False):
        st.caption("Human-in-the-loop review — fine-tune any detected attribute before scoring.")
        c1, c2 = st.columns(2)
        with c1:
            food_name = st.text_input(
                "Dish / Food Name",
                value=str(initial_profile.get("food_name", "")),
                key=f"fp_name_{form_version}",
            )
            cat_default = str(initial_profile.get("category", "mixed"))
            cat_idx = FOOD_CATEGORIES.index(cat_default) if cat_default in FOOD_CATEGORIES else 8
            category = st.selectbox(
                "Food Category",
                options=list(FOOD_CATEGORIES),
                index=cat_idx,
                key=f"fp_category_{form_version}",
            )
            is_complex_dish = st.checkbox(
                "Complex / Multi-component dish (e.g., thali, combo, biryani + raita)",
                value=bool(initial_profile.get("is_complex_dish", False)),
                key=f"fp_complex_{form_version}",
            )
            components_str = st.text_input(
                "Components (comma-separated)",
                value=", ".join(initial_profile.get("components", [])),
                key=f"fp_components_{form_version}",
            )

        with c2:
            def _idx(val: Any, options: tuple[str, ...], fallback: int = 1) -> int:
                s = str(val or "").lower()
                return options.index(s) if s in options else fallback

            moisture_level = st.selectbox(
                "Moisture Level",
                options=list(LEVELS_LMH),
                index=_idx(initial_profile.get("moisture_level"), LEVELS_LMH),
                key=f"fp_moisture_{form_version}",
            )
            oil_fat_level = st.selectbox(
                "Oil / Fat Level",
                options=list(LEVELS_LMH),
                index=_idx(initial_profile.get("oil_fat_level"), LEVELS_LMH),
                key=f"fp_oil_{form_version}",
            )
            acidity = st.selectbox(
                "Acidity",
                options=list(ACIDITY_LEVELS),
                index=_idx(initial_profile.get("acidity"), ACIDITY_LEVELS),
                key=f"fp_acidity_{form_version}",
            )
            spiciness = st.selectbox(
                "Spiciness",
                options=list(LEVELS_LMH),
                index=_idx(initial_profile.get("spiciness"), LEVELS_LMH),
                key=f"fp_spiciness_{form_version}",
            )
            steam_risk = st.selectbox(
                "Steam / Condensation Risk",
                options=list(LEVELS_LMH),
                index=_idx(initial_profile.get("steam_or_condensation_risk"), LEVELS_LMH),
                key=f"fp_steam_{form_version}",
            )

        notes = st.text_area(
            "Packaging Notes / Observed Image-Text Conflicts",
            value=str(initial_profile.get("notes", "")),
            height=80,
            key=f"fp_notes_{form_version}",
        )

        submitted = st.form_submit_button(
            "Confirm Attributes & Recommend Packaging",
            type="primary",
            width="stretch",
        )

    if not submitted:
        return None

    clean_name = food_name.strip() or "Custom Food Item"
    components = [c.strip() for c in components_str.split(",") if c.strip()] or [clean_name]
    confidence = float(initial_profile.get("confidence", 0.0))
    return {
        "food_name": clean_name,
        "category": category,
        "is_complex_dish": is_complex_dish,
        "components": components,
        "moisture_level": moisture_level,
        "oil_fat_level": oil_fat_level,
        "acidity": acidity,
        "spiciness": spiciness,
        "steam_or_condensation_risk": steam_risk,
        "confidence": confidence,
        "notes": notes.strip(),
    }


def _build_circular_gauge_svg(score: float, is_top: bool) -> str:
    """Create a crisp circular SVG score gauge (0-100)."""
    clamped = max(0.0, min(100.0, score))
    radius = 24
    circumference = 2 * 3.14159265 * radius
    offset = circumference * (1.0 - clamped / 100.0)
    stroke_color = "#16A34A" if is_top else "#0F6B3A"
    return (
        f'<svg width="64" height="64" viewBox="0 0 64 64" aria-label="Score {int(round(clamped))}">'
        f'<circle cx="32" cy="32" r="{radius}" fill="none" stroke="#DCFCE7" stroke-width="6" />'
        f'<circle cx="32" cy="32" r="{radius}" fill="none" stroke="{stroke_color}" stroke-width="6" '
        f'stroke-linecap="round" stroke-dasharray="{circumference:.2f}" stroke-dashoffset="{offset:.2f}" '
        f'transform="rotate(-90 32 32)" />'
        f'<text x="32" y="36" text-anchor="middle" font-family="Poppins, sans-serif" '
        f'font-size="14" font-weight="700" fill="#1B2B24">{int(round(clamped))}</text>'
        f"</svg>"
    )


def _render_single_recommendation_card(rec: MaterialRecommendation) -> None:
    """Render one packaging recommendation card with gauge, chips, reasons, and warnings."""
    is_top = rec.rank == 1
    card_cls = "sp-rec-card sp-rec-card-top" if is_top else "sp-rec-card"
    ribbon_html = (
        '<div class="sp-best-ribbon">🏆 Best Match</div>'
        if is_top
        else f'<div class="sp-rank-pill">Option #{rec.rank}</div>'
    )

    cap_chips: list[str] = []
    if rec.microwave_safe:
        cap_chips.append('<span class="sp-chip sp-chip-green">🔥 Microwave-Safe</span>')
    if rec.freezer_safe:
        cap_chips.append('<span class="sp-chip sp-chip-blue">❄️ Freezer-Safe</span>')
    if rec.biodegradable:
        cap_chips.append('<span class="sp-chip sp-chip-green">🌱 Biodegradable</span>')
    if rec.recyclable:
        cap_chips.append('<span class="sp-chip sp-chip-slate">♻️ Recyclable</span>')
    caps_html = f'<div class="sp-chip-row">{"".join(cap_chips)}</div>' if cap_chips else ""

    reasons_html = "".join(
        f'<div class="sp-reason-item"><span class="sp-check-icon">✓</span>'
        f'<span>{html.escape(r[0].upper() + r[1:] if r else r)}</span></div>'
        for r in rec.reasons
    )

    if rec.warnings:
        warnings_html = "".join(
            f'<div class="sp-warning-chip"><span>⚠</span><span>{html.escape(w)}</span></div>'
            for w in rec.warnings
        )
    else:
        warnings_html = (
            '<div class="sp-reason-item"><span class="sp-check-icon">✓</span>'
            "<span>No operational warnings for this context.</span></div>"
        )

    gauge_svg = _build_circular_gauge_svg(rec.score, is_top=is_top)
    eco_stars = "🌿" * rec.sustainability_rating
    cost_marks = COST_LABELS.get(int(rec.relative_cost), "N/A")
    compliance_label = "FSSAI OK" if "compliant" in rec.regulatory_note.lower() else "Check Grade"

    card_html = (
        f'<div class="{card_cls}">'
        f"{ribbon_html}"
        f'<div class="sp-rec-title">{html.escape(rec.material_name)}</div>'
        f'<div class="sp-gauge-wrap">'
        f"{gauge_svg}"
        f'<div><div style="font-size:0.78rem;color:#5B6B63;font-weight:600;">Suitability Score</div>'
        f'<div style="font-size:1.05rem;font-weight:700;color:#1B2B24;">{rec.score:.0f} / 100</div></div>'
        f"</div>"
        f"{caps_html}"
        f'<div class="sp-meta-grid">'
        f'<div class="sp-meta-box">🌿 Eco<strong>{rec.sustainability_rating}/5</strong></div>'
                f'<div class="sp-meta-box">💰 Cost<strong>{cost_marks}</strong></div>'
        f'<div class="sp-meta-box">🛡️ Compliance<strong>{compliance_label}</strong></div>'
        f"</div>"
        f'<div style="font-size:0.82rem;font-weight:700;color:#0F6B3A;margin-bottom:0.35rem;">Why it fits</div>'
        f"{reasons_html}"
        f'<div style="font-size:0.82rem;font-weight:700;color:#92400E;margin:0.65rem 0 0.25rem 0;">Watch-outs</div>'
        f"{warnings_html}"
        f'<div class="sp-reg-note">🛡️ {html.escape(rec.regulatory_note)} · {eco_stars}</div>'
        f"</div>"
    )
    st.markdown(card_html, unsafe_allow_html=True)


def render_score_breakdown_chart(rec: MaterialRecommendation) -> None:
    """Render a styled Plotly radar chart in the green palette for the top pick."""
    labels = [cs.label for cs in rec.criterion_scores]
    fits = [round(cs.raw_fit * 100, 1) for cs in rec.criterion_scores]

    if go is not None and labels:
        closed_labels = labels + [labels[0]]
        closed_fits = fits + [fits[0]]

        fig = go.Figure(
            data=[
                go.Scatterpolar(
                    r=closed_fits,
                    theta=closed_labels,
                    fill="toself",
                    fillcolor="rgba(22, 163, 74, 0.22)",
                    line=dict(color="#16A34A", width=3),
                    marker=dict(color="#0F6B3A", size=7),
                    name=rec.material_name,
                    hovertemplate="%{theta}: <b>%{r:.0f}%</b><extra></extra>",
                )
            ]
        )
        fig.update_layout(
            title=dict(
                text=f"Criteria Fit Radar — {rec.material_name}",
                font=dict(family="Poppins, sans-serif", size=16, color="#1B2B24"),
                x=0.02,
            ),
            polar=dict(
                bgcolor="#F6FBF8",
                radialaxis=dict(
                    visible=True,
                    range=[0, 100],
                    tickvals=[25, 50, 75, 100],
                    gridcolor="rgba(15, 107, 58, 0.16)",
                    linecolor="rgba(15, 107, 58, 0.20)",
                    tickfont=dict(size=10, color="#5B6B63"),
                ),
                angularaxis=dict(
                    gridcolor="rgba(15, 107, 58, 0.14)",
                    linecolor="rgba(15, 107, 58, 0.22)",
                    tickfont=dict(size=12, color="#1B2B24", family="Inter, sans-serif"),
                ),
            ),
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            showlegend=False,
            height=380,
            margin=dict(l=60, r=60, t=55, b=40),
        )
        with st.container(border=True):
            st.plotly_chart(fig, width="stretch")
        return

    # Fallback Altair chart if Plotly is unavailable
    df = pd.DataFrame(
        [
            {"Criterion": cs.label, "Fit (%)": round(cs.raw_fit * 100, 1)}
            for cs in rec.criterion_scores
        ]
    )
    chart = (
        alt.Chart(df)
        .mark_bar(color="#16A34A", cornerRadiusTopRight=5, cornerRadiusBottomRight=5)
        .encode(
            x=alt.X("Fit (%):Q", scale=alt.Scale(domain=[0, 100])),
            y=alt.Y("Criterion:N", sort="-x", title=None),
        )
        .properties(height=260, title=f"Score Breakdown — {rec.material_name}")
    )
    st.altair_chart(chart, width="stretch")


def render_recommendation_results(
    result: RecommendationResult,
    explanation: str | None = None,
) -> None:
    """Render Top 3 side-by-side recommendation cards, Gemini summary, and Plotly radar chart."""
    if not result.recommendations:
        render_alert_card(
            "No materials satisfied all mandatory constraints simultaneously. "
            "Try relaxing one of the hard toggles (e.g., microwave-safe or leak-proof) or changing serving temperature.",
            variant="warning",
            title="No Exact Match",
        )
        if result.excluded:
            with st.expander("See why materials were excluded"):
                for item in result.excluded:
                    st.write(f"- **{item['material_name']}**: {item['reason']}")
        return

    if explanation:
        render_alert_card(explanation, variant="success", title="AI Packaging Rationale")

    cols = st.columns(len(result.recommendations), gap="medium")
    for col, rec in zip(cols, result.recommendations):
        with col:
            _render_single_recommendation_card(rec)

    st.markdown("<div style='height:0.6rem;'></div>", unsafe_allow_html=True)
    render_score_breakdown_chart(result.recommendations[0])

    if result.excluded:
        with st.expander(f"Excluded materials ({len(result.excluded)} filtered out by mandatory constraints)"):
            for item in result.excluded:
                st.write(f"- **{item['material_name']}**: {item['reason']}")


def render_history_items(history_rows: list[dict[str, Any]]) -> None:
    """Render past analyses and their stored recommendations/feedback."""
    if not history_rows:
        render_alert_card(
            "No past analyses found yet. Run an analysis on the Analyze Food page first.",
            variant="info",
            title="Empty History",
        )
        return

    for row in history_rows:
        food = row.get("food_json") or {}
        ctx = row.get("context_json") or {}
        recs = row.get("recommendations") or []
        feedback_list = row.get("feedback") or []

        food_name = food.get("food_name", "Unnamed Dish")
        category = food.get("category", "-")
        created_at = str(row.get("created_at", ""))[:19].replace("T", " ")

        header = f"🍽️ {food_name} ({category}) · {ctx.get('serving_temp', '-')} {ctx.get('usage', '-')} · {created_at} UTC"
        with st.expander(header):
            c1, c2 = st.columns(2)
            with c1:
                st.markdown("**Detected Food Profile**")
                st.write(f"- Input mode: `{row.get('input_mode')}`")
                if row.get("user_description"):
                    st.write(f"- Description: {row.get('user_description')}")
                st.write(
                    f"- Moisture: `{food.get('moisture_level')}` | Oil/Fat: `{food.get('oil_fat_level')}` | "
                    f"Acidity: `{food.get('acidity')}` | Steam risk: `{food.get('steam_or_condensation_risk')}`"
                )
            with c2:
                st.markdown("**Context**")
                st.write(
                    f"- Temp: `{ctx.get('serving_temp')}` | Usage: `{ctx.get('usage')}` | "
                    f"Hold: `{ctx.get('expected_hours')}h` | Distance: `{ctx.get('transport_distance')}` | "
                    f"Budget: `{ctx.get('budget_level')}`"
                )
                st.write(
                    f"- Microwave: `{ctx.get('microwave_safe_needed')}` | "
                    f"Leak-proof: `{ctx.get('leak_proof_needed')}` | "
                    f"Eco priority: `{ctx.get('eco_friendly_priority')}`"
                )

            if recs:
                st.markdown("**Top Recommendations**")
                for rec in recs:
                    mat_info = rec.get("materials") or {}
                    mat_name = mat_info.get("name") or f"Material #{rec.get('material_id')}"
                    st.write(f"**#{rec.get('rank')} {mat_name}** — Score: `{rec.get('score')}/100`")
                    reasons = rec.get("reasons") or []
                    if reasons:
                        st.caption("Reasons: " + "; ".join(reasons))

            if feedback_list:
                st.markdown("**User Feedback**")
                for fb in feedback_list:
                    thumb = "👍 Helpful" if fb.get("rating") == 1 else "👎 Needs improvement"
                    comment = fb.get("comment") or ""
                    st.write(f"- {thumb}" + (f": {comment}" if comment else ""))


def render_about_page() -> None:
    """Render system overview, MCDA methodology, and future improvements."""
    render_hero_banner()
    with st.container(border=True):
        st.subheader("How SmartPack AI Works")
        st.markdown(
            """
            **SmartPack AI** helps restaurants, cloud kitchens, takeaway counters, and delivery brands
            choose optimal food packaging materials by combining **multimodal AI food analysis** (Google Gemini)
            with an **explainable Weighted Multi-Criteria Decision Analysis (MCDA)** engine backed by PostgreSQL (Supabase).

            1. **Multimodal Food Inspection**: A photo and/or dish description is analyzed by Gemini to infer
               food category, moisture, oil/fat, acidity, spiciness, and steam/condensation risk.
            2. **Human-in-the-Loop Verification**: Operators inspect colored attribute chips and edit any
               detected field before scoring.
            3. **Hard-Constraint Filtering**: Materials failing mandatory requirements (microwave-safe,
               leak-proof rating ≥ 4/5, hot-food heat tolerance ≥ 3/5, or freezer safety) are excluded first.
            4. **Transparent Weighted MCDA Scoring**: Surviving materials are scored across 7 criteria
               (Heat Fit, Grease Resistance, Moisture Barrier, Leak-Proof Integrity, Sustainability, Cost Fit,
               and Shelf-Life Compatibility) with higher sustainability weighting when **Eco-friendly priority** is active.
            5. **Auditability & Feedback Loop**: Every request, top-3 recommendation, and operator feedback
               is persisted to Supabase for analytics and future model training.
            """
        )

    with st.container(border=True):
        st.subheader("Future Roadmap")
        st.markdown(
            """
            - **TOPSIS / XGBoost Ranking**: Benchmark linear MCDA against TOPSIS and an XGBoost ranker trained on operator feedback.
            - **Fine-Tuned Food Vision CNN**: Pair Gemini with a domain-specific food-packaging classifier for edge inference.
            - **IoT & Cold-Chain Sensors**: Stream live temperature and humidity telemetry from delivery bags to predict condensation.
            - **Shelf-Life & Cost Simulator**: Model crispiness half-life and bulk supplier unit economics.
            """
        )
