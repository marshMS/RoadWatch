import { Pressable, StyleSheet } from "react-native";
import { Menu } from "lucide-react-native";

import { useSafeAreaInsets } from "react-native-safe-area-context";
import { colors } from "@/theme/colors";

type Props = {
  onPress: () => void;
};

/** Opens the side panel */
export default function MenuButton({ onPress }: Props) {
  const insets = useSafeAreaInsets();

  return (
    <Pressable
      accessibilityRole="button"
      accessibilityLabel="Open menu"
      hitSlop={4}
      onPress={onPress}
      style={[styles.button, { top: insets.top + 8 }]}
    >
      <Menu size={24} color={colors.navy} />
    </Pressable>
  );
}

const styles = StyleSheet.create({
  // above the category chips, where the zoom buttons were
  button: {
    position: "absolute",
    top: 4,
    left: 12,
    width: 40,
    height: 40,
    alignItems: "center",
    justifyContent: "center",
    borderRadius: 12,
    backgroundColor: "white",
    elevation: 4,
    shadowColor: "#000",
    shadowOffset: { width: 0, height: 1 },
    shadowOpacity: 0.2,
    shadowRadius: 3,
  },
});
