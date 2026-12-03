import { useEffect, useState } from "react";
import { Image, Pressable, Text, View } from "react-native";
import { useRouter } from "expo-router";
import { ChevronRight, MapPin, X } from "lucide-react-native";

import CategoryBadge from "@/components/my_reports/category_badge";
import { getIncident } from "@/api/incidents";
import { Incident } from "@/types/incident";
import { colors } from "@/theme/colors";
import { LABEL_BY_SLUG } from "./categories";

type Props = {
  incident: Incident;
  onClose: () => void;
};

/** The card at the bottom of the map when an incident's pin is tapped */
export default function IncidentCard({ incident, onClose }: Props) {
  const router = useRouter();

  // The map's list has no photos, so load this incident's photo separately
  const [photo, setPhoto] = useState<string | null>(null);

  useEffect(() => {
    setPhoto(null); // hide the old photo while the new one loads

    async function loadPhoto() {
      try {
        const detail = await getIncident(String(incident.id));
        setPhoto(detail.photo);
      } catch {
        // No photo is fine; the card still shows the rest
      }
    }
    loadPhoto();
  }, [incident.id]);

  return (
    <View className="absolute bottom-6 left-4 right-4 rounded-2xl bg-white shadow-lg">
      <Pressable
        onPress={() => router.push(`/incident/${incident.id}`)}
        className="flex-row items-center p-3 active:opacity-80"
      >
        {/* The photo on the left, or a grey box until it loads */}
        {photo ? (
          <Image source={{ uri: photo }} className="h-24 w-24 rounded-xl bg-disabled-bg" />
        ) : (
          <View className="h-24 w-24 rounded-xl bg-disabled-bg" />
        )}

        {/* The details on the right */}
        <View className="ml-3 flex-1 gap-1.5 pr-8">
          <CategoryBadge category={incident.category} categoryName={LABEL_BY_SLUG[incident.category] ?? "Other"} />

          <Text className="text-body font-bold text-ink" numberOfLines={2}>
            {incident.title}
          </Text>

          <View className="flex-row items-center">
            <MapPin size={13} color={colors.muted} />
            <Text className="ml-1 text-caption text-muted">
              {incident.latitude.toFixed(4)}, {incident.longitude.toFixed(4)}
            </Text>
          </View>

          <View className="flex-row items-center">
            <Text className="text-small font-bold text-action">View details</Text>
            <ChevronRight size={16} color={colors.action} />
          </View>
        </View>
      </Pressable>

      {/* The close button, in the top-right corner */}
      <Pressable
        onPress={onClose}
        hitSlop={12}
        accessibilityLabel="Close"
        className="absolute right-2 top-2 h-8 w-8 items-center justify-center rounded-full bg-surface"
      >
        <X size={16} color={colors.muted} />
      </Pressable>
    </View>
  );
}
