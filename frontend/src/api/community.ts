
import { api } from "@/api/client";

export type CommunityRoom =
    | "dhaka"
    | "mirpur"
    | "dhanmondi"
    | "farmgate"
    | "uttara";

export type CommunityMessage = {
    email: string;
    text: string;
};

export const COMMUNITY_ROOMS: {
    id: CommunityRoom;
    name: string;
}[] = [
    { id: "dhaka", name: "All Dhaka" },
    { id: "mirpur", name: "Mirpur" },
    { id: "dhanmondi", name: "Dhanmondi" },
    { id: "farmgate", name: "Farmgate" },
    { id: "uttara", name: "Uttara" },
];

const COMMUNITY_ENDPOINT = "/api/community/messages/";

export async function getMessages(room: CommunityRoom) {
    const response = await api.get<CommunityMessage[]>(
        COMMUNITY_ENDPOINT,
        { params: { room } }
    );

    return response.data;
}

export async function sendMessage(
    room: CommunityRoom,
    text: string
) {
    const response = await api.post(
        COMMUNITY_ENDPOINT,
        { room, text }
    );

    return response.data;
}
