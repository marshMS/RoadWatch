import { View, Text, Pressable } from "react-native";
import { router } from "expo-router";

type VerificationErrorProps = {
    message: string;
};

export default function VerificationError({
    message,
}: VerificationErrorProps) {
    return (
        <View className="flex-1 items-center justify-center px-6">

            <View className="mb-6 h-24 w-24 items-center justify-center rounded-full bg-yellow-500/20">
                <Text className="text-5xl text-yellow-400">!</Text>
            </View>

            <Text className="text-3xl font-bold text-white">
                Verification Failed
            </Text>

            <Text className="mt-3 text-center text-gray-400">
                {"We couldn't verify your report because of a connection problem."}
            </Text>

            <View className="mt-6 w-full rounded-xl border border-gray-700 bg-gray-900 p-4">
                <Text className="text-gray-400">
                    {message}
                </Text>
            </View>

            <Pressable
                onPress={() => router.replace("/")}
                className="mt-10 w-full rounded-xl bg-blue-600 p-4"
            >
                <Text className="text-center font-bold text-white">
                    Back to Map
                </Text>
            </Pressable>

        </View>
    );
}
