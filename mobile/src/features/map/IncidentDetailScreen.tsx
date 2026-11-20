import { useEffect, useState } from "react";
import { ActivityIndicator, StyleSheet, Text, View } from "react-native";
import { Stack, useLocalSearchParams } from "expo-router";
import { IncidentFeature } from "./types";

const API_URL = process.env.EXPO_PUBLIC_API_URL;

export default function IncidentDetailScreen() {
    const { id} = useLocalSearchParams<{ id: string}>();

    const [incident, setIncident] = useState<IncidentFeature | null>(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);

    useEffect(() => {
        async function load() {
            try {
            const response = await fetch(`${API_URL}/api/incidents/${id}/`);

            if (!response.ok) {
                if(response.status === 404) {
                    setError('Incident not found');
                }
                else {
                    setError('Could not load this incident');
                }
                return;
            }

            const data = await response.json();
            setIncident(data);
        }
        catch (err) {
            setError('Could not reach the server');
        }
        finally {
            setLoading(false);
        }
    }
    load();
    }, [id]);

    if (loading) return <ActivityIndicator style={styles.center} size="large" />;
    if (error) return <Text style={styles.center}>{error}</Text>;
    if (!incident) return null;

    const p = incident.properties;
    const [longitude, latitude] = incident.geometry.coordinates;

    return ( 
    <View style={styles.page}>
      <Stack.Screen options={{ title: p.category_name }} />

      <Text style={styles.title}>{p.category_name}</Text>
      <Text style={styles.line}>Place: {p.place_name || "Unknown place"}</Text>
      <Text style={styles.line}>Status: {p.status_label}</Text>
      <Text style={styles.line}>Severity: {p.severity_label}</Text>
      <Text style={styles.line}>Reports: {p.report_count}</Text>
      <Text style={styles.line}>First seen: {new Date(p.first_seen).toLocaleString()}</Text>
      <Text style={styles.line}>Last seen: {new Date(p.last_seen).toLocaleString()}</Text>
      <Text style={styles.line}>
        Location: {latitude.toFixed(5)}, {longitude.toFixed(5)}
      </Text>
    </View>
  );
}


const styles = StyleSheet.create({
  page: { flex: 1, padding: 20, backgroundColor: "white" },
  center: { flex: 1, textAlign: "center", marginTop: 40 },
  title: { fontSize: 22, fontWeight: "bold", marginBottom: 16 },
  line: { fontSize: 15, marginBottom: 8, color: "#333" },
});