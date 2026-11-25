import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from 'react';

import * as authApi from '@/api/auth';
import { refreshAccessToken, setOnLoggedOut } from '@/api/client';
import { clearTokens } from '@/api/tokens';
import type { RegisterPayload, User } from '@/types/auth';

type AuthContextValue = {
  user: User | null;
  isLoading: boolean;
  isAuthenticated: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (payload: RegisterPayload) => Promise<User>;
  logout: () => Promise<void>;
  requestPasswordReset: (email: string) => Promise<void>;
};

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  // A failed token refresh anywhere in the app logs the user out
  useEffect(() => {
    setOnLoggedOut(() => setUser(null));
    return () => setOnLoggedOut(null);
  }, []);

  // Restore the session from the saved refresh token on app start
  useEffect(() => {
    let cancelled = false;

    (async () => {
      try {
        if (!(await refreshAccessToken())) return;
        const me = await authApi.getMe();
        if (!cancelled) setUser(me);
      } catch {
        // Couldn't load the user (e.g. offline): start logged out
      } finally {
        if (!cancelled) setIsLoading(false);
      }
    })();

    return () => {
      cancelled = true;
    };
  }, []);

  const login = useCallback(async (email: string, password: string) => {
    await authApi.login(email.trim().toLowerCase(), password);
    setUser(await authApi.getMe());
  }, []);

  const register = useCallback(
    (payload: RegisterPayload) =>
      authApi.register({ ...payload, email: payload.email.trim().toLowerCase() }),
    [],
  );

  const logout = useCallback(async () => {
    await clearTokens();
    setUser(null);
  }, []);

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
      requestPasswordReset,
    }),
    [user, isLoading, login, register, logout, requestPasswordReset],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const context = useContext(AuthContext);
  if (!context) throw new Error('useAuth must be used inside <AuthProvider>');
  return context;
}
