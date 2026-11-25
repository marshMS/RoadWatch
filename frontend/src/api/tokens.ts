import * as SecureStore from 'expo-secure-store';

// Access token: lasts 15 minutes, sent with every request, kept only in memory.
// Refresh token: lasts 7 days, used to get a new access token, saved on the phone.

const REFRESH_TOKEN_KEY = 'roadwatch.refreshToken';

let accessToken: string | null = null;

export function getAccessToken() {
  return accessToken;
}

export function setAccessToken(token: string) {
  accessToken = token;
}

export function getRefreshToken() {
  return SecureStore.getItemAsync(REFRESH_TOKEN_KEY);
}

/** After login */
export async function saveTokens(access: string, refresh: string) {
  accessToken = access;
  await SecureStore.setItemAsync(REFRESH_TOKEN_KEY, refresh);
}

/** After logout */
export async function clearTokens() {
  accessToken = null;
  await SecureStore.deleteItemAsync(REFRESH_TOKEN_KEY);
}
