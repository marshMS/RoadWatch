import { useFocusEffect } from 'expo-router';
import { useCallback, useState } from 'react';

import { ApiError } from './api';
import { useSession } from './session';

type State<T> = { data: T | null; error: string | null; loading: boolean; refreshing: boolean };

/**
 * Loads data with the saved login whenever the screen comes into view, and again on pull to refresh.
 * `load` must be a stable function (the ones in api.ts are). A 401 means the token is no longer valid.
 */
export function useApi<T>(load: (token: string) => Promise<T>) {
  const { token, signOut } = useSession();
  const [state, setState] = useState<State<T>>({ data: null, error: null, loading: true, refreshing: false });

  const run = useCallback(
    async (refreshing: boolean) => {
      if (!token) return;
      setState((previous) => ({ ...previous, error: null, refreshing, loading: previous.data === null }));
      try {
        const data = await load(token);
        setState({ data, error: null, loading: false, refreshing: false });
      } catch (error) {
        if (error instanceof ApiError && error.status === 401) {
          await signOut();
          return;
        }
        const message = error instanceof Error ? error.message : 'Something went wrong.';
        setState((previous) => ({ ...previous, error: message, loading: false, refreshing: false }));
      }
    },
    [token, load, signOut],
  );

  useFocusEffect(
    useCallback(() => {
      run(false);
    }, [run]),
  );

  return { ...state, refresh: () => run(true) };
}
