import { ReactNode, useCallback, useState } from "react";
import { ActivityIndicator, FlatList, Text, View } from "react-native";
import { useFocusEffect, useRouter } from "expo-router";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import NoReports from "@/components/my_reports/no_reports";
import ReportCard from "@/components/my_reports/report_card";
import BackButton from "@/components/ui/BackButton";
import { getMyReports } from "@/api/my_reports";
import { MyReport } from "@/types/incident";
import { getErrorMessage } from "@/utils/errors";
import { colors } from "@/theme/colors";


/** A list of every report the logged-in user has sent */
export default function MyReportsScreen() {
  const router = useRouter();
  // The height of the phone's status bar
  const insets = useSafeAreaInsets();

  const [reports, setReports] = useState<MyReport[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Load the reports every time this screen is shown,
  // so a report resolved on the next screen shows as resolved when the user comes back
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
      <Page>
        <View className="flex-1 items-center justify-center">
          <ActivityIndicator size="large" color={colors.action} />
        </View>
      </Page>
    );
  }

  if (error) {
    return (
      <Page>
        <View className="flex-1 items-center justify-center p-6">
          <Text className="text-center text-body text-ink">{error}</Text>
        </View>
      </Page>
    );
  }

  if (reports.length === 0) {
    return (
      <Page>
        <NoReports onReport={() => router.push("/camera")} />
      </Page>
    );
  }

  return (
    <Page>
      <FlatList
        className="flex-1"
        contentContainerClassName="p-4"
        // Start below the status bar and the floating back button; the list scrolls under the button
        contentContainerStyle={{ paddingTop: insets.top + 64 }}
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
    </Page>
  );
}

/** The screen's background, with the back button floating over the top-left corner */
function Page({ children }: { children: ReactNode }) {
  return (
    <View className="flex-1 bg-surface">
      {children}
      <BackButton />
    </View>
  );
}
