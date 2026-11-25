import { useEffect, useState } from "react";
import { View } from "react-native";
import { useLocalSearchParams } from "expo-router";

import { getIncidents } from "@/api/incidents";
import SidePanel from "@/components/home/SidePanel";
import CategoryChips from "@/components/map/category_chips";
import IncidentCard from "@/components/map/incident_card";
import MapView from "@/components/map/map_view";
import MenuButton from "@/components/map/menu_button";
import Panel from "@/components/map/panel";
import { Incident } from "@/types/incident";

export default function MapScreen() {
  // The id of the report the user has just submitted, if any
  const { reported } = useLocalSearchParams<{ reported?: string }>();

  const [incidents, setIncidents] = useState<Incident[]>([]);
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const [categories, setCategories] = useState<string[]>([]);
  const [menuOpen, setMenuOpen] = useState(false);

  // Load every incident once when the map opens, and again after a new report
  useEffect(() => {
    async function loadIncidents() {
      try {
        setIncidents(await getIncidents());
      } catch (error) {
        console.error("Error fetching incidents:", error);
      }
    }

    loadIncidents();
  }, [reported]);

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

  return (
    <View style={{ flex: 1 }}>
      <MapView
        incidents={visible}
        onIncidentPress={setSelectedId}
        onMapPress={() => setSelectedId(null)}
      />

      {selected ? (
        <IncidentCard incident={selected} onClose={() => setSelectedId(null)} />
      ) : (
        <Panel />
      )}

      <CategoryChips selected={categories} onToggle={toggleCategory} />
      <MenuButton onPress={() => setMenuOpen(true)} />
      <SidePanel visible={menuOpen} onClose={() => setMenuOpen(false)} />
    </View>
  );
}
