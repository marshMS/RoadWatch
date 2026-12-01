import { useCallback, useState } from "react";
import { ActivityIndicator, FlatList, Text, View } from "react-native";
import { useFocusEffect, useRouter } from "expo-router";

import NoReports from "@/components/my_reports/no_reports";
import ReportCard from "@/components/my_reports/report_card";
import { getMyReports } from "@/api/my_reports";
import { MyReport } from "@/types/incident";
import { getErrorMessage } from "@/utils/errors";
import { colors } from "@/theme/colors";


/** A list of every report the logged-in user has sent */
export default function MyReportsScreen() {
  const router = useRouter();

  const [reports, setReports] = useState<MyReport[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Load the reports every time this screen is shown,
  // so a report marked resolved on the next screen is gone when the user comes back
  useFocusEffect(
    useCallback(() => {
      async function load() {
        try {
          setReports(await getMyReports());
          setError(null);
        } catch (err) {
          setError(getErrorMessage(err));
        } finally {
          setLoading(false);
        }
      }
      load();
    }, [])
  );

  if (loading) {
    return (
      <View className="flex-1 items-center justify-center bg-surface">
        <ActivityIndicator size="large" color={colors.action} />
      </View>
    );
  }

  if (error) {
    return (
      <View className="flex-1 items-center justify-center bg-surface p-6">
        <Text className="text-center text-body text-ink">{error}</Text>
      </View>
    );
  }

  if (reports.length === 0) {
    return <NoReports onReport={() => router.push("/camera")} />;
  }

  return (
    <FlatList
      className="flex-1 bg-surface"
      contentContainerClassName="p-4"
      data={reports}
      keyExtractor={(report) => String(report.id)}
      // The title and the count, above the list
      ListHeaderComponent={
        <View className="mb-4">
          <Text className="text-title-l font-extrabold text-navy">My reports</Text>
          <Text className="mt-1 text-body text-muted">Road problems you have reported</Text>

          <View className="mt-4 flex-row items-center rounded-2xl bg-navy p-4">
            <Text className="text-4xl font-extrabold text-white">{reports.length}</Text>
            <Text className="ml-3 flex-1 text-body text-white">
              {reports.length === 1 ? "report sent" : "reports sent"} to help keep Dhaka's roads safe
            </Text>
          </View>
        </View>
      }
      renderItem={({ item }) => (
        <ReportCard report={item} onPress={() => router.push(`/my-reports/${item.id}`)} />
      )}
    />
  );
}
