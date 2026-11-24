/*
  RoadWatch admin maps (Leaflet + OpenStreetMap).
  #rw-map            the live map, fed by the staff GeoJSON endpoint in data-source
  #rw-incident-map   one incident and its reports, fed by a json_script block
  Popups are built with textContent: place names and labels come from citizens.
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
    L.tileLayer(OSM_TILES, { maxZoom: 19, attribution: OSM_ATTRIBUTION }).addTo(map);
    return map;
  }

  function incidentStyle(props) {
    return {
      radius: RADIUS_BY_SEVERITY[props.severity] || 8,
      color: cssVar("--rw-card"),
      weight: 2,
      fillColor: cssVar(`--rw-status-${props.status}`),
      fillOpacity: 0.9,
    };
  }

  function reportStyle() {
    return {
      radius: 4,
      color: cssVar("--rw-card"),
      weight: 1.5,
      fillColor: cssVar("--body-medium-color"),
      fillOpacity: 0.85,
    };
  }

  function incidentPopup(props) {
    const box = element("div", "rw-popup");
    box.append(
      element("strong", "rw-popup-title", props.place_name || "Unnamed place"),
      element("span", "rw-popup-meta", `${props.category_name}, ${props.severity_label} severity`),
    );
    const status = element("span", "rw-popup-status");
    status.append(element("span", `rw-swatch rw-swatch--round rw-status--${props.status}`), props.status_label);
    box.append(
      status,
      element("span", "rw-popup-meta", `${props.report_count} report${props.report_count === 1 ? "" : "s"}, last seen ${formatDate(props.last_seen)}`),
      link(props.admin_url, "Open incident"),
    );
    return box;
  }

  function reportPopup(props) {
    const box = element("div", "rw-popup");
    if (props.photo) {
      const photo = element("img", "rw-popup-photo");
      photo.src = props.photo;
      photo.alt = "";
      photo.loading = "lazy";
      box.append(photo);
    }
    box.append(
      element("strong", "rw-popup-title", `${props.reference} ${props.category_name || ""}`.trim()),
      element("span", "rw-popup-meta", props.review_label),
    );
    if (props.created_at) box.append(element("span", "rw-popup-meta", formatDate(props.created_at)));
    box.append(link(props.admin_url, "Open report"));
    return box;
  }

  /* Live map ------------------------------------------------------------ */

  function liveMap(container) {
    const page = container.closest(".rw-map-page");
    const form = page.querySelector(".rw-map-filters");
    const summary = page.querySelector(".rw-map-summary");
    const map = baseMap(container);
    const incidentLayer = L.layerGroup().addTo(map);
    const reportLayer = L.layerGroup();
    let incidents = [];
    let reports = [];

    function filters() {
      const data = new FormData(form);
      return {
        statuses: new Set(data.getAll("status")),
        category: data.get("category"),
        showReports: data.get("reports") === "on",
      };
    }

    function draw() {
      const { statuses, category, showReports } = filters();
      const inCategory = (marker) => !category || marker.props.category === category;
      const counts = {};

      incidentLayer.clearLayers();
      incidents.filter(inCategory).forEach((marker) => {
        counts[marker.props.status] = (counts[marker.props.status] || 0) + 1;
        marker.setStyle(incidentStyle(marker.props));
        if (statuses.has(marker.props.status)) incidentLayer.addLayer(marker);
      });

      reportLayer.clearLayers();
      reports.filter(inCategory).forEach((marker) => {
        marker.setStyle(reportStyle());
        reportLayer.addLayer(marker);
      });
      if (showReports) reportLayer.addTo(map);
      else reportLayer.remove();

      page.querySelectorAll("[data-count-for]").forEach((badge) => {
        badge.textContent = `(${counts[badge.dataset.countFor] || 0})`;
      });
      const shown = incidentLayer.getLayers().length;
      summary.textContent = incidents.length
        ? `Showing ${shown} of ${incidents.length} incidents` +
          (showReports ? ` and ${reportLayer.getLayers().length} reports.` : ".")
        : "No incidents to show yet.";
    }

    function load(geojson) {
      geojson.features.forEach((feature) => {
        const [lng, lat] = feature.geometry.coordinates;
        const props = feature.properties;
        const marker = L.circleMarker([lat, lng]);
        marker.props = props;
        if (props.kind === "incident") {
          marker.bindPopup(() => incidentPopup(props));
          incidents.push(marker);
        } else {
          marker.bindPopup(() => reportPopup(props));
          reports.push(marker);
        }
      });
      draw();
      if (incidents.length) {
        map.fitBounds(L.featureGroup(incidents).getBounds(), { padding: [32, 32], maxZoom: 15, animate: false });
      }
      // Incidents stay on top of the smaller report dots
      reportLayer.on("add", () => incidentLayer.eachLayer((marker) => marker.bringToFront()));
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
    const markers = data.reports.map((report) =>
      L.circleMarker([report.lat, report.lng])
        .bindPopup(() => reportPopup({ ...report, admin_url: report.url }))
        .addTo(map),
    );
    const incident = L.circleMarker([data.incident.lat, data.incident.lng])
      .bindTooltip(data.incident.place || "Incident")
      .addTo(map);

    function style() {
      markers.forEach((marker) => marker.setStyle(reportStyle()));
      incident.setStyle({ ...incidentStyle(data.incident), radius: 10 });
    }

    style();
    restyleOnThemeChange(style);
    map.fitBounds(L.featureGroup([incident, ...markers]).getBounds(), { padding: [32, 32], maxZoom: 17, animate: false });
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
