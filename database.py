# ============================================================
# DATABASE.PY — Versi Vercel (tanpa SQLite, pakai CSV)
# ============================================================

import pandas as pd
import math

CSV_PATH = 'amazon_final.csv'
MIN_PRODUCTS_PER_CATEGORY = 10

# ── LOAD DATA SEKALI SAAT STARTUP ────────────────────────────
print("Loading data dari CSV...")
df = pd.read_csv(CSV_PATH)
print(f"Data loaded: {len(df)} produk ✅")


# ── HELPER — DataFrame ke list of dict ───────────────────────
def df_to_list(dataframe):
    return dataframe.where(pd.notna(dataframe), None).to_dict(orient='records')


# ── QUERY FUNCTIONS ───────────────────────────────────────────

def get_all_products(category=None, limit=None):
    result = df.copy()
    if category:
        result = result[result['main_category'] == category]
    if limit:
        result = result.head(limit)
    return df_to_list(result)


def get_product_by_id(product_id):
    result = df[df['product_id'] == product_id]
    if result.empty:
        return None
    return df_to_list(result)[0]


def get_all_categories():
    return sorted(df['main_category'].dropna().unique().tolist())


def search_products(keyword):
    mask   = df['product_name'].str.contains(keyword, case=False, na=False)
    result = df[mask].head(20)
    return df_to_list(result)


def get_products_by_ids(product_ids):
    result = df[df['product_id'].isin(product_ids)]
    return df_to_list(result)


def get_category_groups():
    counts = df['main_category'].value_counts()
    main   = counts[counts >= MIN_PRODUCTS_PER_CATEGORY].index.tolist()
    minor  = counts[counts <  MIN_PRODUCTS_PER_CATEGORY].index.tolist()
    return main, minor


def get_products_page(category=None, keyword=None, page=1, per_page=20):
    result = df.copy()

    main, minor = get_category_groups()

    if category == 'Lainnya':
        if minor:
            result = result[result['main_category'].isin(minor)]
        else:
            result = result.iloc[0:0]
    elif category:
        result = result[result['main_category'] == category]

    if keyword:
        mask   = result['product_name'].str.contains(keyword, case=False, na=False)
        result = result[mask]

    total       = len(result)
    total_pages = max(1, math.ceil(total / per_page))
    page        = max(1, min(page, total_pages))
    offset      = (page - 1) * per_page

    paged = result.iloc[offset:offset + per_page]
    return df_to_list(paged), total, total_pages, page


# ── FUNGSI INI TIDAK DIPERLUKAN LAGI —
# init_db() dan import_data() diganti dengan load CSV di atas
def init_db(): pass
def import_data(): pass