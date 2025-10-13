from __future__ import annotations
from typing import Any, Dict, List, Optional
import re
import requests
import streamlit as st

GITHUB_RE = re.compile(r"https?://(?:www\.)?github\.com/([^/]+)/([^/]+)")

def _ensure_projects(profile: Dict[str, Any]) -> List[Dict[str, Any]]:
    projects = profile.get("projects")
    if not isinstance(projects, list):
        projects = []
    norm: List[Dict[str, Any]] = []
    for p in projects:
        if isinstance(p, dict):
            norm.append({
                "title": p.get("title", "") or "",
                "description": p.get("description", "") or "",
                "url": p.get("url", "") or "",
            })
        elif isinstance(p, str):
            norm.append({"title": p, "description": "", "url": ""})
        else:
            norm.append({"title": "", "description": "", "url": ""})
    profile["projects"] = norm
    return norm

def _open_link(url: str):
    if url and url.strip():
        st.markdown(f"[🔗 Open link]({url.strip()})")

def fetch_project_metadata(url: str, timeout: int = 8) -> Dict[str, Optional[str]]:
    u = (url or "").strip()
    if not u:
        return {}

    m = GITHUB_RE.match(u)
    if m:
        owner, repo = m.group(1), m.group(2).rstrip(".git")
        r = requests.get(f"https://api.github.com/repos/{owner}/{repo}", timeout=timeout)
        r.raise_for_status()
        j = r.json()
        return {
            "title": j.get("name"),
            "description": j.get("description"),
            "homepage": j.get("homepage"),
            "url": j.get("html_url") or u,
        }

    headers = {"User-Agent": "Mozilla/5.0 (compatible; Streamlit-Fetch/1.0)"}
    r = requests.get(u, timeout=timeout, headers=headers)
    r.raise_for_status()
    html = r.text

    def _og(prop: str) -> Optional[str]:
        m2 = re.search(
            rf'<meta[^>]+property=["\']og:{prop}["\'][^>]+content=["\']([^"\']+)["\']',
            html,
            re.I,
        )
        return m2.group(1).strip() if m2 else None

    return {
        "title": _og("title"),
        "description": _og("description"),
        "homepage": _og("url"),
        "url": u,
    }

def _render_item(idx: int, item: Dict[str, Any]) -> Dict[str, Any]:
    title_display = item.get("title") or "Untitled"
    with st.expander(f"Project #{idx+1}: {title_display}", expanded=False):
        c_top = st.columns([3, 2, 1.4, 1.4, 1.4])
        title = c_top[0].text_input("Title", value=item.get("title", ""), key=f"p_title_{idx}")
        url_val = c_top[1].text_input(
            "URL",
            value=item.get("url", ""),
            key=f"p_url_{idx}",
            placeholder="https://github.com/user/repo or any link",
        )

        if c_top[2].button("🗑️ Delete", key=f"p_del_{idx}"):
            st.session_state[f"p_action_{idx}"] = "delete"
        if c_top[3].button("⬆️ Up", key=f"p_up_{idx}"):
            st.session_state[f"p_action_{idx}"] = "up"
        if c_top[4].button("⬇️ Down", key=f"p_down_{idx}"):
            st.session_state[f"p_action_{idx}"] = "down"

        _open_link(url_val)

        desc = st.text_area(
            "Description",
            value=item.get("description", ""),
            key=f"p_desc_{idx}",
            height=140,
        )

        c_meta = st.columns([1.8, 2.2, 3])
        overwrite = c_meta[0].checkbox(
            "Overwrite empty only",
            value=True,
            key=f"p_overwrite_{idx}",
        )
        if c_meta[1].button("↺ Autofill from URL", key=f"p_autofill_{idx}"):
            try:
                meta = fetch_project_metadata(url_val)
                if meta:
                    mt = (meta.get("title") or "").strip()
                    md = (meta.get("description") or "").strip()
                    mu = (meta.get("url") or url_val).strip()

                    if mt and ((overwrite and not title) or (not overwrite)):
                        st.session_state[f"p_title_{idx}"] = mt
                        title = mt
                    if md and ((overwrite and not desc) or (not overwrite)):
                        st.session_state[f"p_desc_{idx}"] = md
                        desc = md
                    if mu:
                        st.session_state[f"p_url_{idx}"] = mu
                        url_val = mu

                    st.success("Metadata fetched.")
                else:
                    st.info("No metadata found.")
            except Exception as e:
                st.error(f"Fetch failed: {e}")
        c_meta[2].markdown("Tip: GitHub repos auto-fill name/description.")

        return {
            "title": title,
            "description": desc,
            "url": url_val,
        }
    return item

def render(profile: Dict[str, Any]) -> Dict[str, Any]:
    st.subheader("Projects")

    projects = _ensure_projects(profile)

    c_bar = st.columns([1.5, 4, 2])
    if c_bar[0].button("➕ Add project", key="p_add"):
        projects.append({"title": "", "description": "", "url": ""})
        st.rerun()

    c_bar[1].write("")
    c_bar[2].write(f"Total: **{len(projects)}**")

    for idx in range(len(projects)):
        item = projects[idx]
        updated = _render_item(idx, item)
        projects[idx] = updated

        act_key = f"p_action_{idx}"
        action = st.session_state.get(act_key)
        if action:
            if action == "delete":
                del projects[idx]
                st.session_state.pop(act_key, None)
                st.rerun()
            elif action == "up" and idx > 0:
                projects[idx - 1], projects[idx] = projects[idx], projects[idx - 1]
                st.session_state.pop(act_key, None)
                st.rerun()
            elif action == "down" and idx < len(projects) - 1:
                projects[idx + 1], projects[idx] = projects[idx], projects[idx + 1]
                st.session_state.pop(act_key, None)
                st.rerun()
            else:
                st.session_state.pop(act_key, None)

    profile["projects"] = projects
    return profile

def render_projects_section(*args, **kwargs):  # توافق قديم إن احتجته
    return render(*args, **kwargs)

__all__ = ["render", "render_projects_section"]
