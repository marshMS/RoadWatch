import { ScrollView, StyleSheet, Text, View } from 'react-native';

import { Card } from '@/components/card';
import { ErrorMessage, Loading } from '@/components/states';
import { fetchMap } from '@/lib/api';
import { splitFeatures } from '@/lib/map';
import { useApi } from '@/lib/use-api';
import { colors, space, statusColors } from '@/theme';

// react-native-maps has no web version, so the browser preview lists the same incidents instead
export default function MapScreen() {
  const { data, error, loading, refresh } = useApi(fetchMap);

  if (loading) return <Loading />;
  if (!data) return <ErrorMessage message={error ?? 'No data.'} onRetry={refresh} />;

  const { incidents, reports } = splitFeatures(data);

  return (
    <ScrollView style={styles.screen} contentContainerStyle={styles.content}>
      <Text style={styles.note}>
        The map shows in Expo Go on a phone. In the browser, here is the same data: {incidents.length} incidents and{' '}
        {reports.length} reports.
      </Text>
      <Card>
        {incidents.map(({ properties: incident }) => (
          <View key={incident.id} style={styles.row}>
            <View style={[styles.dot, { backgroundColor: statusColors[incident.status] }]} />
            <Text style={styles.place}>{incident.place_name}</Text>
            <Text style={styles.meta}>
              {incident.status_label}, {incident.report_count}
            </Text>
          </View>
        ))}
      </Card>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  screen: { flex: 1, backgroundColor: colors.background },
  content: { padding: space.lg, gap: space.lg },
  note: { color: colors.quiet, fontSize: 14, lineHeight: 20 },
  row: { flexDirection: 'row', alignItems: 'center', gap: space.sm, paddingVertical: 6 },
  dot: { width: 10, height: 10, borderRadius: 5 },
  place: { flex: 1, color: colors.loud, fontSize: 14 },
  meta: { color: colors.quiet, fontSize: 12 },
});
