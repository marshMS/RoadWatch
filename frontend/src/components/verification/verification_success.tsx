import { View, Text, Pressable } from "react-native";
import { router } from "expo-router";

export default function VerificationSuccess() {
    return (
        <View className="flex-1 items-center justify-center px-6">

            <View className="mb-6 h-24 w-24 items-center justify-center rounded-full bg-green-500/20">
                <Text className="text-5xl text-green-400">✓</Text>
            </View>

            <Text className="text-3xl font-bold text-white">
                Verified!
            </Text>

            <Text className="mt-3 text-center text-lg text-green-400">
                Your report was submitted successfully.
            </Text>

            <Text className="mt-3 text-center text-gray-400">
                Thank you for helping make our roads safer.
            </Text>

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