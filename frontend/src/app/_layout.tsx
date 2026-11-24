import "../global.css";
import { Stack } from "expo-router";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import Header from "@/components/header/header";


export default function RootLayout() {
    const insets = useSafeAreaInsets();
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
        />
    );
}