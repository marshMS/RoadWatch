import { useEffect, useMemo, useRef, useState } from 'react';
import { Pressable, ScrollView, StyleSheet, Text, View } from 'react-native';
import MapView, { Marker } from 'react-native-maps';

import { ErrorMessage, Loading } from '@/components/states';
import { fetchMap } from '@/lib/api';
import { splitFeatures, toCoordinate } from '@/lib/map';
import type { Status } from '@/lib/types';
import { useApi } from '@/lib/use-api';
import { colors, radius, space, statusColors } from '@/theme';

const STATUSES: Status[] = ['unconfirmed', 'confirmed', 'resolved', 'expired'];
const DHAKA = { latitude: 23.78, longitude: 90.4, latitudeDelta: 0.3, longitudeDelta: 0.3 };
const REPORT_COLOUR = '#64748b';

export default function MapScreen() {
  const { data, error, loading, refresh } = useApi(fetchMap);
  const [hidden, setHidden] = useState<ReadonlySet<Status>>(new Set());
  const [showReports, setShowReports] = useState(false);
  const mapRef = useRef<MapView>(null);
  const fitted = useRef(false);

  const { incidents, reports } = useMemo(
    () => (data ? splitFeatures(data) : { incidents: [], reports: [] }),
    [data],
  );
  const visible = incidents.filter((feature) => !hidden.has(feature.properties.status));
  const counts = (status: Status) => incidents.filter((feature) => feature.properties.status === status).length;

  // Zoom to the incidents once, so later refreshes don't undo the admin's panning
  useEffect(() => {
    if (fitted.current || incidents.length === 0) return;
    fitted.current = true;
    mapRef.current?.fitToCoordinates(incidents.map(toCoordinate), {
      edgePadding: { top: 90, right: 40, bottom: 60, left: 40 },
      animated: false,
    });
  }, [incidents]);

  const toggle = (status: Status) =>
    setHidden((previous) => {
      const next = new Set(previous);
      if (!next.delete(status)) next.add(status);
      return next;
    });

  if (loading) return <Loading />;
  if (!data) return <ErrorMessage message={error ?? 'No data.'} onRetry={refresh} />;

  return (
    <View style={styles.screen}>
      <MapView ref={mapRef} style={styles.map} initialRegion={DHAKA} showsUserLocation={false}>
        {visible.map((feature) => (
          <Marker
            key={`incident-${feature.properties.id}`}
            coordinate={toCoordinate(feature)}
            pinColor={statusColors[feature.properties.status]}
            title={feature.properties.place_name || 'Unnamed place'}
            description={`${feature.properties.category_name}, ${feature.properties.status_label}, ${feature.properties.report_count} reports`}
            tracksViewChanges={false}
          />
        ))}
        {showReports &&
          reports.map((feature) => (
            <Marker
              key={`report-${feature.properties.id}`}
              coordinate={toCoordinate(feature)}
              pinColor={REPORT_COLOUR}
              title={`${feature.properties.reference} ${feature.properties.category_name}`}
              description={feature.properties.review_label}
              tracksViewChanges={false}
            />
          ))}
      </MapView>

      <ScrollView horizontal showsHorizontalScrollIndicator={false} style={styles.chips} contentContainerStyle={styles.chipsContent}>
        {STATUSES.map((status) => {
          const off = hidden.has(status);
          return (
            <Pressable
              key={status}
              accessibilityRole="button"
              accessibilityState={{ selected: !off }}
              onPress={() => toggle(status)}
              style={[styles.chip, off && styles.chipOff]}>
              <View style={[styles.dot, { backgroundColor: statusColors[status] }]} />
              <Text style={[styles.chipText, off && styles.chipTextOff]}>
                {status[0].toUpperCase() + status.slice(1)} {counts(status)}
              </Text>
            </Pressable>
          );
        })}
        <Pressable
          accessibilityRole="button"
          accessibilityState={{ selected: showReports }}
          onPress={() => setShowReports((previous) => !previous)}
          style={[styles.chip, !showReports && styles.chipOff]}>
          <View style={[styles.dot, { backgroundColor: REPORT_COLOUR }]} />
          <Text style={[styles.chipText, !showReports && styles.chipTextOff]}>Reports {reports.length}</Text>
        </Pressable>
      </ScrollView>

      <View style={styles.summary}>
        <Text style={styles.summaryText}>
          Showing {visible.length} of {incidents.length} incidents{showReports ? ` and ${reports.length} reports` : ''}
        </Text>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  screen: { flex: 1 },
  map: { flex: 1 },
  chips: { position: 'absolute', top: space.md, left: 0, right: 0 },
  chipsContent: { paddingHorizontal: space.md, gap: space.sm },
  chip: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
    backgroundColor: colors.card,
    borderColor: colors.border,
    borderWidth: 1,
    borderRadius: 999,
    paddingHorizontal: space.md,
    paddingVertical: 8,
  },
  chipOff: { opacity: 0.55 },
  chipText: { color: colors.loud, fontSize: 13, fontWeight: '600' },
  chipTextOff: { color: colors.quiet },
  dot: { width: 10, height: 10, borderRadius: 5 },
  summary: {
    position: 'absolute',
    bottom: space.lg,
    alignSelf: 'center',
    backgroundColor: colors.card,
    borderRadius: radius.control,
    borderColor: colors.border,
    borderWidth: 1,
    paddingHorizontal: space.md,
    paddingVertical: 6,
  },
  summaryText: { color: colors.quiet, fontSize: 12 },
});
