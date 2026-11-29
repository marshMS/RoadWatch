import { api } from '@/api/client';
import type { Incident, IncidentDetail, NewIncident } from '@/types/incident';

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

  // Allow upload time as well as the backend's 60-second AI verification request.
  const { data } = await api.post<Incident>('/api/incidents/', form, { timeout: 120000 });
  return data;
}
