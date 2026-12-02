import os
import streamlit as st

def setting(name, default=""):
    value = os.getenv(name)
    if value not in (None, ""):
        return value
    try:
        value = st.secrets.get(name, default)
        return value if value not in (None, "") else default
    except Exception:
        return default
