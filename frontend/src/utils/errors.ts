import { isAxiosError } from 'axios';

/** A message to show the user when a request fails */
export function getErrorMessage(error: unknown) {
  if (!isAxiosError(error)) return 'Something went wrong. Please try again.';
  if (!error.response) return "Couldn't reach the server. Check your internet and try again.";
  if (error.response.status === 401) return 'Please log in again.';

  // Wrong data: Django answers like {"title": ["This field is required."]}, so show the first message
  if (error.response.status === 400) {
    const first = Object.values(error.response.data ?? {}).flat()[0];
    if (typeof first === 'string') return first;
  }
  return 'The server had a problem. Please try again.';
}
