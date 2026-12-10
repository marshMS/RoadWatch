import { isAxiosError } from 'axios';

import { api } from '@/api/client';
import type { Incident, IncidentDetail, NewIncident, ResolveResult, ImprovedText, ImproveTextRequest } from '@/types/incident';

// Incident endpoints, mounted at /api/incidents/ in the backend's maps/urls.py

/** Every incident */
export async function getIncidents() {
  const { data } = await api.get<Incident[]>('/api/incidents/');
  return data;
}

/** One incident with its description */
export async function getIncident(id: string) {
  const { data } = await api.get<IncidentDetail>(`/api/incidents/${id}/`);
  return data;
}

/** Reports a new incident with its photo (login needed) */
export async function createIncident(incident: NewIncident) {
  // A file can't be sent as JSON, so send a form
  const form = new FormData();
  form.append('title', incident.title);
  form.append('description', incident.description);
  form.append('category', incident.category);
  form.append('latitude', String(incident.latitude));
  form.append('longitude', String(incident.longitude));

  // React Native reads the file from its uri; TypeScript only knows web Blobs
  const photo = { uri: incident.photoUri, name: 'photo.jpg', type: 'image/jpeg' };
  form.append('photo', photo as unknown as Blob);

  // Uploading can be slow on mobile data, so wait up to a minute
  const { data } = await api.post<Incident>('/api/incidents/', form, { timeout: 60000 });
  return data;
}

/**
 * Sends a new photo of an incident's place to say it is fixed (login needed).
 * The AI compares it with the report's photo and answers.
 *
 * The backend answers 200 when it is resolved and 400 when the AI said no;
 * both come back here as a ResolveResult, so check result.resolved.
 */
export async function resolveIncident(id: number, photoUri: string) {
  const form = new FormData();
  const photo = { uri: photoUri, name: 'photo.jpg', type: 'image/jpeg' };
  form.append('photo', photo as unknown as Blob);

  try {
    // The AI can take a while, so wait up to 90 seconds
    const { data } = await api.post<ResolveResult>(`/api/incidents/${id}/resolve/`, form, { timeout: 90000 });
    return data;
  } catch (error) {
    // "Not resolved" is an answer, not a failure: return it like a normal result
    if (isAxiosError(error) && error.response?.status === 400 && error.response.data?.verification) {
      return error.response.data as ResolveResult;
    }
    throw error; // no internet, server problem, already resolved, ...
  }
}


/**
 * Turns text the user dictated (Bangla or English) into an English title and description (login needed).
 * Nothing is saved. If the AI fails, the server still answers with a simple title.
 */
export async function improveReportText(body: ImproveTextRequest) {
  // The AI can take a while, so wait up to 90 seconds
  const { data } = await api.post<ImprovedText>('/api/incidents/improve-text/', body, { timeout: 90000 });
  return data;
}