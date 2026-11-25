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

/** Reports a new incident (login needed) */
export async function createIncident(incident: NewIncident) {
  const { data } = await api.post<NewIncident & { id: number }>('/api/incidents/', incident);
  return data;
}
