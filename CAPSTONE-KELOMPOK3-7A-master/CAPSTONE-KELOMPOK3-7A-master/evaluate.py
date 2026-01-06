import sys
import pandas as pd
from sentiment_analyzer import SentimentAnalyzer
# from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix

def rating_to_label(r):
    try:
        r = float(r)
    except:
        return None
    if r >= 4:
        return "Positif"
    if r == 3:
        return "Netral"
    if r <= 2:
        return "Negatif"
    return None

def main():
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python evaluate.py <path_csv> [text_col] [label_col]")
        print("Contoh (pakai label asli):")
        print("  python evaluate.py exports/hasil_analisis_xxx.csv Review Label")
        print("Contoh (pakai proxy rating, label_col dikosongkan):")
        print("  python evaluate.py exports/scrape_raw_xxx.csv Review - Rating")
        return

    path = sys.argv[1]
    text_col = sys.argv[2] if len(sys.argv) > 2 else "Review"
    label_col = sys.argv[3] if len(sys.argv) > 3 else "Label"
    rating_col = sys.argv[4] if len(sys.argv) > 4 else None  # opsional

    try:
        df = pd.read_csv(path)
    except Exception as e:
        print(f"Gagal membaca file CSV: {e}")
        return

    if text_col not in df.columns:
        raise ValueError(f"Kolom teks '{text_col}' tidak ditemukan. Kolom tersedia: {list(df.columns)}")

    # Mode A: label asli ada
    if label_col != "-" and label_col in df.columns:
        analyzer = SentimentAnalyzer()
        metrics = analyzer.evaluate_dataframe(df, text_col=text_col, label_col=label_col)

        print("=== HASIL EVALUASI (LABEL ASLI) ===")
        print(f"File              : {path}")
        print(f"Samples dievaluasi: {metrics['evaluated_samples']}")
        print(f"Empty inputs      : {metrics['empty_count']}")
        print(f"Accuracy          : {metrics['accuracy']:.4f}")
        print(f"Macro Precision   : {metrics['macro_precision']:.4f}")
        print(f"Macro Recall      : {metrics['macro_recall']:.4f}")
        print(f"Macro F1          : {metrics['macro_f1']:.4f}")

        labels = metrics["labels"]
        cm_df = pd.DataFrame(metrics["confusion_matrix"], index=labels, columns=labels)
        print("\n=== CONFUSION MATRIX (True x Pred) ===")
        print(cm_df)
        return

    # Mode B: pakai proxy rating
    if rating_col is None:
        rating_col = "Rating"

    if rating_col not in df.columns:
        raise ValueError(
            f"Kolom label '{label_col}' tidak ada, dan kolom rating '{rating_col}' juga tidak ditemukan.\n"
            f"Kolom tersedia: {list(df.columns)}\n"
            "Jika ingin pakai proxy rating, jalankan: python evaluate.py <csv> Review - Rating"
        )

    df = df.copy()
    df["Label"] = df[rating_col].apply(rating_to_label)
    df = df.dropna(subset=["Label"])

    analyzer = SentimentAnalyzer()
    metrics = analyzer.evaluate_dataframe(df, text_col=text_col, label_col="Label")

    print("=== HASIL EVALUASI (PROXY DARI RATING) ===")
    print(f"File              : {path}")
    print(f"Samples dievaluasi: {metrics['evaluated_samples']}")
    print(f"Empty inputs      : {metrics['empty_count']}")
    print(f"Accuracy          : {metrics['accuracy']:.4f}")
    print(f"Macro Precision   : {metrics['macro_precision']:.4f}")
    print(f"Macro Recall      : {metrics['macro_recall']:.4f}")
    print(f"Macro F1          : {metrics['macro_f1']:.4f}")

    labels = metrics["labels"]
    cm_df = pd.DataFrame(metrics["confusion_matrix"], index=labels, columns=labels)
    print("\n=== CONFUSION MATRIX (True x Pred) ===")
    print(cm_df)

if __name__ == "__main__":
    main()
