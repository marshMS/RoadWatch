export type IncidentProperties = {
  category: string;
  category_name: string;
  severity: number;
  severity_label: string;
  status: string;
  status_label: string;
  place_name: string;
  report_count: number;
  first_seen: string;   // ISO date text from the API
  last_seen: string;
};

export type IncidentFeature = {
  type: "Feature";
  id: number;
  geometry: { type: "Point"; coordinates: [number, number] };
  properties: IncidentProperties;
};

export type IncidentCollection = {
  type: "FeatureCollection";
  features: IncidentFeature[];
};


  type Bounds = { minLat: number; maxLat: number; minLng: number; maxLng: number };