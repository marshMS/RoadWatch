import { ReactNode } from "react";
import { Pressable, Text, View } from "react-native";
import { ChevronRight } from "lucide-react-native";

import { colors } from "@/theme/colors";

type Props = {
  icon: ReactNode;      // e.g. <ClipboardList size={22} color={colors.action} />
  title: string;        // e.g. "My reports"
  description: string;  // e.g. "Track the issues you reported"
  onPress: () => void;
};

/** One tappable line in the Menu: an icon in a circle, a title, a short description and an arrow */
export default function MenuRow({ icon, title, description, onPress }: Props) {
  return (
    <Pressable
      onPress={onPress}
      accessibilityRole="button"
      accessibilityLabel={title}
      className="flex-row items-center gap-3 rounded-btn bg-card p-4 active:opacity-70"
    >
      <View className="h-10 w-10 items-center justify-center rounded-full bg-action-tint">{icon}</View>

      <View className="flex-1">
        <Text className="text-body font-bold text-ink">{title}</Text>
        <Text className="text-small text-muted">{description}</Text>
      </View>

      <ChevronRight size={20} color={colors.muted} />
    </Pressable>
  );
}
