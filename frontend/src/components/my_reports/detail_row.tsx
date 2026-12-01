import { ReactNode } from "react";
import { Text, View } from "react-native";

type Props = {
  icon: ReactNode; // e.g. <MapPin size={18} color={colors.action} />
  label: string;   // e.g. "Location"
  value: string;   // e.g. "23.8069, 90.3687"
};

/** One line of facts on the report screen: an icon in a circle, a small label and its value */
export default function DetailRow({ icon, label, value }: Props) {
  return (
    <View className="flex-row items-center py-3">
      <View className="h-10 w-10 items-center justify-center rounded-full bg-action-tint">{icon}</View>

      <View className="ml-3 flex-1">
        <Text className="text-caption text-muted">{label}</Text>
        <Text className="text-body font-semibold text-ink">{value}</Text>
      </View>
    </View>
  );
}
