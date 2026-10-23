
import { View, Text, Image } from "react-native";

type PhotoAttachmentProps = {
    photoUri: string | null;
};

export default function PhotoAttachment({
    photoUri,
}: PhotoAttachmentProps) {
    return (
        <View className="rounded-2xl border border-gray-700 p-4">
            <Text className="mb-3 text-lg font-semibold text-white">
                Incident Photo
            </Text>

            {photoUri ? (
                <Image
                    source={{ uri: photoUri }}
                    style={{ width: "100%", height: 224, backgroundColor: "#333" }}
                    resizeMode="contain"
                    onLoad={() => console.log("Photo loaded successfully")}
                    onError={(event) =>
                        console.log("Photo loading error:", event.nativeEvent.error)
                    }
                />
            ) : (
                <View className="h-40 items-center justify-center rounded-xl bg-gray-800">
                    <Text className="text-gray-400">
                        No photo attached
                    </Text>
                </View>
            )}
        </View>
    );
}
