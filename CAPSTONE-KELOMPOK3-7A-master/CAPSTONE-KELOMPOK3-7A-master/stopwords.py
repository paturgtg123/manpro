# Daftar stopwords bahasa Indonesia
# Kata-kata ini akan diabaikan dalam visualisasi WordCloud karena tidak membawa makna sentimen/topik

STOPWORDS_ID = {
    # Kata penghubung & depan
    "yang", "di", "dan", "ke", "dari", "ini", "itu", "untuk", "pada", "adalah", 
    "sebagai", "dengan", "juga", "oleh", "atau", "karena", "jika", "kalau", 
    "agar", "supaya", "ketika", "saat", "sejak", "hingga", "sampai", "seperti", 
    "bagai", "serta", "namun", "tetapi", "tapi", "sedangkan", "sementara", 
    "walaupun", "meskipun", "bahwa", "maka", "lalu", "kemudian", "jadi", 
    "sehingga", "padahal", "melainkan", "hanya", "cuma", "saja", "lagi", "pun",
    
    # Kata ganti orang
    "aku", "saya", "gue", "gw", "kamu", "anda", "lu", "lo", "dia", "mereka", 
    "kita", "kami", "kalian", "beliau", "nya", "mu", "ku",
    
    # Kata tanya
    "apa", "siapa", "kapan", "dimana", "mengapa", "kenapa", "bagaimana", "berapa",
    
    # Kata keterangan umum
    "bisa", "dapat", "akan", "telah", "sudah", "sedang", "masih", "belum", 
    "pernah", "tidak", "tak", "nggak", "gak", "ga", "bukan", "ada", "tiada",
    "banyak", "sedikit", "semua", "seluruh", "sebagian", "beberapa", "setiap",
    "tiap", "sangat", "sekali", "banget", "paling", "terlalu", "kurang", "lebih",
    "cukup", "lumayan", "agak", "hampir", "sekitar", "kira-kira", "tentang","Kualita",
    
    # Kata umum e-commerce (opsional, bisa di-comment jika ingin tetap muncul)
    "shopee", "toko", "shop", "kak", "gan", "sis", "min", "admin", "seller", 
    "penjual", "pembeli", "produk", "barang", "item", "paket", "order", "pesanan",
    "pesan", "beli", "jual", "kasih", "terima", "makasih", "terimakasih", 
    "thanks", "thank", "you", "yg", "dg", "rt", "dgn", "sdh", "aja", "kalo", 
    "udh", "dah", "nih", "tuh", "dong", "sih", "kok", "deh", "kan", "lah", 
    "punya", "bikin", "buat", "pake", "pakai", "mau", "pengen", "ingin"
}
