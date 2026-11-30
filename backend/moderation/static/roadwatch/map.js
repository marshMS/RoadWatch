/*
  RoadWatch admin maps (Leaflet + OpenStreetMap).
  #rw-map            the live map, fed by the staff GeoJSON endpoint in data-source
  #rw-incident-map   one incident and the others near it, fed by a json_script block
  Popups are built with textContent: titles and labels come from citizens.
*/
(function () {
  "use strict";

  const DHAKA = [23.78, 90.4];
  const RADIUS_BY_SEVERITY = { 1: 6, 2: 8, 3: 10 };
  const OSM_TILES = "https://tile.openstreetmap.org/{z}/{x}/{y}.png";
  const OSM_ATTRIBUTION = '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors';

  function cssVar(name) {
    return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
  }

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

  function formatDate(iso) {
    return new Date(iso).toLocaleString(undefined, { dateStyle: "medium", timeStyle: "short" });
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

  function incidentStyle(props, radius) {
    return {
      // Severity is set by a moderator, so new reports get the middle size
      radius: radius || RADIUS_BY_SEVERITY[props.severity] || 8,
      color: cssVar("--rw-card"),
      weight: 2,
      fillColor: cssVar(`--rw-status-${props.status}`),
      fillOpacity: 0.9,
    };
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
    const severity = props.severity_label ? `${props.severity_label} severity` : "Severity not set";
    box.append(
      element("strong", "rw-popup-title", props.title),
      element("span", "rw-popup-meta", `${props.category_name}, ${severity}`),
      statusLine(props),
      element("span", "rw-popup-meta", `Received ${formatDate(props.received_at)}`),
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
          marker.setStyle(incidentStyle(marker.props));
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
        const marker = L.circleMarker([lat, lng]);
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
    restyleOnThemeChange(draw);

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
    const nearby = data.nearby.map((point) =>
      L.circleMarker([point.lat, point.lng]).bindPopup(() => nearbyPopup(point)).addTo(map),
    );
    const incident = L.circleMarker([data.incident.lat, data.incident.lng])
      .bindTooltip(data.incident.title)
      .addTo(map);

    function style() {
      nearby.forEach((marker, index) => marker.setStyle({ ...incidentStyle(data.nearby[index], 5), fillOpacity: 0.7 }));
      incident.setStyle(incidentStyle(data.incident, 10));
    }

    style();
    restyleOnThemeChange(style);
    map.fitBounds(L.featureGroup([incident, ...nearby]).getBounds(), { padding: [32, 32], maxZoom: 17, animate: false });
  }

  /* Shared ---------------------------------------------------------------- */

  function restyleOnThemeChange(restyle) {
    new MutationObserver(restyle).observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
    window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", restyle);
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
