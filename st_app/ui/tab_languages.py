from __future__ import annotations
from typing import List, Dict, Any
import re
import streamlit as st

def render_languages_tab() -> List[Dict[str, str]]:
    st.subheader("Languages")

    langs = st.session_state.profile.get("languages", []) or []

    def _to_line(x):
        if isinstance(x, dict):
            name  = (x.get("name")  or "").strip()
            level = (x.get("level") or "").strip()
            return f"{name} — {level}".strip(" —")
        return str(x).strip()

    text_value = "\n".join(_to_line(x) for x in langs)

    txt = st.text_area(
        "One per line: Name — Level",
        value=text_value,
        height=140,
        placeholder="Arabic — Native\nEnglish — B1",
    )

    result: List[Dict[str, str]] = []
    for line in (txt or "").splitlines():
        line = line.strip()
        if not line:
            continue
        parts = [p.strip() for p in re.split(r"[—\-|]", line, maxsplit=1)]
        name  = parts[0] if parts else ""
        level = parts[1] if len(parts) > 1 else ""
        result.append({"name": name, "level": level})

    st.session_state.profile["languages"] = result
    return result
