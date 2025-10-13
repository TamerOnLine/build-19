from __future__ import annotations
from typing import Dict, Any
import streamlit as st

def render(profile: Dict[str, Any]) -> Dict[str, Any]:
    st.subheader("Professional Summary")

    text = profile.get("summary") or ""
    if isinstance(text, list):
        text = "\n".join([s for s in text if isinstance(s, str)])

    text = st.text_area(
        "Short introduction about yourself",
        value=text,
        height=140,
        placeholder="e.g., Passionate software developer with 5+ years of experience...",
        help="Multi-line text. Will be split to bullets when saving to API.",
        key="summary_text",
    )

    profile["summary"] = text
    return profile
