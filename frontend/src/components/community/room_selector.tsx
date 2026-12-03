import { Pressable, Text, View } from "react-native";
import { ChevronRight, MapPin, Users } from "lucide-react-native";

import { COMMUNITY_ROOMS, CommunityRoom } from "@/api/community";
import { colors } from "@/theme/colors";

type RoomSelectorProps = {
    onSelectRoom: (room: CommunityRoom) => void;
};

/** The list of chat rooms; tapping one opens its chat */
export default function RoomSelector({ onSelectRoom }: RoomSelectorProps) {
    return (
        <View className="gap-3 px-4 py-4">
            {COMMUNITY_ROOMS.map((room) => (
                <Pressable
                    key={room.id}
                    onPress={() => onSelectRoom(room.id)}
                    className="flex-row items-center rounded-2xl bg-card p-4 shadow-sm active:opacity-80"
                >
                    {/* "All Dhaka" gets a people icon, the areas get a map pin */}
                    <View className="h-12 w-12 items-center justify-center rounded-full bg-action-tint">
                        {room.id === "dhaka" ? (
                            <Users size={22} color={colors.action} />
                        ) : (
                            <MapPin size={22} color={colors.action} />
                        )}
                    </View>

                    <View className="ml-3 flex-1">
                        <Text className="text-body font-bold text-ink">{room.name}</Text>
                        <Text className="mt-0.5 text-small text-muted">Join the conversation</Text>
                    </View>

                    <ChevronRight size={20} color={colors.disabled} />
                </Pressable>
            ))}
        </View>
    );
}
