# 🏛️ Namma Chennai E-Sevai Hub
> A citizen-centric e-governance transparency portal for Chennai, Tamil Nadu

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?logo=fastapi)
![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?logo=docker)
![License](https://img.shields.io/badge/License-MIT-green)

## 🌟 Features
- 🔍 Category-based service discovery (Health, Farming, Education, etc.)
- 🖱️ Anonymous click tracking for service popularity analytics
- 📝 Citizen feedback reporting with issue categorization
- 🔐 Admin dashboard with live analytics (password-protected)
- 🌐 Full English ↔ Tamil language toggle
- 📱 Mobile-responsive UI with TailwindCSS
- 🐳 Docker-ready for one-command deployment

## 🚀 Quick Start (Local)
```bash
# 1. Clone & setup
git clone <your-repo>
cd namma_chennai_hub
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt

# 2. Seed database
python seed.py

# 3. Run server
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# 4. Open in browser
Citizen Portal: http://localhost:8000
Admin Dashboard: http://localhost:8000/admin (password: chennai2024)

# Build image
docker build -t chennai-hub .

# Run container (with persistent database)
docker run -p 8000:8000 -v ${PWD}/namma_chennai_hub.db:/app/namma_chennai_hub.db chennai-hub

namma_chennai_hub/
├── main.py          # FastAPI app + REST endpoints
├── database.py      # SQLAlchemy config
├── models.py        # ORM models (Service, ClickLog, Feedback)
├── seed.py          # Sample Chennai/TN services
├── requirements.txt # Python dependencies
├── Dockerfile       # Production container config
├── .dockerignore    # Docker exclude rules
└── static/
    ├── index.html   # Citizen frontend (i18n + PWA)
    └── admin.html   # Admin analytics dashboard