from __future__ import annotations
from typing import Any, Dict, List
import streamlit as st

FIELDS = ["title", "school", "start", "end", "description", "url"]

def _ensure_education(profile: Dict[str, Any]) -> List[Dict[str, str]]:
    edu = profile.get("education")
    out: List[Dict[str, str]] = []
    if isinstance(edu, list):
        for e in edu:
            if not isinstance(e, dict):
                continue
            out.append({
                "title":       (e.get("title") or e.get("degree") or "").strip(),
                "school":      (e.get("school") or "").strip(),
                "start":       (e.get("start") or "").strip(),
                "end":         (e.get("end") or "").strip(),
                "description": (e.get("description") or e.get("details") or "").strip(),
                "url":         (e.get("url") or e.get("link") or "").strip(),
            })
    profile["education"] = out
    return out

def _render_item(i: int, item: Dict[str, str]) -> Dict[str, str]:
    with st.expander(f"Education #{i+1}: {item.get('title') or 'Entry'}", expanded=False):
        c1, c2 = st.columns([2, 2])
        title  = c1.text_input("Title / Degree", value=item.get("title", ""), key=f"edu_title_{i}")
        school = c2.text_input("School", value=item.get("school", ""), key=f"edu_school_{i}")

        c3, c4 = st.columns([1, 1])
        start = c3.text_input("Start", value=item.get("start", ""), key=f"edu_start_{i}", placeholder="2022")
        end   = c4.text_input("End", value=item.get("end", ""), key=f"edu_end_{i}", placeholder="2025")

        url = st.text_input("URL", value=item.get("url", ""), key=f"edu_url_{i}", placeholder="https://…")

        desc = st.text_area("Description", value=item.get("description", ""), key=f"edu_desc_{i}", height=120)

        bar = st.columns([1.4, 1.4, 6])
        if bar[0].button("⬆️ Up", key=f"edu_up_{i}"):
            st.session_state[f"edu_action_{i}"] = "up"
        if bar[1].button("🗑️ Delete", key=f"edu_del_{i}"):
            st.session_state[f"edu_action_{i}"] = "delete"

        return {"title": title, "school": school, "start": start, "end": end, "description": desc, "url": url}
    return item

def render(profile: Dict[str, Any]) -> Dict[str, Any]:
    st.subheader("Education")

    items = _ensure_education(profile)

    top = st.columns([1.6, 6])
    if top[0].button("➕ Add education"):
        items.append({k: "" for k in FIELDS})
        st.rerun()

    for i in range(len(items)):
        items[i] = _render_item(i, items[i])
        act = st.session_state.get(f"edu_action_{i}")
        if act:
            if act == "delete":
                del items[i]
                st.session_state.pop(f"edu_action_{i}", None)
                st.rerun()
            if act == "up" and i > 0:
                items[i-1], items[i] = items[i], items[i-1]
                st.session_state.pop(f"edu_action_{i}", None)
                st.rerun()

    profile["education"] = items
    return profile
