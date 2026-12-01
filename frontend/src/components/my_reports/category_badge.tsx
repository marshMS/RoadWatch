import { Text, View } from "react-native";

import { colors } from "@/theme/colors";

// Each category's colour from the theme, the same colours the map uses for its pins
const CATEGORY_COLORS: Record<string, string> = {
  pothole: colors.cat.pothole,
  waterlogging: colors.cat.water,
  road_digging: colors.cat.dig,
  blocked_road: colors.cat.block,
  broken_drainage: colors.cat.drain,
  construction_debris: colors.cat.debris,
  damaged_surface: colors.cat.surface,
  accident_obstruction: colors.cat.crash,
};

type Props = {
  category: string;      // e.g. "pothole"
  categoryName: string;  // e.g. "Pothole"
};

/** A small coloured label, like "● Pothole", in the category's colour */
export default function CategoryBadge({ category, categoryName }: Props) {
  const color = CATEGORY_COLORS[category] ?? colors.muted;

  return (
    // "1A" at the end of a colour makes it see-through, so the background is a light tint
    <View className="flex-row items-center self-start rounded-full px-2.5 py-1" style={{ backgroundColor: color + "1A" }}>
      <View className="mr-1.5 h-2 w-2 rounded-full" style={{ backgroundColor: color }} />
      <Text className="text-caption font-bold" style={{ color }}>
        {categoryName}
      </Text>
    </View>
  );
}
