
import { View, Text } from "react-native";
import { WebView } from "react-native-webview";
import * as Loc from "expo-location";
import { useEffect, useState, useRef } from "react";
import { API_URL } from "@/api/api";

type Incident = {
    id: number;
    category: string;
    description: string;
    latitude: number;
    longitude: number;
    created_at: string;
};

export default function MapLeaf() {
    const [permStat, setPermStat] = useState("Checking location permission");
    const [coords, setCoords] = useState<{
        latitude: number;
        longitude: number;
    } | null>(null);

    const [incidents, setIncidents] = useState<Incident[]>([]);
    const [mapLoaded, setMapLoaded] = useState(false);

    const webViewRef = useRef<WebView>(null);

    // Request location permission and get GPS coordinates
    useEffect(() => {
        async function getPerm() {
            try {
                const permission =
                    await Loc.requestForegroundPermissionsAsync();

                if (permission.status === "granted") {
                    setPermStat("Location permission granted");

                    const location = await Loc.getCurrentPositionAsync({
                        accuracy: Loc.Accuracy.Balanced,
                    });

                    setCoords({
                        latitude: location.coords.latitude,
                        longitude: location.coords.longitude,
                    });
                } else {
                    setPermStat("Location permission denied");
                }
            } catch (error) {
                console.error("Location error:", error);
                setPermStat("Unable to get location");
            }
        }

        getPerm();
    }, []);

    // Fetch incidents from Django
    useEffect(() => {
        async function getIncidents() {
            try {
                const response = await fetch(
                    `${API_URL}/api/incidents/`
                );

                if (!response.ok) {
                    throw new Error(
                        `Server returned ${response.status}`
                    );
                }

                const data: Incident[] = await response.json();

                setIncidents(data);
                console.log("Incidents received:", data);
            } catch (error) {
                console.error("Incident fetch error:", error);
            }
        }

        getIncidents();
    }, []);

    // Send incidents to Leaflet when the map is ready
    useEffect(() => {
        if (!mapLoaded) return;

        const incidentData = JSON.stringify(incidents);

        webViewRef.current?.injectJavaScript(
            `showIncidents(${JSON.stringify(incidentData)}); true;`
        );
    }, [incidents, mapLoaded]);

    const mapHtml = `
        <!DOCTYPE html>
        <html>
        <head>
            <meta name="viewport" content="width=device-width, initial-scale=1.0">

            <link
                rel="stylesheet"
                href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"
            />

            <style>
                html, body, #map {
                    height: 100%;
                    width: 100%;
                    margin: 0;
                }

                .incident-badge {
                    width: 38px;
                    height: 38px;
                    border-radius: 50%;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    font-size: 21px;
                    font-weight: bold;
                    box-sizing: border-box;
                    box-shadow: 0 2px 8px rgba(0,0,0,0.4);
                }
            </style>
        </head>

        <body>
            <div id="map"></div>

            <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>

            <script>
                const map = L.map('map').setView(
                    [23.815, 90.426],
                    15
                );

                L.tileLayer(
                    'https://tile.openstreetmap.org/{z}/{x}/{y}.png',
                    {
                        attribution: '&copy; OpenStreetMap contributors',
                        maxZoom: 19
                    }
                ).addTo(map);

                const incidentLayer = L.layerGroup().addTo(map);

                // Return a custom icon for each incident category
                function getIncidentIcon(category) {
                    const styles = {
                        pothole: {
                            symbol: '●',
                            color: '#FACC15',
                            background: '#292929'
                        },
                        broken_road: {
                            symbol: '🚧',
                            color: '#FB923C',
                            background: '#422006'
                        },
                        waterlogging: {
                            symbol: '≈',
                            color: '#38BDF8',
                            background: '#082F49'
                        },
                        open_drain: {
                            symbol: '⚠',
                            color: '#F87171',
                            background: '#450A0A'
                        }
                    };

                    const style = styles[category] || {
                        symbol: '?',
                        color: '#FFFFFF',
                        background: '#444444'
                    };

                    const html =
                        '<div class="incident-badge" style="' +
                        'background:' + style.background + ';' +
                        'border:2px solid ' + style.color + ';' +
                        'color:' + style.color + ';">' +
                        style.symbol +
                        '</div>';

                    return L.divIcon({
                        className: '',
                        html: html,
                        iconSize: [38, 38],
                        iconAnchor: [19, 19],
                        popupAnchor: [0, -20]
                    });
                }

                // Safely display text inside popup HTML
                function escapeHTML(value) {
                    return String(value || '').replace(
                        /[&<>"']/g,
                        function (char) {
                            return {
                                '&': '&amp;',
                                '<': '&lt;',
                                '>': '&gt;',
                                '"': '&quot;',
                                "'": '&#39;'
                            }[char];
                        }
                    );
                }

                // Display incidents on the map
                function showIncidents(incidentJson) {
                    const incidents = JSON.parse(incidentJson);

                    incidentLayer.clearLayers();

                    const markerBounds = [];

                    incidents.forEach(function (incident) {
                        const position = [
                            incident.latitude,
                            incident.longitude
                        ];

                        const marker = L.marker(position, {
                            icon: getIncidentIcon(incident.category)
                        });

                        const popupContent =
                            '<strong>' +
                            escapeHTML(incident.category.replace('_', ' ')) +
                            '</strong><br>' +
                            escapeHTML(incident.description);

                        marker
                            .addTo(incidentLayer)
                            .bindPopup(popupContent);

                        markerBounds.push(position);
                    });

                    if (markerBounds.length > 0) {
                        map.fitBounds(markerBounds, {
                            padding: [40, 40],
                            maxZoom: 16
                        });
                    }
                }

                // Tell React Native that Leaflet is ready
                window.ReactNativeWebView.postMessage('MAP_READY');
            </script>
        </body>
        </html>
    `;

    return (
        <View style={{ flex: 1 }}>
            <Text>
                {permStat}
                {coords ? " • GPS acquired" : ""}
            </Text>

            <WebView
                ref={webViewRef}
                style={{ flex: 1 }}
                source={{ html: mapHtml }}
                javaScriptEnabled
                domStorageEnabled
                onMessage={(event) => {
                    if (event.nativeEvent.data === "MAP_READY") {
                        console.log("Leaflet map ready");
                        setMapLoaded(true);
                    }
                }}
                onError={(event) => {
                    console.error(
                        "WebView error:",
                        event.nativeEvent
                    );
                }}
            />
        </View>
    );
}
