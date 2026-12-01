
import { View, Text, Pressable } from "react-native";
import { MessageCircle } from "lucide-react-native";

import {
    COMMUNITY_ROOMS,
    CommunityRoom,
} from "@/api/community";

type RoomSelectorProps = {
    onSelectRoom: (room: CommunityRoom) => void;
};

export default function RoomSelector({
    onSelectRoom,
}: RoomSelectorProps) {
    return (
        <View className="flex-row flex-wrap justify-between px-4 py-4">
            {COMMUNITY_ROOMS.map((room) => (
                <Pressable
                    key={room.id}
                    onPress={() => onSelectRoom(room.id)}
                    className="mb-3 w-[48%] rounded-2xl border border-gray-800 bg-gray-900 p-4"
                >
                    <MessageCircle
                        size={26}
                        color="#60A5FA"
                    />

                    <Text className="mt-3 text-base font-bold text-white">
                        {room.name}
                    </Text>

                    <Text className="mt-1 text-xs text-gray-400">
                        Join the conversation
                    </Text>
                </Pressable>
            ))}
        </View>
    );
}
