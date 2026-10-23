import { View, Text, Image, Pressable } from "react-native";

type PhotoReviewProps = {
    photoUri: string;
    onRetake: () => void;
    onUsePhoto: () => void;
};

export default function PhotoReview({
    photoUri,
    onRetake,
    onUsePhoto,
}: PhotoReviewProps) {
    return (
        <View className="flex-1 bg-black">
            <Image source={{uri: photoUri}} className="flex-1" resizeMode="contain" />

            <View className="flex-row gap-4 p-5">
                <Pressable
                    className="flex-1 items-center rounded-xl bg-gray-700 p-4"
                    onPress={onRetake}
                >
                    <Text className="font-semibold text-white">Retake</Text>
                </Pressable>

                <Pressable
                    className="flex-1 items-center rounded-xl bg-blue-600 p-4"
                    onPress={onUsePhoto}
                >
                    <Text className="font-semibold text-white">Use Photo</Text>
                </Pressable>
            </View>
        </View>
    );
}