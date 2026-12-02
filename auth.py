import os, hashlib, hmac, secrets
import streamlit as st
from database import get_session
from models import User

def _hash(password, salt=None):
    salt=salt or secrets.token_hex(16)
    digest=hashlib.pbkdf2_hmac("sha256",password.encode(),salt.encode(),260000).hex()
    return f"{salt}${digest}"
def _verify(password, stored):
    try:
        salt,digest=stored.split("$",1)
        return hmac.compare_digest(_hash(password,salt).split("$",1)[1],digest)
    except Exception:return False

def ensure_owner():
    email=setting("OWNER_EMAIL","owner@example.com")
    password=setting("OWNER_PASSWORD","")
    s=get_session()
    try:
        if s.query(User).count()==0 and password:
            s.add(User(email=email,password_hash=_hash(password),role="owner"));s.commit()
    finally:s.close()

def login_form():
    st.title("AI SEO Agency Pro · Owner Login")
    st.info("Set OWNER_EMAIL and OWNER_PASSWORD in Streamlit Secrets before first login.")
    with st.form("login"):
        email=st.text_input("Email",value=setting("OWNER_EMAIL","owner@example.com"))
        password=st.text_input("Password",type="password")
        submit=st.form_submit_button("Sign in")
    if submit:
        s=get_session()
        try:
            u=s.query(User).filter_by(email=email.strip().lower(),active=True).first()
            if u and _verify(password,u.password_hash):
                st.session_state.authenticated=True;st.session_state.user={"email":u.email,"role":u.role};st.rerun()
            st.error("Invalid login. Check your credentials and Streamlit Secrets.")
        finally:s.close()
def logout():
    for k in ["authenticated","user"]: st.session_state.pop(k,None)
