import { useEffect, useState } from "react";
import { ActivityIndicator, StyleSheet, Text, View } from "react-native";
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
    <View style={styles.page}>
      <Stack.Screen options={{ title: incident.title }} />

      <Text style={styles.title}>{incident.title}</Text>
      <Text style={styles.line}>{incident.category_name}</Text>
      <Text style={styles.line}>{incident.description}</Text>
      <Text style={styles.line}>
        Location: {incident.latitude.toFixed(5)}, {incident.longitude.toFixed(5)}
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
