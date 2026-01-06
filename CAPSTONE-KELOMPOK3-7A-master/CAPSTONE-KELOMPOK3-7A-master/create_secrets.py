"""
Script helper untuk membuat file secrets.toml
Jalankan: py create_secrets.py
"""
import os
from pathlib import Path

def create_secrets_file():
    # Path ke folder .streamlit di home user
    home = Path.home()
    streamlit_dir = home / ".streamlit"
    secrets_file = streamlit_dir / "secrets.toml"
    
    # Buat folder jika belum ada
    streamlit_dir.mkdir(exist_ok=True)
    
    # Jika file sudah ada, tanya dulu
    if secrets_file.exists():
        print(f"⚠️  File sudah ada: {secrets_file}")
        response = input("Overwrite? (y/n): ").lower()
        if response != 'y':
            print("❌ Dibatalkan.")
            return
    
    # Input konfigurasi
    print("\n" + "="*50)
    print("🔧 Setup MySQL Configuration untuk Streamlit")
    print("="*50)
    
    host = input("\nMySQL Host [localhost]: ").strip() or "localhost"
    port = input("MySQL Port [3306]: ").strip() or "3306"
    database = input("Database Name [shopee_dashboard]: ").strip() or "shopee_dashboard"
    user = input("MySQL User [root]: ").strip() or "root"
    
    print("\n⚠️  PENTING: Masukkan password MySQL Anda!")
    print("   (Jika pakai XAMPP/WAMP, biasanya kosong atau 'root')")
    password = input("MySQL Password: ").strip()
    
    # Buat isi file
    content = f"""[mysql]
host = "{host}"
port = {port}
database = "{database}"
user = "{user}"
password = "{password}"
"""
    
    # Tulis file
    try:
        secrets_file.write_text(content, encoding='utf-8')
        print(f"\n✅ File berhasil dibuat: {secrets_file}")
        print("\n📋 Konfigurasi yang disimpan:")
        print(content)
        print("\n🚀 Sekarang jalankan: py -m streamlit run app.py")
    except Exception as e:
        print(f"\n❌ Error: {e}")

if __name__ == "__main__":
    create_secrets_file()

