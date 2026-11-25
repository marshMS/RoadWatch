import { Text, View } from "react-native";

import Button from "@/components/ui/Button";

type Props = {
    onBackToMap: () => void;
};

/** Shown after the backend has saved the report */
export default function ReportSent({ onBackToMap }: Props) {
    return (
        <View className="flex-1 items-center justify-center gap-4 bg-surface px-6">
            <View className="h-20 w-20 items-center justify-center rounded-full bg-success-tint">
                <Text className="text-4xl text-success-ink">✓</Text>
            </View>
            <Text accessibilityRole="header" className="text-title-l font-extrabold text-navy">
                Report submitted
            </Text>
            <Text className="text-center text-body text-muted">
                Thank you for helping make our roads safer.
            </Text>
            <Button title="Back to map" onPress={onBackToMap} className="w-full" />
        </View>
    );
}
