"""
Halaman Visualisasi Data
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import matplotlib.pyplot as plt
import io
from wordcloud import WordCloud
from db import load_reviews_by_shop
from stopwords import STOPWORDS_ID


def show_visualization_page():
    """Menampilkan halaman visualisasi"""
    st.header("📊 Visualisasi Data")
    
    # Coba load dari database jika data kosong
    if st.session_state.data is None:
        df_db = load_reviews_by_shop(st.session_state.shop_id)
        if df_db is not None and not df_db.empty:
            st.session_state.data = df_db
    
    if st.session_state.data is None or 'Sentimen' not in st.session_state.data.columns:
        st.info("⚠️ Lakukan Scraping dan Analisis terlebih dahulu.")
        st.markdown("""
        **Langkah-langkah:**
        1. Buka halaman **Scraping** untuk mengambil data
        2. Buka halaman **Analisis** untuk menjalankan analisis AI
        3. Kembali ke halaman ini untuk melihat visualisasi
        """)
        
        # Tombol untuk ke halaman Scraping
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("📥 Pergi ke Halaman Scraping", type="primary", use_container_width=True):
                st.session_state.current_page = "Scraping"
                st.rerun()
    else:
        df = st.session_state.data
        
        # KPI Cards
        st.subheader("📈 Key Performance Indicators")
        c1, c2, c3 = st.columns(3)
        c1.metric("Total Review", len(df))
        c2.metric("Rating Rata-rata", f"{df['Rating'].mean():.2f}⭐")
        pos_pct = (len(df[df['Sentimen']=='Positif']) / len(df)) * 100
        c3.metric("Sentimen Positif", f"{pos_pct:.1f}%")
        
        st.divider()
        
        # Grafik 1 & 2
        st.subheader("📊 Grafik Analisis")
        g1, g2 = st.columns(2)
        
        with g1:
            st.markdown("#### Distribusi Sentimen")
            fig_pie = px.pie(
                df, 
                names='Sentimen', 
                color='Sentimen', 
                color_discrete_map={'Positif':'green', 'Netral':'grey', 'Negatif':'red'}
            )
            st.plotly_chart(fig_pie, use_container_width=True)
            
        with g2:
            st.markdown("#### Analisis Topik Masalah")
            # Filter hanya yang negatif/netral untuk melihat masalah
            df_neg = df[df['Sentimen'] != 'Positif']
            if not df_neg.empty:
                counts = df_neg['Topik'].value_counts().reset_index()
                counts.columns = ['Topik', 'Jumlah']
                fig_bar = px.bar(
                    counts, 
                    x='Topik', 
                    y='Jumlah', 
                    color='Topik', 
                    title="Topik Keluhan Pelanggan"
                )
                st.plotly_chart(fig_bar, use_container_width=True)
            else:
                st.info("✅ Tidak ada ulasan negatif untuk dianalisis topiknya.")

        # WordCloud
        st.divider()
        st.subheader("☁️ Word Cloud")
        text_all = " ".join(df['Review'].astype(str))
        
        wc = WordCloud(
            width=800, 
            height=300, 
            background_color='white',
            stopwords=STOPWORDS_ID,
            min_word_length=3  # Abaikan kata <= 2 huruf
        ).generate(text_all)
        
        # Create figure explicitly
        fig, ax = plt.subplots(figsize=(10, 5))
        ax.imshow(wc, interpolation='bilinear')
        ax.axis('off')
        
        st.pyplot(fig)
        
        # Download Button
        buf = io.BytesIO()
        fig.savefig(buf, format="png", bbox_inches='tight')
        buf.seek(0)
        
        st.download_button(
            label="⬇️ Download WordCloud (PNG)",
            data=buf,
            file_name="wordcloud.png",
            mime="image/png"
        )
        
        st.divider()
        
        # Tombol kembali ke awal
        col_btn, _ = st.columns([1, 3])
        with col_btn:
            if st.button("🔄 Kembali ke Awal", type="primary", use_container_width=True):
                # Reset ke halaman awal (input shop_id)
                st.session_state.data = None
                st.session_state.shop_id = None
                st.session_state.current_page = 1
                st.rerun()