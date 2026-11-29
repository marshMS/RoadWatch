import { Modal, Pressable, StyleSheet, Text, View } from "react-native";

import { Area } from "@/types/area";
import { Category } from "@/types/category";
import AreaSearchBar from "./area_search_bar";
import CategorySearchBar from "./category_search_bar";

type Props = {
  visible: boolean;
  onClose: () => void;
  onSelectArea: (area: Area) => void;
  categoryOptions: Category[];
  selectedCategories: string[];
  onToggleCategory: (value: string) => void;
  onClearCategories: () => void;
};

export default function SearchPanel({
  visible,
  onClose,
  onSelectArea,
  categoryOptions,
  selectedCategories,
  onToggleCategory,
  onClearCategories,
}: Props) {
  return (
    <Modal visible={visible} transparent animationType="fade" onRequestClose={onClose}>
      {/* the dimmed background: tapping it closes the panel */}
      <Pressable style={styles.backdrop} onPress={onClose} />

      <View style={styles.panel}>
        <View style={styles.header}>
          <Text style={styles.title}>Search</Text>
          <Pressable onPress={onClose} hitSlop={12} accessibilityLabel="Close search">
            <Text style={styles.close}>✕</Text>
          </Pressable>
        </View>

        <Text style={styles.label}>Area</Text>
        <AreaSearchBar
          onSelect={(area) => {
            onSelectArea(area);
            onClose(); // the map moves; the panel is no longer needed
          }}
        />

        <Text style={styles.label}>Categories</Text>
        <CategorySearchBar
          options={categoryOptions}
          selected={selectedCategories}
          onToggle={onToggleCategory}
        />

        {selectedCategories.length > 0 && (
          <Pressable onPress={onClearCategories} style={styles.clear}>
            <Text style={styles.clearText}>Clear categories</Text>
          </Pressable>
        )}
      </View>
    </Modal>
  );
}

const styles = StyleSheet.create({
  backdrop: {
    position: "absolute",
    top: 0,
    left: 0,
    right: 0,
    bottom: 0,
    backgroundColor: "rgba(0, 0, 0, 0.5)",
  },
  panel: {
    marginTop: 24,
    marginHorizontal: 12,
    padding: 16,
    borderRadius: 16,
    backgroundColor: "#09090B",
    borderWidth: 1,
    borderColor: "#3F3F46",
    elevation: 10,
  },
  header: { flexDirection: "row", justifyContent: "space-between", alignItems: "center" },
  title: { color: "white", fontSize: 18, fontWeight: "700" },
  close: { color: "#9CA3AF", fontSize: 18 },
  label: {
    color: "#9CA3AF",
    fontSize: 12,
    fontWeight: "700",
    textTransform: "uppercase",
    letterSpacing: 0.5,
    marginTop: 14,
    marginBottom: 6,
  },
  clear: { alignSelf: "flex-start", marginTop: 10 },
  clearText: { color: "#60A5FA", fontSize: 14, fontWeight: "600" },
});