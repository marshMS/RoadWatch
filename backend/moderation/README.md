# Running moderation from /admin

Sign in at `/admin` with your email and password. Only administrators (superusers) can sign in; everyone else,
staff included, is turned away. To make someone an administrator: People → Users → open them → tick
**Superuser status**.

## How it fits together

Each report sent from the app is an `Incident` (the `maps` app). The admin keeps its own records beside it, in
the `moderation` app, so the incident model and its API stay as they are:

| Record | What it holds |
| --- | --- |
| Review | One per incident, made automatically: its status, the severity a moderator gave it, when it arrived |
| Status history | Every status change, who made it, when and why |
| Repair records | Repair steps (Planned, In progress, Done) with notes and after photos |
| AI analysis | What the AI made of the photo; it only suggests |

Submissions through `/api/incidents/` first use dev's OpenRouter category check. A matching photo creates the
incident, an Unconfirmed review, and a completed AI analysis containing the verdict and reason. The AI does not
confirm the incident or set its severity. Mismatched or uncertain photos are refused before saving; a provider
failure returns 503. These refused submissions do not appear in the moderation queue.

Configure `OPENROUTER_API_KEY` and an image-capable `OPENROUTER_MODEL` in `backend/.env` (see `.env.example`).
The automated tests mock the provider; a real submission needs working credentials and provider access.

Statuses: **Unconfirmed** (new, waiting for a moderator) → **Confirmed** (checked, not fixed yet) → **Resolved**
(fixed) or **Expired** (cleared by itself). **Rejected** is for reports that are not a real road problem.

## Setting it up locally

```
cd backend
../.venv/bin/python manage.py migrate
../.venv/bin/python manage.py createsuperuser      # asks for an email and a full name
../.venv/bin/python manage.py seed_demo_data       # optional: 40 reports around Dhaka in every status
../.venv/bin/python manage.py runserver
```

`seed_demo_data` only runs with `DEBUG` on, and it deletes every incident before adding the demo ones, so never
point it at real data. `seed_map_demo` (from the maps app) also works: its incidents arrive as Unconfirmed.

## The dashboard

Each tile is a count of something that needs doing; click it to open that list already filtered.

| Tile | Opens |
| --- | --- |
| Reports to review | Unconfirmed incidents |
| Waiting since before today | Unconfirmed incidents that arrived before midnight |
| AI disagrees with the reporter | Unconfirmed incidents where the AI picked a different category |
| Received today | Everything sent in since midnight |
| Confirmed, not fixed yet | Confirmed incidents |
| Fixed in the last 7 days | Status changes to Resolved this week |
| Incidents on the map | The live map |

Under the tiles, **Waiting longest** lists the oldest unconfirmed reports and **Recent status changes** shows who
moved which incident and when.

## Daily work

**Reviewing reports** (Moderation → Incidents). Unconfirmed reports sit at the top, newest first (the dashboard's
**Waiting longest** shows the oldest). Each row shows the photo, the category the reporter chose and what the AI
suggested; a suggestion in amber means the AI disagrees, so look twice. Tick reports and choose **Confirm selected
incidents**, or **Reject selected incidents…**, which asks for the reason. The **By AI check** filter narrows the
list to reports the AI agrees with, disagrees with, or has not checked yet.

**Moving an incident along.** On the incident's page, under **Review**, change the status and set the severity; or
tick several in the list and use **Mark selected incidents as …**. Every change is written to the incident's
**Status changes** with your name; that list is read only.

**Logging repairs.** On the incident's page, under **Repairs**, add a row per step with a short note and, when you
have one, an after photo. Your name and the time are filled in for you.

**The map.** Moderation → Live map shows every incident, coloured by status and sized by severity. Untick a status or
pick a category to narrow it, and click a dot for the photo, details and a link to its page. Each incident's page
also has a small map with other reports within 300 m, which may be the same problem.

## Where to change what

| What | Where |
| --- | --- |
| Who can sign in | People → Users → Superuser status |
| A report's title or category, when the reporter got it wrong | Moderation → Incidents → the incident |
| An incident's status or severity | Moderation → Incidents → the incident → Review |

The reporter's photo, description, location and account cannot be edited: they are the evidence. The categories
are a fixed list on `Incident.Category`. AI checks are read only; the AI never changes an incident by itself.

## For the mobile app

Two read-only endpoints serve the same numbers to a phone, for administrators only. Sign in with
`POST /api/auth/jwt/create/` (email and password) and send the access token as `Authorization: Bearer <token>`.

- `GET /api/moderation/dashboard/`: queue size, two-week trends, incidents by status, oldest unconfirmed reports
- `GET /api/moderation/map/`: every incident as GeoJSON, with its status and severity
