
import { Stack } from "expo-router";
import CommunityChatScreen from "@/components/community/community_chat";

export default function CommunityChat() {
    return (
        <>
            <Stack.Screen
                options={{
                    headerShown: false,
                }}
            />

            <CommunityChatScreen />
        </>
    );
}
