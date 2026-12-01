import { useEffect, useState } from "react";
import { ActivityIndicator, Alert, Image, ScrollView, Text, View } from "react-native";
import { useLocalSearchParams, useRouter } from "expo-router";

import Button from "@/components/ui/Button";
import { deleteMyReport, getMyReport } from "@/api/my_reports";
import { MyReport } from "@/types/incident";
import { getErrorMessage } from "@/utils/errors";


/** One of my reports, with a button to mark it resolved */
export default function MyReportDetailScreen() {
  const router = useRouter();
  // The report's id comes from the address, e.g. /my-reports/12
  const { id } = useLocalSearchParams<{ id: string }>();

  const [report, setReport] = useState<MyReport | null>(null);
  const [loading, setLoading] = useState(true);
  const [resolving, setResolving] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Load the report once, when the screen opens
  useEffect(() => {
    async function load() {
      try {
        setReport(await getMyReport(id));
      } catch (err) {
        setError(getErrorMessage(err));
      } finally {
        setLoading(false);
      }
    }
    load();
  }, [id]);

  // Ask first, because a resolved report is removed and can't be brought back
  function confirmResolved() {
    Alert.alert("Is this problem resolved?", "The report will be removed from your reports and the map.", [
      { text: "Cancel", style: "cancel" },
      { text: "Resolved", onPress: handleResolved },
    ]);
  }

  // For now, a resolved report is deleted from the backend
  async function handleResolved() {
    if (!report) return;
    setResolving(true);
    try {
      await deleteMyReport(report.id);
      router.back(); // back to the list, which loads again without this report
    } catch (err) {
      setError(getErrorMessage(err));
      setResolving(false);
    }
  }

  if (loading) {
    return (
      <View className="flex-1 items-center justify-center bg-white">
        <ActivityIndicator size="large" />
      </View>
    );
  }

  // The report couldn't be loaded
  if (!report) {
    return (
      <View className="flex-1 items-center justify-center bg-white p-6">
        <Text className="text-center text-body text-ink">{error}</Text>
      </View>
    );
  }

  return (
    <ScrollView className="flex-1 bg-white" contentContainerClassName="p-5">
      {report.photo ? (
        <Image source={{ uri: report.photo }} className="mb-4 h-56 w-full rounded-xl bg-disabled-bg" />
      ) : null}

      <Text className="mb-4 text-title-l font-bold text-ink">{report.title}</Text>
      <Text className="mb-2 text-body text-ink">{report.category_name}</Text>
      <Text className="mb-2 text-body text-ink">{report.description}</Text>
      <Text className="mb-2 text-body text-muted">
        Location: {report.latitude.toFixed(5)}, {report.longitude.toFixed(5)}
      </Text>

      {/* Shown if marking it resolved fails */}
      {error ? <Text className="my-3 text-body text-danger">{error}</Text> : null}

      <Button title="Resolved report" loading={resolving} onPress={confirmResolved} />
    </ScrollView>
  );
}
