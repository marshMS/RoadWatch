import { StyleSheet, Text, View } from 'react-native';

import type { StatusShare } from '@/lib/types';
import { colors, space, statusColors } from '@/theme';

import { Card, CardTitle } from './card';

export function StatusBreakdown({ rows, total }: { rows: StatusShare[]; total: number }) {
  return (
    <Card>
      <CardTitle>Incidents by status</CardTitle>
      <Text style={styles.total}>
        {total} <Text style={styles.totalLabel}>incidents</Text>
      </Text>

      <View style={styles.track} accessibilityLabel="Share of incidents by status">
        {rows
          .filter((row) => row.count > 0)
          .map((row) => (
            <View key={row.status} style={{ flex: row.count, backgroundColor: statusColors[row.status] }} />
          ))}
      </View>

      <View style={styles.legend}>
        {rows.map((row) => (
          <View key={row.status} style={styles.legendRow}>
            <View style={[styles.swatch, { backgroundColor: statusColors[row.status] }]} />
            <Text style={styles.legendLabel}>{row.label}</Text>
            <Text style={styles.legendCount}>{row.count}</Text>
            <Text style={styles.legendShare}>{row.percent}%</Text>
          </View>
        ))}
      </View>
    </Card>
  );
}

const styles = StyleSheet.create({
  total: { color: colors.loud, fontSize: 30, fontWeight: '600' },
  totalLabel: { color: colors.quiet, fontSize: 14, fontWeight: '400' },
  // Segments are separated by the card colour, not a border, like the web donut
  track: {
    flexDirection: 'row',
    height: 12,
    borderRadius: 6,
    overflow: 'hidden',
    gap: 2,
    marginTop: space.md,
    backgroundColor: colors.border,
  },
  legend: { gap: space.sm, marginTop: space.lg },
  legendRow: { flexDirection: 'row', alignItems: 'center', gap: space.sm },
  swatch: { width: 10, height: 10, borderRadius: 2 },
  legendLabel: { flex: 1, color: '#334155', fontSize: 14 },
  legendCount: { color: colors.loud, fontSize: 14, fontWeight: '600' },
  legendShare: { color: colors.quiet, fontSize: 14, width: 44, textAlign: 'right' },
});
