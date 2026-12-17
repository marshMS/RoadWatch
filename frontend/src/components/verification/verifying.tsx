
import { View, Text, ActivityIndicator } from "react-native";
import { colors } from "@/theme/colors";

export default function Verifying() {
    return (
        <View className="flex-1 items-center justify-center px-6">
            <ActivityIndicator size="large" color={colors.action} />

            <Text className="mt-6 text-2xl font-bold" style={{ color: colors.ink }}>
                AI is verifying your report
            </Text>

            <Text className="mt-3 text-center" style={{ color: colors.muted }}>
                Please wait while we analyze your image
                and check the selected incident category.
            </Text>
        </View>
    );
}
