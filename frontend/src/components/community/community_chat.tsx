
import { useCallback, useEffect, useState } from "react";
import { SafeAreaView } from "react-native-safe-area-context";
import { useFocusEffect } from "expo-router";
import {
    View,
    Text,
    Pressable,
    Alert,
    KeyboardAvoidingView,
} from "react-native";

import {
    router,
    useLocalSearchParams,
} from "expo-router";

import { ArrowLeft, MapPin } from "lucide-react-native";

import Banner from "@/components/ui/Banner";
import Button from "@/components/ui/Button";
import Screen from "@/components/ui/Screen";
import { colors } from "@/theme/colors";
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
            <Screen scroll={false} contentClassName="flex-1 justify-center gap-4 p-6">
                <Banner variant="error" message="This community room does not exist." />
                <Button title="Go back" variant="secondary" onPress={() => router.back()} />
            </Screen>
        );
    }

    return (
        <SafeAreaView edges={["top"]} className="flex-1 bg-card">
        {/* Pushes the whole chat up when the keyboard opens, so the message box stays visible.
            "padding" works on both Android and iPhone; "height" doesn't on newer Android. */}
        <KeyboardAvoidingView behavior="padding" className="flex-1 bg-surface">

            {/* Chat header: back button, room icon, room name */}
            <View className="flex-row items-center border-b border-field bg-card px-4 py-3">
                <Pressable
                    accessibilityRole="button"
                    accessibilityLabel="Go back"
                    hitSlop={8}
                    onPress={() => router.back()}
                    className="h-10 w-10 items-center justify-center rounded-full active:bg-action-tint"
                >
                    <ArrowLeft size={22} color={colors.navy} />
                </Pressable>

                <View className="ml-2 h-10 w-10 items-center justify-center rounded-full bg-action-tint">
                    <MapPin size={20} color={colors.action} />
                </View>

                <View className="ml-3">
                    <Text className="text-title-m font-extrabold text-navy">{selectedRoom.name}</Text>
                    <Text className="text-caption text-muted">Community chat</Text>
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

        </KeyboardAvoidingView>
        </SafeAreaView>
    );
}
