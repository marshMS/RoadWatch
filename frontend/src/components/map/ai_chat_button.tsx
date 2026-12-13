import { Pressable, Text } from "react-native";
import { router } from "expo-router";
import { Sparkles } from "lucide-react-native";

import { colors } from "@/theme/colors";

export default function AIChatButton() {
    return (
        <Pressable
            accessibilityRole="button"
            accessibilityLabel="Chat with AI"
            onPress={() => router.push("/ai-chat")}
            className="absolute bottom-24 self-center flex-row items-center rounded-full bg-action px-5 py-3 shadow-lg active:bg-action-pressed"
        >
            <Sparkles size={19} color={colors.white} />
            <Text className="ml-2 text-body font-bold text-white">
                Chat with AI
            </Text>
        </Pressable>
    );
}