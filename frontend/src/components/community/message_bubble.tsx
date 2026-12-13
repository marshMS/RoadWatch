import { Text, View } from "react-native";

import { CommunityMessage } from "@/api/community";

type MessageBubbleProps = {
    message: {
        text: string;
        email?: string;
    };
    isMine: boolean;
};

export default function MessageBubble({ message, isMine }: MessageBubbleProps) {
    if (isMine) {
        return (
            <View className="mb-3 max-w-[85%] self-end rounded-2xl rounded-br-sm bg-action px-4 py-3">
                <Text className="text-body text-white">{message.text}</Text>
            </View>
        );
    }

    return (
        <View className="mb-3 max-w-[85%] self-start">
            {message.email && (
                <Text className="mb-1 ml-1 text-caption text-muted">
                    {message.email}
                </Text>
            )}
            <View className="rounded-2xl rounded-tl-sm bg-card px-4 py-3 shadow-sm">
                <Text className="text-body text-ink">{message.text}</Text>
            </View>
        </View>
    );
}