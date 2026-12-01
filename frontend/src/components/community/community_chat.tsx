
import { useCallback, useEffect, useState } from "react";
import { SafeAreaView } from "react-native-safe-area-context";
import { useFocusEffect } from "expo-router";
import {
    View,
    Text,
    Pressable,
    Alert,
} from "react-native";

import {
    router,
    useLocalSearchParams,
} from "expo-router";

import { ArrowLeft } from "lucide-react-native";

import Screen from "@/components/ui/Screen";
import MessageList from "@/components/community/message_list";
import MessageInput from "@/components/community/message_input";

import {
    CommunityMessage,
    CommunityRoom,
    COMMUNITY_ROOMS,
    getMessages,
    sendMessage as sendCommunityMessage,
} from "@/api/community";

export default function CommunityChatScreen() {

    const { room: roomParam } =
        useLocalSearchParams<{ room: string }>();

    const roomId = Array.isArray(roomParam)
        ? roomParam[0]
        : roomParam;

    const selectedRoom = COMMUNITY_ROOMS.find(
        (room) => room.id === roomId
    );

    const [messages, setMessages] =
        useState<CommunityMessage[]>([]);

    const [loading, setLoading] = useState(true);
    const [sending, setSending] = useState(false);

    const loadMessages = useCallback(async (showLoader = false) => {
        if (!selectedRoom) return;

        try {
            if (showLoader) {
                setLoading(true);
            }

            const data = await getMessages(selectedRoom.id);

            setMessages((previousMessages) => {
                const hasChanged =
                    JSON.stringify(previousMessages) !== JSON.stringify(data);

                return hasChanged ? data : previousMessages;
            });

        } catch {
            if (showLoader) {
                Alert.alert(
                    "Error",
                    "Could not load messages."
                );
            }
        } finally {
            if (showLoader) {
                setLoading(false);
            }
        }
    }, [selectedRoom]);

    useEffect(() => {
        loadMessages();
    }, [loadMessages]);

    const handleSendMessage = async (text: string) => {
        if (!selectedRoom || sending) return;

        try {
            setSending(true);

            await sendCommunityMessage(
                selectedRoom.id,
                text
            );

            await loadMessages();

        } catch {
            Alert.alert(
                "Error",
                "Could not send your message."
            );
        } finally {
            setSending(false);
        }
    };

    useFocusEffect(
    useCallback(() => {
            if (!selectedRoom) return;

            // Initial fetch
            loadMessages(true);

            // Background polling
            const interval = setInterval(() => {
                loadMessages(false);
            }, 3000);

            return () => {
                clearInterval(interval);
            };
        }, [selectedRoom, loadMessages])
    );

    if (!selectedRoom) {
        return (
            <Screen
                scroll={false}
                contentClassName="flex-1 bg-[#09090B] items-center justify-center"
            >
                <Text className="text-white">
                    This community room does not exist.
                </Text>

                <Pressable onPress={() => router.back()}>
                    <Text className="mt-4 text-blue-400">
                        Go back
                    </Text>
                </Pressable>
            </Screen>
        );
    }

    return (
        <SafeAreaView
                edges={["top"]}
                className="flex-1 bg-[#09090B]"
        >
        <Screen
            scroll={false}
            keyboard
            contentClassName="flex-1 bg-[#09090B] px-0 py-0"
        >

            {/* Chat header */}
            <View className="flex-row items-center border-b border-gray-800 px-4 py-4">

                <Pressable
                    onPress={() => router.back()}
                    className="mr-4 rounded-full p-2"
                >
                    <ArrowLeft
                        size={24}
                        color="white"
                    />
                </Pressable>

                <View>
                    <Text className="text-lg font-bold text-white">
                        {selectedRoom.name}
                    </Text>

                    <Text className="text-xs text-gray-400">
                        Community Chat
                    </Text>
                </View>

            </View>

            {/* Messages */}
            <MessageList
                messages={messages}
                loading={loading}
                onRefresh={loadMessages}
            />

            {/* Message input */}
            <MessageInput
                onSend={handleSendMessage}
                sending={sending}
            />

        </Screen>
        </SafeAreaView>
    );
}
