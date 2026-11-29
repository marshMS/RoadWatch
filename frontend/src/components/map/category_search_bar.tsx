import { useState } from "react";
import { Keyboard, Pressable, StyleSheet, Text, TextInput, View } from "react-native";

import { Category } from "@/types/category";
import { COLOR_BY_SLUG } from "./categories";

type Props = {
  options: Category[];             // every category that exists
  selected: string[];              // values of the chosen ones
  onToggle: (value: string) => void;
};

const GREY = "#868e96";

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

  function choose(value: string) {
    onToggle(value);
    setQuery("");
    setOpen(false);
    Keyboard.dismiss();
  }

  return (
    <View style={styles.wrapper}>
      <TextInput
        value={query}
        onChangeText={(value) => {
          setQuery(value);
          setOpen(true);
        }}
        onFocus={() => setOpen(true)}
        onBlur={() => setOpen(false)}
        placeholder="Filter by category, e.g. pothole"
        placeholderTextColor="#9CA3AF"
        style={styles.input}
      />

      {open && suggestions.length > 0 && (
        <View style={styles.list}>
          {suggestions.map((option) => (
            <Pressable key={option.value} onPress={() => choose(option.value)} style={styles.item}>
              <View style={[styles.dot, { backgroundColor: COLOR_BY_SLUG[option.value] ?? GREY }]} />
              <Text style={styles.itemText}>{option.label}</Text>
            </Pressable>
          ))}
        </View>
      )}

      {selected.length > 0 && (
        <View style={styles.tags}>
          {selected.map((value) => (
            <Pressable key={value} onPress={() => onToggle(value)} style={styles.tag}>
              <View style={[styles.dot, { backgroundColor: COLOR_BY_SLUG[value] ?? GREY }]} />
              <Text style={styles.tagText}>{labelFor(value)}  ✕</Text>
            </Pressable>
          ))}
        </View>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  wrapper: { position: "absolute", top: 64, left: 64, right: 12 },
  input: {
    backgroundColor: "#18181B",
    color: "white",
    borderWidth: 1,
    borderColor: "#3F3F46",
    borderRadius: 12,
    paddingHorizontal: 14,
    paddingVertical: 10,
    fontSize: 15,
  },
  list: {
    marginTop: 6,
    backgroundColor: "#18181B",
    borderWidth: 1,
    borderColor: "#3F3F46",
    borderRadius: 12,
    overflow: "hidden",
  },
  item: {
    flexDirection: "row",
    alignItems: "center",
    paddingHorizontal: 14,
    paddingVertical: 12,
    borderBottomWidth: 1,
    borderBottomColor: "#27272A",
  },
  itemText: { color: "white", fontSize: 15 },
  dot: { width: 10, height: 10, borderRadius: 5, marginRight: 10 },
  tags: { flexDirection: "row", flexWrap: "wrap", gap: 6, marginTop: 6 },
  tag: {
    flexDirection: "row",
    alignItems: "center",
    backgroundColor: "#18181B",
    borderWidth: 1,
    borderColor: "#3F3F46",
    borderRadius: 999,
    paddingHorizontal: 10,
    paddingVertical: 5,
  },
  tagText: { color: "white", fontSize: 13 },
});