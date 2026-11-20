
import { View, Text } from "react-native";

const categories = [
    {
        name: "Pothole",
        symbol: "●",
        color: "#FACC15",
        background: "#292929",
    },
    {
        name: "Broken Road",
        symbol: "🚧",
        color: "#FB923C",
        background: "#422006",
    },
    {
        name: "Waterlogging",
        symbol: "≈",
        color: "#38BDF8",
        background: "#082F49",
    },
    {
        name: "Open Drain",
        symbol: "⚠",
        color: "#F87171",
        background: "#450A0A",
    },
];

export default function MapLegend() {
    return (
        <View
            style={{
                flexDirection: "row",
                alignItems: "center",
                justifyContent: "space-around",
                backgroundColor: "#18181B",
                paddingVertical: 8,
                paddingHorizontal: 6,
                borderBottomWidth: 1,
                borderColor: "#3F3F46",
                width: "100%",
            }}
        >
            {categories.map((item) => (
                <View
                    key={item.name}
                    style={{
                        flexDirection: "row",
                        alignItems: "center",
                        marginBottom: 9,
                    }}
                >
                    <View
                        style={{
                            width: 26,
                            height: 26,
                            borderRadius: 13,
                            backgroundColor: item.background,
                            borderWidth: 1.5,
                            borderColor: item.color,
                            alignItems: "center",
                            justifyContent: "center",
                            marginRight: 9,
                        }}
                    >
                        <Text
                            style={{
                                color: item.color,
                                fontSize: 15,
                                fontWeight: "bold",
                            }}
                        >
                            {item.symbol}
                        </Text>
                    </View>

                    <Text
                        style={{
                            color: "#E4E4E7",
                            fontSize: 12,
                        }}
                    >
                        {item.name}
                    </Text>
                </View>
            ))}
        </View>
    );
}
