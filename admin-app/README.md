# RoadWatch Admin (Expo app)

A phone app for RoadWatch administrators: sign in, see the moderation dashboard and a map of every incident and report. It talks to the Django backend in `../backend` and runs in [Expo Go](https://expo.dev/go).

| Screen | What it shows | Backend endpoint |
| --- | --- | --- |
| Sign in | Administrator username and password. Only superusers get in. | `POST /api/auth/login/` |
| Dashboard | Reports waiting, weekly trends, incidents by status, review quality, oldest pending reports, recent status changes | `GET /api/moderation/dashboard/` |
| Map | Every incident (coloured by status) and, optionally, every report, with status filters | `GET /api/moderation/map/` |
| Account | Who is signed in, the server address, sign out | `POST /api/auth/logout/` |

The login is a token. The app keeps it in the phone's encrypted storage (SecureStore) and sends it as `Authorization: Token <key>`. If the server rejects it (401), the app signs out.

## Run it

You need Node 20 or newer, the Expo Go app on your phone, and the phone on the **same Wi-Fi** as your computer.

1. **Start the backend so the phone can reach it.** Use your computer's Wi-Fi address (on a Mac: `ipconfig getifaddr en0`):

   ```bash
   cd backend
   ALLOWED_HOSTS=192.168.0.94 ../.venv/bin/python manage.py runserver 0.0.0.0:8000
   ```

2. **Make an administrator** if you don't have one (the phone can't sign in with a normal user):

   ```bash
   ../.venv/bin/python manage.py createsuperuser
   ```

3. **Point the app at the backend.** Copy `.env.example` to `.env` and put your Wi-Fi address in it:

   ```bash
   cd ../admin-app
   cp .env.example .env
   ```

   ```
   EXPO_PUBLIC_API_URL=http://192.168.0.94:8000/api
   ```

4. **Start Expo and scan the QR code** with Expo Go (iPhone: the Camera app; Android: inside Expo Go):

   ```bash
   npm install
   npx expo start
   ```

Restart `npx expo start` after changing `.env`. Values starting with `EXPO_PUBLIC_` are bundled into the app, so never put secrets in them.

## If something doesn't work

- **"Can't reach the server"**: the phone and computer must share Wi-Fi, Django must be started with `0.0.0.0:8000`, and the address in `.env` must match the one in `ALLOWED_HOSTS`. Try opening `http://<your address>:8000/api/incidents/` in the phone's browser.
- **"Invalid HTTP_HOST header" in the Django window**: the address isn't in `ALLOWED_HOSTS`.
- **"Only administrators can sign in."**: the account isn't a superuser.
- **Map is empty**: pull to refresh on the Dashboard, then check the Map tab again. If the data was reset, run `python manage.py seed_demo_data`.
- **Browser preview** (`npx expo start --web`): the map shows a plain list, because the map library only runs on phones, and the browser blocks calls to a server on another address unless the backend allows it.

## Checks

```bash
npx tsc --noEmit    # types
npx expo lint       # lint
npx expo-doctor     # dependency health
```
