import { useEffect, useState } from "react";
import { ActivityIndicator, Alert, Image, ScrollView, Text, View } from "react-native";
import { useLocalSearchParams, useRouter } from "expo-router";
import { MapPin, Tag } from "lucide-react-native";

import Button from "@/components/ui/Button";
import CategoryBadge from "@/components/my_reports/category_badge";
import DetailRow from "@/components/my_reports/detail_row";
import { deleteMyReport, getMyReport } from "@/api/my_reports";
import { MyReport } from "@/types/incident";
import { getErrorMessage } from "@/utils/errors";
import { colors } from "@/theme/colors";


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
      <View className="flex-1 items-center justify-center bg-surface">
        <ActivityIndicator size="large" color={colors.action} />
      </View>
    );
  }

  // The report couldn't be loaded
  if (!report) {
    return (
      <View className="flex-1 items-center justify-center bg-surface p-6">
        <Text className="text-center text-body text-ink">{error}</Text>
      </View>
    );
  }

  return (
    <ScrollView className="flex-1 bg-surface" contentContainerClassName="pb-8">
      {/* The photo, across the whole width */}
      {report.photo ? (
        <Image source={{ uri: report.photo }} className="h-72 w-full bg-disabled-bg" />
      ) : (
        <View className="h-40 w-full bg-disabled-bg" />
      )}

      {/* A white card that slides up over the bottom of the photo */}
      <View className="-mt-6 rounded-t-3xl bg-white px-5 pb-6 pt-5">
        <CategoryBadge category={report.category} categoryName={report.category_name} />
        <Text className="mt-3 text-title-l font-extrabold text-navy">{report.title}</Text>

        <View className="mt-3">
          <DetailRow icon={<Tag size={18} color={colors.action} />} label="Category" value={report.category_name} />
          <DetailRow
            icon={<MapPin size={18} color={colors.action} />}
            label="Location"
            value={`${report.latitude.toFixed(5)}, ${report.longitude.toFixed(5)}`}
          />
        </View>

        <Text className="mb-2 mt-4 text-small font-bold uppercase text-muted">Description</Text>
        <View className="rounded-2xl bg-surface p-4">
          <Text className="text-body text-ink">{report.description}</Text>
        </View>
      </View>

      <View className="mt-4 px-5">
        {/* Shown if marking it resolved fails */}
        {error ? <Text className="mb-3 text-body text-danger">{error}</Text> : null}

        <Button title="Resolved report" loading={resolving} onPress={confirmResolved} />
        <Text className="mt-2 text-center text-small text-muted">
          Tap this when the problem has been fixed.
        </Text>
      </View>
    </ScrollView>
  );
}
