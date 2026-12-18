# SmartPack AI

**SmartPack AI** is an intelligent food packaging material recommendation MVP for restaurants, cloud kitchens, takeaway counters, and delivery operators. It combines **Google Gemini** multimodal food inspection with an **explainable Weighted Multi-Criteria Decision Analysis (MCDA)** engine backed by **Supabase (PostgreSQL)** and **Streamlit**.

---

## Project Structure

```text
├── app.py                     # Streamlit entry point (Analyze Food, History, About)
├── src/
│   ├── __init__.py
│   ├── config.py              # Environment loading, constants, offline fallback catalog
│   ├── db.py                  # Supabase PostgreSQL client + CRUD helpers
│   ├── vision_ai.py           # Gemini multimodal food analysis + JSON repair/retry + rationale
│   ├── recommender.py         # Transparent weighted MCDA scoring engine
│   └── ui_components.py       # Mobile-friendly cards, Altair score chart, HITL form, history
├── database/
│   ├── schema.sql             # PostgreSQL tables (materials, analyses, recommendations, feedback) + RLS
│   └── seed.sql               # 14 realistic food-service packaging materials
├── tests/
│   └── test_recommender.py    # 5 dish scenarios + hard filters + Gemini JSON parser tests
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

---

## Step-by-Step Setup

### 1. Create a Supabase Project & Run SQL
1. Sign in at [supabase.com](https://supabase.com) and create a new project.
2. Open **SQL Editor** in the Supabase dashboard.
3. Copy and run `database/schema.sql` to create the `materials`, `analyses`, `recommendations`, and `feedback` tables along with indexes and Row Level Security (RLS) MVP policies.
4. Copy and run `database/seed.sql` to insert the 14 food-service packaging materials.
5. Go to **Project Settings → API** and copy:
   - **Project URL** (`SUPABASE_URL`)
   - **anon public key** (`SUPABASE_KEY`)

> **RLS Note:** `database/schema.sql` enables Row Level Security on all 4 tables and adds simple `anon`/`authenticated` policies so the MVP works without login. For multi-tenant production, scope `analyses`, `recommendations`, and `feedback` to `auth.uid()`.

### 2. Get a Google Gemini API Key
1. Open [Google AI Studio](https://aistudio.google.com/apikey).
2. Create an API key (`GEMINI_API_KEY`).
3. Recommended model: `gemini-2.5-flash` (or `gemini-2.0-flash` / `gemini-1.5-flash` depending on current free-tier availability).

### 3. Configure `.env`
Copy `.env.example` to `.env` and fill in your credentials:

```bash
cp .env.example .env
```

```env
SUPABASE_URL=https://your-project-id.supabase.co
SUPABASE_KEY=your-supabase-anon-key
GEMINI_API_KEY=your-google-gemini-api-key
GEMINI_MODEL=gemini-2.5-flash
```

### 4. Install Dependencies
Python **3.11+** is required.

```bash
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
```

### 5. Run Tests & Launch the App
```bash
pytest -v
streamlit run app.py
```

Open the local URL printed by Streamlit (typically `http://localhost:8501`). On mobile devices on the same network, `st.camera_input` opens the phone camera directly in the browser.

---

## Demo Walkthrough
1. **Both Mode (Recommended)**: Upload or photograph a dish (e.g., *Chicken Biryani with Raita & Salan*) and add a short text note.
2. **Set Context**: Choose `hot`, `delivery`, `1.5` hours, `long` distance, `medium` budget, and toggle `Microwave-safe needed` + `Leak-proof needed`.
3. **Analyze & Verify**: Inspect Gemini's JSON attributes in the editable human-in-the-loop form, adjust any field if needed, and click **Confirm Attributes & Recommend Packaging**.
4. **Inspect Results**: Review the Top 3 material cards (suitability score, reasons, warnings, sustainability/cost ratings, FSSAI/FDA note), Gemini's explanation, and the Altair criterion breakdown bar chart.
5. **Feedback & History**: Submit a thumbs-up/down rating and open the **History** page in the sidebar to inspect persisted runs.

> **Graceful Fallback:** Even before configuring `.env`, the app boots cleanly using the built-in 14-material fallback catalog and manual attribute entry mode so you can test the recommender offline.

---

## How It Works (For Project Report)
SmartPack AI solves packaging selection in four deterministic-plus-AI stages:

1. **Multimodal Food Profiling**: A food photograph and/or text description is sent to Google Gemini with a strict JSON schema prompt. The model extracts packaging-critical food chemistry and physics attributes: dish category, component list, moisture level, oil/fat level, acidity, spiciness, and steam/condensation risk. A fence-stripping parser with automatic single-retry repair ensures reliability, and a human-in-the-loop form lets operators correct predictions before scoring.
2. **Non-Compensatory Hard Filtering**: Candidates from the PostgreSQL `materials` catalog are first checked against mandatory operational gates—microwave safety, leak-proof rating ($\ge 4/5$), hot-food heat resistance ($\ge 3/5$), and freezer safety—preventing unsafe options from winning on cost or eco score.
3. **Weighted Multi-Criteria Decision Analysis (MCDA)**: Surviving materials are scored on a normalized $0\text{–}1$ fit scale across seven criteria: `heat_resistance`, `grease_resistance`, `moisture_barrier`, `leak_proof`, `sustainability`, `cost_fit`, and `shelf_life`. Criteria weights are explicitly defined in `src/recommender.py` (with an elevated sustainability weight when `eco_friendly_priority` is enabled) and aggregated into a $0\text{–}100$ suitability score alongside plain-language reasons, warnings, and FSSAI/FDA regulatory notes.
4. **Closed-Loop Persistence**: Every analysis, top-3 recommendation, and operator feedback rating (`+1`/`-1` + comment) is saved to Supabase to support historical auditing and future supervised ranking.

### Future Improvements
- **Fine-Tuned Food-Packaging CNN**: Train a lightweight vision model (e.g., EfficientNet/MobileNet) on local restaurant dishes for sub-second edge classification of oiliness, broth viscosity, and portion geometry.
- **TOPSIS & XGBoost Ranker**: Benchmark the linear MCDA against TOPSIS (distance from ideal/anti-ideal solutions) and train a learning-to-rank XGBoost model on real operator feedback stored in Supabase.
- **IoT Thermal & Humidity Telemetry**: Stream temperature and relative humidity data from smart delivery bags to dynamically predict condensation buildup and crust sogginess.
- **Shelf-Life & Cost Simulator**: Model crispiness decay curves, moisture migration over time, and supplier volume pricing for unit-economics optimization.
