import { Pressable, Text, View } from "react-native";
import { router } from "expo-router";
import { ArrowLeft } from "lucide-react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { colors } from "@/theme/colors";

/** The top of the Community screen: a back button, the title and a short line under it */
export default function CommunityHeader() {
    // The height of the phone's status bar, so the header starts just below it
    const insets = useSafeAreaInsets();

    return (
        <View className="px-4 pb-2" style={{ paddingTop: insets.top + 8 }}>
            <Pressable
                accessibilityRole="button"
                accessibilityLabel="Go back"
                hitSlop={8}
                onPress={() => router.back()}
                className="h-10 w-10 items-center justify-center rounded-full bg-card shadow-sm active:bg-action-tint"
            >
                <ArrowLeft size={20} color={colors.navy} />
            </Pressable>

            <Text accessibilityRole="header" className="mt-4 text-title-l font-extrabold text-navy">
                Community
            </Text>
            <Text className="mt-1 text-body text-muted">
                Chat with people about the roads in your area
            </Text>
        </View>
    );
}
