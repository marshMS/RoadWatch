import { Modal, Pressable, Text, View } from "react-native";
import { Search, X } from "lucide-react-native";

import Button from "@/components/ui/Button";
import { Area } from "@/types/area";
import { Category } from "@/types/category";
import { colors } from "@/theme/colors";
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

/** A white panel at the top of the map to search an area and filter by category */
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
      {/* The dimmed background: tapping it closes the panel */}
      <Pressable className="absolute inset-0 bg-black/50" onPress={onClose} />

      <View className="mx-3 mt-6 rounded-2xl bg-card p-4 shadow-lg">
        {/* Title and close button */}
        <View className="flex-row items-center">
          <View className="h-9 w-9 items-center justify-center rounded-full bg-action-tint">
            <Search size={18} color={colors.action} />
          </View>
          <Text className="ml-3 flex-1 text-title-m font-extrabold text-navy">Search the map</Text>

          <Pressable
            onPress={onClose}
            hitSlop={12}
            accessibilityLabel="Close search"
            className="h-8 w-8 items-center justify-center rounded-full bg-surface"
          >
            <X size={16} color={colors.muted} />
          </Pressable>
        </View>

        <Text className="mb-1.5 mt-4 text-caption font-bold uppercase text-muted">Area</Text>
        <AreaSearchBar
          onSelect={(area) => {
            onSelectArea(area);
            onClose(); // the map moves; the panel is no longer needed
          }}
        />

        <Text className="mb-1.5 mt-4 text-caption font-bold uppercase text-muted">Categories</Text>
        <CategorySearchBar
          options={categoryOptions}
          selected={selectedCategories}
          onToggle={onToggleCategory}
        />

        {selectedCategories.length > 0 && (
          <Button
            title="Clear categories"
            variant="ghost"
            size="small"
            onPress={onClearCategories}
            className="mt-2 self-start"
          />
        )}
      </View>
    </Modal>
  );
}
