
import { useState } from "react";
import {
    View,
    TextInput,
    Pressable,
} from "react-native";
import { Send } from "lucide-react-native";

type MessageInputProps = {
    onSend: (text: string) => void;
    sending: boolean;
};

export default function MessageInput({
    onSend,
    sending,
}: MessageInputProps) {

    const [message, setMessage] = useState("");

    const handleSend = () => {
        const trimmedMessage = message.trim();

        if (!trimmedMessage || sending) return;

        onSend(trimmedMessage);
        setMessage("");
    };

    return (
        <View className="flex-row items-center border-t border-gray-800 bg-[#09090B] px-4 py-3">

            <TextInput
                value={message}
                onChangeText={setMessage}
                placeholder="Write a message..."
                placeholderTextColor="#9CA3AF"
                multiline
                maxLength={500}
                className="max-h-28 flex-1 rounded-2xl bg-gray-800 px-4 py-3 text-white"
            />

            <Pressable
                onPress={handleSend}
                disabled={!message.trim() || sending}
                className="ml-3 h-12 w-12 items-center justify-center rounded-full bg-blue-600 disabled:opacity-40"
            >
                <Send size={20} color="white" />
            </Pressable>

        </View>
    );
}
