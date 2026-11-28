# ============================================================
# RECOMMENDER.PY — Logic ML Rekomendasi Produk
# Project: Web Rekomendasi Produk Elektronik Berbasis ML
# ============================================================

import joblib
import pandas as pd
import numpy as np
from scipy.sparse import hstack, csr_matrix

# ── 1. LOAD SEMUA MODEL — SEKALI SAAT FLASK START ────────────
print("Loading ML models...")

try:
    tfidf_vectorizer      = joblib.load('ml/tfidf_vectorizer.joblib')
    numeric_processor     = joblib.load('ml/numeric_processor.joblib')
    categorical_processor = joblib.load('ml/categorical_processor.joblib')
    nn_model              = joblib.load('ml/nn_model.joblib')
    feature_matrix        = joblib.load('ml/feature_matrix.joblib')
    df_products           = pd.read_csv('amazon_final.csv')

    print(f"Models loaded ✅ ({len(df_products)} produk)")

except FileNotFoundError as e:
    print(f"Error loading model: {e}")
    print("Pastikan folder ml/ dan amazon_final.csv ada di direktori yang benar.")
    raise


# ── 2. FUNGSI BANTU — BUAT VEKTOR SATU PRODUK ────────────────
def build_product_vector(product_row):
    """
    Ubah satu baris produk (dict/Series) menjadi 
    vektor fitur yang siap dipakai NearestNeighbors.
    
    Proses:
    1. Gabungkan teks → TF-IDF
    2. Fitur numerik  → Imputer + Scaler
    3. Kategori       → OHE
    4. Gabungkan semua jadi satu vektor
    """

    # Teks
    combined_text = (
        str(product_row.get('category', '')) + ' ' +
        str(product_row.get('about_product', ''))
    )
    text_vector = tfidf_vectorizer.transform([combined_text])

    # Numerik
    numeric_data = [[
        product_row.get('rating', np.nan),
        product_row.get('discounted_price', np.nan),
        product_row.get('actual_price', np.nan),
        product_row.get('discount_percentage', np.nan),
        product_row.get('rating_count', np.nan),
    ]]
    numeric_vector = numeric_processor.transform(numeric_data)
    numeric_sparse = csr_matrix(numeric_vector)

    # Kategorikal
    cat_data = [[product_row.get('main_category', '')]]
    cat_vector = categorical_processor.transform(cat_data)

    # Gabungkan
    full_vector = hstack([text_vector, numeric_sparse, cat_vector])

    return full_vector


# ── 3. FUNGSI UTAMA — GET REKOMENDASI ─────────────────────────
def get_recommendations(product_id, n=5):
    """
    Ambil n produk yang paling mirip dengan product_id.

    Input  : product_id (string)
    Output : list of dict berisi data produk rekomendasi
             + similarity_score
             atau [] kalau tidak ditemukan
    """

    # Cari produk di dataframe
    matches = df_products[df_products['product_id'] == product_id]

    if matches.empty:
        print(f"Product ID '{product_id}' tidak ditemukan.")
        return []

    idx = matches.index[0]

    # Ambil vektor produk dari feature_matrix
    product_vector = feature_matrix[idx]

    # Cari tetangga terdekat
    # n+1 karena produk itu sendiri ikut terhitung
    distances, indices = nn_model.kneighbors(
        product_vector,
        n_neighbors=n + 1
    )

    # Buang produk itu sendiri (selalu index 0)
    rec_indices   = indices[0][1:]
    rec_distances = distances[0][1:]

    # Susun hasil rekomendasi
    results = []
    for idx, dist in zip(rec_indices, rec_distances):
        row = df_products.iloc[idx]
        results.append({
    'product_id':          str(row['product_id']),
    'product_name':        str(row['product_name']),
    'main_category':       str(row['main_category']),
    'discounted_price':    float(row['discounted_price'])    if pd.notna(row['discounted_price'])    else None,
    'actual_price':        float(row['actual_price'])        if pd.notna(row['actual_price'])        else None,
    'discount_percentage': float(row['discount_percentage']) if pd.notna(row['discount_percentage']) else None,
    'rating':              float(row['rating'])              if pd.notna(row['rating'])              else None,
    'rating_count':        int(row['rating_count'])          if pd.notna(row['rating_count'])        else None,
    'img_link':            str(row['img_link']),
    'similarity_score':    float(round(1 - dist, 4))
})

    return results


# ── 4. FUNGSI BANTU — FORMAT ANGKA ───────────────────────────
def format_price(price):
    """
    Format harga ke string rupee India.
    Contoh: 1299.0 → '₹1,299'
    """
    if pd.isna(price):
        return 'N/A'
    return f'₹{int(price):,}'


def format_rating_count(count):
    """
    Format jumlah review.
    Contoh: 24269.0 → '24,269 reviews'
    """
    if pd.isna(count):
        return 'N/A'
    return f'{int(count):,} reviews'


# ── 5. TEST SAAT FILE INI DIJALANKAN LANGSUNG ─────────────────
if __name__ == '__main__':
    print("\n============ TEST REKOMENDASI ============")

    test_id   = df_products['product_id'].iloc[0]
    test_name = df_products['product_name'].iloc[0]

    print(f"Produk : {test_name[:60]}...")
    print(f"ID     : {test_id}")
    print()

    hasil = get_recommendations(test_id, n=5)

    if hasil:
        print("Rekomendasi:")
        for i, r in enumerate(hasil, 1):
            print(f"{i}. {r['product_name'][:55]}...")
            print(f"   Harga     : {format_price(r['discounted_price'])}")
            print(f"   Rating    : {r['rating']}")
            print(f"   Similarity: {r['similarity_score']}")
            print()
    else:
        print("Tidak ada rekomendasi ditemukan.")