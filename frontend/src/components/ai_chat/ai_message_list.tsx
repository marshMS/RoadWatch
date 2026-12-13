import { FlatList, Text, View } from "react-native";
import { MessageCircle } from "lucide-react-native";

import MessageBubble from "@/components/community/message_bubble";
import { colors } from "@/theme/colors";

export type AIMessage = {
    id: string;
    role: "user" | "assistant";
    content: string;
};

type AIMessageListProps = {
    messages: AIMessage[];
};

export default function AIMessageList({ messages }: AIMessageListProps) {
    return (
        <FlatList
            className="flex-1"
            data={[...messages].reverse()}
            inverted
            keyboardShouldPersistTaps="handled"
            keyExtractor={(item) => item.id}
            renderItem={({ item }) => (
                <MessageBubble
                    message={{ text: item.content }}
                    isMine={item.role === "user"}
                />
            )}
            contentContainerClassName="grow px-4 pt-4"
            ListEmptyComponent={
                <View className="flex-1 items-center justify-center">
                    <View className="h-14 w-14 items-center justify-center rounded-full bg-action-tint">
                        <MessageCircle size={26} color={colors.action} />
                    </View>

                    <Text className="mt-3 text-body font-bold text-ink">
                        Ask RoadWatch AI
                    </Text>

                    <Text className="mt-1 text-small text-muted text-center">
                        Ask about road incidents, affected areas, and road conditions.
                    </Text>
                </View>
            }
        />
    );
}