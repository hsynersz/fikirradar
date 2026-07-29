"""FikirRadar için yerel, responsive Streamlit tasarım sistemi."""

from html import escape

import streamlit as st


THEME_CSS = """
<style>
:root {
    --fr-ink: #101828;
    --fr-muted: #667085;
    --fr-line: #e4e7ec;
    --fr-canvas: #f4f7fb;
    --fr-surface: rgba(255, 255, 255, 0.92);
    --fr-navy: #101b38;
    --fr-navy-soft: #172554;
    --fr-teal: #16b8a6;
    --fr-teal-dark: #0b8f82;
    --fr-lime: #c9f25d;
    --fr-amber: #f5b942;
    --fr-shadow: 0 18px 48px rgba(16, 24, 40, 0.09);
}

html {
    scroll-behavior: smooth;
}

.stApp {
    color: var(--fr-ink);
    background:
        radial-gradient(circle at 84% 2%, rgba(22, 184, 166, 0.12), transparent 27rem),
        radial-gradient(circle at 18% 18%, rgba(99, 102, 241, 0.08), transparent 22rem),
        var(--fr-canvas);
}

[data-testid="stHeader"] {
    background: transparent;
}

[data-testid="stAppViewContainer"] > .main .block-container {
    max-width: 1240px;
    padding-top: 2.25rem;
    padding-bottom: 5rem;
}

#MainMenu,
footer {
    visibility: hidden;
}

[data-testid="stAppDeployButton"] {
    display: none;
}

h1, h2, h3, h4, p, label, button, input, textarea {
    font-family: Inter, ui-sans-serif, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}

h1, h2, h3, h4 {
    letter-spacing: -0.025em;
}

p {
    line-height: 1.7;
}

.fr-kicker {
    display: inline-flex;
    align-items: center;
    gap: 0.5rem;
    margin: 0 0 0.7rem;
    color: var(--fr-teal-dark);
    font-size: 0.73rem;
    font-weight: 800;
    letter-spacing: 0.14em;
    line-height: 1;
    text-transform: uppercase;
}

.fr-kicker::before {
    width: 1.8rem;
    height: 2px;
    border-radius: 999px;
    background: currentColor;
    content: "";
}

.fr-hero-panel {
    display: grid;
    gap: 0.8rem;
}

.fr-hero-badge {
    display: flex;
    align-items: center;
    gap: 0.8rem;
    padding: 0.85rem 1rem;
    border: 1px solid rgba(255, 255, 255, 0.13);
    border-radius: 15px;
    color: rgba(255, 255, 255, 0.9);
    background: rgba(255, 255, 255, 0.07);
    backdrop-filter: blur(8px);
}

.fr-hero-badge strong {
    display: block;
    color: #ffffff;
    font-size: 0.9rem;
}

.fr-hero-badge span {
    color: rgba(255, 255, 255, 0.62);
    font-size: 0.76rem;
}

.fr-hero-badge-mark {
    display: grid;
    flex: 0 0 2rem;
    width: 2rem;
    height: 2rem;
    place-items: center;
    border-radius: 10px;
    color: var(--fr-navy);
    background: var(--fr-lime);
    font-size: 0.85rem;
    font-weight: 900;
}

.fr-steps {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 0.8rem;
    margin: 1.1rem 0 2.2rem;
}

.fr-step {
    display: flex;
    align-items: center;
    gap: 0.8rem;
    min-width: 0;
    padding: 0.9rem 1rem;
    border: 1px solid rgba(16, 24, 40, 0.08);
    border-radius: 16px;
    background: rgba(255, 255, 255, 0.62);
}

.fr-step-number {
    display: grid;
    flex: 0 0 2rem;
    width: 2rem;
    height: 2rem;
    place-items: center;
    border-radius: 10px;
    color: #ffffff;
    background: var(--fr-navy);
    font-size: 0.78rem;
    font-weight: 800;
}

.fr-step strong {
    display: block;
    color: var(--fr-ink);
    font-size: 0.84rem;
}

.fr-step span {
    display: block;
    overflow: hidden;
    color: var(--fr-muted);
    font-size: 0.72rem;
    text-overflow: ellipsis;
    white-space: nowrap;
}

.fr-trust-strip {
    display: flex;
    flex-wrap: wrap;
    gap: 0.7rem;
    margin-top: 0.95rem;
}

.fr-trust-item {
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    padding: 0.48rem 0.72rem;
    border: 1px solid rgba(22, 184, 166, 0.17);
    border-radius: 999px;
    color: #176b63;
    background: #ecfdf9;
    font-size: 0.75rem;
    font-weight: 700;
}

.fr-trust-dot {
    width: 0.42rem;
    height: 0.42rem;
    border-radius: 999px;
    background: var(--fr-teal);
    box-shadow: 0 0 0 4px rgba(22, 184, 166, 0.12);
}

.st-key-hero {
    position: relative;
    overflow: hidden;
    padding: clamp(1.6rem, 4vw, 3rem);
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 30px;
    color: #ffffff;
    background:
        radial-gradient(circle at 82% 18%, rgba(201, 242, 93, 0.16), transparent 18rem),
        linear-gradient(135deg, #0c1733 0%, #152653 58%, #123a4c 100%);
    box-shadow: 0 24px 70px rgba(16, 27, 56, 0.22);
}

.st-key-hero::after {
    position: absolute;
    right: -5rem;
    bottom: -8rem;
    width: 19rem;
    height: 19rem;
    border: 1px solid rgba(255, 255, 255, 0.09);
    border-radius: 999px;
    content: "";
}

.st-key-hero .fr-kicker {
    color: var(--fr-lime);
}

.st-key-hero h1 {
    max-width: 720px;
    margin-bottom: 0.15rem;
    color: #ffffff;
    font-size: clamp(2.35rem, 6vw, 4.8rem);
    font-weight: 780;
    line-height: 0.98;
}

.st-key-hero h3 {
    max-width: 690px;
    margin-top: 0.55rem;
    color: rgba(255, 255, 255, 0.94);
    font-size: clamp(1.2rem, 2.6vw, 1.85rem);
    font-weight: 550;
    line-height: 1.25;
}

.st-key-hero p {
    max-width: 680px;
    color: rgba(255, 255, 255, 0.68);
}

.st-key-form_shell {
    padding: clamp(1.1rem, 3vw, 2rem);
    border: 1px solid rgba(255, 255, 255, 0.86);
    border-radius: 26px;
    background: var(--fr-surface);
    box-shadow: var(--fr-shadow);
}

.st-key-form_shell h2,
.st-key-analysis_overview h2 {
    margin-top: 0;
    font-size: clamp(1.65rem, 3vw, 2.35rem);
}

div[data-testid="stForm"] {
    margin-top: 1rem;
    padding: 1.3rem;
    border: 1px solid var(--fr-line);
    border-radius: 20px;
    background: #fbfcfe;
}

[data-testid="stTextArea"] label p {
    color: #344054;
    font-size: 0.83rem;
    font-weight: 750;
}

[data-testid="stTextArea"] textarea {
    border: 1px solid #d0d5dd;
    border-radius: 14px;
    color: var(--fr-ink);
    background: #ffffff;
    box-shadow: 0 1px 2px rgba(16, 24, 40, 0.02);
    transition: border-color 160ms ease, box-shadow 160ms ease;
}

[data-testid="stTextArea"] textarea:focus {
    border-color: var(--fr-teal);
    box-shadow: 0 0 0 4px rgba(22, 184, 166, 0.12);
}

button[data-testid="stBaseButton-primary"],
button[data-testid="stBaseButton-primaryFormSubmit"] {
    min-height: 3.25rem !important;
    border: 0 !important;
    border-radius: 14px !important;
    color: #ffffff !important;
    background: linear-gradient(135deg, var(--fr-navy-soft), #174a5b) !important;
    box-shadow: 0 10px 22px rgba(23, 74, 91, 0.18) !important;
    font-weight: 760;
    transition: transform 150ms ease, box-shadow 150ms ease;
}

button[data-testid="stBaseButton-primary"]:hover,
button[data-testid="stBaseButton-primaryFormSubmit"]:hover {
    border: 0 !important;
    color: #ffffff !important;
    transform: translateY(-1px);
    box-shadow: 0 14px 30px rgba(23, 74, 91, 0.24);
}

[data-testid="stBaseButton-secondary"] {
    min-height: 2.75rem;
    border: 1px solid #d0d5dd;
    border-radius: 13px;
    color: #344054;
    background: #ffffff;
    font-weight: 680;
}

[data-testid="stBaseButton-secondary"]:hover {
    border-color: var(--fr-teal);
    color: var(--fr-teal-dark);
}

[data-testid="stAlert"] {
    border-radius: 16px;
}

.st-key-analysis_overview {
    margin-top: 2.2rem;
    padding: clamp(1.3rem, 3vw, 2.2rem);
    border: 1px solid rgba(22, 184, 166, 0.18);
    border-radius: 26px;
    background:
        linear-gradient(135deg, rgba(236, 253, 249, 0.88), rgba(255, 255, 255, 0.96));
    box-shadow: var(--fr-shadow);
}

.st-key-result_metrics [data-testid="stMetric"] {
    min-height: 7.4rem;
    padding: 1.05rem;
    border: 1px solid rgba(16, 24, 40, 0.07);
    border-radius: 17px;
    background: #ffffff;
}

.st-key-result_metrics [data-testid="stMetricLabel"] {
    color: var(--fr-muted);
}

.st-key-result_metrics [data-testid="stMetricValue"] {
    color: var(--fr-navy);
    font-size: 1.75rem;
    font-weight: 780;
}

.st-key-decision_card {
    margin: 0.85rem 0;
    padding: 1rem 1.15rem;
    border: 1px solid rgba(22, 184, 166, 0.2);
    border-left: 5px solid var(--fr-teal);
    border-radius: 16px;
    background: linear-gradient(135deg, #f0fdf9, #ffffff);
}

.st-key-decision_card h3,
.st-key-decision_card p {
    margin-top: 0;
}

.st-key-report_actions {
    margin-top: 0.9rem;
}

.st-key-workspace_header {
    margin-bottom: 1rem;
    padding: 1.15rem 1.35rem;
    border: 1px solid rgba(22, 184, 166, 0.18);
    border-radius: 20px;
    background:
        radial-gradient(circle at 100% 0%, rgba(201, 242, 93, 0.12), transparent 18rem),
        linear-gradient(135deg, #101b38, #113b48);
    box-shadow: 0 18px 44px rgba(16, 27, 56, 0.16);
}

.st-key-workspace_header h2,
.st-key-workspace_header h3,
.st-key-workspace_header p {
    margin-top: 0;
    color: #ffffff;
}

.st-key-workspace_header .fr-kicker {
    color: var(--fr-lime);
}

.st-key-workspace_navigation {
    margin-top: 1.1rem;
    padding: 0.7rem;
    border: 1px solid rgba(16, 24, 40, 0.07);
    border-radius: 24px;
    background: rgba(255, 255, 255, 0.78);
    box-shadow: var(--fr-shadow);
}

.st-key-workspace_navigation > div > div > .stTabs > div > [data-baseweb="tab-list"] {
    position: sticky;
    z-index: 5;
    top: 0.5rem;
    padding: 0.45rem;
    border: 1px solid rgba(16, 24, 40, 0.06);
    background: rgba(233, 238, 245, 0.95);
    backdrop-filter: blur(12px);
}

.st-key-copilot_center {
    margin: 1.1rem 0 0.25rem;
    padding: clamp(1.1rem, 3vw, 1.7rem);
    border: 1px solid rgba(16, 24, 40, 0.08);
    border-radius: 22px;
    background:
        radial-gradient(circle at 100% 0%, rgba(22, 184, 166, 0.09), transparent 20rem),
        #f8fafc;
}

[class*="st-key-copilot_action_card_"] {
    height: 100%;
    min-height: 8.2rem;
    padding: 0.9rem;
    border: 1px solid rgba(16, 24, 40, 0.08);
    border-top: 3px solid var(--fr-teal);
    border-radius: 16px;
    background: #ffffff;
    box-shadow: 0 8px 22px rgba(16, 24, 40, 0.045);
}

[class*="st-key-copilot_action_card_"] [data-testid="stBaseButton-secondary"] {
    min-height: 2.65rem;
    border-color: rgba(22, 184, 166, 0.25);
    color: var(--fr-navy);
    background: linear-gradient(135deg, #ecfdf9, #ffffff);
}

.st-key-copilot_response {
    margin-top: 1rem;
    padding: 1.2rem 1.3rem;
    border: 1px solid rgba(201, 242, 93, 0.26);
    border-left: 5px solid var(--fr-lime);
    border-radius: 18px;
    color: #ffffff;
    background: linear-gradient(135deg, var(--fr-navy), #154e5c);
}

.st-key-copilot_response h3,
.st-key-copilot_response p {
    color: #ffffff;
}

.st-key-copilot_response .fr-kicker {
    color: var(--fr-lime);
}

[class*="st-key-copilot_output_"] {
    margin-bottom: 0.55rem;
    padding: 0.7rem 0.85rem;
    border-color: rgba(255, 255, 255, 0.12);
    background: rgba(255, 255, 255, 0.07);
}

[class*="st-key-blueprint_summary_"] {
    height: 100%;
    min-height: 8.7rem;
    padding: 1rem;
    border: 1px solid rgba(16, 24, 40, 0.07);
    border-radius: 17px;
    background: #ffffff;
    box-shadow: 0 8px 22px rgba(16, 24, 40, 0.04);
}

[class*="st-key-blueprint_summary_"] h3 {
    margin-top: 0.3rem;
    color: var(--fr-navy);
    font-size: clamp(1.05rem, 2vw, 1.35rem);
    line-height: 1.2;
}

.st-key-core_promise {
    margin: 0.9rem 0 1rem;
    padding: 1.15rem 1.25rem;
    border: 1px solid rgba(22, 184, 166, 0.22);
    border-left: 5px solid var(--fr-teal);
    border-radius: 17px;
    background: linear-gradient(135deg, #ecfdf9, #ffffff);
}

.st-key-core_promise h3 {
    color: var(--fr-navy);
    font-size: clamp(1.05rem, 2vw, 1.35rem);
}

.st-key-must_have_scope,
.st-key-out_of_scope {
    height: 100%;
    padding: 1rem;
    border-radius: 18px;
    background: #ffffff;
}

.st-key-must_have_scope {
    border-top: 4px solid var(--fr-teal);
}

.st-key-out_of_scope {
    border-top: 4px solid var(--fr-amber);
}

[class*="st-key-roadmap_stage_"] {
    height: 100%;
    min-height: 24rem;
    padding: 1rem;
    border: 1px solid rgba(16, 24, 40, 0.08);
    border-top: 4px solid var(--fr-teal);
    border-radius: 17px;
    background: #ffffff;
    box-shadow: 0 8px 24px rgba(16, 24, 40, 0.045);
}

[class*="st-key-roadmap_stage_"] h3 {
    color: var(--fr-navy);
    font-size: 1.05rem;
}

.st-key-launch_readiness {
    margin-top: 1.1rem;
    padding: 1.15rem 1.3rem;
    border: 1px solid rgba(22, 184, 166, 0.16);
    border-radius: 19px;
    background: #f8fafc;
}

.st-key-report_actions [data-testid="stDownloadButton"] button {
    min-height: 2.75rem !important;
    border: 0 !important;
    border-radius: 13px !important;
    color: #ffffff !important;
    background: linear-gradient(135deg, var(--fr-navy-soft), #174a5b) !important;
    box-shadow: 0 8px 20px rgba(23, 74, 91, 0.16) !important;
    font-weight: 720 !important;
}

.st-key-ai_overview {
    margin: 1.2rem 0 2rem;
    padding: clamp(1.2rem, 3vw, 2rem);
    overflow: hidden;
    border: 1px solid rgba(201, 242, 93, 0.22);
    border-radius: 26px;
    background:
        radial-gradient(circle at 100% 0%, rgba(201, 242, 93, 0.14), transparent 22rem),
        linear-gradient(145deg, #101b38, #123f4a);
    box-shadow: 0 22px 52px rgba(16, 27, 56, 0.2);
}

.st-key-ai_overview h3,
.st-key-ai_overview p,
.st-key-ai_overview [data-testid="stCaptionContainer"] p,
.st-key-ai_overview [data-testid="stMetricLabel"],
.st-key-ai_overview [data-testid="stMetricValue"] {
    color: #ffffff;
}

.st-key-ai_overview > div > .fr-kicker,
.st-key-ai_overview .fr-kicker {
    color: var(--fr-lime);
}

.st-key-ai_metrics [data-testid="stMetric"] {
    min-height: 7.2rem;
    padding: 1rem;
    border: 1px solid rgba(255, 255, 255, 0.11);
    border-radius: 17px;
    background: rgba(255, 255, 255, 0.07);
    backdrop-filter: blur(10px);
}

.st-key-ai_metrics [data-testid="stMetricValue"] {
    color: var(--fr-lime);
    font-size: 1.7rem;
    font-weight: 800;
}

.st-key-ai_decision_gate {
    margin: 0.9rem 0 1.1rem;
    padding: 1rem 1.15rem;
    border: 1px solid rgba(201, 242, 93, 0.26);
    border-left: 5px solid var(--fr-lime);
    border-radius: 16px;
    background: rgba(6, 18, 35, 0.38);
}

.st-key-ai_decision_gate h3,
.st-key-ai_decision_gate p {
    margin-top: 0;
    color: #ffffff;
}

.st-key-ai_overview .stTabs [data-baseweb="tab-list"] {
    background: rgba(255, 255, 255, 0.09);
}

.st-key-ai_overview .stTabs [data-baseweb="tab"] {
    color: rgba(255, 255, 255, 0.7);
}

.st-key-ai_overview .stTabs [aria-selected="true"] {
    color: var(--fr-navy);
    background: var(--fr-lime);
}

[class*="st-key-ai_coach_"],
[class*="st-key-ai_coverage_"],
[class*="st-key-ai_plan_"] {
    margin-bottom: 0.65rem;
    padding: 0.9rem 1rem;
    border: 1px solid rgba(255, 255, 255, 0.11);
    border-radius: 15px;
    background: rgba(255, 255, 255, 0.07);
}

[class*="st-key-ai_coach_"] p,
[class*="st-key-ai_coverage_"] p,
[class*="st-key-ai_plan_"] p {
    color: rgba(255, 255, 255, 0.9);
}

.st-key-ai_overview [data-testid="stProgress"] > div {
    background: rgba(255, 255, 255, 0.12);
}

.st-key-ai_overview [data-testid="stProgress"] > div > div {
    background: linear-gradient(90deg, var(--fr-lime), #8ee8dc);
}

[class*="st-key-frame_card_"],
[class*="st-key-risk_card_"],
[class*="st-key-score_card_"],
[class*="st-key-list_card_"] {
    height: 100%;
    padding: 1rem;
    border: 1px solid rgba(16, 24, 40, 0.07);
    border-radius: 18px;
    background: rgba(255, 255, 255, 0.88);
    box-shadow: 0 8px 24px rgba(16, 24, 40, 0.045);
}

[class*="st-key-frame_card_"] h3,
[class*="st-key-risk_card_"] h3,
[class*="st-key-score_card_"] h3 {
    color: var(--fr-navy);
    font-size: 1.02rem;
}

[class*="st-key-risk_card_"] {
    border-top: 3px solid var(--fr-amber);
}

.st-key-assumption_card {
    padding: 1.15rem 1.25rem;
    border: 1px solid #fedf89;
    border-left: 5px solid var(--fr-amber);
    border-radius: 16px;
    background: #fffaeb;
}

.st-key-next_action {
    padding: 1.35rem 1.5rem;
    border: 1px solid rgba(201, 242, 93, 0.34);
    border-radius: 20px;
    color: #ffffff;
    background: linear-gradient(135deg, var(--fr-navy), #154e5c);
    box-shadow: 0 18px 40px rgba(16, 27, 56, 0.16);
}

.st-key-next_action h3,
.st-key-next_action p {
    color: #ffffff;
}

.st-key-next_action .fr-kicker {
    color: var(--fr-lime);
}

[data-testid="stProgress"] > div > div {
    background: linear-gradient(90deg, var(--fr-teal), #74d6ca);
}

.stTabs [data-baseweb="tab-list"] {
    gap: 0.45rem;
    padding: 0.35rem;
    border-radius: 14px;
    background: #e9eef5;
}

.stTabs [data-baseweb="tab"] {
    min-height: 2.8rem;
    padding: 0.4rem 1rem;
    border-radius: 11px;
    color: var(--fr-muted);
    font-weight: 700;
}

.stTabs [aria-selected="true"] {
    color: var(--fr-navy);
    background: #ffffff;
    box-shadow: 0 3px 10px rgba(16, 24, 40, 0.08);
}

[data-testid="stExpander"] {
    overflow: hidden;
    border: 1px solid var(--fr-line);
    border-radius: 15px;
    background: #ffffff;
}

[data-testid="stDataFrame"] {
    overflow: hidden;
    border: 1px solid var(--fr-line);
    border-radius: 15px;
}

[data-testid="stSidebar"] {
    border-right: 1px solid rgba(255, 255, 255, 0.06);
    background:
        radial-gradient(circle at 20% 0%, rgba(22, 184, 166, 0.16), transparent 18rem),
        #0b1326;
}

[data-testid="stSidebar"] [data-testid="stSidebarContent"] {
    padding-top: 1.25rem;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] [data-testid="stMetricValue"],
[data-testid="stSidebar"] [data-testid="stMetricLabel"] {
    color: #ffffff;
}

[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
    color: rgba(255, 255, 255, 0.58);
}

[data-testid="stSidebar"] [data-testid="stMetric"] {
    padding: 0.9rem;
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 15px;
    background: rgba(255, 255, 255, 0.06);
}

[data-testid="stSidebar"] [data-testid="stBaseButton-secondary"] {
    border-color: rgba(255, 255, 255, 0.14);
    color: #ffffff;
    background: rgba(255, 255, 255, 0.08);
}

.st-key-sidebar_status {
    margin: 0.65rem 0 0.85rem;
    padding: 0.75rem 0.85rem;
    border: 1px solid rgba(201, 242, 93, 0.18);
    border-radius: 13px;
    background: rgba(201, 242, 93, 0.08);
}

.st-key-sidebar_status p {
    margin: 0;
    color: #e9ffc2;
    font-size: 0.8rem;
    font-weight: 700;
}

.st-key-footer_note {
    margin-top: 2.4rem;
    padding: 1rem 1.2rem;
    border: 1px solid var(--fr-line);
    border-radius: 17px;
    background: rgba(255, 255, 255, 0.62);
}

@media (max-width: 768px) {
    [data-testid="stAppViewContainer"] > .main .block-container {
        padding: 1rem 0.9rem 3rem;
    }

    .st-key-hero {
        padding: 1.4rem;
        border-radius: 22px;
    }

    .st-key-hero h1 {
        font-size: 2.5rem;
    }

    .fr-steps {
        grid-template-columns: 1fr;
        gap: 0.55rem;
        margin-bottom: 1.4rem;
    }

    .fr-step {
        padding: 0.75rem 0.85rem;
    }

    .st-key-form_shell,
    .st-key-analysis_overview,
    .st-key-ai_overview,
    .st-key-workspace_header,
    .st-key-workspace_navigation,
    .st-key-copilot_center {
        padding: 1rem;
        border-radius: 20px;
    }

    .st-key-workspace_navigation {
        padding: 0.45rem;
    }

    [class*="st-key-roadmap_stage_"] {
        min-height: auto;
    }

    div[data-testid="stForm"] {
        padding: 0.9rem;
    }

    .fr-trust-strip {
        gap: 0.45rem;
    }

    .fr-trust-item {
        font-size: 0.69rem;
    }
}

/* FikirRadar 2.0 · ultra-modern AI product cockpit */
:root {
    --fr-ink: #f8fafc;
    --fr-muted: #94a3b8;
    --fr-line: rgba(148, 163, 184, 0.16);
    --fr-canvas: #070a12;
    --fr-surface: rgba(13, 19, 33, 0.82);
    --fr-navy: #080d1a;
    --fr-navy-soft: #111b35;
    --fr-teal: #36e4c5;
    --fr-teal-dark: #5eead4;
    --fr-lime: #c7ff5e;
    --fr-amber: #ffbd66;
    --fr-violet: #8b7cff;
    --fr-shadow: 0 24px 80px rgba(0, 0, 0, 0.28);
}

.stApp {
    color: var(--fr-ink);
    background:
        radial-gradient(circle at 78% -8%, rgba(54, 228, 197, 0.16), transparent 29rem),
        radial-gradient(circle at 12% 26%, rgba(139, 124, 255, 0.13), transparent 32rem),
        linear-gradient(180deg, #070a12 0%, #090e19 48%, #070a12 100%);
}

[data-testid="stAppViewContainer"] > .main .block-container {
    max-width: 1320px;
    padding-top: 1.2rem;
}

[data-testid="stMainBlockContainer"] h1,
[data-testid="stMainBlockContainer"] h2,
[data-testid="stMainBlockContainer"] h3,
[data-testid="stMainBlockContainer"] h4 {
    color: #f8fafc;
}

[data-testid="stMainBlockContainer"] p,
[data-testid="stMainBlockContainer"] li,
[data-testid="stMainBlockContainer"] label {
    color: #cbd5e1;
}

[data-testid="stCaptionContainer"] p {
    color: #8b9ab2 !important;
}

.fr-product-bar {
    display: flex;
    position: sticky;
    z-index: 20;
    top: 0.55rem;
    align-items: center;
    justify-content: space-between;
    gap: 1rem;
    margin-bottom: 1rem;
    padding: 0.72rem 0.9rem;
    border: 1px solid rgba(148, 163, 184, 0.16);
    border-radius: 18px;
    background: rgba(7, 10, 18, 0.82);
    box-shadow: 0 14px 40px rgba(0, 0, 0, 0.24);
    backdrop-filter: blur(22px) saturate(150%);
}

.fr-product-brand,
.fr-product-nav,
.fr-live-status {
    display: flex;
    align-items: center;
}

.fr-product-brand {
    gap: 0.65rem;
    min-width: max-content;
}

.fr-product-orb {
    display: grid;
    width: 2.05rem;
    height: 2.05rem;
    place-items: center;
    border: 1px solid rgba(199, 255, 94, 0.38);
    border-radius: 11px;
    color: #08100c;
    background: linear-gradient(135deg, var(--fr-lime), var(--fr-teal));
    box-shadow: 0 0 26px rgba(54, 228, 197, 0.28);
    font-size: 0.85rem;
    font-weight: 900;
}

.fr-product-brand strong {
    display: block;
    color: #ffffff;
    font-size: 0.9rem;
    letter-spacing: -0.02em;
}

.fr-product-brand span {
    display: block;
    color: #708198;
    font-size: 0.62rem;
    font-weight: 700;
    letter-spacing: 0.1em;
}

.fr-product-nav {
    gap: 0.25rem;
    padding: 0.25rem;
    border: 1px solid rgba(148, 163, 184, 0.1);
    border-radius: 12px;
    background: rgba(255, 255, 255, 0.025);
}

.fr-product-nav span {
    padding: 0.4rem 0.65rem;
    border-radius: 9px;
    color: #7f8da3;
    font-size: 0.68rem;
    font-weight: 760;
    letter-spacing: 0.04em;
}

.fr-product-nav .is-active {
    color: #edfff9;
    background: rgba(54, 228, 197, 0.1);
}

.fr-live-status {
    gap: 0.48rem;
    min-width: max-content;
    color: #a8b5c8;
    font-size: 0.68rem;
    font-weight: 780;
}

.fr-live-status i {
    width: 0.48rem;
    height: 0.48rem;
    border-radius: 999px;
    background: var(--fr-teal);
    box-shadow: 0 0 0 5px rgba(54, 228, 197, 0.1), 0 0 18px rgba(54, 228, 197, 0.6);
}

.fr-live-status.is-waiting i {
    background: #fbbf24;
    box-shadow: 0 0 0 5px rgba(251, 191, 36, 0.1), 0 0 18px rgba(251, 191, 36, 0.45);
}

.st-key-hero {
    min-height: 24rem;
    border: 1px solid rgba(148, 163, 184, 0.14);
    border-radius: 30px;
    background:
        linear-gradient(rgba(255, 255, 255, 0.025) 1px, transparent 1px),
        linear-gradient(90deg, rgba(255, 255, 255, 0.025) 1px, transparent 1px),
        radial-gradient(circle at 78% 24%, rgba(54, 228, 197, 0.17), transparent 18rem),
        radial-gradient(circle at 18% 88%, rgba(139, 124, 255, 0.16), transparent 24rem),
        linear-gradient(145deg, #0a1020 0%, #0c1425 58%, #08161a 100%);
    background-size: 38px 38px, 38px 38px, auto, auto, auto;
    box-shadow: 0 34px 100px rgba(0, 0, 0, 0.38);
}

.st-key-hero h1 {
    max-width: 760px;
    font-size: clamp(3.2rem, 7vw, 6.5rem);
    letter-spacing: -0.065em;
}

.st-key-hero h3 {
    font-weight: 520;
}

.fr-ai-console {
    position: relative;
    padding: 1rem;
    overflow: hidden;
    border: 1px solid rgba(148, 163, 184, 0.15);
    border-radius: 22px;
    background: rgba(4, 10, 18, 0.68);
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.04), 0 24px 50px rgba(0, 0, 0, 0.24);
    backdrop-filter: blur(18px);
}

.fr-console-head,
.fr-console-stat,
.fr-pipeline-row,
.fr-capability-top,
.fr-rag-stage-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
}

.fr-console-head {
    margin-bottom: 0.9rem;
}

.fr-console-head strong {
    color: #f8fafc;
    font-size: 0.78rem;
}

.fr-console-head span {
    padding: 0.32rem 0.5rem;
    border: 1px solid rgba(54, 228, 197, 0.2);
    border-radius: 999px;
    color: #8af5df;
    background: rgba(54, 228, 197, 0.08);
    font-size: 0.58rem;
    font-weight: 850;
    letter-spacing: 0.08em;
}

.fr-console-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 0.55rem;
}

.fr-console-stat {
    align-items: flex-start;
    flex-direction: column;
    min-height: 5.8rem;
    padding: 0.75rem;
    border: 1px solid rgba(148, 163, 184, 0.11);
    border-radius: 14px;
    background: rgba(255, 255, 255, 0.035);
}

.fr-console-stat b {
    color: var(--fr-lime);
    font-size: 1.35rem;
    letter-spacing: -0.04em;
}

.fr-console-stat small {
    color: #718096;
    font-size: 0.62rem;
    font-weight: 700;
}

.fr-pipeline {
    display: grid;
    gap: 0.38rem;
    margin-top: 0.7rem;
}

.fr-pipeline-row {
    padding: 0.5rem 0.62rem;
    border-radius: 10px;
    background: rgba(255, 255, 255, 0.025);
    color: #9dadc1;
    font-size: 0.64rem;
    font-weight: 720;
}

.fr-pipeline-row span:last-child {
    color: #65e9d0;
}

.fr-capability-section {
    margin: 1rem 0 1.2rem;
    padding: 1rem;
    border: 1px solid rgba(148, 163, 184, 0.13);
    border-radius: 24px;
    background: rgba(12, 18, 31, 0.7);
    box-shadow: var(--fr-shadow);
}

.fr-capability-head {
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
    gap: 1rem;
    margin-bottom: 0.8rem;
}

.fr-capability-head strong {
    display: block;
    color: #f8fafc;
    font-size: 1.02rem;
}

.fr-capability-head span {
    color: #77869c;
    font-size: 0.7rem;
}

.fr-capability-head em {
    color: #c8ff68;
    font-size: 0.62rem;
    font-style: normal;
    font-weight: 820;
    letter-spacing: 0.09em;
}

.fr-capability-grid {
    display: grid;
    grid-template-columns: repeat(7, minmax(0, 1fr));
    gap: 0.55rem;
}

.fr-capability-card {
    min-height: 8.3rem;
    padding: 0.75rem;
    border: 1px solid rgba(148, 163, 184, 0.12);
    border-radius: 15px;
    background:
        radial-gradient(circle at 100% 0%, rgba(139, 124, 255, 0.11), transparent 6rem),
        rgba(255, 255, 255, 0.025);
    transition: border-color 160ms ease, transform 160ms ease, background 160ms ease;
}

.fr-capability-card:hover {
    border-color: rgba(148, 163, 184, 0.12);
    background-color: rgba(255, 255, 255, 0.025);
    transform: none;
}

.fr-capability-top {
    margin-bottom: 0.65rem;
}

.fr-capability-index {
    color: #8ea0b8;
    font-size: 0.68rem;
    font-weight: 850;
    letter-spacing: 0.08em;
}

.fr-capability-ready {
    width: 0.42rem;
    height: 0.42rem;
    border-radius: 999px;
    background: var(--fr-teal);
    box-shadow: 0 0 14px rgba(54, 228, 197, 0.7);
}

.fr-capability-ready.is-locked {
    background: #77869a;
    box-shadow: none;
}

.fr-capability-card strong {
    display: block;
    min-height: 2.4rem;
    color: #eef2ff;
    font-size: 0.73rem;
    line-height: 1.25;
}

.fr-capability-card p {
    margin: 0.45rem 0 0;
    color: #718198 !important;
    font-size: 0.62rem;
    line-height: 1.4;
}

.fr-steps {
    margin: 0 0 1.2rem;
}

.fr-step,
.st-key-form_shell,
div[data-testid="stForm"],
.st-key-analysis_overview,
.st-key-workspace_navigation,
.st-key-copilot_center,
.st-key-launch_readiness,
.st-key-footer_note {
    border-color: rgba(148, 163, 184, 0.14);
    background: rgba(13, 19, 33, 0.78);
    box-shadow: var(--fr-shadow);
    backdrop-filter: blur(18px);
}

.fr-step {
    background: rgba(255, 255, 255, 0.028);
}

.fr-step strong,
.st-key-form_shell h2,
.st-key-form_shell h3 {
    color: #f8fafc;
}

.fr-step span {
    color: #6f7f96;
}

.fr-step-number {
    color: #08100c;
    background: linear-gradient(135deg, var(--fr-lime), var(--fr-teal));
}

[data-testid="stTextArea"] label p,
[data-testid="stSelectbox"] label p {
    color: #dbe5f2 !important;
}

[data-testid="stTextArea"] textarea,
[data-baseweb="select"] > div {
    border-color: rgba(148, 163, 184, 0.17);
    color: #ecf4ff;
    background: rgba(4, 9, 17, 0.7);
}

[data-testid="stTextArea"] textarea:focus {
    border-color: rgba(54, 228, 197, 0.72);
    box-shadow: 0 0 0 4px rgba(54, 228, 197, 0.1);
}

button[data-testid="stBaseButton-primary"],
button[data-testid="stBaseButton-primaryFormSubmit"] {
    border: 1px solid rgba(199, 255, 94, 0.32) !important;
    color: #ffffff !important;
    background: linear-gradient(135deg, #765cff, #087d78) !important;
    box-shadow: 0 12px 34px rgba(95, 76, 255, 0.22) !important;
}

button[data-testid="stBaseButton-primary"] p,
button[data-testid="stBaseButton-primaryFormSubmit"] p {
    color: #ffffff !important;
    font-weight: 820 !important;
}

[data-testid="stBaseButton-secondary"] {
    border-color: rgba(148, 163, 184, 0.18);
    color: #d8e2ef;
    background: rgba(255, 255, 255, 0.04);
}

[data-testid="stBaseButton-secondary"]:hover {
    border-color: rgba(54, 228, 197, 0.5);
    color: #8ff5e2;
}

.st-key-workspace_header,
.st-key-ai_overview,
.st-key-next_action {
    border-color: rgba(54, 228, 197, 0.18);
    background:
        radial-gradient(circle at 100% 0%, rgba(199, 255, 94, 0.1), transparent 21rem),
        radial-gradient(circle at 0% 100%, rgba(139, 124, 255, 0.15), transparent 24rem),
        linear-gradient(145deg, #0a1020, #0a1a1e);
}

.st-key-result_metrics [data-testid="stMetric"],
.st-key-ai_metrics [data-testid="stMetric"],
[class*="st-key-copilot_action_card_"],
[class*="st-key-blueprint_summary_"],
.st-key-must_have_scope,
.st-key-out_of_scope,
[class*="st-key-acceptance_"],
[class*="st-key-technical_layer_"],
[class*="st-key-roadmap_stage_"],
[class*="st-key-frame_card_"],
[class*="st-key-risk_card_"],
[class*="st-key-score_card_"],
[class*="st-key-list_card_"] {
    border-color: rgba(148, 163, 184, 0.13);
    color: #dce6f2;
    background: rgba(255, 255, 255, 0.035);
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.025);
}

[class*="st-key-copilot_action_card_"] p {
    color: #aebbd0 !important;
}

[class*="st-key-copilot_action_card_"] button {
    min-height: 2.9rem;
    border: 1px solid rgba(54, 228, 197, 0.34) !important;
    color: #eafffa !important;
    background:
        radial-gradient(circle at 100% 0%, rgba(139, 124, 255, 0.14), transparent 7rem),
        rgba(54, 228, 197, 0.07) !important;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.035) !important;
}

[class*="st-key-copilot_action_card_"][class*="_active"] {
    border-color: rgba(199, 255, 94, 0.62);
    background:
        radial-gradient(circle at 100% 0%, rgba(199, 255, 94, 0.12), transparent 8rem),
        rgba(54, 228, 197, 0.065);
    box-shadow: 0 0 0 1px rgba(199, 255, 94, 0.12), 0 18px 44px rgba(0, 0, 0, 0.18);
}

button:focus-visible,
a:focus-visible,
input:focus-visible,
textarea:focus-visible,
[role="tab"]:focus-visible {
    outline: 3px solid rgba(199, 255, 94, 0.9) !important;
    outline-offset: 3px !important;
}

.st-key-workspace_navigation > div > div > .stTabs > div > [data-baseweb="tab-list"] {
    top: 5.15rem;
}

[class*="st-key-copilot_action_card_"] button:hover {
    border-color: rgba(199, 255, 94, 0.68) !important;
    color: #07110e !important;
    background: linear-gradient(135deg, var(--fr-lime), var(--fr-teal)) !important;
    box-shadow: 0 10px 28px rgba(54, 228, 197, 0.17) !important;
}

.st-key-result_metrics [data-testid="stMetricValue"],
.st-key-ai_metrics [data-testid="stMetricValue"] {
    color: var(--fr-lime);
}

.st-key-decision_card,
.st-key-core_promise,
.st-key-assumption_card,
.st-key-copilot_response {
    border-color: rgba(54, 228, 197, 0.22);
    color: #e7f0fa;
    background: rgba(54, 228, 197, 0.055);
}

.st-key-decision_card h3,
.st-key-core_promise h3,
.st-key-assumption_card h3,
.st-key-copilot_response h3,
[class*="st-key-blueprint_summary_"] h3,
[class*="st-key-roadmap_stage_"] h3,
[class*="st-key-frame_card_"] h3,
[class*="st-key-risk_card_"] h3,
[class*="st-key-score_card_"] h3 {
    color: #f8fafc;
}

.st-key-workspace_navigation .stTabs [data-baseweb="tab-list"],
.st-key-ai_overview .stTabs [data-baseweb="tab-list"] {
    border: 1px solid rgba(148, 163, 184, 0.12);
    background: rgba(3, 8, 15, 0.72);
}

.st-key-workspace_navigation .stTabs [data-baseweb="tab"],
.st-key-ai_overview .stTabs [data-baseweb="tab"] {
    color: #8493a8;
}

.st-key-workspace_navigation .stTabs [aria-selected="true"],
.st-key-ai_overview .stTabs [aria-selected="true"] {
    color: #07110e;
    background: linear-gradient(135deg, var(--fr-lime), var(--fr-teal));
}

[data-testid="stExpander"] {
    border-color: rgba(148, 163, 184, 0.15);
    background: rgba(255, 255, 255, 0.025);
}

[data-testid="stDataFrame"] {
    border: 1px solid rgba(148, 163, 184, 0.14);
    border-radius: 16px;
    overflow: hidden;
}

.fr-rag-trace {
    margin: 0.95rem 0;
    padding: 0.85rem;
    border: 1px solid rgba(148, 163, 184, 0.13);
    border-radius: 18px;
    background: rgba(3, 8, 15, 0.46);
}

.fr-decision-canvas {
    display: grid;
    grid-template-columns: 0.85fr 2fr 1.15fr;
    gap: 0.8rem;
    margin: 0.95rem 0;
    padding: 0.85rem;
    overflow: hidden;
    border: 1px solid rgba(54, 228, 197, 0.18);
    border-radius: 22px;
    background:
        radial-gradient(circle at 78% 0%, rgba(54, 228, 197, 0.1), transparent 18rem),
        radial-gradient(circle at 0% 100%, rgba(139, 124, 255, 0.12), transparent 18rem),
        rgba(3, 8, 15, 0.56);
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.035);
}

.fr-score-orbit,
.fr-decision-story,
.fr-signal-stack,
.fr-next-move {
    border: 1px solid rgba(148, 163, 184, 0.11);
    border-radius: 16px;
    background: rgba(255, 255, 255, 0.026);
}

.fr-score-orbit {
    display: grid;
    min-height: 12rem;
    place-items: center;
    padding: 0.85rem;
}

.fr-orbit-ring {
    display: grid;
    position: relative;
    width: 8.4rem;
    height: 8.4rem;
    place-items: center;
    border-radius: 999px;
    background:
        radial-gradient(circle, #09111e 58%, transparent 60%),
        conic-gradient(
            var(--fr-lime) 0 calc(var(--fr-score) * 1%),
            rgba(148, 163, 184, 0.12) calc(var(--fr-score) * 1%) 100%
        );
    box-shadow: 0 0 44px rgba(54, 228, 197, 0.11);
}

.fr-orbit-ring::after {
    position: absolute;
    width: 9.35rem;
    height: 9.35rem;
    border: 1px dashed rgba(139, 124, 255, 0.28);
    border-radius: 999px;
    content: "";
}

.fr-orbit-value {
    position: relative;
    z-index: 1;
    text-align: center;
}

.fr-orbit-value b {
    display: block;
    color: #f8fafc;
    font-size: 1.9rem;
    letter-spacing: -0.06em;
    line-height: 1;
}

.fr-orbit-value span {
    color: #75869d;
    font-size: 0.58rem;
    font-weight: 820;
    letter-spacing: 0.09em;
}

.fr-decision-story {
    display: flex;
    justify-content: center;
    flex-direction: column;
    padding: 1.1rem 1.2rem;
}

.fr-decision-story small,
.fr-signal-card small,
.fr-next-move small {
    color: #6f8199;
    font-size: 0.6rem;
    font-weight: 850;
    letter-spacing: 0.1em;
}

.fr-decision-story h2 {
    margin: 0.55rem 0 0.45rem;
    color: #f8fafc;
    font-size: clamp(1.45rem, 3vw, 2.45rem);
    line-height: 1.02;
}

.fr-decision-story p {
    margin: 0;
    color: #aebbd0 !important;
    font-size: 0.78rem;
    line-height: 1.6;
}

.fr-decision-chip {
    display: inline-flex;
    align-self: flex-start;
    margin-top: 0.8rem;
    padding: 0.38rem 0.55rem;
    border: 1px solid rgba(199, 255, 94, 0.2);
    border-radius: 999px;
    color: #dfff9e;
    background: rgba(199, 255, 94, 0.07);
    font-size: 0.6rem;
    font-weight: 800;
}

.fr-signal-stack {
    display: grid;
    grid-template-rows: auto auto 1fr;
    gap: 0.5rem;
    padding: 0.65rem;
}

.fr-signal-card,
.fr-next-move {
    padding: 0.7rem 0.75rem;
}

.fr-signal-card {
    border: 1px solid rgba(148, 163, 184, 0.1);
    border-radius: 12px;
    background: rgba(255, 255, 255, 0.025);
}

.fr-signal-card b {
    display: block;
    margin-top: 0.25rem;
    color: #eaf2fb;
    font-size: 0.82rem;
}

.fr-signal-card em {
    color: var(--fr-lime);
    font-size: 1rem;
    font-style: normal;
}

.fr-next-move {
    border-color: rgba(139, 124, 255, 0.16);
    background: rgba(139, 124, 255, 0.055);
}

.fr-next-move p {
    display: -webkit-box;
    margin: 0.35rem 0 0;
    overflow: hidden;
    color: #aebbd0 !important;
    font-size: 0.65rem;
    line-height: 1.45;
    -webkit-box-orient: vertical;
    -webkit-line-clamp: 3;
}

.fr-rag-trace-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 0.65rem;
}

.fr-rag-trace-head strong {
    color: #f1f5f9;
    font-size: 0.75rem;
}

.fr-rag-trace-head span {
    color: #75ecd6;
    font-size: 0.62rem;
    font-weight: 800;
}

.fr-rag-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 0.5rem;
}

.fr-rag-stage {
    min-height: 6.5rem;
    padding: 0.65rem;
    border: 1px solid rgba(148, 163, 184, 0.11);
    border-radius: 12px;
    background: rgba(255, 255, 255, 0.028);
}

.fr-rag-stage-head b {
    color: #c9ff67;
    font-size: 0.58rem;
    letter-spacing: 0.08em;
}

.fr-rag-stage-head i {
    width: 0.38rem;
    height: 0.38rem;
    border-radius: 999px;
    background: #45e5c8;
}

.fr-rag-stage strong {
    display: block;
    margin: 0.55rem 0 0.2rem;
    color: #eef4fb;
    font-size: 0.72rem;
}

.fr-rag-stage span {
    color: #718198;
    font-size: 0.61rem;
    line-height: 1.35;
}

.st-key-footer_note {
    background: rgba(255, 255, 255, 0.025);
}

@media (max-width: 1100px) {
    .fr-capability-grid {
        grid-template-columns: repeat(4, 1fr);
    }

    .fr-decision-canvas {
        grid-template-columns: 0.85fr 1.7fr;
    }

    .fr-signal-stack {
        grid-column: 1 / -1;
        grid-template-columns: repeat(3, 1fr);
        grid-template-rows: auto;
    }
}

@media (max-width: 768px) {
    .fr-product-bar {
        position: relative;
        top: auto;
    }

    .fr-product-nav {
        display: none;
    }

    .fr-live-status {
        min-width: 0;
        font-size: 0;
    }

    .fr-live-status::after {
        content: "AI HAZIR";
        font-size: 0.68rem;
    }

    .fr-live-status.is-waiting::after {
        content: "AI BEKLEMEDE";
    }

    .st-key-workspace_navigation > div > div > .stTabs > div > [data-baseweb="tab-list"] {
        position: relative;
        top: auto;
    }

    .st-key-hero {
        min-height: auto;
    }

    .st-key-hero h1 {
        font-size: 3rem;
    }

    .fr-capability-grid {
        grid-template-columns: repeat(2, minmax(0, 1fr));
    }

    .fr-capability-head {
        align-items: flex-start;
        flex-direction: column;
    }

    .fr-rag-grid {
        grid-template-columns: repeat(2, 1fr);
    }

    .fr-decision-canvas {
        grid-template-columns: 1fr;
    }

    .fr-score-orbit {
        min-height: 10rem;
    }

    .fr-signal-stack {
        grid-column: auto;
        grid-template-columns: 1fr;
    }
}

@media (max-width: 430px) {
    .fr-console-grid,
    .fr-rag-grid {
        grid-template-columns: 1fr;
    }

    .fr-capability-grid {
        grid-template-columns: 1fr;
    }

    .fr-capability-card {
        min-height: auto;
    }
}

@media (prefers-reduced-motion: reduce) {
    html {
        scroll-behavior: auto;
    }

    * {
        transition: none !important;
    }
}
</style>
"""


def apply_theme() -> None:
    """Statik, kullanıcı verisi içermeyen ürün temasını sayfaya uygular."""

    st.html(THEME_CSS)


def render_kicker(text: str) -> None:
    """Bölüm başlıkları için küçük ve tutarlı bir üst etiket gösterir."""

    st.html(f'<p class="fr-kicker">{escape(text)}</p>')


def render_hero_badges() -> None:
    """Hero alanında ürünün üç güven ilkesini gösterir."""

    st.html(
        """
        <div class="fr-hero-panel">
            <div class="fr-hero-badge">
                <div class="fr-hero-badge-mark">01</div>
                <div><strong>Yerel çalışır</strong><span>Veriniz cihazınızdan çıkmaz</span></div>
            </div>
            <div class="fr-hero-badge">
                <div class="fr-hero-badge-mark">02</div>
                <div><strong>Kaynak gösterir</strong><span>Her eşleşme izlenebilir</span></div>
            </div>
            <div class="fr-hero-badge">
                <div class="fr-hero-badge-mark">03</div>
                <div><strong>Ürüne dönüştürür</strong><span>AI aksiyonları ve 4 haftalık plan</span></div>
            </div>
        </div>
        """
    )


def render_steps() -> None:
    """Ana ürün akışını üç kısa adımda özetler."""

    st.html(
        """
        <div class="fr-steps" aria-label="Fikir doğrulama adımları">
            <div class="fr-step">
                <div class="fr-step-number">01</div>
                <div><strong>Bağlamı netleştir</strong><span>Fikir, müşteri, problem</span></div>
            </div>
            <div class="fr-step">
                <div class="fr-step-number">02</div>
                <div><strong>Kanıtla karşılaştır</strong><span>Yerel belge koleksiyonu</span></div>
            </div>
            <div class="fr-step">
                <div class="fr-step-number">03</div>
                <div><strong>AI ile ürüne dönüştür</strong><span>Copilot, kapsam ve teslim planı</span></div>
            </div>
        </div>
        """
    )


def render_trust_strip() -> None:
    """Form altında gizlilik ve yöntem güvencelerini gösterir."""

    st.html(
        """
        <div class="fr-trust-strip">
            <span class="fr-trust-item"><i class="fr-trust-dot"></i>API anahtarı gerekmez</span>
            <span class="fr-trust-item"><i class="fr-trust-dot"></i>Kalıcı kayıt ve cihaz dışı aktarım yok</span>
            <span class="fr-trust-item"><i class="fr-trust-dot"></i>Açıklanabilir puanlama</span>
        </div>
        """
    )


def render_product_bar(
    version: str,
    has_result: bool,
    system_ready: bool = True,
) -> None:
    """Ürünün ana bölümlerini ve yerel AI durumunu gösteren kompakt üst çubuğu çizer."""

    active_label = "AI ÇALIŞMA ALANI" if has_result else "YENİ ANALİZ"
    system_label = "LOCAL AI ONLINE" if system_ready else "LOCAL AI BEKLEMEDE"
    status_class = "" if system_ready else " is-waiting"
    st.html(
        f"""
        <header class="fr-product-bar" aria-label="FikirRadar ürün durumu">
            <div class="fr-product-brand">
                <span class="fr-product-orb">FR</span>
                <div><strong>FikirRadar</strong><span>LOCAL AI OS · V{escape(version)}</span></div>
            </div>
            <div class="fr-product-nav" aria-label="Ürün aşamaları">
                <span class="{'is-active' if not has_result else ''}">01 · ANALİZ</span>
                <span class="{'is-active' if has_result else ''}">02 · AI COPILOT</span>
                <span>03 · MVP BLUEPRINT</span>
                <span>04 · KANIT</span>
            </div>
            <div class="fr-live-status{status_class}"><i></i>{escape(active_label)} · {system_label}</div>
        </header>
        """
    )


def render_ai_system_panel(
    action_count: int,
    document_count: int,
    chunk_count: int,
    system_ready: bool = True,
) -> None:
    """Hero içinde gerçek yerel AI ve RAG kapasitesini canlı sistem paneli gibi gösterir."""

    ready = system_ready and chunk_count > 0
    state_label = "READY" if ready else "SOURCE WAIT"
    stage_label = "ONLINE" if ready else "BEKLEMEDE"
    st.html(
        f"""
        <section class="fr-ai-console" aria-label="Yerel AI sistem durumu">
            <div class="fr-console-head">
                <strong>AI SYSTEM CONSOLE</strong><span>● {state_label}</span>
            </div>
            <div class="fr-console-grid">
                <div class="fr-console-stat"><b>{action_count:02d}</b><small>AI ARAÇ</small></div>
                <div class="fr-console-stat"><b>{document_count:02d}</b><small>YEREL KAYNAK</small></div>
                <div class="fr-console-stat"><b>{chunk_count:02d}</b><small>RAG PARÇASI</small></div>
            </div>
            <div class="fr-pipeline">
                <div class="fr-pipeline-row"><span>01 · Belge alımı ve parçalama</span><span>{stage_label}</span></div>
                <div class="fr-pipeline-row"><span>02 · TF-IDF + cosine retrieval</span><span>{stage_label}</span></div>
                <div class="fr-pipeline-row"><span>03 · Kaynak ve eşik güvenlik kapısı</span><span>{stage_label}</span></div>
                <div class="fr-pipeline-row"><span>04 · Açıklanabilir ürün Copilot'u</span><span>{stage_label}</span></div>
            </div>
        </section>
        """
    )


def render_ai_capability_preview(
    actions: list[tuple[str, str]],
) -> None:
    """Analiz öncesinde tüm AI özelliklerini görünür bir yetenek matrisi olarak sunar."""

    cards = []
    for index, (label, description) in enumerate(actions, start=1):
        clean_label = label.replace("AI · ", "")
        cards.append(
            f"""
            <article class="fr-capability-card">
                <div class="fr-capability-top">
                    <span class="fr-capability-index">AI-{index:02d}</span>
                    <i class="fr-capability-ready is-locked" title="Bağlam girildiğinde açılır"></i>
                </div>
                <strong>{escape(clean_label)}</strong>
                <p>{escape(description)}</p>
            </article>
            """
        )
    st.html(
        f"""
        <section class="fr-capability-section" aria-label="AI özellikleri">
            <div class="fr-capability-head">
                <div><strong>{len(actions)} uzman AI aracı, tek ürün çalışma alanı</strong>
                <span>Bağlam girildiğinde açılır; analizden sonra her araç gerçek düğme olarak çalışır.</span></div>
                <em>BAĞLAM BEKLİYOR · YEREL · İZLENEBİLİR</em>
            </div>
            <div class="fr-capability-grid">{''.join(cards)}</div>
        </section>
        """
    )


def render_rag_pipeline(
    source_count: int,
    key_term_count: int,
    evidence_strength: int,
) -> None:
    """Analizin yerel RAG aşamalarını ölçülen değerlerle görünür kılar."""

    stages = (
        ("01", "Sorgu hazırlandı", "4 bağlam alanı güvenli biçimde birleştirildi"),
        ("02", "Vektör araması", f"{key_term_count} ortak kavram sinyali ölçüldü"),
        ("03", "Kaynak kapısı", f"{source_count} eşik üstü gerçek kaynak kullanıldı"),
        ("04", "AI sentezi", f"Metodolojik kaynak ilgisi %{evidence_strength} · kaynak uydurma kapalı"),
    )
    stage_html = "".join(
        f"""
        <div class="fr-rag-stage">
            <div class="fr-rag-stage-head"><b>{number}</b><i></i></div>
            <strong>{escape(title)}</strong><span>{escape(detail)}</span>
        </div>
        """
        for number, title, detail in stages
    )
    st.html(
        f"""
        <section class="fr-rag-trace" aria-label="Yerel RAG işlem izi">
            <div class="fr-rag-trace-head"><strong>LOCAL RAG · İŞLEM İZİ</strong>
            <span>4/4 AŞAMA TAMAMLANDI</span></div>
            <div class="fr-rag-grid">{stage_html}</div>
        </section>
        """
    )


def render_decision_canvas(
    score_average: float,
    evidence_strength: int,
    decision_title: str,
    decision_detail: str,
    weakest_criterion: str,
    weakest_score: int,
    next_step: str,
) -> None:
    """Kararı, kanıtı ve en yakın eylemi yaratıcı bir ürün bento panosunda özetler."""

    score_percentage = max(0, min(100, round(score_average * 10)))
    st.html(
        f"""
        <section class="fr-decision-canvas" aria-label="Doğrulama karar özeti">
            <div class="fr-score-orbit">
                <div class="fr-orbit-ring" style="--fr-score:{score_percentage}">
                    <div class="fr-orbit-value"><b>{score_average:.1f}</b><span>DOĞRULAMA / 10</span></div>
                </div>
            </div>
            <div class="fr-decision-story">
                <small>AI KARAR SİNYALİ</small>
                <h2>{escape(decision_title)}</h2>
                <p>{escape(decision_detail)}</p>
                <span class="fr-decision-chip">Yerel yöntem kaynaklarıyla üretildi · uzak API yok</span>
            </div>
            <div class="fr-signal-stack">
                <div class="fr-signal-card">
                    <small>METODOLOJİK KAYNAK İLGİSİ</small>
                    <b><em>%{evidence_strength}</em> · pazar kanıtı değildir</b>
                </div>
                <div class="fr-signal-card">
                    <small>EN ZAYIF HALKA</small>
                    <b>{escape(weakest_criterion)} · {weakest_score}/10</b>
                </div>
                <div class="fr-next-move">
                    <small>48 SAATLİK HAREKET</small>
                    <p>{escape(next_step)}</p>
                </div>
            </div>
        </section>
        """
    )
