# ============================================================
# DATABASE.PY — Setup SQLite & Import Data
# Project: Web Rekomendasi Produk Elektronik Berbasis ML
# ============================================================

import sqlite3
import pandas as pd
import os

# ── KONFIGURASI ───────────────────────────────────────────────
DB_PATH  = 'products.db'
CSV_PATH = 'amazon_final.csv'

# ── 1. KONEKSI & BUAT TABEL ───────────────────────────────────
def init_db():
    """
    Buat database dan tabel products.
    Kalau sudah ada → skip, tidak overwrite.
    """
    conn   = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id                  INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id          TEXT UNIQUE NOT NULL,
            product_name        TEXT NOT NULL,
            category            TEXT,
            main_category       TEXT,
            discounted_price    REAL,
            actual_price        REAL,
            discount_percentage REAL,
            rating              REAL,
            rating_count        REAL,
            about_product       TEXT,
            img_link            TEXT
        )
    ''')

    conn.commit()
    conn.close()
    print("Tabel 'products' siap ✅")


# ── 2. IMPORT DATA DARI CSV ───────────────────────────────────
def import_data():
    """
    Import data dari amazon_final.csv ke SQLite.
    Kalau data sudah ada → skip.
    """
    conn   = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Cek apakah data sudah ada
    cursor.execute('SELECT COUNT(*) FROM products')
    count = cursor.fetchone()[0]

    if count > 0:
        print(f"Data sudah ada ({count} produk) → skip import ✅")
        conn.close()
        return

    # Load CSV
    df = pd.read_csv(CSV_PATH)
    print(f"Loaded CSV: {df.shape[0]} baris")

    # Insert ke database
    inserted = 0
    skipped  = 0

    for _, row in df.iterrows():
        try:
            cursor.execute('''
                INSERT OR IGNORE INTO products (
                    product_id, product_name, category,
                    main_category, discounted_price, actual_price,
                    discount_percentage, rating, rating_count,
                    about_product, img_link
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                row['product_id'],
                row['product_name'],
                row['category'],
                row['main_category'],
                row['discounted_price']    if pd.notna(row['discounted_price'])    else None,
                row['actual_price']        if pd.notna(row['actual_price'])        else None,
                row['discount_percentage'] if pd.notna(row['discount_percentage']) else None,
                row['rating']              if pd.notna(row['rating'])              else None,
                row['rating_count']        if pd.notna(row['rating_count'])        else None,
                row['about_product'],
                row['img_link']
            ))
            inserted += 1
        except Exception as e:
            print(f"Skip row: {e}")
            skipped += 1

    conn.commit()
    conn.close()
    print(f"Import selesai → {inserted} produk masuk, {skipped} di-skip ✅")


# ── 3. QUERY FUNCTIONS ────────────────────────────────────────
def get_all_products(category=None, limit=None):
    """
    Ambil semua produk.
    Opsional filter per kategori dan limit jumlah.
    """
    conn   = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    if category:
        query  = 'SELECT * FROM products WHERE main_category = ?'
        params = (category,)
    else:
        query  = 'SELECT * FROM products'
        params = ()

    if limit:
        query += f' LIMIT {limit}'

    cursor.execute(query, params)
    rows    = cursor.fetchall()
    columns = [desc[0] for desc in cursor.description]
    conn.close()

    return [dict(zip(columns, row)) for row in rows]


def get_product_by_id(product_id):
    """
    Ambil satu produk berdasarkan product_id.
    """
    conn   = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute(
        'SELECT * FROM products WHERE product_id = ?',
        (product_id,)
    )
    row     = cursor.fetchone()
    columns = [desc[0] for desc in cursor.description]
    conn.close()

    if row:
        return dict(zip(columns, row))
    return None


def get_all_categories():
    """
    Ambil semua kategori unik.
    """
    conn   = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute(
        'SELECT DISTINCT main_category FROM products ORDER BY main_category'
    )
    rows = cursor.fetchall()
    conn.close()

    return [row[0] for row in rows]


def search_products(keyword):
    """
    Cari produk berdasarkan keyword di nama produk.
    """
    conn   = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute(
        '''SELECT * FROM products 
           WHERE product_name LIKE ? 
           LIMIT 20''',
        (f'%{keyword}%',)
    )
    rows    = cursor.fetchall()
    columns = [desc[0] for desc in cursor.description]
    conn.close()

    return [dict(zip(columns, row)) for row in rows]


def get_products_by_ids(product_ids):
    """
    Ambil beberapa produk sekaligus berdasarkan list product_id.
    Dipakai untuk tampilkan hasil rekomendasi.
    """
    conn   = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    placeholders = ','.join(['?' for _ in product_ids])
    cursor.execute(
        f'SELECT * FROM products WHERE product_id IN ({placeholders})',
        product_ids
    )
    rows    = cursor.fetchall()
    columns = [desc[0] for desc in cursor.description]
    conn.close()

    return [dict(zip(columns, row)) for row in rows]

import math

MIN_PRODUCTS_PER_CATEGORY = 10


def get_category_groups():
    """
    Pisahkan kategori jadi:
    - main  : kategori dengan produk >= 10
    - minor : kategori kecil, digabung jadi 'Lainnya'
    """
    conn   = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT main_category, COUNT(*) AS total
        FROM products
        GROUP BY main_category
        ORDER BY total DESC
    ''')
    rows = cursor.fetchall()
    conn.close()

    main  = [c for c, n in rows if n >= MIN_PRODUCTS_PER_CATEGORY]
    minor = [c for c, n in rows if n <  MIN_PRODUCTS_PER_CATEGORY]
    return main, minor


def get_products_page(category=None, keyword=None, page=1, per_page=20):
    """
    Ambil produk per halaman, dengan filter kategori & keyword.
    Return: (products, total_produk, total_halaman, halaman_aktif)
    """
    main, minor = get_category_groups()

    where, params = [], []

    if category == 'Lainnya':
        if minor:
            placeholders = ','.join('?' for _ in minor)
            where.append(f'main_category IN ({placeholders})')
            params.extend(minor)
        else:
            where.append('1 = 0')
    elif category:
        where.append('main_category = ?')
        params.append(category)

    if keyword:
        where.append('product_name LIKE ?')
        params.append(f'%{keyword}%')

    where_sql = ('WHERE ' + ' AND '.join(where)) if where else ''

    conn   = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute(f'SELECT COUNT(*) FROM products {where_sql}', params)
    total = cursor.fetchone()[0]

    total_pages = max(1, math.ceil(total / per_page))
    page        = max(1, min(page, total_pages))
    offset      = (page - 1) * per_page

    cursor.execute(
        f'SELECT * FROM products {where_sql} ORDER BY id LIMIT ? OFFSET ?',
        params + [per_page, offset]
    )
    rows    = cursor.fetchall()
    columns = [d[0] for d in cursor.description]
    conn.close()

    products = [dict(zip(columns, r)) for r in rows]
    return products, total, total_pages, page


# ── 4. JALANKAN SAAT FILE INI DIEKSEKUSI LANGSUNG ────────────
if __name__ == '__main__':
    print("Inisialisasi database...")
    init_db()
    import_data()

    # Verifikasi
    print("\n=== VERIFIKASI ===")

    products = get_all_products(limit=2)
    print(f"Sample produk:")
    for p in products:
        print(f"  {p['product_id']} → {p['product_name'][:50]}...")

    categories = get_all_categories()
    print(f"\nKategori tersedia: {categories}")

    hasil = search_products('cable')
    print(f"\nSearch 'cable': {len(hasil)} produk ditemukan")