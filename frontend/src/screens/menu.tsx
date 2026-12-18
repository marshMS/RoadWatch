import { useState } from "react";
import { ScrollView, Text } from "react-native";
import { useRouter } from "expo-router";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { ClipboardList } from "lucide-react-native";

import HowItWorks from "@/components/menu/how_it_works";
import MenuRow from "@/components/menu/menu_row";
import ProfileCard from "@/components/menu/profile_card";
import WelcomeCard from "@/components/menu/welcome_card";
import Button from "@/components/ui/Button";
import { useAuth } from "@/context/AuthContext";
import { colors } from "@/theme/colors";

/** The Menu tab: profile (or log in / sign up), My reports, how the app works, and log out */
export default function MenuScreen() {
  const router = useRouter();
  const insets = useSafeAreaInsets(); // space taken by the phone's status bar
  const { user, logout } = useAuth(); // user is null when nobody is logged in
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
    <ScrollView
      className="flex-1 bg-surface"
      contentContainerStyle={{ paddingTop: insets.top + 16, paddingBottom: 32, paddingHorizontal: 16, gap: 24 }}
    >
      <Text accessibilityRole="header" className="text-title-l font-extrabold text-navy">
        Menu
      </Text>

      {/* Logged in: profile and My reports. Guest: log in / sign up. */}
      {user ? (
        <>
          <ProfileCard name={user.full_name} email={user.email} phone={user.phone} />
          <MenuRow
            icon={<ClipboardList size={22} color={colors.action} />}
            title="My reports"
            description="Track the issues you reported"
            onPress={() => router.push("/my-reports")}
          />
        </>
      ) : (
        <WelcomeCard onLogin={() => router.push("/login")} onSignup={() => router.push("/signup")} />
      )}

      <HowItWorks />

      {/* Log out is only shown when someone is logged in */}
      {user ? <Button title="Log out" variant="secondary" loading={loggingOut} onPress={handleLogout} /> : null}

      <Text className="text-center text-caption text-muted">RoadWatch · Version 1.0.0</Text>
    </ScrollView>
  );
}
