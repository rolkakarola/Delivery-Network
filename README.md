# Delivery Route Optimization

A web application that solves the **Travelling Salesman Problem** for delivery routes in Wrocław, Poland. Five algorithms are implemented and compared side-by-side on an interactive map, with real road distances and travel times provided by the OpenRouteService API.

## Algorithms

| Algorithm | Type | Complexity | Optimal |
|---|---|---|---|
| Nearest Neighbor | Greedy | O(n²) | No |
| Brute Force | Exact | O(n!) | Yes |
| Held-Karp | Dynamic Programming | O(n²·2ⁿ) | Yes |
| Genetic Algorithm | Metaheuristic | O(g·p·n) | No |
| 2-opt | Local Search | O(n²)/iter | No |

Brute Force is automatically disabled for n > 12 stops, and Held-Karp for n > 22 stops, to prevent the browser from hanging.

## Project Structure

```
Delivery_Network/
│
├── app.py                        # Flask server — API endpoints
│
├── algorithms/
│   ├── brute_force.py            # Tries all permutations
│   ├── nearest_neighbor.py       # Greedy closest-node heuristic
│   ├── held_karp.py              # DP over subsets (exact)
│   ├── genetic.py                # Evolutionary metaheuristic
│   ├── two_opt.py                # Local search edge-swap
│   ├── ors_matrix.py             # Fetches real road distance matrix from ORS
│   └── utils.py                  # Shared helpers (haversine, format_result, …)
│
├── data/
│   ├── locations_small.json      # 5 stops (all algorithms enabled)
│   ├── locations_medium.json     # 15 stops (Brute Force disabled)
│   └── locations_large.json      # 30 stops (Brute Force + Held-Karp disabled)
│
├── static/
│   ├── css/style.css             # Sidebar + map layout
│   └── js/map.js                 # Leaflet map, parallel route fetching, UI logic
│
├── templates/
│   └── index.html                # Single-page app shell
│
└── requirements.txt
```

## Requirements

- Python 3.10+
- An [OpenRouteService API key](https://openrouteservice.org/) (a free key is included for development — replace it with your own for production use)

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/SroloRolo/Delivery-Network
cd Delivery-Network
```

### 2. Create and activate a virtual environment

**macOS / Linux**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows**
```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

The only Python dependency is Flask. The `requests` library is used for ORS API calls and is included with most Python installations; if missing, install it with `pip install requests`.

## Running the App

```bash
python3 app.py        # macOS / Linux
python app.py         # Windows
```

Then open your browser at **http://127.0.0.1:5000**

> **Note (macOS):** Port 5000 is shared with AirPlay Receiver. If the server reports "Address already in use", either disable AirPlay Receiver in System Settings → General → AirDrop & Handoff, or change the port in the last line of `app.py`:
> ```python
> app.run(debug=True, port=5001)
> ```

## Using the App

1. **Choose a dataset** — Small (5 stops), Medium (15 stops), or Large (30 stops) — using the tabs in the sidebar.
2. **Click an algorithm button** to draw its route on the map. The route is colour-coded per algorithm.
3. **Compare results** in the table at the bottom of the sidebar — distance, travel time (fetched from ORS on first click), and computation time are shown for each algorithm.
4. Route geometry (road-following paths) is pre-fetched in the background so clicking an algorithm after the initial load is near-instant.

## API Endpoints

| Endpoint | Method | Description |
|---|---|---|
| `GET /` | GET | Serves the web app |
| `GET /api/locations?dataset=small` | GET | Returns stop coordinates for the selected dataset |
| `GET /api/route/<algorithm>?dataset=small` | GET | Runs a single algorithm and returns the route |
| `POST /api/geometry` | POST | Returns road-following geometry and travel time from ORS |

Valid `algorithm` values: `nearest_neighbor`, `brute_force`, `held_karp`, `genetic`, `two_opt`.  
Valid `dataset` values: `small`, `medium`, `large`.
