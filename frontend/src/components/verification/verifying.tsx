import { View, Text, ActivityIndicator } from "react-native";

export default function Verifying() {
    return (
        <View className="flex-1 items-center justify-center px-6">
            <ActivityIndicator size="large" color="#3B82F6" />

            <Text className="mt-6 text-2xl font-bold text-white">
                AI is verifying your report
            </Text>

            <Text className="mt-3 text-center text-gray-400">
                Please wait while we analyze your image
                and check the selected incident category.
            </Text>
        </View>
    );
}