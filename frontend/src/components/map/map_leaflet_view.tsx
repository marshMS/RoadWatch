
import { View, Text } from "react-native";
import { WebView } from "react-native-webview";
import * as Loc from "expo-location";
import { useEffect, useState, useRef } from "react";

export default function MapLeaf() {

    const [permStat, setPermStat] = useState("Checking Location Permission");

    const [coords, setCoords] = useState<{
            latitude: number;
            longitude: number;
            } | null>(null);
    
    const webViewRef = useRef<WebView>(null);

    useEffect(()=> {
        async function getPerm() {
                const { status }:any = await Loc.requestForegroundPermissionsAsync();

                  

                if (status === "granted") {
                    setPermStat("Location Permission Granted");

                    const location = await Loc.getCurrentPositionAsync({});

                    setCoords({
                        latitude: location.coords.latitude,
                        longitude: location.coords.longitude,
                    });
                }
                else{
                    setPermStat("Location Permission Denined");
                }
            }
        getPerm(); 
    }, []);

    useEffect(() => {
        if (coords === null) return;

        webViewRef.current?.injectJavaScript(`
            updateUserLocation(
                ${coords.latitude},
                ${coords.longitude}
            );
            true;
        `);
    }, [coords]);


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
            </style>
        </head>
        <body>
            <div id="map"></div>

            <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
            <script>
            const map = L.map('map').setView([23.815, 90.426], 15);

            function updateUserLocation(latitude, longitude) {
                map.setView([latitude, longitude], 16);

                L.marker([latitude, longitude])
                    .addTo(map)
                    .bindPopup('Your location')
                    .openPopup();
            }

            L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
                attribution: '&copy; OpenStreetMap contributors',
                maxZoom: 19
            }).addTo(map);
            </script>
        </body>
        </html>
    `;

  return (
    <View style={{ flex: 1 }}>
      <Text>{permStat}</Text>
      <WebView
        ref={webViewRef}
        key={mapHtml}
        style={{ flex: 1 }}
        source={{ html: mapHtml }}
        javaScriptEnabled
        domStorageEnabled
      />
    </View>
  );
}
