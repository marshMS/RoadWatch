import { useEffect, useState } from "react";
import { Keyboard, Pressable, Text, TextInput, View } from "react-native";
import { MapPin } from "lucide-react-native";

import { searchAreas } from "@/api/areas";
import { Area } from "@/types/area";
import { colors } from "@/theme/colors";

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
    <View>
      <TextInput
        autoFocus
        value={query}
        onChangeText={(text) => {
          setQuery(text);
          setOpen(true);
        }}
        onFocus={() => setOpen(true)}
        onSubmitEditing={() => results[0] && choose(results[0])}
        placeholder="Search an area, e.g. Badda"
        placeholderTextColor={colors.disabled}
        returnKeyType="search"
        className="min-h-12 rounded-field border-[1.5px] border-field bg-card px-3 text-body text-ink"
      />

      {/* The matching areas, under the search box */}
      {showList && (
        <View className="mt-1.5 overflow-hidden rounded-field border border-field bg-card">
          {results.map((area) => (
            <Pressable
              key={area.id}
              onPress={() => choose(area)}
              className="flex-row items-center border-b border-disabled-bg px-3 py-3 active:bg-action-tint"
            >
              <MapPin size={16} color={colors.action} />
              <Text className="ml-2 flex-1 text-body text-ink">{area.name}</Text>
              <Text className="text-small text-muted">{area.kind_name}</Text>
            </Pressable>
          ))}
        </View>
      )}
    </View>
  );
}
