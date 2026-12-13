import { File, Paths } from "expo-file-system";

import type { AIMessage } from "@/components/ai_chat/ai_message_list";

const chatFile = new File(Paths.document, "ai_chat_history.json");

export async function loadAIChatHistory(): Promise<AIMessage[]> {
    try {
        if (!chatFile.exists) return [];

        const content = await chatFile.text();
        return JSON.parse(content) as AIMessage[];
    } catch (error) {
        console.error("Failed to load AI chat history:", error);
        return [];
    }
}

export async function saveAIChatHistory(messages: AIMessage[]) {
    try {
        chatFile.create({ overwrite: true });
        chatFile.write(JSON.stringify(messages));
    } catch (error) {
        console.error("Failed to save AI chat history:", error);
    }
}
