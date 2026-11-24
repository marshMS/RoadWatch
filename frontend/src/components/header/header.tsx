import { View, Text } from "react-native";
import { SafeAreaView } from "react-native-safe-area-context";

export default function Header() {
    return (
        <SafeAreaView edges={["top"]} className="bg-gray-950">
            <View className="h-16 flex-row items-center justify-between border-b border-gray-800 bg-gray-950 px-5">
                <View className="flex-row items-center gap-3">
                    <View className="h-9 w-9 items-center justify-center rounded-xl bg-blue-600">
                        <Text className="text-xl font-extrabold text-white">
                            R
                        </Text>
                    </View>

                    <View>
                        <Text className="text-xl font-bold tracking-wide text-white">
                            RoadWatch
                        </Text>
                        <Text className="text-xs text-gray-400">
                            Safer roads, together.
                        </Text>
                    </View>
                </View>
            </View>
        </SafeAreaView>
    );
}