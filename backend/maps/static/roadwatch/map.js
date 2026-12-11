/*
  RoadWatch admin maps (Leaflet + OpenStreetMap).
  #rw-map            the live map, fed by the staff GeoJSON endpoint in data-source
  #rw-incident-map   one incident and the others near it, fed by a json_script block
  Popups are built with textContent: titles and labels come from citizens.
*/
(function () {
  "use strict";

  const DHAKA = [23.78, 90.4];
  const OSM_TILES = "https://tile.openstreetmap.org/{z}/{x}/{y}.png";
  const OSM_ATTRIBUTION = '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors';

  // Pins match the phone app's map: the same colour and icon per category, copied from
  // frontend/src/components/map/categories.ts. Keys match Incident.Category in maps/models.py.
  const SVG = (paths) =>
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" ' +
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' + paths + "</svg>";

  const CATEGORIES = {
    pothole: {
      colour: "#123B5D",
      icon: SVG('<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3"/><path d="M12 9v4"/><path d="M12 17h.01"/>'),
    },
    waterlogging: {
      colour: "#36A9E1",
      icon: SVG('<path d="M12 22a7 7 0 0 0 7-7c0-2-1-3.9-3-5.5s-3.5-4-4-6.5c-.5 2.5-2 4.9-4 6.5C6 11.1 5 13 5 15a7 7 0 0 0 7 7z"/>'),
    },
    road_digging: {
      colour: "#F59E0B",
      icon: SVG('<path d="M21.56 4.56a1.5 1.5 0 0 1 0 2.122l-.47.47a3 3 0 0 1-4.212-.03 3 3 0 0 1 0-4.243l.44-.44a1.5 1.5 0 0 1 2.121 0z"/><path d="M3 22a1 1 0 0 1-1-1v-3.586a1 1 0 0 1 .293-.707l3.355-3.355a1.205 1.205 0 0 1 1.704 0l3.296 3.296a1.205 1.205 0 0 1 0 1.704l-3.355 3.355a1 1 0 0 1-.707.293z"/><path d="m9 15 7.879-7.878"/>'),
    },
    blocked_road: {
      colour: "#D92D20",
      icon: SVG('<rect x="2" y="6" width="20" height="8" rx="1"/><path d="M17 14v7"/><path d="M7 14v7"/><path d="M17 3v3"/><path d="M7 3v3"/><path d="M10 14 2.3 6.3"/><path d="m14 6 7.7 7.7"/><path d="m8 6 8 8"/>'),
    },
    broken_drainage: {
      colour: "#7C3AED",
      icon: SVG('<path d="M2 12q2.5 2 5 0t5 0 5 0 5 0"/><path d="M2 19q2.5 2 5 0t5 0 5 0 5 0"/><path d="M2 5q2.5 2 5 0t5 0 5 0 5 0"/>'),
    },
    construction_debris: {
      colour: "#8B5E3C",
      icon: SVG('<path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.106-3.105c.32-.322.863-.22.983.218a6 6 0 0 1-8.259 7.057l-7.91 7.91a1 1 0 0 1-2.999-3l7.91-7.91a6 6 0 0 1 7.057-8.259c.438.12.54.662.219.984z"/>'),
    },
    damaged_surface: {
      colour: "#475569",
      icon: SVG('<path d="M3 17c2-3 4-3 6 0s4 3 6 0 4-3 6 0"/><path d="M3 11c2-3 4-3 6 0s4 3 6 0 4-3 6 0"/>'),
    },
    accident_obstruction: {
      colour: "#B42318",
      icon: SVG('<path d="M19 17h2c.6 0 1-.4 1-1v-3c0-.9-.7-1.7-1.5-1.9C18.7 10.6 16 10 16 10s-1.3-1.4-2.2-2.3c-.5-.4-1.1-.7-1.8-.7H5c-.6 0-1.1.4-1.4.9l-1.4 2.9A3.7 3.7 0 0 0 2 12v4c0 .6.4 1 1 1h2"/><circle cx="7" cy="17" r="2"/><path d="M9 17h6"/><circle cx="17" cy="17" r="2"/>'),
    },
  };
  const OTHER = { colour: "#868e96", icon: "" }; // the app's grey pin for a category without its own look

  function element(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined) node.textContent = text;
    return node;
  }

  function link(href, text) {
    const anchor = element("a", null, text);
    anchor.href = href;
    return anchor;
  }

  function baseMap(container, options = {}) {
    const map = L.map(container, options).setView(DHAKA, 12);
    L.tileLayer(OSM_TILES, {
      maxZoom: 19,
      attribution: OSM_ATTRIBUTION,
      // OSM requires a Referer; Django's same-origin default omits it for tiles.
      // Send only the site origin to OSM, without exposing the admin page path.
      referrerPolicy: "strict-origin-when-cross-origin",
    }).addTo(map);
    return map;
  }

  // A teardrop pin built exactly like the app's (frontend/src/components/map/map_html.ts):
  // a 32px box, round on three corners, turned so the pointed corner faces down, white border,
  // and an 18px white icon turned back upright. Styles are inline so the pin never depends on
  // a cached stylesheet. The size changes only on the incident page's map.
  function incidentPin(props, size = 32) {
    const look = CATEGORIES[props.category] || OTHER;
    const iconSize = Math.round((size * 18) / 32);
    const pin =
      `width:${size}px;height:${size}px;background:${look.colour};` +
      "border-radius:50% 50% 50% 0;transform:rotate(-45deg);border:2px solid white;" +
      "box-shadow:0 1px 4px rgba(0,0,0,0.4);display:flex;align-items:center;justify-content:center;";
    const icon = `transform:rotate(45deg);color:white;width:${iconSize}px;height:${iconSize}px;display:flex;`;
    const svg = look.icon.replace("<svg ", `<svg width="${iconSize}" height="${iconSize}" `);
    return L.divIcon({
      className: "rw-pin-holder", // no Leaflet white box behind the pin
      html: `<div style="${pin}"><div style="${icon}">${svg}</div></div>`,
      iconSize: [size, size],
      iconAnchor: [size / 2, size + 2], // the pointed corner sits on the location, as in the app
      popupAnchor: [0, -size],
      tooltipAnchor: [size / 2, -size / 2],
    });
  }

  function statusLine(props) {
    const status = element("span", "rw-popup-status");
    status.append(element("span", `rw-swatch rw-swatch--round rw-status--${props.status}`), props.status_label);
    return status;
  }

  function incidentPopup(props) {
    const box = element("div", "rw-popup");
    if (props.photo) {
      const photo = element("img", "rw-popup-photo");
      photo.src = props.photo;
      photo.alt = "";
      photo.loading = "lazy";
      box.append(photo);
    }
    box.append(
      element("strong", "rw-popup-title", props.title),
      element("span", "rw-popup-meta", props.category_name),
      statusLine(props),
      link(props.admin_url, "Open incident"),
    );
    return box;
  }

  function nearbyPopup(point) {
    const box = element("div", "rw-popup");
    box.append(element("strong", "rw-popup-title", point.title), statusLine(point), link(point.url, "Open incident"));
    return box;
  }

  /* Live map ------------------------------------------------------------ */

  function liveMap(container) {
    const page = container.closest(".rw-map-page");
    const form = page.querySelector(".rw-map-filters");
    const summary = page.querySelector(".rw-map-summary");
    const map = baseMap(container);
    const layer = L.layerGroup().addTo(map);
    const markers = [];

    function draw() {
      const data = new FormData(form);
      const statuses = new Set(data.getAll("status"));
      const category = data.get("category");
      const counts = {};

      layer.clearLayers();
      markers
        .filter((marker) => !category || marker.props.category === category)
        .forEach((marker) => {
          counts[marker.props.status] = (counts[marker.props.status] || 0) + 1;
          if (statuses.has(marker.props.status)) layer.addLayer(marker);
        });

      page.querySelectorAll("[data-count-for]").forEach((badge) => {
        badge.textContent = `(${counts[badge.dataset.countFor] || 0})`;
      });
      summary.textContent = markers.length
        ? `Showing ${layer.getLayers().length} of ${markers.length} incidents.`
        : "No incidents to show yet.";
    }

    function load(geojson) {
      geojson.features.forEach((feature) => {
        const [lng, lat] = feature.geometry.coordinates;
        const marker = L.marker([lat, lng], { icon: incidentPin(feature.properties) });
        marker.props = feature.properties;
        marker.bindPopup(() => incidentPopup(marker.props));
        markers.push(marker);
      });
      draw();
      if (markers.length) {
        map.fitBounds(L.featureGroup(markers).getBounds(), { padding: [32, 32], maxZoom: 15, animate: false });
      }
    }

    form.addEventListener("change", draw);

    fetchFeatures(container.dataset.source)
      .then(load)
      .catch(() => {
        summary.textContent = "The map data couldn't load. Reload the page to try again.";
      });
  }

  async function fetchFeatures(url) {
    const response = await fetch(url, { credentials: "same-origin", headers: { Accept: "application/json" } });
    if (!response.ok) throw new Error(`Map data request failed with HTTP ${response.status}`);
    return response.json();
  }

  /* One incident -------------------------------------------------------- */

  function incidentMap(container) {
    const data = JSON.parse(document.getElementById(container.dataset.pointsId).textContent);
    // Inside a long form: let the wheel scroll the page, zoom with the buttons
    const map = baseMap(container, { scrollWheelZoom: false });
    // This incident gets a bigger pin on top; other reports nearby get smaller, lighter ones
    const nearby = data.nearby.map((point) =>
      L.marker([point.lat, point.lng], { icon: incidentPin(point, 24), opacity: 0.8 })
        .bindPopup(() => nearbyPopup(point))
        .addTo(map),
    );
    const incident = L.marker([data.incident.lat, data.incident.lng], {
      icon: incidentPin(data.incident, 40),
      zIndexOffset: 1000,
    })
      .bindTooltip(data.incident.title)
      .addTo(map);

    map.fitBounds(L.featureGroup([incident, ...nearby]).getBounds(), { padding: [32, 32], maxZoom: 17, animate: false });
  }

  document.addEventListener("DOMContentLoaded", () => {
    const live = document.getElementById("rw-map");
    const single = document.getElementById("rw-incident-map");
    if (!live && !single) return;
    if (typeof L === "undefined") {
      (live || single).textContent = "The map library couldn't load. Check the internet connection and reload.";
      return;
    }
    if (live) liveMap(live);
    if (single) incidentMap(single);
  });
})();
