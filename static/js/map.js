let map;
let markers = [];
let routeLine = null;
let locationsData = [];
let routesData = {};
let currentDataset = "small";

const ALGO_CONFIG = {
    nearest_neighbor: {
        id: "show-nn", cls: "nn", label: "Nearest Neighbor", color: "#3b82f6", badgeCls: "badge-blue",
        type: "Greedy", complexity: "O(n²)", optimal: "No",
    },
    brute_force: {
        id: "show-bf", cls: "bf", label: "Brute Force", color: "#ef4444", badgeCls: "badge-red",
        type: "Exact", complexity: "O(n!)", optimal: "Yes",
    },
    held_karp: {
        id: "show-hk", cls: "hk", label: "Held-Karp", color: "#10b981", badgeCls: "badge-green",
        type: "Dynamic prog.", complexity: "O(n²·2ⁿ)", optimal: "Yes",
    },
    genetic: {
        id: "show-ga", cls: "ga", label: "Genetic Algorithm", color: "#f59e0b", badgeCls: "badge-amber",
        type: "Metaheuristic", complexity: "O(g·p·n)", optimal: "No",
    },
    two_opt: {
        id: "show-to", cls: "to", label: "2-opt", color: "#8b5cf6", badgeCls: "badge-purple",
        type: "Local search", complexity: "O(n²)/iter", optimal: "No",
    },
};

const travelTimes = {};
const geometryCache = {};  // key: "dataset:route_ids_joined" → geometry response

// ── API helpers ───────────────────────────────────────────────────────────────

async function fetchLocations(dataset) {
    const res = await fetch(`/api/locations?dataset=${dataset}`);
    return res.json();
}

async function fetchRoute(algorithm, dataset) {
    const res = await fetch(`/api/route/${algorithm}?dataset=${dataset}`);
    return res.json();
}

async function fetchGeometry(routeIds) {
    const cacheKey = `${currentDataset}:${routeIds.join(",")}`;
    if (geometryCache[cacheKey]) return geometryCache[cacheKey];

    const res = await fetch("/api/geometry", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ route: routeIds, dataset: currentDataset }),
    });
    const data = await res.json();
    geometryCache[cacheKey] = data;
    return data;
}


// ── UI helpers ────────────────────────────────────────────────────────────────

function setLoading(visible, msg = "Computing routes…") {
    document.getElementById("loading-msg").textContent = msg;
    document.getElementById("loading-overlay").classList.toggle("visible", visible);
}

function setRouteLoading(visible) {
    document.getElementById("route-loading").classList.toggle("visible", visible);
}

function formatDuration(seconds) {
    const h = Math.floor(seconds / 3600);
    const m = Math.floor((seconds % 3600) / 60);
    const s = seconds % 60;
    if (h > 0) return `${h}h ${m}m`;
    if (m > 0) return `${m}m ${s}s`;
    return `${s}s`;
}

// ── Map ───────────────────────────────────────────────────────────────────────

function initializeMap(lat, lng) {
    map = L.map("map").setView([lat, lng], 13);
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        attribution: "&copy; OpenStreetMap contributors",
    }).addTo(map);
}

function clearMarkers() {
    markers.forEach(m => map.removeLayer(m));
    markers = [];
}

function addMarkers(locations) {
    locations.forEach((loc, i) => {
        const marker = L.marker([loc.lat, loc.lng])
            .addTo(map)
            .bindPopup(`<b>${loc.name}</b><br>Stop #${i}`);
        markers.push(marker);
    });
}

function clearRoute() {
    if (routeLine) { map.removeLayer(routeLine); routeLine = null; }
    document.querySelectorAll(".algo-btn").forEach(b => b.classList.remove("active"));
    document.getElementById("info-card").innerHTML =
        '<div class="placeholder">Click an algorithm to display its route on the map.</div>';
}

function drawRoute(coordinates, color) {
    if (routeLine) map.removeLayer(routeLine);
    routeLine = L.polyline(coordinates, { color, weight: 5, opacity: 0.9 }).addTo(map);
    map.fitBounds(routeLine.getBounds(), { padding: [40, 40] });
}

// ── Algorithm buttons ─────────────────────────────────────────────────────────

function updateAlgoButtons(routes) {
    Object.entries(ALGO_CONFIG).forEach(([key, cfg]) => {
        const btn = document.getElementById(cfg.id);
        const result = routes[key];
        const skipped = result?.status === "skipped";

        btn.disabled = skipped;
        btn.classList.remove("active");

        // Show skip reason under button label
        const existing = btn.querySelector(".skip-reason");
        if (existing) existing.remove();

        if (skipped) {
            const span = document.createElement("span");
            span.className = "skip-reason";
            span.textContent = result.reason;
            btn.appendChild(span);
        }
    });
}

// ── Info card ─────────────────────────────────────────────────────────────────

function renderInfoCard(result, cfg, duration_s) {
    const travelRow = duration_s != null ? `
        <div class="info-row">
            <span class="info-label">Travel time</span>
            <span class="info-value"><strong>${formatDuration(duration_s)}</strong></span>
        </div>` : "";

    document.getElementById("info-card").innerHTML = `
        <div class="info-row">
            <span class="info-label">Algorithm</span>
            <span class="info-value"><span class="badge ${cfg.badgeCls}">${cfg.label}</span></span>
        </div>
        <div class="info-row">
            <span class="info-label">Distance</span>
            <span class="info-value"><strong>${result.total_distance_km} km</strong></span>
        </div>
        ${travelRow}
        <div class="info-row">
            <span class="info-label">Calc time</span>
            <span class="info-value">${result.execution_time_s} s</span>
        </div>
        <div class="info-row">
            <span class="info-label">Type</span>
            <span class="info-value">${cfg.type}</span>
        </div>
        <div class="info-row">
            <span class="info-label">Complexity</span>
            <span class="info-value">${cfg.complexity}</span>
        </div>
        <div class="info-row" style="margin-top:6px">
            <span class="info-label">Route</span>
            <span class="info-value" style="font-size:0.78rem">${result.route_names.join(" → ")}</span>
        </div>
    `;
}

// ── Comparison table ──────────────────────────────────────────────────────────

function renderCompareTable(routes) {
    const keys = ["nearest_neighbor", "brute_force", "held_karp", "genetic", "two_opt"];
    const activeDistances = keys
        .map(k => routes[k]?.total_distance_km)
        .filter(d => d != null && d > 0);
    const bestDist = activeDistances.length ? Math.min(...activeDistances) : null;

    document.getElementById("compare-body").innerHTML = keys.map(key => {
        const r = routes[key];
        const cfg = ALGO_CONFIG[key];

        if (!r || r.status === "skipped") {
            return `<tr class="row-skipped">
                <td><div class="algo-label"><span class="mini-dot" style="background:${cfg.color}"></span>${cfg.label}</div></td>
                <td>${cfg.type}</td>
                <td>${cfg.complexity}</td>
                <td colspan="3" style="color:#bbb;font-style:italic;font-size:0.78rem">${r?.reason ?? "skipped"}</td>
            </tr>`;
        }
        if (r.status === "error") {
            return `<tr>
                <td><div class="algo-label"><span class="mini-dot" style="background:${cfg.color}"></span>${cfg.label}</div></td>
                <td colspan="5" style="color:#bbb;font-style:italic">error</td>
            </tr>`;
        }

        const isBest = bestDist !== null && r.total_distance_km === bestDist;
        const travel = travelTimes[key] != null ? formatDuration(travelTimes[key]) : "—";

        return `<tr>
            <td><div class="algo-label">
                <span class="mini-dot" style="background:${cfg.color}"></span>
                ${cfg.label}
                ${isBest ? '<span class="best-tag">best</span>' : ''}
            </div></td>
            <td>${cfg.type}</td>
            <td>${cfg.complexity}</td>
            <td><strong>${r.total_distance_km} km</strong></td>
            <td id="travel-${key}">${travel}</td>
            <td>${r.execution_time_s} s</td>
        </tr>`;
    }).join("");
}

// ── Dataset hint ──────────────────────────────────────────────────────────────

function updateDatasetHint(routes) {
    const hints = [];
    if (routes.brute_force?.status === "skipped") hints.push("Brute Force disabled (n > " + routes.bf_max_n + ")");
    if (routes.held_karp?.status === "skipped")   hints.push("Held-Karp disabled (n > " + routes.hk_max_n + ")");
    document.getElementById("dataset-hint").textContent = hints.join(" · ");
}

// ── Show route ────────────────────────────────────────────────────────────────

async function showRoute(key) {
    const cfg = ALGO_CONFIG[key];
    const result = routesData[key];

    if (!result || result.status === "error") {
        alert(result?.error || "Algorithm failed");
        return;
    }
    if (result.status === "skipped") return;

    document.querySelectorAll(".algo-btn").forEach(b => b.classList.remove("active"));
    document.getElementById(cfg.id).classList.add("active");

    setRouteLoading(true);
    const geometry = await fetchGeometry(result.route_ids);
    setRouteLoading(false);

    drawRoute(geometry.coordinates, cfg.color);

    if (geometry.duration_s != null) {
        travelTimes[key] = geometry.duration_s;
        const cell = document.getElementById(`travel-${key}`);
        if (cell) cell.textContent = formatDuration(geometry.duration_s);
    }

    renderInfoCard(result, cfg, geometry.duration_s);
}

// ── Parallel route fetching ───────────────────────────────────────────────────

// Fetch all algorithms in parallel; update UI as each one resolves
function fetchAllRoutes(dataset) {
    routesData = {};
    // Show table in pending state
    document.getElementById("compare-body").innerHTML =
        `<tr><td colspan="6" style="color:#bbb;font-style:italic;padding:8px 6px;">Computing…</td></tr>`;

    const keys = Object.keys(ALGO_CONFIG);

    keys.forEach(async key => {
        const result = await fetchRoute(key, dataset);
        // Ignore stale responses if dataset switched mid-flight
        if (dataset !== currentDataset) return;

        routesData[key] = result;

        // Merge n / threshold metadata carried on any response
        if (result.n != null) routesData.n = result.n;
        if (result.bf_max_n != null) routesData.bf_max_n = result.bf_max_n;
        if (result.hk_max_n != null) routesData.hk_max_n = result.hk_max_n;

        updateAlgoButtons(routesData);
        updateDatasetHint(routesData);
        renderCompareTable(routesData);

        // Pre-fetch geometry for this route as soon as we have its ids
        if (result.status === "ok" && result.route_ids?.length) {
            fetchGeometry(result.route_ids);
        }
    });
}

// ── Load dataset ──────────────────────────────────────────────────────────────

async function loadDataset(dataset) {
    currentDataset = dataset;
    clearRoute();
    Object.keys(travelTimes).forEach(k => delete travelTimes[k]);
    Object.keys(geometryCache).forEach(k => { if (k.startsWith(dataset + ":")) delete geometryCache[k]; });

    setLoading(true, "Loading locations…");
    locationsData = await fetchLocations(dataset);
    setLoading(false);

    clearMarkers();
    addMarkers(locationsData);
    map.setView([locationsData[0].lat, locationsData[0].lng], 13);

    fetchAllRoutes(dataset);
}

// ── Init ──────────────────────────────────────────────────────────────────────

async function init() {
    setLoading(true, "Loading map…");
    locationsData = await fetchLocations("small");
    setLoading(false);

    initializeMap(locationsData[0].lat, locationsData[0].lng);
    addMarkers(locationsData);

    fetchAllRoutes("small");

    // Algorithm buttons
    Object.keys(ALGO_CONFIG).forEach(key => {
        document.getElementById(ALGO_CONFIG[key].id)
            .addEventListener("click", () => showRoute(key));
    });

    document.getElementById("clear-route").addEventListener("click", clearRoute);

    // Dataset tabs
    document.querySelectorAll(".dataset-tab").forEach(tab => {
        tab.addEventListener("click", () => {
            document.querySelectorAll(".dataset-tab").forEach(t => t.classList.remove("active"));
            tab.classList.add("active");
            loadDataset(tab.dataset.dataset);
        });
    });
}

window.addEventListener("load", init);
