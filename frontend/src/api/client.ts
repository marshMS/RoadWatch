import axios, { isAxiosError, type InternalAxiosRequestConfig } from 'axios';
import * as SecureStore from 'expo-secure-store';

// Address of the Django server, set in .env
const API_URL = process.env.EXPO_PUBLIC_API_URL;

/** The axios instance every API call uses */
export const api = axios.create({ baseURL: API_URL, timeout: 15000 });

// The access token lasts 15 minutes, so it is only kept in memory.
// The refresh token lasts 7 days and is saved in the phone's secure storage.
const REFRESH_KEY = 'roadwatch.refreshToken';
let accessToken: string | null = null;

export async function saveTokens(access: string, refresh: string) {
  accessToken = access;
  await SecureStore.setItemAsync(REFRESH_KEY, refresh);
}

export async function clearTokens() {
  accessToken = null;
  await SecureStore.deleteItemAsync(REFRESH_KEY);
}

/** Gets a new access token using the saved refresh token. Returns false if the user must log in again. */
export async function refreshAccessToken(): Promise<boolean> {
  const refresh = await SecureStore.getItemAsync(REFRESH_KEY);
  if (!refresh) return false;
  try {
    const { data } = await axios.post<{ access: string }>(`${API_URL}/auth/jwt/refresh/`, { refresh });
    accessToken = data.access;
    return true;
  } catch (error) {
    // Forget the refresh token only if the server rejected it, not when the phone is offline
    if (isAxiosError(error) && error.response?.status === 401) await clearTokens();
    return false;
  }
}

// AuthContext sets this so the app shows the login screen when the session ends
let onLoggedOut: (() => void) | null = null;
export function setOnLoggedOut(handler: (() => void) | null) {
  onLoggedOut = handler;
}

// Send the access token with every request
api.interceptors.request.use((config) => {
  if (accessToken) config.headers.Authorization = `Bearer ${accessToken}`;
  return config;
});

// When the access token has expired (401), get a new one and try the request once more
api.interceptors.response.use(undefined, async (error) => {
  const request = error.config as (InternalAxiosRequestConfig & { retried?: boolean }) | undefined;
  const isTokenCall = request?.url?.startsWith('/auth/jwt/');

  if (error.response?.status === 401 && request && !request.retried && !isTokenCall) {
    request.retried = true;
    if (await refreshAccessToken()) return api(request);
    onLoggedOut?.();
  }
  throw error;
});
