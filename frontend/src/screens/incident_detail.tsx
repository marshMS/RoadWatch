import { useCallback, useState } from "react";
import { ActivityIndicator, Image, Linking, ScrollView, Text, View } from "react-native";
import { Stack, useFocusEffect, useLocalSearchParams, useRouter } from "expo-router";
import { isAxiosError } from "axios";
import { MapPin, Tag } from "lucide-react-native";

import Banner from "@/components/ui/Banner";
import Button from "@/components/ui/Button";
import CategoryBadge from "@/components/my_reports/category_badge";
import DetailRow from "@/components/my_reports/detail_row";
import { getIncident } from "@/api/incidents";
import { useAuth } from "@/context/AuthContext";
import { IncidentDetail } from "@/types/incident";
import { colors } from "@/theme/colors";


/** One incident from the map, with its photo and details */
export default function IncidentDetailScreen() {
  const router = useRouter();
  const { isAuthenticated } = useAuth();
  // The incident's id comes from the address, e.g. /incident/12
  const { id } = useLocalSearchParams<{ id: string }>();

  const [incident, setIncident] = useState<IncidentDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Load the incident every time this screen is shown,
  // so it shows "resolved" straight after coming back from the resolve screen
  useFocusEffect(
    useCallback(() => {
      async function load() {
        try {
          setIncident(await getIncident(id));
        } catch (err) {
          const notFound = isAxiosError(err) && err.response?.status === 404;
          setError(notFound ? "This incident was not found." : "Could not load this incident.");
        } finally {
          setLoading(false);
        }
      }
      load();
    }, [id])
  );

  // Resolving needs an account, so logged-out users log in first
  function openResolve() {
    router.push(isAuthenticated ? `/resolve/${id}` : "/login");
  }

  // Opens the place in Google Maps (or the phone's map app)
  function openInMaps() {
    if (!incident) return;
    Linking.openURL(`https://www.google.com/maps/search/?api=1&query=${incident.latitude},${incident.longitude}`);
  }

  if (loading) {
    return (
      <View className="flex-1 items-center justify-center bg-surface">
        <Stack.Screen options={{ title: "Incident" }} />
        <ActivityIndicator size="large" color={colors.action} />
      </View>
    );
  }

  // The incident couldn't be loaded
  if (!incident) {
    return (
      <View className="flex-1 justify-center bg-surface p-6">
        <Stack.Screen options={{ title: "Incident" }} />
        <Banner variant="error" message={error ?? "Something went wrong."} />
      </View>
    );
  }

  return (
    <ScrollView className="flex-1 bg-surface" contentContainerClassName="pb-8">
      <Stack.Screen options={{ title: "Incident" }} />

      {/* The photo, across the whole width */}
      {incident.photo ? (
        <Image
          source={{ uri: incident.photo }}
          className="h-72 w-full bg-disabled-bg"
          accessibilityLabel="Photo of the problem"
        />
      ) : (
        <View className="h-40 w-full bg-disabled-bg" />
      )}

      {/* A white card that slides up over the bottom of the photo */}
      <View className="-mt-6 rounded-t-3xl bg-white px-5 pb-6 pt-5">
        <CategoryBadge category={incident.category} categoryName={incident.category_name} />
        <Text className="mt-3 text-title-l font-extrabold text-navy">{incident.title}</Text>

        <View className="mt-3">
          <DetailRow icon={<Tag size={18} color={colors.action} />} label="Category" value={incident.category_name} />
          <DetailRow
            icon={<MapPin size={18} color={colors.action} />}
            label="Location"
            value={`${incident.latitude.toFixed(5)}, ${incident.longitude.toFixed(5)}`}
          />
        </View>

        <Text className="mb-2 mt-4 text-small font-bold uppercase text-muted">Description</Text>
        <View className="rounded-2xl bg-surface p-4">
          <Text className="text-body text-ink">{incident.description}</Text>
        </View>
      </View>

      <View className="mt-4 gap-3 px-5">
        {incident.resolved ? (
          <Banner variant="success" message="This problem has been fixed." />
        ) : (
          <>
            <Banner variant="info" message="Reported by a RoadWatch user. Take care when passing this place." />
            {/* Opens the camera; the AI checks the new photo shows the problem fixed */}
            <Button title="It's fixed — resolve it" onPress={openResolve} />
          </>
        )}
        <Button title="Open in Google Maps" variant="secondary" onPress={openInMaps} />
      </View>
    </ScrollView>
  );
}
