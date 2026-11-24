import { useEffect, useRef, useState } from "react";
import { StyleSheet, View } from "react-native";
import { WebView } from "react-native-webview";

import IncidentCard from "./IncidentCard";
import { IncidentCollection, Bounds } from "./types";
import { COLOR_BY_SLUG, ICON_BY_SLUG } from "./categories";
import CategoryChips from "./CategoryChips";
import Panel from "./Panel";

import { API_URL } from "@/api/api";


const NSU_LAT = 23.815;
const NSU_LNG = 90.426;

const html = `
<!DOCTYPE html>
<html>
  <head>
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
    <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
    <style>
      html, body { margin: 0; height: 100%; }
      #map { height: 100%; }
      .incident-pin { background: none; border: none; }   /* removes Leaflet's default white box */

      .pin {
        width: 32px;
        height: 32px;
        border-radius: 50% 50% 50% 0;   /* round on three corners, pointed on one */
        transform: rotate(-45deg);      /* turn the pointed corner downwards */
        border: 2px solid white;
        box-shadow: 0 1px 4px rgba(0, 0, 0, 0.4);
        display: flex;
        align-items: center;
        justify-content: center;
      }

      .pin-icon {
        transform: rotate(45deg);       /* turn the icon back upright */
        color: white;                   /* Lucide icons draw in the current text colour */
        width: 18px;
        height: 18px;
      }

      .pin-icon svg { width: 18px; height: 18px; }
    </style>
  </head>
  <body>
    <div id="map"></div>
    <script>
      var map = L.map("map").setView([${NSU_LAT}, ${NSU_LNG}], 15);

      L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
        maxZoom: 19,
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
      }).addTo(map);

      // Marker colour per category slug
      var COLORS = ${JSON.stringify(COLOR_BY_SLUG)};
      var ICONS = ${JSON.stringify(ICON_BY_SLUG)};
      function send(message) {
        window.ReactNativeWebView.postMessage(JSON.stringify(message));
      }

      window.onerror = function (message, source, line) {
        send({ type: "pageError", message: String(message), line: line });
      };

      // Each feature becomes a coloured circle that reports taps
      var incidentLayer = L.geoJSON(null, {
        pointToLayer: function (feature, latlng) {
          var slug = feature.properties.category;
          var color = COLORS[slug] || "#868e96";
          var icon = ICONS[slug] || "";

          return L.marker(latlng, {
            icon: L.divIcon({
              className: "incident-pin",
              html: '<div class="pin" style="background:' + color + '">' +
                      '<div class="pin-icon">' + icon + '</div>' +
                    '</div>',
              iconSize: [32, 32],
              iconAnchor: [16, 34],   // which point of the icon sits exactly on the location
            }),
          });
        },
        onEachFeature: function (feature, layer) {
          layer.on("click", function (e) {
            L.DomEvent.stopPropagation(e);   // the map must not also see this click
            send({ type: "incidentTapped", id: feature.id });
          });
        },
      }).addTo(map);

      // A tap on empty map closes the card
      map.on("click", function () {
        send({ type: "mapTapped" });
      });

      function sendBounds() {
        var b = map.getBounds();
        send({
          type: "boundsChanged",
          minLat: b.getSouth(),
          maxLat: b.getNorth(),
          minLng: b.getWest(),
          maxLng: b.getEast(),
        });
      }
      
      map.on("moveend", sendBounds);   // after every pan or zoom
      sendBounds();

      // The app calls this with a FeatureCollection
      window.showIncidents = function (data) {
        try {
          incidentLayer.clearLayers();
          incidentLayer.addData(data);
        } catch (err) {
          send({ type: "pageError", message: String(err), line: "showIncidents" });
        }
      };
    </script>
  </body>
</html>
`;

export default function MapScreen() {

  const webviewRef = useRef<WebView>(null);
  const [incidents, setIncidents] = useState<IncidentCollection | null>(null);
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const [mapReady, setMapReady] = useState(false);
  const [categories, setCategories] = useState<string[]>([]);
  const [bounds, setBounds] = useState<Bounds | null>(null);

  useEffect(() => {
    if (!bounds) return;   // wait until the map has reported its area

    const params = new URLSearchParams();
    if (categories.length > 0) {
      params.set("category", categories.join(","));
    }

    params.set("min_lat", String(bounds.minLat));
    params.set("max_lat", String(bounds.maxLat));
    params.set("min_lng", String(bounds.minLng));
    params.set("max_lng", String(bounds.maxLng));
      
    const controller = new AbortController();
    fetch(`${API_URL}/api/incidents/?${params.toString()}`, { signal: controller.signal })
      .then((response) => {
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        return response.json();
      })
      .then((data: IncidentCollection) => setIncidents(data))
      .catch((error) => {
        if (controller.signal.aborted) return;
        console.error("Error fetching incidents:", error);
      });

    return () => controller.abort();   
  }, [categories, bounds]);

  // When both the data and the page are ready, draw the markers
  useEffect(() => {
    if (!incidents || !mapReady) return;
    webviewRef.current?.injectJavaScript(
      `window.showIncidents(${JSON.stringify(incidents)}); true;`
    );
  }, [incidents, mapReady]);

  const selected =
    incidents?.features.find((feature) => feature.id === selectedId) ?? null;

  const toggleCategory = (slug: string) =>
  setCategories((prev) =>
    prev.includes(slug) ? prev.filter((s) => s !== slug) : [...prev, slug]
  );
  console.log("selected:", selectedId, selected?.id);

  return (
    <View style={styles.container}>
      <WebView
        ref={webviewRef}
        originWhitelist={["*"]}
        source={{ html }}
        style={styles.container}
        onLoadEnd={() => setMapReady(true)}
        onMessage={(event) => {
          const message = JSON.parse(event.nativeEvent.data);
          if (message.type === "incidentTapped") {
            setSelectedId(message.id);
          } else if (message.type === "mapTapped") {
            setSelectedId(null);
          } else if(message.type === "boundsChanged"){
            setBounds({
              minLat: message.minLat,
              maxLat: message.maxLat,
              minLng: message.minLng,
              maxLng: message.maxLng,
            });
          }
          else if (message.type === "pageError") {
            console.warn("Map page error:", message.message, "at line", message.line);
          }
        }}
      />

      {selected && (
        <IncidentCard incident={selected} onClose={() => setSelectedId(null)} />
      )}
      {/* {!selected && <Panel />} */}
      <CategoryChips selected={categories} onToggle={toggleCategory} />
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1 },
});