import { Pressable, StyleSheet, Text, View } from "react-native";
import { Search } from "lucide-react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

type Props = {
  onPress: () => void;
  activeFilters: number; // how many categories are selected
};

export default function SearchButton({ onPress, activeFilters }: Props) {
  const insets = useSafeAreaInsets();

  return (
    <View style={[styles.wrapper, { top: insets.top + 8 }]}>
      <Pressable
        onPress={onPress}
        style={styles.button}
        hitSlop={8}
        accessibilityRole="button"
        accessibilityLabel="Search areas and categories"
      >
        <Search size={18} color="#FFFFFF" strokeWidth={2.5} />
      </Pressable>

      {activeFilters > 0 && (
        <View style={styles.badge} pointerEvents="none">
          <Text style={styles.badgeText}>{activeFilters}</Text>
        </View>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  wrapper: { position: "absolute", top: 4, right: 12 },
  button: {
    width: 40,
    height: 40,
    borderRadius: 24,
    backgroundColor: "#166BDB",
    borderWidth: 1,
    borderColor: "#d7d7e5",
    alignItems: "center",
    justifyContent: "center",
    elevation: 6,
  },
  badge: {
    position: "absolute",
    top: -4,
    right: -4,
    minWidth: 20,
    height: 20,
    paddingHorizontal: 5,
    borderRadius: 10,
    backgroundColor: "#2563EB",
    alignItems: "center",
    justifyContent: "center",
  },
  badgeText: { color: "white", fontSize: 12, fontWeight: "700" },
});