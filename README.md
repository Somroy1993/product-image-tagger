[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://your-streamlit-url)

# TagFlow AI — Automated Product Attribute Extraction

A Streamlit app that uses a vision LLM (Gemma 3 27B via NVIDIA NIM by default) to automatically extract product attributes from images. Perfect for e-commerce platforms, inventory management, and product catalog enrichment.

## Features

- 🏷️ **Multi-Domain Support**: Fashion, Electronics, Furniture, Food, Generic
- 🔍 **AI Vision Analysis**: Gemma 3 27B (NVIDIA NIM) multimodal attribute extraction
- 📊 **Structured Output**: Category, colors, materials, style tags, and more
- 📸 **Batch Processing**: Upload multiple images at once
- 📥 **CSV Export**: Download extracted attributes
- 🛒 **Shopify Format**: Copy results in pipe-delimited format for bulk import
- 🛡️ **Email Gate**: NeonDB integration for lead tracking
- 🚀 **REST API**: Ship as FastAPI endpoint

## Tech Stack

![Python](https://img.shields.io/badge/Python-3.9+-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-red)
![NVIDIA NIM](https://img.shields.io/badge/NVIDIA%20NIM-Gemma%203-76B900)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-teal)

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `NEON_DATABASE_URL` | Yes | PostgreSQL connection string |
| `SMTP_HOST` | Yes | SMTP server (default: smtp.gmail.com) |
| `SMTP_PORT` | Yes | SMTP port (default: 587) |
| `SMTP_USER` | Yes | SMTP username/email |
| `SMTP_PASS` | Yes | SMTP password or app password |
| `NOTIFY_EMAIL` | Yes | Email to send lead notifications |
| `NVIDIA_API_KEY` | Yes | NVIDIA NIM API key (free credits at https://build.nvidia.com) |
| `NVIDIA_VISION_MODEL` | No | Default `google/gemma-3-27b-it` |

## Local Setup

1. **Clone the repo**
   ```bash
   git clone <repo-url>
   cd product-image-tagger
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment**
   ```bash
   cp .env.example .env
   # Edit .env with your credentials
   ```

5. **Run Streamlit app**
   ```bash
   streamlit run app.py
   ```

## Deploy to Streamlit Cloud

1. Push this repo to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io) → **New app**.
3. Pick the repo, branch `main`, main file path `app.py`.
4. Under **Advanced settings → Secrets**, paste the contents of your local `.streamlit/secrets.toml` (see `.streamlit/secrets.toml.example` for schema). At minimum:
   ```toml
   NEON_DATABASE_URL = "postgresql://user:pass@host/db?sslmode=require"
   SMTP_HOST = "smtp.gmail.com"
   SMTP_PORT = "587"
   SMTP_USER = "you@gmail.com"
   SMTP_PASS = "your-16-char-app-password"
   NOTIFY_EMAIL = "you@gmail.com"
   NVIDIA_API_KEY = "nvapi-..."
   NVIDIA_VISION_MODEL = "google/gemma-3-27b-it"
   ```
5. Click **Deploy**. First build takes ~3 min.

Get a free NVIDIA NIM API key at [build.nvidia.com](https://build.nvidia.com) (no credit card required).

## Running as FastAPI

```bash
uvicorn src.api:app --reload
```

Visit `http://localhost:8000/docs` for interactive API docs.

## API Endpoints

### POST `/api/extract-attributes`
Extract attributes from product image.

**Request:**
- File upload (multipart/form-data)
- `domain`: Product domain (default: "Generic")

**Response:**
```json
{
  "category": "T-Shirt",
  "subcategory": "Casual Wear",
  "primary_color": "Blue",
  "secondary_colors": "White",
  "material": "Cotton",
  "style_tags": "Modern, Casual",
  "description": "...",
  "seo_keywords": "...",
  "filename": "product.jpg",
  "domain": "Fashion"
}
```

## Usage Limits

- Max images per session: 10
- Max file size: 5 MB
- Supported formats: JPG, PNG, WebP

## Supported Domains

- **Fashion**: Clothing, footwear, accessories
- **Electronics**: Gadgets, devices, tech products
- **Furniture**: Home furnishings, decor
- **Food**: Packaged food, beverages
- **Generic**: Any product category

## Hire Me

Looking for custom AI solutions? Visit my portfolio at **[somroy1993.github.io](https://somroy1993.github.io)**

---

Built by Somnath Roy · This is a free demo with usage limits.
