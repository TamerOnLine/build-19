# st_app/app.py
from __future__ import annotations

# -------------------------------------------------------------------
# تهيئة البيئة والمسارات
# -------------------------------------------------------------------
import sys, os, json, re
from pathlib import Path
from typing import Any, Dict, List
from datetime import datetime

import requests
import streamlit as st

# اجعل واردات "st_app.*" تعمل حتى عند التشغيل من داخل st_app/
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# يجب أن يكون أول نداء لـ Streamlit:
st.set_page_config(page_title="AI-Enhanced Resume Builder", layout="wide", page_icon="🧩")

API_BASE = os.getenv("API_BASE", "http://127.0.0.1:8000/api/v1")


# -------------------------------------------------------------------
# 1) عقد UI موحّد + طبقة تكييف مركزية (UI ⇄ API)
# -------------------------------------------------------------------
DEFAULT_PROFILE_UI: Dict[str, Any] = {
    "header":   {"name": "", "role": ""},
    "contact":  {"email": "", "phone": "", "website": "", "github": "", "linkedin": "", "location": ""},
    "summary":  "",                 # UI: نص متعدد الأسطر
    "skills":   [],                 # UI: List[str]
    "languages": [],               # UI: List[{"name","level"}]
    "projects": [],                # UI: List[{"title","description","url"}]
    "education": [],               # UI: List[{"title","school","start","end","description","url"}]
    "avatar":   None,
}

EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")

def _clean_contact_for_api(contact: dict) -> dict:
    c = dict(contact or {})
    # حوّل الفراغات إلى None
    for k, v in list(c.items()):
        if isinstance(v, str):
            v = v.strip()
        c[k] = v if v else None
    # تحقّق الإيميل: إمّا None أو مطابق للـ regex
    if c.get("email") and not EMAIL_RE.match(c["email"]):
        c["email"] = None
    return c

def ensure_ui_shape(p: Dict[str, Any] | None) -> Dict[str, Any]:
    """يطبع الدكت إلى هيكل الواجهة الموحد (لا يكسر إن اختلف شكل الـAPI)."""
    out = json.loads(json.dumps(DEFAULT_PROFILE_UI))  # clone بسيط
    p = p or {}

    # header/contact
    if isinstance(p.get("header"), dict):
        out["header"].update(p["header"])
    if isinstance(p.get("contact"), dict):
        out["contact"].update(p["contact"])

    # summary: يقبل str أو List[str] → str
    summ = p.get("summary", "")
    if isinstance(summ, list):
        summ = "\n".join([s for s in summ if isinstance(s, str)])
    out["summary"] = summ if isinstance(summ, str) else ""

    # skills: أي قائمة → List[str]
    skills = p.get("skills", [])
    out["skills"] = [str(s) for s in skills] if isinstance(skills, list) else []

    # languages: يقبل List[str] أو List[dict] → List[dict{name,level}]
    langs = p.get("languages", [])
    ui_langs: List[Dict[str, str]] = []
    if isinstance(langs, list):
        for x in langs:
            if isinstance(x, dict):
                ui_langs.append({"name": (x.get("name") or "").strip(),
                                 "level": (x.get("level") or "").strip()})
            else:
                parts = [t.strip() for t in re.split(r"[—\-|]", str(x), maxsplit=1)]
                ui_langs.append({"name": parts[0] if parts else "",
                                 "level": parts[1] if len(parts) > 1 else ""})
    out["languages"] = ui_langs

    # projects: توحيد المفاتيح
    ui_proj: List[Dict[str, str]] = []
    for it in p.get("projects", []) or []:
        if isinstance(it, dict):
            ui_proj.append({
                "title":       (it.get("title") or "").strip(),
                "description": (it.get("description") or it.get("desc") or "").strip(),
                "url":         (it.get("url") or it.get("link") or "").strip(),
            })
    out["projects"] = ui_proj

    # education: degree/details ↦ title/description
    ui_edu: List[Dict[str, str]] = []
    for e in p.get("education", []) or []:
        if isinstance(e, dict):
            ui_edu.append({
                "title":       (e.get("title") or e.get("degree") or "").strip(),
                "school":      (e.get("school") or "").strip(),
                "start":       (e.get("start") or "").strip(),
                "end":         (e.get("end") or "").strip(),
                "description": (e.get("description") or e.get("details") or "").strip(),
                "url":         (e.get("url") or e.get("link") or "").strip(),
            })
    out["education"] = ui_edu

    out["avatar"] = p.get("avatar", None)
    return out

def ui_to_api(p: Dict[str, Any]) -> Dict[str, Any]:
    p = ensure_ui_shape(p)
    api = json.loads(json.dumps(p))

    # summary: str → List[str]
    api["summary"] = [line.strip() for line in (p["summary"] or "").splitlines() if line.strip()]

    # languages: List[dict] → List[str]
    api["languages"] = [
        f"{(x.get('name') or '').strip()} — {(x.get('level') or '').strip()}".strip(" —")
        for x in (p["languages"] or [])
    ]

    # contact: تنظيف (فراغات → None + التحقق من الإيميل)
    api["contact"] = _clean_contact_for_api(p.get("contact", {}))

    return api


# -------------------------------------------------------------------
# 2) واردات التبويبات (تلتزم بهيكل UI الموحد)
# -------------------------------------------------------------------
from ui.tab_basic import render as render_basic
from ui.tab_summary import render as render_summary
from ui.tab_skills import render as render_skills
from ui.tab_contact import render as render_contact
from ui.tab_projects import render as render_projects
from ui.tab_education import render as render_education
from ui.tab_languages import render_languages_tab   # يرجّع List[dict{name,level}]
from ui.tab_headshot import render_headshot_tab     # يحدث session داخليًا غالبًا


# -------------------------------------------------------------------
# 3) أدوات API + إنشاء ملف جديد
# -------------------------------------------------------------------
def reload_from_api() -> None:
    with st.spinner("Loading profile..."):
        name = st.session_state.profile_name
        try:
            r = requests.get(f"{API_BASE}/profiles/get", params={"name": name}, timeout=4)
            if r.status_code == 200:
                data = r.json() or {}
                st.session_state.profile = ensure_ui_shape(data.get("profile", {}) or {})
            elif r.status_code == 404:
                # أول مرة: ابدأ بملف UI افتراضي (بدون فشل)
                st.session_state.profile = ensure_ui_shape(DEFAULT_PROFILE_UI)
            else:
                st.session_state.profile = ensure_ui_shape(DEFAULT_PROFILE_UI)
                st.warning(f"GET failed: {r.status_code}")
        except Exception as e:
            st.session_state.profile = ensure_ui_shape(DEFAULT_PROFILE_UI)
            st.warning(f"API not reachable ({e}). Using local profile.")
        st.success(f"Profile ready: {name}")

def save_to_api() -> None:
    with st.spinner("Saving profile..."):
        try:
            payload = {"name": st.session_state.profile_name,
                       "profile": ui_to_api(st.session_state.profile)}
            r = requests.post(f"{API_BASE}/profiles/save", json=payload, timeout=6)
            if r.status_code == 200:
                st.success("✅ Saved")
            else:
                st.error(f"Save failed: {r.status_code} {r.text}")
        except Exception as e:
            st.error(f"Save failed: {e}")

def _new_profile_name() -> str:
    # مثال: profile-2025-10-13-131530 (أخذ أساس من الاسم الحالي إن وُجد)
    base = (st.session_state.get("profile_name") or "profile").split()[0]
    ts = datetime.now().strftime("%Y-%m-%d-%H%M%S")
    return f"{base}-{ts}"

def new_empty_profile(save: bool = False) -> None:
    """ابدأ ببيانات جديدة فارغة، ويمكن حفظها فورًا في الـ API."""
    st.session_state.profile = ensure_ui_shape(DEFAULT_PROFILE_UI)
    st.session_state.profile_name = _new_profile_name()
    st.session_state.profile_loaded = True
    if save:
        save_to_api()
    st.rerun()


# -------------------------------------------------------------------
# 4) تهيئة الحالة + الشريط الجانبي
# -------------------------------------------------------------------
def _init_state():
    if "profile_loaded" not in st.session_state:
        st.session_state.profile_loaded = False
    if "profile_name" not in st.session_state:
        st.session_state.profile_name = os.getenv("DEFAULT_PROFILE", "tamer")
    if "profile" not in st.session_state:
        st.session_state.profile = ensure_ui_shape(DEFAULT_PROFILE_UI)

_init_state()

def _sidebar():
    with st.sidebar:
        st.subheader("Settings")
        st.session_state.profile_name = st.text_input("Profile name", st.session_state.profile_name)

        col1, col2 = st.columns(2)
        if col1.button("Reload", use_container_width=True):
            reload_from_api()
            st.session_state.profile_loaded = True
            st.rerun()
        if col2.button("Save", use_container_width=True):
            save_to_api()

        st.divider()
        coln1, coln2 = st.columns(2)
        if coln1.button("New (empty)", use_container_width=True):
            new_empty_profile(save=False)
        if coln2.button("New & Save", use_container_width=True):
            new_empty_profile(save=True)

        with st.expander("Debug: Current profile JSON", expanded=False):
            st.code(json.dumps(st.session_state.profile, ensure_ascii=False, indent=2), language="json")


# -------------------------------------------------------------------
# 5) التشغيل الرئيسي والتبويبات
# -------------------------------------------------------------------
def main() -> None:
    _sidebar()
    st.title("AI-Enhanced Resume Builder")

    if not st.session_state.profile_loaded:
        reload_from_api()
        st.session_state.profile_loaded = True

    profile = st.session_state.profile

    tabs = st.tabs(["Basic Info", "Summary", "Skills", "Languages", "Contact", "Projects", "Education", "Headshot"])
    (tab_basic, tab_summary, tab_skills, tab_langs, tab_contact, tab_projects, tab_edu, tab_headshot) = tabs

    with tab_basic:
        profile = render_basic(profile)

    with tab_summary:
        profile = render_summary(profile)

    with tab_skills:
        profile = render_skills(profile)

    with tab_langs:
        langs = render_languages_tab()           # List[{"name","level"}]
        if isinstance(langs, list):
            profile["languages"] = langs

    with tab_contact:
        profile = render_contact(profile)

    with tab_projects:
        profile = render_projects(profile)

    with tab_edu:
        profile = render_education(profile)

    with tab_headshot:
        render_headshot_tab()
        # مزامنة احتياطية إذا حدّث التبويب الصورة في session فقط
        if isinstance(st.session_state.get("profile"), dict):
            profile.update(st.session_state.profile)

    # حفظ آخر نسخة في الجلسة
    st.session_state.profile = ensure_ui_shape(profile)


if __name__ == "__main__":
    main()
