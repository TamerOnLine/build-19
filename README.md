# 🧩 **TamerOnLine Resume Builder**
### AI-Enhanced Resume System built with FastAPI, Streamlit, and ReportLab

> 🧠 Build, customize, and export stunning resumes with intelligent PDF generation and modular design.

---

## 🚀 Overview
**TamerOnLine Resume Builder** is a modern, AI-enhanced platform for creating professional resumes (CVs).  
It unifies **Streamlit**, **FastAPI**, and **ReportLab** into a single cohesive system capable of:

- 🎨 **Interactive UI** for live editing  
- ⚙️ **FastAPI backend** for data processing & PDF generation  
- 🧾 **ReportLab engine** for pixel-perfect multilingual printing  
- 💾 **PostgreSQL/SQLite** for persistent user data  
- 🧠 **AI-driven formatting** and multilingual support (English, Arabic, German)

---

## 🧩 System Architecture
```mermaid
graph TD
    ST[🖥️ Streamlit UI — Frontend Editor]
    API[⚙️ FastAPI — REST Backend]
    PDF[📦 ReportLab Engine — PDF Builder]
    DB[(🗄️ Database — PostgreSQL / SQLite)]
    ST -->|POST JSON| API
    API --> PDF
    API --> DB
    PDF -->|PDF bytes| API
    API -->|Response| ST
```

> 💡 *Streamlit talks to humans, FastAPI talks to machines — together they form a complete ecosystem.*

---

## 🧱 Project Structure

```
build-19/
├── api/                 # FastAPI backend (core business logic)
│   ├── main.py          # App entry point
│   ├── errors.py        # Unified error handler
│   ├── models/          # Pydantic data models (Profile, Contact, etc.)
│   ├── routes/          # REST endpoints (/profiles, /generate-form-simple)
│   ├── pdf_utils/       # ReportLab PDF engine and rendering blocks
│   ├── schemas/         # JSON schemas and validators
│   ├── templates/       # HTML templates (index.html)
│   └── static/          # Service worker & manifest (PWA)
│
├── st_app/              # Streamlit frontend (interactive resume editor)
│   ├── app.py           # Streamlit entry point
│   ├── ui/              # Tabs (Summary, Skills, Projects, etc.)
│   ├── core/            # API client, schema, I/O helpers
│   ├── config/          # UI defaults (placeholders, max lengths)
│   └── widgets/         # Custom widgets (alerts, PDF preview)
│
├── layouts/             # Layouts (two-column, pro, three-column)
├── themes/              # Visual themes (aqua-card, modern-dark, pro-clean)
├── profiles/            # Saved user profiles (JSON)
├── tools/               # Development and maintenance scripts
├── tests/               # Pytest suite (API, PDF, E2E)
└── .github/workflows/   # CI/CD pipelines (tests, docs, PDF smoke tests)
```

---

## 🧠 Core Components

### 1️⃣ **FastAPI Backend (`api/`)**
Handles:
- PDF generation (`/api/generate-form-simple`)
- Profile save/load APIs (`/api/profiles`)
- Metadata & layout/theme info
- Centralized error system with trace IDs (`api/errors.py`)

**Highlights**
- Structured validation via `pydantic` models.
- Automatic static mounting for `/profiles`.
- Unified exception system returning JSON error objects.

---

### 2️⃣ **PDF Engine (`api/pdf_utils/`)**
The modular ReportLab rendering engine.  
Each **block** is a self-contained drawing unit (header, skills, avatar, etc.):

| Block | Description |
|--------|--------------|
| `header_name` | Draws name and title |
| `contact_info` | Contact info with icons |
| `key_skills` | Lists or grid of skills |
| `languages` | Renders spoken languages |
| `projects` | Project cards with titles & URLs |
| `education` | Academic & professional training |
| `avatar_circle` | Circular photo |
| `decor_curve` | Decorative top shape |
| `header_bar` | Top header stripe with title |

**Additional Utilities**
- `fonts.py` → registers multilingual fonts (DejaVu, Amiri, NotoNaskhArabic)
- `themes.py` → defines color palettes and typography
- `layout_engine.py` → maps layout JSON into ReportLab frames

---

### 3️⃣ **Streamlit Frontend (`st_app/`)**
Interactive user interface with tabbed editing:

| Tab | Purpose |
|-----|----------|
| Summary | Write your personal statement |
| Skills | Add or reorder skills |
| Contact | Fill email, phone, GitHub, LinkedIn |
| Projects | Add and manage projects |
| Education | Add schools or courses |
| Headshot | Upload or remove photo |

**Extras**
- Realtime PDF preview.
- Load/save profile JSONs.
- Integrates directly with FastAPI via `api_client.py`.

---

### 4️⃣ **Database Layer**
- Supports **SQLite** for local storage and **PostgreSQL** for production.
- Profiles are stored under `/profiles/<username>/profile.json`.
- Planned ORM migration using **SQLAlchemy + Alembic**.

---

### 5️⃣ **Testing and CI/CD**
Located in `.github/workflows/` and `tests/`.

| Workflow | Purpose |
|-----------|----------|
| `ci-tests.yml` | Unit testing (multi-OS, multi-Python) |
| `ci-blocks.yml` | Smoke test each PDF block |
| `ci-e2e.yml` | Full pipeline: input → view → save → fetch → print |
| `docs.yml` | Build & deploy documentation to GitHub Pages |

Test coverage uses:
```bash
coverage run -m pytest -q -m "input or save or fetch or view or print"
coverage xml
```

---

### 6️⃣ **Tools (`tools/`)**
Helper scripts to automate and debug:
- `api_generate_from_profile.py` → generate PDFs from saved profiles.
- `direct_build_from_profile.py` → standalone PDF builder.
- `migrate_layouts.py` → auto-upgrade layout JSONs.
- `streamlit_app_full_pdf.py` → one-shot combined UI + backend runner.

---

## 🧩 Example API Request

```bash
POST /api/generate-form-simple
Content-Type: application/json

{
  "theme_name": "aqua-card",
  "profile": {
    "header": {"name": "Tamer Hamad Faour", "title": "Software Developer"},
    "contact": {"email": "tamer@example.com"},
    "skills": ["FastAPI", "PostgreSQL", "ReportLab"],
    "languages": ["Arabic", "English", "German"]
  }
}
```

➡️ **Response:** Binary PDF bytes (`application/pdf`)

---

## ⚙️ Installation & Local Run

```bash
# 1. Clone
git clone https://github.com/TamerOnLine/resume-builder.git
cd resume-builder

# 2. Virtual environment
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements/requirements.full.txt

# 4. Run FastAPI backend
uvicorn api.main:app --reload --port 8000

# 5. Run Streamlit UI
streamlit run st_app/app.py
```

- Backend Docs → [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)  
- Frontend UI → [http://localhost:8501](http://localhost:8501)

---

## ☁️ Deployment Options

| Type | Platform | Description |
|------|-----------|-------------|
| 💻 Local | FastAPI + Streamlit | Full-stack development |
| 🌐 Cloud (UI Only) | Streamlit Cloud | Host the interactive UI only |
| ⚙️ Cloud (Full Stack) | Render / Railway | Deploy API + UI together |
| 🧭 Reverse Proxy | Nginx / Traefik | Route `/` → UI, `/api` → FastAPI |

---

## 🧾 License
MIT License © 2025 — [TamerOnLine](https://github.com/TamerOnLine)

---

## 👤 **Author — Tamer Hamad Faour**
**Software Developer & AI Tool Builder**  
Focused on **FastAPI • Streamlit • PostgreSQL • ReportLab**

🌐 [Website](https://tameronline.com) │ [GitHub](https://github.com/TamerOnLine) │ [LinkedIn](https://linkedin.com/in/tameronline)
