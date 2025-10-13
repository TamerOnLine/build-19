from __future__ import annotations
from typing import Dict, Any, List
import streamlit as st

def render(profile: Dict[str, Any]) -> Dict[str, Any]:
    st.subheader("Skills")

    skills: List[str] = []
    val = profile.get("skills", [])
    if isinstance(val, list):
        skills = [str(x) for x in val]

    txt = st.text_area(
        "One skill per line",
        value="\n".join(skills),
        height=140,
        placeholder="Python\nFastAPI\nPostgreSQL\nStreamlit",
    )

    profile["skills"] = [line.strip() for line in (txt or "").splitlines() if line.strip()]
    return profile
