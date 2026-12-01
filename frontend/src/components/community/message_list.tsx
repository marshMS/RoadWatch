
import {
    View,
    Text,
    FlatList,
    RefreshControl,
} from "react-native";

import { CommunityMessage } from "@/api/community";
import MessageBubble from "./message_bubble";

type MessageListProps = {
    messages: CommunityMessage[];
    loading: boolean;
    onRefresh: () => void;
};

export default function MessageList({
    messages,
    loading,
    onRefresh,
}: MessageListProps) {

    if (loading && messages.length === 0) {
        return (
            <View className="flex-1 items-center justify-center">
                <Text className="text-gray-400">
                    Loading messages...
                </Text>
            </View>
        );
    }

    return (
        <FlatList
            className="flex-1"
            data={messages}
            inverted
            keyboardShouldPersistTaps="handled"
            keyExtractor={(item, index) =>
                `${item.email}-${index}`
            }
            renderItem={({ item }) => (
                <MessageBubble message={item} />
            )}
            contentContainerStyle={{
                paddingHorizontal: 16,
                paddingTop: 16,
                flexGrow: 1,
            }}
            refreshControl={
                <RefreshControl
                    refreshing={loading}
                    onRefresh={onRefresh}
                    tintColor="#9CA3AF"
                />
            }
            ListEmptyComponent={
                <View className="flex-1 items-center justify-center">
                    <Text className="text-gray-500">
                        No messages yet. Start the conversation!
                    </Text>
                </View>
            }
        />
    );
}
