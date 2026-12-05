import { View, Text, Pressable } from "react-native";
import { useRef, useState } from "react";
import { CameraView, useCameraPermissions} from "expo-camera";
import CaptureButton from "./capture_button";
import PhotoReview from "./photo_review";
import { useRouter } from "expo-router";
import * as FileSystem from "expo-file-system/legacy";
import { X } from "lucide-react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";


type Props = {
  // What to do with the photo after "Use photo".
  // Leave it out to open the report form (a new incident); the resolve screen passes its own.
  onUsePhoto?: (photoUri: string) => void;
};

export default function MainCam({ onUsePhoto }: Props) {
  const [permission, requestPermission] = useCameraPermissions();

  const cameraRef = useRef<CameraView | null>(null);

  const [photoUri, setPhotoUri] = useState<string | null>(null);

  const router = useRouter();

  // The height of the phone's status bar, so the close button sits just below it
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
    return <View className="flex-1 bg-black" />;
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
      <View className="flex-1 items-center justify-center bg-black px-6">
        <Text className="mb-3 text-xl font-bold text-white">
          Camera Access Required
        </Text>

        <Text className="mb-6 text-center text-gray-300">
          RoadWatch needs camera access so you can photograph road incidents.
        </Text>

        <Pressable
          className="rounded-xl bg-blue-600 px-6 py-4"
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
    <View className="flex-1 bg-black">
      <CameraView
        style={{ flex: 1 }}
        facing="back"
        ref={cameraRef}
      />
      <CaptureButton onPress={takePic}/>

      {/* Close button at the top-left, just below the status bar */}
      <Pressable
        accessibilityRole="button"
        accessibilityLabel="Close camera"
        hitSlop={8}
        onPress={() => router.back()}
        className="absolute left-4 h-11 w-11 items-center justify-center rounded-full bg-black/50"
        style={{ top: insets.top + 8 }}
      >
        <X size={22} color="white" />
      </Pressable>
    </View>
  );
}
