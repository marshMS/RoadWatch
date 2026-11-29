import { useEffect, useState } from "react";
import { Keyboard, Pressable, StyleSheet, Text, TextInput, View } from "react-native";

import { searchAreas } from "@/api/areas";
import { Area } from "@/types/area";

const DEBOUNCE_MS = 300;      // wait this long after the last keystroke before searching
const MIN_QUERY_LENGTH = 2;   // same rule as the backend

type Props = {
  onSelect: (area: Area) => void;
};

export default function AreaSearchBar({ onSelect }: Props) {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<Area[]>([]);
  const [open, setOpen] = useState(false);

  useEffect(() => {
    const text = query.trim();
    if (text.length < MIN_QUERY_LENGTH) {
      setResults([]);
      return;
    }

    const controller = new AbortController();
    const timer = setTimeout(async () => {
      try {
        setResults(await searchAreas(text, controller.signal));
      } catch (error) {
        if (!controller.signal.aborted) console.error("Area search failed:", error);
      }
    }, DEBOUNCE_MS);

    // a new keystroke cancels both the waiting timer and any request still in progress
    return () => {
      clearTimeout(timer);
      controller.abort();
    };
  }, [query]);

  function choose(area: Area) {
    setQuery(area.name);
    setOpen(false);
    Keyboard.dismiss();
    onSelect(area);
  }

  const showList = open && results.length > 0;

  return (
    <View style={styles.wrapper}>
      <TextInput
        value={query}
        onChangeText={(text) => {
          setQuery(text);
          setOpen(true);
        }}
        onFocus={() => setOpen(true)}
        onSubmitEditing={() => results[0] && choose(results[0])}
        placeholder="Search an area, e.g. Badda"
        placeholderTextColor="#9CA3AF"
        returnKeyType="search"
        style={styles.input}
      />

      {showList && (
        <View style={styles.list}>
          {results.map((area) => (
            <Pressable key={area.id} onPress={() => choose(area)} style={styles.item}>
              <Text style={styles.name}>{area.name}</Text>
              <Text style={styles.kind}>{area.kind_name}</Text>
            </Pressable>
          ))}
        </View>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  wrapper: { position: "absolute", top: 12, left: 64, right: 12 },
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
    justifyContent: "space-between",
    paddingHorizontal: 14,
    paddingVertical: 12,
    borderBottomWidth: 1,
    borderBottomColor: "#27272A",
  },
  name: { color: "white", fontSize: 15 },
  kind: { color: "#9CA3AF", fontSize: 13 },
});