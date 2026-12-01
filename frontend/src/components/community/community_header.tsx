
import { View, Text } from "react-native";

export default function CommunityHeader() {
    return (
        <View className="border-b border-gray-800 px-5 py-4">
            <Text className="text-2xl font-bold text-white">
                Community
            </Text>

            <Text className="mt-1 text-sm text-gray-400">
                Connect with people in your area
            </Text>
        </View>
    );
}
