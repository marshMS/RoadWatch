
import { View, Text, Pressable } from "react-native";
import { CameraView, useCameraPermissions } from "expo-camera";

export default function MainCam() {
  const [permission, requestPermission] = useCameraPermissions();

  if (!permission) {
    return <View className="flex-1 bg-black" />;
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
      />
    </View>
  );
}
