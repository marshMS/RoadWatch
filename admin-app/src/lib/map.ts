import type { Feature, IncidentProps, MapCollection, ReportProps } from './types';

export type IncidentFeature = Feature<IncidentProps>;
export type ReportFeature = Feature<ReportProps>;

export function splitFeatures(collection: MapCollection) {
  const incidents: IncidentFeature[] = [];
  const reports: ReportFeature[] = [];
  for (const feature of collection.features) {
    if (feature.properties.kind === 'incident') incidents.push(feature as IncidentFeature);
    else reports.push(feature as ReportFeature);
  }
  return { incidents, reports };
}

// GeoJSON stores [longitude, latitude]; map libraries want {latitude, longitude}
export const toCoordinate = (feature: Feature<unknown>) => ({
  latitude: feature.geometry.coordinates[1],
  longitude: feature.geometry.coordinates[0],
});
