
import { View, Text, Image, Pressable } from "react-native";
import { colors } from "@/theme/colors";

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
        <View className="flex-1" style={{ backgroundColor: colors.surface }}>
            <Image
                source={{ uri: photoUri }}
                className="flex-1"
                resizeMode="contain"
            />

            <View className="flex-row gap-4 p-5">
                <Pressable
                    className="flex-1 items-center rounded-xl p-4"
                    style={{
                        backgroundColor: colors.disabledBg,
                    }}
                    onPress={onRetake}
                >
                    <Text
                        className="font-semibold"
                        style={{ color: colors.ink }}
                    >
                        Retake
                    </Text>
                </Pressable>

                <Pressable
                    className="flex-1 items-center rounded-xl p-4"
                    style={{ backgroundColor: colors.action }}
                    onPress={onUsePhoto}
                >
                    <Text className="font-semibold text-white">
                        Use Photo
                    </Text>
                </Pressable>
            </View>
        </View>
    );
}
