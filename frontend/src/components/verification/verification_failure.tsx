
import { View, Text, Pressable } from "react-native";
import { router } from "expo-router";
import { colors } from "@/theme/colors";

type VerificationFailureProps = {
    reason: string;
    verdict: "MISMATCH" | "UNCERTAIN";
};

export default function VerificationFailure({
    reason,
    verdict,
}: VerificationFailureProps) {
    const isUncertain = verdict === "UNCERTAIN";

    return (
        <View className="flex-1 items-center justify-center px-6">

            <View
                className="mb-6 h-24 w-24 items-center justify-center rounded-full"
                style={{ backgroundColor: `${colors.danger}20` }}
            >
                <Text className="text-5xl" style={{ color: colors.danger }}>
                    ✕
                </Text>
            </View>

            <Text className="text-3xl font-bold" style={{ color: colors.ink }}>
                Submission Failed
            </Text>

            <Text
                className="mt-3 text-center text-lg font-semibold"
                style={{ color: isUncertain ? colors.warningInk : colors.danger }}
            >
                {verdict}
            </Text>

            <View
                className="mt-6 w-full rounded-xl border p-4"
                style={{
                    borderColor: colors.line,
                    backgroundColor: colors.card,
                }}
            >
                <Text className="mb-2 font-semibold" style={{ color: colors.ink }}>
                    Reason
                </Text>

                <Text style={{ color: colors.muted }}>
                    {reason}
                </Text>
            </View>

            <Pressable
                onPress={() =>
                    router.replace(isUncertain ? "/camera" : "/")
                }
                className="mt-10 w-full rounded-xl p-4"
                style={{ backgroundColor: colors.action }}
            >
                <Text className="text-center font-bold" style={{ color: colors.white }}>
                    {isUncertain ? "Retake Photo" : "Back to Map"}
                </Text>
            </Pressable>

        </View>
    );
}
