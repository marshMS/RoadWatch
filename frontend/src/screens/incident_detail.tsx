import { useEffect, useState } from "react";
import { ActivityIndicator, Image, ScrollView, StyleSheet, Text } from "react-native";
import { Stack, useLocalSearchParams } from "expo-router";
import { isAxiosError } from "axios";

import { IncidentDetail } from "@/types/incident";
import { getIncident } from "@/api/incidents";


export default function IncidentDetailScreen() {
    const { id} = useLocalSearchParams<{ id: string}>();

    const [incident, setIncident] = useState<IncidentDetail | null>(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);

    useEffect(() => {
        async function load() {
            try {
                setIncident(await getIncident(id));
            } catch (err) {
                const notFound = isAxiosError(err) && err.response?.status === 404;
                setError(notFound ? 'Incident not found' : 'Could not load this incident');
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

    return ( 
    <ScrollView style={styles.page}>
      <Stack.Screen options={{ title: incident.title }} />

      {incident.photo ? (
        <Image source={{ uri: incident.photo }} style={styles.photo} accessibilityLabel="Photo of the problem" />
      ) : null}
      <Text style={styles.title}>{incident.title}</Text>
      <Text style={styles.line}>{incident.category_name}</Text>
      <Text style={styles.line}>{incident.description}</Text>
      <Text style={styles.line}>
        Location: {incident.latitude.toFixed(5)}, {incident.longitude.toFixed(5)}
      </Text>
    </ScrollView>
  );
}


const styles = StyleSheet.create({
  page: { flex: 1, padding: 20, backgroundColor: "white" },
  center: { flex: 1, textAlign: "center", marginTop: 40 },
  photo: { width: "100%", height: 220, borderRadius: 12, marginBottom: 16, backgroundColor: "#E4E9EF" },
  title: { fontSize: 22, fontWeight: "bold", marginBottom: 16 },
  line: { fontSize: 15, marginBottom: 8, color: "#333" },
});
