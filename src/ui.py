from __future__ import annotations

import streamlit as st


def inject_global_css() -> None:
    st.markdown(
        """
        <style>
          /* Layout width + smoother typography */
          .block-container { padding-top: 1.25rem; padding-bottom: 2.5rem; max-width: 1100px; }

          /* Cards */
          .fm-card {
            background: linear-gradient(180deg, rgba(255,255,255,0.06), rgba(255,255,255,0.03));
            border: 1px solid rgba(255,255,255,0.08);
            border-radius: 18px;
            padding: 16px 16px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.18);
          }
          .fm-muted { color: rgba(233,236,245,0.72); }
          .fm-title { font-size: 1.05rem; font-weight: 650; letter-spacing: 0.2px; }
          .fm-chip {
            display:inline-flex; align-items:center; gap:8px;
            padding: 4px 10px; border-radius: 999px;
            border: 1px solid rgba(255,255,255,0.10);
            background: rgba(255,99,71,0.14); /* tomato */
          }
          .fm-grid { display:grid; grid-template-columns: repeat(12, 1fr); gap: 12px; }
          .fm-col-12 { grid-column: span 12; }
          @media (min-width: 840px) {
            .fm-col-6 { grid-column: span 6; }
            .fm-col-4 { grid-column: span 4; }
          }

          /* Buttons spacing */
          div.stButton > button { border-radius: 14px; padding: 0.6rem 0.9rem; }

          /* Inputs */
          .stTextInput input, .stTextArea textarea, .stNumberInput input {
            border-radius: 14px !important;
          }

          /* Make dialogs/expanders feel nicer */
          details { border-radius: 14px; }

          /* Tab polish (horizontal navigation) */
          button[data-baseweb="tab"] {
            border-radius: 999px !important;
            padding: 10px 14px !important;
          }
          button[data-baseweb="tab"][aria-selected="true"] {
            background: rgba(255,99,71,0.18) !important;
          }
        </style>
        """,
        unsafe_allow_html=True,
    )


def card_open() -> None:
    st.markdown('<div class="fm-card">', unsafe_allow_html=True)


def card_close() -> None:
    st.markdown("</div>", unsafe_allow_html=True)

