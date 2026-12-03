import { useState } from "react";
import { Keyboard, Pressable, Text, TextInput, View } from "react-native";
import { X } from "lucide-react-native";

import { Category } from "@/types/category";
import { colors } from "@/theme/colors";
import { COLOR_BY_SLUG } from "./categories";

type Props = {
  options: Category[];             // every category that exists
  selected: string[];              // values of the chosen ones
  onToggle: (value: string) => void;
};

export default function CategorySearchBar({ options, selected, onToggle }: Props) {
  const [query, setQuery] = useState("");
  const [open, setOpen] = useState(false);

  // Only a handful of categories, so filter here instead of asking the server
  const text = query.trim().toLowerCase();
  const suggestions = options.filter(
    (option) => !selected.includes(option.value) && option.label.toLowerCase().includes(text)
  );

  const labelFor = (value: string) =>
    options.find((option) => option.value === value)?.label ?? value;

  // Each category's colour, the same one its pins use on the map
  const colorFor = (value: string) => COLOR_BY_SLUG[value] ?? colors.muted;

  function choose(value: string) {
    onToggle(value);
    setQuery("");
    setOpen(false);
    Keyboard.dismiss();
  }

  return (
    <View>
      <TextInput
        value={query}
        onChangeText={(value) => {
          setQuery(value);
          setOpen(true);
        }}
        onFocus={() => setOpen(true)}
        onBlur={() => setOpen(false)}
        placeholder="Filter by category, e.g. pothole"
        placeholderTextColor={colors.disabled}
        className="min-h-12 rounded-field border-[1.5px] border-field bg-card px-3 text-body text-ink"
      />

      {/* The categories that match what was typed */}
      {open && suggestions.length > 0 && (
        <View className="mt-1.5 overflow-hidden rounded-field border border-field bg-card">
          {suggestions.map((option) => (
            <Pressable
              key={option.value}
              onPress={() => choose(option.value)}
              className="flex-row items-center border-b border-disabled-bg px-3 py-3 active:bg-action-tint"
            >
              <View className="mr-2.5 h-2.5 w-2.5 rounded-full" style={{ backgroundColor: colorFor(option.value) }} />
              <Text className="text-body text-ink">{option.label}</Text>
            </Pressable>
          ))}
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
