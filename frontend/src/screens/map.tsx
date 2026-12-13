import { useCallback, useEffect, useState } from "react";
import { View } from "react-native";
import { useFocusEffect, useLocalSearchParams } from "expo-router";

import { getIncidents } from "@/api/incidents";
import SidePanel from "@/components/home/SidePanel";

import { getCategories } from "@/api/categories";
import { CATEGORIES } from "@/components/map/categories";
import { Category } from "@/types/category";

import SearchButton from "@/components/map/search_button";
import SearchPanel from "@/components/map/search_panel";

import IncidentCard from "@/components/map/incident_card";
import MapView from "@/components/map/map_view";
import MenuButton from "@/components/map/menu_button";
import Panel from "@/components/map/panel";
import { Area } from "@/types/area"; 
import { Incident } from "@/types/incident";
import AIChatButton from "@/components/map/ai_chat_button";

export default function MapScreen() {
  // The id of the report the user has just submitted, if any
  const { reported } = useLocalSearchParams<{ reported?: string }>();

  const [incidents, setIncidents] = useState<Incident[]>([]);
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const [categories, setCategories] = useState<string[]>([]);
  const [menuOpen, setMenuOpen] = useState(false);
  const [focusArea, setFocusArea] = useState<Area | null>(null); 
  const [categoryOptions, setCategoryOptions] = useState<Category[]>([]);
  const [searchOpen, setSearchOpen] = useState(false);

  // Load the incidents every time the map is shown: when the app opens, and when coming back
  // from another screen, so a new report appears and a resolved one disappears straight away
  useFocusEffect(
    useCallback(() => {
      async function loadIncidents() {
        try {
          setIncidents(await getIncidents()); // the backend leaves out resolved incidents
        } catch (error) {
          console.error("Error fetching incidents:", error);
        }
      }

      loadIncidents();
    }, [reported])
  );

  useEffect(() => {
  async function loadCategories() {
    try {
      setCategoryOptions(await getCategories());
    } catch (error) {
      console.error("Error fetching categories:", error);
      // still usable offline: fall back to the app's own list
      setCategoryOptions(CATEGORIES.map((c) => ({ value: c.slug, label: c.label })));
    }
  }

  loadCategories();
  }, []);

  // With no category selected, show everything
  const visible =
    categories.length === 0
      ? incidents
      : incidents.filter((incident) => categories.includes(incident.category));

  const selected = visible.find((incident) => incident.id === selectedId);

  function toggleCategory(slug: string) {
    if (categories.includes(slug)) {
      setCategories(categories.filter((category) => category !== slug));
    } else {
      setCategories([...categories, slug]);
    }
  }

  function showArea(area: Area) {
    setSelectedId(null);       // close any open card
    setFocusArea({ ...area }); // a new object every time, so choosing the same area again still moves the map
  }

  return (
    <View style={{ flex: 1 }}>
      <MapView
        incidents={visible}
        onIncidentPress={setSelectedId}
        onMapPress={() => setSelectedId(null)}
        focusArea={focusArea}
      />

      {selected ? (
        <IncidentCard incident={selected} onClose={() => setSelectedId(null)} />
      ) : (
        <Panel />
      )}

    <MenuButton onPress={() => setMenuOpen(true)} />
    <SearchButton onPress={() => setSearchOpen(true)} activeFilters={categories.length} />
    <SearchPanel
      visible={searchOpen}
      onClose={() => setSearchOpen(false)}
      onSelectArea={showArea}
      categoryOptions={categoryOptions}
      selectedCategories={categories}
      onToggleCategory={toggleCategory}
      onClearCategories={() => setCategories([])}
    />
    <SidePanel visible={menuOpen} onClose={() => setMenuOpen(false)} />
    </View>
  );
}