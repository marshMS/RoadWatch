import { Pressable, StyleSheet, Text, View } from "react-native";
import { useRouter } from "expo-router";

import { IncidentFeature } from "./types";
import { COLOR_BY_SLUG } from "./categories";

type Props = {
  incident: IncidentFeature;
  onClose: () => void;
};

const STATUS_COLORS: Record<string, string> = {
  unconfirmed: "#F59E0B",
  confirmed: "#D92D20",
  resolved: "#16A34A",
  expired: "#6B7280",
};

const SEVERITY_COLORS: Record<number, string> = {
  1: "#16A34A",
  2: "#F59E0B",
  3: "#D92D20",
};

function timeAgo(iso: string): string {
  const minutes = Math.round((Date.now() - new Date(iso).getTime()) / 60000);
  if (minutes < 1) return "just now";
  if (minutes < 60) return `${minutes} min ago`;
  const hours = Math.round(minutes / 60);
  if (hours < 24) return `${hours} h ago`;
  return `${Math.round(hours / 24)} d ago`;
}

function Pill({ label, color }: { label: string; color: string }) {
  return (
    <View style={[styles.pill, { backgroundColor: color + "22" }]}>
      <View style={[styles.pillDot, { backgroundColor: color }]} />
      <Text style={[styles.pillText, { color }]}>{label}</Text>
    </View>
  );
}

export default function IncidentCard({ incident, onClose }: Props) {
  const router = useRouter();
  const p = incident.properties;
  const accent = COLOR_BY_SLUG[p.category] ?? "#868e96";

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
            <Text style={[styles.category, { color: accent }]}>{p.category_name}</Text>
            <Text style={styles.place} numberOfLines={1}>
              {p.place_name || "Unknown place"}
            </Text>
          </View>

          <Pressable onPress={onClose} hitSlop={12} style={styles.closeButton}>
            <Text style={styles.closeText}>✕</Text>
          </Pressable>
        </View>

        <View style={styles.pillRow}>
          <Pill label={p.status_label} color={STATUS_COLORS[p.status] ?? "#6B7280"} />
          <Pill label={`${p.severity_label} severity`} color={SEVERITY_COLORS[p.severity] ?? "#6B7280"} />
        </View>

        <View style={styles.footerRow}>
          <Text style={styles.meta}>
            {p.report_count} {p.report_count === 1 ? "report" : "reports"} · {timeAgo(p.last_seen)}
          </Text>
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
  pillRow: { flexDirection: "row", gap: 8, marginTop: 10 },
  pill: { flexDirection: "row", alignItems: "center", paddingHorizontal: 10, paddingVertical: 4, borderRadius: 999 },
  pillDot: { width: 8, height: 8, borderRadius: 4, marginRight: 6 },
  pillText: { fontSize: 13, fontWeight: "600" },
  footerRow: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", marginTop: 12 },
  meta: { fontSize: 13, color: "#6B7280" },
  details: { fontSize: 14, fontWeight: "700" },
});