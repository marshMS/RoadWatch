import { Text, View } from "react-native";

export default function Index() {
  return (
    <View className="flex-1 items-center justify-center bg-slate-950">
      <Text className="text-2xl font-bold text-white">
        RoadWatch
      </Text>
      <Text className="mt-2 text-base text-emerald-400">
        NativeWind is working!
      </Text>
    </View>
  );
}