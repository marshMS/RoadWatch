const url = process.env.EXPO_PUBLIC_API_URL;

if (!url) {
  throw new Error('Set EXPO_PUBLIC_API_URL in admin-app/.env (see .env.example), then restart Expo.');
}

export const API_URL = url.replace(/\/+$/, '');
