import { StyleSheet, Text, View } from 'react-native';

import type { Trend } from '@/lib/types';
import { colors, space } from '@/theme';

import { Card } from './card';

// Colour a change by whether the movement is good news; null means neither direction is
function deltaColor(change: number | null, upIsGood: boolean | null) {
  if (!change || upIsGood === null) return colors.quiet;
  return change > 0 === upIsGood ? colors.good : colors.bad;
}

function DailyBars({ values }: { values: number[] }) {
  const tallest = Math.max(...values, 1);
  return (
    <View style={styles.bars} accessibilityLabel="Daily counts for the last 14 days">
      {values.map((value, index) => (
        <View
          key={index}
          style={[
            styles.bar,
            // The last 7 days are the ones the headline number counts
            { height: Math.max(2, (value / tallest) * 36), opacity: index >= values.length - 7 ? 1 : 0.35 },
          ]}
        />
      ))}
    </View>
  );
}

export function StatTile({ label, trend, upIsGood }: { label: string; trend: Trend; upIsGood: boolean | null }) {
  const change = trend.change_percent;
  const arrow = change === null || change === 0 ? '' : change > 0 ? '▲ ' : '▼ ';

  return (
    <Card style={styles.tile}>
      <Text style={styles.label}>{label}</Text>
      <Text style={styles.value}>{trend.current}</Text>
      <Text style={styles.note}>
        {change === null ? (
          'Last 7 days'
        ) : (
          <>
            <Text style={{ color: deltaColor(change, upIsGood), fontWeight: '600' }}>
              {arrow}
              {Math.abs(change)}%
            </Text>{' '}
            vs prior week
          </>
        )}
      </Text>
      <DailyBars values={trend.daily} />
    </Card>
  );
}

const styles = StyleSheet.create({
  tile: { flex: 1, minWidth: '45%', gap: 2 },
  label: { color: '#334155', fontSize: 13, fontWeight: '600' },
  value: { color: colors.loud, fontSize: 30, fontWeight: '600' },
  note: { color: colors.quiet, fontSize: 12 },
  bars: { flexDirection: 'row', alignItems: 'flex-end', gap: 2, height: 36, marginTop: space.md },
  bar: { flex: 1, backgroundColor: colors.blue, borderRadius: 1 },
});
