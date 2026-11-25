import { Pressable, ScrollView, StyleSheet, Text, View } from "react-native";
import { CATEGORIES } from "./categories";

type Props = {
  selected: string[];
  onToggle: (slug: string) => void;
};

export default function CategoryChips({ selected, onToggle }: Props) {
  return (
    <View style={styles.bar}>
      <ScrollView horizontal showsHorizontalScrollIndicator={false}>
        {CATEGORIES.map((c) => {
          const isOn = selected.includes(c.slug);
          return (
            <Pressable
              key={c.slug}
              onPress={() => onToggle(c.slug)}
              style={[styles.chip, isOn && { backgroundColor: c.color, borderColor: c.color }]}
            >
              <Text style={[styles.chipText, isOn && styles.chipTextOn]}>{c.label}</Text>
            </Pressable>
          );
        })}
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  bar: { position: "absolute", top: 48, left: 0, right: 0, paddingHorizontal: 12 },
  chip: {
    paddingHorizontal: 14,
    paddingVertical: 8,
    marginRight: 8,
    borderRadius: 20,
    borderWidth: 1,
    borderColor: "#adb5bd",
    backgroundColor: "white",
  },
  chipText: { color: "#212529", fontSize: 14 },
  chipTextOn: { color: "white", fontWeight: "600" },
});
