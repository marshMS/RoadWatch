
import { useState } from "react";
import { View, Text, Pressable } from "react-native";
import { router } from "expo-router";
import { ChevronUp, ChevronDown, Users } from "lucide-react-native";

import { useAuth } from "@/context/AuthContext";


export default function Panel() {
    const [isOpen, setIsOpen] = useState(false);
    const { isAuthenticated } = useAuth();

    return (
        <View className="absolute inset-0" pointerEvents="box-none">

            {/* Bottom sheet */}
            {isOpen && (
                <View className="absolute bottom-0 left-0 right-0 h-2/5 rounded-t-[32px] border-t border-gray-700 bg-gray-950 px-6 pb-8 pt-4">

                    {/* Handle */}
                    <Pressable
                        onPress={() => setIsOpen(false)}
                        className="mb-7 items-center"
                    >
                        <View className="h-1.5 w-12 rounded-full" />
                    </Pressable>

                    {/* Heading */}
                    <Text className="text-2xl font-bold text-white">
                        Report an incident
                    </Text>

                    <Text className="mt-2 text-sm leading-6 text-gray-400">
                        Help make roads safer. Report potholes, damaged
                        roads, waterlogging and other hazards in your area.
                    </Text>

                    {/* Report button */}
                    <Pressable
                        className="mt-7 flex-row items-center justify-center rounded-2xl bg-blue-600 px-5 py-4 active:bg-blue-700"
                        // Reporting needs an account
                        onPress={() => router.push(isAuthenticated ? "/camera" : "/login")}
                    >
                        <Text className="mr-2 text-lg">📷</Text>
                        <Text className="text-base font-bold text-white">
                            Report Incident
                        </Text>
                    </Pressable>

                    <Pressable
                        className="mt-3 flex-row items-center justify-center rounded-2xl border border-gray-700 bg-gray-800 px-5 py-4 active:bg-gray-700"
                        onPress={() => {
                            setIsOpen(false);
                            router.push(isAuthenticated ? "/community" : "/login");
                        }}
                    >
                        <Users size={20} color="#FFFFFF" />
                        <Text className="ml-2 text-base font-bold text-white">
                            Community
                        </Text>
                    </Pressable>

                    <Text className="mt-4 text-center text-xs text-gray-500">
                        Your report can help protect other road users.
                    </Text>
                </View>
            )}

            {/* Toggle button */}
            <Pressable
                className={`absolute left-1/2 z-10 h-14 w-14 -translate-x-1/2 items-center justify-center rounded-full border border-blue-400/30 bg-blue-600 shadow-lg ${
                    isOpen ? "bottom-[40%] -mb-7" : "bottom-6"
                }`}
                onPress={() => setIsOpen(previous => !previous)}
                accessibilityRole="button"
                accessibilityLabel={isOpen ? "Close panel" : "Open panel"}
            >
                {isOpen ? (
                    <ChevronDown size={26} color="#FFFFFF" strokeWidth={2.5} />
                ) : (
                    <ChevronUp size={26} color="#FFFFFF" strokeWidth={2.5} />
                )}
            </Pressable>
        </View>
    );
}
