
import { FlatList, Text, View } from "react-native";
import { MessageCircle } from "lucide-react-native";
import Markdown from "react-native-markdown-display";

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

const markdownStyles = {
    body: {
        color: colors.ink,
        fontSize: 14,
        lineHeight: 22,
    },
    paragraph: {
        marginTop: 0,
        marginBottom: 10,
    },
    heading1: {
        color: colors.navy,
        fontSize: 21,
        fontWeight: "700" as const,
        marginTop: 12,
        marginBottom: 8,
    },
    heading2: {
        color: colors.navy,
        fontSize: 18,
        fontWeight: "700" as const,
        marginTop: 10,
        marginBottom: 6,
    },
    heading3: {
        color: colors.navy,
        fontSize: 16,
        fontWeight: "700" as const,
        marginTop: 8,
        marginBottom: 5,
    },
    strong: {
        color: colors.ink,
        fontWeight: "700" as const,
    },
    em: {
        fontStyle: "italic" as const,
    },
    bullet_list: {
        marginBottom: 8,
    },
    ordered_list: {
        marginBottom: 8,
    },
    list_item: {
        marginBottom: 4,
    },
    code_inline: {
        backgroundColor: colors.actionTint,
        color: colors.navy,
        paddingHorizontal: 4,
        borderRadius: 4,
    },
    fence: {
        backgroundColor: colors.surface,
        color: colors.ink,
        borderRadius: 8,
        padding: 10,
        marginVertical: 6,
    },
    blockquote: {
        backgroundColor: colors.surface,
        borderLeftColor: colors.action,
        borderLeftWidth: 3,
        paddingHorizontal: 10,
        marginVertical: 6,
    },
    table: {
        borderWidth: 1,
        borderColor: colors.line,
        marginVertical: 8,
    },
    th: {
        backgroundColor: colors.actionTint,
        padding: 8,
        borderWidth: 1,
        borderColor: colors.line,
    },
    td: {
        padding: 8,
        borderWidth: 1,
        borderColor: colors.line,
    },
    tr: {
        borderBottomWidth: 1,
        borderColor: colors.line,
    },
    link: {
        color: colors.action,
        textDecorationLine: "underline" as const,
    },
};

export default function AIMessageList({ messages }: AIMessageListProps) {
    return (
        <FlatList
            className="flex-1"
            data={[...messages].reverse()}
            inverted
            keyboardShouldPersistTaps="handled"
            keyExtractor={(item) => item.id}
            renderItem={({ item }) => {
                if (item.role === "user") {
                    return (
                        <MessageBubble
                            message={{ text: item.content }}
                            isMine
                        />
                    );
                }

                return (
                    <View className="mb-3 max-w-[90%] self-start">
                        <View className="rounded-2xl rounded-tl-sm bg-card px-4 py-3 shadow-sm">
                            <Markdown style={markdownStyles}>
                                {item.content}
                            </Markdown>
                        </View>
                    </View>
                );
            }}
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
