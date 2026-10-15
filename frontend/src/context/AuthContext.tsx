import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from 'react';

import { authApi } from '@/api/auth';
import { isSessionRejected, refreshAccessToken, setSessionExpiredHandler } from '@/api/client';
import { tokenStorage } from '@/api/tokenStorage';
import type { RegisterPayload, User } from '@/types/auth';

type AuthContextValue = {
  user: User | null;
  isLoading: boolean;
  isAuthenticated: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (payload: RegisterPayload) => Promise<User>;
  logout: () => Promise<void>;
  resendActivation: (email: string) => Promise<void>;
  requestPasswordReset: (email: string) => Promise<void>;
};

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  // A failed token refresh anywhere in the app logs the user out
  useEffect(() => {
    setSessionExpiredHandler(() => setUser(null));
    return () => setSessionExpiredHandler(null);
  }, []);

  // Restore the session from the saved refresh token on app start
  useEffect(() => {
    let cancelled = false;

    (async () => {
      try {
        const refresh = await tokenStorage.getRefreshToken();
        if (!refresh) return;
        await refreshAccessToken();
        const me = await authApi.getMe();
        if (!cancelled) setUser(me);
      } catch (error) {
        // Only forget the tokens if the server rejected them, not on a network error
        if (isSessionRejected(error)) await tokenStorage.clear();
      } finally {
        if (!cancelled) setIsLoading(false);
      }
    })();

    return () => {
      cancelled = true;
    };
  }, []);

  const login = useCallback(async (email: string, password: string) => {
    const tokens = await authApi.createTokens(email.trim().toLowerCase(), password);
    tokenStorage.setAccessToken(tokens.access);
    await tokenStorage.setRefreshToken(tokens.refresh);
    try {
      setUser(await authApi.getMe());
    } catch (error) {
      await tokenStorage.clear();
      throw error;
    }
  }, []);

  const register = useCallback(
    (payload: RegisterPayload) =>
      authApi.register({ ...payload, email: payload.email.trim().toLowerCase() }),
    [],
  );

  const logout = useCallback(async () => {
    await tokenStorage.clear();
    setUser(null);
  }, []);

  const resendActivation = useCallback(
    (email: string) => authApi.resendActivation(email.trim().toLowerCase()),
    [],
  );

  const requestPasswordReset = useCallback(
    (email: string) => authApi.requestPasswordReset(email.trim().toLowerCase()),
    [],
  );

  const value = useMemo<AuthContextValue>(
    () => ({
      user,
      isLoading,
      isAuthenticated: user !== null,
      login,
      register,
      logout,
      resendActivation,
      requestPasswordReset,
    }),
    [user, isLoading, login, register, logout, resendActivation, requestPasswordReset],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const context = useContext(AuthContext);
  if (!context) throw new Error('useAuth must be used inside <AuthProvider>');
  return context;
}
