import "../global.css";
import { Stack } from "expo-router";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { AuthProvider, useAuth } from "@/context/AuthContext";
import { colors } from "@/theme/colors";
import { StatusBar } from "expo-status-bar";

function RootNavigator() {
  const insets = useSafeAreaInsets();
  const { isAuthenticated } = useAuth();
  return (
    <Stack
      screenOptions={{
        contentStyle: {
          backgroundColor: "#09090B",
          paddingBottom: insets.bottom,
        },
      }}
    >
      {/* The tabs (Home feed, Map, ..., Menu); the tab bar keeps clear of the phone's bottom bar itself */}
      <Stack.Screen
        name="(tabs)"
        options={{ headerShown: false, contentStyle: { backgroundColor: colors.surface } }}
      />

      {/* Only while logged out; after login the user is sent back to the map */}
      <Stack.Protected guard={!isAuthenticated}>
        <Stack.Screen name="login" options={authOptions} />
        <Stack.Screen name="signup" options={authOptions} />
      </Stack.Protected>

      {/* Only while logged in */}
      <Stack.Protected guard={isAuthenticated}>
        {/* The camera fills the whole screen; it has its own close button */}
        <Stack.Screen name="camera" options={{ headerShown: false }} />
        {/* The report form has its own title and back button */}
        <Stack.Screen name="report" options={{ headerShown: false }} />
        {/* Community has its own back button and title */}
        <Stack.Screen name="community" options={{ headerShown: false }} />
        <Stack.Screen
          name="ai-chat"
          options={{
            headerShown: false,
            contentStyle: {
                backgroundColor: colors.surface,
                paddingBottom: insets.bottom,
            },
          }}
        />
        {/* My reports have their own back button */}
        <Stack.Screen name="my-reports/index" options={{ headerShown: false }} />
        <Stack.Screen name="my-reports/[id]" options={{ headerShown: false }} />
        {/* Camera, then the AI's answer; full screen like the camera */}
        <Stack.Screen name="resolve/[id]" options={{ headerShown: false }} />
      </Stack.Protected>
    </Stack>
  );
}

// These screens have their own light background and safe area
const authOptions = {
  headerShown: false,
  contentStyle: { backgroundColor: colors.surface },
};

export default function RootLayout() {
  return (
    <AuthProvider>
      <StatusBar style="dark" />
      <RootNavigator />
    </AuthProvider>
  );
}
