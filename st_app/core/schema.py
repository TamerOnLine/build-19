# st_app/core/profile_schema.py
from __future__ import annotations
from typing import Any, Dict, List
import re
from copy import deepcopy

# ===== UI schema (الهيكل المعتمد داخل الواجهة) =====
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

def ensure_ui_shape(p: Dict[str, Any]) -> Dict[str, Any]:
    """يطبّع الملف ليتوافق تمامًا مع UI schema."""
    out = deepcopy(DEFAULT_PROFILE_UI)
    p = p or {}
    # header + contact
    out["header"].update(p.get("header") or {})
    out["contact"].update(p.get("contact") or {})

    # summary
    summ = p.get("summary", "")
    if isinstance(summ, list):
        summ = "\n".join([s for s in summ if isinstance(s, str)])
    out["summary"] = summ if isinstance(summ, str) else ""

    # skills
    skills = p.get("skills", [])
    if isinstance(skills, list):
        out["skills"] = [str(s) for s in skills]
    else:
        out["skills"] = []

    # languages: يقبل List[str] أو List[dict] ويحوّله لـ List[dict]
    langs = p.get("languages", [])
    ui_langs: List[Dict[str, str]] = []
    if isinstance(langs, list):
        for x in langs:
            if isinstance(x, dict):
                ui_langs.append({"name": (x.get("name") or "").strip(),
                                 "level": (x.get("level") or "").strip()})
            else:
                parts = [t.strip() for t in re.split(r"[—\-|]", str(x), maxsplit=1)]
                ui_langs.append({"name": parts[0] if parts else "", "level": parts[1] if len(parts) > 1 else ""})
    out["languages"] = ui_langs

    # projects: طبّع المفاتيح
    proj = p.get("projects", [])
    ui_proj: List[Dict[str, str]] = []
    if isinstance(proj, list):
        for it in proj:
            if isinstance(it, dict):
                ui_proj.append({
                    "title":       (it.get("title") or "").strip(),
                    "description": (it.get("description") or it.get("desc") or "").strip(),
                    "url":         (it.get("url") or it.get("link") or "").strip(),
                })
    out["projects"] = ui_proj

    # education: degree/details ↦ title/description
    edu = p.get("education", [])
    ui_edu: List[Dict[str, str]] = []
    if isinstance(edu, list):
        for e in edu:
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
    """يحّول من UI schema إلى شكل الـAPI."""
    p = ensure_ui_shape(p)
    api = deepcopy(p)

    # summary: str → List[str]
    api["summary"] = [line.strip() for line in (p["summary"] or "").splitlines() if line.strip()]

    # languages: List[dict] → List[str]
    lang_lines: List[str] = []
    for x in p["languages"]:
        name  = (x.get("name") or "").strip()
        level = (x.get("level") or "").strip()
        lang_lines.append(f"{name} — {level}".strip(" —"))
    api["languages"] = lang_lines

    return api
