# Running moderation from /admin

Sign in at `/admin` with your email and password. Only administrators (superusers) can sign in; everyone else,
staff included, is turned away. To make someone an administrator: People → Users → open them → tick
**Superuser status**.

## Setting it up locally

```
cd backend
../.venv/bin/python manage.py migrate
../.venv/bin/python manage.py createsuperuser      # asks for an email and a full name
../.venv/bin/python manage.py seed_demo_data       # optional: 34 incidents and 97 reports around Dhaka
../.venv/bin/python manage.py runserver
```

`seed_demo_data` only runs with `DEBUG` on, and it deletes every report and incident before adding the demo ones,
so never point it at real data. Do not run `seed_map_demo` after it: that
one deletes every incident first, which takes the history and repairs with it.

## The dashboard

Each tile is a count of something that needs doing; click it to open that list already filtered.

| Tile | Opens |
| --- | --- |
| Reports to review | The review queue, pending reports only |
| Waiting since before today | Pending reports that arrived before midnight |
| AI disagrees with the reporter | Pending reports where the AI picked a different category |
| Reports today | Everything sent in since midnight |
| Incidents to confirm | Unconfirmed incidents |
| Confirmed, not fixed yet | Confirmed incidents |
| Fixed in the last 7 days | Status changes to Resolved this week |
| Incidents on the map | The live map |

Under the tiles, **Waiting longest** lists the oldest pending reports and **Recent status changes** shows who moved
which incident and when.

## Daily work

**Reviewing reports** (Moderation → Review queue). Pending reports sit at the top, newest first (the dashboard's **Waiting longest** shows the oldest). Each row shows
the photo, the category the reporter chose and what the AI suggested; a suggestion in amber means the AI disagrees,
so look twice. Tick reports and choose **Accept selected reports**, or **Reject selected reports…**, which asks for a
note the reporter will see. Rejected reports stop counting towards their incident. The **By AI check** filter on the
right narrows the queue to reports the AI agrees with, disagrees with, or has not checked yet.

**Moving an incident along** (Incidents → Incidents). Change the status as the problem moves: Unconfirmed → Confirmed
once someone has checked it, Resolved when it is fixed, Expired when it cleared by itself (water drained, a blockage
moved). Do it on the incident's page, or tick several in the list and use **Mark selected incidents as …**. Every
change is written to the incident's **Status changes** with your name; that list is read only.

**Logging repairs.** On the incident's page, under **Repairs**, add a row per step (Planned, In progress, Done) with a
short note and, when you have one, an after photo. Your name and the time are filled in for you.

**The map.** Moderation → Live map shows every incident, coloured by status and sized by severity. Untick a status or
pick a category to narrow it; **Show individual reports** adds a dot where each photo was taken. Click a dot for the
details and a link to its page. Each incident's own page also has a small map of the incident and its reports.

## Where to change what

| What | Where |
| --- | --- |
| The kinds of problem citizens can report | Setup → Categories (the app shows this same list) |
| Who can sign in | People → Users → Superuser status |
| A report's category or incident, when the reporter got it wrong | Moderation → Review queue → the report |
| An incident's status, severity or place name | Incidents → Incidents → the incident |

The reporter's photo, description, location and time cannot be edited: they are the evidence. AI checks are
read only too; the AI only suggests, it never changes a report by itself.

## For the mobile app

Two read-only endpoints serve the same numbers to a phone, for administrators only. Sign in with
`POST /api/auth/jwt/create/` (email and password) and send the access token as `Authorization: Bearer <token>`.

- `GET /api/moderation/dashboard/`: queue size, weekly counts, incidents by status, oldest pending reports
- `GET /api/moderation/map/`: every incident and report as GeoJSON
