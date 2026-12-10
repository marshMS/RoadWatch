// These match the Incident model and serializers in the backend

// One incident in the list (GET /api/incidents/)
export type Incident = {
  id: number;
  title: string;
  category: string;
  latitude: number;
  longitude: number;
};

// One incident with everything (GET /api/incidents/<id>/)
export type IncidentDetail = Incident & {
  description: string;
  category_name: string;
  photo: string | null; // its URL; old incidents have none
  resolved: boolean; // true once the AI has checked a photo showing it fixed
};

// One of my own reports (GET /api/my-reports/); it has the same fields as IncidentDetail
export type MyReport = IncidentDetail;

// What the AI answered about a resolve photo (POST /api/incidents/<id>/resolve/)
// RESOLVED: same place and fixed. The others mean the incident stays open.
export type ResolveStatus = 'RESOLVED' | 'NOT_RESOLVED' | 'DIFFERENT_PLACE' | 'UNCERTAIN';

export type ResolveResult = {
  resolved: boolean;
  attempt_id: number;
  verification: { status: ResolveStatus; reason: string };
};

// What the app sends to create an incident (POST /api/incidents/)
export type NewIncident = {
  title: string;
  description: string;
  category: string;
  photoUri: string; // the photo file on the phone
  latitude: number;
  longitude: number;
};

// What the app sends to tidy up dictated text (POST /api/incidents/improve-text/)
export type ImproveTextRequest = {
  text: string;
  category?: string;
};

// The English title and description. source is "simple" when the AI failed and the server made a plain title
export type ImprovedText = {
  title: string;
  description: string;
  source: 'ai' | 'simple';
};
