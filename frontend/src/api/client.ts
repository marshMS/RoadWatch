import axios, { isAxiosError, type AxiosError, type InternalAxiosRequestConfig } from 'axios';

import { API_URL } from '@/api/config';
import { tokenStorage } from '@/api/tokenStorage';

type RetriableConfig = InternalAxiosRequestConfig & { _retry?: boolean };

const REFRESH_PATH = '/auth/jwt/refresh/';
const NO_REFRESH_PATHS = ['/auth/jwt/create/', REFRESH_PATH];

export const apiClient = axios.create({
  baseURL: API_URL,
  timeout: 15000,
  headers: { 'Content-Type': 'application/json' },
});

let onSessionExpired: (() => void) | null = null;

/** AuthProvider registers this so a failed refresh logs the user out */
export function setSessionExpiredHandler(handler: (() => void) | null) {
  onSessionExpired = handler;
}

// Shared by every request that fails with 401 at the same time,
// so only one refresh call is ever in flight.
let refreshPromise: Promise<string> | null = null;

/** Thrown when there is no saved refresh token to use */
export class NoRefreshTokenError extends Error {
  constructor() {
    super('No refresh token saved');
    this.name = 'NoRefreshTokenError';
  }
}

/**
 * True when the session is really over: no saved refresh token, or the server
 * rejected it. False for network errors/timeouts/5xx, where we keep the session.
 */
export function isSessionRejected(error: unknown): boolean {
  if (error instanceof NoRefreshTokenError) return true;
  const status = isAxiosError(error) ? error.response?.status : undefined;
  return status === 400 || status === 401;
}

export function refreshAccessToken(): Promise<string> {
  if (!refreshPromise) {
    refreshPromise = (async () => {
      const refresh = await tokenStorage.getRefreshToken();
      if (!refresh) throw new NoRefreshTokenError();

      // Plain axios, so this call never goes through the interceptors below
      const { data } = await axios.post<{ access: string; refresh?: string }>(
        `${API_URL}${REFRESH_PATH}`,
        { refresh },
        { timeout: 15000 },
      );
      tokenStorage.setAccessToken(data.access);
      if (data.refresh) await tokenStorage.setRefreshToken(data.refresh);
      return data.access;
    })().finally(() => {
      refreshPromise = null;
    });
  }
  return refreshPromise;
}

apiClient.interceptors.request.use((config) => {
  const access = tokenStorage.getAccessToken();
  if (access) config.headers.set('Authorization', `Bearer ${access}`);
  return config;
});

apiClient.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    const original = error.config as RetriableConfig | undefined;
    const isAuthCall = NO_REFRESH_PATHS.some((path) => original?.url?.includes(path));

    if (error.response?.status !== 401 || !original || original._retry || isAuthCall) {
      throw error;
    }

    original._retry = true;
    let access: string;
    try {
      access = await refreshAccessToken();
    } catch (refreshError) {
      if (!isSessionRejected(refreshError)) {
        // Couldn't reach the server to refresh: keep the session and surface that error
        throw refreshError;
      }
      await tokenStorage.clear();
      onSessionExpired?.();
      throw error;
    }

    original.headers.set('Authorization', `Bearer ${access}`);
    return apiClient(original);
  },
);
