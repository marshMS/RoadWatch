import { ReactNode, useState } from "react";
import { Pressable, Text, View } from "react-native";
import { router } from "expo-router";
import { ChevronDown, ChevronUp } from "lucide-react-native";

import Button from "@/components/ui/Button";
import { useAuth } from "@/context/AuthContext";
import { colors } from "@/theme/colors";

/** The round button at the bottom of the map; it opens a sheet to report an incident or go to Community */
export default function Panel() {
  const [isOpen, setIsOpen] = useState(false);
  const { isAuthenticated } = useAuth();

  // Reporting and Community need an account, so logged-out users go to login first
  function goTo(screen: "/camera" | "/community") {
    setIsOpen(false);
    router.push(isAuthenticated ? screen : "/login");
  }

  // Closed: only the round button
  if (!isOpen) {
    return (
      // The different "key"s make React build a new View when the panel opens or closes, instead of
      // changing the classes of the old one (NativeWind crashes when shadow classes are added later)
      <View key="closed" className="absolute bottom-6 left-0 right-0 items-center" pointerEvents="box-none">
        <RoundButton label="Open panel" onPress={() => setIsOpen(true)}>
          <ChevronUp size={26} color={colors.white} strokeWidth={2.5} />
        </RoundButton>
      </View>
    );
  }

  // Open: a white sheet with the round button sitting on its top edge
  return (
    <View key="open" className="absolute bottom-0 left-0 right-0 rounded-t-3xl bg-card px-6 pb-8 pt-10 shadow-lg">
      <View className="absolute -top-7 left-0 right-0 items-center">
        <RoundButton label="Close panel" onPress={() => setIsOpen(false)}>
          <ChevronDown size={26} color={colors.white} strokeWidth={2.5} />
        </RoundButton>
      </View>

      <Text className="text-title-l font-extrabold text-navy">Report an incident</Text>
      <Text className="mt-2 text-body text-muted">
        Help make roads safer. Report potholes, damaged roads, waterlogging and other hazards in your area.
      </Text>

      <View className="mt-6 gap-3">
        <Button title="Report incident" onPress={() => goTo("/camera")} />
        <Button title="Community" variant="secondary" onPress={() => goTo("/community")} />
      </View>

      <Text className="mt-4 text-center text-caption text-muted">
        Your report can help protect other road users.
      </Text>
    </View>
  );
}

type RoundButtonProps = {
  label: string;
  onPress: () => void;
  children: ReactNode; // the arrow icon
};

/** The blue round button that opens and closes the panel */
function RoundButton({ label, onPress, children }: RoundButtonProps) {
  return (
    <Pressable
      accessibilityRole="button"
      accessibilityLabel={label}
      onPress={onPress}
      className="h-14 w-14 items-center justify-center rounded-full border-4 border-card bg-action shadow-lg active:bg-action-pressed"
    >
      {children}
    </Pressable>
  );
}
