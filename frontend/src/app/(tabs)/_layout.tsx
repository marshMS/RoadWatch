import { router } from "expo-router";
import { Tabs } from "expo-router/js-tabs";
import { CirclePlus, House, Map, Menu, MessageCircle, Sparkles } from "lucide-react-native";

import { useAuth } from "@/context/AuthContext";
import { colors } from "@/theme/colors";

/** The bottom tab bar: Home, Map, Report, Chat, AI, Menu */
export default function TabsLayout() {
  const { isAuthenticated } = useAuth();

  // Report, Chat and AI are shortcuts: instead of showing a tab, they open the full-screen page.
  // They need an account, so logged-out users go to login first.
  function openInstead(path: "/camera" | "/community" | "/ai-chat") {
    return {
      tabPress: (event: { preventDefault: () => void }) => {
        event.preventDefault();
        router.push(isAuthenticated ? path : "/login");
      },
    };
  }

  return (
    <Tabs
      screenOptions={{
        headerShown: false,
        tabBarActiveTintColor: colors.action,
        tabBarInactiveTintColor: colors.muted,
      }}
    >
      <Tabs.Screen
        name="index"
        options={{ title: "Home", tabBarIcon: ({ color }) => <House size={24} color={color} /> }}
      />
      <Tabs.Screen
        name="map"
        options={{ title: "Map", tabBarIcon: ({ color }) => <Map size={24} color={color} /> }}
      />
      <Tabs.Screen
        name="new-report"
        options={{ title: "Report", tabBarIcon: () => <CirclePlus size={28} color={colors.action} /> }}
        listeners={openInstead("/camera")}
      />
      <Tabs.Screen
        name="chat"
        options={{ title: "Chat", tabBarIcon: ({ color }) => <MessageCircle size={24} color={color} /> }}
        listeners={openInstead("/community")}
      />
      <Tabs.Screen
        name="ai"
        options={{ title: "AI", tabBarIcon: ({ color }) => <Sparkles size={24} color={color} /> }}
        listeners={openInstead("/ai-chat")}
      />
      <Tabs.Screen
        name="menu"
        options={{ title: "Menu", tabBarIcon: ({ color }) => <Menu size={24} color={color} /> }}
      />
    </Tabs>
  );
}