import { Image, Text, View } from "react-native";

import Button from "@/components/ui/Button";

type Props = {
    photoUri?: string;
    error?: string;
    onTakePhoto: () => void;
};

/** The photo taken with the camera */
export default function PhotoAttachment({ photoUri, error, onTakePhoto }: Props) {
    return (
        <View className="gap-2">
            <Text className="text-small font-bold text-ink">Photo</Text>

            {photoUri ? (
                <Image
                    source={{ uri: photoUri }}
                    accessibilityLabel="Photo of the problem"
                    className="h-56 w-full rounded-btn bg-disabled-bg"
                    resizeMode="cover"
                />
            ) : (
                <View className="h-32 items-center justify-center rounded-btn border border-field bg-card">
                    <Text className="text-body text-muted">No photo yet</Text>
                </View>
            )}

            <Button
                title={photoUri ? "Retake photo" : "Take a photo"}
                variant="secondary"
                onPress={onTakePhoto}
            />
            {error ? <Text className="text-caption text-danger-ink">{error}</Text> : null}
        </View>
    );
}
