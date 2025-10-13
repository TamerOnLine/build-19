from __future__ import annotations
from typing import Any, Dict
import streamlit as st

def _ensure_header(profile: Dict[str, Any]) -> Dict[str, Any]:
    hdr = profile.get("header") or {}
    if not isinstance(hdr, dict):
        hdr = {}
    hdr.setdefault("name", "")
    hdr.setdefault("role", "")
    profile["header"] = hdr
    return hdr

def render(profile: Dict[str, Any]) -> Dict[str, Any]:
    st.subheader("Basic Info")

    header = _ensure_header(profile)
    c1, c2 = st.columns([2, 2])
    header["name"] = c1.text_input("Full name", value=header.get("name", ""), placeholder="Your name")
    header["role"] = c2.text_input("Headline / Role", value=header.get("role", ""), placeholder="Software Developer")

    profile["header"] = header
    return profile
