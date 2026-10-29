import * as SecureStore from 'expo-secure-store';
import { Platform } from 'react-native';

// The phone keeps the login in the encrypted keychain; SecureStore doesn't exist in a web browser,
// so the web preview falls back to localStorage.
const isWeb = Platform.OS === 'web';

export const storage = {
  get: async (key: string): Promise<string | null> =>
    isWeb ? localStorage.getItem(key) : SecureStore.getItemAsync(key),

  set: async (key: string, value: string): Promise<void> => {
    if (isWeb) localStorage.setItem(key, value);
    else await SecureStore.setItemAsync(key, value);
  },

  remove: async (key: string): Promise<void> => {
    if (isWeb) localStorage.removeItem(key);
    else await SecureStore.deleteItemAsync(key);
  },
};
