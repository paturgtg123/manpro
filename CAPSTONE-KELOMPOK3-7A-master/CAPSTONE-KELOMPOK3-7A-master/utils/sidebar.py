"""
Komponen Sidebar sederhana:
- Menampilkan info akun login
- Tombol logout
- Info singkat aplikasi
"""
import streamlit as st


def render_sidebar():
    """Render sidebar dengan info akun dan aksi penting saja."""
    with st.sidebar:
        # Styling untuk sidebar
        st.markdown("""
        <style>
        /* Sidebar styling */
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #f8f9fa 0%, #ffffff 100%);
        }
        
        /* Title styling */
        .sidebar-title {
            color: #1a1a1a;
            font-size: 1.5rem;
            font-weight: 700;
            margin-bottom: 1.5rem;
            padding-bottom: 0.75rem;
            border-bottom: 2px solid #667eea;
        }
        
        /* User info card */
        .user-info {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 1rem;
            border-radius: 10px;
            margin-bottom: 1.5rem;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        }
        
        .user-info-text {
            font-size: 1rem;
            font-weight: 600;
            margin: 0;
        }
        
        /* Button styling */
        .stButton > button {
            width: 100%;
            border-radius: 8px;
            padding: 0.6rem 1rem;
            font-weight: 600;
            transition: all 0.3s ease;
            border: none;
        }
        
        .stButton > button:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 8px rgba(0, 0, 0, 0.15);
        }
        
        /* Divider styling */
        hr {
            margin: 1.5rem 0;
            border: none;
            border-top: 1px solid #e0e0e0;
        }
        </style>
        """, unsafe_allow_html=True)
        
        # Title dengan styling
        st.markdown('<div class="sidebar-title">🛍️ Shopee Dashboard</div>', unsafe_allow_html=True)
        
        # Tombol Scraping Toko
        if st.button("📥 Scraping Toko", use_container_width=True, type="primary"):
            st.session_state.data = None
            st.session_state.shop_id = None
            st.session_state.current_page = 1
            st.rerun()
        
        # Tombol akses cepat ke riwayat
        if st.button("📋 Lihat Riwayat Analisis", use_container_width=True):
            st.session_state.current_page = 4
            st.rerun()

        st.divider()
        
        # User info dan logout di bagian bawah
        username = st.session_state.get("username") or "Guest"
        
        # Container untuk user info dan logout
        st.markdown("""
        <div style='margin-top: 2rem; padding-top: 1rem; border-top: 1px solid #e0e0e0;'>
        </div>
        """, unsafe_allow_html=True)
        
        # User info compact di atas logout
        st.markdown(f"""
        <div style='
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 0.75rem 1rem;
            border-radius: 8px;
            margin-bottom: 0.75rem;
            box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
            text-align: center;
        '>
            <p style='margin: 0; font-size: 0.95rem; font-weight: 600;'>👤 {username}</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Tombol logout
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.user_id = None
            st.session_state.username = None
            st.session_state.shop_id = None
            st.session_state.data = None
            st.rerun()
