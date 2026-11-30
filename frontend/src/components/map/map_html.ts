import { COLOR_BY_SLUG, ICON_BY_SLUG } from "./categories";

// The map opens near NSU
const NSU_LAT = 23.815;
const NSU_LNG = 90.426;

// The web page shown inside the map's WebView. Leaflet draws the map and one pin per incident.
export const mapHtml = `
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
      // No +/- buttons; pinch to zoom
      var map = L.map("map", { zoomControl: false }).setView([${NSU_LAT}, ${NSU_LNG}], 15);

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

      var incidentLayer = L.layerGroup().addTo(map);

      // One pin per incident, coloured by category
      function addPin(incident) {
        var color = COLORS[incident.category] || "#868e96";
        var icon = ICONS[incident.category] || "";

        var pin = L.marker([incident.latitude, incident.longitude], {
          icon: L.divIcon({
            className: "incident-pin",
            html: '<div class="pin" style="background:' + color + '">' +
                    '<div class="pin-icon">' + icon + '</div>' +
                  '</div>',
            iconSize: [32, 32],
            iconAnchor: [16, 34],   // which point of the icon sits exactly on the location
          }),
        });

        pin.on("click", function (e) {
          L.DomEvent.stopPropagation(e);   // the map must not also see this click
          send({ type: "incidentTapped", id: incident.id });
        });
        pin.addTo(incidentLayer);
      }

      // A tap on empty map closes the card
      map.on("click", function () {
        send({ type: "mapTapped" });
      });

      // The app calls this with the list of incidents to show
      window.showIncidents = function (incidents) {
        try {
          incidentLayer.clearLayers();
          incidents.forEach(addPin);
        } catch (err) {
          send({ type: "pageError", message: String(err), line: "showIncidents" });
        }
      };
      // The app calls this to show a whole area
      window.fitArea = function (area) {
        try {
          map.fitBounds(
            [[area.min_lat, area.min_lng], [area.max_lat, area.max_lng]],
            { padding: [24, 24] }   
          );
        } catch (err) {
          send({ type: "pageError", message: String(err), line: "fitArea" });
        }
      };
    </script>
  </body>
</html>
`;
