import MainCam from "@/components/camera/main_cam";
import { View } from "react-native";

export default function Camera() {
  return (
    <View className="flex-1">
      <MainCam />
    </View>
  );
}