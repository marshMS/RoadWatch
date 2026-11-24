import { View, Text, Pressable } from "react-native";
import { router } from "expo-router";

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

            <View className="mb-6 h-24 w-24 items-center justify-center rounded-full bg-red-500/20">
                <Text className="text-5xl text-red-400">✕</Text>
            </View>

            <Text className="text-3xl font-bold text-white">
                Submission Failed
            </Text>

            <Text className="mt-3 text-center text-lg font-semibold text-red-400">
                {verdict}
            </Text>

            <View className="mt-6 w-full rounded-xl border border-gray-700 bg-gray-900 p-4">
                <Text className="mb-2 font-semibold text-white">
                    Reason
                </Text>

                <Text className="text-gray-400">
                    {reason}
                </Text>
            </View>

            <Pressable
                onPress={() =>
                    router.replace(isUncertain ? "/camera" : "/")
                }
                className="mt-10 w-full rounded-xl bg-blue-600 p-4"
            >
                <Text className="text-center font-bold text-white">
                    {isUncertain ? "Retake Photo" : "Back to Map"}
                </Text>
            </Pressable>

        </View>
    );
}