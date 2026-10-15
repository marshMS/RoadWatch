import { apiClient } from '@/api/client';
import type { RegisterPayload, TokenPair, User } from '@/types/auth';

// Djoser endpoints, mounted at /auth/ in the backend's urls.py
export const authApi = {
  createTokens: (email: string, password: string) =>
    apiClient.post<TokenPair>('/auth/jwt/create/', { email, password }).then((r) => r.data),

  getMe: () => apiClient.get<User>('/auth/users/me/').then((r) => r.data),

  register: (payload: RegisterPayload) =>
    apiClient.post<User>('/auth/users/', payload).then((r) => r.data),

  resendActivation: (email: string) =>
    apiClient.post('/auth/users/resend_activation/', { email }).then(() => undefined),

  requestPasswordReset: (email: string) =>
    apiClient.post('/auth/users/reset_password/', { email }).then(() => undefined),
};
