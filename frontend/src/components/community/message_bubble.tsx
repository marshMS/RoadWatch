
import { View, Text } from "react-native";
import { CommunityMessage } from "@/api/community";

type MessageBubbleProps = {
    message: CommunityMessage;
};

export default function MessageBubble({
    message,
}: MessageBubbleProps) {
    return (
        <View className="mb-4 max-w-[85%] self-start">
            <Text className="mb-1 ml-1 text-xs text-gray-500">
                {message.email}
            </Text>

            <View className="rounded-2xl rounded-tl-sm bg-gray-800 px-4 py-3">
                <Text className="text-base leading-6 text-white">
                    {message.text}
                </Text>
            </View>
        </View>
    );
}
