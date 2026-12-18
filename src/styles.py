"""Centralized custom CSS and Google Fonts styling for SmartPack AI."""

from __future__ import annotations

import streamlit as st

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Poppins:wght@500;600;700;800&display=swap');

:root {
    --sp-green: #16A34A;
    --sp-deep-green: #0F6B3A;
    --sp-mint-bg: #F6FBF8;
    --sp-mint-soft: #E6F6EC;
    --sp-orange: #F97316;
    --sp-orange-dark: #EA580C;
    --sp-text: #1B2B24;
    --sp-muted: #5B6B63;
    --sp-border: rgba(22, 163, 74, 0.16);
    --sp-shadow: 0 8px 24px rgba(15, 107, 58, 0.08);
}

/* Global typography & app background */
html, body, [class*="css"], .stApp {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    color: var(--sp-text);
}

.stApp {
    background-color: var(--sp-mint-bg);
}

h1, h2, h3, h4, .sp-heading {
    font-family: 'Poppins', 'Inter', sans-serif !important;
    color: var(--sp-text);
    letter-spacing: -0.01em;
}

.block-container {
    padding-top: 1.5rem;
    padding-bottom: 3rem;
    max-width: 1180px;
}

/* Sidebar: deep-to-fresh green gradient */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0F6B3A 0%, #15803D 55%, #16A34A 100%) !important;
    color: #FFFFFF !important;
}

section[data-testid="stSidebar"] * {
    color: #F0FDF4 !important;
}

section[data-testid="stSidebar"] .stRadio > div {
    background: rgba(255, 255, 255, 0.10);
    padding: 0.65rem 0.75rem;
    border-radius: 14px;
    border: 1px solid rgba(255, 255, 255, 0.16);
}

section[data-testid="stSidebar"] .stButton > button {
    background: rgba(255, 255, 255, 0.16) !important;
    color: #FFFFFF !important;
    border: 1px solid rgba(255, 255, 255, 0.35) !important;
    border-radius: 12px !important;
    font-weight: 600 !important;
    min-height: 44px;
}

section[data-testid="stSidebar"] .stButton > button:hover {
    background: rgba(255, 255, 255, 0.26) !important;
    border-color: #FFFFFF !important;
}

.sp-sidebar-brand {
    padding: 0.4rem 0.2rem 0.8rem 0.2rem;
    border-bottom: 1px solid rgba(255, 255, 255, 0.18);
    margin-bottom: 1rem;
}

.sp-sidebar-title {
    font-family: 'Poppins', sans-serif;
    font-size: 1.45rem;
    font-weight: 700;
    margin: 0;
    color: #FFFFFF !important;
}

.sp-sidebar-sub {
    font-size: 0.8rem;
    opacity: 0.88;
    margin-top: 0.2rem;
}

.sp-sidebar-pill {
    background: rgba(255, 255, 255, 0.14);
    border: 1px solid rgba(255, 255, 255, 0.22);
    border-radius: 12px;
    padding: 0.55rem 0.75rem;
    font-size: 0.82rem;
    margin-bottom: 0.5rem;
}

.sp-sidebar-footer {
    margin-top: 1.8rem;
    padding-top: 0.85rem;
    border-top: 1px solid rgba(255, 255, 255, 0.2);
    font-size: 0.76rem;
    opacity: 0.85;
    text-align: center;
}

/* Hero Banner */
.sp-hero {
    background: linear-gradient(125deg, #0F6B3A 0%, #16A34A 52%, #0D9488 100%);
    border-radius: 20px;
    padding: 1.85rem 2rem;
    color: #FFFFFF;
    box-shadow: 0 14px 32px rgba(15, 107, 58, 0.20);
    margin-bottom: 1.6rem;
    position: relative;
    overflow: hidden;
}

.sp-hero h1 {
    font-family: 'Poppins', sans-serif !important;
    color: #FFFFFF !important;
    font-size: 2.15rem;
    font-weight: 800;
    margin: 0 0 0.35rem 0;
}

.sp-hero p {
    color: rgba(255, 255, 255, 0.92);
    font-size: 1.02rem;
    margin: 0 0 1rem 0;
}

.sp-hero-badges {
    display: flex;
    flex-wrap: wrap;
    gap: 0.55rem;
}

.sp-hero-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    background: rgba(255, 255, 255, 0.18);
    border: 1px solid rgba(255, 255, 255, 0.30);
    color: #FFFFFF;
    padding: 0.28rem 0.75rem;
    border-radius: 999px;
    font-size: 0.8rem;
    font-weight: 600;
    backdrop-filter: blur(4px);
}

/* Pill-style step headers */
.sp-step-header {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 0.7rem;
    margin: 1.4rem 0 0.9rem 0;
}

.sp-step-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    background: var(--sp-mint-soft);
    color: var(--sp-deep-green);
    border: 1px solid rgba(22, 163, 74, 0.28);
    padding: 0.35rem 0.95rem;
    border-radius: 999px;
    font-family: 'Poppins', sans-serif;
    font-size: 0.86rem;
    font-weight: 700;
}

.sp-step-sub {
    color: var(--sp-muted);
    font-size: 0.9rem;
    font-weight: 500;
}

/* Rounded White Card Containers */
.sp-surface-card {
    background: #FFFFFF;
    border: 1px solid var(--sp-border);
    border-radius: 16px;
    padding: 1.25rem 1.35rem;
    box-shadow: var(--sp-shadow);
    margin-bottom: 1rem;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: #FFFFFF;
    border: 1px solid var(--sp-border) !important;
    border-radius: 16px !important;
    box-shadow: var(--sp-shadow);
    padding: 0.45rem 0.65rem;
}

/* Input Mode Cards */
.sp-mode-card {
    background: #FFFFFF;
    border: 1.5px solid rgba(22, 163, 74, 0.18);
    border-radius: 16px;
    padding: 1rem 1rem 0.75rem 1rem;
    text-align: center;
    box-shadow: 0 4px 14px rgba(15, 107, 58, 0.05);
    transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease;
    margin-bottom: 0.45rem;
    min-height: 118px;
}

.sp-mode-card-active {
    background: var(--sp-mint-soft);
    border: 2px solid var(--sp-green);
    box-shadow: 0 8px 22px rgba(22, 163, 74, 0.16);
}

.sp-mode-icon {
    font-size: 1.75rem;
    line-height: 1.2;
    margin-bottom: 0.35rem;
}

.sp-mode-title {
    font-family: 'Poppins', sans-serif;
    font-weight: 700;
    font-size: 0.98rem;
    color: var(--sp-text);
    margin-bottom: 0.2rem;
}

.sp-mode-desc {
    font-size: 0.8rem;
    color: var(--sp-muted);
    line-height: 1.35;
}

/* Primary Orange CTA Button + Subtle Outline Secondary Button */
div[data-testid="stButton"] button[kind="primary"],
div[data-testid="stFormSubmitButton"] button[kind="primary"] {
    background: linear-gradient(135deg, #F97316 0%, #EA580C 100%) !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 14px !important;
    padding: 0.75rem 1.4rem !important;
    font-family: 'Poppins', sans-serif !important;
    font-size: 1.02rem !important;
    font-weight: 700 !important;
    min-height: 52px !important;
    box-shadow: 0 10px 22px rgba(249, 115, 22, 0.28) !important;
    transition: transform 0.18s ease, box-shadow 0.18s ease, filter 0.18s ease !important;
}

div[data-testid="stButton"] button[kind="primary"]:hover,
div[data-testid="stFormSubmitButton"] button[kind="primary"]:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 14px 28px rgba(249, 115, 22, 0.38) !important;
    filter: brightness(1.04);
}

div[data-testid="stButton"] button[kind="secondary"] {
    background: #FFFFFF !important;
    color: var(--sp-deep-green) !important;
    border: 1.5px solid rgba(22, 163, 74, 0.35) !important;
    border-radius: 14px !important;
    min-height: 52px !important;
    font-weight: 600 !important;
    transition: background-color 0.15s ease, border-color 0.15s ease !important;
}

div[data-testid="stButton"] button[kind="secondary"]:hover {
    background: var(--sp-mint-soft) !important;
    border-color: var(--sp-green) !important;
}

/* Green accent on toggles & checkboxes */
div[data-testid="stCheckbox"] input:checked + div,
label[data-baseweb="checkbox"] input:checked ~ span {
    accent-color: var(--sp-green);
}

/* Colored Attribute Chips */
.sp-chip-row {
    display: flex;
    flex-wrap: wrap;
    gap: 0.48rem;
    margin: 0.4rem 0 1rem 0;
}

.sp-chip {
    display: inline-flex;
    align-items: center;
    gap: 0.3rem;
    padding: 0.32rem 0.72rem;
    border-radius: 999px;
    font-size: 0.8rem;
    font-weight: 600;
    border: 1px solid transparent;
}

.sp-chip-green { background: #DCFCE7; color: #166534; border-color: #86EFAC; }
.sp-chip-blue  { background: #DBEAFE; color: #1E40AF; border-color: #93C5FD; }
.sp-chip-orange{ background: #FFEDD5; color: #9A3412; border-color: #FDBA74; }
.sp-chip-red   { background: #FEE2E2; color: #991B1B; border-color: #FCA5A5; }
.sp-chip-amber { background: #FEF3C7; color: #92400E; border-color: #FCD34D; }
.sp-chip-purple{ background: #F3E8FF; color: #6B21A8; border-color: #D8B4FE; }
.sp-chip-slate { background: #F1F5F9; color: #334155; border-color: #CBD5E1; }

/* Recommendation Cards */
.sp-rec-card {
    background: #FFFFFF;
    border: 1px solid rgba(22, 163, 74, 0.18);
    border-radius: 16px;
    padding: 1.25rem 1.2rem;
    box-shadow: var(--sp-shadow);
    position: relative;
    height: 100%;
}

.sp-rec-card-top {
    border: 2px solid var(--sp-green);
    background: linear-gradient(180deg, #FFFFFF 0%, #F4FBF6 100%);
    box-shadow: 0 14px 30px rgba(22, 163, 74, 0.16);
}

.sp-best-ribbon {
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    background: linear-gradient(135deg, #F59E0B 0%, #D97706 100%);
    color: #FFFFFF;
    padding: 0.24rem 0.78rem;
    border-radius: 999px;
    font-size: 0.75rem;
    font-weight: 700;
    letter-spacing: 0.02em;
    box-shadow: 0 4px 12px rgba(217, 119, 6, 0.30);
    margin-bottom: 0.5rem;
}

.sp-rank-pill {
    display: inline-block;
    background: var(--sp-mint-soft);
    color: var(--sp-deep-green);
    padding: 0.22rem 0.68rem;
    border-radius: 999px;
    font-size: 0.75rem;
    font-weight: 700;
    margin-bottom: 0.5rem;
}

.sp-rec-title {
    font-family: 'Poppins', sans-serif;
    font-size: 1.12rem;
    font-weight: 700;
    color: var(--sp-text);
    margin: 0.15rem 0 0.55rem 0;
    line-height: 1.3;
}

.sp-gauge-wrap {
    display: flex;
    align-items: center;
    gap: 0.9rem;
    background: var(--sp-mint-bg);
    border: 1px solid rgba(22, 163, 74, 0.14);
    border-radius: 14px;
    padding: 0.65rem 0.85rem;
    margin-bottom: 0.8rem;
}

.sp-meta-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 0.4rem;
    margin: 0.65rem 0 0.85rem 0;
}

.sp-meta-box {
    background: var(--sp-mint-bg);
    border-radius: 10px;
    padding: 0.45rem 0.5rem;
    text-align: center;
    font-size: 0.76rem;
    color: var(--sp-muted);
}

.sp-meta-box strong {
    display: block;
    color: var(--sp-text);
    font-size: 0.84rem;
    margin-top: 0.1rem;
}

.sp-reason-item {
    display: flex;
    align-items: flex-start;
    gap: 0.42rem;
    font-size: 0.86rem;
    color: var(--sp-text);
    margin-bottom: 0.35rem;
    line-height: 1.4;
}

.sp-check-icon {
    color: var(--sp-green);
    font-weight: 800;
    flex-shrink: 0;
}

.sp-warning-chip {
    display: inline-flex;
    align-items: flex-start;
    gap: 0.35rem;
    background: #FEF3C7;
    color: #92400E;
    border: 1px solid #FCD34D;
    border-radius: 10px;
    padding: 0.32rem 0.6rem;
    font-size: 0.79rem;
    font-weight: 500;
    margin: 0.22rem 0;
    width: 100%;
}

.sp-reg-note {
    margin-top: 0.75rem;
    padding-top: 0.6rem;
    border-top: 1px dashed rgba(91, 107, 99, 0.25);
    font-size: 0.77rem;
    color: var(--sp-muted);
    line-height: 1.4;
}

/* Friendly Alert Cards */
.sp-alert {
    border-radius: 14px;
    padding: 0.85rem 1.05rem;
    margin: 0.75rem 0;
    font-size: 0.9rem;
    line-height: 1.45;
    display: flex;
    align-items: flex-start;
    gap: 0.65rem;
    box-shadow: 0 4px 12px rgba(15, 107, 58, 0.06);
}

.sp-alert-info    { background: #ECFDF5; border: 1px solid #A7F3D0; color: #065F46; }
.sp-alert-warning { background: #FFF7ED; border: 1px solid #FDBA74; color: #9A3412; }
.sp-alert-error   { background: #FEF2F2; border: 1px solid #FECACA; color: #991B1B; }
.sp-alert-success { background: #E6F6EC; border: 1px solid #86EFAC; color: #0F6B3A; }

/* Mobile Responsiveness */
@media (max-width: 768px) {
    .block-container {
        padding-left: 0.85rem;
        padding-right: 0.85rem;
        padding-top: 1rem;
    }
    .sp-hero {
        padding: 1.35rem 1.2rem;
        border-radius: 16px;
    }
    .sp-hero h1 {
        font-size: 1.6rem;
    }
    div[data-testid="stHorizontalBlock"] {
        flex-direction: column !important;
        gap: 0.75rem !important;
    }
    div[data-testid="stHorizontalBlock"] > div[data-testid="column"],
    div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] {
        width: 100% !important;
        flex: 1 1 100% !important;
    }
    div[data-testid="stButton"] button {
        min-height: 48px !important;
    }
}
</style>
"""


def inject_styles() -> None:
    """Inject global Google Fonts and SmartPack AI CSS once per page render."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
