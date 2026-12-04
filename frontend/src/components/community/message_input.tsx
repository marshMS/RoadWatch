import { useState } from "react";
import { Pressable, TextInput, View } from "react-native";
import { Send } from "lucide-react-native";

import { colors } from "@/theme/colors";

type MessageInputProps = {
    onSend: (text: string) => void;
    sending: boolean;
};

/** The box at the bottom of the chat to write and send a message */
export default function MessageInput({ onSend, sending }: MessageInputProps) {
    const [message, setMessage] = useState("");

    const handleSend = () => {
        const trimmedMessage = message.trim();
        if (!trimmedMessage || sending) return;

        onSend(trimmedMessage);
        setMessage("");
    };

    const canSend = message.trim() !== "" && !sending;

    return (
        <View className="flex-row items-center border-t border-field bg-card px-4 py-3">
            <TextInput
                value={message}
                onChangeText={setMessage}
                placeholder="Write a message..."
                placeholderTextColor={colors.disabled}
                multiline
                maxLength={500}
                className="max-h-28 flex-1 rounded-2xl bg-surface px-4 py-3 text-body text-ink"
            />

            <Pressable
                accessibilityRole="button"
                accessibilityLabel="Send message"
                onPress={handleSend}
                disabled={!canSend}
                className={`ml-3 h-12 w-12 items-center justify-center rounded-full ${canSend ? "bg-action" : "bg-disabled-bg"}`}
            >
                <Send size={20} color={canSend ? colors.white : colors.disabled} />
            </Pressable>
        </View>
    );
}
