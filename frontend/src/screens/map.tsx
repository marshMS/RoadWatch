import MapLeaf from "@/components/map/map_leaflet_view";
import Panel from "@/components/map/panel";
import { View } from "react-native";
import MapLegend from "@/components/map/map_legends";

export default function Map(){
    return(
        <View style={{ flex: 1 }}>
            <MapLegend />
            <MapLeaf/>
            <Panel/>
        </View>
    )
}