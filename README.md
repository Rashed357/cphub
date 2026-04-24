# CPHub

> A social platform built for competitive programmers. Your Codeforces rating is your identity.

---

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Environment Setup](#environment-setup)
- [API Reference](#api-reference)
- [Database Schema](#database-schema)
- [Screenshots](#screenshots)
- [Roadmap](#roadmap)

---

## Overview

CPHub is a full-stack web application that pulls live data from the [Codeforces API](https://codeforces.com/apiHelp) and turns it into a social experience for competitive programmers. Users can create profiles, connect their Codeforces handle, follow other coders, climb leaderboards, and compare stats head-to-head.

Built as a portfolio project to demonstrate full-stack development skills — from database design and REST API integration to frontend templating and deployment.

---

## Features

### User Profiles
- Register and login with Django's built-in authentication system
- Connect a Codeforces handle — stats sync automatically
- Profile displays: current rating, max rating, rank, problems solved, contest count
- Problem distribution bar chart (problems solved by difficulty rating)
- Recent contest history table with rating changes
- Bio, university, GitHub, LinkedIn fields

### Leaderboard
- **Global** — all registered users ranked by max CF rating
- **Following** — only users you follow + yourself
- **University** — filter by university name
- Live rank indicators per user

### Follow System
- One-directional follow (like Twitter)
- Followers and following counts on every profile
- Follow/Unfollow with a single click

### Notifications
- Bell icon in navbar with live unread count badge
- Notified when someone follows you
- Mark all as read in one click

### Compare
- Enter any two Codeforces handles
- Side-by-side stats comparison
- Dual rating graph (Chart.js)
- Tag radar chart — who's stronger in DP, graphs, math, greedy, strings, implementation
- Head-to-head results in shared contests

---

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.12 |
| Backend | Django 5 |
| Database | SQLite (dev) / PostgreSQL (prod) |
| Frontend | HTML, CSS, Vanilla JS |
| Charts | Chart.js |
| External API | Codeforces Public API |
| Caching | Django LocMemCache |
| Deployment | Railway |

---

## Project Structure

```
cphub/
├── cphub/
│   ├── settings.py          # Project config — DB, static, cache, auth
│   ├── urls.py              # Root URL router
│   └── wsgi.py
├── core/
│   ├── models.py            # Profile, CFData, ContestHistory, Follow, Notification
│   ├── views.py             # All 13 view functions
│   ├── urls.py              # All 14 URL patterns
│   ├── forms.py             # RegisterForm, LoginForm, ProfileForm
│   ├── cf_api.py            # Codeforces API integration + caching
│   ├── context_processors.py# Global notification count injected into all templates
│   └── admin.py             # Admin panel registrations
├── templates/
│   ├── base.html            # Base layout — navbar, static links
│   ├── home.html            # Landing page
│   ├── register.html        # Registration form
│   ├── login.html           # Login form
│   ├── dashboard.html       # Personal dashboard
│   ├── edit_profile.html    # Edit profile + CF handle
│   ├── profile.html         # Public profile page
│   ├── leaderboard.html     # Global / following / university standings
│   ├── compare.html         # Head-to-head comparison
│   └── notifications.html   # Notification inbox
├── static/
│   ├── css/main.css         # All styles — single file
│   └── js/charts.js         # Chart.js wrappers for rating + radar charts
├── manage.py
└── requirements.txt
```

---

## Getting Started

### Prerequisites
- Python 3.10+
- pip

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/cphub.git
cd cphub

# Create and activate virtual environment
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# Create admin user
python manage.py createsuperuser

# Start development server
python manage.py runserver
```

Visit `http://127.0.0.1:8000` in your browser.

---

## Environment Setup

All configuration lives in `cphub/settings.py`. Key settings:

```python
# Database — SQLite for development
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# Cache — in-memory for development
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
        'LOCATION': 'cphub-cache',
    }
}

# Cache TTL — 1 hour
CACHE_TTL = 60 * 60

# Auth redirects
LOGIN_URL          = '/login/'
LOGIN_REDIRECT_URL = '/dashboard/'
LOGOUT_REDIRECT_URL = '/'
```

---

## API Reference

CPHub uses the [Codeforces Public API](https://codeforces.com/apiHelp). No authentication key required.

| Endpoint | Used For |
|---|---|
| `user.info?handles={handle}` | Current rating, max rating, rank, avatar |
| `user.rating?handle={handle}` | Full contest history with rating changes |
| `user.status?handle={handle}&from=1&count=10000` | All submissions for problem stats |

### Caching Strategy

All CF API responses are cached for **1 hour** using Django's cache framework. This means:

- First profile visit → fetches from Codeforces API (~2-3s)
- Subsequent visits within 1 hour → returns instantly from cache
- Manual sync (Sync CF button) → clears cache, forces fresh fetch

---

## Database Schema

### Profile
| Field | Type | Description |
|---|---|---|
| user | OneToOneField → User | Django built-in user |
| cf_handle | CharField | Codeforces username |
| university | CharField | University name |
| bio | TextField | Short bio |
| github | URLField | GitHub profile URL |
| linkedin | URLField | LinkedIn profile URL |
| avatar_url | URLField | Pulled from CF API |

### CFData
| Field | Type | Description |
|---|---|---|
| profile | OneToOneField → Profile | Owner profile |
| current_rating | IntegerField | Latest CF rating |
| max_rating | IntegerField | Peak CF rating |
| rank | CharField | e.g. "expert" |
| max_rank | CharField | Peak rank achieved |
| problems_solved | IntegerField | Unique accepted problems |
| contests | IntegerField | Total contests participated |
| contribution | IntegerField | CF community contribution |
| last_synced | DateTimeField | Last API sync timestamp |

### ContestHistory
| Field | Type | Description |
|---|---|---|
| profile | ForeignKey → Profile | Owner profile |
| contest_id | IntegerField | CF contest ID |
| contest_name | CharField | Full contest name |
| rank | IntegerField | Final rank in contest |
| old_rating | IntegerField | Rating before contest |
| new_rating | IntegerField | Rating after contest |
| change | IntegerField | Rating delta |
| date | DateTimeField | Contest date |

### Follow
| Field | Type | Description |
|---|---|---|
| follower | ForeignKey → User | User who followed |
| following | ForeignKey → User | User being followed |
| created_at | DateTimeField | When follow happened |

### Notification
| Field | Type | Description |
|---|---|---|
| recipient | ForeignKey → User | Who receives it |
| sender | ForeignKey → User | Who triggered it |
| notif_type | CharField | follow / contest / rating / milestone |
| message | TextField | Notification text |
| is_read | BooleanField | Read status |
| created_at | DateTimeField | When created |

---

## Roadmap

- [ ] Switch to PostgreSQL for production
- [ ] Deploy to Railway with live URL
- [ ] React frontend (rebuild UI as SPA)
- [ ] Email notifications for rating milestones
- [ ] ICPC team pages
- [ ] Rating target tracker with progress bar
- [ ] Problem heatmap (GitHub-style contribution graph)
- [ ] Dark/light mode toggle
- [ ] Codeforces Duel feature

---

## Author

Built by a competitive programmer, for competitive programmers.

- Codeforces: [Rashed_Raiyan_](https://codeforces.com/profile/Rashed_Raiyan_)
- GitHub: [Rashed357](https://github.com/Rashed357)
- LinkedIn: [Rashed Raiyan](https://www.linkedin.com/in/rashed-raiyan/)

---

*CPHub is an independent project and is not affiliated with Codeforces.*
