import { router } from "expo-router";

import Screen from "@/components/ui/Screen";
import CommunityHeader from "@/components/community/community_header";
import RoomSelector from "@/components/community/room_selector";
import { CommunityRoom } from "@/api/community";

/** The Community screen: pick a chat room */
export default function CommunityScreen() {
    const handleSelectRoom = (room: CommunityRoom) => {
        router.push(`/community/${room}`);
    };

    return (
        <Screen contentClassName="px-0 py-0">
            <CommunityHeader />
            <RoomSelector onSelectRoom={handleSelectRoom} />
        </Screen>
    );
}
