# API folder

Every request from the app to the Django backend starts here. Screens call functions like `getIncidents()`; they don't build URLs or handle tokens themselves.

For the endpoints and their responses, see "API documentation" in the README at the root of the repo.

## Files

| File | What it does |
|---|---|
| `client.ts` | The shared axios client, `api`. Adds the login token and renews it when it expires |
| `tokens.ts` | Keeps the two login tokens |
| `auth.ts` | Log in, sign up, current user, password reset |
| `incidents.ts` | List, detail and create incidents |
| `my_reports.ts` | The logged-in user's own reports: list, one, delete |

```
screen  →  incidents.ts / auth.ts  →  client.ts  →  Django
                                          ↕
                                      tokens.ts
```

The types are in `src/types/auth.ts` and `src/types/incident.ts`. If a backend serializer changes, update them too.

## Setup

Create `frontend/.env` with the address of the backend. Use your PC's Wi-Fi address, not `localhost`, because the phone has to reach it:

```
EXPO_PUBLIC_API_URL=http://192.168.0.101:8000
```

- Find your address with `ipconfig`: the IPv4 address under the Wi-Fi adapter.
- Start the backend with `python manage.py runserver 0.0.0.0:8000`.
- After changing `.env`, restart Expo with `npx expo start -c`.

## Functions

### `incidents.ts`

| Function | Request | Login |
|---|---|---|
| `getIncidents()` | `GET /api/incidents/` | No |
| `getIncident(id)` | `GET /api/incidents/<id>/` | No |
| `createIncident(incident)` | `POST /api/incidents/` | Yes |
| `resolveIncident(id, photoUri)` | `POST /api/incidents/<id>/resolve/` | Yes |

`createIncident` sends form data instead of JSON, because it includes a photo. Pass the photo's file address on the phone as `photoUri`. The backend sets the user from the token, so the app never sends it.

`resolveIncident` sends a new photo of the place; the AI checks it is the same place and the problem is fixed. It returns the AI's answer whether or not the incident got resolved, so check `result.resolved` (and `result.verification.status` for why not).

### `my_reports.ts`

| Function | Request | Login |
|---|---|---|
| `getMyReports()` | `GET /api/my-reports/` | Yes |
| `getMyReport(id)` | `GET /api/my-reports/<id>/` | Yes |

The backend only returns the logged-in user's reports; someone else's report gives `404`.

### `auth.ts`

| Function | Request | Login |
|---|---|---|
| `login(email, password)` | `POST /api/auth/jwt/create/` | No |
| `register(payload)` | `POST /api/auth/users/` | No |
| `getMe()` | `GET /api/auth/users/me/` | Yes |
| `requestPasswordReset(email)` | `POST /api/auth/users/reset_password/` | No |

In screens, use `useAuth()` from `src/context/AuthContext.tsx` instead of calling these directly. It also updates the logged-in user for the whole app:

```tsx
const { user, isAuthenticated, login, logout } = useAuth();
```

## How login works

The backend gives two tokens at login:

| Token | Lasts | Kept | Used for |
|---|---|---|---|
| Access | 15 minutes | In memory | Sent with every request |
| Refresh | 7 days | Secure storage on the phone | Getting a new access token |

1. **Log in:** `login()` saves both tokens.
2. **Each request:** `addLoginToken` in `client.ts` adds `Authorization: Bearer <access token>`.
3. **Token expired:** the backend answers `401`. `retryWithNewToken` gets a new access token and sends the request once more. The screen doesn't notice.
4. **Refresh token rejected:** the tokens are deleted and `AuthContext` logs the user out.
5. **Phone offline:** the request fails, but the user stays logged in.
6. **App restarted:** `AuthContext` uses the saved refresh token to log the user back in.

## Adding a new request

1. Add the types to `src/types/`.
2. Add a function that uses `api`. The token and server address are added for you:

   ```ts
   /** Deletes an incident (login needed) */
   export async function deleteIncident(id: number) {
     await api.delete(`/api/incidents/${id}/`);
   }
   ```

3. Call it from the screen, and show a message if it fails:

   ```tsx
   try {
     await deleteIncident(incident.id);
   } catch (error) {
     setError(getErrorMessage(error)); // from src/utils/errors.ts
   }
   ```

Rules:

- Use `api`, not `fetch`, so the token is added and renewed.
- Start URLs with `/api/` and end them with `/`.
- A failed request throws an error, so always use `try` / `catch`.

## When something goes wrong

| What you see | Likely cause |
|---|---|
| "Couldn't reach the server" | Wrong address in `.env`, backend not running on `0.0.0.0`, or the phone is on another Wi-Fi |
| `400` | Wrong or missing data; the response says which field |
| `401` | Not logged in, or the login has ended |
| `404` | Wrong URL, or that incident doesn't exist |

`screens/verification.tsx` doesn't use this folder's functions. It calls `/api/validate/`, which the backend doesn't have yet, and the report form no longer opens it.
