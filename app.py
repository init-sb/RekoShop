# ============================================================
# APP.PY — Flask Utama
# Project: Web Rekomendasi Produk Elektronik Berbasis ML
# ============================================================

from flask import Flask, render_template, jsonify, request, abort
from database import (
    init_db,
    import_data,
    get_all_products,
    get_product_by_id,
    get_all_categories,
    search_products,
    get_products_by_ids,
    get_category_groups,
    get_products_page
)
from recommender import (
    get_recommendations,
    format_price,
    format_rating_count
)

# ── 1. INISIALISASI FLASK ─────────────────────────────────────
app = Flask(__name__)

# ── 2. SETUP DATABASE SAAT FLASK START ───────────────────────
with app.app_context():
    init_db()
    import_data()

# ── 3. KONFIGURASI ────────────────────────────────────────────
PER_PAGE = 20

CATEGORY_LABELS = {
    'Electronics':           'Elektronik',
    'Computers&Accessories': 'Komputer & Aksesori',
    'Home&Kitchen':          'Rumah & Dapur',
    'OfficeProducts':        'Alat Kantor',
    'Lainnya':               'Lainnya',
}


# ── 4. FUNGSI BANTU ───────────────────────────────────────────
def build_page_numbers(current, total, window=2):
    """
    Hasilkan daftar nomor halaman dengan None sebagai '...'
    Contoh: [1, None, 4, 5, 6, None, 67]
    """
    pages, last = [], None
    for p in range(1, total + 1):
        if p == 1 or p == total or abs(p - current) <= window:
            if last is not None and p - last > 1:
                pages.append(None)
            pages.append(p)
            last = p
    return pages


def build_tabs():
    """
    Bangun daftar tab kategori.
    Kategori < 10 produk digabung jadi 'Lainnya'.
    """
    main, minor = get_category_groups()
    tabs = [{'value': c, 'label': CATEGORY_LABELS.get(c, c)} for c in main]
    if minor:
        tabs.append({'value': 'Lainnya', 'label': 'Lainnya'})
    return tabs


# ── 5. ROUTES — HALAMAN ───────────────────────────────────────

# Halaman utama — katalog produk
@app.route('/')
def index():
    category = request.args.get('category', '').strip() or None
    keyword  = request.args.get('q', '').strip() or None
    page     = request.args.get('page', 1, type=int)

    products, total, total_pages, page = get_products_page(
        category=category,
        keyword=keyword,
        page=page,
        per_page=PER_PAGE
    )

    for p in products:
        p['discounted_price_fmt'] = format_price(p['discounted_price'])
        p['actual_price_fmt']     = format_price(p['actual_price'])
        p['rating_count_fmt']     = format_rating_count(p['rating_count'])

    return render_template(
        'index.html',
        products=products,
        total=total,
        page=page,
        total_pages=total_pages,
        page_numbers=build_page_numbers(page, total_pages),
        tabs=build_tabs(),
        active_category=category,
        keyword=keyword
    )


# Halaman detail produk + rekomendasi ML
@app.route('/product/<product_id>')
def product_detail(product_id):
    product = get_product_by_id(product_id)

    if not product:
        abort(404)

    # Format harga produk
    product['discounted_price_fmt'] = format_price(product['discounted_price'])
    product['actual_price_fmt']     = format_price(product['actual_price'])
    product['rating_count_fmt']     = format_rating_count(product['rating_count'])

    # Ambil rekomendasi dari ML
    recommendations = get_recommendations(product_id, n=5)

    # Format harga di tiap rekomendasi
    for r in recommendations:
        r['discounted_price_fmt'] = format_price(r['discounted_price'])
        r['actual_price_fmt']     = format_price(r['actual_price'])
        r['rating_count_fmt']     = format_rating_count(r['rating_count'])

    return render_template(
        'detail.html',
        product=product,
        recommendations=recommendations,
        tabs=build_tabs()
    )


# ── 6. ROUTES — API (JSON) ────────────────────────────────────

# API: ambil semua produk
# Opsional: /api/products?category=Electronics
@app.route('/api/products')
def api_products():
    category = request.args.get('category', None)
    products = get_all_products(category=category)
    return jsonify({
        'status': 'ok',
        'count':  len(products),
        'data':   products
    })


# API: ambil satu produk berdasarkan product_id
@app.route('/api/products/<product_id>')
def api_product_detail(product_id):
    product = get_product_by_id(product_id)

    if not product:
        return jsonify({
            'status':  'error',
            'message': f'Produk {product_id} tidak ditemukan'
        }), 404

    return jsonify({
        'status': 'ok',
        'data':   product
    })


# API: rekomendasi produk
@app.route('/api/recommend/<product_id>')
def api_recommend(product_id):
    recommendations = get_recommendations(product_id, n=5)

    if not recommendations:
        return jsonify({
            'status':  'error',
            'message': f'Rekomendasi untuk {product_id} tidak ditemukan'
        }), 404

    return jsonify({
        'status': 'ok',
        'count':  len(recommendations),
        'data':   recommendations
    })


# API: semua kategori
@app.route('/api/categories')
def api_categories():
    categories = get_all_categories()
    return jsonify({
        'status': 'ok',
        'data':   categories
    })


# API: search produk
# Contoh: /api/search?q=cable
@app.route('/api/search')
def api_search():
    keyword = request.args.get('q', '').strip()

    if not keyword:
        return jsonify({
            'status':  'error',
            'message': 'Parameter q tidak boleh kosong'
        }), 400

    results = search_products(keyword)
    return jsonify({
        'status': 'ok',
        'count':  len(results),
        'data':   results
    })


# ── 7. ERROR HANDLER ──────────────────────────────────────────
@app.errorhandler(404)
def not_found(e):
    return render_template('404.html', tabs=build_tabs()), 404


# ── 8. JALANKAN FLASK ─────────────────────────────────────────
if __name__ == '__main__':
    app.run(debug=True)