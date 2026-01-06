from transformers import pipeline
import re
import logging
import numpy as np
# from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

SLANG_DICT = {
    "yg": "yang", "gak": "tidak", "ga": "tidak", "bgs": "bagus",
    "sy": "saya", "bgt": "banget", "sdh": "sudah", "krn": "karena",
    "mantul": "mantap", "recomended": "rekomen", "kecewa": "buruk", "kualita": "kualitas"
}

# Lexicon sederhana (bisa diperluas sesuai data)
POS_WORDS = {"bagus", "mantap", "mantul", "suka", "puas", "cepat", "sesuai", "rekomen", "oke", "top", "nyaman", "halus", "alus", "adem"}
NEG_WORDS = {"buruk", "jelek", "parah", "rusak", "palsu", "penipu", "kecewa", "lama", "zonk", "refund", "cacat", "sobek", "luntur", "bau"}

NEGATION = {"tidak", "gak", "ga", "nggak", "bukan"}
INTENSIFIERS = {"banget", "sekali", "parah", "super", "bgt"}

STRONG_NEG_PHRASES = {"barang palsu", "tidak sesuai", "ga sesuai", "gak sesuai", "penipu", "minta refund", "uang kembali"}
STRONG_POS_PHRASES = {"sesuai deskripsi", "cepat sampai", "pengiriman cepat"}


class SentimentAnalyzer:
    def __init__(self):
        logger.info("Memuat model IndoRoBERTa Sentiment...")
        self.pipeline = pipeline(
            "sentiment-analysis",
            model="w11wo/indonesian-roberta-base-sentiment-classifier",
            tokenizer="w11wo/indonesian-roberta-base-sentiment-classifier"
        )

    def clean_text(self, text):
        if not isinstance(text, str):
            return ""
        text = text.lower()

        # normalisasi slang per kata
        words = [SLANG_DICT.get(w, w) for w in text.split()]
        text = " ".join(words)

        # buang URL
        text = re.sub(r"http\S+|www\.\S+", " ", text)

        # hapus karakter non-alfanumerik (emoji akan hilang -> bisa membuat empty)
        text = re.sub(r"[^a-z0-9\s]", " ", text)

        # rapikan spasi
        text = re.sub(r"\s+", " ", text).strip()
        return text

    def rule_score(self, text):
        """
        Skor rule-based di rentang [-1, +1]
        """
        if not text:
            return 0.0

        # phrase override kuat
        for p in STRONG_NEG_PHRASES:
            if p in text:
                return -1.0
        for p in STRONG_POS_PHRASES:
            if p in text:
                return 1.0

        tokens = text.split()
        score = 0.0
        
        # simple lexicon match
        for i, word in enumerate(tokens):
            val = 0
            if word in POS_WORDS:
                val = 1
            elif word in NEG_WORDS:
                val = -1
            
            # cek negasi di kata sebelumnya
            if i > 0 and tokens[i-1] in NEGATION:
                val *= -1
            
            score += val

        # normalize score roughly
        if score > 0: return min(score, 1.0)
        if score < 0: return max(score, -1.0)
        return 0.0

    def predict(self, text):
        clean = self.clean_text(text)
        if not clean: return "Netral", 0.0
        
        # 1. Rule-Based Check
        r_score = self.rule_score(clean)
        
        # Jika rule-based sangat yakin, gunakan itu
        if r_score == 1.0:
            return "Positif", 1.0
        if r_score == -1.0:
            return "Negatif", 1.0

        # 2. Model Prediction (IndoBERT)
        # Truncate jika terlalu panjang (batas BERT 512 token)
        bert_input = clean[:512]
        try:
            result = self.pipeline(bert_input)[0]
            label = result['label']
            score = result['score']
            
            # Mapping label model ke Bahasa Indonesia
            label_map = {"positive": "Positif", "neutral": "Netral", "negative": "Negatif"}
            sentiment = label_map.get(label, "Netral")
            
            # Hybrid Logic: Gabungkan skor rule dan model jika bertentangan atau model tidak yakin
            # (Sederhana: jika rule ada skor tapi model netral/low conf, pertimbangkan rule)
            if sentiment == "Netral" and r_score != 0:
                 if r_score > 0: return "Positif", 0.6
                 if r_score < 0: return "Negatif", 0.6
            
            return sentiment, score
        except Exception as e:
            logger.error(f"Error prediction: {e}")
            return "Netral", 0.0

    def evaluate_dataframe(self, df, text_col="Review", label_col="Label"):
        """
        Melakukan evaluasi batch pada dataframe yang memiliki label ground truth.
        """
        # Import di sini agar tidak error jika user tidak punya sklearn (lazy import)
        from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
        
        y_true = []
        y_pred = []
        
        evaluated_count = 0
        empty_count = 0
        
        print(f"Memulai evaluasi pada {len(df)} data...")
        
        for _, row in df.iterrows():
            text = row.get(text_col, "")
            true_label = row.get(label_col)
            
            if not isinstance(true_label, str):
                continue
                
            pred_label, _ = self.predict(text)
            
            # Jika teks kosong setelah cleaning, kadang dianggap netral
            # Kita catat saja
            if not self.clean_text(text):
                empty_count += 1
            
            y_true.append(true_label)
            y_pred.append(pred_label)
            evaluated_count += 1
            
            if evaluated_count % 100 == 0:
                print(f"... {evaluated_count} data diproses")

        labels = sorted(list(set(y_true) | set(y_pred)))
        
        return {
            "evaluated_samples": evaluated_count,
            "empty_count": empty_count,
            "accuracy": accuracy_score(y_true, y_pred),
            "macro_precision": precision_score(y_true, y_pred, average="macro", zero_division=0),
            "macro_recall": recall_score(y_true, y_pred, average="macro", zero_division=0),
            "macro_f1": f1_score(y_true, y_pred, average="macro", zero_division=0),
            "confusion_matrix": confusion_matrix(y_true, y_pred, labels=labels),
            "labels": labels
        }
