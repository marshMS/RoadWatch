import { api, saveTokens } from '@/api/client';
import type { RegisterPayload, TokenPair, User } from '@/types/auth';

// Djoser endpoints, mounted at /auth/ in the backend's urls.py

/** Logs in and saves the tokens */
export async function login(email: string, password: string) {
  const { data } = await api.post<TokenPair>('/auth/jwt/create/', { email, password });
  await saveTokens(data.access, data.refresh);
}

/** The logged-in user */
export async function getMe() {
  const { data } = await api.get<User>('/auth/users/me/');
  return data;
}

export async function register(payload: RegisterPayload) {
  const { data } = await api.post<User>('/auth/users/', payload);
  return data;
}

export async function requestPasswordReset(email: string) {
  await api.post('/auth/users/reset_password/', { email });
}
