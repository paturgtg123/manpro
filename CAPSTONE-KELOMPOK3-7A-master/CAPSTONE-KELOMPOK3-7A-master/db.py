import mysql.connector
from mysql.connector import Error
import streamlit as st


def get_connection():
    """
    Membuat koneksi ke MySQL menggunakan konfigurasi di st.secrets["mysql"].
    Contoh di .streamlit/secrets.toml:

    [mysql]
    host = "localhost"
    port = 3306
    database = "shopee_dashboard"
    user = "root"
    password = "password_anda"
    """
    cfg = st.secrets["mysql"]
    return mysql.connector.connect(
        host=cfg["host"],
        port=cfg.get("port", 3306),
        database=cfg["database"],
        user=cfg["user"],
        password=cfg["password"],
    )


def get_user(username: str, password: str):
    """
    Mengambil data user berdasarkan username & password.
    Password di sini masih plain text (sesuai kebutuhan demo).
    Untuk production, sebaiknya gunakan password hash (bcrypt/argon2).
    Note: shop_id tidak disimpan di users, admin input manual saat scraping.
    """
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        query = """
            SELECT id, username
            FROM users
            WHERE username = %s AND password = %s
            LIMIT 1
        """
        cursor.execute(query, (username, password))
        row = cursor.fetchone()
        cursor.close()
        conn.close()
        return row
    except Error as e:
        # Untuk debugging di UI Streamlit
        st.error(f"Database error (get_user): {e}")
        return None


def save_scraping_session(user_id: int, shop_id: int, limit_value: int, status: str, shop_name: str = None):
    """
    Menyimpan informasi sesi scraping.
    Mengembalikan scraping_session_id yang baru dibuat.
    """
    try:
        conn = get_connection()
        cursor = conn.cursor()
        query = """
            INSERT INTO scraping_sessions (user_id, shop_id, shop_name, limit_value, status)
            VALUES (%s, %s, %s, %s, %s)
        """
        cursor.execute(query, (user_id, shop_id, shop_name, limit_value, status))
        conn.commit()
        scraping_session_id = cursor.lastrowid
        cursor.close()
        conn.close()
        return scraping_session_id
    except Error as e:
        st.error(f"Database error (save_scraping_session): {e}")
        return None


def save_reviews(scraping_session_id: int, shop_id: int, df):
    """
    Menyimpan hasil scraping + analisis (kalau sudah ada kolom Sentimen/Topik) ke tabel reviews.
    DataFrame diharapkan punya kolom:
      - Username, Rating, Tanggal, Produk, Review
      - optional: Sentimen, Confidence, Topik
    """
    if df is None or df.empty:
        return

    try:
        conn = get_connection()
        cursor = conn.cursor()
        query = """
            INSERT INTO reviews (
                scraping_session_id,
                shop_id,
                username,
                rating,
                tanggal,
                produk,
                review_text,
                sentiment,
                confidence_score,
                topic
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        rows = []
        for _, row in df.iterrows():
            rows.append(
                (
                    scraping_session_id,
                    shop_id,
                    row.get("Username"),
                    row.get("Rating"),
                    row.get("Tanggal"),
                    row.get("Produk"),
                    row.get("Review"),
                    row.get("Sentimen") if "Sentimen" in df.columns else None,
                    row.get("Confidence") if "Confidence" in df.columns else None,
                    row.get("Topik") if "Topik" in df.columns else None,
                )
            )

        cursor.executemany(query, rows)
        conn.commit()
        cursor.close()
        conn.close()
    except Error as e:
        st.error(f"Database error (save_reviews): {e}")


def get_latest_session_id(user_id: int, shop_id: int):
    """
    Mengambil ID session terakhir untuk user dan shop tertentu.
    """
    try:
        conn = get_connection()
        cursor = conn.cursor()
        query = """
            SELECT id FROM scraping_sessions 
            WHERE user_id = %s AND shop_id = %s 
            ORDER BY started_at DESC LIMIT 1
        """
        cursor.execute(query, (user_id, shop_id))
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        return result[0] if result else None
    except Error as e:
        st.error(f"Database error (get_latest_session_id): {e}")
        return None


def load_reviews_by_shop(shop_id: int):
    """
    Mengambil semua review untuk shop_id tertentu dari database
    dan mengembalikannya sebagai pandas DataFrame.
    """
    import pandas as pd

    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        query = """
            SELECT
                username AS Username,
                rating AS Rating,
                tanggal AS Tanggal,
                produk AS Produk,
                review_text AS Review,
                sentiment AS Sentimen,
                confidence_score AS Confidence,
                topic AS Topik
            FROM reviews
            WHERE shop_id = %s
            ORDER BY tanggal DESC
        """
        cursor.execute(query, (shop_id,))
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        if not rows:
            return pd.DataFrame()
        return pd.DataFrame(rows)
    except Error as e:
        st.error(f"Database error (load_reviews_by_shop): {e}")
        return None


def update_reviews_analysis(session_id: int, df, user_id: int):
    """
    Update kolom sentiment, confidence_score, topic, analyzed_by_user_id, dan analyzed_at
    untuk reviews yang sudah ada di database berdasarkan session_id.
    """
    if df is None or df.empty:
        return False
    
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        updated_count = 0
        for _, row in df.iterrows():
            cursor.execute("""
                UPDATE reviews 
                SET sentiment = %s, 
                    confidence_score = %s, 
                    topic = %s,
                    analyzed_by_user_id = %s,
                    analyzed_at = NOW()
                WHERE scraping_session_id = %s 
                AND review_text = %s
                LIMIT 1
            """, (
                row.get('Sentimen'),
                row.get('Confidence'),
                row.get('Topik'),
                user_id,
                session_id,
                row.get('Review')
            ))
            if cursor.rowcount > 0:
                updated_count += 1
        
        conn.commit()
        cursor.close()
        conn.close()
        return updated_count > 0
    except Error as e:
        st.error(f"Database error (update_reviews_analysis): {e}")
        return False


def save_analysis_history(session_id: int, user_id: int, shop_id: int, total_reviews: int, shop_name: str = None):
    """
    Menyimpan riwayat analisis ke tabel analysis_history.
    Jika shop_name tidak diberikan, ambil dari scraping_sessions.
    """
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # Jika shop_name tidak diberikan, ambil dari scraping_sessions
        if shop_name is None:
            cursor.execute("SELECT shop_name FROM scraping_sessions WHERE id = %s", (session_id,))
            result = cursor.fetchone()
            if result:
                shop_name = result[0]
        
        query = """
            INSERT INTO analysis_history (scraping_session_id, user_id, shop_id, shop_name, total_reviews)
            VALUES (%s, %s, %s, %s, %s)
        """
        cursor.execute(query, (session_id, user_id, shop_id, shop_name, total_reviews))
        conn.commit()
        history_id = cursor.lastrowid
        cursor.close()
        conn.close()
        return history_id
    except Error as e:
        st.error(f"Database error (save_analysis_history): {e}")
        return None


def get_analysis_history(shop_id: int = None):
    """
    Mengambil semua riwayat analisis.
    Jika shop_id diberikan, filter berdasarkan shop_id.
    Mengembalikan list dictionary dengan info: id, session_id, user_id, username, shop_id, total_reviews, analyzed_at
    """
    import pandas as pd
    
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        
        if shop_id:
            query = """
                SELECT 
                    ah.id,
                    ah.scraping_session_id,
                    ah.user_id,
                    u.username,
                    ah.shop_id,
                    ah.shop_name,
                    ah.total_reviews,
                    ah.analyzed_at
                FROM analysis_history ah
                JOIN users u ON ah.user_id = u.id
                WHERE ah.shop_id = %s
                ORDER BY ah.analyzed_at DESC
            """
            cursor.execute(query, (shop_id,))
        else:
            query = """
                SELECT 
                    ah.id,
                    ah.scraping_session_id,
                    ah.user_id,
                    u.username,
                    ah.shop_id,
                    ah.shop_name,
                    ah.total_reviews,
                    ah.analyzed_at
                FROM analysis_history ah
                JOIN users u ON ah.user_id = u.id
                ORDER BY ah.analyzed_at DESC
            """
            cursor.execute(query)
        
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        
        if not rows:
            return pd.DataFrame()
        return pd.DataFrame(rows)
    except Error as e:
        st.error(f"Database error (get_analysis_history): {e}")
        return pd.DataFrame()


def get_username_by_id(user_id: int):
    """
    Mengambil username berdasarkan user_id.
    """
    try:
        conn = get_connection()
        cursor = conn.cursor()
        query = "SELECT username FROM users WHERE id = %s LIMIT 1"
        cursor.execute(query, (user_id,))
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        return result[0] if result else None
    except Error as e:
        st.error(f"Database error (get_username_by_id): {e}")
        return None


def load_reviews_by_shop_and_date(shop_id: int, analyzed_at):
    """
    Mengambil semua review untuk shop_id tertentu yang dianalisis pada tanggal tertentu.
    Menggunakan analyzed_at dengan range waktu untuk mendapatkan semua reviews dalam batch analisis yang sama.
    """
    import pandas as pd
    from datetime import timedelta

    try:
        # Konversi ke int Python native
        shop_id = int(shop_id)
        
        # Parse analyzed_at
        if isinstance(analyzed_at, str):
            analyzed_dt = pd.to_datetime(analyzed_at)
        elif hasattr(analyzed_at, 'to_pydatetime'):
            analyzed_dt = analyzed_at.to_pydatetime()
        else:
            analyzed_dt = analyzed_at
        
        # Ambil reviews yang dianalisis dalam range 10 menit (untuk menangkap semua reviews dalam batch yang sama)
        time_start = analyzed_dt - timedelta(minutes=10)
        time_end = analyzed_dt + timedelta(minutes=10)
        
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        query = """
            SELECT
                r.username AS Username,
                r.rating AS Rating,
                r.tanggal AS Tanggal,
                r.produk AS Produk,
                r.review_text AS Review,
                r.sentiment AS Sentimen,
                r.confidence_score AS Confidence,
                r.topic AS Topik,
                r.analyzed_by_user_id,
                u.username AS AnalyzedBy,
                r.analyzed_at
            FROM reviews r
            LEFT JOIN users u ON r.analyzed_by_user_id = u.id
            WHERE r.shop_id = %s 
            AND r.analyzed_at >= %s 
            AND r.analyzed_at <= %s
            ORDER BY r.tanggal DESC
        """
        cursor.execute(query, (shop_id, time_start, time_end))
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        if not rows:
            return pd.DataFrame()
        return pd.DataFrame(rows)
    except Error as e:
        st.error(f"Database error (load_reviews_by_shop_and_date): {e}")
        return pd.DataFrame()


def load_reviews_with_analyzer_info(shop_id: int, session_id: int = None):
    """
    Mengambil semua review untuk shop_id tertentu beserta info admin yang menganalisis.
    Jika session_id diberikan, filter berdasarkan session_id.
    """
    import pandas as pd

    try:
        # Konversi ke int Python native untuk kompatibilitas MySQL
        shop_id = int(shop_id)
        if session_id is not None:
            session_id = int(session_id)
        
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        
        if session_id:
            query = """
                SELECT
                    r.scraping_session_id,
                    r.username AS Username,
                    r.rating AS Rating,
                    r.tanggal AS Tanggal,
                    r.produk AS Produk,
                    r.review_text AS Review,
                    r.sentiment AS Sentimen,
                    r.confidence_score AS Confidence,
                    r.topic AS Topik,
                    r.analyzed_by_user_id,
                    u.username AS AnalyzedBy,
                    r.analyzed_at
                FROM reviews r
                LEFT JOIN users u ON r.analyzed_by_user_id = u.id
                WHERE r.shop_id = %s AND r.scraping_session_id = %s
                ORDER BY r.tanggal DESC
            """
            cursor.execute(query, (shop_id, session_id))
        else:
            query = """
                SELECT
                    r.scraping_session_id,
                    r.username AS Username,
                    r.rating AS Rating,
                    r.tanggal AS Tanggal,
                    r.produk AS Produk,
                    r.review_text AS Review,
                    r.sentiment AS Sentimen,
                    r.confidence_score AS Confidence,
                    r.topic AS Topik,
                    r.analyzed_by_user_id,
                    u.username AS AnalyzedBy,
                    r.analyzed_at
                FROM reviews r
                LEFT JOIN users u ON r.analyzed_by_user_id = u.id
                WHERE r.shop_id = %s
                ORDER BY r.tanggal DESC
            """
            cursor.execute(query, (shop_id,))
        
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        if not rows:
            return pd.DataFrame()
        return pd.DataFrame(rows)
    except Error as e:
        st.error(f"Database error (load_reviews_with_analyzer_info): {e}")
        return None


