import { ActivityIndicator, FlatList, RefreshControl, Text, View } from "react-native";
import { MessageCircle } from "lucide-react-native";

import { CommunityMessage } from "@/api/community";
import { useAuth } from "@/context/AuthContext";
import { colors } from "@/theme/colors";
import MessageBubble from "./message_bubble";

type MessageListProps = {
    messages: CommunityMessage[];
    loading: boolean;
    onRefresh: () => void;
};

export default function MessageList({ messages, loading, onRefresh }: MessageListProps) {
    // Used to tell which messages are mine
    const { user } = useAuth();

    if (loading && messages.length === 0) {
        return (
            <View className="flex-1 items-center justify-center">
                <ActivityIndicator size="large" color={colors.action} />
            </View>
        );
    }

    return (
        <FlatList
            className="flex-1"
            data={messages}
            inverted
            keyboardShouldPersistTaps="handled"
            keyExtractor={(item, index) => `${item.email}-${index}`}
            renderItem={({ item }) => <MessageBubble message={item} isMine={item.email === user?.email} />}
            contentContainerClassName="grow px-4 pt-4"
            refreshControl={
                <RefreshControl refreshing={loading} onRefresh={onRefresh} tintColor={colors.action} />
            }
            ListEmptyComponent={
                <View className="flex-1 items-center justify-center">
                    <View className="h-14 w-14 items-center justify-center rounded-full bg-action-tint">
                        <MessageCircle size={26} color={colors.action} />
                    </View>
                    <Text className="mt-3 text-body font-bold text-ink">No messages yet</Text>
                    <Text className="mt-1 text-small text-muted">Start the conversation!</Text>
                </View>
            }
        />
    );
}
