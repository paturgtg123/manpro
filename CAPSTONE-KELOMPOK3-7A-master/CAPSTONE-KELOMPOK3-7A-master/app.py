"""
Main Application Entry Point
Shopee Intelligence Dashboard - Modular Version
"""
import streamlit as st
from utils.auth import init_session_state, require_login
from utils.sidebar import render_sidebar
from pages.login import show_login_page
from pages.scraping import show_scraping_page
from pages.analysis import show_analysis_page
from pages.visualization import show_visualization_page
from pages.history import show_history_page
from stopwords import STOPWORDS_ID  

# --- KONFIGURASI HALAMAN ---
st.set_page_config(
    page_title="Shopee Intelligence Dashboard", 
    page_icon="🛍️", 
    layout="wide",
    menu_items={
        'Get Help': None,
        'Report a bug': None,
        'About': None
    }
)

# Initialize session state
init_session_state()

# ==========================================
# CHECK LOGIN
# ==========================================
if not require_login():
    # Hide sidebar saat login - CSS lebih agresif
    st.markdown("""
    <style>
        /* Hide sidebar completely saat login */
        section[data-testid="stSidebar"] {
            display: none !important;
        }
        [data-testid="stSidebar"] {
            display: none !important;
        }
        [data-testid="stSidebarNav"] {
            display: none !important;
        }
        [data-testid="stSidebarNavItems"] {
            display: none !important;
        }
        /* Hide sidebar toggle button */
        button[data-testid="baseButton-header"] {
            display: none !important;
        }
        /* Ensure main content takes full width */
        .main .block-container {
            max-width: 100% !important;
            padding-left: 1rem !important;
            padding-right: 1rem !important;
        }
    </style>
    """, unsafe_allow_html=True)
    show_login_page()
    st.stop()

# ==========================================
# DASHBOARD UTAMA (Setelah Login)
# ==========================================
# Hide Streamlit default navigation menu & search di sidebar
st.markdown("""
<style>
    [data-testid="stSidebarNav"] {
        display: none;
    }
    [data-testid="stSidebarNavItems"] {
        display: none;
    }
    [data-testid="stSidebar"] [data-baseweb="input"] {
        display: none;
    }
    div[data-testid="stSidebar"] > div:first-child {
        display: none;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar dengan info akun & aksi penting (hanya muncul setelah login)
render_sidebar()

# Navigation State
if 'current_page' not in st.session_state:
    st.session_state.current_page = 1

step = st.session_state.current_page

# Render Pages berdasarkan State
if step == 4:
    # Halaman riwayat - tidak perlu header dan navigation indicator
    show_history_page()
else:
    # Header utama untuk halaman utama (bukan history)
    st.title("🚀 Shopee Review Intelligence")
    st.markdown("Scraping, Analisis Sentimen (AI), dan Klasifikasi Topik dalam satu dashboard.")
    
    st.divider()
    
    # Custom Navigation Indicator (Non-clickable)
    st.markdown("""
    <style>
    .nav-step {
        padding: 10px 0;
        text-align: center;
        border-radius: 5px;
        margin-bottom: 10px;
        background-color: #f0f2f6;
        color: #555;
        font-size: 14px;
    }
    .nav-step.active {
        background-color: #ff4b4b;
        color: white;
        font-weight: bold;
        box-shadow: 0 2px 4px rgba(0,0,0,0.2);
    }
    </style>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f'<div class="nav-step {"active" if step==1 else ""}">📥 1. Scraping Data</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown(f'<div class="nav-step {"active" if step==2 else ""}">🧠 2. Analisis AI</div>', unsafe_allow_html=True)
    
    with col3:
        st.markdown(f'<div class="nav-step {"active" if step==3 else ""}">📊 3. Visualisasi</div>', unsafe_allow_html=True)
    
    if step == 1:
        show_scraping_page()
        st.divider()
        
        # Cek apakah data sudah ada
        if st.session_state.data is not None and not st.session_state.data.empty:
            col_next, _ = st.columns([1, 4])
            with col_next:
                if st.button("Lanjut ke Analisis ➡️", type="primary", use_container_width=True):
                    st.session_state.current_page = 2
                    st.rerun()
    
    elif step == 2:
        show_analysis_page()
        st.divider()
        
        # Cek apakah analisis sudah selesai (kolom Sentimen ada)
        analysis_done = st.session_state.data is not None and 'Sentimen' in st.session_state.data.columns
        
        c_prev, c_next, _ = st.columns([1, 1, 3])
        with c_prev:
            if st.button("⬅️ Kembali", use_container_width=True):
                st.session_state.current_page = 1
                st.rerun()
        
        if analysis_done:
            with c_next:
                if st.button("Lanjut ke Visualisasi ➡️", type="primary", use_container_width=True):
                    st.session_state.current_page = 3
                    st.rerun()
    
    elif step == 3:
        show_visualization_page()
        # Tombol navigasi sudah ada di dalam show_visualization_page()
