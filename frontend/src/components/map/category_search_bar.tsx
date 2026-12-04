import { useState } from "react";
import { Pressable, Text, View } from "react-native";
import { Check, ChevronDown, ChevronUp, X } from "lucide-react-native";

import { Category } from "@/types/category";
import { colors } from "@/theme/colors";
import { COLOR_BY_SLUG } from "./categories";

type Props = {
  options: Category[];             // every category that exists
  selected: string[];              // values of the chosen ones
  onToggle: (value: string) => void;
};

/** A dropdown of categories: tap the box to open the list, tap a category to choose it. No keyboard. */
export default function CategorySearchBar({ options, selected, onToggle }: Props) {
  const [open, setOpen] = useState(false);

  const labelFor = (value: string) =>
    options.find((option) => option.value === value)?.label ?? value;

  // Each category's colour, the same one its pins use on the map
  const colorFor = (value: string) => COLOR_BY_SLUG[value] ?? colors.muted;

  return (
    <View>
      {/* The dropdown box */}
      <Pressable
        onPress={() => setOpen(!open)}
        accessibilityRole="button"
        accessibilityLabel="Choose categories"
        className={`min-h-12 flex-row items-center rounded-field border-[1.5px] bg-card px-3 ${open ? "border-action" : "border-field"}`}
      >
        <Text className={`flex-1 text-body ${selected.length > 0 ? "text-ink" : "text-disabled"}`}>
          {selected.length > 0 ? `${selected.length} selected` : "Filter by category"}
        </Text>
        {open ? <ChevronUp size={20} color={colors.muted} /> : <ChevronDown size={20} color={colors.muted} />}
      </Pressable>

      {/* The list of categories, while the dropdown is open */}
      {open && (
        <View className="mt-1.5 overflow-hidden rounded-field border border-field bg-card">
          {options.map((option) => {
            const isSelected = selected.includes(option.value);

            return (
              <Pressable
                key={option.value}
                onPress={() => onToggle(option.value)}
                accessibilityRole="checkbox"
                accessibilityState={{ checked: isSelected }}
                className="flex-row items-center border-b border-disabled-bg px-3 py-3 active:bg-action-tint"
              >
                <View className="mr-2.5 h-2.5 w-2.5 rounded-full" style={{ backgroundColor: colorFor(option.value) }} />
                <Text className="flex-1 text-body text-ink">{option.label}</Text>
                {isSelected ? <Check size={18} color={colors.action} strokeWidth={3} /> : null}
              </Pressable>
            );
          })}
        </View>
      )}

      {/* The chosen categories; tap one to remove it */}
      {selected.length > 0 && (
        <View className="mt-2 flex-row flex-wrap gap-1.5">
          {selected.map((value) => (
            // "1A" at the end of a colour makes it see-through, so the background is a light tint
            <Pressable
              key={value}
              onPress={() => onToggle(value)}
              accessibilityLabel={`Remove ${labelFor(value)}`}
              className="flex-row items-center rounded-full px-2.5 py-1"
              style={{ backgroundColor: colorFor(value) + "1A" }}
            >
              <View className="mr-1.5 h-2 w-2 rounded-full" style={{ backgroundColor: colorFor(value) }} />
              <Text className="mr-1 text-caption font-bold" style={{ color: colorFor(value) }}>
                {labelFor(value)}
              </Text>
              <X size={12} color={colorFor(value)} />
            </Pressable>
          ))}
        </View>
      )}
    </View>
  );
}
