console.log("API URL:", process.env.EXPO_PUBLIC_API_URL);
import axios, { isAxiosError, type AxiosError, type InternalAxiosRequestConfig } from 'axios';

import { clearTokens, getAccessToken, getRefreshToken, setAccessToken } from '@/api/tokens';

// Address of the Django server, set in .env
export const API_URL = process.env.EXPO_PUBLIC_API_URL;

/** Every API call goes through this */
export const api = axios.create({ baseURL: API_URL, timeout: 15000 });

// ---------- When the login has ended, tell the app ----------

let onLoggedOut: (() => void) | null = null;

/** AuthContext uses this to log the user out in the app */
export function setOnLoggedOut(handler: (() => void) | null) {
  onLoggedOut = handler;
}

// ---------- Before each request: add the login token ----------

function addLoginToken(request: InternalAxiosRequestConfig) {
  const token = getAccessToken();
  if (token) {
    request.headers.Authorization = `Bearer ${token}`;
  }
  return request;
}

// ---------- If the token has expired: get a new one and try once more ----------

/** Gets a new access token. Returns false if it couldn't. */
export async function refreshAccessToken() {
  const refreshToken = await getRefreshToken();
  if (!refreshToken) return false;

  try {
    // Plain axios, not `api`, so a failure here doesn't try to refresh again
    const response = await axios.post(`${API_URL}/api/auth/jwt/refresh/`, { refresh: refreshToken });
    setAccessToken(response.data.access);
    return true;
  } catch (error) {
    // The server rejected the token, so forget it. If the phone is only offline, keep it.
    const rejected = isAxiosError(error) && error.response?.status === 401;
    if (rejected) await clearTokens();
    return false;
  }
}

type Request = InternalAxiosRequestConfig & { alreadyRetried?: boolean };

async function retryWithNewToken(error: AxiosError) {
  const request = error.config as Request | undefined;
  const notLoggedIn = error.response?.status === 401;
  const isLogin = request?.url?.startsWith('/api/auth/jwt/'); // a 401 here means a wrong password

  if (!request || !notLoggedIn || isLogin || request.alreadyRetried) {
    throw error;
  }

  request.alreadyRetried = true;
  const gotNewToken = await refreshAccessToken();

  if (gotNewToken) {
    return api(request);
  }

  // Without a saved token the login has ended. If the phone is only offline, stay logged in.
  const savedToken = await getRefreshToken();
  if (!savedToken) onLoggedOut?.();
  throw error;
}

api.interceptors.request.use(addLoginToken);
api.interceptors.response.use((response) => response, retryWithNewToken);
