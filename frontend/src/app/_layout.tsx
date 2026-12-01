import "../global.css";
import { Stack } from "expo-router";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import Header from "@/components/header/header";
import { AuthProvider, useAuth } from "@/context/AuthContext";
import { colors } from "@/theme/colors";


function RootNavigator() {
    const insets = useSafeAreaInsets();
    const { isAuthenticated } = useAuth();
    return (
        <Stack
            screenOptions={{
                header: () => <Header />,
                headerShown: true,
                contentStyle: {
                    backgroundColor: "#09090B",
                    paddingBottom: insets.bottom,
                },
            }}
        >
            {/* Only while logged out; after login the user is sent back to the map */}
            <Stack.Protected guard={!isAuthenticated}>
                <Stack.Screen name="login" options={authOptions} />
                <Stack.Screen name="signup" options={authOptions} />
            </Stack.Protected>

            {/* Only while logged in */}
            <Stack.Protected guard={isAuthenticated}>
                <Stack.Screen name="camera" />
                <Stack.Screen name="report" />
                <Stack.Screen name="my-reports/index" />
                <Stack.Screen name="my-reports/[id]" />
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
            <RootNavigator />
        </AuthProvider>
    );
}
