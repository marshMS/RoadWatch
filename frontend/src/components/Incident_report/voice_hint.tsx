import { Mic } from "lucide-react-native";
import { Text, View } from "react-native";

import { colors } from "@/theme/colors";

/** Tells the user they can speak instead of typing, with the keyboard's own mic */
export default function VoiceHint() {
    return (
        <View className="flex-row gap-3 rounded-field bg-action-tint p-3">
            <Mic size={20} color={colors.action} />
            <View className="flex-1">
                <Text className="text-small font-bold text-navy">Prefer to speak?</Text>
                <Text className="mt-1 text-caption text-ink">
                    Tap Description, then tap 🎤 on your keyboard and talk. Bangla or English both work.
                </Text>
            </View>
        </View>
    );
}