import { api } from '@/api/client';
import { saveTokens } from '@/api/tokens';
import type { RegisterPayload, TokenPair, User } from '@/types/auth';

// Auth endpoints, mounted at /api/auth/ in the backend's config/urls.py

/** Logs in and saves the tokens */
export async function login(email: string, password: string) {
  const response = await api.post<TokenPair>('/api/auth/jwt/create/', { email, password });
  await saveTokens(response.data.access, response.data.refresh);
}

/** Creates an account */
export async function register(payload: RegisterPayload) {
  const response = await api.post<User>('/api/auth/users/', payload);
  return response.data;
}

/** The logged-in user */
export async function getMe() {
  const response = await api.get<User>('/api/auth/users/me/');
  return response.data;
}

/** Sends a password reset email */
export async function requestPasswordReset(email: string) {
  await api.post('/api/auth/users/reset_password/', { email });
}
