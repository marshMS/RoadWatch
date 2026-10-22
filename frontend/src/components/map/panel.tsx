import { useState } from "react";
import { View, Text, Pressable } from "react-native";
import {router} from "expo-router"

export default function Panel() {
  const [isOpen, setIsOpen] = useState(false);

  return (
    <View className="absolute inset-0" pointerEvents="box-none">
      {/* Bottom panel */}
      {isOpen && (
        <View className="absolute bottom-0 left-0 right-0 h-1/2 rounded-t-3xl bg-white px-6 pb-8 pt-4 shadow-2xl">
          {/* Panel handle */}
          <View className="mb-6 h-1.5 w-10 self-center rounded-full bg-gray-300" />

          <Text className="mb-2 text-2xl font-bold text-gray-900">
            RoadWatch
          </Text>

          <Text className="mb-6 text-base leading-6 text-gray-500">
            Help make roads safer by reporting incidents in your area.
          </Text>

          <Pressable
            className="items-center justify-center rounded-xl bg-blue-600 px-5 py-4 active:bg-blue-700"
            onPress={() => 
              router.push("/camera")
            }
          >
            <Text className="text-base font-semibold text-white">
              📷  Report Incident
            </Text>
          </Pressable>
        </View>
      )}

      {/* Floating toggle button */}
      <Pressable
        className={`absolute left-1/2 z-10 h-14 w-14 -translate-x-1/2 items-center justify-center rounded-full bg-blue-600 shadow-lg ${
          isOpen ? "bottom-1/2" : "bottom-6"
        }`}
        style={isOpen ? { marginBottom: -28 } : undefined}
        onPress={() => setIsOpen((previous) => !previous)}
        accessibilityRole="button"
        accessibilityLabel={isOpen ? "Close panel" : "Open panel"}
      >
        <Text className="text-3xl font-semibold leading-9 text-white">
          {isOpen ? "⌄" : "⌃"}
        </Text>
      </Pressable>
    </View>
  );
}
