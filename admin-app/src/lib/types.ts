export type Status = 'unconfirmed' | 'confirmed' | 'resolved' | 'expired';

export type Trend = {
  current: number;
  previous: number;
  change_percent: number | null;
  daily: number[];
};

export type Rate = { percent: number | null; total: number };

export type StatusShare = { status: Status; label: string; count: number; percent: number };

export type PendingReport = {
  id: number;
  reference: string;
  category: string;
  category_name: string;
  place_name: string | null;
  photo: string;
  created_at: string;
};

export type StatusChange = {
  id: number;
  incident: number;
  place_name: string;
  from_status: Status | '';
  to_status: Status;
  changed_by: string | null;
  created_at: string;
};

export type Dashboard = {
  days: string[];
  pending_reports: number;
  oldest_pending_at: string | null;
  new_reports: Trend;
  reviewed: Trend;
  new_incidents: Trend;
  resolved: Trend;
  active_incidents: number;
  incident_total: number;
  incidents_by_status: StatusShare[];
  ai_agreement: Rate;
  acceptance: Rate;
  oldest_pending: PendingReport[];
  recent_changes: StatusChange[];
};

export type IncidentProps = {
  kind: 'incident';
  id: number;
  place_name: string;
  category: string;
  category_name: string;
  status: Status;
  status_label: string;
  severity: number;
  severity_label: string;
  report_count: number;
  last_seen: string;
};

export type ReportProps = {
  kind: 'report';
  id: number;
  reference: string;
  category: string;
  category_name: string;
  review_status: 'pending' | 'accepted' | 'rejected';
  review_label: string;
  incident_id: number | null;
  photo: string;
  created_at: string;
};

export type Feature<P> = {
  type: 'Feature';
  // GeoJSON order: [longitude, latitude]
  geometry: { type: 'Point'; coordinates: [number, number] };
  properties: P;
};

export type MapCollection = {
  type: 'FeatureCollection';
  features: Feature<IncidentProps | ReportProps>[];
};

export type LoginResult = {
  token: string;
  user: { username: string; is_superuser: boolean };
};
