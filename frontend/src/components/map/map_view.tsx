import { useEffect, useRef, useState, type ComponentType, type Ref } from "react";
import { WebView as BaseWebView, type WebViewProps } from "react-native-webview";

import { Area } from "@/types/area";
import { Incident } from "@/types/incident";
import { mapHtml } from "./map_html";

// react-native-webview's types forgot the `ref` prop, so add it here.
// Through the ref we can run JavaScript inside the map page.
type MapPage = { injectJavaScript: (script: string) => void };
const WebView = BaseWebView as ComponentType<WebViewProps & { ref?: Ref<MapPage> }>;

type Props = {
  incidents: Incident[];
  onIncidentPress: (id: number) => void;
  onMapPress: () => void;
  focusArea?: Area | null;   // when set, the map zooms to fit this area
};

/** The Leaflet map with one pin per incident */
export default function MapView({ incidents, onIncidentPress, onMapPress, focusArea }: Props) {
  const webviewRef = useRef<MapPage>(null);
  const [ready, setReady] = useState(false);

  // Draw the pins when the page is ready and whenever the incidents change
  const pins = JSON.stringify(incidents);
  useEffect(() => {
    if (!ready) return;
    webviewRef.current?.injectJavaScript(`window.showIncidents(${pins}); true;`);
  }, [pins, ready]);

  // Move the map when an area is chosen in the search bar
  useEffect(() => {
    if (!focusArea || !ready) return;
    webviewRef.current?.injectJavaScript(`window.fitArea(${JSON.stringify(focusArea)}); true;`);
  }, [focusArea, ready]);

  // Messages sent by the map page
  const handleMessage: WebViewProps["onMessage"] = (event) => {
    const message = JSON.parse(event.nativeEvent.data);

    if (message.type === "incidentTapped") {
      onIncidentPress(message.id);
    } else if (message.type === "mapTapped") {
      onMapPress();
    } else if (message.type === "pageError") {
      console.warn("Map page error:", message.message, "at line", message.line);
    }
  };

  return (
    <WebView
      ref={webviewRef}
      originWhitelist={["*"]}
      source={{ html: mapHtml }}
      style={{ flex: 1 }}
      onLoadEnd={() => setReady(true)}
      onMessage={handleMessage}
    />
  );
}