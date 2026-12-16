import { api } from "@/api/client";
import { isAxiosError } from "axios";

export type AIChatResponse = {
  answer: string;
  intent: string;
};

export async function sendAIMessage(message: string) {
    console.log("[AI Chat] Sending request:", Date.now());

    try {
        const response = await api.post<AIChatResponse>(
            "/api/ai/chat/",
            { message },
            { timeout: 90000 }
        );

        console.log("[AI Chat] Response received:", {
            status: response.status,
            time: Date.now(),
        });

        return response.data;
    } catch (error) {
        if (isAxiosError(error)) {
            console.log("[AI Chat] Request failed:", {
                message: error.message,
                code: error.code,
                status: error.response?.status,
                url: error.config?.url,
                baseURL: error.config?.baseURL,
            });
        }

        throw error;
    }
}