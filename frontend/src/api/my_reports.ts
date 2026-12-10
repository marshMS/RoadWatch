import { api } from '@/api/client';
import type { MyReport } from '@/types/incident';

// The logged-in user's own reports, at /api/my-reports/ in the backend's maps/urls.py.
// Login is needed for all of these; client.ts adds the token.

/** All my reports, newest first */
export async function getMyReports() {
  const { data } = await api.get<MyReport[]>('/api/my-reports/');
  return data;
}

/** One of my reports */
export async function getMyReport(id: string) {
  const { data } = await api.get<MyReport>(`/api/my-reports/${id}/`);
  return data;
}

// To resolve one of my reports, use resolveIncident() in incidents.ts
