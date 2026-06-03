let map;
let markers = [];
let routeLine = null;
let locationsData = [];
let routesData = {};

async function fetchLocations() {
    const response = await fetch("/api/locations");
    return await response.json();
}

async function fetchRoutes() {
    const response = await fetch("/api/routes");
    return await response.json();
}

function initializeMap(centerLat, centerLng) {
    map = L.map("map").setView([centerLat, centerLng], 13);

    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        attribution: "&copy; OpenStreetMap contributors"
    }).addTo(map);
}

function addMarkers(locations) {
    for (const loc of locations) {
        const marker = L.marker([loc.lat, loc.lng])
            .addTo(map)
            .bindPopup(`<b>${loc.name}</b><br>Node ID: ${loc.id}`);

        markers.push(marker);
    }
}

function clearRoute() {
    if (routeLine) {
        map.removeLayer(routeLine);
        routeLine = null;
    }

    document.getElementById("algo-name").textContent = "None";
    document.getElementById("route-text").textContent = "-";
    document.getElementById("route-distance").textContent = "-";
    document.getElementById("route-time").textContent = "-";
}

function drawRoute(coordinates, color) {
    clearRoute();

    routeLine = L.polyline(coordinates, {
        color: color,
        weight: 5,
        opacity: 0.85
    }).addTo(map);

    map.fitBounds(routeLine.getBounds(), { padding: [30, 30] });
}

function showRoute(result, algorithmName, color) {
    drawRoute(result.coordinates, color);

    document.getElementById("algo-name").textContent = algorithmName;
    document.getElementById("route-text").textContent = result.route_names.join(" → ");
    document.getElementById("route-distance").textContent = `${result.total_distance_km} km`;
    document.getElementById("route-time").textContent = `${result.execution_time_s} s`;
}

async function init() {
    locationsData = await fetchLocations();
    routesData = await fetchRoutes();

    initializeMap(locationsData[0].lat, locationsData[0].lng);
    addMarkers(locationsData);

    document.getElementById("show-nn").addEventListener("click", () => {
        showRoute(routesData.nearest_neighbor, "Nearest Neighbor", "blue");
    });

    document.getElementById("show-bf").addEventListener("click", () => {
        showRoute(routesData.brute_force, "Brute Force", "red");
    });

    document.getElementById("clear-route").addEventListener("click", () => {
        clearRoute();
    });
}

window.addEventListener("load", init);