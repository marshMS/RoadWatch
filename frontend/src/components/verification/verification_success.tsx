
import { View, Text, Pressable } from "react-native";
import { router } from "expo-router";
import { colors } from "@/theme/colors";

export default function VerificationSuccess() {
    return (
        <View className="flex-1 items-center justify-center px-6">

            <View
                className="mb-6 h-24 w-24 items-center justify-center rounded-full"
                style={{ backgroundColor: `${colors.success}20` }}
            >
                <Text className="text-5xl" style={{ color: colors.success }}>
                    ✓
                </Text>
            </View>

            <Text className="text-3xl font-bold" style={{ color: colors.ink }}>
                Verified!
            </Text>

            <Text
                className="mt-3 text-center text-lg"
                style={{ color: colors.successInk }}
            >
                Your report was submitted successfully.
            </Text>

            <Text className="mt-3 text-center" style={{ color: colors.muted }}>
                Thank you for helping make our roads safer.
            </Text>

            <Pressable
                onPress={() => router.replace("/")}
                className="mt-10 w-full rounded-xl p-4"
                style={{ backgroundColor: colors.action }}
            >
                <Text className="text-center font-bold" style={{ color: colors.white }}>
                    Back to Map
                </Text>
            </Pressable>

        </View>
    );
}
