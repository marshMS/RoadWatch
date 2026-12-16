
import { View, Text, Pressable } from "react-native";
import { router } from "expo-router";
import { colors } from "@/theme/colors";

type VerificationErrorProps = {
    message: string;
};

export default function VerificationError({
    message,
}: VerificationErrorProps) {
    return (
        <View className="flex-1 items-center justify-center px-6">

            <View
                className="mb-6 h-24 w-24 items-center justify-center rounded-full"
                style={{ backgroundColor: `${colors.warning}20` }}
            >
                <Text className="text-5xl" style={{ color: colors.warning }}>
                    !
                </Text>
            </View>

            <Text className="text-3xl font-bold" style={{ color: colors.ink }}>
                Verification Failed
            </Text>

            <Text className="mt-3 text-center" style={{ color: colors.muted }}>
                We couldn't verify your report because of a connection problem.
            </Text>

            <View
                className="mt-6 w-full rounded-xl border p-4"
                style={{
                    borderColor: colors.line,
                    backgroundColor: colors.card,
                }}
            >
                <Text style={{ color: colors.muted }}>
                    {message}
                </Text>
            </View>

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
