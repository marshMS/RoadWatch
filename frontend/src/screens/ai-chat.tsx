import { useEffect, useRef, useState } from "react";
import {
    View,
    Text,
    Pressable,
    KeyboardAvoidingView,
    Platform,
    Alert,
} from "react-native";
import { SafeAreaView } from "react-native-safe-area-context";
import { router } from "expo-router";
import { ArrowLeft, Sparkles } from "lucide-react-native";

import { colors } from "@/theme/colors";
import { sendAIMessage } from "@/api/ai_chat";
import AIMessageList, {AIMessage} from "@/components/ai_chat/ai_message_list";
import MessageInput from "@/components/community/message_input";
import AITypingIndicator from "@/components/ai_chat/ai_typing_indicator";

import {
    loadAIChatHistory,
    saveAIChatHistory,
} from "@/utils/ai_chat_storage";


export default function AIChatScreen() {
    const [messages, setMessages] = useState<AIMessage[]>([]);
    const [sending, setSending] = useState(false);


    // ai chat history phone er local storage e save thakbe

    const historyLoaded = useRef(false);

    useEffect(() => {
        let mounted = true;

        const loadHistory = async () => {
            const history = await loadAIChatHistory();

            if (mounted) {
                setMessages(history);
                historyLoaded.current = true;
            }
        };

        loadHistory();

        return () => {
            mounted = false;
        };
    }, []);

    useEffect(() => {
        if (!historyLoaded.current) return;

        saveAIChatHistory(messages);
    }, [messages]);

    const handleSendMessage = async (text: string) => {
        if (sending) return;

        const userMessage: AIMessage = {
            id: `${Date.now()}-user`,
            role: "user",
            content: text,
        };

        setMessages((previous) => [...previous, userMessage]);
        setSending(true);

        try {
            const response = await sendAIMessage(text);

            const aiMessage: AIMessage = {
                id: `${Date.now()}-assistant`,
                role: "assistant",
                content: response.answer,
            };

            setMessages((previous) => [...previous, aiMessage]);
        } catch (error) {
            console.error("AI chat error:", error);

            Alert.alert(
                "Unable to get a response",
                "Something went wrong while contacting RoadWatch AI. Please try again."
            );
        } finally {
            setSending(false);
        }
    };

    return (
        <SafeAreaView
            edges={["top"]}
            className="flex-1 bg-surface"
        >
            <KeyboardAvoidingView
                behavior="padding"
                className="flex-1"
            >
                {/* Header */}
                <View className="flex-row items-center border-b border-line bg-card px-4 py-3">
                    <Pressable
                        accessibilityRole="button"
                        accessibilityLabel="Go back"
                        hitSlop={8}
                        onPress={() => router.back()}
                        className="h-10 w-10 items-center justify-center rounded-full active:bg-action-tint"
                    >
                        <ArrowLeft size={22} color={colors.navy} />
                    </Pressable>

                    <View className="ml-3 h-10 w-10 items-center justify-center rounded-full bg-action-tint">
                        <Sparkles size={21} color={colors.action} />
                    </View>

                    <View className="ml-3">
                        <Text className="text-title-m font-extrabold text-navy">
                            RoadWatch AI
                        </Text>
                        <Text className="text-caption text-muted">
                            Your road incident assistant
                        </Text>
                    </View>
                </View>

                {/* Messages */}
                <View className="flex-1">
                    <AIMessageList messages={messages} />

                    {sending && <AITypingIndicator />}
                </View>

                {/* Input */}
                <MessageInput
                    onSend={handleSendMessage}
                    sending={sending}
                />
            </KeyboardAvoidingView>
        </SafeAreaView>
    );
}