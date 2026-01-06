"""
Modul untuk autentikasi dan manajemen session
"""
import streamlit as st
from db import get_user


def check_login(username: str, password: str):
    """
    Mengecek kredensial login user.
    Returns: dict dengan keys 'id', 'username' jika berhasil, None jika gagal
    Note: shop_id tidak disimpan di users, admin input manual saat scraping
    """
    user = get_user(username, password)
    return user


def init_session_state():
    """Initialize session state variables"""
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False
    if 'user_id' not in st.session_state:
        st.session_state.user_id = None
    if 'username' not in st.session_state:
        st.session_state.username = None
    if 'shop_id' not in st.session_state:
        st.session_state.shop_id = None
    if 'data' not in st.session_state:
        st.session_state.data = None


def require_login():
    """
    Decorator untuk memastikan user sudah login.
    Jika belum login, redirect ke halaman login.
    """
    if not st.session_state.get('logged_in', False):
        return False
    return True

