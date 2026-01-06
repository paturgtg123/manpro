"""
Halaman Login - Split Screen Design
"""
import streamlit as st
from utils.auth import check_login, init_session_state


def show_login_page():
    """Menampilkan halaman login dengan split screen design"""
    init_session_state()
    
    # Custom CSS untuk split screen design yang rapi
    st.markdown("""
        <style>
        /* Reset dan base styling */
        .stApp {
            background: #ffffff;
            overflow: hidden;
        }
        
        /* Main container - Full width tanpa padding */
        .main .block-container {
            padding: 0 !important;
            max-width: 100% !important;
        }
        
        /* Row container untuk columns - Tambah gap */
        [data-testid="stHorizontalBlock"] {
            width: 100%;
            margin: 0;
            padding: 0;
            gap: 3rem !important;
        }
        
        /* Column styling - Split 50-50 dengan tinggi penuh */
        [data-testid="column"] {
            padding: 0 !important;
            margin: 0 !important;
            min-height: 100vh !important;
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
        }
        
        /* Kolom kiri - Background putih */
        [data-testid="column"]:first-child {
            flex: 1 1 50% !important;
            background: #ffffff;
        }
        
        /* Kolom kanan - Background gradient */
        [data-testid="column"]:last-child {
            flex: 1 1 50% !important;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        }
        
        /* Container dalam kolom kiri - Centering form dengan spacing */
        [data-testid="column"]:first-child > div {
            width: 100% !important;
            max-width: 420px !important;
            padding: 2rem 2.5rem !important;
            display: flex !important;
            flex-direction: column !important;
            align-items: flex-start !important;
            justify-content: center !important;
        }
        
        /* Container dalam kolom kanan - Centering card */
        [data-testid="column"]:last-child > div {
            width: 100% !important;
            height: 100% !important;
            padding: 2rem 1.5rem !important;
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
        }
        
        /* Title styling - Rapi dan presisi */
        .login-title {
            color: #1a1a1a;
            font-size: 2.5rem;
            font-weight: 700;
            margin-bottom: 3rem;
            margin-top: 0;
            text-align: left;
            width: 100%;
            line-height: 1.2;
            letter-spacing: -0.5px;
        }
        
        /* Input fields styling - Rapi dan presisi */
        .stTextInput {
            margin-bottom: 1.5rem !important;
            width: 100%;
        }
        
        .stTextInput > div > div > input {
            background: #ffffff;
            border: 1.5px solid #e5e7eb;
            border-radius: 12px;
            color: #1a1a1a;
            padding: 0.875rem 1.25rem;
            font-size: 1rem;
            font-weight: 400;
            line-height: 1.5;
            transition: all 0.3s ease;
            width: 100%;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
        }
        
        .stTextInput > div > div > input:focus {
            background: #ffffff;
            border: 1.5px solid #667eea;
            box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
            outline: none;
        }
        
        .stTextInput > div > div > input::placeholder {
            color: #9ca3af;
            opacity: 1;
            font-size: 0.95rem;
            font-weight: 400;
        }
        
        .stTextInput > label {
            color: #374151;
            font-weight: 600;
            font-size: 0.9rem;
            margin-bottom: 0.75rem;
            display: block;
            line-height: 1.4;
            letter-spacing: 0.1px;
        }
        
        /* Button styling - Rapi dan presisi */
        .stButton {
            width: 100%;
            margin-top: 0.75rem;
        }
        
        .stButton > button {
            background: #667eea;
            color: white;
            border: none;
            border-radius: 12px;
            padding: 0.875rem 2rem;
            font-size: 0.95rem;
            font-weight: 600;
            width: 100%;
            transition: all 0.3s ease;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            line-height: 1.5;
        }
        
        .stButton > button:hover {
            background: #5568d3;
            transform: translateY(-1px);
            box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
        }
        
        .stButton > button:active {
            transform: translateY(0);
        }
        
        /* Form styling */
        .stForm {
            background: transparent;
            border: none;
            padding: 0;
            margin: 0;
            width: 100%;
        }
        
        /* Error/Success message */
        .stAlert {
            margin-top: 1rem;
            border-radius: 12px;
            width: 100%;
        }
        
        /* Card ilustrasi */
        .illustration-card {
            background: #ffffff;
            border-radius: 20px;
            padding: 3rem 2.5rem;
            box-shadow: 0 12px 40px rgba(0, 0, 0, 0.15);
            width: 100%;
            max-width: 380px;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            text-align: center;
        }
        
        /* Hide Streamlit branding */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
        </style>
    """, unsafe_allow_html=True)
    
    # Main container dengan split screen 50-50
    col_left, col_right = st.columns([1, 1])
    
    with col_left:
        # Title
        st.markdown('<h1 class="login-title">Login</h1>', unsafe_allow_html=True)
        
        # Form login
        with st.form("login_form"):
            user = st.text_input("Username", placeholder="Masukkan username Anda", key="username_input")
            pwd = st.text_input("Password", type="password", placeholder="Masukkan password Anda", key="password_input")
            
            submit = st.form_submit_button("LOGIN", use_container_width=True)
            
            if submit:
                if not user or not pwd:
                    st.error("⚠️ Username dan Password harus diisi!")
                else:
                    user_info = check_login(user, pwd)
                    if user_info:
                        st.session_state.logged_in = True
                        st.session_state.user_id = user_info['id']
                        st.session_state.username = user_info['username']
                        st.session_state.shop_id = None
                        st.success("✅ Login berhasil! Mengalihkan...")
                        st.rerun()
                    else:
                        st.error("❌ Username atau Password salah!")
    
    with col_right:
        # Bagian kanan - Gradient biru dengan ilustrasi dalam card putih - Layout horizontal
        st.markdown("""
            <div class="illustration-card">
                <div style='
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    gap: 1.5rem;
                    width: 100%;
                '>
                    <div style='
                        font-size: 4rem;
                        opacity: 0.9;
                        flex-shrink: 0;
                    '>🔐</div>
                    <h2 style='
                        font-size: 1.5rem;
                        font-weight: 700;
                        color: #1a1a1a;
                        text-align: left;
                        letter-spacing: -0.5px;
                        margin: 0;
                        line-height: 1.3;
                    '>Shopee Review Intelligence</h2>
                </div>
            </div>
        """, unsafe_allow_html=True)
