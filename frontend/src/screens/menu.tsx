import { useState } from "react";
import { Text, View } from "react-native";
import { useRouter } from "expo-router";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import Button from "@/components/ui/Button";
import { useAuth } from "@/context/AuthContext";

/** The Menu tab: the same things the old side panel had (log in / sign up, or My reports and log out) */
export default function MenuScreen() {
  const router = useRouter();
  const insets = useSafeAreaInsets();
  const { user, logout } = useAuth();
  const [loggingOut, setLoggingOut] = useState(false);

  async function handleLogout() {
    setLoggingOut(true);
    try {
      await logout();
    } finally {
      setLoggingOut(false);
    }
  }

  return (
    <View className="flex-1 gap-6 bg-surface px-4" style={{ paddingTop: insets.top + 16 }}>
      <View className="flex-row items-center gap-3">
        <Text accessibilityRole="header" className="text-title-m font-extrabold text-navy">
          RoadWatch
        </Text>
      </View>

      {user ? (
        <View className="gap-4">
          <View className="gap-1">
            <Text className="text-body font-bold text-ink">{user.full_name}</Text>
            <Text className="text-small text-muted">{user.email}</Text>
          </View>
          <Button title="My reports" onPress={() => router.push("/my-reports")} />
          <Button title="Log out" variant="secondary" loading={loggingOut} onPress={handleLogout} />
        </View>
      ) : (
        <View className="gap-3">
          <Text className="text-body text-muted">Log in to report and track road issues.</Text>
          <Button title="Log in" onPress={() => router.push("/login")} />
          <Button title="Create account" variant="secondary" onPress={() => router.push("/signup")} />
        </View>
      )}
    </View>
  );
}