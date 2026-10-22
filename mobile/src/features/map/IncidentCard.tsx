import { Pressable, StyleSheet, Text, View } from "react-native";

import { IncidentFeature } from "./types";

type Props = {
  incident: IncidentFeature;
  onClose: () => void;
};

export default function IncidentCard({ incident, onClose }: Props) {
  const p = incident.properties;
  const lastSeen = new Date(p.last_seen).toLocaleString();

  return (
    <View style={styles.card}>
      <Text style={styles.title}>{p.category_name}</Text>

      <Text style={styles.textLine}>Place: {p.place_name || "Unknown place"}</Text>
      <Text style={styles.textLine}>Status: {p.status_label}</Text>
      <Text style={styles.textLine}>Severity: {p.severity_label}</Text>
      <Text style={styles.textLine}>Reports: {p.report_count}</Text>
      <Text style={styles.textLine}>Last seen: {lastSeen}</Text>

      <Pressable
        onPress={onClose}
        style={({ pressed }) => [styles.closeButton, pressed && styles.closeButtonPressed]}
      >
        <Text style={styles.closeButtonText}>Close</Text>
      </Pressable>
    </View>
  );
}

const styles = StyleSheet.create({
  card: {
    position: "absolute",   // float on top of the map
    left: 16,
    right: 16,
    bottom: 24,
    backgroundColor: "#F7FAFC",
    borderRadius: 12,
    padding: 16,
    elevation: 6,           // Android shadow
    shadowColor: "#000",    // iOS shadow
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.15,
    shadowRadius: 6,
  },
  title: { fontSize: 18, fontWeight: "bold", marginBottom: 12 },
  textLine: { fontSize: 14, marginBottom: 6, color: "#333" },
  closeButton: {
    marginTop: 12,
    backgroundColor: "#007AFF",
    paddingVertical: 10,
    borderRadius: 6,
    alignItems: "center",
  },
  closeButtonPressed: { opacity: 0.8 },
  closeButtonText: { color: "#9AA5B1", fontWeight: "600", fontSize: 16 },
});