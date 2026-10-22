import MapLeaf from "@/components/map/map_leaflet_view";
import Panel from "@/components/map/panel";
import { View } from "react-native";

export default function Map(){
    return(
        <View style={{ flex: 1 }}>
            <MapLeaf/>
            <Panel/>
        </View>
    )
}