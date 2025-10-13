from __future__ import annotations
from typing import Any, Dict
import streamlit as st

def _ensure_contact(profile: Dict[str, Any]) -> Dict[str, Any]:
    c = profile.get("contact") or {}
    if not isinstance(c, dict):
        c = {}
    for k in ["email", "phone", "website", "github", "linkedin", "location"]:
        c.setdefault(k, "")
    profile["contact"] = c
    return c

def render(profile: Dict[str, Any]) -> Dict[str, Any]:
    st.subheader("Contact")

    c = _ensure_contact(profile)
    col1, col2, col3 = st.columns(3)
    c["email"]    = col1.text_input("Email", value=c["email"])
    c["phone"]    = col2.text_input("Phone", value=c["phone"])
    c["location"] = col3.text_input("Location", value=c["location"])

    col4, col5, col6 = st.columns(3)
    c["website"]  = col4.text_input("Website", value=c["website"], placeholder="https://…")
    c["github"]   = col5.text_input("GitHub", value=c["github"], placeholder="https://github.com/…")
    c["linkedin"] = col6.text_input("LinkedIn", value=c["linkedin"], placeholder="https://linkedin.com/in/…")

    profile["contact"] = c
    return profile
