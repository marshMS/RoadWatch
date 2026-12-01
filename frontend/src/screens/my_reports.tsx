import { useCallback, useState } from "react";
import { ActivityIndicator, FlatList, Image, Pressable, Text, View } from "react-native";
import { useFocusEffect, useRouter } from "expo-router";

import Button from "@/components/ui/Button";
import { getMyReports } from "@/api/my_reports";
import { MyReport } from "@/types/incident";
import { getErrorMessage } from "@/utils/errors";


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
      <View className="flex-1 items-center justify-center bg-white">
        <ActivityIndicator size="large" />
      </View>
    );
  }

  if (error) {
    return (
      <View className="flex-1 items-center justify-center bg-white p-6">
        <Text className="text-center text-body text-ink">{error}</Text>
      </View>
    );
  }

  // No reports yet
  if (reports.length === 0) {
    return (
      <View className="flex-1 justify-center gap-3 bg-white p-6">
        <Text className="text-center text-title-l font-bold text-ink">No reports yet</Text>
        <Text className="text-center text-body text-muted">
          When you report a road problem, it will show up here.
        </Text>
        <Button title="Report a problem" onPress={() => router.push("/camera")} />
      </View>
    );
  }

  return (
    <FlatList
      className="flex-1 bg-white"
      contentContainerClassName="p-4"
      data={reports}
      keyExtractor={(report) => String(report.id)}
      ListHeaderComponent={
        <Text className="mb-4 text-title-l font-bold text-ink">My reports ({reports.length})</Text>
      }
      renderItem={({ item }) => (
        // Tapping a report opens it
        <Pressable
          className="mb-3 flex-row items-center rounded-xl border border-field p-3"
          onPress={() => router.push(`/my-reports/${item.id}`)}
        >
          {item.photo ? (
            <Image source={{ uri: item.photo }} className="mr-3 h-16 w-16 rounded-lg bg-disabled-bg" />
          ) : null}
          <View className="flex-1">
            <Text className="text-body font-bold text-ink">{item.title}</Text>
            <Text className="mt-1 text-small text-muted">{item.category_name}</Text>
          </View>
        </Pressable>
      )}
    />
  );
}
