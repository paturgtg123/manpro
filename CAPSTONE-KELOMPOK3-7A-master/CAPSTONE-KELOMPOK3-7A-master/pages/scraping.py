"""
Halaman Scraping Data
"""
import streamlit as st
import time
from shopee_scraper import ShopeeScraper
from db import save_scraping_session, save_reviews, load_reviews_by_shop


def show_scraping_page():
    """Menampilkan halaman scraping"""
    st.header("📥 Ambil Data Terbaru")
    
    # Tombol Load dari Database
    col_load, _ = st.columns([1, 3])
    with col_load:
        if st.button("📥 Load Data dari Database", use_container_width=True):
            df_db = load_reviews_by_shop(st.session_state.shop_id)
            if df_db is not None and not df_db.empty:
                # Reset index mulai dari 1
                df_db.index = range(1, len(df_db) + 1)
                st.session_state.data = df_db
                st.success(f"✅ Loaded {len(df_db)} reviews dari database!")
                st.rerun()
            else:
                st.warning("Tidak ada data di database untuk shop ini.")
    
    st.divider()
    
    col_input1, col_input2 = st.columns(2)
    with col_input1:
        # Input Shop ID - Wajib Integer
        shop_id_text = st.text_input(
            "Shop ID *", 
            value="",  # Kosongkan value agar placeholder muncul
            placeholder="Masukkan ID Toko (Harus angka)",
            key="shop_id_input",
            help="Shop ID harus berupa angka integer"
        )
        
        # Validasi Shop ID
        shop_id_input = None
        if shop_id_text.strip():
            try:
                shop_id_input = int(shop_id_text.strip())
                # Simpan ke session untuk digunakan di halaman lain
                st.session_state.shop_id = shop_id_input
            except ValueError:
                st.error("❌ Shop ID harus berupa angka integer!")
                shop_id_input = None
        else:
            shop_id_input = st.session_state.get("shop_id")
        
        # Input Nama Toko - Wajib Diisi
        shop_name_input = st.text_input(
            "Nama Toko *",
            value="",
            placeholder="Masukkan Nama Toko (Wajib diisi)",
            key="shop_name_input",
            help="Nama toko wajib diisi"
        )
            
        # Pilihan Filter Rating Bintang
        rating_options = {
            "Semua Bintang": 0,
            "⭐️⭐️⭐️⭐️⭐️ (5 Bintang)": 5,
            "⭐️⭐️⭐️⭐️ (4 Bintang)": 4,
            "⭐️⭐️⭐️ (3 Bintang)": 3,
            "⭐️⭐️ (2 Bintang)": 2,
            "⭐️ (1 Bintang)": 1
        }
        selected_rating_label = st.selectbox("Filter Rating", list(rating_options.keys()))
        rating_filter = rating_options[selected_rating_label]
        
    with col_input2:
        input_mode = st.radio("Metode Input Jumlah", ["Slider", "Ketik Manual"], horizontal=True)
        if input_mode == "Slider":
            limit_input = st.slider("Jumlah Data Maksimal", 20, 500, 100)
        else:
            limit_input = st.number_input("Jumlah Data Maksimal", min_value=1, value=100, step=10)
    
    if st.button("Mulai Scraping", type="primary"):
        # Validasi Shop ID
        if not shop_id_input:
            st.error("❌ Shop ID wajib diisi dan harus berupa angka integer!")
            return
        
        # Validasi Nama Toko
        if not shop_name_input or not shop_name_input.strip():
            st.error("❌ Nama Toko wajib diisi!")
            return
        
        # Simpan nama toko ke session state
        st.session_state.shop_name = shop_name_input.strip()
        
        # Hitung estimasi waktu untuk countdown
        batch_size = 20
        estimated_batches = (limit_input // batch_size) + (1 if limit_input % batch_size > 0 else 0)
        # Estimasi: 1.5 detik per request + 1 detik delay = 2.5 detik per batch
        estimated_seconds = int(estimated_batches * 2.5)
        
        scraper = ShopeeScraper(shop_id=shop_id_input, limit=limit_input, rating_filter=rating_filter)
        status_text = st.empty()
        progress_bar = st.progress(0)
        countdown_text = st.empty()
        
        # Track waktu mulai dan countdown
        start_time = time.time()
        countdown_remaining = estimated_seconds
        
        # Callback untuk update progress dengan countdown
        def update_progress(msg):
            nonlocal countdown_remaining
            status_text.text(msg)
            
            # Extract progress dari message (format: "Mengambil data... (X/Y)")
            try:
                if "(" in msg and "/" in msg:
                    parts = msg.split("(")[1].split(")")[0].split("/")
                    if len(parts) == 2:
                        current = int(parts[0])
                        total = int(parts[1])
                        progress = min(current / total, 1.0)
                        progress_bar.progress(progress)
            except:
                pass
            
            # Update countdown timer
            elapsed = time.time() - start_time
            countdown_remaining = max(0, estimated_seconds - int(elapsed))
            
            # Format countdown
            countdown_min = countdown_remaining // 60
            countdown_sec = countdown_remaining % 60
            
            if countdown_remaining > 0:
                if countdown_min > 0:
                    countdown_str = f"⏱️ Estimasi sisa: {countdown_min:02d}:{countdown_sec:02d}"
                else:
                    countdown_str = f"⏱️ Estimasi sisa: {countdown_sec:02d} detik"
                countdown_text.info(countdown_str)
            else:
                countdown_text.empty()
        
        # Jalankan scraping dengan progress dan countdown
        df = scraper.scrape(progress_callback=update_progress)
        
        # Update progress bar final
        progress_bar.progress(1.0)
        countdown_text.empty()
        
        # Hitung waktu aktual
        elapsed_time = time.time() - start_time
        elapsed_minutes = int(elapsed_time // 60)
        elapsed_secs = int(elapsed_time % 60)
        
        if elapsed_minutes > 0:
            actual_time = f"{elapsed_minutes} menit {elapsed_secs} detik"
        else:
            actual_time = f"{elapsed_secs} detik"
        
        status_text.success(f"✅ Scraping selesai dalam {actual_time}!")
        
        if not df.empty:
            # === VALIDASI DATA ===
            # Hapus duplikat berdasarkan username dan isi review
            df.drop_duplicates(subset=['Username', 'Review'], inplace=True)
            # Hapus review kosong (just in case)
            df = df[df['Review'].str.strip() != '']
            
            # Reset index mulai dari 1
            df.index = range(1, len(df) + 1)
            
            st.session_state.data = df
            st.success(f"✅ Berhasil mengambil {len(df)} ulasan (Valid)!")
            
            # Tampilkan SEMUA data, bukan hanya .head()
            st.dataframe(
                df, 
                use_container_width=True,
                height=400  # Atur tinggi container agar bisa scroll
            )
            
            # Info tambahan
            st.info(f"📊 Total data yang berhasil di-scrape: **{len(df)}** ulasan")
            
            # Simpan ke database
            user_id = st.session_state.get("user_id")
            if user_id:
                try:
                    # Simpan shop_name jika diinput
                    shop_name_to_save = shop_name_input.strip() if shop_name_input else None
                    session_id = save_scraping_session(
                        user_id, 
                        int(shop_id_input), 
                        limit_input, 
                        status="completed",
                        shop_name=shop_name_to_save
                    )
                    if session_id:
                        save_reviews(session_id, int(shop_id_input), df)
                        st.info(f"💾 Data tersimpan ke database (Session ID: {session_id})")
                except Exception as e:
                    st.warning(f"⚠️ Gagal menyimpan ke database: {e}")
        else:
            st.error("❌ Gagal mengambil data. Cek koneksi atau Shop ID.")