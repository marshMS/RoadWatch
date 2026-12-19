# RoadWatch

RoadWatch is an Android app for reporting road problems in Dhaka, such as potholes, waterlogging and blocked roads. Citizens send a photo, AI checks that the photo matches the problem, and every report appears on a live map that anyone can browse.

## Tech Stack & Architecture

| | Backend | Mobile app |
|---|---|---|
| **Framework** | Django 6.1 + Django REST Framework | Expo SDK 58 (React Native 0.88), Expo Router |
| **Language** | Python 3.13 | TypeScript |
| **Database / storage** | SQLite; uploaded photos in `backend/media/` | Login tokens in `expo-secure-store` |
| **Auth** | Djoser + SimpleJWT (Bearer tokens: access 15 min, refresh 7 days) | Axios client adds the token and renews it automatically |
| **State management** | – | React Context (`AuthContext`) plus local component state |
| **Styling** | Custom Django admin templates | NativeWind (Tailwind CSS), colors in `src/theme/colors.ts` |
| **Architecture** | One Django app per feature, each with its own models, serializers, views and URLs | Routes in `src/app/` are thin wrappers around screens in `src/screens/`; all HTTP calls go through `src/api/` |

* **Platform:** Android only (minimum Android 7.0, API 24). There is no iOS build.
* **Runs as:** an EAS **development build**, not Expo Go.
* **Free services only:**
  * **OpenRouter** free models (`openrouter/free` by default) for photo checks and the AI chat.
  * **Leaflet + OpenStreetMap** tiles for the map, shown in a WebView.
  * **Android's own speech recognition** for voice input, in English (`en-US`) or Bangla (`bn-BD`).

### Main features
* Live map of open incidents, with category filter chips and area search.
* Report an incident: take a photo, pick a category, describe it by typing or speaking. The title is set from the category. AI checks that the photo shows that category before the report is saved.
* Resolve an incident: send a new photo of the same place, and AI decides if the problem is fixed.
* My reports: see and delete your own reports.
* Community chat rooms per area (`dhaka`, `mirpur`, `dhanmondi`, `farmgate`, `uttara`).
* AI chat assistant that answers questions about incidents in an area.
* Admin dashboard with a live map at `/admin/map/`.

---
### Screenshots
| Home feed | Live map | Report an incident |
|:---:|:---:|:---:|
| <img src="docs/screenshots/home.jpg" width="250" alt="Home feed"> | <img src="docs/screenshots/map.jpg" width="250" alt="Live map"> | <img src="docs/screenshots/report.jpg" width="250" alt="Report screen"> |
## Prerequisites

* **Python 3.13** (the version CI uses)
* **Node.js 22.13+** (or 24.3+), with npm
* **Git**
* An **Android phone** with USB debugging or on the same Wi-Fi as the PC
* An **Expo account** that has access to the RoadWatch EAS project, only if a new build is needed
* A free **OpenRouter API key** from <https://openrouter.ai/>

The EAS CLI does not need a global install; run it with `npx eas-cli@latest`.

---

## Getting Started

### 1. Clone the repository
```bash
git clone https://github.com/marshMS/RoadWatch.git
cd RoadWatch
git checkout dev
```

Turn on the shared Git hook, which blocks direct pushes to `main` and `dev`:
```bash
git config core.hooksPath scripts/hooks
```

### 2. Backend setup
```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt
```

Create `backend/.env` from the example and add your OpenRouter key:
```bash
cp .env.example .env        # Windows: copy .env.example .env
```
```
OPENROUTER_API_KEY=your-openrouter-api-key
OPENROUTER_MODEL=openrouter/free
# Optional, used by the AI chat. Defaults to openrouter/free
OPENROUTER_TEXT_MODEL=openrouter/free
```

Create the database, an admin account and demo data:
```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_area          # Dhaka areas for the search bar and the AI chat
python manage.py seed_map_demo      # demo users and incidents with real photos (DEBUG only, deletes all incidents first)
python manage.py seed_messages      # demo community messages (DEBUG only, deletes all messages first)
```


### 3. Frontend setup
```bash
cd frontend
npm install
```

Create `frontend/.env`. Use your PC's Wi-Fi IPv4 address because the phone has to reach the server:
```
EXPO_PUBLIC_API_URL=http://192.168.0.101:8000
```

After any change to `.env`, restart Expo with `npx expo start -c`.

---

## ️ Running the App

### 1. Start the backend
```bash
cd backend
python manage.py runserver 0.0.0.0:8000
```


### 2. Install the development build on your phone (once)
You need a new build only when a native library or `app.json` changes. Otherwise, reuse the APK you already installed.

```bash
cd frontend
npx eas-cli@latest build --profile development --platform android
```
When the build finishes, open the link EAS prints on your phone and install the APK. The EAS project belongs to the team's Expo account, so if you don't have access, ask the account owner for the latest development build link.

### 3. Start the Metro server
```bash
cd frontend
npx expo start
```
Open the **RoadWatch development build** on your phone (not Expo Go) and scan the QR code, or pick the server from the list. Phone and PC must be on the same Wi-Fi.

---

##  Project Structure
```text
RoadWatch/
├── backend/                    # Django REST API
│   ├── config/                 # settings, root URLs, custom admin config
│   ├── users/                  # custom User (email login, full_name, phone)
│   ├── maps/                   # Incident, ResolveAttempt, categories, my reports, admin live map
│   │   ├── ai/                 # OpenRouter call and the "is it resolved?" photo check
│   │   └── demo_photos/        # one photo per category for seed_map_demo
│   ├── ai/                     # photo-vs-category check on create, AI chat (/api/ai/chat/)
│   ├── places/                 # Dhaka areas for search (/api/areas/)
│   ├── community/              # chat room messages
│   ├── templates/admin/        # custom admin dashboard and live map page
│   └── requirements.txt
├── frontend/                   # Expo app
│   ├── app.json, eas.json      # Expo config and EAS build profiles
│   └── src/
│       ├── app/                # Expo Router routes (thin wrappers)
│       ├── screens/            # one file per screen
│       ├── components/         # UI grouped by feature (map, Incident_report, community, ai_chat, ui ...)
│       ├── api/                # axios client, token handling, one file per resource
│       ├── context/            # AuthContext
│       ├── types/              # TypeScript types that mirror the serializers
│       ├── theme/              # colors
│       └── utils/              # validation, errors, photo helpers
├── scripts/hooks/pre-push      # blocks direct pushes to main and dev
└── .github/                    # CI workflow and pull request template
```

---

##  Running Tests

Backend (the same checks CI runs):
```bash
cd backend
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
```
The tests mock the AI calls, so they need no OpenRouter key and no internet.

Frontend type check:
```bash
cd frontend
npx tsc --noEmit
```
The frontend has no automated tests yet.

---

##  Building & Deployment

* **CI:** GitHub Actions (`.github/workflows/ci.yml`) runs the backend checks and tests on every pull request to `dev` or `main`, and again after each merge.
* **Android builds:** made with EAS (`frontend/eas.json`):
  * `development`: development build with `expo-dev-client`, used for daily work.
  * `preview`: installable APK for demos, `npx eas-cli@latest build --profile preview --platform android`.
* **Backend:** runs locally on a contributer's PC for development and demos (SQLite, `DEBUG=True`). It is not deployed to a server.

---

##  Contributing & Git Workflow

1. Branch off `dev`, using a branch like `yourname/short-description` (for example `mithe/maps-app`).
2. Run the backend checks and tests, plus `npx tsc --noEmit` if you changed the frontend, before pushing.
3. Push your branch and open a pull request against `dev`. Fill in the template: **What changed**, **How I tested it**, **Screenshots** (for UI changes).
4. Wait for CI to pass and for a review from at least one teammate. Direct pushes to `main` and `dev` are blocked by the pre-push hook.
5. Install new Expo packages with `npx expo install <package>`, not `npm install`, so the version matches SDK 58. If the package has native code, a new development build is needed.

---
