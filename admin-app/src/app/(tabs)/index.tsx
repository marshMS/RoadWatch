import { RefreshControl, ScrollView, StyleSheet, Text, View } from 'react-native';

import { Card, CardTitle } from '@/components/card';
import { RecentChanges, WaitingLongest } from '@/components/lists';
import { StatTile } from '@/components/stat-tile';
import { ErrorMessage, Loading } from '@/components/states';
import { StatusBreakdown } from '@/components/status-breakdown';
import { fetchDashboard } from '@/lib/api';
import { percent, timeAgo } from '@/lib/format';
import { useApi } from '@/lib/use-api';
import { useSession } from '@/lib/session';
import { colors, space } from '@/theme';

export default function Dashboard() {
  const { username } = useSession();
  const { data, error, loading, refreshing, refresh } = useApi(fetchDashboard);

  if (loading) return <Loading />;
  if (!data) return <ErrorMessage message={error ?? 'No data.'} onRetry={refresh} />;

  const waiting = data.pending_reports;

  return (
    <ScrollView
      style={styles.screen}
      contentContainerStyle={styles.content}
      refreshControl={<RefreshControl refreshing={refreshing} onRefresh={refresh} tintColor={colors.blue} />}>
      {error && <Text style={styles.stale}>Could not refresh: {error}</Text>}

      <Card>
        <CardTitle>{`Welcome back, ${username ?? 'administrator'}`}</CardTitle>
        <Text style={styles.hero}>{waiting}</Text>
        <Text style={styles.heroNote}>
          {waiting === 0
            ? 'The review queue is clear. New reports will show up here.'
            : `${waiting === 1 ? 'report is' : 'reports are'} waiting for review. The oldest arrived ${timeAgo(data.oldest_pending_at ?? new Date().toISOString())}.`}
        </Text>
      </Card>

      <View style={styles.grid}>
        <StatTile label="New reports" trend={data.new_reports} upIsGood={null} />
        <StatTile label="Reviewed" trend={data.reviewed} upIsGood />
        <StatTile label="New incidents" trend={data.new_incidents} upIsGood={null} />
        <StatTile label="Resolved" trend={data.resolved} upIsGood />
      </View>

      <StatusBreakdown rows={data.incidents_by_status} total={data.incident_total} />

      <Card>
        <CardTitle>Review quality</CardTitle>
        <View style={styles.rates}>
          <View style={styles.rate}>
            <Text style={styles.rateValue}>{percent(data.ai_agreement.percent)}</Text>
            <Text style={styles.rateLabel}>AI agreement</Text>
            <Text style={styles.rateNote}>of {data.ai_agreement.total} finished checks</Text>
          </View>
          <View style={styles.rate}>
            <Text style={styles.rateValue}>{percent(data.acceptance.percent)}</Text>
            <Text style={styles.rateLabel}>Acceptance rate</Text>
            <Text style={styles.rateNote}>of {data.acceptance.total} reviewed reports</Text>
          </View>
        </View>
      </Card>

      <WaitingLongest reports={data.oldest_pending} />
      <RecentChanges changes={data.recent_changes} />
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  screen: { flex: 1, backgroundColor: colors.background },
  content: { padding: space.lg, gap: space.lg },
  stale: { color: colors.bad, fontSize: 13 },
  hero: { color: colors.loud, fontSize: 48, fontWeight: '600' },
  heroNote: { color: colors.quiet, fontSize: 14, lineHeight: 20 },
  grid: { flexDirection: 'row', flexWrap: 'wrap', gap: space.lg },
  rates: { flexDirection: 'row', gap: space.lg },
  rate: { flex: 1, gap: 2 },
  rateValue: { color: colors.loud, fontSize: 24, fontWeight: '600' },
  rateLabel: { color: '#334155', fontSize: 13, fontWeight: '600' },
  rateNote: { color: colors.quiet, fontSize: 12 },
});
