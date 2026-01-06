"""
Halaman Riwayat Analisis
Menampilkan semua riwayat analisis yang dilakukan oleh semua admin
"""
import streamlit as st
import pandas as pd
import plotly.express as px
from db import get_analysis_history, load_reviews_by_shop_and_date
from datetime import datetime


def show_history_page():
    """Menampilkan halaman riwayat analisis"""
    st.header("📋 Riwayat Analisis")
    st.markdown("Lihat semua riwayat analisis yang telah dilakukan oleh semua admin dari semua Shop ID.")
    
    # Ambil SEMUA riwayat analisis
    df_history = get_analysis_history(shop_id=None)
    
    if df_history.empty:
        st.info("📭 Belum ada riwayat analisis. Silakan lakukan analisis terlebih dahulu di halaman Analisis.")
        return
    
    # Hitung total riwayat
    total_history = len(df_history)
    st.caption(f"📊 Total: {total_history} riwayat analisis ditemukan")
    
    # Format tanggal dan jam untuk tampilan
    if 'analyzed_at' in df_history.columns:
        df_history['Tanggal & Jam'] = pd.to_datetime(df_history['analyzed_at']).dt.strftime('%d/%m/%Y %H:%M:%S')
    
    # Format nama toko (jika kosong, tampilkan "N/A")
    if 'shop_name' in df_history.columns:
        df_history['Nama Toko'] = df_history['shop_name'].fillna('N/A')
    else:
        df_history['Nama Toko'] = 'N/A'
    
    # Styling modern untuk card riwayat dan popup
    st.markdown("""
    <style>
    /* Hide empty input fields dan space kosong */
    div[data-baseweb="input"]:has(input[value=""]) {
        display: none !important;
    }
    
    /* Hide empty containers */
    .element-container:empty {
        display: none !important;
    }
    
    /* Remove extra spacing */
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    
    /* Modern card styling dengan penjelasan yang jelas - Lebih kecil */
    .history-card {
        background: #ffffff;
        border: none;
        border-radius: 12px;
        padding: 1rem 1.25rem;
        margin-bottom: 1rem;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08), 0 1px 3px rgba(0, 0, 0, 0.05);
        position: relative;
        overflow: hidden;
    }
    
    .history-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        width: 4px;
        height: 100%;
        background: linear-gradient(180deg, #667eea 0%, #764ba2 100%);
        transition: width 0.3s ease;
    }
    
    .history-card:hover {
        box-shadow: 0 8px 24px rgba(102, 126, 234, 0.15), 0 4px 12px rgba(0, 0, 0, 0.1);
        transform: translateY(-4px);
        border: none;
    }
    
    .history-card:hover::before {
        width: 6px;
    }
    
    .history-info {
        color: #1a1a1a;
        font-size: 0.95rem;
        line-height: 1.8;
        padding-left: 0.75rem;
    }
    
    .history-info strong {
        color: #667eea;
        font-weight: 700;
        font-size: 0.9rem;
    }
    
    .history-info .value {
        color: #1a1a1a;
        font-weight: 500;
    }
    
    .history-info .separator {
        color: #d0d0d0;
        margin: 0 0.75rem;
        font-weight: 300;
    }
    
    .history-label {
        font-size: 0.85rem;
        color: #888;
        margin-bottom: 0.5rem;
        padding-left: 0.75rem;
        font-weight: 500;
    }
    
    .popup-container {
        background: #ffffff;
        border: none;
        border-radius: 20px;
        padding: 2.5rem;
        margin: 2rem 0;
        box-shadow: 0 16px 48px rgba(102, 126, 234, 0.2), 0 8px 24px rgba(0, 0, 0, 0.1);
        position: relative;
        overflow: hidden;
    }
    
    .popup-container::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 5px;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 50%, #667eea 100%);
        background-size: 200% 100%;
        animation: gradient-shift 3s ease infinite;
    }
    
    @keyframes gradient-shift {
        0%, 100% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
    }
    
    /* Hide Streamlit default input styling yang kosong */
    .stTextInput > div > div > input:empty {
        display: none;
    }
    
    /* Remove empty space from columns */
    [data-testid="column"]:empty {
        display: none;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Tidak ada filter - tampilkan semua riwayat
    df_history_filtered = df_history.copy()
    
    # Tampilkan daftar riwayat dengan card yang rapi dan penjelasan jelas
    if not df_history_filtered.empty:
        # Initialize session state
        if 'selected_history_id' not in st.session_state:
            st.session_state.selected_history_id = None
        
        st.markdown("---")
        st.markdown("### 📑 Daftar Riwayat")
        
        # Tampilkan setiap riwayat dengan card yang jelas
        for idx, row in df_history_filtered.iterrows():
            shop_id_val = row.get('shop_id', 'N/A')
            shop_name_val = row.get('Nama Toko', 'N/A')
            admin_val = row.get('username', 'N/A')
            tanggal_jam_val = row.get('Tanggal & Jam', 'N/A')
            analyzed_at_val = row.get('analyzed_at')
            history_id = row.get('id', idx)
            total_reviews = row.get('total_reviews', 0)
            
            # Buat key unik untuk setiap tombol
            button_key = f"view_detail_{history_id}"
            
            # Card riwayat sebagai pop-up box dengan semua info dalam satu kotak
            st.markdown('<div class="history-card">', unsafe_allow_html=True)
            
            # Header card dengan judul - Lebih kecil
            st.markdown(f"""
            <div style='
                background: linear-gradient(135deg, #667eea15 0%, #764ba215 100%);
                padding: 0.75rem 1rem;
                border-radius: 10px;
                margin-bottom: 0.75rem;
                border-left: 3px solid #667eea;
            '>
                <h4 style='margin: 0; color: #667eea; font-size: 0.95rem; font-weight: 700;'>
                    📊 Analisis #{history_id} - {total_reviews} review dianalisis
                </h4>
            </div>
            """, unsafe_allow_html=True)
            
            # Grid informasi dalam satu kotak - Lebih kecil
            if shop_name_val and shop_name_val != 'N/A':
                st.markdown(f"""
                <div style='
                    display: grid;
                    grid-template-columns: 1fr 1fr;
                    gap: 0.75rem;
                    padding: 0.75rem;
                    background: #f8f9fa;
                    border-radius: 8px;
                    margin-bottom: 0.75rem;
                '>
                    <div style='padding: 0.5rem 0.75rem; background: white; border-radius: 6px; box-shadow: 0 1px 3px rgba(0,0,0,0.05);'>
                        <div style='color: #667eea; font-weight: 600; font-size: 0.75rem; margin-bottom: 0.25rem;'>🛍️ Shop ID</div>
                        <div style='color: #1a1a1a; font-size: 0.9rem; font-weight: 600;'>{shop_id_val}</div>
                    </div>
                    <div style='padding: 0.5rem 0.75rem; background: white; border-radius: 6px; box-shadow: 0 1px 3px rgba(0,0,0,0.05);'>
                        <div style='color: #667eea; font-weight: 600; font-size: 0.75rem; margin-bottom: 0.25rem;'>🏪 Nama Toko</div>
                        <div style='color: #1a1a1a; font-size: 0.9rem; font-weight: 600;'>{shop_name_val}</div>
                    </div>
                    <div style='padding: 0.5rem 0.75rem; background: white; border-radius: 6px; box-shadow: 0 1px 3px rgba(0,0,0,0.05);'>
                        <div style='color: #667eea; font-weight: 600; font-size: 0.75rem; margin-bottom: 0.25rem;'>👤 Admin</div>
                        <div style='color: #1a1a1a; font-size: 0.9rem; font-weight: 600;'>{admin_val}</div>
                    </div>
                    <div style='padding: 0.5rem 0.75rem; background: white; border-radius: 6px; box-shadow: 0 1px 3px rgba(0,0,0,0.05);'>
                        <div style='color: #667eea; font-weight: 600; font-size: 0.75rem; margin-bottom: 0.25rem;'>📅 Tanggal & Jam</div>
                        <div style='color: #1a1a1a; font-size: 0.85rem; font-weight: 600;'>{tanggal_jam_val}</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div style='
                    display: grid;
                    grid-template-columns: 1fr 1fr 1fr;
                    gap: 0.75rem;
                    padding: 0.75rem;
                    background: #f8f9fa;
                    border-radius: 8px;
                    margin-bottom: 0.75rem;
                '>
                    <div style='padding: 0.5rem 0.75rem; background: white; border-radius: 6px; box-shadow: 0 1px 3px rgba(0,0,0,0.05);'>
                        <div style='color: #667eea; font-weight: 600; font-size: 0.75rem; margin-bottom: 0.25rem;'>🛍️ Shop ID</div>
                        <div style='color: #1a1a1a; font-size: 0.9rem; font-weight: 600;'>{shop_id_val}</div>
                    </div>
                    <div style='padding: 0.5rem 0.75rem; background: white; border-radius: 6px; box-shadow: 0 1px 3px rgba(0,0,0,0.05);'>
                        <div style='color: #667eea; font-weight: 600; font-size: 0.75rem; margin-bottom: 0.25rem;'>👤 Admin</div>
                        <div style='color: #1a1a1a; font-size: 0.9rem; font-weight: 600;'>{admin_val}</div>
                    </div>
                    <div style='padding: 0.5rem 0.75rem; background: white; border-radius: 6px; box-shadow: 0 1px 3px rgba(0,0,0,0.05);'>
                        <div style='color: #667eea; font-weight: 600; font-size: 0.75rem; margin-bottom: 0.25rem;'>📅 Tanggal & Jam</div>
                        <div style='color: #1a1a1a; font-size: 0.85rem; font-weight: 600;'>{tanggal_jam_val}</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            
            # Tombol Lihat Detail
            if st.button("👁️ Lihat Detail", key=button_key, use_container_width=True, type="primary"):
                st.session_state.selected_history_id = history_id
                st.session_state.selected_history_data = {
                    'shop_id': shop_id_val,
                    'shop_name': shop_name_val,
                    'admin': admin_val,
                    'tanggal': tanggal_jam_val,
                    'analyzed_at': analyzed_at_val
                }
                st.rerun()
            
            st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.info("📭 Tidak ada riwayat analisis.")
    
    # Popup/Modal untuk menampilkan detail
    if 'selected_history_data' in st.session_state and st.session_state.selected_history_data:
        selected_history_data = st.session_state.selected_history_data
        
        # Container popup dengan styling yang lebih menarik
        st.markdown('<div class="popup-container">', unsafe_allow_html=True)
        
        # Header modal dengan info popup
        col_header, col_close = st.columns([5, 1])
        with col_header:
            st.markdown("""
            <h3 style='color: #667eea; margin-bottom: 1rem; font-size: 1.5rem;'>
                📋 Detail Analisis
            </h3>
            """, unsafe_allow_html=True)
        with col_close:
            if st.button("❌ Tutup", key="close_popup", use_container_width=True):
                st.session_state.selected_history_id = None
                st.session_state.selected_history_data = None
                st.rerun()
        
        shop_id_info = selected_history_data['shop_id']
        shop_name_info = selected_history_data['shop_name']
        admin_info = selected_history_data['admin']
        tanggal_info = selected_history_data['tanggal']
        analyzed_at = selected_history_data['analyzed_at']
        
        # Info header popup dengan styling yang lebih baik
        if shop_name_info and shop_name_info != 'N/A':
            st.markdown(f"""
            <div style='
                background: linear-gradient(135deg, #667eea15 0%, #764ba215 100%);
                padding: 1rem 1.25rem;
                border-radius: 10px;
                border-left: 4px solid #667eea;
                margin-bottom: 1.5rem;
            '>
                <p style='margin: 0; color: #333; font-size: 0.95rem;'>
                    🛍️ <strong>Shop ID:</strong> {shop_id_info} &nbsp;&nbsp;|&nbsp;&nbsp;
                    🏪 <strong>Nama Toko:</strong> {shop_name_info} &nbsp;&nbsp;|&nbsp;&nbsp;
                    👤 <strong>Dianalisis oleh:</strong> {admin_info} &nbsp;&nbsp;|&nbsp;&nbsp;
                    📅 <strong>Tanggal:</strong> {tanggal_info}
                </p>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div style='
                background: linear-gradient(135deg, #667eea15 0%, #764ba215 100%);
                padding: 1rem 1.25rem;
                border-radius: 10px;
                border-left: 4px solid #667eea;
                margin-bottom: 1.5rem;
            '>
                <p style='margin: 0; color: #333; font-size: 0.95rem;'>
                    🛍️ <strong>Shop ID:</strong> {shop_id_info} &nbsp;&nbsp;|&nbsp;&nbsp;
                    👤 <strong>Dianalisis oleh:</strong> {admin_info} &nbsp;&nbsp;|&nbsp;&nbsp;
                    📅 <strong>Tanggal:</strong> {tanggal_info}
                </p>
            </div>
            """, unsafe_allow_html=True)
        
        # Ambil reviews berdasarkan shop_id dan analyzed_at
        df_reviews = load_reviews_by_shop_and_date(int(shop_id_info), analyzed_at)
        
        if not df_reviews.empty:
            # Visualisasi jika ada kolom Sentimen
            if 'Sentimen' in df_reviews.columns:
                # KPI Cards
                col_kpi1, col_kpi2, col_kpi3, col_kpi4 = st.columns(4)
                with col_kpi1:
                    st.metric("Total Review", len(df_reviews))
                with col_kpi2:
                    if 'Rating' in df_reviews.columns:
                        st.metric("Rating Rata-rata", f"{df_reviews['Rating'].mean():.2f}⭐")
                with col_kpi3:
                    pos_count = len(df_reviews[df_reviews['Sentimen']=='Positif'])
                    pos_pct = (pos_count / len(df_reviews)) * 100 if len(df_reviews) > 0 else 0
                    st.metric("Sentimen Positif", f"{pos_pct:.1f}%")
                with col_kpi4:
                    neg_count = len(df_reviews[df_reviews['Sentimen']=='Negatif'])
                    neg_pct = (neg_count / len(df_reviews)) * 100 if len(df_reviews) > 0 else 0
                    st.metric("Sentimen Negatif", f"{neg_pct:.1f}%")
                
                st.divider()
                
                # Grafik Visualisasi
                col_viz1, col_viz2 = st.columns(2)
                
                with col_viz1:
                    st.markdown("#### 📊 Distribusi Sentimen")
                    fig_pie = px.pie(
                        df_reviews, 
                        names='Sentimen', 
                        color='Sentimen', 
                        color_discrete_map={'Positif':'#28a745', 'Netral':'#6c757d', 'Negatif':'#dc3545'}
                    )
                    st.plotly_chart(fig_pie, use_container_width=True)
                
                with col_viz2:
                    st.markdown("#### 📈 Distribusi Rating")
                    if 'Rating' in df_reviews.columns:
                        rating_counts = df_reviews['Rating'].value_counts().sort_index().reset_index()
                        rating_counts.columns = ['Rating', 'Jumlah']
                        fig_bar = px.bar(
                            rating_counts, 
                            x='Rating', 
                            y='Jumlah',
                            color='Rating',
                            color_continuous_scale='Blues'
                        )
                        st.plotly_chart(fig_bar, use_container_width=True)
                
                # Analisis Topik
                if 'Topik' in df_reviews.columns:
                    st.divider()
                    st.markdown("#### 🏷️ Analisis Topik")
                    col_topic1, col_topic2 = st.columns(2)
                    
                    with col_topic1:
                        # Topik secara umum
                        topic_counts = df_reviews['Topik'].value_counts().reset_index()
                        topic_counts.columns = ['Topik', 'Jumlah']
                        fig_topic = px.bar(
                            topic_counts, 
                            x='Topik', 
                            y='Jumlah',
                            color='Jumlah',
                            color_continuous_scale='Viridis'
                        )
                        st.plotly_chart(fig_topic, use_container_width=True)
                    
                    with col_topic2:
                        # Topik untuk review negatif
                        df_neg = df_reviews[df_reviews['Sentimen'] == 'Negatif']
                        if not df_neg.empty:
                            neg_topic_counts = df_neg['Topik'].value_counts().reset_index()
                            neg_topic_counts.columns = ['Topik', 'Jumlah']
                            fig_neg_topic = px.bar(
                                neg_topic_counts, 
                                x='Topik', 
                                y='Jumlah',
                                color='Jumlah',
                                color_continuous_scale='Reds',
                                title="Topik Keluhan Pelanggan"
                            )
                            st.plotly_chart(fig_neg_topic, use_container_width=True)
                        else:
                            st.info("✅ Tidak ada ulasan negatif.")
                
                # Tabel Data
                st.divider()
                st.markdown("#### 📋 Data Review")
                display_review_cols = ['Review', 'Sentimen', 'Topik', 'Rating']
                available_cols = [col for col in display_review_cols if col in df_reviews.columns]
                
                if available_cols:
                    st.dataframe(
                        df_reviews[available_cols],
                        use_container_width=True,
                        hide_index=True
                    )
                    
                    # Download button
                    csv = df_reviews.to_csv(index=False).encode('utf-8')
                    st.download_button(
                        "📥 Download Data Analisis (CSV)",
                        csv,
                        f"analisis_shop_{shop_id_info}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        "text/csv"
                    )
                else:
                    st.dataframe(df_reviews, use_container_width=True, hide_index=True)
            else:
                st.dataframe(df_reviews, use_container_width=True, hide_index=True)
        else:
            st.warning("⚠️ Tidak ada data review untuk analisis ini.")
        
        # Tutup container popup
        st.markdown('</div>', unsafe_allow_html=True)
