-- ==========================================
-- SQL SETUP DATABASE UNTUK SHOPEE DASHBOARD
-- ==========================================
-- INSTRUKSI:
-- 1. Buat database baru dengan nama 'shopee_dashboard' di phpMyAdmin/MySQL
-- 2. Pilih database 'shopee_dashboard'
-- 3. Jalankan seluruh script SQL ini di tab SQL
-- 4. Pastikan semua tabel berhasil dibuat

USE shopee_dashboard;

-- Tabel Users untuk login (8 admin)
-- Note: shop_id tidak disimpan di users karena admin bisa menganalisis toko berbeda
-- Shop ID diinput manual saat scraping
CREATE TABLE IF NOT EXISTS users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(100) NOT NULL UNIQUE,
  password VARCHAR(255) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Tabel Scraping Sessions
CREATE TABLE IF NOT EXISTS scraping_sessions (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  shop_id BIGINT NOT NULL,
  shop_name VARCHAR(255) NULL,
  limit_value INT NOT NULL,
  status VARCHAR(50) NOT NULL DEFAULT 'completed',
  started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  completed_at TIMESTAMP NULL,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  INDEX idx_user_id (user_id),
  INDEX idx_shop_id (shop_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Tabel Reviews (data utama)
CREATE TABLE IF NOT EXISTS reviews (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  scraping_session_id INT NOT NULL,
  shop_id BIGINT NOT NULL,
  username VARCHAR(255),
  rating INT,
  tanggal DATETIME,
  produk VARCHAR(255),
  review_text TEXT,
  sentiment VARCHAR(50) NULL,
  confidence_score FLOAT NULL,
  topic VARCHAR(100) NULL,
  analyzed_by_user_id INT NULL,
  analyzed_at TIMESTAMP NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (scraping_session_id) REFERENCES scraping_sessions(id) ON DELETE CASCADE,
  FOREIGN KEY (analyzed_by_user_id) REFERENCES users(id) ON DELETE SET NULL,
  INDEX idx_shop_id (shop_id),
  INDEX idx_tanggal (tanggal),
  INDEX idx_sentiment (sentiment),
  INDEX idx_analyzed_by (analyzed_by_user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Tabel Analysis History (Riwayat Analisis)
CREATE TABLE IF NOT EXISTS analysis_history (
  id INT AUTO_INCREMENT PRIMARY KEY,
  scraping_session_id INT NOT NULL,
  user_id INT NOT NULL,
  shop_id BIGINT NOT NULL,
  shop_name VARCHAR(255) NULL,
  total_reviews INT NOT NULL,
  analyzed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (scraping_session_id) REFERENCES scraping_sessions(id) ON DELETE CASCADE,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  INDEX idx_user_id (user_id),
  INDEX idx_shop_id (shop_id),
  INDEX idx_analyzed_at (analyzed_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Insert 8 admin (password: admin123 untuk semua)
-- Ganti password sesuai kebutuhan!
-- Note: Shop ID tidak disimpan di sini, admin akan input manual saat scraping
INSERT INTO users (username, password) VALUES
  ('fauzan', '223510556'),
  ('naufal', '223510800'),
  ('ferina', '223510344'),
  ('fatur', '223510705'),
  ('aldo', '223510838'),
  ('najwa', '223510649'),
  ('reza', '223510059'),
  ('taufiq', '223510100')
ON DUPLICATE KEY UPDATE username=username;

-- Verifikasi setup
SELECT 'Database setup completed!' AS status;
SELECT 'Total users created:' AS info, COUNT(*) AS count FROM users;

-- Verifikasi tabel (tanpa akses information_schema)
SELECT 'Verification:' AS info;
SHOW TABLES;
