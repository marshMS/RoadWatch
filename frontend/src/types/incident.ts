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
};

// What the app sends to create an incident (POST /api/incidents/)
export type NewIncident = {
  title: string;
  description: string;
  category: string;
  latitude: number;
  longitude: number;
};
