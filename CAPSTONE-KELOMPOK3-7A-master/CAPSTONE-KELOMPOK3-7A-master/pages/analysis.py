"""
Halaman Analisis Sentimen & Topik
"""
import streamlit as st
import pandas as pd
from sentiment_analyzer import SentimentAnalyzer
from klasifikasi_topik import TopicClassifier
from db import load_reviews_by_shop, get_latest_session_id, update_reviews_analysis, save_analysis_history


@st.cache_resource
def get_analyzer():
    """Load analyzer dengan cache"""
    return SentimentAnalyzer()


@st.cache_resource
def get_classifier():
    """Load classifier dengan cache"""
    return TopicClassifier()


def show_analysis_page():
    """Menampilkan halaman analisis"""
    st.header("🧠 Analisis Sentimen & Topik")
    
    # Coba load dari database jika data kosong
    if st.session_state.data is None:
        df_db = load_reviews_by_shop(st.session_state.shop_id)
        if df_db is not None and not df_db.empty:
            st.session_state.data = df_db
            st.info(f"📥 Loaded {len(df_db)} reviews dari database")
        else:
            st.warning("⚠️ Silakan ambil data dulu di halaman Scraping")
            return
    
    df = st.session_state.data
    col_act1, col_act2 = st.columns(2)
    
    with col_act1:
        st.metric("Data Tersedia", f"{len(df)} baris")
    
    # Tombol Jalankan Analisis
    if st.button("Jalankan Analisis AI", type="primary"):
        analyzer = get_analyzer()
        classifier = get_classifier()
        
        # Progress bar
        bar = st.progress(0)
        status = st.empty()
        
        sentiments = []
        scores = []
        
        # Loop analisis sentimen
        total = len(df)
        for i, text in enumerate(df['Review']):
            s, sc = analyzer.predict(text)
            sentiments.append(s)
            scores.append(sc)
            bar.progress((i + 1) / total)
            status.text(f"Menganalisis review ke-{i+1}...")
        
        df['Sentimen'] = sentiments
        df['Confidence'] = scores
        
        # Klasifikasi Topik
        status.text("Mengklasifikasikan topik...")
        df = classifier.process_dataframe(df, col_review='Review')
        
        st.session_state.data = df
        status.text("Selesai!")
        bar.empty()
        st.success("Analisis Selesai!")
        
        # Update database dengan hasil analisis
        user_id = st.session_state.get("user_id")
        shop_id = st.session_state.get("shop_id")
        if user_id and shop_id:
            session_id = get_latest_session_id(user_id, shop_id)
            if session_id:
                # Update reviews dengan hasil analisis dan info admin
                if update_reviews_analysis(session_id, df, user_id):
                    # Simpan ke riwayat analisis
                    total_reviews = len(df)
                    history_id = save_analysis_history(session_id, user_id, shop_id, total_reviews)
                    if history_id:
                        st.success(f"💾 Hasil analisis tersimpan ke database! (Riwayat ID: {history_id})")
                        # Lanjut ke halaman visualisasi
                        st.session_state.current_page = 3
                        st.info("📊 Menuju ke halaman Visualisasi...")
                        st.rerun()
                    else:
                        st.info("💾 Hasil analisis tersimpan ke database!")
                        # Lanjut ke halaman visualisasi
                        st.session_state.current_page = 3
                        st.rerun()
            else:
                st.warning("⚠️ Session tidak ditemukan di database")
    
    # Tampilkan Hasil jika sudah ada kolom Sentimen
    if 'Sentimen' in df.columns:
        st.subheader("📊 Hasil Analisis")
        st.dataframe(df)
        
        # Download Buttons
        csv = df.to_csv(index=False).encode('utf-8')
        st.download_button("📥 Download CSV", csv, "hasil_analisis.csv", "text/csv")

