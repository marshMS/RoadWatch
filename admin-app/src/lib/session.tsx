import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from 'react';

import { login, logout } from './api';
import { storage } from './storage';

const TOKEN_KEY = 'token';
const USERNAME_KEY = 'username';

type Session = {
  /** "loading" until the saved login has been read from the phone */
  status: 'loading' | 'signedIn' | 'signedOut';
  token: string | null;
  username: string | null;
  signIn: (username: string, password: string) => Promise<void>;
  signOut: () => Promise<void>;
};

const SessionContext = createContext<Session | null>(null);

export function SessionProvider({ children }: { children: ReactNode }) {
  const [state, setState] = useState<Pick<Session, 'status' | 'token' | 'username'>>({
    status: 'loading',
    token: null,
    username: null,
  });

  useEffect(() => {
    (async () => {
      const [token, username] = await Promise.all([storage.get(TOKEN_KEY), storage.get(USERNAME_KEY)]);
      setState(token ? { status: 'signedIn', token, username } : { status: 'signedOut', token: null, username: null });
    })();
  }, []);

  const signIn = useCallback(async (username: string, password: string) => {
    const result = await login(username, password);
    await Promise.all([storage.set(TOKEN_KEY, result.token), storage.set(USERNAME_KEY, result.user.username)]);
    setState({ status: 'signedIn', token: result.token, username: result.user.username });
  }, []);

  const token = state.token;
  const signOut = useCallback(async () => {
    // Tell the server to forget the token, but sign out on the phone even if it can't be reached
    if (token) await logout(token).catch(() => undefined);
    await Promise.all([storage.remove(TOKEN_KEY), storage.remove(USERNAME_KEY)]);
    setState({ status: 'signedOut', token: null, username: null });
  }, [token]);

  const value = useMemo(() => ({ ...state, signIn, signOut }), [state, signIn, signOut]);
  return <SessionContext.Provider value={value}>{children}</SessionContext.Provider>;
}

export function useSession(): Session {
  const session = useContext(SessionContext);
  if (!session) throw new Error('useSession must be used inside <SessionProvider>.');
  return session;
}
