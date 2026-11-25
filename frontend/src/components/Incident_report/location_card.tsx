import { useEffect, useState } from "react";
import { ActivityIndicator, Text, View } from "react-native";
import * as Location from "expo-location";

import Button from "@/components/ui/Button";
import { colors } from "@/theme/colors";

export type Coordinates = {
    latitude: number;
    longitude: number;
};

type Props = {
    location: Coordinates | null;
    error?: string;
    onFound: (location: Coordinates) => void;
};

async function findLocation() {
    const permission = await Location.requestForegroundPermissionsAsync();
    if (!permission.granted) {
        throw new Error("Allow location access so we know where the problem is.");
    }

    const position = await Location.getCurrentPositionAsync({
        accuracy: Location.Accuracy.Balanced,
    });
    return { latitude: position.coords.latitude, longitude: position.coords.longitude };
}

/** Finds where the user is, using the phone's GPS */
export default function LocationCard({ location, error, onFound }: Props) {
    const [problem, setProblem] = useState("");
    const [attempt, setAttempt] = useState(1);

    // Look for the location when the form opens, and again on "Try again"
    useEffect(() => {
        let active = true;

        findLocation()
            .then((found) => {
                if (active) onFound(found);
            })
            .catch((err) => {
                if (!active) return;
                setProblem(err instanceof Error ? err.message : "Couldn't find your location.");
            });

        return () => {
            active = false;
        };
    }, [attempt, onFound]);

    function tryAgain() {
        setProblem("");
        setAttempt(attempt + 1);
    }

    return (
        <View className="gap-2">
            <Text className="text-small font-bold text-ink">Location</Text>

            <View className="gap-2 rounded-btn border border-field bg-card p-3">
                {location ? (
                    <Text className="text-body text-ink">
                        {location.latitude.toFixed(5)}, {location.longitude.toFixed(5)}
                    </Text>
                ) : problem ? (
                    <>
                        <Text className="text-small text-danger-ink">{problem}</Text>
                        <Button title="Try again" variant="secondary" size="small" onPress={tryAgain} />
                    </>
                ) : (
                    <View className="flex-row items-center gap-2">
                        <ActivityIndicator color={colors.action} />
                        <Text className="text-body text-muted">Finding your location...</Text>
                    </View>
                )}
            </View>

            {error ? <Text className="text-caption text-danger-ink">{error}</Text> : null}
        </View>
    );
}
