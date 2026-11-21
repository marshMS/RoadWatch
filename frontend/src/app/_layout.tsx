import "../global.css";
import { Stack } from "expo-router";
import Header from "@/components/header/header";


export default function RootLayout() {
    return (
        <Stack
            screenOptions={{
                header: () => <Header />,
                headerShown: true,
                contentStyle: {
                    backgroundColor: "#09090B",
                },
            }}
        />
    );
}