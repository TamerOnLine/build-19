# st_app/utils/profile_state.py
from __future__ import annotations

import streamlit as st
from copy import deepcopy
from typing import Dict, List, Any


def _ensure_list(key: str, default=None) -> None:
    """ضمان وجود list في session_state للمفتاح المطلوب."""
    if key not in st.session_state or not isinstance(st.session_state[key], list):
        st.session_state[key] = deepcopy(default or [])


def _bwd_projects(items: List[Dict[str, Any]]) -> List[Dict[str, str]]:
    """
    Back-compat:
    - description/link -> description/url
    - نحافظ على مفاتيح واجهة المشاريع: title, description, url
    """
    out: List[Dict[str, str]] = []
    for it in items or []:
        if not isinstance(it, dict):
            continue
        out.append({
            "title":       it.get("title", "") or "",
            "description": it.get("description") or it.get("desc", "") or "",
            "url":         it.get("url") or it.get("link", "") or "",
        })
    return out


def _bwd_education(items: List[Dict[str, Any]]) -> List[Dict[str, str]]:
    """
    Back-compat:
    - degree -> title
    - details/description -> description
    مفاتيح موحّدة: title, school, start, end, description, url
    """
    out: List[Dict[str, str]] = []
    for e in items or []:
        if not isinstance(e, dict):
            continue
        out.append({
            "title":       e.get("title") or e.get("degree", "") or "",
            "school":      e.get("school", "") or "",
            "start":       e.get("start", "") or "",
            "end":         e.get("end", "") or "",
            "description": e.get("description") or e.get("details", "") or "",
            "url":         e.get("url") or e.get("link", "") or "",
        })
    return out


def init_profile_in_state(profile: Dict[str, Any] | None) -> None:
    """
    نادِ هذه مرة بعد جلب/إنشاء البروفايل.
    تطبّع المشاريع والتعليم وتضعهما في session_state بقيم متوافقة مع التبويبات.
    """
    profile = profile or {}
    _ensure_list("projects", [])
    _ensure_list("education", [])

    st.session_state.projects  = _bwd_projects(profile.get("projects", []))
    st.session_state.education = _bwd_education(profile.get("education", []))

    # (اختياري) حدّث نسخة البروفايل في الجلسة بالقيم المطبعّة
    if "profile" in st.session_state and isinstance(st.session_state.profile, dict):
        st.session_state.profile["projects"]  = st.session_state.projects
        st.session_state.profile["education"] = st.session_state.education
