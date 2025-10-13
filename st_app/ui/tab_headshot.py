from __future__ import annotations
from typing import Any, Dict
import streamlit as st
import base64

def render_headshot_tab() -> None:
    st.subheader("Headshot")

    prof: Dict[str, Any] = st.session_state.profile
    avatar = prof.get("avatar")

    if isinstance(avatar, dict) and avatar.get("data"):
        try:
            st.image(base64.b64decode(avatar["data"]), caption="Current headshot", use_container_width=False)
        except Exception:
            st.info("Invalid stored image; upload again.")

    up = st.file_uploader("Upload image (PNG/JPG)", type=["png", "jpg", "jpeg"])
    if up is not None:
        b = up.read()
        st.session_state.profile["avatar"] = {
            "filename": up.name,
            "mime": up.type or "image/png",
            "data": base64.b64encode(b).decode("ascii"),
        }
        st.success("Headshot updated.")
