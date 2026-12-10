import { Pressable } from "react-native";
import { Menu } from "lucide-react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { colors } from "@/theme/colors";

type Props = {
  onPress: () => void;
};

/** The round button at the top-left of the map that opens the side panel */
export default function MenuButton({ onPress }: Props) {
  // The height of the phone's status bar, so the button sits just below it
  const insets = useSafeAreaInsets();

  return (
    <Pressable
      accessibilityRole="button"
      accessibilityLabel="Open menu"
      hitSlop={8}
      onPress={onPress}
      className="absolute left-3 h-11 w-11 items-center justify-center rounded-full bg-action shadow-md active:bg-action-tint"
      style={{ top: insets.top + 8 }}
    >
      <Menu size={22} color={colors.white} />
    </Pressable>
  );
}
