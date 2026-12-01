
import { router } from "expo-router";

import Screen from "@/components/ui/Screen";
import CommunityHeader from "@/components/community/community_header";
import RoomSelector from "@/components/community/room_selector";

import { CommunityRoom } from "@/api/community";

export default function CommunityScreen() {

    const handleSelectRoom = (room: CommunityRoom) => {
        router.push(`/community/${room}`);
    };

    return (
        <Screen
            scroll={true}
            contentClassName="grow bg-[#09090B] px-0 py-0"
        >
            <CommunityHeader />

            <RoomSelector
                onSelectRoom={handleSelectRoom}
            />
        </Screen>
    );
}
