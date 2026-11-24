import { View, Text, Pressable } from "react-native";
import { useRef, useState } from "react";
import { CameraView, useCameraPermissions} from "expo-camera";
import CaptureButton from "./capture_button";
import PhotoReview from "./photo_review";
import { useRouter } from "expo-router";
import * as FileSystem from "expo-file-system/legacy";


export default function MainCam() {
  const [permission, requestPermission] = useCameraPermissions();

  const cameraRef = useRef<CameraView | null>(null);

  const [photoUri, setPhotoUri] = useState<string | null>(null);

  const router = useRouter();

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
    </View>
  );
}
