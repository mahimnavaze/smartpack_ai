"""Streamlit entry point for SmartPack AI."""

from __future__ import annotations

from typing import Any

import streamlit as st
from PIL import Image, UnidentifiedImageError

from src.config import APP_TITLE, FALLBACK_MATERIALS, get_settings
from src.db import (
    DatabaseError,
    fetch_history,
    fetch_materials,
    save_analysis,
    save_feedback,
    save_recommendations,
)
from src.recommender import recommend_packaging, score_sector_materials
from src.sectors import SECTORS
from src.styles import inject_styles
from src.ui_components import (
    render_about_page,
    render_alert_card,
    render_context_inputs,
    render_editable_food_profile,
    render_hero_banner,
    render_history_items,
    render_input_mode_selector,
    render_recommendation_results,
    render_step_header,
)
from src.vision_ai import (
    VisionAIError,
    analyze_food_with_gemini,
    generate_top_choice_explanation,
)

st.set_page_config(
    page_title=APP_TITLE,
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_data(ttl=300, show_spinner=False)
def load_materials_cached() -> tuple[list[dict[str, Any]], bool, str | None]:
    """Load packaging materials from Supabase (cached 5 min) with graceful fallback."""
    try:
        rows = fetch_materials()
        return rows, True, None
    except DatabaseError as exc:
        return list(FALLBACK_MATERIALS), False, str(exc)


def _default_manual_profile(description: str = "") -> dict[str, Any]:
    """Return a clean baseline food profile when user chooses manual entry or AI falls back."""
    return {
        "food_name": description.strip()[:60] if description.strip() else "",
        "category": "mixed",
        "is_complex_dish": False,
        "components": [description.strip()] if description.strip() else [],
        "moisture_level": "medium",
        "oil_fat_level": "medium",
        "acidity": "neutral",
        "spiciness": "medium",
        "steam_or_condensation_risk": "medium",
        "confidence": 0.0,
        "notes": "Manual entry mode.",
    }


def _open_uploaded_image(uploaded_file: Any) -> Image.Image | None:
    """Safely open an uploaded or camera-captured image into a PIL Image."""
    if uploaded_file is None:
        return None
    try:
        uploaded_file.seek(0)
        return Image.open(uploaded_file)
    except (UnidentifiedImageError, OSError) as exc:
        render_alert_card(f"Could not read the selected image file: {exc}", variant="warning")
        return None


def _persist_run_to_supabase(
    input_mode_key: str,
    user_description: str,
    confirmed_food: dict[str, Any],
    context: dict[str, Any],
    result_dicts: list[dict[str, Any]],
) -> tuple[str | None, str | None]:
    """Save analysis and top recommendations to Supabase, returning (analysis_id, error_msg)."""
    try:
        analysis_id = save_analysis(
            input_mode=input_mode_key,
            user_description=user_description,
            food_json=confirmed_food,
            context_json=context,
            image_url=None,
        )
        save_recommendations(analysis_id, result_dicts)
        return analysis_id, None
    except DatabaseError as exc:
        return None, str(exc)

def _render_sector_results(ranked: list[dict[str, Any]], sector_key: str) -> None:
    """Render ranked packaging cards for Farmer and Packaged Food sectors."""
    if not ranked:
        render_alert_card(
            "No materials matched your current sector and budget filters. Try widening your budget level.",
            variant="warning",
            title="No Matches Found",
        )
        return

    for idx, item in enumerate(ranked[:3], start=1):
        with st.container(border=True):
            badge = "🥇 Best Match" if idx == 1 else f"#{idx} Alternative"
            head_col, score_col = st.columns([3, 1])
            with head_col:
                st.caption(badge)
                st.markdown(f"### {item.get('name', 'Material')}")
            with score_col:
                st.metric("Match Score", f"{round(item.get('match_score', 0))}/100")

            m1, m2, m3, m4 = st.columns(4)
            m1.write(f"**💰 Cost**\n\n{item.get('cost_label', 'N/A')}")
            m2.write(f"**🌿 Eco**\n\n{item.get('sustainability_score', 'N/A')}/5")

            if sector_key == "farmer":
                m3.write(
                    f"**💨 Ventilation / Cushioning**\n\n"
                    f"{item.get('ventilation', '-')}/5 · {item.get('cushioning', '-')}/5"
                )
                m4.write(
                    f"**📦 Stack / Capacity**\n\n"
                    f"{item.get('stack_strength', '-')}/5 · ~{item.get('bulk_capacity_kg', '-')} kg"
                )
            elif sector_key == "packaged":
                m3.write(
                    f"**🛡️ O₂ / Light Barrier**\n\n"
                    f"{item.get('oxygen_barrier', '-')}/5 · {item.get('light_barrier', '-')}/5"
                )
                m4.write(
                    f"**💧 Moisture / Shelf Life**\n\n"
                    f"{item.get('moisture_barrier', '-')}/5 · ~{item.get('shelf_life_months', '-')} mo"
                )

            if item.get("best_for"):
                st.markdown(f"**Best for:** {item['best_for']}")
            if item.get("limitations"):
                st.caption(f"**Limitations:** {item['limitations']}")

            for warn in item.get("warnings", []):
                st.warning(warn)

def _render_non_restaurant_workflow(
    sector_key: str,
    materials: list[dict[str, Any]],
) -> None:
    """Render the dedicated workflow for Farmer & Packaged Food sectors."""
    sector_info = SECTORS[sector_key]
    render_step_header(1, "Attributes", f"Specify your {sector_info['label']} details")

    context: dict[str, Any] = {"sector": sector_key}
    item_name = ""

    with st.container(border=True):
        item_name = st.text_input(
            "Item / Crop / Product Name",
            placeholder=(
                "e.g., Bajra, Tomatoes, Spinach, Alphonso Mango"
                if sector_key == "farmer"
                else "e.g., Potato Wafers, Soya Sticks, Masala Bhujia"
            ),
            key=f"{sector_key}_item_name",
        )

        if sector_key == "farmer":
            col1, col2 = st.columns(2, gap="medium")
            with col1:
                context["category"] = st.selectbox("Produce Category", sector_info["categories"])
                context["bruise_risk"] = st.selectbox("Bruising / Crush Risk", ["Low", "Medium", "High"])
                context["breathability_need"] = st.selectbox(
                    "Breathability Need",
                    ["Low (Dry Grains/Millets)", "Medium", "High (Fresh Produce)"],
                )
            with col2:
                context["transport_distance"] = st.selectbox(
                    "Transport Distance",
                    ["Local (<50 km)", "Regional (50-300 km)", "Long-haul (>300 km)"],
                )
                context["budget_level"] = st.selectbox("Budget Level", ["Low", "Medium", "High"])

        elif sector_key == "packaged":
            col1, col2 = st.columns(2, gap="medium")
            with col1:
                context["category"] = st.selectbox("Product Category", sector_info["categories"])
                context["moisture_sensitivity"] = st.selectbox(
                    "Moisture Sensitivity (Soggy Risk)", ["Low", "Medium", "High"]
                )
                context["oxidation_sensitivity"] = st.selectbox(
                    "Oxidation / Fat Sensitivity", ["Low", "Medium", "High"]
                )
            with col2:
                context["target_shelf_life_mo"] = st.slider("Target Shelf Life (months)", 1, 18, 6)
                context["nitrogen_flush"] = st.checkbox("Use Nitrogen (N₂) Flushing", value=True)
                context["budget_level"] = st.selectbox("Budget Level", ["Low", "Medium", "High"])

    if st.button("🚀 Get Packaging Recommendations", type="primary", width="stretch"):
        ranked = score_sector_materials(materials, sector_key, context)
        st.session_state[f"{sector_key}_last_ranked"] = ranked
        st.session_state[f"{sector_key}_last_item"] = item_name

    last_ranked = st.session_state.get(f"{sector_key}_last_ranked")
    if last_ranked is not None:
        label_name = st.session_state.get(f"{sector_key}_last_item") or "your item"
        render_step_header(2, "Recommendations", f"Top packaging materials ranked for {label_name}")
        _render_sector_results(last_ranked, sector_key)


def render_analyze_page(materials: list[dict[str, Any]], db_connected: bool) -> None:
    """Render the main food analysis and packaging recommendation workflow."""
    render_hero_banner()

    # Sector Selector: Restaurant | Farmer | Packaged Food
    sector_key = st.radio(
        "Select Packaging Sector",
        options=list(SECTORS.keys()),
        format_func=lambda k: SECTORS[k]["label"],
        horizontal=True,
        key="active_sector",
    )
    st.caption(SECTORS[sector_key]["description"])

    if sector_key in ("farmer", "packaged"):
        _render_non_restaurant_workflow(sector_key, materials)
        return

    # ---------------- Existing Restaurant & Cooked Dishes Workflow ----------------
    render_step_header(1, "Capture", "Select an input method and provide your dish photo or description")
    input_mode_key = render_input_mode_selector()

    captured_image: Image.Image | None = None
    user_description = ""

    with st.container(border=True):
        if input_mode_key in ("camera_upload", "both"):
            img_col1, img_col2 = st.columns(2, gap="medium")
            with img_col1:
                camera_photo = st.camera_input("📸 Take a photo of the dish", key="food_camera")
            with img_col2:
                uploaded_photo = st.file_uploader(
                    "🖼️ Or upload a food image (fallback / desktop)",
                    type=["png", "jpg", "jpeg", "webp"],
                    key="food_uploader",
                )
            chosen_file = camera_photo or uploaded_photo
            if chosen_file is not None:
                captured_image = _open_uploaded_image(chosen_file)
                if captured_image is not None:
                    st.image(captured_image, caption="Selected Dish Preview", width=260)

        if input_mode_key in ("description_only", "both"):
            user_description = st.text_area(
                "📝 Describe the dish, sides, gravies, or packaging concerns",
                placeholder="e.g., Hot chicken dum biryani with raita and salan gravy, 45-min delivery",
                height=96,
                key="food_description_input",
            )

    # Step 2: Serving & Logistics Context
    render_step_header(2, "Context", "Tell us how the food is served, transported, and budgeted")
    context = render_context_inputs()

    # Action buttons
    st.markdown("<div style='height:0.35rem;'></div>", unsafe_allow_html=True)
    btn_col1, btn_col2 = st.columns([3, 1], gap="medium")
    with btn_col1:
        analyze_clicked = st.button("✨ Analyze Food with AI", type="primary", width="stretch")
    with btn_col2:
        manual_clicked = st.button("Enter Attributes Manually", type="secondary", width="stretch")

    if analyze_clicked:
        if captured_image is None and not user_description.strip():
            render_alert_card(
                "Please provide a food photo, a text description, or both before analyzing.",
                variant="warning",
                title="Input Needed",
            )
        else:
            with st.spinner("Analyzing your dish..."):
                try:
                    profile = analyze_food_with_gemini(
                        image=captured_image,
                        description=user_description,
                        context=context,
                    )
                    st.session_state["detected_food_profile"] = profile
                    st.session_state["profile_version"] = st.session_state.get("profile_version", 0) + 1
                    st.session_state["active_input_mode"] = input_mode_key
                    st.session_state["active_description"] = user_description
                    st.session_state.pop("last_result", None)
                    st.session_state.pop("last_analysis_id", None)
                    st.session_state.pop("feedback_submitted_for", None)
                except VisionAIError as exc:
                    render_alert_card(
                        f"AI analysis could not complete ({exc}). Switched to manual attribute entry below so you can continue smoothly.",
                        variant="warning",
                        title="Manual Fallback Activated",
                    )
                    st.session_state["detected_food_profile"] = _default_manual_profile(user_description)
                    st.session_state["profile_version"] = st.session_state.get("profile_version", 0) + 1
                    st.session_state["active_input_mode"] = "manual"
                    st.session_state["active_description"] = user_description
                    st.session_state.pop("last_result", None)
                    st.session_state.pop("last_analysis_id", None)
                except Exception as exc:
                    render_alert_card(
                        f"Unexpected error during analysis ({exc}). You can still enter attributes manually below.",
                        variant="error",
                        title="Analysis Error",
                    )
                    st.session_state["detected_food_profile"] = _default_manual_profile(user_description)
                    st.session_state["profile_version"] = st.session_state.get("profile_version", 0) + 1
                    st.session_state["active_input_mode"] = "manual"
                    st.session_state["active_description"] = user_description

    if manual_clicked:
        st.session_state["detected_food_profile"] = _default_manual_profile(user_description)
        st.session_state["profile_version"] = st.session_state.get("profile_version", 0) + 1
        st.session_state["active_input_mode"] = "manual"
        st.session_state["active_description"] = user_description
        st.session_state.pop("last_result", None)
        st.session_state.pop("last_analysis_id", None)
        st.session_state.pop("feedback_submitted_for", None)

    # Step 3: Human-in-the-loop editable attribute form
    detected_profile = st.session_state.get("detected_food_profile")
    if detected_profile:
        render_step_header(3, "Review", "Inspect AI attributes and refine anything before scoring")
        confirmed_food = render_editable_food_profile(
            detected_profile,
            form_version=st.session_state.get("profile_version", 0),
        )
        if confirmed_food is not None:
            st.session_state["detected_food_profile"] = confirmed_food
            # Filter materials so only restaurant items are scored here
            restaurant_materials = [
                m for m in materials if (m.get("sector") or "restaurant") == "restaurant"
            ]
            result = recommend_packaging(confirmed_food, context, restaurant_materials, top_n=3)

            explanation = None
            if result.recommendations:
                with st.spinner("Crafting packaging rationale..."):
                    explanation = generate_top_choice_explanation(
                        confirmed_food,
                        context,
                        result.recommendations[0].to_dict(),
                    )

            analysis_id = None
            if db_connected and result.recommendations:
                rec_payload = [rec.to_dict() for rec in result.recommendations]
                analysis_id, save_err = _persist_run_to_supabase(
                    input_mode_key=st.session_state.get("active_input_mode", input_mode_key),
                    user_description=st.session_state.get("active_description", user_description),
                    confirmed_food=confirmed_food,
                    context=context,
                    result_dicts=rec_payload,
                )
                if save_err:
                    render_alert_card(
                        f"Recommendations generated, but saving to Supabase failed: {save_err}",
                        variant="warning",
                        title="Save Notice",
                    )
                else:
                    st.toast("Analysis & recommendations saved to Supabase!", icon="✅")

            st.session_state["last_result"] = result
            st.session_state["last_explanation"] = explanation
            st.session_state["last_analysis_id"] = analysis_id
            st.session_state.pop("feedback_submitted_for", None)

    # Step 4: Recommendations + Step 5: Feedback widget
    last_result = st.session_state.get("last_result")
    if last_result is not None:
        render_step_header(4, "Recommendations", "Top 3 packaging materials ranked for your dish")
        render_recommendation_results(
            last_result,
            explanation=st.session_state.get("last_explanation"),
        )
        _render_feedback_section(db_connected)


def _render_feedback_section(db_connected: bool) -> None:
    """Render thumbs up/down feedback widget linked to the saved analysis."""
    render_step_header(5, "Feedback", "Help improve future packaging recommendations")
    analysis_id = st.session_state.get("last_analysis_id")

    if not db_connected or not analysis_id:
        render_alert_card(
            "Connect Supabase in `.env` and run `database/schema.sql` + `database/seed.sql` "
            "to persist analyses and operator feedback.",
            variant="info",
            title="Persistence Offline",
        )
        return

    if st.session_state.get("feedback_submitted_for") == analysis_id:
        render_alert_card(
            "Thank you! Your feedback has been recorded in Supabase.",
            variant="success",
            title="Feedback Saved",
        )
        return

    with st.form("feedback_form"):
        rating_choice = st.radio(
            "Was this packaging recommendation helpful?",
            options=["👍 Helpful", "👎 Needs improvement"],
            horizontal=True,
        )
        comment = st.text_input(
            "Optional comment (e.g., leakage observed, cost too high, great fit)",
            placeholder="Share real-world kitchen or delivery feedback...",
        )
        submit_fb = st.form_submit_button("Submit Feedback", type="primary")

    if submit_fb:
        rating_val = 1 if rating_choice.startswith("👍") else -1
        try:
            save_feedback(analysis_id=analysis_id, rating=rating_val, comment=comment)
            st.session_state["feedback_submitted_for"] = analysis_id
            render_alert_card("Feedback saved! Thank you.", variant="success")
        except DatabaseError as exc:
            render_alert_card(f"Could not save feedback right now: {exc}", variant="warning")


def render_history_page(db_connected: bool) -> None:
    """Render past analyses and recommendations fetched from Supabase."""
    render_hero_banner()
    render_step_header(1, "History", "Recent packaging analyses and operator feedback")
    if not db_connected:
        render_alert_card(
            "Supabase is not connected yet. Add `SUPABASE_URL` and `SUPABASE_KEY` to `.env` "
            "and execute `database/schema.sql` to view saved history.",
            variant="info",
            title="Connect Database",
        )
        return

    col1, col2 = st.columns([4, 1])
    with col2:
        if st.button("Refresh", width="stretch"):
            st.rerun()

    try:
        rows = fetch_history(limit=25)
        render_history_items(rows)
    except DatabaseError as exc:
        render_alert_card(f"Could not load history from Supabase: {exc}", variant="error")


def main() -> None:
    """Application bootstrap and sidebar navigation."""
    inject_styles()
    settings = get_settings()
    materials, db_connected, db_error = load_materials_cached()

    with st.sidebar:
        st.markdown(
            """
            <div class="sp-sidebar-brand">
                <div class="sp-sidebar-title">📦 SmartPack AI</div>
                <div class="sp-sidebar-sub">Eco-Intelligent Packaging Advisor</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        page = st.radio(
            "Navigation",
            options=["Analyze Food", "History", "About"],
            key="nav_page",
        )
        st.markdown("<div style='height:0.8rem;'></div>", unsafe_allow_html=True)

        st.markdown(
            '<div class="sp-sidebar-footer">Built by MV</div>',
            unsafe_allow_html=True,
        )

    if page == "Analyze Food":
        render_analyze_page(materials, db_connected)
    elif page == "History":
        render_history_page(db_connected)
    else:
        render_about_page()


if __name__ == "__main__":
    main()

