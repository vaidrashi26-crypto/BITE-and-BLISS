<div align="center">

# 🍽️ BITE&BLISS
### *Smart Pantry-to-Plate AI Recipe Generator & Nutrition Planner*

[![ReactJS](https://img.shields.io/badge/Frontend-ReactJS-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://react.dev/)
[![Django](https://img.shields.io/badge/Backend-Django-092E20?style=for-the-badge&logo=django&logoColor=white)](https://www.djangoproject.com/)
[![MongoDB](https://img.shields.io/badge/Database-MongoDB-47A248?style=for-the-badge&logo=mongodb&logoColor=white)](https://www.mongodb.com/)
[![Python](https://img.shields.io/badge/AI%2FML-Python-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)

*Turning everyday pantry ingredients into personalized, nutritious meals — zero guesswork, less food waste.*

[Explore Features](#-features) · [Tech Stack](#-tech-stack) · [Getting Started](#-getting-started) · [Roadmap](#-roadmap) · [Creator](#-meet-the-creator)

</div>

---

## 🌟 About The Project

**BITE&BLISS** is an AI-powered nutrition and meal-planning web application built as a second-year B.Tech Computer Science and Engineering mini-project at **Galgotias College of Engineering and Technology (GCET)**.

Instead of scrolling endlessly through generic recipe sites only to realize you're missing half the ingredients, BITE&BLISS flips the script: **start with what you already have**, and let NLP and Computer Vision handle the rest.

---

## ✨ Features

* 🥕 **Pantry-to-Plate Recipe Generation** — Input the ingredients sitting in your kitchen and instantly get tailored, step-by-step recipes.
* 📸 **Smart Ingredient Recognition (Computer Vision)** — Snap or upload a photo of your pantry items so the app identifies them for you automatically.
* 💬 **Conversational Search (NLP)** — Ask in plain language (e.g., *"quick high-protein vegetarian dinner under 20 minutes"*) and get smart, filtered results.
* 📅 **Personalized Meal Planning** — Build structured daily or weekly meal plans matched to your dietary preferences and nutrition goals.
* 📱 **Responsive & Clean UI** — Smooth, mobile-friendly ReactJS interface built for quick browsing while cooking.

---

## 🛠️ Tech Stack

| Layer | Technologies |
| :--- | :--- |
| 🎨 **Frontend** | ReactJS, HTML5, CSS3, JavaScript |
| ⚙️ **Backend** | Python, Django |
| 🗄️ **Database** | MongoDB |
| 🧠 **AI / ML** | Natural Language Processing (NLP), Computer Vision |

---

## 📂 Project Structure

```text
bite-and-bliss/
├── frontend/          # ReactJS UI components, pages & API services
├── backend/           # Django backend (REST APIs, views & DB integration)
├── ml_models/         # NLP & Computer Vision pipelines / utilities
├── .env.example       # Environment variable template
├── requirements.txt   # Python dependencies
└── README.md
---

## 🌟 Architectural Highlights

1. **Django REST Framework (DRF):** Modular domain architecture separated into 7 micro-apps (`authentication`, `profiles`, `pantry`, `vision`, `recipes`, `assistant`, `tracking`).
2. **MongoDB Database Layer:** Document-oriented schema powered by `pymongo` with thread-safe connection pooling, automated index creation (`email`, `user_id`, text indices on `recipes`), and a graceful in-memory fallback adapter for offline development.
3. **Deterministic Safety Watchdog:** Intercepts LLM culinary prompts to protect users from severe allergies (e.g., Tree Nuts, Dairy, Gluten) by blocking hazardous substitutions and providing culinary alternatives (e.g. Sunflower Butter instead of Almond Butter).
4. **VisionScan Computer Vision Pipeline:** Multipart and Base64 optical ingredient recognition endpoint returning confidence-scored candidate chips.
5. **Zero-Waste Pantry Matching Engine:** Mathematically evaluates pantry assets, ranks recipes prioritizing expiring produce, and dynamically scales portions and macros.

---

## 📂 Project Architecture

backend/
├── Dockerfile                   # Python 3.11 container definition
├── docker-compose.yml           # Django API + MongoDB 7.0 + Mongo Express Admin
├── requirements.txt             # Django 5, DRF, PyMongo, Pillow, etc.
├── .env                         # Local environment configuration
├── manage.py                    # Django management CLI
├── run_backend.bat              # One-click Windows starter script
├── bite_bliss_backend/
│   ├── settings.py              # DRF, CORS, MongoDB, and app configurations
│   ├── database.py              # PyMongo connection pooling, indexing & recipe seeding
│   ├── security.py              # PBKDF2 password hashing & HMAC-SHA256 JWT auth
│   └── urls.py                  # API gateway router
└── apps/
    ├── authentication/          # Register, Login, Guest sandbox, /me
    ├── profiles/                # 9-Step health questionnaire, BMR & macro calculation
    ├── pantry/                  # Smart pantry CRUD, expiry priority flags, taxonomy
    ├── vision/                  # VisionScan camera/photo ingredient recognition
    ├── recipes/                 # AI recommendation, pantry matching, serving scaler
    ├── assistant/               # Bliss AI culinary co-pilot & allergy safety interception
    └── tracking/                # Meal journal, "I Cooked This", daily macro progress HUD
```

---
# 🚀 Getting Started

Follow the collapsible steps below to run BITE&BLISS locally on your machine.

📋 Prerequisites:

Make sure you have the following installed:

Node.js (v18+ recommended) & npm

Python (3.10+)

MongoDB (local instance or a MongoDB Atlas connection string)

## 🚀 Quick Start Guide

### Option A: 1-Click Launch with Docker (Recommended)
You can run the entire backend and MongoDB database with one single command:
```bash
docker-compose up --build
```
* **Django REST API:** `http://localhost:8000`
* **Mongo Express Database UI:** `http://localhost:8081`
* **MongoDB Port:** `localhost:27017`

### Option B: Local Python Virtual Environment
1. Ensure Python 3.10+ is installed on your machine.
2. In this directory, run:
```bash
python -m venv venv
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

pip install -r requirements.txt
python manage.py runserver 0.0.0.0:8000
```
*(Note: If MongoDB is not running locally, the system automatically falls back to its built-in in-memory document store so the server never crashes).*

---

## 📡 API Endpoints Reference

### 1. Authentication (`/api/auth/`)
| Method | Endpoint | Description | Auth Required |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/auth/register/` | Register user with email & password | No |
| `POST` | `/api/auth/login/` | Authenticate & retrieve JWT token | No |
| `POST` | `/api/auth/guest/` | Create instant guest session & sandbox pantry | No |
| `GET` | `/api/auth/me/` | Current user & profile info | Yes (Bearer JWT) |

### 2. Health Profiles & Nutrition Math (`/api/profile/`)
| Method | Endpoint | Description | Auth Required |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/profile/` | Fetch user's active health profile | Yes |
| `PUT` | `/api/profile/` | Update 9-step questionnaire & auto-calc macros | Yes |
| `POST` | `/api/profile/calculate-macros/` | Standalone Mifflin-St Jeor macro calculator | No |

### 3. Smart Pantry (`/api/pantry/`)
| Method | Endpoint | Description | Auth Required |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/pantry/` | List active kitchen inventory | Yes |
| `POST` | `/api/pantry/` | Add single or batch ingredients | Yes |
| `DELETE`| `/api/pantry/items/<id>/` | Remove an ingredient by ID | Yes |
| `DELETE`| `/api/pantry/clear/` | Clear entire pantry | Yes |
| `GET` | `/api/pantry/categories/` | Taxonomy suggestions & common staples | Yes |

### 4. VisionScan Optical Scanner (`/api/vision/`)
| Method | Endpoint | Description | Auth Required |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/vision/scan/` | Upload fridge photo (multipart or base64) | Yes |

### 5. Recipe Recommendation Engine (`/api/recipes/`)
| Method | Endpoint | Description | Auth Required |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/recipes/generate/` | Synthesize recipes matching pantry assets | Yes |
| `GET` | `/api/recipes/<id>/` | Fetch full recipe details & instructions | Yes |
| `POST` | `/api/recipes/<id>/scale/`| Dynamically scale servings (1-12) & macros | Yes |

### 6. Bliss AI Co-Pilot (`/api/assistant/`)
| Method | Endpoint | Description | Auth Required |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/assistant/chat/` | Context-aware chat with allergy interception | Yes |

### 7. Nutrition Tracking (`/api/tracking/`)
| Method | Endpoint | Description | Auth Required |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/tracking/log/` | Log cooked meal ("I Cooked This") | Yes |
| `GET` | `/api/tracking/today/` | Fetch daily macro progress vs targets | Yes |

---

## 🛡️ Safety Watchdog Example

When a user with a **Tree Nut Allergy** asks:
```json
POST /api/assistant/chat/
{
  "recipe_id": "salmon-quinoa-greens",
  "message": "Can I use almond butter in the sauce?"
}
```

The Safety Watchdog intercepts and returns:
```json
{
  "status": "success",
  "is_safety_alert": true,
  "alert_level": "CRITICAL_INTERCEPTION",
  "message": "⚠️ SAFETY SHIELD INTERCEPTION: Your profile lists a severe Tree Nuts allergy! Using 'almond' is strictly unsafe.\n\n💡 Safe Alternative: I recommend using Organic Sunflower Seed Butter (SunButter) or Tahini.",
  "suggested_action": {
    "type": "APPLY_SUBSTITUTION",
    "original_ingredient": "almond",
    "replacement_ingredient": "Organic Sunflower Seed Butter (SunButter) or Tahini"
  }
}
```
# 🗺️ Roadmap
[x] Core ReactJS frontend & Django backend setup

[x] MongoDB database integration

[x] Pantry-based recipe generation

[* ] Macro & calorie breakdown per generated meal

[* ] Grocery list export for missing ingredients

[* ] Saved favorites & custom user collections

[* ] One-click cloud deployment

# 👩‍💻 Meet the Creator
Rashi Vaid
B.Tech CSE, Galgotias College of Engineering and Technology (GCET)

⭐ If you found BITE&BLISS interesting, give it a star on GitHub!
Made with ❤️ and lots of ☕
