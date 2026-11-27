import { Pressable, StyleSheet, Text, View } from "react-native";
import { useRouter } from "expo-router";

import { Incident } from "@/types/incident";
import { COLOR_BY_SLUG, LABEL_BY_SLUG } from "./categories";

type Props = {
  incident: Incident;
  onClose: () => void;
};

export default function IncidentCard({ incident, onClose }: Props) {
  const router = useRouter();
  const accent = COLOR_BY_SLUG[incident.category] ?? "#868e96";

  return (
  <View style={styles.card}>
    <Pressable
      onPress={() => router.push(`/incident/${incident.id}`)}
      style={styles.inner}
      className="active:opacity-90"
    >
      <View style={[styles.accent, { backgroundColor: accent }]} />

      <View style={styles.body}>
        <View style={styles.headerRow}>
          <View style={{ flex: 1 }}>
            <Text style={[styles.category, { color: accent }]}>{LABEL_BY_SLUG[incident.category]}</Text>
            <Text style={styles.place} numberOfLines={1}>
              {incident.title}
            </Text>
          </View>

          <Pressable onPress={onClose} hitSlop={12} style={styles.closeButton}>
            <Text style={styles.closeText}>✕</Text>
          </Pressable>
        </View>

        <View style={styles.footerRow}>
          <Text style={[styles.details, { color: accent }]}>Details ›</Text>
        </View>
      </View>
    </Pressable>
  </View>
);

 
}

const styles = StyleSheet.create({
  card: {
    position: "absolute",
    left: 16,
    right: 16,
    bottom: 24,
    backgroundColor: "white",
    borderRadius: 14,
    overflow: "hidden",
    elevation: 6,
    shadowColor: "#000",
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.15,
    shadowRadius: 6,
  },
  inner: { flexDirection: "row" },
  accent: { width: 6 },
  body: { flex: 1, padding: 14 },
  headerRow: { flexDirection: "row", alignItems: "flex-start" },
  category: { fontSize: 13, fontWeight: "700", textTransform: "uppercase", letterSpacing: 0.5 },
  place: { fontSize: 18, fontWeight: "600", color: "#111827", marginTop: 2 },
  closeButton: { paddingLeft: 12 },
  closeText: { fontSize: 18, color: "#9CA3AF" },
  footerRow: { flexDirection: "row", justifyContent: "flex-end", marginTop: 12 },
  details: { fontSize: 14, fontWeight: "700" },
});
