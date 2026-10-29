import { Image } from 'expo-image';
import { StyleSheet, Text, View } from 'react-native';

import { timeAgo } from '@/lib/format';
import type { PendingReport, StatusChange } from '@/lib/types';
import { colors, space, statusColors } from '@/theme';

import { Card, CardTitle } from './card';

export function WaitingLongest({ reports }: { reports: PendingReport[] }) {
  return (
    <Card>
      <CardTitle>Waiting longest</CardTitle>
      {reports.length === 0 && <Text style={styles.empty}>No reports waiting. New ones will show up here.</Text>}
      {reports.map((report, index) => (
        <View key={report.id} style={[styles.row, index > 0 && styles.divider]}>
          <Image source={{ uri: report.photo }} style={styles.thumb} contentFit="cover" />
          <View style={styles.main}>
            <Text style={styles.title} numberOfLines={1}>
              {report.reference} {report.category_name}
            </Text>
            <Text style={styles.meta} numberOfLines={1}>
              {report.place_name ?? 'Not linked to an incident'}
            </Text>
          </View>
          <Text style={styles.meta}>{timeAgo(report.created_at)}</Text>
        </View>
      ))}
    </Card>
  );
}

export function RecentChanges({ changes }: { changes: StatusChange[] }) {
  return (
    <Card>
      <CardTitle>Recent status changes</CardTitle>
      {changes.length === 0 && <Text style={styles.empty}>No status changes yet.</Text>}
      {changes.map((change, index) => (
        <View key={change.id} style={[styles.row, index > 0 && styles.divider]}>
          <View style={[styles.dot, { backgroundColor: statusColors[change.to_status] }]} />
          <View style={styles.main}>
            <Text style={styles.title} numberOfLines={1}>
              {change.place_name}
            </Text>
            <Text style={styles.meta} numberOfLines={2}>
              {change.from_status ? `${change.from_status} to ${change.to_status}` : 'New incident'},{' '}
              {change.changed_by ?? 'System'}
            </Text>
          </View>
          <Text style={styles.meta}>{timeAgo(change.created_at)}</Text>
        </View>
      ))}
    </Card>
  );
}

const styles = StyleSheet.create({
  row: { flexDirection: 'row', alignItems: 'center', gap: space.md, paddingVertical: space.md },
  divider: { borderTopColor: colors.border, borderTopWidth: StyleSheet.hairlineWidth },
  main: { flex: 1, gap: 2 },
  title: { color: colors.loud, fontSize: 14, fontWeight: '600' },
  meta: { color: colors.quiet, fontSize: 12 },
  thumb: { width: 56, height: 42, borderRadius: 4, backgroundColor: colors.border },
  dot: { width: 10, height: 10, borderRadius: 5 },
  empty: { color: colors.quiet, fontSize: 14 },
});
