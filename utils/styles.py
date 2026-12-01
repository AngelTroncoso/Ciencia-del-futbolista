import streamlit as st


def inject_css() -> None:
    """Inject global custom CSS for the dark professional theme."""
    st.markdown(
        """
        <style>
        /* ── Layout ── */
        .block-container { padding-top: 1.5rem; padding-bottom: 2rem; }

        /* ── Card component ── */
        .card {
            background: #161a23;
            border: 1px solid #2a2f3e;
            border-radius: 12px;
            padding: 1.2rem;
            box-shadow: 0 4px 20px rgba(0, 166, 82, 0.08);
            margin-bottom: 1rem;
        }

        /* ── KPI metrics ── */
        [data-testid="metric-container"] {
            background: #161a23;
            border: 1px solid #2a2f3e;
            border-radius: 12px;
            padding: 1rem 1.2rem;
            box-shadow: 0 4px 20px rgba(0, 166, 82, 0.08);
        }
        [data-testid="metric-container"] [data-testid="stMetricLabel"] {
            font-size: 0.85rem;
            color: #8b93a7;
        }
        [data-testid="metric-container"] [data-testid="stMetricValue"] {
            font-size: 2rem;
            font-weight: 700;
            color: #fafafa;
        }
        [data-testid="metric-container"] [data-testid="stMetricDelta"] {
            color: #f0c040 !important;
            font-size: 0.9rem;
        }

        /* ── Sidebar ── */
        [data-testid="stSidebar"] {
            background: #0e1117;
            border-right: 1px solid #2a2f3e;
        }
        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3 {
            color: #00a652;
        }

        /* ── Typography ── */
        body, p, div, span, label {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto,
                         Helvetica, Arial, sans-serif;
        }
        h1, h2, h3 {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto,
                         Helvetica, Arial, sans-serif;
            font-weight: 700;
        }

        /* ── Buttons ── */
        .stButton > button {
            background: #00a652 !important;
            color: #ffffff !important;
            border: none !important;
            border-radius: 8px !important;
            font-weight: 600;
        }
        .stButton > button:hover {
            background: #00843f !important;
        }

        /* ── Download button ── */
        .stDownloadButton > button {
            background: #00a652 !important;
            color: #ffffff !important;
            border: none !important;
            border-radius: 8px !important;
            font-weight: 600;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
