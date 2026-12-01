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
};

// One of my own reports (GET /api/my-reports/); it has the same fields as IncidentDetail
export type MyReport = IncidentDetail;

// What the app sends to create an incident (POST /api/incidents/)
export type NewIncident = {
  title: string;
  description: string;
  category: string;
  photoUri: string; // the photo file on the phone
  latitude: number;
  longitude: number;
};
