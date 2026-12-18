
import { View, Text, Pressable } from "react-native";
import { useRef, useState } from "react";
import { CameraView, useCameraPermissions } from "expo-camera";
import CaptureButton from "./capture_button";
import PhotoReview from "./photo_review";
import { useRouter } from "expo-router";
import * as FileSystem from "expo-file-system/legacy";
import { X } from "lucide-react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { colors } from "@/theme/colors";

type Props = {
  onUsePhoto?: (photoUri: string) => void;
};

export default function MainCam({ onUsePhoto }: Props) {
  const [permission, requestPermission] = useCameraPermissions();

  const cameraRef = useRef<CameraView | null>(null);
  const [photoUri, setPhotoUri] = useState<string | null>(null);

  const router = useRouter();
  const insets = useSafeAreaInsets();

  async function takePic() {
    if (!cameraRef.current) return;

    try {
      const pic = await cameraRef.current.takePictureAsync();

      if (!pic) return;

      const safeUri =
        `${FileSystem.cacheDirectory}roadwatch-${Date.now()}.jpg`;

      await FileSystem.copyAsync({
        from: pic.uri,
        to: safeUri,
      });

      const info = await FileSystem.getInfoAsync(safeUri);

      console.log("Copied photo exists:", info.exists);
      console.log("Copied photo details:", info);

      if (info.exists) {
        setPhotoUri(info.uri);
      }
    } catch (error) {
      console.error("Failed to capture or copy photo:", error);
    }
  }

  if (!permission) {
    return <View className="flex-1" style={{ backgroundColor: colors.surface }} />;
  }

  if (photoUri) {
    return (
      <PhotoReview
        photoUri={photoUri}
        onRetake={() => setPhotoUri(null)}
        onUsePhoto={() => {
          if (onUsePhoto) {
            onUsePhoto(photoUri);
            return;
          }
          router.push({
            pathname: "/report",
            params: { photoUri },
          });
        }}
      />
    );
  }

  if (!permission.granted) {
    return (
      <View
        className="flex-1 items-center justify-center px-6"
        style={{ backgroundColor: colors.surface }}
      >
        <Text
          className="mb-3 text-xl font-bold"
          style={{ color: colors.ink }}
        >
          Camera Access Required
        </Text>

        <Text
          className="mb-6 text-center"
          style={{ color: colors.muted }}
        >
          RoadWatch needs camera access so you can photograph road incidents.
        </Text>

        <Pressable
          className="rounded-xl px-6 py-4"
          style={{ backgroundColor: colors.action }}
          onPress={requestPermission}
        >
          <Text className="font-semibold text-white">
            Grant Camera Permission
          </Text>
        </Pressable>
      </View>
    );
  }

  return (
    <View className="flex-1" style={{ backgroundColor: colors.surface }}>
      <View className="flex-1">
        <CameraView
          style={{ flex: 1 }}
          facing="back"
          ref={cameraRef}
        />

        <View className="absolute bottom-6 self-center">
          <CaptureButton onPress={takePic} />
        </View>
      </View>
      <Pressable
        accessibilityRole="button"
        accessibilityLabel="Close camera"
        hitSlop={8}
        onPress={() => router.back()}
        className="absolute left-4 h-11 w-11 items-center justify-center rounded-full"
        style={{
          top: insets.top + 8,
          backgroundColor: colors.card,
        }}
      >
        <X size={22} color={colors.ink} />
      </Pressable>
    </View>
  );
}
