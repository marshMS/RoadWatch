import { API_URL } from './config';
import type { Dashboard, LoginResult, MapCollection } from './types';

const TIMEOUT_MS = 15000;

export class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
  ) {
    super(message);
  }
}

type Options = { method?: 'GET' | 'POST'; body?: object; token?: string | null };

// DRF reports {"detail": "..."} or {"field": ["..."]}
function messageFrom(data: unknown, status: number): string {
  if (data && typeof data === 'object') {
    const record = data as Record<string, unknown>;
    if (typeof record.detail === 'string') return record.detail;
    for (const [field, value] of Object.entries(record)) {
      if (Array.isArray(value) && typeof value[0] === 'string') return `${field}: ${value[0]}`;
    }
  }
  return `The server answered with an error (${status}).`;
}

async function request<T>(path: string, { method = 'GET', body, token }: Options = {}): Promise<T> {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), TIMEOUT_MS);

  let response: Response;
  try {
    response = await fetch(`${API_URL}${path}`, {
      method,
      signal: controller.signal,
      headers: {
        Accept: 'application/json',
        ...(body ? { 'Content-Type': 'application/json' } : {}),
        ...(token ? { Authorization: `Token ${token}` } : {}),
      },
      body: body ? JSON.stringify(body) : undefined,
    });
  } catch {
    throw new ApiError(0, `Can't reach the server at ${API_URL}. Check the Wi-Fi and that Django is running.`);
  } finally {
    clearTimeout(timer);
  }

  if (response.status === 204) return undefined as T;
  const data: unknown = await response.json().catch(() => null);
  if (!response.ok) throw new ApiError(response.status, messageFrom(data, response.status));
  return data as T;
}

export const login = (username: string, password: string) =>
  request<LoginResult>('/auth/login/', { method: 'POST', body: { username, password } });

export const logout = (token: string) => request<void>('/auth/logout/', { method: 'POST', token });

export const fetchDashboard = (token: string) => request<Dashboard>('/moderation/dashboard/', { token });

export const fetchMap = (token: string) => request<MapCollection>('/moderation/map/', { token });
