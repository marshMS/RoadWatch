# RoadWatch
A mobile app of live road map build from citizens photo report with AI verification 

## API documentation

Base URL in development: `http://localhost:8000` (on a phone, use your PC's LAN IP and add it to `ALLOWED_HOSTS`).

- Send and receive JSON (`Content-Type: application/json`), except when uploading a photo. Keep the `/` at the end of every URL.
- Where login is required, send the access token: `Authorization: Bearer <access>`
- The access token lasts 15 minutes, the refresh token 7 days.

### Endpoints

| Method | URL | Login | Purpose |
|---|---|---|---|
| POST | `/api/auth/users/` | No | Sign up |
| POST | `/api/auth/jwt/create/` | No | Log in |
| POST | `/api/auth/jwt/refresh/` | No | Get a new access token |
| POST | `/api/auth/jwt/verify/` | No | Check that a token is valid |
| GET | `/api/auth/users/me/` | Yes | Current user |
| PATCH | `/api/auth/users/me/` | Yes | Update `full_name` or `phone` |
| POST | `/api/auth/users/set_password/` | Yes | Change password |
| POST | `/api/auth/users/reset_password/` | No | Request a password reset email |
| GET | `/api/incidents/` | No | List incidents that are not resolved yet, newest first |
| GET | `/api/incidents/?category=<category>` | No | List incidents in one category |
| GET | `/api/incidents/<id>/` | No | One incident |
| POST | `/api/incidents/` | Yes | Create an incident |
| PUT | `/api/incidents/<id>/` | Yes | Replace an incident (all fields) |
| PATCH | `/api/incidents/<id>/` | Yes | Update some fields |
| DELETE | `/api/incidents/<id>/` | Yes | Delete an incident |
| POST | `/api/incidents/<id>/resolve/` | Yes | Send a new photo; the AI marks the incident resolved if it's fixed |
| GET | `/api/my-reports/` | Yes | My own reports, newest first |
| GET | `/api/my-reports/<id>/` | Yes | One of my reports |
| DELETE | `/api/my-reports/<id>/` | Yes | Delete one of my reports |
| GET | `/api/community/messages/?room=<room>` | Yes | A room's latest messages |
| GET | `/api/community/messages/<id>/` | Yes | One message |
| POST | `/api/community/messages/` | Yes | Send a message |

### Authentication

#### Sign up: `POST /api/auth/users/`

`phone` is optional and must look like `01XXXXXXXXX`.

```json
{
  "email": "user@example.com",
  "full_name": "Test User",
  "phone": "01712345678",
  "password": "S3cure-pass-123",
  "re_password": "S3cure-pass-123"
}
```

Response `201`:

```json
{
  "id": 1,
  "email": "user@example.com",
  "full_name": "Test User",
  "phone": "01712345678"
}
```

#### Log in: `POST /api/auth/jwt/create/`

```json
{ "email": "user@example.com", "password": "S3cure-pass-123" }
```

Response `200`:

```json
{ "refresh": "<refresh token>", "access": "<access token>" }
```

A wrong email or password returns `401`.

#### Refresh: `POST /api/auth/jwt/refresh/`

```json
{ "refresh": "<refresh token>" }
```

Response `200`:

```json
{ "access": "<new access token>" }
```

#### Verify: `POST /api/auth/jwt/verify/`

```json
{ "token": "<token>" }
```

Response `200` with `{}` if the token is valid.

#### Current user: `GET` or `PATCH /api/auth/users/me/`

Returns the same fields as sign up. `email` is read-only.

#### Change password: `POST /api/auth/users/set_password/`

```json
{ "current_password": "S3cure-pass-123", "new_password": "N3w-pass-456" }
```

Response `204`.

#### Reset password: `POST /api/auth/users/reset_password/`

```json
{ "email": "user@example.com" }
```

Always responds `204`, even if the email has no account. In development the email is printed in the server console.

### Incidents

| Field | Type | Notes |
|---|---|---|
| `id` | integer | Set by the server |
| `title` | string | Required, at most 100 characters |
| `description` | string | Required |
| `category` | string | Required, one of the values below |
| `category_name` | string | Readable category label, read-only |
| `photo` | image | Required when creating; detail returns its URL, or `null` for old incidents |
| `latitude` | number | Required |
| `longitude` | number | Required |

| `category` | `category_name` |
|---|---|
| `pothole` | Pothole |
| `waterlogging` | Waterlogging |
| `road_digging` | Road digging |
| `blocked_road` | Blocked road |
| `broken_drainage` | Broken drainage |
| `construction_debris` | Construction debris |
| `damaged_surface` | Damaged surface |
| `accident_obstruction` | Accident obstruction |

#### List: `GET /api/incidents/`

Response `200`:

```json
[
  {
    "id": 1,
    "title": "Pothole at Badda",
    "category": "pothole",
    "latitude": 23.7842,
    "longitude": 90.4305
  }
]
```

#### Filter: `GET /api/incidents/?category=pothole`

Returns the same list with only that category. Use one `category` value from the table above; an unknown value returns `400`, and no value returns every incident.

#### Detail: `GET /api/incidents/<id>/`

Response `200`:

```json
{
  "id": 1,
  "title": "Pothole at Badda",
  "description": "Deep pothole in the middle of the road.",
  "category": "pothole",
  "category_name": "Pothole",
  "photo": "http://localhost:8000/media/incidents/2026/11/photo.jpg",
  "latitude": 23.7842,
  "longitude": 90.4305,
  "resolved": false
}
```

#### Create: `POST /api/incidents/`

Send `multipart/form-data` instead of JSON, because it includes a file:

| Field | Example |
|---|---|
| `title` | `Pothole at Badda` |
| `description` | `Deep pothole in the middle of the road.` |
| `category` | `pothole` |
| `photo` | an image file |
| `latitude` | `23.7842` |
| `longitude` | `90.4305` |

Response `201`: the same fields plus `id`, with `photo` as a URL. `PUT` takes the same fields, and `PATCH` takes any of them (JSON works if there is no photo); both respond `200`. `DELETE` responds `204`.

#### Resolve: `POST /api/incidents/<id>/resolve/`

Needs login. Send a new photo of the place as `photo` (`multipart/form-data`). The AI (OpenRouter, see `maps/ai/resolve.py`) compares it with the report's photo. New incidents start with `resolved: false`.

| Response | When |
|---|---|
| `200` `{"resolved": true, "verification": {"status": "RESOLVED", "reason": "..."}}` | Same place and the problem is fixed; the incident is now resolved |
| `400` `{"verification": {"status": "NOT_RESOLVED", "reason": "..."}}` | The AI said `NOT_RESOLVED`, `DIFFERENT_PLACE` or `UNCERTAIN`; the incident stays open |
| `400` | No photo sent, the incident is already resolved, or it has no photo to compare with |
| `503` | The AI could not be reached; try again later |

### My reports

The logged-in user's own incidents. Every request needs login. Reports are sent with `POST /api/incidents/`; here you can only read and delete them.

#### List: `GET /api/my-reports/`

Newest first. Each report:

```json
{
  "id": 12,
  "title": "Flooded road",
  "description": "Knee-deep near the bus stand",
  "category": "waterlogging",
  "category_name": "Waterlogging",
  "photo": "http://192.168.0.101:8000/media/incidents/2026/12/photo.jpg",
  "latitude": 23.807,
  "longitude": 90.368
}
```

#### Detail: `GET /api/my-reports/<id>/`

One report, with the same fields. Someone else's report returns `404`.

#### Delete: `DELETE /api/my-reports/<id>/`

Responds `204`. Someone else's report returns `404`.

### Community messages

Rooms: `dhaka` (All Dhaka), `mirpur`, `dhanmondi`, `farmgate`, `uttara`. Every request needs login. Messages cannot be edited or deleted; `PUT`, `PATCH` and `DELETE` return `405`.

#### Read a room: `GET /api/community/messages/?room=mirpur`

Returns the latest 100 messages, **newest first**: the sender's email and the text. A missing or unknown `room` returns `400`.

```json
[
  { "email": "sadia@example.com", "text": "Water is going down near Section 10" }
]
```

#### Send: `POST /api/community/messages/`

```json
{ "room": "mirpur", "text": "Road 10 is clear now" }
```

`text` is required, at most 500 characters. The sender is the logged-in user, so the app never sends it.

Response `201`:

```json
{ "room": "mirpur", "text": "Road 10 is clear now" }
```

#### One message: `GET /api/community/messages/<id>/`

Returns `{ "email": "...", "text": "..." }`, like one item of the list.

#### Demo messages

```
python manage.py seed_messages
```

Deletes all messages, then adds 12 demo messages across the 5 rooms (only when `DEBUG` is `True`). The senders are `rahim@example.com`, `sadia@example.com` and `tanvir@example.com`, created if missing, with the password `Demo-pass-123`.

### Errors

| Status | Meaning | Example |
|---|---|---|
| `400` | Invalid data | `{ "category": ["\"x\" is not a valid choice."] }` |
| `401` | Not logged in, or the token is invalid or expired | `{ "detail": "Authentication credentials were not provided." }` |
| `404` | Not found | `{ "detail": "No Incident matches the given query." }` |
| `405` | That request isn't allowed on this URL | `{ "detail": "Method \"DELETE\" not allowed." }` |
