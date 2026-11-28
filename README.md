# 🛒 RekoShop — Smart Product Recommendation System

> A product catalog web application powered by Machine Learning that recommends similar products based on content-based filtering.

![Python](https://img.shields.io/badge/Python-3.11-blue?style=flat-square&logo=python)
![Flask](https://img.shields.io/badge/Flask-3.1-black?style=flat-square&logo=flask)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.8-orange?style=flat-square&logo=scikit-learn)
![SQLite](https://img.shields.io/badge/SQLite-3-blue?style=flat-square&logo=sqlite)
![HTML](https://img.shields.io/badge/HTML%2FCSS%2FJS-Vanilla-4343ef?style=flat-square)

---

## 📸 Screenshots

### Product Catalog
![Catalog Page](docs/catalog.png)

### Product Detail & Recommendations
![Detail Page](docs/detail.png)

---

## 📌 About The Project

**RekoShop** is a web-based product catalog with an integrated Machine Learning recommendation engine. When a user views a product, the system automatically suggests similar products using **Content-Based Filtering** — the same approach used by major e-commerce platforms like Amazon and Tokopedia.

This project was built as a final assignment for the Advanced Programming course (Pemrograman Lanjut) at UIN Syarif Hidayatullah Jakarta.

---

## ✨ Features

- 🗂️ **Product Catalog** — Browse 1,337 electronics products
- 🔍 **Search** — Find products by keyword
- 🏷️ **Category Filter** — Filter by product category with smart grouping
- 📄 **Pagination** — Navigate through products (20 per page)
- 🤖 **ML Recommendations** — Get 5 similar products on every product page
- 📊 **Similarity Score** — See how similar each recommended product is
- 📱 **Responsive Design** — Works on mobile, tablet, and desktop

---

## 🧠 How the ML Model Works

The recommendation system uses **Content-Based Filtering** with the following pipeline:

```
Product Text (category + description)
        ↓
TF-IDF Vectorizer       → converts text to numerical vectors
        ↓
Numeric Features        → rating, price, discount (Imputer + StandardScaler)
        ↓
Categorical Features    → main_category (OneHotEncoder)
        ↓
Feature Matrix (hstack) → combines all feature vectors
        ↓
NearestNeighbors        → finds top-5 most similar products (cosine distance)
        ↓
Recommendations
```

**Key parameters:**
| Parameter | Value | Reason |
|---|---|---|
| `max_features` | 10,000 | Top 10K most important words |
| `ngram_range` | (1, 2) | Unigram + bigram for better context |
| `metric` | cosine | Best for high-dimensional text vectors |
| `n_neighbors` | 6 | Returns 6, discards the product itself, shows 5 |

---

## 🗃️ Dataset

- **Source:** [Amazon Sales Dataset — Kaggle](https://www.kaggle.com/datasets/karkavelrajaj/amazon-sales-dataset)
- **Size:** 1,465 products (1,337 after deduplication)
- **Categories:** Electronics, Computers & Accessories, Home & Kitchen, Office Products, and more

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript (Vanilla) |
| Backend | Python, Flask |
| Database | SQLite |
| ML Library | scikit-learn, pandas, numpy, scipy |
| Model Storage | joblib |

---

## 📁 Project Structure

```
RekoShop/
├── ml/                          # Trained ML model files (.joblib)
│   ├── tfidf_vectorizer.joblib
│   ├── numeric_processor.joblib
│   ├── categorical_processor.joblib
│   ├── nn_model.joblib
│   └── feature_matrix.joblib
│
├── notebook/
│   └── amazon.ipynb             # Data cleaning, EDA & ML pipeline
│
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│
├── templates/
│   ├── index.html               # Product catalog page
│   ├── detail.html              # Product detail + recommendations
│   └── 404.html                 # Error page
│
├── app.py                       # Flask main application & routes
├── database.py                  # SQLite setup & query functions
├── recommender.py               # ML model loader & recommendation logic
├── amazon_final.csv             # Cleaned dataset
├── requirements.txt             # Python dependencies
└── README.md
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3.11+
- pip

### Installation

**1. Clone the repository**
```bash
git clone https://github.com/init-sb/RekoShop.git
cd RekoShop
```

**2. Create and activate virtual environment**
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

**4. Generate ML models**

Open `notebook/amazon.ipynb` in Google Colab or Jupyter Notebook and run all cells. Download the generated `.joblib` files and place them inside the `ml/` folder.

**5. Run the application**
```bash
python app.py
```

**6. Open in browser**
```
http://127.0.0.1:5000
```

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Product catalog page |
| GET | `/product/<id>` | Product detail + recommendations |
| GET | `/api/products` | Get all products (JSON) |
| GET | `/api/products?category=X` | Filter by category (JSON) |
| GET | `/api/recommend/<id>` | Get ML recommendations (JSON) |
| GET | `/api/categories` | Get all categories (JSON) |
| GET | `/api/search?q=keyword` | Search products (JSON) |

---

## ⚠️ Limitations

- Recommendations tend to favor products from the same brand, as brand names appear repeatedly in product descriptions. This can be improved by preprocessing to remove brand names.
- Product images are hotlinked from Amazon's CDN and may not load in all browsers due to referrer protection.
- The dataset is based on Amazon India, so prices are displayed in Indian Rupees (₹).

---

## 👤 Author

**Danish Syach Burhan**
- GitHub: [@init-sb](https://github.com/init-sb)
- LinkedIn: [Danish Syach Burhan](https://linkedin.com/in/danish-syach-burhan)

---

## 📄 License

This project is built for educational purposes as part of the Advanced Programming (Pemrograman Lanjut) final assignment at UIN Syarif Hidayatullah Jakarta.
